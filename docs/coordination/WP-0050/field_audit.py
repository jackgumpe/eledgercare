"""Reconstruct paired endpoints and recheck admission using only the public safe tables."""
import argparse
from collections import Counter
import json
from pathlib import Path


def paired(left, right):
    if len(left) != len(right):
        raise ValueError("Unequal assigned denominator")
    counts = Counter((bool(a), bool(b)) for a, b in zip(left, right))
    return {"both_right": counts[True, True], "recovered": counts[False, True],
            "damaged": counts[True, False], "neither_right": counts[False, False]}


def audit(scores, plan, freeze):
    assert scores["redaction_audit"]["passed"]
    rows = scores["reviewer_diagnostics"]["per_page_arm_rows"]
    units = plan["study_family_units"]
    ordinal = {u["page_id"]: n for n, u in enumerate(units, 1)}
    fields = ("Reference", "Amount")
    checkpoints = ("theta0-stock", "fitted")
    arms = ("stock", "observe", "duplicate", "repeat")
    data = {(r["checkpoint"], r["arm"], ordinal[r["page_id"]]): r for r in rows}
    assert len(rows) == len(data) == 48 and len(units) == 6
    def values(key):
        return [data[key[0], key[1], n]["fields"][f] for n in range(1, 7) for f in fields]
    contrasts = {}
    conditions = {}
    for ck in checkpoints:
        for arm in arms:
            pages = [data[ck, arm, n] for n in range(1, 7)]
            vals = values((ck, arm))
            classes = Counter()
            for p in pages:
                if p["items_single_cell_wrong"] > 0:
                    classes["at_least_one_observed_literal_wrong"] += 1
                elif p["items_single_cell_exact"] == p["items_total"]:
                    classes["all_marked_region_literals_verified"] += 1
                else:
                    classes["literal_completeness_unresolved"] += 1
            conditions[ck + "/" + arm] = {
                "pages":len(pages), "stops":sum(p["termination"] == "clean_native_stop" for p in pages),
                "assigned_fields":len(vals), "selector":dict(Counter(v["wp49_v1_1"] for v in vals)),
                "literal_at_value":dict(Counter(v["located_value_status"] for v in vals)),
                "selected_evidence":dict(Counter(v["e2e_located"] for v in vals)),
                "known_wrong_owner_selections":sum(v["is_wrong_owner"] for v in vals),
                "whole_page_literal_verification":dict(classes),
                "content_inventory":{k:sum(p[k] for p in pages) for k in (
                    "items_total", "items_single_cell_geo", "items_single_cell_exact", "items_single_cell_wrong",
                    "items_merged_multi", "items_omitted_or_unlocated", "items_ambiguous_or_dup")}}
    pairs = [(("theta0-stock","stock"),("fitted","stock")), (("theta0-stock","stock"),("fitted","repeat"))]
    for ck in checkpoints:
        pairs.extend([((ck,"stock"),(ck,"duplicate")),((ck,"duplicate"),(ck,"repeat"))])
    priority = {n: set() for n in range(1, 7)}
    for a,b in pairs:
        u,v = values(a),values(b)
        key = "/".join(a) + " to " + "/".join(b)
        local = [(x["located_value_status"],y["located_value_status"]) for x,y in zip(u,v)]
        comparable = [(x,y) for x,y in local if x in ("L_EXACT","L_WRONG") and y in ("L_EXACT","L_WRONG")]
        fam = []
        for n in range(1,7):
            src,dst = data[a[0],a[1],n], data[b[0],b[1],n]
            field_change = 0
            for f in fields:
                left,right = src["fields"][f],dst["fields"][f]
                field_change += (right["wp49_v1_1"]=="C")-(left["wp49_v1_1"]=="C")
                if a[1]=="duplicate" and b[1]=="repeat":
                    if (src["termination"]==dst["termination"]=="clean_native_stop"
                            and left["located_value_status"]=="L_WRONG" and right["located_value_status"]=="L_EXACT"):
                        priority[n].add(1)
                    if dst["termination"]=="clean_native_stop" and not left["is_wrong_owner"] and right["is_wrong_owner"]:
                        priority[n].add(2)
                    if src["termination"]=="capped_length" and dst["termination"]=="clean_native_stop":
                        priority[n].add(3)
            fam.append(field_change)
        contrasts[key] = {"all_12_selector":paired([x["wp49_v1_1"]=="C" for x in u],[x["wp49_v1_1"]=="C" for x in v]),
            "all_12_local_exact":paired([x=="L_EXACT" for x,y in local],[y=="L_EXACT" for x,y in local]),
            "comparable_unique_value_pairs":len(comparable),"comparable_wrong_at_baseline":sum(x=="L_WRONG" for x,y in comparable),
            "local_wrong_to_exact":comparable.count(("L_WRONG","L_EXACT")),"local_exact_to_wrong":comparable.count(("L_EXACT","L_WRONG")),
            "new_wrong_owner_selected":sum(not x["is_wrong_owner"] and y["is_wrong_owner"] for x,y in zip(u,v)),
            "new_wrong_extraction":sum(x["wp49_v1_1"]!="X" and y["wp49_v1_1"]=="X" for x,y in zip(u,v)),
            "selector_correct_field_delta_by_family":fam,
            "descriptive_leave_one_family_out_rate_delta_range":[min((sum(fam)-x)/10 for x in fam),max((sum(fam)-x)/10 for x in fam)]}
    chosen = min((min(v,default=4),n) for n,v in priority.items())
    published = scores["recheck_choice"]
    assert (published["priority_rank"],published["selected_ordinal_1based"]) == chosen
    assert published["page_id"] == published["selected_page_id"] == units[chosen[1]-1]["page_id"]
    assert freeze["full_stream_sha256"] == published["primary_stream_sha256"]
    return {"conditions":conditions, "contrasts":contrasts, "independently_reconstructed_choice":{
        "priority":chosen[0],"ordinal":chosen[1],"page_id":published["page_id"],"observed_priorities_by_ordinal":{
            str(k):sorted(v) for k,v in priority.items()}}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("public_score_bundle", "packet", "new_output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    read = lambda f: json.loads(f.read_bytes())
    result = audit(read(args.public_score_bundle), read(args.packet/"admission-freeze.json"), read(args.packet/"primary-freeze.json"))
    with args.new_output.open("x", encoding="utf8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
