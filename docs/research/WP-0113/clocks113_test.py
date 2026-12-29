"""Synthetic clock evidence and independent per-round scheduling checks."""

import itertools
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clocks113 as c

SECOND = 10**9


def fixture(times=(100, 100, 100, 100), gap=0):
    """Durations in ns. Include one gap before each window and one after the last."""
    docs = []
    t = 0
    for i, arm in enumerate(("stock", "all", "all", "stock")):
        start = t
        windows = []
        for j in range(1, 65):
            t += gap
            duration = times[i] if type(times[i]) is int else times[i][j - 1]
            windows.append(dict(case=f"w{j:02}", start_ns=t, end_ns=t + duration,
                                tokens=j, output=f"{j:064x}"))
            t += duration
        t += gap
        docs.append(dict(arm=arm, start_ns=start, end_ns=t, windows=windows, joined="a" * 64))
    return docs


def simulate(lengths, refill):
    """Tick each occupant separately. Without refill wait until both are done."""
    pending = iter(lengths)
    slots = [0, 0]
    paired = singletons = 0
    while True:
        if refill or not any(slots):
            for i in range(2):
                if slots[i] == 0:
                    slots[i] = next(pending, 0)
        if not any(slots):
            return dict(rounds=paired + singletons, paired=paired, singletons=singletons)
        if all(slots):
            paired += 1
        else:
            singletons += 1
        slots = [max(0, n - 1) for n in slots]


