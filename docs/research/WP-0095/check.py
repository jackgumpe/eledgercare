"""Offline checks of the paper's arithmetic, using only the standard library."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1]
if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def evidence():
    def record(n):
        name = "supplement.json" if n == 88 else "summary.json"
        return json.loads((DOCS / "coordination" / f"WP-00{n}" / name).read_bytes())

    s = record(88)
    assert s["primary"] == "withheld"
    activity = s["activity"]
    assert activity["kernels"] == 24548
    span, near = activity["window_ns"], s["pages"][78]["window_ns"]
    assert [round(v / 1e6, 3) for v in (span, near, activity["gaps_ns"][0])] == [
        553.591, 369.555, 326.173]
    assert round(100 * (span / near - 1), 1) == 49.8
    pin = s["contrasts"]["elapsed_ns"]["results"]["P"]["pairs"]
    assert len(pin) == 8 and sum(p["A"] > p["B"] for p in pin) == 4
    for arm, expected in (("A", (264, 33.2, 1159, 51.6)), ("B", (0, 218.9, 6764, 109.3))):
        times = [p[arm] for p in pin]
        calls = [p for p in s["pages"] if p["elapsed_ns"] in times]
        assert len(calls) == len(set(times)) == 8
        def total(k):
            return sum(p["counters"][k] for p in calls)
        mad = median(abs(t - median(times)) for t in times)
        assert (total("nr_migrations"), round(total("runqueue_ns") / 1e6, 1),
                total("nr_involuntary_switches"), round(mad / 1e6, 1)) == expected

    for n, clock, unit, wins, saving, pct in (
            (89, "elapsed_ns", 1e9, 8, 1.221, 11.16),
            (92, "ns", 1e9, 8, 31.120, 11.01),
            (93, "elapsed_ns", 1e6, 4, -0.276, None),
            (94, "total_ns", 1e6, 8, 12.915, 10.83)):
        test = record(n)["contrasts" if n == 89 else "tests"][clock]
        pairs = test["results"]["G"]["pairs"]
        diffs = [p["A"] - p["B"] for p in pairs]
        assert len(diffs) == 8 and sum(d > 0 for d in diffs) == wins
        assert round(median(diffs) / unit, 3) == saving
        if n in (93, 94):
            q = [(a + b) / 2 for a, b in zip(diffs[::2], diffs[1::2])]
            assert round(median(q) / 1e6, 3) == {93: -7.938, 94: 12.651}[n]
        if pct is not None:
            assert round(median(100 * d / p["A"] for d, p in zip(diffs, pairs)), 2) == pct
        else:
            assert test["sign"] == 0 and round(test["floor"] / unit, 3) == 111.992
            assert round(median(p["A"] for p in pairs) / unit, 3) == 9210.757
    replay = record(89)["contrasts"]
    times = [median(p["B"] for p in replay[clock]["results"]["G"]["pairs"]) / 1e9
             for clock in ("elapsed_ns", "decode_ns")]
    assert [round(t, 3) for t in times] == [9.808, 9.221]
    assert round(100 * (times[0] - times[1]) / times[0], 1) == 6.0
    assert round(100 * 12.915 / 9210.757, 3) == 0.140
    print("Five Linux records agree, including the withheld and unresolved results.")


def examples():
    # The earlier issue cannot start until 10 ms. Nonoverlap alone permits
    # the later issue to use the gap. A FIFO stream must leave that gap open.
    def two_tasks(fifo):
        finishes = []
        for first, second in product(range(10, 15), range(2, 15)):
            if second >= first + 1 or (not fifo and second + 3 <= first):
                finishes.append(max(first + 1, second + 3))
        return min(finishes)

    assert (two_tasks(False), two_tasks(True)) == (11, 14)

    # Reconstruct completions from dispatch lengths and independent service.
    def finish(order, gpu):
        time, end = 0, []
        for item in order:
            time += 2 if item == "A" else 3
            end.append(time + (gpu if item == "A" else 4))
        return max(end) + 1

    for gpu, result in [(2, (10, 8)), (4, (10, 10)), (4.5, (10, 10.5)), (6, (10, 12))]:
        assert tuple(finish(order, gpu) for order in ("AB", "BA")) == result
        assert result == (1 + max(2 + gpu, 9), 1 + max(5 + gpu, 7))
    assert 2 + 4.5 + 1 < 3 + 4 + 1 < 2 + 6 + 1
    assert 2 + 1 < 4 < 2 + 3 and 6 + 6 > 10
    assert [round(9 + 2 * e + .3, 1) for e in (.1, .35, .4)] == [9.5, 10., 10.1]
    for move, costs in [(2, [13, 9, 21, 13]), (6, [13, 13, 29, 17])]:
        assert [move * ((x != 0) + (y != x)) + (4, 8)[x] + (9, 3)[y]
                for x, y in product(range(2), repeat=2)] == costs
    assert [8 + 5 * (n - 1) for n in (1, 2, 3, 16)] == [8, 13, 18, 83]
    assert 16 * (2 + 5 + 1) == 128
    assert [4 + .5 * n for n in (2, 8, 12)] == [5, 8, 10]
    assert [max(10, s) + 3 for s in (12, 10, 9, 7)] == [15, 13, 13, 13]
    assert [m + 2 * d for m, d in ((900, 18), (910, 4), (905, 12))] == [936, 918, 929]
    u, v = 6, 2
    assert ((u + v) / 2, (u - v) / 2) == (4, 2)
    print("Constructed timing, placement, memory and score examples agree.")


def topology():
    ids = range(12)
    assert 2**len(ids) - 1 == 4095
    def groups(mask):
        return len({(i % 6) // 3 for i in mask})
    def cores(mask):
        return len({i % 6 for i in mask})
    assert Counter((cores(m), groups(m)) for m in combinations(ids, 2)) == {
        (1, 1): 6, (2, 1): 24, (2, 2): 36}
    assert Counter(groups(m) for m in combinations(ids, 3) if cores(m) == 3) == {
        1: 16, 2: 144}
    for count, row in enumerate((((0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11)),
                                 ((0, 1, 3), (2, 4, 5), (6, 7, 9), (8, 10, 11))), 1):
        assert sorted(i for m in row for i in m) == list(ids)
        assert all(cores(m) == 3 and groups(m) == count for m in row)
    print("All 66 pairs and 160 distinct-core triples accounted for. Both mask rows balanced.")


if __name__ == "__main__":
    evidence()
    examples()
    topology()
    for name in ("scheduling.typ", "scheduling.pdf"):
        print(sha256((HERE / name).read_bytes()).hexdigest(), name)
