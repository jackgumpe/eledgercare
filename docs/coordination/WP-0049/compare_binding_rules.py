"""Reconstruct paired decisions from Gemini's redacted field codes under each frozen rule."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


REVIEW_WINDOWS_SHA256 = "9919b6842d7e704844e8a6b7347361aaa29c94fada92b8b6cb7f15e93b4b994d"
PUBLIC_GIT_SHA256 = "c90caed338136cbb6fb6e25cd366eff25be94a5d0e0d6410d0c49b6ade7a15f0"


def contrast(before, after):
    if before.keys() != after.keys() or len(before) != 12:
        raise ValueError("The six families must contribute the same two assigned fields to each arm")
    matrix = Counter((before[key], after[key]) for key in before)
    families = sorted({family for family, field in before})
    differences = []
    for family in families:
        keys = [(family, name) for name in ("Reference", "Amount")]
        differences.append(sum(int(after[k] == "C") - int(before[k] == "C") for k in keys) / 2)
    recovered = sum(n for (a, b), n in matrix.items() if a != "C" and b == "C")
    regressed = sum(n for (a, b), n in matrix.items() if a == "C" and b != "C")
    total = sum(matrix.values())
    assert (recovered - regressed) / total == sum(differences) / len(differences)
    new_wrong = sum(n for (a, b), n in matrix.items() if a != "X" and b == "X")
    return {
        "fields": total,
        "both_correct": matrix["C", "C"],
        "recovered": recovered,
        "regressed": regressed,
        "both_noncorrect": total - matrix["C", "C"] - recovered - regressed,
        "newly_wrong": new_wrong,
        "net_fields": recovered - regressed,
        "family_differences_F1_to_F6": differences,
        "leave_one_family_out_range": [min((sum(differences) - d) / 5 for d in differences),
                                       max((sum(differences) - d) / 5 for d in differences)],
        "observed_positive_net_and_zero_newly_wrong": recovered > regressed and new_wrong == 0,
        "observed_transitions": {a + " to " + b: n for (a, b), n in sorted(matrix.items())},
    }


def evaluate(score_bytes):
    actual_sha256 = hashlib.sha256(score_bytes).hexdigest()
    if actual_sha256 not in (PUBLIC_GIT_SHA256, REVIEW_WINDOWS_SHA256):
        raise ValueError("Expected the published independent scoring edition")
    data = json.loads(score_bytes)
    independent = {}
    for name, arm in data["arms"].items():
        independent[name] = {(page["ordinal"], field): code
                             for page in arm["per_page_opaque_outcomes"].values()
                             for field, code in page["codes"].items()}
        assert Counter(independent[name].values()) == Counter(arm["counts"])
    author = {name: rows.copy() for name, rows in independent.items()}
    checks = data["f3_through_f7_and_author_comparison"]["F6_author_v2_vs_reviewer_v1_1_binder_discrepancies"]
    for cell in checks["discrepancies"]:
        rows = author[cell["checkpoint"] + "::" + cell["arm"]]
        key = (cell["family_ordinal"], cell["field"])
        assert rows[key] == cell["reviewer_v1_1_code"]
        rows[key] = cell["author_v2_code"]
    for name, rows in author.items():
        counts = checks["author_counts_by_group"][name.replace("::", "|")]
        assert Counter(rows.values()) == Counter({("Fl" if k == "F" else k): n for k, n in counts.items()})
    pairs = {k: (v["arm_a"], v["arm_b"]) for k, v in data["paired_comparisons"].items()}
    pairs["frozen_stock_to_fitted_repeat"] = ("theta0-stock::stock", "fitted::repeat")
    results = {}
    for name, (a, b) in pairs.items():
        results[name] = {label: contrast(rule[a], rule[b])
                         for label, rule in (("preregistered", independent), ("author", author))}
        if name in data["paired_comparisons"]:
            matrix = data["paired_comparisons"][name]["transition_matrix_4x4"]
            assert {k + " to " + l: n for k, line in matrix.items() for l, n in line.items() if n} == results[name]["preregistered"]["observed_transitions"]
    return {"safe_input_sha256": actual_sha256, "paired": results,
            "interpretation": "Counts use the same committed generations under each frozen field-binding rule. The independent rule governs. A new wrong requires a previously non-wrong field to become uniquely bound and wrong. An already-wrong field can change its wrong literal without changing its code. The two fields on each deliberately authored page are dependent."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("safe_scores", type=Path)
    parser.add_argument("new_receipt", type=Path)
    args = parser.parse_args()
    output = evaluate(args.safe_scores.read_bytes())
    with args.new_receipt.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(output, handle, indent=2)
        handle.write("\n")
