"""Archived controls and synthetic CPU faults. No record here is a generation."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recovery115 as r


def synthetic(case):
    # Construct a positive format control by dropping an extra comma or orphan.
    # Keep the edited ID, slice and length fields consistent for admission.
    row = json.loads((r.ARCHIVE / f"output-{case}.json").read_bytes())
    first, last = {"w23": (447, 448), "w42": (651, 660), "w62": (859, 867)}[case]
    ids, watch = row["token_ids"], row["witness"]
    del ids[first:last]
    parts = json.loads((r.OLD / "fragments.json").read_bytes())["parts"]
    row["raw"] = "".join(parts[str(t)] for t in ids)
    row["raw_sha256"] = r.digest(row["raw"].encode())
    row["parsed"] = r.raw113.slices(row["raw"], row["rasters"])
    n = row["count"] = len(ids)
    watch["decode_positions_checked"] = 12*n
    for field in ("layout", "forwards", "page", "ngram"):
        watch[field] = n+1
    for field in watch["layers"]:
        watch["layers"][field] = [n if field in ("decode", "attend") else n+1]*12
    return row


class Records(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.control = self.path / "output-w02.json"
        self.control.write_bytes((r.ARCHIVE / self.control.name).read_bytes())
        for case in ("w23", "w42", "w62"):
            (self.path / f"output-{case}.json").write_text(json.dumps(synthetic(case)))

    def test_archive(self):
        score = r.score(r.ARCHIVE, r.ARCHIVE)
        self.assertFalse(score["recovered"])
        self.assertTrue(score["control_byte_exact"])
        a = score["archive"]
        self.assertEqual(a, score["candidate"])
        self.assertEqual(a["failed_pages"], [67, 124, 184])
        self.assertEqual(a["ids"], dict(expected=264, observed=198, matched=198,
                                       missing=66, extra=0, in_order_pages=9))
        self.assertEqual(a["lines"]["missing"], 138)
        self.assertEqual(a["retained_duplicate_occurrences"], 10)
        self.assertFalse(a["raw_repeat_pages"] or a["token_loop_windows"])
        for page in a["pages"]:
            if not page["failure"]:
                self.assertTrue(page["tops_increasing"] and page["bounded"])
                self.assertEqual(len(page["boxes"]), 24)
                self.assertEqual(page["vertical_overlap_after"], [])

    def test_synthetic_positive(self):
        score = r.score(r.ARCHIVE, self.path)
        self.assertTrue(score["recovered"])
        self.assertEqual(score["recovered_pages"], [67, 124, 184])
        self.assertEqual(score["regressed_pages"], [])
        c = score["candidate"]
        self.assertEqual((c["ids"]["matched"], c["lines"]["matched"]), (264, 552))
        self.assertEqual(c["retained_duplicate_occurrences"], 16)
        self.assertEqual(c["duplicates"]["432"]["retained_pages"], [67, 67])
        self.assertEqual(c["duplicates"]["466"]["retained_pages"], [68, 69])

    def test_control_whitespace_and_wrong_reference(self):
        self.control.write_bytes(self.control.read_bytes() + b" ")
        score = r.score(r.ARCHIVE, self.path)
        self.assertFalse(score["control_byte_exact"] or score["recovered"])
        self.assertEqual(score["candidate"]["failed_pages"], [])
        with self.assertRaisesRegex(ValueError, "reference mismatch"):
            r.score(self.path, self.path)

    def test_invalid_record_and_missing_file(self):
        bad = self.path / "output-w23.json"
        for fault in ("stop", "parsed", "hash", "file"):
            row = synthetic("w23")
            if fault == "stop":
                row["stop"] = "length"
            elif fault == "parsed":
                row["parsed"][1]["source_page"] = 67
            elif fault == "hash":
                row["raw_sha256"] = "0"*64
            bad.write_text(json.dumps(row))
            if fault == "file":
                bad.unlink()
            score = r.score(r.ARCHIVE, self.path)
            self.assertFalse(score["recovered"], fault)
            self.assertEqual(score["candidate"]["rejected_pages"], [67, 68, 69])
            self.assertEqual(score["candidate"]["ids"]["missing"], 66)
            self.assertEqual(score["regressed_pages"], [68, 69])

    def test_token_loop(self):
        self.assertIsNone(r.token_loop([1, 2, 1, 2]))
        self.assertEqual(r.token_loop([4, 1, 2, 1, 2, 1, 2]), dict(start=1, period=2))
        row = synthetic("w23")
        row["token_ids"][15:21] = [223, 14]*3
        (self.path / "output-w23.json").write_text(json.dumps(row))
        result = r.score(r.ARCHIVE, self.path)
        self.assertEqual(result["candidate"]["token_loop_windows"], ["w23"])
        self.assertFalse(result["recovered"])


class PageFaults(unittest.TestCase):
    def setUp(self):
        self.raw = synthetic("w23")["parsed"][0]["raw"]
        self.blocks = self.raw.split("<BLOCK>")
        self.copy = next(b for b in self.blocks if "Order 432" in b)

    def assess(self, raw):
        return r.page_score(r.TRUTH[66], raw)

    def test_invalid_box(self):
        for box in ("56, 475, 56, 507", "56, 475, 616, 1000", "56,, 475, 616, 507"):
            page = self.assess(self.raw.replace("56, 475, 616, 507", box))
            self.assertTrue(page["failure"])
            self.assertEqual((len(page["ids"]["missing"]), len(page["lines"]["missing"])), (22, 46))

    def test_row_order_and_overlap(self):
        same = self.assess(self.raw.replace("[56, 475,", "[56, 434,"))
        self.assertTrue(same["literal"] and same["bounded"])
        self.assertFalse(same["tops_increasing"] or same["ok"])
        overlap = self.assess(self.raw.replace("[56, 475,", "[56, 465,"))
        self.assertTrue(overlap["vertical_overlap_after"] and overlap["ok"])

    def test_missing_and_extra_legitimate_copy(self):
        block = "<BLOCK>" + self.copy
        short = self.assess(self.raw.replace(block, "", 1))
        self.assertEqual(short["ids"]["missing"], ["432"])
        self.assertEqual(len(short["lines"]["missing"]), 2)
        for raw in (self.raw, self.raw.replace("[56, 475,", "[56,, 475,")):
            page = self.assess(raw + block)
            self.assertEqual(max(page["raw_repeats"].values()), 3)
            self.assertFalse(page["ok"])
            if not page["failure"]:
                self.assertEqual(page["ids"]["extra"], ["432"])
                self.assertEqual(len(page["lines"]["extra"]), 2)

    def test_order_and_literal_independent_of_counts(self):
        raw = self.raw.replace("Order 424", "Order TMP").replace("Order 425", "Order 424")
        page = self.assess(raw.replace("Order TMP", "Order 425"))
        self.assertFalse(page["ids"]["missing"] or page["ids"]["extra"] or page["ids"]["in_order"])
        self.assertFalse(page["ok"])
        page = self.assess(self.raw.replace("local shop.", "local Shop.", 1))
        self.assertTrue(page["ids"]["in_order"])
        self.assertFalse(page["ok"] or page["literal"] or page["lines"]["in_order"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
