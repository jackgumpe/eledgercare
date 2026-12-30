"""Archived rejection plus in-memory acceptance and fault controls. No inference."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0113"
ARCHIVE = OLD / "raw-evidence"
sys.path.insert(0, str(HERE))
before = sys.path.copy()
import grade127 as g
after = sys.path.copy()
try:
    sys.path.insert(0, str(HERE.parent / "WP-0115"))
    from recovery115_test import synthetic
finally:
    sys.path[:] = before


def encode(row):
    return json.dumps(row, allow_nan=False).encode()


class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rasters = json.loads((OLD.parents[1]/"coordination/WP-0113/rasters.json").read_bytes())
        cls.raw = {c: (ARCHIVE/f"output-0-{int(c[1:])-1}.json").read_bytes()
                   for c in g.recovery.REFERENCE}
        cls.doc = json.loads((ARCHIVE/"document-0.json").read_bytes())
        # WP-0115's constructed records restore syntax solely to exercise the gates.
        cls.good = dict(cls.raw)
        cls.joined = deepcopy(cls.doc)
        for c in ("w23", "w42", "w62"):
            row = synthetic(c)
            cls.good[c] = encode(row)
            i = int(c[1:])-1
            cls.joined["outputs"][i] = g.recovery.digest(cls.good[c])
            cls.joined["pages"][3*i:3*i+3] = row["parsed"]

    def check(self, function, data, expected, rasters=None):
        refs = self.rasters if rasters is None else rasters
        inputs = deepcopy((data, refs))
        result = function(data, refs)
        self.assertEqual(inputs, (data, refs))
        self.assertEqual(sys.path, before)
        self.assertEqual(json.loads(encode(result)), result)
        self.assertIs(result["passed"], expected, result["reasons"])
        self.assertEqual(bool(result["reasons"]), not expected)
        return result

    def test_import_and_references(self):
        self.assertEqual(before, after)
        for function, data in ((g.full, self.joined), (g.dense, self.good)):
            broken = deepcopy(self.rasters)
            broken["w01"][0]["page"] = 2
            self.check(function, data, False, broken)
            self.check(function, None, False)

    def test_archive(self):
        a = self.check(g.dense, self.raw, False)
        b = self.check(g.full, self.doc, False)
        for result in (a, b):
            self.assertEqual(result["rejected_pages"], [67, 124, 184])
        self.assertEqual((a["ids"]["matched"], a["lines"]["matched"]), (198, 414))
        self.assertEqual(a["retained_duplicate_occurrences"], 10)
        self.assertEqual((b["matched_ids"], b["repeated_missing_ids"], b["edits"]), (378, 6, 1571))

    def test_positive(self):
        a = self.check(g.dense, self.good, True)
        self.assertEqual((a["ids"]["matched"], a["lines"]["matched"]), (264, 552))
        self.assertEqual(a["duplicates"]["432"]["retained_pages"], [67, 67])
        b = self.check(g.full, self.joined, True)
        self.assertEqual((b["matched_ids"], b["repeated_expected_ids"], b["edits"]), (444, 30, 0))

    def test_dense_record_faults(self):
        self.check(g.dense, dict(self.good, w01=b""), False)
        self.check(g.dense, {"w02": self.good["w02"]}, False)
        for bad in (b"{", None, "text"):
            self.check(g.dense, dict(self.good, w23=bad), False)
        a = self.check(g.dense, dict(self.good, w02=self.good["w02"]+b" "), False)
        self.assertFalse(a["control_byte_exact"])
        self.assertEqual(a["passed_pages"], 12)
        row = json.loads(self.good["w23"])
        b = self.check(g.dense, dict(self.good, w23=encode(dict(row, stop="length"))), False)
        self.assertEqual(b["abnormal_stops"], ["w23"])
        for bad in (dict(eos=True), dict(bail=1), dict(tripwire=None)):
            fault = dict(row, witness=dict(row["witness"], **bad))
            self.check(g.dense, dict(self.good, w23=encode(fault)), False)
        row["token_ids"][15:21] = [223, 14]*3
        c = self.check(g.dense, dict(self.good, w23=encode(row)), False)
        self.assertEqual(c["token_loop_windows"], ["w23"])

    def test_unexpected_raw_repetition(self):
        row = json.loads(self.good["w23"])
        line = g.recovery.TRUTH[66]["lines"][1][0]
        row["raw"] = row["raw"].replace(line, line+" "+line, 1)
        row["raw_sha256"] = g.recovery.digest(row["raw"].encode())
        row["parsed"] = g.raw113.slices(row["raw"], row["rasters"])
        a = self.check(g.dense, dict(self.good, w23=encode(row)), False)
        self.assertEqual(a["raw_repeat_pages"], [67])

    def test_word_error_is_separate(self):
        doc = deepcopy(self.joined)
        doc["pages"][0]["raw"] = doc["pages"][0]["raw"].replace("napkins", "linen")
        q = self.check(g.full, doc, True)
        self.assertEqual((q["mismatch_pages"], q["edits"], q["matched_ids"]), ([1], 1, 444))

    def test_page_order_and_ownership(self):
        doc = deepcopy(self.joined)
        doc["pages"][0], doc["pages"][1] = doc["pages"][1], doc["pages"][0]
        self.check(g.full, doc, False)
        doc = deepcopy(self.joined)
        doc["pages"][0]["raw"] = doc["pages"][0]["raw"].replace("Acorn", "Anchor")
        q = self.check(g.full, doc, False)
        self.assertEqual((q["unowned_pages"], q["matched_ids"]), ([1], 444))

    def test_swap_and_repeated_move(self):
        doc = deepcopy(self.joined)
        p = doc["pages"][3]
        p["raw"] = p["raw"].replace("303", "TEMP").replace("304", "303").replace("TEMP", "304")
        q = self.check(g.full, doc, False)
        self.assertEqual((q["matched_ids"], q["ids_in_order_pages"]), (444, 191))
        doc = deepcopy(self.joined)
        a, b = doc["pages"][47:49]
        a["raw"] += " 407"
        b["raw"] = b["raw"].replace("Order 407", "Order")
        q = self.check(g.full, doc, False)
        self.assertEqual((q["global_missing_ids"], q["global_extra_ids"]), (0, 0))
        self.assertEqual((q["repeated_missing_ids"], q["repeated_extra_ids"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
