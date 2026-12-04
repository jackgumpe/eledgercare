"""Compare complete native outputs and the recorded last-layer state at matched selected positions.

This local CPU command reads one private unit. Its JSON output contains only aggregate checks, counts,
opaque IDs and timings. The observed state covers the newest layer-11 K/V and DASH entries and rotary
metadata. An uninstrumented stock run supplies output and wall time; observe supplies the state trace.
"""
import argparse
import json
from pathlib import Path


def whole_output(left, right):
    return (left.get("status") in ("ok", "length") and right.get("status") == left["status"]
            and isinstance(left.get("token_ids"), list) and isinstance(left.get("raw_text"), str)
            and all(left.get(k) == right.get(k) for k in ("token_ids", "raw_text", "finish_reason", "n_tokens")))


def check(rows):
    by_arm = {r["arm"]: r for r in rows}
    if len(rows) != 4 or set(by_arm) != {"stock", "observe", "duplicate", "repeat"}:
        return {"controls_pass": False, "reason": "missing or duplicate scheduled arm"}
    plain, observer, duplicate, repeat = (by_arm[a] for a in ("stock", "observe", "duplicate", "repeat"))
    od, dd, rd = (r.get("depth") or {} for r in (observer, duplicate, repeat))
    ot, dup, rep = (d.get("selected") or [] for d in (od, dd, rd))
    aligned = len(ot) == len(dup) and len(dup) > 0
    state = hidden = 0
    if aligned:
        for a, b in zip(ot, dup):
            origins = all(k in a and k in b and a[k] == b[k] for k in ("k", "token_in", "pos"))
            c = a.get("committed")
            if origins and isinstance(c, dict) and c.get("k") and c.get("v") and c == b.get("committed") == b.get("branch0"):
                state += 1
            if origins and a.get("h") and a["h"] == b.get("h0"):
                hidden += 1
    checks = {
        "stock_observe_whole_output": whole_output(plain, observer),
        "stock_duplicate_whole_output": whole_output(plain, duplicate),
        "observer_duplicate_aligned_nonempty": aligned,
        "selected_commits_match": aligned and state == len(dup),
        "selected_branch0_hidden_matches_observer": aligned and hidden == len(dup),
        "selected_commit_hash_match": aligned and bool(od.get("committed_state_sha256"))
                                    and od["committed_state_sha256"] == dd.get("committed_state_sha256"),
        "duplicate_branch_equal": dd.get("branch_equal_all") is True,
        "duplicate_raw_winner_equal": dd.get("raw_winner_equal_all") is True,
        "single_commit_and_alias": all(d.get("calls_identity") is True and d.get("one_entry_per_position") is True
                                       and d.get("alias_restored_all") is True and d.get("rollbacks") == 0 for d in (dd, rd)),
        "repeat_observed_selection": len(rep) > 0,
        "repeat_completed_decode": repeat.get("status") in ("ok", "length"),
        "physical_call_increments": all(isinstance(r.get("model_forward_calls"), int) and
                                        r.get("final_block_calls") == r["model_forward_calls"] + extra
                                        for r, extra in ((plain, 0), (observer, 0), (duplicate, len(dup)), (repeat, len(rep)))),
    }
    return {"controls_pass": all(checks.values()), "checks": checks, "selected_observe": len(ot),
            "selected_duplicate": len(dup), "selected_repeat": len(rep), "matched_commit_entries": state,
            "matched_branch0_hidden": hidden, "repeat_matches_duplicate_output": whole_output(repeat, duplicate)}


def audit(path, label):
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    chosen = [r for r in rows if r.get("label") == label]
    page_ids = {r["page_id"] for r in chosen}
    if len(page_ids) != 1:
        raise ValueError("Expected one scheduled page in this unit")
    return {ck: check([r for r in chosen if r["checkpoint"] == ck]) for ck in ("theta0-stock", "fitted")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("label", choices=["Q", "P", "RC"])
    parser.add_argument("new_receipt", type=Path)
    args = parser.parse_args()
    result = audit(args.raw, args.label)
    with args.new_receipt.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(result, file, indent=2)
        file.write("\n")
