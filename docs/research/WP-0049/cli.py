"""WP-0049 command line. CPU commands never import torch or model code; device phases run only via `launch`.

  python -B -s cli.py plan PHASE [--attempt N] [phase flags]   # prints plan JSON and its sha256
  python -B -s cli.py launch PHASE [--attempt N] [phase flags] # admitted supervisor (Q0 venv python)
  python -B -s cli.py fixtures [--verify]                      # build (or re-render and compare) fixtures
  python -B -s cli.py check                                    # CPU unit contracts
  python -B -s cli.py score --pred RAW.jsonl --truth DIR|FILE [--plan PLAN.json] [--label L] [--out FILE]

Phase flags (any flag not listed for a phase is refused):
  smoke | smoke-depth | qualify-stock | qualify-depth      (none)
  fit                                                      refused: completed at c016e92c (runs/fit-01)
  qualify-fitted-depth  --fitted P --fitted-sha256 S --fit-receipt RUN/fit.json
  predict   --input DIR --matrix M --stock-qual RUN/qualify-stock.json
            [--fitted P --fitted-sha256 S --fit-receipt F]   iff M has a fitted checkpoint
            [--depth-qual RUN/qualify-depth.json]            iff M has theta0 depth arms
            [--fitted-depth-qual RUN/qualify-fitted-depth.json]  iff M has fitted depth arms
            [--selector field-v1]                            only with depth arms (default field-v1)
  recheck   --input DIR --page ID --prior-plan RUN/plan.json --prior-freeze FREEZE.json [--scope all|stock]
Matrices: stock, conventional, frozen, fit-and-frozen-depth, fit-and-fitted-depth, full (native.MATRICES).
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
import native
import receipts
import scorer
import sidecar

CLI = DIR / "cli.py"
PHASES = tuple(gate.PHASES)
FLAGS = ("input", "matrix", "selector", "fitted", "fitted_sha256", "fit_receipt", "stock_qual", "depth_qual",
         "fitted_depth_qual", "page", "prior_plan", "prior_freeze", "scope")
PATH_FLAGS = {"input", "fitted", "fit_receipt", "stock_qual", "depth_qual", "fitted_depth_qual", "prior_plan", "prior_freeze"}
RECEIPT_FLAG = {"stock_qual": "stock_qual", "fit_receipt": "fit_receipt", "depth_qual": "depth_qual",
                "fitted_depth_qual": "fitted_depth_qual"}


def given(ns):
    return {f: getattr(ns, f, None) for f in FLAGS if getattr(ns, f, None) is not None}


def refuse(cond, why):
    if cond:
        raise SystemExit(why)


def norm(ns):
    g = given(ns)
    return {k: (str(Path(v).resolve()) if k in PATH_FLAGS else v) for k, v in g.items()}


def bind_receipts(kinds, args, tree):
    out = {}
    for kind in sorted(kinds):
        try:
            out[kind] = receipts.inspect(kind, args[kind], tree, args.get("fitted_sha256"))
        except receipts.ReceiptError as exc:
            raise SystemExit(f"{kind} not admitted: {exc}")
    if "fit_receipt" in out:
        refuse(out["fit_receipt"]["selected"]["path"] != args["fitted"], "--fitted is not the fit receipt's frozen selection")
    return out


def blind_pages(input_dir):
    spec = read_json(Path(input_dir) / "pages.json")
    return {"pages_json_sha256": sha256_file(Path(input_dir) / "pages.json"),
            "pages": [{"id": p["id"], "sha256": sha256_file(Path(input_dir) / p["image"])} for p in spec["pages"]]}


def phase_spec(ns):
    """Validate flags for the phase and return (args, receipts, schedule, inputs, prior, passes)."""
    phase, args, tree = ns.phase, norm(ns), tree_of("HEAD")
    allowed = {"smoke": set(), "smoke-depth": set(), "qualify-stock": set(), "qualify-depth": set(), "fit": set(),
               "qualify-fitted-depth": {"fitted", "fitted_sha256", "fit_receipt"},
               "predict": {"input", "matrix", "selector", "fitted", "fitted_sha256", "fit_receipt", "stock_qual",
                           "depth_qual", "fitted_depth_qual"},
               "recheck": {"input", "page", "prior_plan", "prior_freeze", "scope"}}[phase]
    extra = sorted(set(args) - allowed)
    refuse(bool(extra), f"{phase} does not accept: {', '.join('--' + e.replace('_', '-') for e in extra)}")
    refuse(phase == "fit", "fit completed at c016e92c (runs/fit-01, selected k=8 e66457db...); no rerun or reselection")
    manifest = {"manifest_sha256": sha256_file(FIXTURES / "manifest.json")}
    if phase in ("smoke", "smoke-depth", "qualify-stock", "qualify-depth"):
        return {}, {}, None, manifest, None, gate.PHASES[phase]["passes"]
    if phase == "qualify-fitted-depth":
        refuse(set(args) != allowed, "qualify-fitted-depth requires --fitted, --fitted-sha256 and --fit-receipt")
        return args, bind_receipts({"fit_receipt"}, args, tree), None, manifest, None, gate.PHASES[phase]["passes"]
    if phase == "predict":
        refuse(not {"input", "matrix", "stock_qual"} <= set(args), "predict requires --input, --matrix and --stock-qual")
        refuse(args["matrix"] not in native.MATRICES, f"unknown matrix; one of {sorted(native.MATRICES)}")
        need = native.matrix_receipts(args["matrix"])
        fitted = "fit_receipt" in need
        want = {"input", "matrix", "stock_qual"} | (need - {"stock_qual"}) | ({"fitted", "fitted_sha256"} if fitted else set())
        has_depth = bool(native.MATRICES[args["matrix"]]["depth"])
        if has_depth:
            want.add("selector")
            args.setdefault("selector", "field-v1")
        refuse(set(args) != want, f"matrix {args['matrix']} requires exactly: {', '.join(sorted('--' + w.replace('_', '-') for w in want))}")
        bound = bind_receipts(need, args, tree)
        inputs = blind_pages(args["input"])
        refuse(len(inputs["pages"]) != native.BLIND_PAGES, f"the main schedule requires all {native.BLIND_PAGES} committed pages")
        inputs["warmup"] = "fixtures-v2 train T2-p0 (excluded)"
        sched = native.schedule(args["matrix"], [p["id"] for p in inputs["pages"]])
        return args, bound, sched, inputs, None, 1 + len(sched)
    # recheck
    refuse(not {"input", "page", "prior_plan", "prior_freeze"} <= set(args),
           "recheck requires --input, --page, --prior-plan and --prior-freeze")
    args.setdefault("scope", "all")
    refuse(args["scope"] not in ("all", "stock"), "scope must be all or stock")
    prior = read_json(args["prior_plan"])
    refuse(prior.get("phase") != "predict" or prior.get("packet") != PACKET, "prior plan is not this packet's predict plan")
    pa = prior["args"]
    refuse(pa["input"] != args["input"], "recheck input differs from the primary predict input")
    first = prior["inputs"]["pages"][0]
    refuse(args["page"] != first["id"], "recheck page must be the first committed page of the primary schedule")
    inputs = blind_pages(args["input"])
    refuse(inputs["pages_json_sha256"] != prior["inputs"]["pages_json_sha256"], "pages.json changed since the primary plan")
    page = next((p for p in inputs["pages"] if p["id"] == args["page"]), None)
    refuse(page != first, "recheck page bytes differ from the primary commitment")
    inherited = {k: pa[k] for k in ("matrix", "selector", "fitted", "fitted_sha256", "fit_receipt", "stock_qual",
                                    "depth_qual", "fitted_depth_qual") if k in pa}
    args.update(inherited)
    bound = bind_receipts(native.matrix_receipts(pa["matrix"]), args, tree)
    try:
        freeze = receipts.freeze_receipt(args["prior_freeze"])
    except receipts.ReceiptError as exc:
        raise SystemExit(str(exc))
    sched = native.schedule(pa["matrix"], [args["page"]], scope=args["scope"])
    prior_bind = {"prior_plan": {"path": args["prior_plan"], "sha256": sha256_file(args["prior_plan"]),
                                 "plan_sha256": digest(prior)}, "prior_freeze": freeze}
    return args, bound, sched, {"pages": [page], "warmup": "fixtures-v2 train T2-p0 (excluded)"}, prior_bind, 1 + len(sched)


def argv_tail(ns):
    tail = [ns.phase, "--attempt", str(ns.attempt)]
    for f, v in norm(ns).items():
        tail += ["--" + f.replace("_", "-"), v]
    return tail


def plan(ns):
    if not 1 <= ns.attempt <= gate.LIMITS["max_attempts"]:
        raise SystemExit("attempt outside 1..3")
    args, bound, sched, inputs, prior, passes = phase_spec(ns)
    limits = dict(gate.PHASES[ns.phase], passes=passes)
    if ns.phase in ("predict", "recheck"):
        limits["wall_s"] = gate.blind_wall(passes, ns.phase)
    refuse(passes > gate.PHASES[ns.phase]["passes"], "schedule exceeds the phase pass ceiling")
    out = gate.run_dir(ns.phase, ns.attempt)
    py = [str(VENV_PYTHON), "-B", "-s", str(CLI)]
    p = {"schema": "wp49-plan/2", "packet": PACKET, "phase": ns.phase, "attempt": ns.attempt,
         "candidate_tree": tree_of("HEAD"), "argv": py + ["launch", *argv_tail(ns)],
         "worker_argv": py + ["_worker", *argv_tail(ns)], "cwd": str(REPO), "output": str(out),
         "model": str(MODEL), "model_revision": MODEL_REVISION, "uuid": UUID, "limits": gate.LIMITS,
         "phase_limits": limits, "packet_caps": gate.PACKET_CAPS, "prompt": PROMPT,
         "kwargs": {**Q0_KWARGS, "max_new_tokens": MAX_NEW_TOKENS, "ngram_window": NGRAM_WINDOW},
         "selectors": depth.SELECTORS, "max_selected": depth.MAX_SELECTED, "primary_selector": "field-v1",
         "recipe": sidecar.RECIPE, "inputs": inputs, "args": args, "receipts": bound,
         "schedule": [list(x) for x in sched] if sched is not None else None}
    if prior is not None:
        p["prior"] = prior
    return p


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


CK_NAME = {"theta0": "theta0-stock", "fitted": "fitted"}


def score_rows(rows, truth, plan_obj=None, label=None):
    """Outcomes for every scheduled (page, checkpoint, arm). With a plan, a scheduled row that is missing or
    duplicated scores F on both fields (never dropped from the denominator)."""
    groups, details = {}, []
    if plan_obj is not None:
        label = label or ("RC" if plan_obj["phase"] == "recheck" else "H")
        rows = [r for r in rows if r.get("label") == label]
        for pid, c, arm in plan_obj["schedule"]:
            hit = [r for r in rows if r["page_id"] == pid and r["checkpoint"] == CK_NAME[c] and r["arm"] == arm]
            key = f"{CK_NAME[c]}|{arm}"
            if len(hit) == 1:
                oc = scorer.field_outcomes(hit[0], truth[pid]["fields"])
            else:
                why = "missing_row" if not hit else "duplicated_row"
                oc = {f: {"code": "F", "value": None, "why": why} for f in FIELDS}
            groups.setdefault(key, {}).update({(pid, f): o for f, o in oc.items()})
            r = hit[0] if len(hit) == 1 else {}
            details.append({"page": pid, "group": key, "status": r.get("status", "missing"), "finish": r.get("finish_reason"),
                            "codes": {f: o["code"] for f, o in oc.items()}, "why": {f: o["why"] for f, o in oc.items()},
                            "wall_s": r.get("wall_s"), "n_tokens": r.get("n_tokens"),
                            "final_block_calls": r.get("final_block_calls"),
                            "n_selected": (r.get("depth") or {}).get("n_selected")})
        return groups, details, rows
    rows = [r for r in rows if r.get("warm", True) and r["page_id"] in truth and (label is None or r.get("label") == label)]
    for r in rows:
        key = f"{r['checkpoint']}|{r['arm']}|{r.get('selector')}|{r.get('label', '')}"
        oc = scorer.field_outcomes(r, truth[r["page_id"]]["fields"])
        if any(k[0] == r["page_id"] for k in groups.get(key, {})):
            raise SystemExit(f"duplicate row for {key} {r['page_id']}; filter with --label")
        groups.setdefault(key, {}).update({(r["page_id"], f): o for f, o in oc.items()})
        details.append({"page": r["page_id"], "group": key, "status": r["status"], "finish": r.get("finish_reason"),
                        "codes": {f: o["code"] for f, o in oc.items()}, "why": {f: o["why"] for f, o in oc.items()},
                        "wall_s": r.get("wall_s"), "n_tokens": r.get("n_tokens"),
                        "final_block_calls": r.get("final_block_calls"),
                        "n_selected": (r.get("depth") or {}).get("n_selected"),
                        "box_agreement": box_agreement(r.get("raw_text") or "", truth[r["page_id"]].get("blocks"))})
    return groups, details, rows


def contrasts_for(groups, fam, parity):
    out = {}
    split = {g: g.split("|") for g in groups}
    stock = {s[0]: g for g, s in split.items() if s[1] == "stock"}
    for g, s in split.items():
        ck, arm = s[0], s[1]
        if arm == "stock" and ck != "theta0-stock" and "theta0-stock" in stock and len(s) == len(split[stock["theta0-stock"]]):
            out[f"{stock['theta0-stock']} -> {g}"] = {"role": "fit effect (stock depth)", **scorer.paired(groups[stock["theta0-stock"]], groups[g], fam)}
    for ck in stock:
        dup = next((g for g, s in split.items() if s[0] == ck and s[1] == "duplicate"), None)
        rep = next((g for g, s in split.items() if s[0] == ck and s[1] == "repeat"), None)
        p = (parity.get("checkpoints") or {}).get(ck, {})
        interp = p.get("repeat_interpretable") is True
        if dup:
            out[f"{stock[ck]} -> {dup}"] = {"role": "implementation parity (must be identical)", **scorer.paired(groups[stock[ck]], groups[dup], fam)}
        if dup and rep:
            out[f"{dup} -> {rep}"] = {"role": "primary repeat contrast (compute matched)", "interpretable": interp,
                                      "status": "interpretable" if interp else "NOT INTERPRETABLE (duplicate parity failed or zero selections)",
                                      **scorer.paired(groups[dup], groups[rep], fam)}
        if rep:
            out[f"{stock[ck]} -> {rep}"] = {"role": "secondary repeat vs stock", "interpretable": interp,
                                            **scorer.paired(groups[stock[ck]], groups[rep], fam)}
    return out


def score(ns):
    truth = load_truth(ns.truth)
    rows = [json.loads(l) for l in Path(ns.pred).read_text(encoding="utf8").splitlines() if l.strip()]
    plan_obj = read_json(ns.plan) if ns.plan else None
    groups, details, used = score_rows(rows, truth, plan_obj, ns.label)
    fam = {p: t["family"] for p, t in truth.items()}
    counts = {g: {c: sum(o["code"] == c for o in v.values()) for c in "CXAF"} for g, v in groups.items()}
    parity = native.parity_summary([r for r in used if r.get("label") not in ("warmup",)])
    result = {"schema": "wp49-score/2", "pred_sha256": sha256_file(ns.pred), "fields": list(FIELDS),
              "plan_sha256": digest(plan_obj) if plan_obj else None, "counts": counts, "parity": parity,
              "contrasts": contrasts_for(groups, fam, parity) if plan_obj else
              {f"{a} -> {b}": scorer.paired(groups[a], groups[b], fam) for a in sorted(groups) for b in sorted(groups)
               if a != b and a.split("|")[1] == "stock" and sorted(groups[a]) == sorted(groups[b])
               and (a.split("|")[0] == b.split("|")[0] or b.split("|")[1] == "stock")},
              "details": details}
    if ns.out:
        write_new(ns.out, result)
    print(json.dumps(result, indent=1, sort_keys=True) if not ns.out else json.dumps({"counts": counts, "out": ns.out}, indent=1))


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


def parser():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "launch", "_worker"):
        p = sub.add_parser(name)
        p.add_argument("phase", choices=PHASES)
        p.add_argument("--attempt", type=int, default=1)
        for f in FLAGS:
            p.add_argument("--" + f.replace("_", "-"), dest=f, default=None)
    f = sub.add_parser("fixtures")
    f.add_argument("--verify", action="store_true")
    sub.add_parser("check")
    s = sub.add_parser("score")
    s.add_argument("--pred", required=True)
    s.add_argument("--truth", required=True)
    s.add_argument("--plan")
    s.add_argument("--label")
    s.add_argument("--out")
    return ap


def main():
    ns = parser().parse_args()
    if ns.cmd == "plan":
        p = plan(ns)
        print(json.dumps({"plan_sha256": digest(p), "plan": p}, indent=1, sort_keys=True))
    elif ns.cmd == "launch":
        p = plan(ns)
        print(json.dumps(gate.supervise(ns.phase, p, p["worker_argv"], Path(p["output"])), indent=1, default=str))
    elif ns.cmd == "_worker":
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
