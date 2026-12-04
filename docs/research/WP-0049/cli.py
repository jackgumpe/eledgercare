"""WP-0049 command line. CPU commands never import torch or model code; device phases run only via `launch`.

  python -B -s cli.py plan PHASE [--attempt N] [predict options]   # prints plan JSON and its sha256
  python -B -s cli.py launch PHASE [--attempt N] [predict options] # admitted supervisor (Q0 venv python)
  python -B -s cli.py fixtures [--verify]                          # build (or re-render and compare) fixtures
  python -B -s cli.py check                                        # CPU unit contracts
  python -B -s cli.py score --pred RAW.jsonl --truth DIR|FILE [--out FILE]
Predict options: --input DIR --fitted PATH --fitted-sha256 SHA [--selector field-v1]
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DIR, FIELDS, FIXTURES, MAX_NEW_TOKENS, MODEL, MODEL_REVISION, NGRAM_WINDOW, PACKET, PROMPT,
                    Q0_KWARGS, REPO, UUID, VENV_PYTHON, canon, digest, ensure_site, read_json, sha256_bytes,
                    sha256_file, tree_of, write_new)
import depth
import gate
import scorer
import sidecar

CLI = DIR / "cli.py"
PHASES = tuple(gate.PHASES)


def phase_args(ns):
    if ns.phase != "predict":
        return {}
    if not (ns.input and ns.fitted and ns.fitted_sha256):
        raise SystemExit("predict requires --input, --fitted and --fitted-sha256")
    return {"input": str(Path(ns.input).resolve()), "fitted": str(Path(ns.fitted).resolve()),
            "fitted_sha256": ns.fitted_sha256, "selector": ns.selector}


def argv_tail(ns, args):
    tail = [ns.phase, "--attempt", str(ns.attempt)]
    if args:
        tail += ["--input", args["input"], "--fitted", args["fitted"], "--fitted-sha256", args["fitted_sha256"],
                 "--selector", args["selector"]]
    return tail


def inputs_for(phase, args):
    if phase == "predict":
        spec = read_json(Path(args["input"]) / "pages.json")
        return {"pages_json_sha256": sha256_file(Path(args["input"]) / "pages.json"),
                "pages": [{"id": p["id"], "sha256": sha256_file(Path(args["input"]) / p["image"])} for p in spec["pages"]],
                "warmup": "fixtures-v1 train T2-p0 (excluded)"}
    return {"manifest_sha256": sha256_file(FIXTURES / "manifest.json")}


def plan(ns):
    if not 1 <= ns.attempt <= gate.LIMITS["max_attempts"]:
        raise SystemExit("attempt outside 1..3")
    args = phase_args(ns)
    out = gate.run_dir(ns.phase, ns.attempt)
    py = [str(VENV_PYTHON), "-B", "-s", str(CLI)]
    return {"schema": "wp49-plan/1", "packet": PACKET, "phase": ns.phase, "attempt": ns.attempt,
            "candidate_tree": tree_of("HEAD"), "argv": py + ["launch", *argv_tail(ns, args)],
            "worker_argv": py + ["_worker", *argv_tail(ns, args)], "cwd": str(REPO), "output": str(out),
            "model": str(MODEL), "model_revision": MODEL_REVISION, "uuid": UUID, "limits": gate.LIMITS,
            "phase_limits": gate.PHASES[ns.phase], "prompt": PROMPT,
            "kwargs": {**Q0_KWARGS, "max_new_tokens": MAX_NEW_TOKENS, "ngram_window": NGRAM_WINDOW},
            "selectors": depth.SELECTORS, "primary_selector": "field-v1", "recipe": sidecar.RECIPE,
            "inputs": inputs_for(ns.phase, args), "args": args}


def load_truth(path):
    """Accepts a directory of wp49-truth/1 files or one JSON {"pages": {id: {"family", "fields": {L: literal}}}}."""
    path = Path(path)
    if path.is_dir():
        out = {}
        for f in sorted(path.glob("*.json")):
            t = read_json(f)
            out[t["page_id"]] = {"family": t["family"], "fields": {k: v["value"] for k, v in t["fields"].items()},
                                 "blocks": t.get("blocks")}
        return out
    return read_json(path)["pages"]


def box_agreement(raw, blocks):
    got = [b for b in scorer.parse_blocks(raw) if b["box"] is not None]
    diffs = []
    for t in blocks or []:
        match = [b for b in got if b["text"].strip() == t["text"]]
        if len(match) == 1:
            diffs.append([abs(a - b) for a, b in zip(match[0]["box"], t["bbox_norm"])])
    if not diffs:
        return {"matched_blocks": 0}
    return {"matched_blocks": len(diffs), "target_blocks": len(blocks),
            "mean_abs": [sum(d[i] for d in diffs) / len(diffs) for i in range(4)],
            "max_abs": max(max(d) for d in diffs)}


def score(ns):
    truth = load_truth(ns.truth)
    rows = [json.loads(l) for l in Path(ns.pred).read_text(encoding="utf8").splitlines() if l.strip()]
    rows = [r for r in rows if r.get("warm", True) and r["page_id"] in truth]
    groups, details = {}, []
    for r in rows:
        key = f"{r['checkpoint']}|{r['arm']}|{r.get('selector')}|{r.get('label', '')}"
        oc = scorer.field_outcomes(r, truth[r["page_id"]]["fields"])
        groups.setdefault(key, {}).update({(r["page_id"], f): o for f, o in oc.items()})
        details.append({"page": r["page_id"], "group": key, "status": r["status"], "finish": r.get("finish_reason"),
                        "codes": {f: o["code"] for f, o in oc.items()}, "why": {f: o["why"] for f, o in oc.items()},
                        "wall_s": r.get("wall_s"), "n_tokens": r.get("n_tokens"),
                        "final_block_calls": r.get("final_block_calls"),
                        "n_selected": (r.get("depth") or {}).get("n_selected"),
                        "box_agreement": box_agreement(r.get("raw_text") or "", truth[r["page_id"]].get("blocks"))})
    fam = {p: t["family"] for p, t in truth.items()}
    counts = {g: {c: sum(o["code"] == c for o in v.values()) for c in "CXAF"} for g, v in groups.items()}
    contrasts = {}
    names = sorted(groups)
    for a in names:
        for b in names:
            ca, cb = a.split("|"), b.split("|")
            same_ckpt_arm = ca[0] == cb[0] and ca[1] == "stock" and cb[1] in ("repeat", "duplicate")
            fit_effect = ca[1] == cb[1] == "stock" and ca[0] == "theta0-stock" and cb[0] != ca[0]
            if (same_ckpt_arm or fit_effect) and sorted(groups[a]) == sorted(groups[b]):
                contrasts[f"{a} -> {b}"] = scorer.paired(groups[a], groups[b], fam)
    result = {"schema": "wp49-score/1", "pred_sha256": sha256_file(ns.pred), "fields": list(FIELDS),
              "counts": counts, "contrasts": contrasts, "details": details}
    text = json.dumps(result, indent=1, sort_keys=True)
    if ns.out:
        write_new(ns.out, result)
    print(text if not ns.out else json.dumps({"counts": counts, "out": ns.out}, indent=1))


def fixtures(ns):
    import fixtures as fx
    if ns.verify:
        manifest = read_json(FIXTURES / "manifest.json")
        fresh = fx.build(write=False)
        keys = ("page_id", "image_sha256", "rgb_sha256", "truth_sha256", "target_sha256")
        same = [{k: p[k] for k in keys} for p in fresh["pages"]] == [{k: p[k] for k in keys} for p in manifest["pages"]]
        files = all(sha256_file(FIXTURES / p["split"] / (p["page_id"] + ".png")) == p["image_sha256"] and
                    sha256_file(FIXTURES / "truth" / (p["page_id"] + ".json")) == p["truth_sha256"] and
                    sha256_file(FIXTURES / "targets" / (p["page_id"] + ".json")) == p["target_sha256"]
                    for p in manifest["pages"])
        print(json.dumps({"manifest_sha256": sha256_file(FIXTURES / "manifest.json"), "rerender_identical": same,
                          "stored_files_match": files, "pages_json_identical": fresh["pages_json_sha256"] == manifest["pages_json_sha256"]}))
        return
    manifest = fx.build()
    msha = sha256_file(FIXTURES / "manifest.json")
    write_new(DIR / "commitments" / "fixtures.json", fx.public_commitment(manifest, msha))
    print(json.dumps({"manifest_sha256": msha, "pages": len(manifest["pages"])}))


def check(ns):
    import unittest
    suite = unittest.defaultTestLoader.discover(str(DIR / "tests"), top_level_dir=str(DIR / "tests"))
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if res.wasSuccessful() else 1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "launch", "_worker"):
        p = sub.add_parser(name)
        p.add_argument("phase", choices=PHASES)
        p.add_argument("--attempt", type=int, default=1)
        p.add_argument("--input")
        p.add_argument("--fitted")
        p.add_argument("--fitted-sha256")
        p.add_argument("--selector", default="field-v1", choices=sorted(depth.SELECTORS))
    f = sub.add_parser("fixtures")
    f.add_argument("--verify", action="store_true")
    sub.add_parser("check")
    s = sub.add_parser("score")
    s.add_argument("--pred", required=True)
    s.add_argument("--truth", required=True)
    s.add_argument("--out")
    ns = ap.parse_args()
    if ns.cmd == "plan":
        p = plan(ns)
        print(json.dumps({"plan_sha256": digest(p), "plan": p}, indent=1, sort_keys=True))
    elif ns.cmd == "launch":
        p = plan(ns)
        print(json.dumps(gate.supervise(ns.phase, p, p["worker_argv"], Path(p["output"])), indent=1, default=str))
    elif ns.cmd == "_worker":
        import native
        p = plan(ns)
        native.main(ns.phase, p, Path(p["output"]))
    elif ns.cmd == "fixtures":
        ensure_site()
        fixtures(ns)
    elif ns.cmd == "check":
        ensure_site()
        check(ns)
    elif ns.cmd == "score":
        score(ns)


if __name__ == "__main__":
    main()
