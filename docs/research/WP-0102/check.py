"""Offline arithmetic and queue examples for the synchronization decision. Standard library only."""
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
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


def challenge_position():
    """One integer stand-in for mutable storage, 25 check sites inside a pair."""
    p = 827 + 1919 - 1

    def example(mutation=None):
        storage = [p]
        immediate, cached, copies, aliases = [], [], [], []
        for site in range(READS):
            # Inject just before one legacy read, then restore before the next use.
            storage[0] = p + int(site == mutation)
            offset = 0 if site == 0 else 1 + (site - 1) % 2
            actual_length = p + offset
            immediate.append(actual_length == storage[0] + offset)
            cached.append(actual_length == p + offset)
            copies.append(storage[0])
            aliases.append(storage)
            storage[0] = p
        require(all(cached) and all(a[0] == p for a in aliases), "cached or aliased")
        require(all(immediate) == (mutation is None), "live read")
        require(immediate == [value == p for value in copies], "value snapshots")

    example()
    for site in range(READS):
        example(site)
    print("25 injected position changes detected with value snapshots, missed with aliases")


def routing():
    """Lossless row-labelled count transport, not GPU kernels or floating-point parity."""
    cfg = json.loads((HERE.parents[2] / "research/astra/sources/hf-config.json.txt").read_bytes())
    require([cfg[x] for x in ("num_hidden_layers", "first_k_dense_replace", "moe_layer_freq",
                              "n_routed_experts", "num_experts_per_tok")] == [12, 1, 1, 64, 6], "config")

    def counts(ids, width):
        require(len(set(ids)) == len(ids) and all(0 <= i < width for i in ids), "top-k")
        return tuple(ids.count(i) for i in range(width))

    def dispatch(ids, hist, tag):
        # Exact integer labels expose a wrong row, expert or inverse permutation.
        order = sorted(range(len(ids)), key=ids.__getitem__)
        active = [i for i, n in enumerate(hist) for _ in range(n)]
        require(len(active) == len(order), "count")
        result = [None] * len(order)
        for index, expert in zip(order, active, strict=True):
            result[index] = (tag, expert)
        return result

    def check_pair(a, b, width):
        h0, h1 = counts(a, width), counts(b, width)
        packet = h0 + h1
        for tag, (ids, hist) in enumerate(((a, packet[:width]), (b, packet[width:]))):
            require(dispatch(ids, hist, tag) == [(tag, i) for i in ids], "row order")

    for pair in product(permutations(range(4), 2), repeat=2):
        check_pair(*pair, 4)
    check_pair((9, 1, 63, 7, 6, 3), (63, 9, 1, 5, 0, 2), 64)
    a, b = counts((0,), 2), counts((1,), 2)
    require(tuple(x+y for x, y in zip(a, b)) == tuple(x+y for x, y in zip(b, a))
            and dispatch((0,), a, 0) != dispatch((0,), b, 0), "lost row identity")
    print("144 ordered toy pairs and one six-of-64 example passed, aggregate ambiguity reproduced")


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
                         ("hit", hits), ("expert_join", guesses * 11), ("physical_row_both", extra)):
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
    challenge_position()
    routing()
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
