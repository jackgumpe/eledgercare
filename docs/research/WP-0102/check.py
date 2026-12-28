"""Offline arithmetic and queue examples for the synchronization decision. Standard library only."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
from statistics import median

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "WP-0101"
SUMMARY = HERE.parents[1] / "coordination/WP-0101/summary.json"
READS = 1 + 2 * 12


def require(condition, name):
    if not condition:
        raise ValueError(name)


def read(path, expected):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, path.name)
    return json.loads(data)


def trial(slot):
    folder = STUDY / "evidence"
    valid = json.loads((folder / f"valid-{slot}.json").read_bytes())
    require(valid["slot"] == slot and valid["difference"] is None, "slot")
    return read(folder / f"trial-{slot}.json", valid["sha256"])


def queue(wait, service, issue, tail):
    """Illustration in microseconds. One ordered device queue and one host issuer."""
    require(min(wait, service, issue, tail) >= 0, "clock")
    blocked = wait + service + issue + tail
    free = max(wait, issue) + tail
    require(blocked - free == service + min(wait, issue), "overlap")
    return blocked, free


def compare(summary, name, slots, decisions, guesses, hits):
    """Reconstruct pairs from physical clocks. Positive differences are slower."""
    report = summary["performance"][name]
    rows = report["pairs"]
    require(len(rows) == len(slots), "no dropped pairs")
    elapsed, changes = [], []
    extra = guesses - hits
    for row, (a, b) in zip(rows, slots, strict=True):
        pair = 1 + (min(a, b) - 8) // 2
        require(row["pair"] == pair and row["order"] == ("01" if a < b else "10"), "order")
        left, right = trial(a), trial(b)
        for record, arm, mode, slot, physical in (
            (left, "serial", 0, a, decisions), (right, "predictive", 1, b, decisions + extra)
        ):
            require(record["design"] == [name, mode, pair], "design")
            require(len(record["retained"]["choices"]) == decisions + 1, "including prefill")
            require(record["graph_calls"] == [physical] * 12, "physical rows")
            require(row[arm] == {"slot": slot, "ns": record["closed"] - record["opened"]}, "clock")
        require(left["retained"]["choices"] == right["retained"]["choices"], "choices")
        outcomes = right["verdicts"]
        require(outcomes.count("hit") == hits and len(outcomes) == decisions - hits, "hits")
        require(outcomes.count("miss") + outcomes.count("first-stop") == extra, "discards")
        require(outcomes.count("single") == decisions - guesses - hits, "abstentions")
        x, y = (record["closed"] - record["opened"] for record in (left, right))
        elapsed.append(y - x)
        changes.append(100 * (y / x - 1))
    require(median(changes) == report["median_pct"], "median")
    require(sum(elapsed) == report["predictive_ns"] - report["serial_ns"], "totals")
    gap = Fraction(sum(elapsed), len(elapsed) * 1_000_000)  # ms per complete request
    require(gap > 0 and extra > 0 and hits > 0, "positive-gap examples only")
    print(name, "pairs", len(rows), "median_pct", round(median(changes), 3),
          "mean_gap_ms", round(float(gap), 6))
    # Each line is a separate hypothetical intervention, never an additive attribution.
    for label, count in (("read", READS * guesses), ("attempt", guesses),
                         ("hit", hits), ("physical_row_both", extra)):
        threshold = gap / count
        require(threshold * count == gap, "break-even")
        print(" ", label, "net_count", count, "ms_to_tie", round(float(threshold), 6))
    for label, n_a, n_b in (("decision", decisions, decisions),
                             ("round", decisions, decisions - hits),
                             ("row", decisions, decisions + extra)):
        effect = n_b - n_a  # net advantage from 1 ms saved per occurrence on each side
        require(effect == {"decision": 0, "round": -hits, "row": extra}[label], "shared change")
    print(" ", "absolute_gap_change_per_ms", {"decision": 0, "round": hits, "row": -extra})
    for label, issue, tail in [("exposed", 500, 500), ("shifted", 10, 990)]:
        before, after = queue(500, 10, issue, tail)
        net = Fraction((before - after) * READS * guesses, 1000)
        print(" ", label, "example_remaining_gap_ms", round(float(gap - net), 6))
        require((net > gap) == (label == "exposed"), "opposite predictions")


def main():
    summary = read(SUMMARY, "1df6d66dc3e206e90d6b29ce3d6427cca8e97d2acac0daff226460c6d246e875")
    require(summary["decision"] == {"status": "pass", "completed": 20, "difference": None}, "completion")
    require(queue(500, 10, 500, 500) == (1510, 1000), "hidden issue")
    require(queue(500, 10, 10, 990) == (1510, 1490), "shifted wait")
    require(queue(500, 0, 0, 500) == (1000, 1000), "no opportunity")
    for wait in range(5):
        for issue in range(5):
            for service in range(3):
                queue(wait, service, issue, 4)
    print("75 queue checks and three constructed cases passed")
    compare(summary, "w09", [(8, 9), (11, 10), (13, 12), (14, 15)], 210, 73, 37)
    compare(summary, "w02", [(16, 17), (19, 18)], 2878, 1326, 981)


if __name__ == "__main__":
    main()
