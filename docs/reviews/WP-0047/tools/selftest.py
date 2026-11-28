"""Run check.py and bridge.py through their normal CLI entries on the frozen fixtures and compare
with the hand-frozen expectations. eld-rd-reviewer.

    python -I -S -B selftest.py --work <new private dir> --out ../results/selftest.json
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
PY = [sys.executable, "-I", "-S", "-B"]


def run(args):
    p = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout.strip(), p.stderr.strip()[-2000:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=False)
    profile = REV / "expectations" / "profile.json"
    units = REV / "expectations" / "units.json"
    exp = json.loads((REV / "fixtures" / "expected.json").read_bytes())
    report = {"schema": "wp47-claude-selftest/1", "cases": {}, "routes": {}, "bridge": {}}
    for name, want in sorted(exp["cases"].items()):
        out = work / f"{name}.result.json"
        code, so, se = run([str(HERE / "check.py"), "--profile", str(profile), "--obs",
                            str(REV / "fixtures" / "cases" / f"{name}.json"), "--out", str(out)])
        rec = {"exit": code}
        if code == 0:
            got = json.loads(out.read_bytes())["units"][0]
            g = {"verdict": got["verdict"], "conflict_keys": sorted(got["conflict_keys"]),
                 "missing_keys": sorted(got["missing_keys"])}
            diffs = {}
            for k in ("verdict", "conflict_keys", "missing_keys"):
                if g[k] != want[k]:
                    diffs[k] = {"expected": want[k], "observed": g[k]}
            if "original_register_nonP" in want and got["original_register_nonP"] != want["original_register_nonP"]:
                diffs["original_register_nonP"] = {"expected": want["original_register_nonP"],
                                                   "observed": got["original_register_nonP"]}
            rec.update(match=not diffs, diffs=diffs, decision_obligations=got["decision_obligations"],
                       status_counts=got["status_counts"], first_conflict=got["first_conflict"],
                       first_finding=got["first_finding"])
        else:
            rec.update(match=False, stderr=se)
        report["cases"][name] = rec
    for rname, want in sorted(exp["routes"].items()):
        d = REV / "fixtures" / "cases" / rname
        out = work / f"{rname}.result.json"
        obs = []
        for f in sorted(d.glob("*.json")):
            obs += ["--obs", str(f)]
        code, so, se = run([str(HERE / "check.py"), "--profile", str(profile), "--controls", str(units)] + obs +
                           ["--out", str(out)])
        rec = {"exit": code}
        if code == 0:
            r = json.loads(out.read_bytes())["route"]
            g = {"distinct_process_instances": r["distinct_process_instances"],
                 "distinct_original_objects": r["distinct_original_objects"],
                 "controls": {k: v["status"] for k, v in r["control_records"].items()},
                 "stage1a_route_verdict": r["stage1a_route_verdict"]}
            diffs = {k: {"expected": want[k], "observed": g[k]} for k in want if g[k] != want[k]}
            rec.update(match=not diffs, diffs=diffs, observed=g)
        else:
            rec.update(match=False, stderr=se)
        report["routes"][rname] = rec
    out = work / "bridge.result.json"
    code, so, se = run([str(HERE / "bridge.py"), "--cases", str(REV / "fixtures" / "bridge-cases.json"),
                        "--out", str(out)])
    bexp = json.loads((REV / "fixtures" / "bridge-expected.json").read_bytes())["results"]
    if code == 0:
        got = json.loads(out.read_bytes())["results"]
        for cid, want in sorted(bexp.items()):
            g = {k: got[cid][k] for k in ("verdict", "conflict_keys", "missing_keys")}
            report["bridge"][cid] = {"match": g == want, **({} if g == want else {"expected": want, "observed": g})}
    else:
        report["bridge"]["_error"] = {"exit": code, "stderr": se}
    summ = {s: [sum(1 for v in report[s].values() if v.get("match")), len(report[s])] for s in ("cases", "routes", "bridge")}
    report["summary"] = summ
    Path(a.out).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summ))
    for s in ("cases", "routes", "bridge"):
        for k, v in report[s].items():
            if not v.get("match"):
                print("MISMATCH", s, k, json.dumps(v)[:600])


if __name__ == "__main__":
    main()
