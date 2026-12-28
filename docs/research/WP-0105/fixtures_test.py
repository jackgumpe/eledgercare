"""CPU-only tests of fixture coverage and sensitivity to routing errors."""

from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixtures import cases, invalid


def direct(rows):
    # IDs are unique per row. Quotient and remainder recover row and expert.
    return [[64 * r + expert for expert in row] for r, row in enumerate(rows)]


def scatter(rows, *, restore=True):
    """Pack by expert and recover each original slot, or omit that recovery."""
    jobs = sorted((expert, r, slot) for r, row in enumerate(rows)
                  for slot, expert in enumerate(row))
    output = [[None] * 6 for _ in rows]
    for packed, (expert, r, slot) in enumerate(jobs):
        dst, col = (r, slot) if restore else divmod(packed, 6)
        output[dst][col] = expert + (r << 6)
    return output


class FixturesTest(unittest.TestCase):
    def test_coverage(self):
        valid = cases()
        self.assertEqual([len(rows) for rows in valid.values()], [1, 1] + [2] * 14)
        self.assertEqual(len({tuple(map(tuple, rows)) for rows in valid.values()}), 16)
        overlaps = Counter()
        experts = [set(), set()]
        for name, rows in valid.items():
            with self.subTest(name=name):
                for row in rows:
                    self.assertEqual(len(row), 6)
                    self.assertEqual(len(set(row)), 6)
                    self.assertTrue(all(0 <= e < 64 for e in row))
                    self.assertNotIn(row, [sorted(row), sorted(row, reverse=True)])
                if len(rows) == 2:
                    overlaps[len(set(rows[0]) & set(rows[1]))] += 1
                    for seen, row in zip(experts, rows, strict=True):
                        seen.update(row)
        self.assertEqual(overlaps, Counter({k: 2 for k in range(7)}))
        self.assertEqual(experts, [set(range(64)), set(range(64))])
        self.assertEqual(valid["apart"], valid["one"] + valid["next"])
        self.assertEqual(valid["swap"], valid["apart"][::-1])
        self.assertEqual(valid["reverse"][1], valid["reverse"][0][::-1])

    def test_format_and_ownership(self):
        self.assertTrue(cases().keys().isdisjoint(invalid()))
        for factory in (cases, invalid):
            routes = factory()
            self.assertIs(type(routes), dict)
            self.assertEqual(list(routes.items()), list(factory().items()))
            seen = set()
            for name, rows in routes.items():
                self.assertRegex(name, r"^[a-z][a-z0-9_]{0,15}$")
                self.assertIs(type(rows), list)
                for row in rows:
                    self.assertIs(type(row), list)
                    self.assertNotIn(id(row), seen)
                    seen.add(id(row))
                    self.assertTrue(all(type(e) is int for e in row))
            original = factory()
            next(iter(routes.values()))[0][0] = 999
            self.assertEqual(original, factory())
            self.assertNotEqual(routes, original)

    def test_single_faults(self):
        bad = invalid()
        self.assertEqual(set(bad), {prefix + kind for prefix in ("", "pair_")
                                    for kind in ("negative", "large", "duplicate")})
        for name, rows in bad.items():
            with self.subTest(name=name):
                self.assertEqual(len(rows), 2 if name.startswith("pair_") else 1)
                faults = []
                for r, row in enumerate(rows):
                    self.assertEqual(len(row), 6)
                    faults.extend((r, "negative") for e in row if e < 0)
                    faults.extend((r, "large") for e in row if e > 63)
                    faults.extend([(r, "duplicate")] * (6 - len(set(row))))
                kind = name.removeprefix("pair_")
                self.assertEqual(faults, [(len(rows) - 1, kind)])
                if kind != "duplicate":
                    self.assertEqual(len({min(63, max(0, e)) for e in rows[-1]}), 6)

    def test_wrong_scatter(self):
        for name, rows in cases().items():
            with self.subTest(name=name):
                expected = direct(rows)
                self.assertEqual(scatter(rows), expected)
                broken = scatter(rows, restore=False)
                self.assertNotEqual(broken, expected)
                # Unordered checks would pass even with the wrong scatter.
                self.assertCountEqual(sum(broken, []), sum(expected, []))

    def test_stale_replay(self):
        captured, previous = {}, {}
        for name, rows in cases().items():
            with self.subTest(name=name):
                current = direct(rows)
                if len(rows) in previous:
                    self.assertNotEqual(scatter(previous[len(rows)]), current)
                    self.assertNotEqual(scatter(captured[len(rows)]), current)
                captured.setdefault(len(rows), rows)
                previous[len(rows)] = rows
        # Even the sets of experts per row agree across this transition.
        valid = cases()
        self.assertEqual(list(map(set, valid["aligned"])), list(map(set, valid["reverse"])))
        self.assertNotEqual(scatter(valid["aligned"]), direct(valid["reverse"]))

    def test_first_row_after_discard(self):
        for name, rows in cases().items():
            if len(rows) == 2:
                with self.subTest(name=name):
                    first, second = scatter(rows)
                    second[:] = [-1] * 6
                    self.assertEqual(first, direct([rows[0]])[0])
                    # A scratch buffer keyed only by expert loses the first
                    # row's result exactly where the second row chose it too.
                    scratch = {e: 64 * r + e for r, row in enumerate(rows) for e in row}
                    stale = [scratch[e] for e in rows[0]]
                    differences = sum(a != b for a, b in zip(first, stale, strict=True))
                    self.assertEqual(differences, len(set(rows[0]) & set(rows[1])))


if __name__ == "__main__":
    unittest.main()
