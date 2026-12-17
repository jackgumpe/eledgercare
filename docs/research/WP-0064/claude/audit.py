"""WP-0064 eld-owner-probe independent source and archived-trace audit.

Offline, Python 3.12 standard library only. Reads pinned files in the
repository checkout and prints one JSON document to stdout. Writes nothing.

Usage, from the repository root:
    python -B docs/research/WP-0064/claude/audit.py [repository-root]
"""

import collections
import gzip
import hashlib
import itertools
import json
import pathlib
import random
import statistics
import struct
import sys

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
SRC = ROOT / "research/astra/sources"
TIMELINE = ROOT / "docs/research/WP-0058/page/timeline.json.gz"
WINDOW = ROOT / "docs/research/WP-0058/page/window-001.json"
OPERATORS = ROOT / "docs/research/WP-0059/evidence/operators.json.gz"
INPUTS = ROOT / "docs/coordination/WP-0064/inputs.json"
# The reservation commit edits these two coordination files after the pins.
RESERVATION_EDITED = {"INDEX.md", "CURRENT.md"}


def blob_id(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def custody():
    pins = json.loads(INPUTS.read_text(encoding="utf-8"))["objects"]
    res = {rel: blob_id(ROOT / rel) == want for rel, want in pins.items()
           if (ROOT / rel).is_file() and rel not in RESERVATION_EDITED}
    return {"files_checked": len(res), "all_match": all(res.values()),
            "mismatch": sorted(k for k, v in res.items() if not v),
            "skipped_reservation_edited": sorted(RESERVATION_EDITED)}


def source_checks():
    cfg = json.loads((SRC / "hf-config.json.txt").read_text(encoding="utf-8"))
    lines = (SRC / "hf-_sparse_base_impl.py.txt").read_text(encoding="utf-8").splitlines()
    moe_layers = [i for i in range(cfg["num_hidden_layers"])
                  if cfg["n_routed_experts"] is not None
                  and i >= cfg["first_k_dense_replace"] and i % cfg["moe_layer_freq"] == 0]
    s = next(i for i, l in enumerate(lines) if "def moe_infer(" in l)
    e = next(i for i in range(s + 1, len(lines)) if lines[i].startswith("# Copied from"))
    body = lines[s:e]
    ep_lo = next(i for i, l in enumerate(body) if "if self.ep_size > 1:" in l)
    ep_hi = next(i for i, l in enumerate(body) if "tokens_per_expert = tokens_per_expert.cpu()" in l)
    cpu_all = [s + 1 + i for i, l in enumerate(body) if ".cpu()" in l]
    cpu_ep1 = [s + 1 + i for i, l in enumerate(body) if ".cpu()" in l and not ep_lo < i < ep_hi]
    g0 = next(i for i, l in enumerate(lines) if l.startswith("class MoEGate"))
    gate = "\n".join(lines[g0:s])
    overlay = (SRC / "hf-modeling_deepseekv2.py.txt").read_text(encoding="utf-8")
    k = cfg["num_experts_per_tok"]
    return {
        "dtype": cfg["torch_dtype"], "layers": cfg["num_hidden_layers"],
        "moe_layers": moe_layers, "n_moe": len(moe_layers),
        "routed_experts": cfg["n_routed_experts"], "top_k": k,
        "shared_width": cfg["n_shared_experts"] * cfg["moe_intermediate_size"],
        "ep_size": cfg["ep_size"], "topk_method": cfg["topk_method"],
        "scoring_func": cfg["scoring_func"], "norm_topk_prob": cfg["norm_topk_prob"],
        "routed_scaling_factor": cfg["routed_scaling_factor"],
        "moe_infer_lines": [s + 1, e],
        "cpu_lines_all_branches": cpu_all, "cpu_lines_ep1_path": cpu_ep1,
        "gate_fp32_linear": "hidden_states.type(torch.float32), self.weight.type(torch.float32)" in gate,
        "gate_topk_sorted_false": "sorted=False" in gate,
        "overlay_touches_moe": any(t in overlay for t in ("DeepseekV2MoE", "moe_infer", "MoEGate")),
        "predicted_reads_per_forward": len(moe_layers) * len(cpu_ep1),
        "predicted_routed_calls_per_decode_forward": len(moe_layers) * k,
    }


def inside(t, s):
    return s["start"] <= t["start"] and t["end"] <= s["end"]


def within(t, scopes):
    return any(inside(t, s) for s in scopes)


def st(xs, scale=1000.0):
    xs = sorted(xs)
    return {"n": len(xs), "min": round(xs[0] / scale, 3),
            "median": round(statistics.median(xs) / scale, 3),
            "max": round(xs[-1] / scale, 3), "sum": round(sum(xs) / scale, 3)}


def family(name):
    for key, lab in (("gemvx", "cublas_gemvx"), ("gemm", "gemm"), ("Activation", "silu"),
                     ("BinaryFunctor", "binary"), ("softmax", "softmax"),
                     ("gatherTopK", "topk"), ("direct_copy", "cast_copy"),
                     ("AUnaryFunctor", "scalar_mul")):
        if key in name:
            return lab
    return "other"


def trace_checks():
    tl = json.load(gzip.open(TIMELINE))
    ops = json.load(gzip.open(OPERATORS))["ops"]
    win = json.loads(WINDOW.read_text(encoding="utf-8"))
    sc = collections.defaultdict(list)
    for s in tl["scopes"]:
        sc[s["name"].split("/", 1)[1]].append(s)
    fwd, moe, minf, mlp = sc["model_forward"], sc["moe"], sc["moe_infer"], sc["mlp"]
    routed = [s for s in mlp if within(s, minf)]
    shared = [s for s in mlp if within(s, moe) and not within(s, minf)]
    dense = [s for s in mlp if not within(s, moe)]

    lin = [o for o in ops if o["name"] == "aten::linear"]
    by_shape = collections.Counter(
        f"{o['dims'][0]}x{o['dims'][1]}:{o['types'][0]}" for o in lin)
    routed_proj = sum(1 for o in lin if tuple(o["dims"][1]) in ((896, 1280), (1280, 896))
                      and within(o, routed))

    api = sorted(tl["api"], key=lambda a: a["start"])
    dev = sorted(tl["gpu"], key=lambda g: g["start"])
    corr = {g["corr"]: g for g in dev}
    issued = [a for a in api if a["corr"] in corr]
    syncs = [a for a in api if a["name"] == "cudaStreamSynchronize"]

    # Independent host-device offset bracket d (device_true = device_recorded + d).
    # Lower: no activity starts before its issuing call starts.
    # Upper: a stream synchronization cannot return before earlier issued work ends.
    d_lo = max(a["start"] - corr[a["corr"]]["start"] for a in issued)
    d_hi = min(s["end"] - max(corr[a["corr"]]["end"] for a in issued if a["start"] < s["start"])
               for s in syncs)

    reads = []
    for m in minf:
        cps = [a for a in issued if a["name"] == "cudaMemcpyAsync" and inside(a, m)]
        d2h = [a for a in cps if "DtoH" in corr[a["corr"]]["name"]]
        sy = [s for s in syncs if inside(s, m)]
        if len(d2h) != 1 or len(sy) != 1:
            continue
        c, s = d2h[0], sy[0]
        prior = max(corr[a["corr"]]["end"] for a in issued if a["start"] < c["start"])
        nxt = next(g for g in dev if g["start"] >= corr[c["corr"]]["end"] and g["cat"] == "kernel")
        reads.append({
            "pend0": max(0, prior - c["start"]), "pend_hi": max(0, prior + d_hi - c["start"]),
            "copy_api": c["end"] - c["start"], "sync": s["end"] - s["start"],
            "block": s["end"] - c["start"],
            "dev_copy": corr[c["corr"]]["end"] - corr[c["corr"]]["start"],
            "resume": nxt["start"] - corr[c["corr"]]["end"],
            "host": m["end"] - m["start"],
            "launches": sum(1 for a in api if a["name"] == "cudaLaunchKernel" and inside(a, m)),
            "dtod": sum(1 for a in cps if "DtoD" in corr[a["corr"]]["name"]),
            "routed": sum(1 for r in routed if inside(r, m)),
        })

    def fam(scopes):
        return dict(collections.Counter(
            "+".join(family(corr[a["corr"]]["name"]) for a in api
                     if a["name"] == "cudaLaunchKernel" and inside(a, s)) for s in scopes))

    def device_us(scopes):
        return round(sum(corr[a["corr"]]["end"] - corr[a["corr"]]["start"] for a in issued
                         if within(a, scopes)) / 1e3, 3)

    gemv = [corr[a["corr"]]["end"] - corr[a["corr"]]["start"] for a in issued
            if within(a, routed) and "gemvx" in corr[a["corr"]]["name"]]
    device_time = {"routed_calls": device_us(routed), "shared_calls": device_us(shared),
                   "gates": device_us(sc["moe_gate"]), "moe_infer_all": device_us(minf),
                   "forwards": device_us(fwd), "routed_gemv_each": st(gemv)}

    count_copies = sum(1 for o in ops if o["name"] == "aten::_to_copy" and o["dims"]
                       and o["dims"][0] == [64] and o["types"][0] == "__int64" and within(o, minf))

    other = collections.Counter()
    for a in api:
        if a["name"] in ("cudaStreamSynchronize", "cudaDeviceSynchronize") and not within(a, minf):
            prev = [b for b in issued if b["name"] == "cudaMemcpyAsync" and b["end"] <= a["start"]][-1]
            kind = corr[prev["corr"]]["name"].split("(")[1].rstrip(")")
            where = "inside_forward" if within(a, fwd) else "between_forwards"
            after_last = a["start"] > fwd[-1]["end"] and a["start"] > sc["stream_put"][-1]["end"]
            other[f"{a['name']}|{where}|after {kind}"
                  + ("|after final stream_put" if after_last else "")] += 1

    busy = []
    for f in fwd:
        iv = sorted((g["start"], g["end"]) for g in dev if f["start"] <= g["start"] <= f["end"])
        tot, cur = 0, None
        for lo, hi in iv:
            if cur and lo <= cur[1]:
                cur[1] = max(cur[1], hi)
            else:
                tot += (cur[1] - cur[0]) if cur else 0
                cur = [lo, hi]
        tot += (cur[1] - cur[0]) if cur else 0
        busy.append({"host_ms": round((f["end"] - f["start"]) / 1e6, 3),
                     "device_busy_ms": round(tot / 1e6, 3),
                     "launches": sum(1 for a in api if a["name"] == "cudaLaunchKernel" and inside(a, f))})
    moe_host = sum(m["end"] - m["start"] for m in moe)
    decode_s = win["time_s"] - win["prefill_time_s"]
    return {
        "window": {"decode_forwards": len(fwd), "kernel_path": win["kernel_path"],
                   "page_forwards": win["forward_count"],
                   "unprofiled_mean_decode_ms_per_token": round(
                       1000 * decode_s / (win["forward_count"] - 1), 3)},
        "scopes": {k: len(sc[k]) for k in ("model_forward", "decoder_layer", "moe",
                                           "moe_gate", "moe_infer", "mlp")},
        "mlp_split": {"routed_in_moe_infer": len(routed), "shared_in_moe": len(shared),
                      "dense_outside_moe": len(dense)},
        "routed_per_moe_infer": dict(collections.Counter(r["routed"] for r in reads)),
        "linear_shapes": dict(by_shape.most_common()),
        "routed_projections": routed_proj,
        "kernel_families": {"routed_call": fam(routed), "shared_call": fam(shared),
                            "gate": fam(sc["moe_gate"])},
        "device_time_us_two_forwards": device_time,
        "clock_bracket_us": [round(d_lo / 1e3, 3), round(d_hi / 1e3, 3)],
        "routing_reads": {
            "count": len(reads),
            "int64_64_vector_to_host_copies": count_copies,
            "pending_device_at_read_us_aligned": st([r["pend0"] for r in reads]),
            "reads_with_pending_aligned": sum(1 for r in reads if r["pend0"] > 0),
            "reads_with_pending_worst_offset": sum(1 for r in reads if r["pend_hi"] > 0),
            "pending_device_at_read_us_worst": st([r["pend_hi"] for r in reads]),
            "host_block_copy_to_sync_end_us": st([r["block"] for r in reads]),
            "copy_api_us": st([r["copy_api"] for r in reads]),
            "sync_api_us": st([r["sync"] for r in reads]),
            "device_copy_us": st([r["dev_copy"] for r in reads]),
            "copy_end_to_next_kernel_us": st([r["resume"] for r in reads]),
            "moe_infer_host_us": st([r["host"] for r in reads]),
            "launches_per_moe_infer": dict(collections.Counter(r["launches"] for r in reads)),
            "dtod_per_moe_infer": dict(collections.Counter(r["dtod"] for r in reads)),
        },
        "other_syncs": dict(other),
        "api_counts": dict(collections.Counter(a["name"] for a in api)),
        "forwards": busy,
        "moe_host_share_of_forwards": round(moe_host / sum(f["end"] - f["start"] for f in fwd), 4),
    }


def movement(src):
    h, f, b = 1280, 896, 2
    ex = 3 * h * f * b
    return {"routed_expert": ex, "routed_per_layer_token": src["top_k"] * ex,
            "routed_per_token": src["n_moe"] * src["top_k"] * ex,
            "shared_per_layer": 3 * h * src["shared_width"] * b,
            "all_routed_weights": src["n_moe"] * src["routed_experts"] * ex,
            "dense_all_experts_per_token": src["n_moe"] * src["routed_experts"] * ex,
            "gate_fp32_weight_copy_per_layer": src["routed_experts"] * h * 4,
            "count_vector": src["routed_experts"] * 8,
            "per_expert_output_bf16": h * b}


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def bf16(x):
    # Round-to-nearest-even of an fp32 value to bfloat16, returned as float.
    u = struct.unpack("I", struct.pack("f", f32(x)))[0]
    u = (u + 0x7FFF + ((u >> 16) & 1)) & 0xFFFF0000
    return struct.unpack("f", struct.pack("I", u))[0]


def synthetic():
    rng = random.Random(64)
    # S1. Batch-one decode dataflow of moe_infer, replayed symbolically.
    ok = 0
    for _ in range(2000):
        ids = rng.sample(range(64), 6)                      # topk_ids row, distinct
        cnt = [ids.count(e) for e in range(64)]            # tokens_per_expert
        idxs = sorted(range(6), key=lambda j: ids[j])      # argsort, no ties possible
        outs = [f"E{e}" for e, c in enumerate(cnt) if c]   # ascending-id loop order
        new_x = [None] * 6
        for pos, slot in enumerate(idxs):                  # new_x[idxs] = outs
            new_x[slot] = outs[pos]
        ok += (set(cnt) <= {0, 1} and sum(cnt) == 6
               and new_x == [f"E{e}" for e in ids])
    # S2. fp32 sum of six products is order sensitive.
    distinct = []
    for _ in range(200):
        v = [f32(bf16(rng.uniform(-4, 4)) * f32(rng.uniform(0, 0.3))) for _ in range(6)]
        sums = set()
        for p in itertools.permutations(v):
            acc = 0.0
            for t in p:
                acc = f32(acc + t)
            sums.add(acc)
        distinct.append(len(sums))
    # S3. One bf16 unit in last place upstream flips a top-6 boundary.
    def top6(h):
        logits = [f32(h[0]), f32(h[1])] + [f32(2.0 + i) for i in range(5)] + [0.0]
        return sorted(range(8), key=lambda i: -logits[i])[:6]
    ulp = 2.0 ** -7
    a = top6([1.0 + ulp, 1.0])
    b = top6([1.0, 1.0 + ulp])
    return {"S1_dataflow_cases_ok": ok, "S1_cases": 2000,
            "S2_vectors_with_order_dependent_sum": sum(1 for d in distinct if d > 1),
            "S2_vectors": len(distinct), "S2_max_distinct_sums_of_720": max(distinct),
            "S3_selection_a": sorted(a), "S3_selection_b": sorted(b),
            "S3_flipped": sorted(a) != sorted(b)}


def main():
    src = source_checks()
    tr = trace_checks()
    syn = synthetic()
    n = tr["window"]["decode_forwards"]
    verdict = {
        "reads_22_source": src["predicted_reads_per_forward"] * n == 22,
        "reads_22_trace": tr["routing_reads"]["count"] == 22,
        "routed_calls_132_source": src["predicted_routed_calls_per_decode_forward"] * n == 132,
        "routed_calls_132_trace": tr["mlp_split"]["routed_in_moe_infer"] == 132,
        "routed_projections_396": tr["routed_projections"] == 396,
        "every_read_six_routed": tr["routed_per_moe_infer"] == {6: 22},
        "no_sync_inside_forward_except_reads": not any(
            "inside_forward" in k for k in tr["other_syncs"]),
        "batch_one_dataflow": syn["S1_dataflow_cases_ok"] == syn["S1_cases"],
        "combine_order_matters": syn["S2_vectors_with_order_dependent_sum"] > 0,
        "one_ulp_selection_flip": syn["S3_flipped"],
    }
    print(json.dumps({"custody": custody(), "source": src, "trace": tr,
                      "movement_bytes": movement(src), "synthetic": syn,
                      "verdict": verdict}, indent=1))


if __name__ == "__main__":
    main()
