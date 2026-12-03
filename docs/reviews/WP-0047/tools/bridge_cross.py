"""Run the reviewer's bridge truth cases through the AUTHOR's normal entry (eval-offline).

eld-rd-reviewer, post-exposure. Converts fixtures/bridge-cases.json into the author's bridge_delta
schema (explicit delta_predicates), adds a default-predicate probe, runs
`stage1a_scorer.py eval-offline --cases <converted>` from the verified export, and compares with
fixtures/bridge-expected.json after key-name normalization.
    python -I -S -B bridge_cross.py --export <dir> --work <new dir> --out <file>
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent


def pred(spec, lease):
    if "eq" in spec:
        return {"op": "exact", "expected": spec["eq"]}
    if spec.get("eq_lease"):
        return {"op": "exact", "expected": {"state": "present", "value": lease}}
    raise ValueError(spec)


def convert(cid, c, default=False):
    deltas = c.get("declared_deltas", {})
    inp = {"preflight": c.get("preflight", {"projection": {}}), "stage2": c.get("stage2", {"projection": {}}),
           "declared_deltas": sorted(deltas)}
    for g in ("Plan_2", "Rev_2", "scope"):   # "scope" added after bridge-cross-r2-01 dropped it (disclosed)
        if g in c:
            inp[g] = c[g]
    if not default:
        inp["delta_predicates"] = {k: {"early": pred(d["stage1a"], c.get("lease")), "late": pred(d["stage2"], c.get("lease"))}
                                   for k, d in deltas.items() if d and "stage1a" in d and "stage2" in d}
    return {"case_id": cid, "kind": "bridge_delta", "input": inp}


def norm_keys(keys):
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
    ap.add_argument("--source-rel", default="docs/research/WP-0047")  # added for r2 (disclosed)
    a = ap.parse_args()
    work = Path(a.work)
    work.mkdir(exist_ok=False)
    mine = json.loads((REV / "fixtures" / "bridge-cases.json").read_bytes())["cases"]
    exp = json.loads((REV / "fixtures" / "bridge-expected.json").read_bytes())["results"]
    cases = [convert(cid, c) for cid, c in mine.items()]
    cases.append(convert("PROBE_XB1b_default_predicates", mine["XB1b_wrong_stage2_endpoint"], default=True))
    cf = work / "converted-cases.json"
    cf.write_text(json.dumps({"cases": cases}, indent=1, sort_keys=True), encoding="utf-8")
    scorer = Path(a.export) / a.source_rel / "stage1a_scorer.py"
    p = subprocess.run([sys.executable, "-I", "-S", "-B", str(scorer), "eval-offline", "--cases", str(cf),
                        "--out", str(work / "author-results.json")], capture_output=True, text=True, encoding="utf-8")
    res = {r["case_id"]: r["result"] for r in json.loads((work / "author-results.json").read_bytes())["results"]}
    rows = {}
    for cid, want in exp.items():
        got = res[cid]
        row = {"author_verdict": got["verdict"], "reviewer_verdict": want["verdict"],
               "author_conflicts": got["conflict_keys"], "author_missing": got["missing_keys"],
               "reviewer_conflicts_normalized": norm_keys(want["conflict_keys"]),
               "reviewer_missing_normalized": norm_keys(want["missing_keys"])}
        row["verdict_agree"] = got["verdict"] == want["verdict"]
        row["keys_agree"] = (sorted(got["conflict_keys"]) == row["reviewer_conflicts_normalized"]
                             and sorted(got["missing_keys"]) == row["reviewer_missing_normalized"])
        rows[cid] = row
    probe = res["PROBE_XB1b_default_predicates"]
    out = {"schema": "wp47-claude-bridge-cross/1", "author_exit": p.returncode, "cases": len(rows),
           "verdict_agreement": sum(r["verdict_agree"] for r in rows.values()),
           "full_agreement": sum(r["verdict_agree"] and r["keys_agree"] for r in rows.values()),
           "disagreements": {k: v for k, v in rows.items() if not (v["verdict_agree"] and v["keys_agree"])},
           "default_predicate_probe_XB1b": {"verdict": probe["verdict"], "conflicts": probe["conflict_keys"],
                                            "missing": probe["missing_keys"]}}
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("author_exit", "cases", "verdict_agreement", "full_agreement")}),
          "disagreements:", sorted(out["disagreements"]), "probe:", out["default_predicate_probe_XB1b"]["verdict"])


if __name__ == "__main__":
    main()
