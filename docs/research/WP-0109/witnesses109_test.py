"""Standard-library checks using the original archive and mutated captures."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import witnesses109 as w


class WitnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE.parent / "WP-0107/evidence/trial-10.json").read_bytes()
        cls.groups = json.loads(cls.raw)["predictions"]
        cls.original = {}
        cls.readings = []
        for label, group in cls.groups.items():
            stage = label.split("-")[1]
            if stage == "down":
                continue
            for row in group:
                cls.original[row["case"], stage] = row
                native, old = row["actual"]
                for arm in (stage, "both"):
                    cls.readings.append(dict(case=row["case"], stage=stage, arm=arm,
                                             coordinate=row["coordinate"].copy(), expert=row["expert"],
                                             native=native, previous_grid=old, candidate=native))

    def test_archive_and_counts(self):
        actual = w.targets()
        self.assertEqual(actual, self.original)
        self.assertEqual(len(actual), 275)
        self.assertEqual(len({case for case, _ in actual}), 219)
        self.assertEqual(actual["forced-one", "gate"]["actual"], [0xbd31, 0xbd30])
        actual["forced-one", "gate"]["actual"][0] = 1
        self.assertEqual(w.targets(), self.original)
        result = w.verify(self.readings[::-1])
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertIs(result["passed"], True)
        self.assertEqual(result["targets"], {"gate": 139, "up": 136})
        self.assertEqual((result["checked"], result["matched"], result["differences"]), (550, 550, []))
        self.assertEqual(result["by_arm"], {k: dict(checked=n, matched=n)
                                           for k, n in (("gate", 139), ("up", 136), ("both", 275))})

    def test_corrupt_history(self):
        altered = deepcopy(self.groups)
        altered["forced-gate"][0]["expert"] = 5
        history = json.loads(self.raw)
        history["predictions"] = altered
        for raw in (self.raw[:-10], json.dumps(history).encode()):
            with patch.object(Path, "read_bytes", return_value=raw):
                with self.assertRaisesRegex(ValueError, "archive"):
                    w.verify(self.readings)

    def test_incomplete_or_duplicate(self):
        rows = self.readings
        for bad in (None, tuple(rows), [], rows[:-1], rows + rows[:1],
                    rows[1:] + rows[1:2], [None] + rows[1:]):
            with self.assertRaises(ValueError):
                w.verify(bad)

    def test_wrong_fields_and_types(self):
        row = self.readings[0]
        self.assertEqual(row["coordinate"], [0, 2, 71])
        for change in (dict(extra=0), dict(case="forced-next"), dict(stage="up"), dict(stage=[]),
                       dict(arm="gate-split"), dict(arm="packed"), dict(arm="up"), dict(arm=None),
                       dict(coordinate=[False, 2, 71]), dict(coordinate=[0, 2, 71.0]),
                       dict(coordinate=[0, 2, 70]), dict(coordinate=(0, 2, 71)), dict(coordinate=[]),
                       dict(expert=4.0), dict(expert=5), dict(native=row["native"]+1),
                       dict(previous_grid=row["native"]), dict(previous_grid=float(row["previous_grid"])),
                       dict(candidate=1.0), dict(candidate=False), dict(candidate=-1), dict(candidate=65536)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                w.verify([row | change] + self.readings[1:])
        for k in row:
            with self.subTest(missing=k), self.assertRaises(ValueError):
                w.verify([{key: value for key, value in row.items() if key != k}] + self.readings[1:])

    def test_mismatches_survive(self):
        rows = deepcopy(self.readings)
        changed = [rows[0], rows[1], next(r for r in rows if r["arm"] == "up")]
        for row, word in zip(changed, (changed[0]["previous_grid"], 0x8000, 0xffff), strict=True):
            row["candidate"] = word
        result = w.verify(rows)
        self.assertIs(result["passed"], False)
        self.assertEqual(result["matched"], 547)
        self.assertEqual(result["differences"], changed)
        for entry in result["by_arm"].values():
            self.assertEqual(entry["checked"] - entry["matched"], 1)
        rows[0]["coordinate"][2] = 7
        self.assertEqual(result["differences"][0]["coordinate"], [0, 2, 71])


if __name__ == "__main__":
    unittest.main(verbosity=2)
