"""CPU-only checks of WP-0109 timing order, decision boundaries and interaction."""

import json
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock109 import ARMS, BLOCKS, interaction, screen, timing_order


class Order(unittest.TestCase):
    def test_balanced_reversals(self):
        self.assertEqual(ARMS, ("packed", "direct", "gate", "up", "both"))
        self.assertEqual(BLOCKS, 10)
        for n in (1, 2):
            names = list(ARMS)
            if n == 2:
                names.extend(a + "-split" for a in ARMS)
            rows = [timing_order(ARMS, n, b) for b in range(BLOCKS)]
            self.assertEqual(rows[0], names)
            for i, row in enumerate(rows):
                self.assertCountEqual(row, names)
                self.assertEqual(row, timing_order(list(ARMS), n, i))
                if i % 2:
                    self.assertEqual(row, rows[i - 1][::-1])
                else:
                    self.assertEqual(row[0], ARMS[i // 2])
            for col in zip(*rows, strict=True):
                self.assertEqual(Counter(col), {k: 2 if n == 1 else 1 for k in names})

    def test_invalid_order(self):
        for bad in (None, "packed", ARMS[:-1], ARMS[::-1], ARMS[:4] + ("up",)):
            with self.assertRaises(RuntimeError):
                timing_order(bad, 1, 0)
        for n in (True, 0, 3, 1.0, "2"):
            with self.assertRaises(RuntimeError):
                timing_order(ARMS, n, 0)
        for block in (False, -1, 10, 1.0, "1"):
            with self.assertRaises(RuntimeError):
                timing_order(ARMS, 2, block)


class Decisions(unittest.TestCase):
    def test_strict_spans(self):
        a = [100] * 10
        b = [98] * 9 + [96]
        for x, y in ((a, b), (b, a)):
            self.assertEqual(screen(x, y)["outcome"], "unresolved")
        b = [98] * 5 + [97] * 4 + [96]
        self.assertEqual(screen(a, b), dict(wins=10, median_delta_ns=2.5,
                                            span_ns=2, outcome="faster"))
        self.assertEqual(screen(b, a), dict(wins=0, median_delta_ns=-2.5,
                                            span_ns=2, outcome="slower"))

    def test_direction_and_pairing(self):
        # A large paired median relative to either span still needs ten wins.
        a = [110] * 9 + [100]
        for last in (100, 101):
            b = [90] * 9 + [last]
            self.assertEqual(screen(a, b), dict(wins=9, median_delta_ns=20,
                                                span_ns=last - 90, outcome="unresolved"))
            self.assertEqual(screen(b, a)["outcome"], "unresolved")
        a = [100] * 4 + [110] * 6
        b = [85] * 6 + [95] * 4
        self.assertEqual(screen(a, b)["median_delta_ns"], 15)
        self.assertEqual(screen(a, a)["outcome"], "unresolved")

    def test_interaction_preserves_blocks(self):
        panel = {k: [100] * 10 for k in ARMS}
        panel["up"] = [95] * 10
        panel["gate"] = [81, 90, 84, 91, 83, 92, 85, 89, 82, 86]
        panel["both"] = [80] * 10
        expected = dict(blocks_ns=[-4, 5, -1, 6, -2, 7, 0, 4, -3, 1],
                        median_ns=0.5, min_ns=-4, max_ns=7)
        self.assertEqual(json.loads(json.dumps(interaction(panel))), expected)
        panel["direct"] = [12345] * 10
        self.assertEqual(interaction(panel), expected)
        panel["gate"] = [90] * 10
        panel["both"] = [85] * 10
        self.assertEqual(interaction(panel)["blocks_ns"], [0] * 10)

    def test_interaction_before_median(self):
        panel = {k: [100] * 10 for k in ARMS}
        panel["gate"] = [100] * 4 + [110] * 6
        panel["both"] = [85] * 6 + [95] * 4
        self.assertEqual(interaction(panel)["median_ns"], 15)

    def test_invalid_samples(self):
        ok = [1] * 10
        panel = {k: ok for k in ARMS}
        for bad in (None, (), ok[:-1], ok + [1], tuple(ok), "0123456789",
                    *([1] * 9 + [x] for x in (True, 0, -1, 1.0, "1", None))):
            for x, y in ((bad, ok), (ok, bad)):
                with self.assertRaises(RuntimeError):
                    screen(x, y)
            for name in ARMS:
                with self.assertRaises(RuntimeError):
                    interaction({**panel, name: bad})
        for bad in (None, [], {}, dict(panel, extra=ok), {k: ok for k in ARMS if k != "direct"}):
            with self.assertRaises(RuntimeError):
                interaction(bad)


if __name__ == "__main__":
    unittest.main()
