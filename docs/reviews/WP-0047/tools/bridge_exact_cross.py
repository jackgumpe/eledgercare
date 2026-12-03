"""Review the author's exact-value XB1 appendix (64bc9894) through its normal offline entries.

eld-rd-reviewer, post-exposure. Runs, from the verified export:
  A. the author's builder --verify, eval-suite (own cases and plans), verify-regression-default-false-p,
     and eval-claude-challenge on the reviewer's 17 pre-opening bridge truths;
  B. the reviewer's 19 independently authored controls (prerun/bridge-exact-controls.json), one
     `bridge_exact.py eval-one` call each, with the reviewer's own reference plans;
  C. the r2 DEFAULT-predicate contrast (eval-offline without predicates) on XB1b and EC11;
  D. the comparison with fixtures/bridge-expected.json (pre-opening; unchanged and not retuned).
    python -I -S -B bridge_exact_cross.py --export <dir> --work <new dir> --out <file>
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
PY = [sys.executable, "-I", "-S", "-B"]


def run(argv, cwd=None):
    p = subprocess.run(PY + argv, capture_output=True, text=True, encoding="utf-8", timeout=120, cwd=cwd)
    return p.returncode, p.stdout, p.stderr


def norm(keys):
    out = set()
    for k in keys:
        for suf in (".stage1a_endpoint", ".stage2_endpoint"):
            if k.endswith(suf):
                k = k[: -len(suf)]
        out.add(k.replace(".undeclared_predicate", ".predicate"))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root = Path(a.export)
    be = root / "docs" / "research" / "WP-0047" / "bridge-exact"
    r2 = root / "docs" / "research" / "WP-0047" / "r2"
    work = Path(a.work)
    work.mkdir(exist_ok=False)
    rep = {"schema": "wp47-claude-bridge-exact-review/1", "author_entries": {}}
    # A. author entries
    A = rep["author_entries"]
    c, o, e = run([str(be / "build_bridge_exact_artifacts.py"), "--verify"], cwd=str(root))
    A["build_verify"] = {"exit": c, "stdout_tail": o[-400:], "stderr_tail": e[-400:]}
    c, o, e = run([str(be / "bridge_exact.py"), "eval-suite", "--cases", str(be / "bridge-exact-cases.json"),
                   "--reference-plan", str(be / "reference-plan-offline.json"), "--expected",
                   str(be / "bridge-exact-expected.json"), "--out", str(work / "author-suite.json")])
    s = json.loads((work / "author-suite.json").read_bytes()) if (work / "author-suite.json").is_file() else {}
    A["eval_suite"] = {"exit": c, "cases_total": s.get("cases_total"), "expected_matches": s.get("expected_matches"),
                       "mismatch_ids": s.get("mismatch_ids"), "verdict_counts": s.get("verdict_counts"), "stderr_tail": e[-400:]}
    c, o, e = run([str(be / "bridge_exact.py"), "verify-regression-default-false-p", "--wp46-cases",
                   str(root / "docs/reviews/WP-0046/final/challenges/final-cases.json"), "--wp46-expected",
                   str(root / "docs/reviews/WP-0046/final/expectations/final-expected.json"), "--out", str(work / "author-regression.json")])
    A["verify_regression"] = {"exit": c, **(json.loads((work / "author-regression.json").read_bytes())
                                            if (work / "author-regression.json").is_file() else {"stderr_tail": e[-400:]})}
    c, o, e = run([str(be / "bridge_exact.py"), "eval-claude-challenge", "--claude-cases", str(REV / "fixtures" / "bridge-cases.json"),
                   "--claude-expected", str(REV / "fixtures" / "bridge-expected.json"), "--reference-plan",
                   str(be / "reference-plan-offline.json"), "--out", str(work / "author-claude-challenge.json")])
    cc = json.loads((work / "author-claude-challenge.json").read_bytes()) if (work / "author-claude-challenge.json").is_file() else {}
    A["eval_claude_challenge"] = {"exit": c, "cases_total": cc.get("cases_total"), "verdict_agreement": cc.get("verdict_agreement"),
                                  "full_agreement": cc.get("full_agreement"), "disagreements": cc.get("disagreements"),
                                  "xb1b_contrast": cc.get("xb1b_contrast"), "stderr_tail": e[-400:]}
    # B. reviewer controls via eval-one
    ctl = json.loads((REV / "prerun" / "bridge-exact-controls.json").read_bytes())
    rows, agree = {}, 0
    for cid, case in ctl["cases"].items():
        cf = work / f"{cid}.case.json"
        cf.write_text(json.dumps({"case_id": cid, "input": case["input"]}), encoding="utf-8")
        argv = [str(be / "bridge_exact.py"), "eval-one", "--case", str(cf), "--out", str(work / f"{cid}.result.json")]
        plan = ctl["plans"][case["plan"]]
        if plan:
            argv += ["--reference-plan", str(REV / "prerun" / plan)]
        if case.get("plan_sha256"):
            argv += ["--reference-plan-sha256", case["plan_sha256"]]
        c, o, e = run(argv)
        want = case["expected"]
        rf = work / f"{cid}.result.json"
        if want.get("refused"):
            ok = c != 0 and not rf.is_file()
            rows[cid] = {"exit": c, "refused": not rf.is_file(), "agree": ok, "stderr_tail": e.strip().splitlines()[-1:] if e else []}
        else:
            got = json.loads(rf.read_bytes()) if rf.is_file() else {}
            g = {"verdict": got.get("verdict"), "conflict_keys": got.get("conflict_keys"), "missing_keys": got.get("missing_keys")}
            ok = g == {k: want[k] for k in ("verdict", "conflict_keys", "missing_keys")}
            rows[cid] = {"exit": c, "observed": g, "expected": {k: want[k] for k in ("verdict", "conflict_keys", "missing_keys")}, "agree": ok}
        agree += ok
    rep["reviewer_controls"] = {"total": len(rows), "agree": agree, "rows": rows}
    # C. r2 default contrast (no explicit predicates)
    bc = json.loads((REV / "fixtures" / "bridge-cases.json").read_bytes())["cases"]["XB1b_wrong_stage2_endpoint"]
    probes = [{"case_id": "DEF_XB1b", "kind": "bridge_delta", "input": {"Plan_2": True, "Rev_2": True,
               "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "preflight": bc["preflight"], "stage2": bc["stage2"]}},
              {"case_id": "DEF_EC11", "kind": "bridge_delta", "input": {k: v for k, v in ctl["cases"]["EC11_guard_kept_stdlib_late"]["input"].items()}}]
    pf = work / "default-probes.json"
    pf.write_text(json.dumps({"cases": probes}), encoding="utf-8")
    c, o, e = run([str(r2 / "stage1a_scorer.py"), "eval-offline", "--cases", str(pf), "--out", str(work / "default-probes.result.json")])
    dres = json.loads((work / "default-probes.result.json").read_bytes())["results"]
    rep["r2_default_contrast"] = {r["case_id"]: {"verdict": r["result"]["verdict"], "conflicts": r["result"]["conflict_keys"],
                                                 "missing": r["result"]["missing_keys"]} for r in dres}
    # D. pre-opening expectation comparison (unchanged)
    exp = json.loads((REV / "fixtures" / "bridge-expected.json").read_bytes())["results"]
    cmpd = {}
    for cid, want in exp.items():
        got = (cc.get("cases") or {}).get(cid, {})
        cmpd[cid] = {"pre_opening_verdict": want["verdict"], "bridge_exact_verdict": got.get("bridge_exact_verdict"),
                     "verdict_agree": got.get("bridge_exact_verdict") == want["verdict"],
                     "keys_agree": got.get("bridge_exact_conflicts") == norm(want["conflict_keys"])
                     and got.get("bridge_exact_missing") == norm(want["missing_keys"])}
    rep["pre_opening_comparison"] = {"total": len(cmpd), "verdict_agree": sum(v["verdict_agree"] for v in cmpd.values()),
                                     "full_agree": sum(v["verdict_agree"] and v["keys_agree"] for v in cmpd.values()),
                                     "differences": {k: v for k, v in cmpd.items() if not (v["verdict_agree"] and v["keys_agree"])},
                                     "expectations_sha256": hashlib.sha256((REV / "fixtures" / "bridge-expected.json").read_bytes()).hexdigest()}
    Path(a.out).write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"build": A["build_verify"]["exit"], "suite": [A["eval_suite"]["expected_matches"], A["eval_suite"]["cases_total"]],
                      "regression_all_verified": A["verify_regression"].get("all_verified"),
                      "claude_challenge_full": [A["eval_claude_challenge"]["full_agreement"], A["eval_claude_challenge"]["cases_total"]],
                      "reviewer_controls": [agree, len(rows)], "default_contrast": {k: v["verdict"] for k, v in rep["r2_default_contrast"].items()},
                      "pre_opening": [rep["pre_opening_comparison"]["full_agree"], rep["pre_opening_comparison"]["total"]]}))
    for cid, r in rows.items():
        if not r["agree"]:
            print("CONTROL-DIFF", cid, json.dumps(r)[:700])


if __name__ == "__main__":
    main()
