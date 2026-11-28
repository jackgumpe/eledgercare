"""POST-RUN regression case R2b (not blind; added after selftest-01).

selftest-01 showed that frozen fixture R2 was not single-cause: u02 reused u01's child instance but kept
its own debug-event pids and call bracket, so u02 itself is M (debug_scope, order.call_brackets_birth).
R2b makes the reuse internally consistent within u02 (instance, pids, times, writer, seal), so only the
route-level distinctness atom can detect it. Expected: u02 control P, distinct_process_instances M,
route M. The frozen R2 case and its expectation are kept unchanged.

    python -I -S -B postrun_r2b.py --cases ../fixtures/cases
"""
import argparse
import copy
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    src = Path(a.cases) / "R1_all_expected"
    dst = Path(a.cases) / "R2b_reused_instance_consistent"
    dst.mkdir(exist_ok=False)
    units = {f.stem: json.loads(f.read_bytes()) for f in sorted(src.glob("*.json"))}
    u1, u2 = units["u01"], copy.deepcopy(units["u01"])
    u2["unit"] = "u02"
    u2["custody"]["seal"]["unit"] = "u02"
    u2["creation"]["argv"][-1] = "u02"
    for i, m in enumerate(u2["custody"]["members"].values()):   # distinct original objects
        m["worker_identity"] = m["supervisor_identity"] = m["scorer_identity"] = [7, 5000 + i]
    units["u02"] = u2
    for uid, o in units.items():
        (dst / f"{uid}.json").write_text(json.dumps(o, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    exp = {"schema": "wp47-claude-postrun-expected/1", "post_run": True, "blind": False,
           "case": "R2b_reused_instance_consistent",
           "expected": {"distinct_process_instances": "M", "distinct_original_objects": "P",
                        "controls": {"u01": "P", "u02": "P", "c01": "P", "c02": "P", "c03": "P"},
                        "stage1a_route_verdict": "M"}}
    (Path(a.cases).parent / "postrun-expected.json").write_text(json.dumps(exp, indent=1, sort_keys=True) + "\n",
                                                                encoding="utf-8", newline="\n")
    print("written", dst.name)


if __name__ == "__main__":
    main()
