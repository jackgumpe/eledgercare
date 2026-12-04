"""Compare one independent re-execution with its frozen primary page, excluding warm-ups."""
import argparse
import json
from pathlib import Path


def rows(path, label):
    result = {}
    for line in path.read_bytes().splitlines():
        row = json.loads(line)
        if row.get("label") != label:
            continue
        key = (row["page_id"], row["checkpoint"], row["arm"])
        if key in result:
            raise ValueError("Duplicate measured cell")
        result[key] = row
    return result


def compare(primary, recheck):
    if set(primary) != set(recheck) or len(primary) != 8:
        raise ValueError("Both streams must contain the same eight measured arms on one page")
    outcomes = {}
    for key, first in primary.items():
        second = recheck[key]
        fields = ("image_sha256", "token_ids", "raw_text", "finish_reason", "status", "n_tokens",
                  "final_block_calls", "model_forward_calls", "checkpoint_sha256", "selector")
        summary = {f: (f in first and f in second and first[f] == second[f]) for f in fields}
        observed = (isinstance(first.get("raw_text"), str) and isinstance(first.get("token_ids"), list)
                    and first.get("status") in ("ok", "length"))
        entry = {"source_and_output_members_equal": summary, "complete_observed_output_match": observed and all(summary.values()),
                 "wall_primary_s": first.get("wall_s"), "wall_recheck_s": second.get("wall_s")}
        if key[2] != "stock":
            a, b = first.get("depth") or {}, second.get("depth") or {}
            ta, tb = a.get("selected") or [], b.get("selected") or []
            entry.update(primary_selected=len(ta), recheck_selected=len(tb), same_selected_positions=sum(
                x.get("pos") == y.get("pos") and x.get("k") == y.get("k") and x.get("token_in") == y.get("token_in")
                for x, y in zip(ta, tb)), equal_full_selected_records=sum(x == y for x, y in zip(ta, tb)),
                all_observed_selected_records_equal=bool(ta) and ta == tb,
                cumulative_committed_hash_equal=bool(ta) and a.get("committed_state_sha256") is not None
                                                and a["committed_state_sha256"] == b.get("committed_state_sha256"))
        outcomes[key[1] + "/" + key[2]] = entry
    return {"page_id": next(iter(primary))[0], "primary_denominator_increment": 0, "arms": outcomes}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("primary", type=Path)
    p.add_argument("recheck", type=Path)
    p.add_argument("new_receipt", type=Path)
    args = p.parse_args()
    result = compare(rows(args.primary, "P"), rows(args.recheck, "RC"))
    with args.new_receipt.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
