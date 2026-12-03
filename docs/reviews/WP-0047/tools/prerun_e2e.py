"""Pre-run end-to-end comparison on synthetic raw runs (no live unit, no Q0 child).

eld-rd-reviewer, post-exposure. For each variant, the script:
  1. builds a raw run dir (raw_fixtures.py);
  2. runs the AUTHOR's normal entry `stage1a_scorer.py score-run` from the verified export;
  3. runs the reviewer's adapter (adapt_gemini.py) and checker (check.py) through their normal entries;
  4. compares both against prerun/raw-expected.json.
Every subprocess uses the base interpreter with -I -S -B.
    python -I -S -B prerun_e2e.py --roots <private roots.json> --export <dir> --intake <file> --work <new dir> --out <file>
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
PY = [sys.executable, "-I", "-S", "-B"]
VARIANTS = ["as_frozen", "repaired", "wrongcause", "old_profile_u01"]


def run(argv):
    p = subprocess.run(PY + argv, capture_output=True, text=True, encoding="utf-8", timeout=300)
    return p.returncode, p.stdout, p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", required=True)
    ap.add_argument("--export", required=True)
    ap.add_argument("--intake", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(exist_ok=False)
    src = Path(a.export) / "docs" / "research" / "WP-0047"
    manifest_sha = __import__("hashlib").sha256((src / "source-manifest.json").read_bytes()).hexdigest()
    adm = work / "admission.json"
    run([str(HERE / "admission.py"), "--source-dir", str(src), "--plan-sha", manifest_sha, "--intake", a.intake,
         "--out", str(adm)])
    exp = json.loads((REV / "prerun" / "raw-expected.json").read_bytes())
    report = {"schema": "wp47-claude-prerun-e2e/1", "variants": {}}
    for v in VARIANTS:
        rd = work / f"run-{v}"
        code, so, se = run([str(HERE / "raw_fixtures.py"), "--roots", a.roots, "--export", a.export, "--variant", v,
                            "--out", str(rd)])
        rec = {"build_exit": code}
        ac, ao, ae = run([str(src / "stage1a_scorer.py"), "score-run", "--roots", a.roots, "--run-dir", str(rd),
                          "--out", str(work / f"author-{v}.json")])
        rec["author_exit"] = ac
        if (work / f"author-{v}.json").is_file():
            ar = json.loads((work / f"author-{v}.json").read_bytes())
            rec["author"] = {"unit_verdicts": ar["observed_unit_verdicts"],
                             "conflicts": {u: s["conflict_keys"] for u, s in ar["units"].items()},
                             "missing": {u: s["missing_keys"] for u, s in ar["units"].items()},
                             "per_unit_verdict_matches_expected": ar["per_unit_verdict_matches_expected"],
                             "route_qualified_stage1a": ar["route_qualified_stage1a"]}
        else:
            rec["author_stderr_tail"] = ae[-1500:]
        od = work / f"obs-{v}"
        c1, o1, e1 = run([str(HERE / "adapt_gemini.py"), "--run-dir", str(rd), "--roots", a.roots, "--profile",
                          str(REV / "expectations" / "profile.json"), "--admission", str(adm), "--intake-pre", a.intake,
                          "--intake-post", a.intake, "--source-dir", str(src), "--out", str(od)])
        rec["adapter_exit"] = c1
        if c1 == 0:
            obs = []
            for f in sorted(od.glob("*.json")):
                if f.name != "adapter-index.json":
                    obs += ["--obs", str(f)]
            c2, o2, e2 = run([str(HERE / "check.py"), "--profile", str(REV / "expectations" / "profile.json"),
                              "--controls", str(REV / "expectations" / "units.json")] + obs + ["--out", str(work / f"check-{v}.json")])
            rec["check_exit"] = c2
            if c2 == 0:
                cr = json.loads((work / f"check-{v}.json").read_bytes())
                rec["reviewer"] = {"unit_verdicts": {u["unit"]: u["verdict"] for u in cr["units"]},
                                   "conflicts": {u["unit"]: u["conflict_keys"] for u in cr["units"]},
                                   "missing": {u["unit"]: u["missing_keys"] for u in cr["units"]},
                                   "control_records": {k: x["status"] for k, x in cr["route"]["control_records"].items()},
                                   "route_verdict": cr["route"]["stage1a_route_verdict"]}
            else:
                rec["check_stderr_tail"] = e2[-1500:]
            rec["adapter_index"] = json.loads((od / "adapter-index.json").read_bytes())
        else:
            rec["adapter_stderr_tail"] = e1[-1500:]
        # comparison with frozen expectations
        cmp = {}
        ea, er = exp["author_scorer"][v], exp["reviewer_checker"][v]
        if "author" in rec:
            A = rec["author"]
            cmp["author_unit_verdicts"] = A["unit_verdicts"] == ea["unit_verdicts"]
            cmp["author_route"] = A["route_qualified_stage1a"] == ea["route_qualified_stage1a"]
            if "per_unit_verdict_matches_expected" in ea:
                cmp["author_matches_field"] = A["per_unit_verdict_matches_expected"] == ea["per_unit_verdict_matches_expected"]
            for u, keys in ea.get("must_include_conflicts", {}).items():
                cmp[f"author_must_include_{u}"] = set(keys) <= set(A["conflicts"].get(u, []))
            for u, keys in ea.get("exact_conflicts", {}).items():
                cmp[f"author_exact_{u}"] = sorted(A["conflicts"].get(u, [])) == sorted(keys)
        if "reviewer" in rec:
            R = rec["reviewer"]
            if "unit_verdicts" in er:
                cmp["reviewer_unit_verdicts"] = all(R["unit_verdicts"].get(u) == w for u, w in er["unit_verdicts"].items())
            if "control_records" in er:
                cmp["reviewer_control_records"] = R["control_records"] == er["control_records"]
            cmp["reviewer_route"] = R["route_verdict"] == er["route_verdict"]
            if "exact_u01" in er:
                # sorted comparison (fixed after prerun-e2e-01 compared emission order with a sorted list)
                cmp["reviewer_exact_u01"] = (sorted(R["conflicts"]["u01"]) == sorted(er["exact_u01"]["conflict_keys"])
                                             and sorted(R["missing"]["u01"]) == sorted(er["exact_u01"]["missing_keys"]))
            if "must_include_u01" in er:
                cmp["reviewer_must_include_u01"] = set(er["must_include_u01"]) <= set(R["conflicts"]["u01"])
        rec["comparison"] = cmp
        rec["all_expected"] = bool(cmp) and all(cmp.values())
        report["variants"][v] = rec
    report["summary"] = {v: report["variants"][v]["all_expected"] for v in VARIANTS}
    Path(a.out).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report["summary"]))
    for v in VARIANTS:
        bad = {k: x for k, x in report["variants"][v].get("comparison", {}).items() if not x}
        if bad or not report["variants"][v]["all_expected"]:
            print("DIFF", v, json.dumps(bad), json.dumps({k: report["variants"][v].get(k) for k in
                  ("author_stderr_tail", "adapter_stderr_tail", "check_stderr_tail") if k in report["variants"][v]})[:1500])


if __name__ == "__main__":
    main()
