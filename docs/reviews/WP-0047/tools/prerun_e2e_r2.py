"""r2 pre-run end-to-end comparison on synthetic raw runs (no live unit, no Q0 child).

eld-rd-reviewer, post-exposure. For each r2 variant: build the raw run (raw_fixtures_r2.py), run the
AUTHOR's normal entry `score-run` from the verified export, run the reviewer's adapter and check.py,
and compare both with prerun/raw-expected-r2.json (frozen before this script ran).
    python -I -S -B prerun_e2e_r2.py --roots <roots.json> --export <dir> --source-rel <rel> --intake <file> \
        --admission <file> --work <new dir> --out <file>
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
PY = [sys.executable, "-I", "-S", "-B"]


def run(argv):
    p = subprocess.run(PY + argv, capture_output=True, text=True, encoding="utf-8", timeout=300)
    return p.returncode, p.stdout, p.stderr


def main():
    ap = argparse.ArgumentParser()
    for k in ("roots", "export", "source-rel", "intake", "admission", "work", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(exist_ok=False)
    src = Path(a.export) / a.source_rel
    exp = json.loads((REV / "prerun" / "raw-expected-r2.json").read_bytes())["variants"]
    report = {"schema": "wp47-claude-prerun-e2e-r2/1", "variants": {}}
    for v, want in exp.items():
        rd = work / f"run-{v}"
        rec = {}
        rec["build_exit"] = run([str(HERE / "raw_fixtures_r2.py"), "--roots", a.roots, "--export", a.export,
                                 "--source-rel", a.source_rel, "--variant", v, "--out", str(rd)])[0]
        ac, _, ae = run([str(src / "stage1a_scorer.py"), "score-run", "--roots", a.roots, "--run-dir", str(rd),
                         "--out", str(work / f"author-{v}.json")])
        rec["author_exit"] = ac
        if (work / f"author-{v}.json").is_file():
            ar = json.loads((work / f"author-{v}.json").read_bytes())
            rec["author"] = {"unit_verdicts": ar["observed_unit_verdicts"],
                             "conflicts": {u: s.get("conflict_keys") for u, s in ar["units"].items()},
                             "missing": {u: s.get("missing_keys") for u, s in ar["units"].items()},
                             "control_records": {u: c["status"] for u, c in ar["control_records"].items()},
                             "route_qualified_stage1a": ar["route_qualified_stage1a"],
                             "scoring_errors": ar.get("scoring_errors")}
        else:
            rec["author_stderr_tail"] = ae[-1500:]
        od = work / f"obs-{v}"
        c1, _, e1 = run([str(HERE / "adapt_gemini.py"), "--run-dir", str(rd), "--roots", a.roots, "--profile",
                         str(REV / "expectations" / "profile.json"), "--admission", a.admission, "--intake-pre", a.intake,
                         "--intake-post", a.intake, "--source-dir", str(src), "--out", str(od)])
        rec["adapter_exit"] = c1
        if c1 == 0:
            obs = []
            for f in sorted(od.glob("*.json")):
                if f.name != "adapter-index.json":
                    obs += ["--obs", str(f)]
            c2, _, e2 = run([str(HERE / "check.py"), "--profile", str(REV / "expectations" / "profile.json"),
                             "--controls", str(REV / "expectations" / "units.json")] + obs + ["--out", str(work / f"check-{v}.json")])
            rec["check_exit"] = c2
            cr = json.loads((work / f"check-{v}.json").read_bytes())
            rec["reviewer"] = {"unit_verdicts": {u["unit"]: u["verdict"] for u in cr["units"]},
                               "conflicts": {u["unit"]: u["conflict_keys"] for u in cr["units"]},
                               "missing": {u["unit"]: u["missing_keys"] for u in cr["units"]},
                               "control_records": {k: x["status"] for k, x in cr["route"]["control_records"].items()},
                               "route_verdict": cr["route"]["stage1a_route_verdict"]}
            rec["adapter_index"] = json.loads((od / "adapter-index.json").read_bytes())
        else:
            rec["adapter_stderr_tail"] = e1[-1500:]
        cmp = {}
        A, R = rec.get("author"), rec.get("reviewer")
        wa, wr = want["author"], want["reviewer"]
        if A:
            if "unit_verdicts" in wa:
                cmp["author_unit_verdicts"] = A["unit_verdicts"] == wa["unit_verdicts"]
            if "u01_verdict" in wa:
                cmp["author_u01_verdict"] = A["unit_verdicts"].get("u01") == wa["u01_verdict"]
            if "control_records" in wa:
                cmp["author_control_records"] = A["control_records"] == wa["control_records"]
            cmp["author_route"] = A["route_qualified_stage1a"] == wa["route_qualified_stage1a"]
            if "u01_must_include" in wa:
                cmp["author_u01_must_include"] = set(wa["u01_must_include"]) <= set(A["conflicts"].get("u01") or [])
            if "u01_conflicts_exact" in wa:
                cmp["author_u01_conflicts_exact"] = sorted(A["conflicts"].get("u01") or []) == sorted(wa["u01_conflicts_exact"])
            if "u01_missing_exact" in wa:
                cmp["author_u01_missing_exact"] = sorted(A["missing"].get("u01") or []) == sorted(wa["u01_missing_exact"])
        else:
            cmp["author_ran"] = False
        if R:
            if "unit_verdicts" in wr:
                cmp["reviewer_unit_verdicts"] = R["unit_verdicts"] == wr["unit_verdicts"]
            if "u01_verdict" in wr:
                cmp["reviewer_u01_verdict"] = R["unit_verdicts"].get("u01") == wr["u01_verdict"]
            if "control_records" in wr:
                cmp["reviewer_control_records"] = R["control_records"] == wr["control_records"]
            cmp["reviewer_route"] = R["route_verdict"] == wr["route_verdict"]
            if "u01_must_include" in wr:
                cmp["reviewer_u01_must_include"] = set(wr["u01_must_include"]) <= set(R["conflicts"]["u01"])
            if "u01_conflicts_exact" in wr:
                cmp["reviewer_u01_conflicts_exact"] = sorted(R["conflicts"]["u01"]) == sorted(wr["u01_conflicts_exact"])
            if "u01_missing" in wr:
                cmp["reviewer_u01_missing_exact"] = sorted(R["missing"]["u01"]) == sorted(wr["u01_missing"])
        else:
            cmp["reviewer_ran"] = False
        rec["comparison"] = cmp
        rec["all_expected"] = bool(cmp) and all(cmp.values())
        report["variants"][v] = rec
    report["summary"] = {v: r["all_expected"] for v, r in report["variants"].items()}
    Path(a.out).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report["summary"]))
    for v, r in report["variants"].items():
        if not r["all_expected"]:
            print("DIFF", v, json.dumps({k: x for k, x in r["comparison"].items() if not x}),
                  json.dumps({k: r.get(k) for k in ("author_stderr_tail", "adapter_stderr_tail") if k in r})[:1200])


if __name__ == "__main__":
    main()
