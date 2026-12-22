"""Rebuild matched host intervals. Optionally observe the stock second sort on CPU."""
from collections import Counter
from hashlib import sha256
import json
from math import log, sqrt
import os
from pathlib import Path
from statistics import median
import sys
from types import CodeType, FunctionType, SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
PREVIOUS = ROOT / "docs/coordination/WP-0074"
EVIDENCE = ROOT / "docs/research/WP-0074/evidence"
NATIVE = ROOT / "research/astra/sources"
PINS = {
    "modeling_deepseekv2": "24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2",
    "dash_attention": "960b460acd816df8e561e73dccd5683acb95445eddc723c4f0d6ed1f462b2f77",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, path)
    return raw


def replay():
    inventory = json.loads(pinned(PREVIOUS / "checks.json",
        "50230a53ccbf6d22bea0de5129c43d4dec354c583257a68a86953414cb6753a2"))["files"]
    cases = json.loads(pinned(PREVIOUS / "summary.json",
        "cd00561b748461927d68cbfa23802e5382cd9272aef7d25b2015ac35492cdcfc"))["cases"]

    print("case slot | sampled ms | selection preparation projection weighting history"
          " | S-P S-Q W-Q S-H shift (ms)")
    for case, start in (("short", 7), ("order", 21), ("boundary", 35)):
        data = cases[case]
        hits = [i for i in range(1, data["tokens"]) if (data["prompt"] + i) % 32]
        steps = [hits[k * (len(hits)-1) // 15] for k in range(16)]
        require(len(set(steps)) == 16 and set(data["switches"]) <= set(steps), case)

        def load(slot, arm):
            name = f"trace-{slot}.json"
            t = json.loads(pinned(EVIDENCE / name, inventory[name]))
            require((t["case"], t["slot"], t["arm"], t["score_path"]) ==
                    (case, slot, arm, "reuse"), name)
            require(len(t["choices"]) == data["tokens"] + 1, name)
            require(all(e[2] == i for i, e in enumerate(t["choices"])), name)
            return t

        def elapsed(t):
            edges = t["choices"]
            return sum(edges[k+1][0] - edges[k][0] for k in steps)

        controls = [load(start + j, "B") for j in (1, 4, 6, 7, 9, 12)]
        for slot, old in zip((start, start + 13), data["profiles"], strict=True):
            t = load(slot, "D")
            edges = t["choices"]
            require(all([e[1] for e in c["choices"]] == [e[1] for e in edges]
                        and not c["marks"] for c in controls), "control tokens")
            require(sorted(map(int, t["marks"])) == steps == old["sample_steps"], "hits")
            cost = Counter()
            for k in steps:
                marks = t["marks"][str(k)]
                require(len(marks) == 401, "marker count")
                times = [edges[k][0], *(v for v, _ in marks), edges[k+1][0]]
                require(all(x < y for x, y in zip(times, times[1:])), "chronology")
                # Calculate whole spans directly from endpoints, per layer.
                tags = [tag for _, tag in marks]
                starts = [i for i, tag in enumerate(tags) if tag == "index_setup"]
                require(len(starts) == 12, "layer count")
                for i in starts:
                    require(tags[i-1:i+10] == [
                        "main_history", "index_setup", "projection_norm", "index_rotation",
                        "router_history", "score", "eligibility", "topk", "weighting",
                        "bias_validity", "attention_mask"], "nested regions")
                    def span(a, b):
                        return marks[i+b][0] - marks[i+a][0]
                    cost["P"] += span(0, 3)
                    cost["Q"] += span(1, 2)
                    cost["S"] += span(5, 9)
                    cost["W"] += span(7, 8)
                    cost["H"] += span(-1, 0) + span(3, 4)
            s, p, q, w, h = (cost[key] for key in "SPQWH")
            total = elapsed(t)
            shift = total - median(map(elapsed, controls))
            d = old["detail_ns"]
            require((s, p, q, w, h, total, shift) == (
                old["regions_ns"]["selection"],
                d["index_setup"] + d["projection_norm"] + d["index_rotation"],
                d["projection_norm"], d["weighting"], old["regions_ns"]["history"],
                old["total_ns"], old["shift_ns"]), "WP-0074 reconciliation")
            print(case, slot, *(f"{x/1e6:.3f}" for x in
                  (total, s, p, q, w, h, s-p, s-q, w-q, s-h, shift)))


def example():
    # One score of 1 and the rest zero. Shifted and halved values are 0 and -1/2.
    # If the low residual is r, unit mass implies (r+1/2)^2 + (m-1)*r^2 = 1.
    def contrast(m):
        r = (sqrt(1 + 3*m) - 1) / (2*m)
        high, low = (r + 0.5)**2, r**2
        require(1e-4 < low and abs(high + (m-1)*low - 1) < 1e-12, "support")
        return log(high) - log(low)

    full, early = contrast(13), contrast(12)
    require(full > early, "counterexample")
    print(f"13 vs 12 retained bias contrast at sigma 1: {full:.8f} vs {early:.8f}")


def observe_cpu(sources):
    require(os.environ.get("CUDA_VISIBLE_DEVICES") == "", "hide CUDA first")
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(75)
    bodies = {}

    def index(code):
        bodies[code.co_qualname] = code
        for child in code.co_consts:
            if isinstance(child, CodeType):
                index(child)

    for name, raw in sources.items():
        index(compile(raw, name, "exec"))
    counts = Counter()

    class Observer:
        def __getattr__(self, name):
            return getattr(torch, name)

        def sort(self, x, *, descending, dim):
            # Pass through the original output, including any tie reordering.
            out = torch.sort(x, descending=descending, dim=dim)
            require(x.device.type == "cpu" and x.dtype == torch.float32
                    and descending and dim == -1 and torch.isfinite(x).all(), "sort domain")
            require(torch.equal(x, out.values), "numerically unordered")
            counts["rows"] += 1
            counts["byte_differences"] += int(not torch.equal(
                x.contiguous().view(torch.uint8), out.values.contiguous().view(torch.uint8)))
            return out

    scope = dict(torch=Observer(), _SCORE_NEG=-1e9, _ENTMAX_NEG=-1e4)
    for name in ("_make_ix_like", "_entmax_threshold_and_support", "_infer_route_select"):
        scope[name] = FunctionType(bodies[name], scope)
    forward = FunctionType(bodies["_Entmax15.forward"], scope)
    scope["_entmax15"] = lambda x, dim: forward(
        SimpleNamespace(save_for_backward=lambda y: None), x, dim)
    params = dict(topm=16, K=12, floor=1e-4, sigma=1., idx_scale=128/sqrt(128))

    def inspect(scores, allow=None):
        row = scores.reshape(1, 1, -1)
        mask = None if allow is None else allow.reshape_as(row)
        idx, bias, valid = scope["_infer_route_select"](row, mask, params)
        require(idx.shape == bias.shape == valid.shape == (1, 1, min(row.numel(), 12))
                and torch.isfinite(bias).all() and (bias[~valid] == 0).all(), "route")
        return valid

    with torch.no_grad():
        for n in range(1, 34):
            j = torch.arange(n)
            tied = torch.zeros(n)
            zeros = torch.where(j % 2 == 0, -0., 0.)
            inspect(tied)
            inspect(zeros)
            inspect(torch.full((n,), -1e9))
            inspect(torch.linspace(-1e4, 1e4, n))
            inspect(torch.tensor([float("nan"), float("inf"), -float("inf")])[j % 3])
            require(inspect(tied, j < 0).all(), "empty intersection falls back to remote")
            require(not inspect(tied - 1e9, j >= 0).any(), "no remote")
            for _ in range(8):
                inspect(torch.randn(n), torch.rand(n) < 0.4)
        for step, lo, hi in ((70, 0, 8), (71, 8, 17), (208, 8, 17), (209, 17, 25)):
            j = torch.arange((827 + step)//32 + 1)
            valid = inspect(torch.zeros(len(j)), (lo <= j) & (j <= hi))
            require(int(valid.sum()) == hi-lo+1, "page mask")
    require(counts["rows"] == 33*15 + 4 and not torch.cuda.is_initialized(), "CPU coverage")
    print("torch", torch.__version__, "sorted values equal", counts["rows"],
          "byte differences", counts["byte_differences"], "CUDA initialized", False)


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--torch-cpu"]), "arguments")
    sources = {k: pinned(NATIVE / f"hf-{k}.py.txt", v) for k, v in PINS.items()}
    replay()
    example()
    if sys.argv[1:]:
        observe_cpu(sources)
