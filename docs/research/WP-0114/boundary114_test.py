"""Offline bounds, overlap and bad evidence controls for boundary114.py."""
from itertools import product
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boundary114 as b


def by_prefix(ids, k, window):
    """Direct rule at each recorded next ID. Slice bounds use earlier starts."""
    return [(s+k, j)
            for j in range(k+1, len(ids))
            for s in range(max(0, j-window), j-k)
            if ids[s:s+k] == ids[j-k:j]]


class Boundaries(unittest.TestCase):
    def test_exhaustive(self):
        for length in range(9):
            for ids in product((0, 1), repeat=length):
                for k in range(1, 5):
                    for window in range(1, 10):
                        self.assertEqual(b.matches(ids, k, window), by_prefix(ids, k, window),
                                         (ids, k, window))

    def test_overlap_and_multiple_followers(self):
        self.assertEqual(b.matches([0, 0, 0, 0], 2, 3), [(2, 3)])
        # At j=5 both 0 and 1 follow earlier copies of the single ID 0.
        ids = [0, 0, 1, 1, 0, 1]
        self.assertEqual({ids[i] for i, j in b.matches(ids, 1, 6) if j == 5}, {0, 1})

    def test_full_window(self):
        # Earlier start 0 is included at decision 1024, excluded at 1025.
        for j in (1024, 1025):
            ids = list(range(j-34)) + list(range(34))
            self.assertEqual(b.matches(ids, 34, 1024), [])  # no ID at j
            self.assertEqual(b.matches(ids + [-1], 34, 1024), [(34, j)] if j == 1024 else [])


class Evidence(unittest.TestCase):
    def setUp(self):
        self.obj = json.loads(b.pinned(b.OLD / "fragments.json"))["parts"]
        self.stream = json.loads((b.OLD / "raw-evidence/output-0-1.json").read_bytes())

    def test_wrong_setting(self):
        self.stream["kwargs"]["ngram_whitelist_token_ids"] = [223]
        with self.assertRaisesRegex(ValueError, "unexpected rule"):
            b.read_stream(2, self.stream, self.obj)

    def test_bad_fragment(self):
        self.obj["223"] = ""
        with self.assertRaisesRegex(ValueError, "bad alignment"):
            b.read_stream(2, self.stream, self.obj)

    def test_false_repeat_in_truth(self):
        ids, text = b.read_stream(2, self.stream, self.obj)
        truth = json.loads(b.pinned(b.OLD / "truth.json"))
        truth[3]["lines"][9][0] = "unrelated"
        with self.assertRaisesRegex(ValueError, "truth mismatch"):
            b.explain(2, ids, text, truth, 195, 236)

    def test_wrong_earlier_index(self):
        ids, text = b.read_stream(2, self.stream, self.obj)
        truth = json.loads(b.pinned(b.OLD / "truth.json"))
        with self.assertRaisesRegex(ValueError, "wrong left edge"):
            b.explain(2, ids, text, truth, 194, 236)


if __name__ == "__main__":
    unittest.main(verbosity=2)
