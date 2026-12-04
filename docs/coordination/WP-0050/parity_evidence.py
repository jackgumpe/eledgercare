"""Separate same-input parity from the repeat arm's execution on each frozen primary unit.

Consumes only public input plans, native return receipts and pre-scoring trace audits.
The retrospective receipt preserves the original combined predicate unchanged.
"""
import argparse
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def count_matches(row, extra):
    return isinstance(row.get("model_forward_calls"), int) and isinstance(extra, int) and row.get(
        "final_block_calls") == row["model_forward_calls"] + extra


def duplicated_unit(unit):
    result = {}
    for ck, trace in unit.get("matched_controls", {}).items():
        rows = {r["arm"]: r for r in unit["opaque_native_rows"]["rows"] if r["label"] == "P" and r["checkpoint"] == ck}
        dup, rep = rows["duplicate"], rows["repeat"]
        d, t = (r.get("depth") or {} for r in (dup, rep))
        checks = trace["checks"]
        same_input = {key: checks[key] for key in (
            "stock_observe_whole_output", "stock_duplicate_whole_output", "observer_duplicate_aligned_nonempty",
            "selected_commits_match", "selected_branch0_hidden_matches_observer", "selected_commit_hash_match",
            "duplicate_branch_equal", "duplicate_raw_winner_equal")}
        same_input["duplicate_commits_and_calls"] = (
            d.get("alias_restored_all") is True and d.get("one_entry_per_position") is True
            and d.get("calls_identity") is True and d.get("rollbacks") == 0 and count_matches(dup, d.get("n_selected")))
        same_input["single_pass_calls"] = all(count_matches(rows[arm], 0) for arm in ("stock", "observe"))
        repeat = {"selected": t.get("n_selected"), "rollbacks": t.get("rollbacks"), "status": rep.get("status"),
                  "calls_identity": t.get("calls_identity"), "alias_restored_all": t.get("alias_restored_all"),
                  "one_entry_per_position": t.get("one_entry_per_position"),
                  "registered_call_increment_observed": count_matches(rep, t.get("n_selected"))}
        result[ck] = {"original_combined_audit": trace["controls_pass"],
                      "same_input_checks": same_input, "all_same_input_checks_pass": all(same_input.values()),
                      "matched_commit_entries": trace["matched_commit_entries"],
                      "matched_branch0_hidden": trace["matched_branch0_hidden"], "repeat": repeat,
                      "repeat_matches_duplicate_complete_output": trace["repeat_matches_duplicate_output"]}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("new_output", type=Path)
    args = parser.parse_args()
    units = read(args.packet / "admission-freeze.json")["study_family_units"]
    segments = {s["unit"]: s.get("native_unit", s["unit"]) for s in read(args.packet / "primary-freeze.json")["order"]}
    table = {u["unit"]: duplicated_unit(read(args.packet / "returns" / (segments[u["unit"]] + ".json"))) for u in units}
    with args.new_output.open("x", encoding="utf8", newline="\n") as f:
        json.dump(table, f, indent=2)
        f.write("\n")