class Timing(unittest.TestCase):
    def test_neutral(self):
        result = c.verify(fixture())
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(set(result["arms"]), {"stock", "all"})
        self.assertEqual(set(result["comparisons"]), {"all_vs_stock"})
        table = result["comparisons"]["all_vs_stock"]
        self.assertEqual(set(table), {"total", "dense", "other", "expanded", "ordinary",
                                      "tail", "p95", "max", "q1", "q2", "q3", "q4", *c.CASES})
        for row in table.values():
            self.assertEqual(row, dict(delta_ns=[0, 0], mean_delta_ns=0, span_ns=0,
                                       reduction_pct=0, outcome="unresolved"))

    def test_units_mirroring_and_gaps(self):
        docs = fixture([n * SECOND for n in (9, 3, 2, 7)], gap=SECOND)
        result = c.verify(docs)
        stock = result["arms"]["stock"]
        self.assertEqual(stock["total"], dict(elapsed_ns=[641 * SECOND, 513 * SECOND],
                         mean_ns=577 * SECOND, span_ns=128 * SECOND, mean_s=577,
                         seconds_per_page=577 / 192, pages_per_minute=192 * 60 / 577))
        for key, windows in (("other", 60), ("dense", 4), ("ordinary", 52), ("expanded", 8),
                             ("q4", 16), ("tail", 2), ("w64", 1), ("p95", 1), ("max", 1)):
            row = stock[key]
            self.assertEqual(row["mean_s"], 8 * windows)
            self.assertEqual(row["seconds_per_page"], 8 / 3)
            self.assertEqual(row["pages_per_minute"], 22.5)
        tests = result["comparisons"]["all_vs_stock"]
        self.assertEqual(tests["total"],
                         dict(delta_ns=[384 * SECOND, 320 * SECOND], mean_delta_ns=352 * SECOND,
                              span_ns=128 * SECOND, reduction_pct=35200 / 577, outcome="faster"))
        self.assertEqual(tests["w02"]["delta_ns"], [6 * SECOND, 5 * SECOND])

    def test_populations_and_pass_ranks(self):
        sequence = list(range(1, 65))
        reverse = sequence[::-1]
        stock = c.verify(fixture([sequence, 5, 4, reverse]))["arms"]["stock"]
        dense = [2, 23, 42, 62]
        expanded = [1, 16, 17, 32, 33, 48, 49, 64]
        other = [j for j in sequence if j not in dense]
        ordinary = [j for j in other if j not in expanded]
        for key, indexes in (("dense", dense), ("other", other), ("ordinary", ordinary),
                             ("expanded", expanded), ("tail", [63, 64]),
                             *((f"q{i+1}", sequence[16*i:16*i+16]) for i in range(4))):
            self.assertEqual(stock[key]["elapsed_ns"], [sum(indexes), sum(65 - j for j in indexes)])
        self.assertEqual(stock["p95"]["elapsed_ns"], [61, 61])
        self.assertEqual(stock["max"]["elapsed_ns"], [64, 64])
        self.assertEqual(stock["w64"]["elapsed_ns"], [64, 1])

    def test_strict_decisions(self):
        for pair, outcome in (((99, 97), "unresolved"), ((98, 97), "faster"),
                              ((101, 103), "unresolved"), ((102, 103), "slower"),
                              ((99, 101), "unresolved"), ((100, 99), "unresolved")):
            with self.subTest(pair=pair):
                table = c.verify(fixture([100, *pair, 100]))["comparisons"]["all_vs_stock"]
                for metric in table.values():
                    self.assertEqual(metric["outcome"], outcome)
        table = c.verify(fixture([100, 99, 99, 102]))["comparisons"]["all_vs_stock"]
        self.assertEqual(table["dense"]["outcome"], "unresolved")
        row = c.verify(fixture([100, 99, 98, 100]))["comparisons"]["all_vs_stock"]["w02"]
        self.assertEqual((row["mean_delta_ns"], row["outcome"]), (1.5, "faster"))

    def test_invalid_documents(self):
        docs = fixture()
        for wrong in (None, tuple(docs), docs[:-1], docs + docs[:1], docs[1:] + docs[:1]):
            with self.assertRaises(ValueError):
                c.verify(wrong)
        for change in (dict(arm="all"), dict(extra=1), dict(joined="0" * 64), dict(start_ns=-1),
                       dict(start_ns=False), dict(end_ns=6400.0), dict(end_ns=0), dict(end_ns=6399),
                       dict(windows=docs[0]["windows"][1:]), dict(windows=tuple(docs[0]["windows"]))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.verify([dict(docs[0], **change)] + docs[1:])
        docs[1]["start_ns"] -= 1
        with self.assertRaises(ValueError):
            c.verify(docs)

    def test_invalid_windows(self):
        for change in (dict(extra=1), dict(case="w01"), dict(tokens=2.0), dict(tokens=3),
                       dict(output="f" * 64), dict(start_ns=99), dict(end_ns=100),
                       dict(end_ns=201), dict(start_ns=100.0)):
            docs = fixture()
            docs[0]["windows"][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.verify(docs)
        docs = fixture()
        docs[2]["windows"][0]["start_ns"] -= 1
        with self.assertRaises(ValueError):
            c.verify(docs)
        docs = fixture()
        del docs[-1]["windows"][-1]["output"]
        with self.assertRaises(ValueError):
            c.verify(docs)

    def test_bad_reference_even_if_all_agree(self):
        for value in (None, 5, "g" * 64, "A" * 64, "a" * 63, "a" * 65, "a" * 64 + "\n"):
            for key in ("joined", "output"):
                docs = fixture()
                for d in docs:
                    row = d if key == "joined" else d["windows"][0]
                    row[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    c.verify(docs)
        for value in (0, True, 1.0, -1, 24000, "1"):
            docs = fixture()
            for d in docs:
                d["windows"][0]["tokens"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                c.verify(docs)
        docs = fixture()
        for d in docs:
            d["windows"][0]["tokens"] = 23999
        self.assertEqual(c.verify(docs)["schedules"]["decisions"], 23999 + sum(range(2, 65)))

    def test_schedules(self):
        result = c.verify(fixture())["schedules"]
        self.assertEqual(result, c.verify(fixture([10, 15, 50, 1], gap=1000))["schedules"])
        self.assertEqual(result["decisions"], 2080)
        self.assertEqual(result["capacity_floor"], 1040)
        self.assertEqual(result["fifo"], simulate(range(1, 65), True))
        self.assertEqual(result["adjacent"], simulate(range(1, 65), False))
        self.assertEqual(c._schedules([1, 1, 10])["fifo"]["rounds"], 11)
        for lengths in itertools.product(range(1, 5), repeat=5):
            counts = c._schedules(lengths)
            self.assertEqual(counts["capacity_floor"], (sum(lengths) + 1) // 2)
            self.assertEqual(counts["fifo"], simulate(lengths, True))
            self.assertEqual(counts["adjacent"], simulate(lengths, False))


if __name__ == "__main__":
    unittest.main()
