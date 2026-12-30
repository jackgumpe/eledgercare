"""CPU controls using the old synthetic fixtures and one archived B conflict."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0121"), str(HERE.parent / "WP-0119")]
import bytes119
import options121 as prior
from byte122 import select
from options121_test import H, KEY, PARTS, SUFFIX, FULL, bounded, vector

MODES = ("first", "second", "horizontal")
RAW = {14: b",", 81: b"\x82", 82: b"\xc2"}


def never(k):
    raise AssertionError(f"unexpected raw lookup {k}")


class ByteOption(unittest.TestCase):
    def test_archived_shifted_input(self):
        h, event, _, values = bytes119.frontier()
        receipt = bytes119.checked(HERE.parents[1] / "coordination/WP-0120/pieces.json",
                                   "1f3420b95e32236c8a72d314d0574839bddd3b40880013d81719da8e55f14b4d")
        proof = receipt["proofs"]["118/8/196"]
        self.assertEqual(proof["prefix"], event["prefix"])
        self.assertEqual(proof["header"], "<BLOCK>text[55,")
        self.assertEqual(receipt["decoder"], "ByteLevel")
        records = receipt["records"]
        direct = {*range(33, 127), *range(161, 173), *range(174, 256)}
        inv = {chr(k): k for k in direct}
        inv.update({chr(256+i): k for i, k in enumerate(sorted(set(range(256))-direct))})
        calls = []

        def piece(k):
            return records[str(k)]["part"]  # absent record is a test failure

        def raw(k):
            rec = records[str(k)]
            data = bytes(inv[c] for c in rec["raw"]) if rec["kind"] == "ordinary" else None
            calls.append((k, data))
            return data

        for key, part in event["parts"].items():
            self.assertEqual(piece(int(key)), part)
        for mode, k, rank, reason in (("first", 201, 10, "legal_survivor"),
                                      ("second", 262, 37, "second_survivor"),
                                      ("horizontal", 262, 37, "horizontal_survivor")):
            old = prior.select(mode, h, values, piece)
            self.assertEqual(old, event["decision"])
            calls.clear()
            new = select(mode, h, values, piece, raw)
            self.assertEqual(calls, [(14, b","), (227, b"\x82")])
            self.assertEqual(new, dict(old, choice=k, rank=rank, reason=reason, witness=SUFFIX))
            self.assertEqual("".join(map(piece, [k] + new["witness"])), proof["extensions"][str(k)])
            json.dumps(new, allow_nan=False)

    def test_impossible_vs_missing_incomplete_or_well_formed(self):
        scores = vector(223, 40, 81, 201)
        old = prior.select("first", H, scores, PARTS.get)
        self.assertEqual(old["reason"], "unknown_candidate")
        for data in (None, b"", b"\xc2", b"\xc3", b"\xef", b"\xf0\x9f", b"\xef\xbf\xbd",
                     b"1", bytearray(b"\x82")):
            self.assertEqual(select("first", H, scores, PARTS.get, {14: b",", 81: data}.get), old)
        for data in (b"\x82", b"\xed\xa0", b"1\x80", b"\xf4\x90"):
            d = select("first", H, scores, PARTS.get, {14: b",", 81: data}.get)
            self.assertEqual((d["choice"], d["rank"]), (201, 3))

    def test_exact_comma_required(self):
        scores = vector(223, 40, 81, 201)
        for comma in (None, b"", b"5,", b".", bytearray(b",")):
            def raw(k):
                self.assertEqual(k, 14)
                return comma
            self.assertEqual(select("first", H, scores, PARTS.get, raw)["choice"], 40)
        fused = {**PARTS, 2315: "5", 14: "5,"}
        self.assertEqual(select("first", H, scores, fused.get, never)["reason"], "unknown_candidate")

    def test_do_not_repair_trigger_or_invent_text(self):
        scores = vector(223, 40, 81, 201)
        for parts in ({40: None}, {40: "1"}, {223: None}, {2315: None},
                      {81: "\ufffd"}, {81: FULL + "x"}, {81: ""}):
            p = {**PARTS, **parts}.get
            self.assertEqual(select("first", H, scores, p, never), prior.select("first", H, scores, p))
        self.assertEqual(select("first", H, vector(223, 81, 201), PARTS.get, never)["reason"],
                         "unknown_native")
        for mode in MODES:
            for ids in (H + [201], [prior._b.PAGE] + KEY, [prior._b.PAGE] + [302]*20000):
                self.assertEqual(select(mode, ids, scores, PARTS.get, never),
                                 prior.select(mode, ids, scores, PARTS.get))

    def test_second_scan_and_ties(self):
        scores = vector(223, 40, 201, 81, 262)
        scores[81] = scores[262]
        for mode in MODES:
            self.assertEqual(select(mode, H, scores, PARTS.get, {}.get),
                             prior.select(mode, H, scores, PARTS.get))
        for mode in ("second", "horizontal"):
            got = select(mode, H, scores, PARTS.get, RAW.get)
            self.assertEqual((got["choice"], got["rank"]), (262, 4))

    def test_first_survives_failed_retry(self):
        for k, reason in ((82, "unknown_candidate"), (prior._b.BLOCK, "control"),
                          (42, "unknown_candidate")):
            parts = {**PARTS, 42: FULL + "payload"}
            scores = vector(223, 40, 81, 201, k, 262)
            first = select("first", H, scores, parts.get, RAW.get)
            self.assertEqual(first["choice"], 201)
            self.assertEqual(select("second", H, scores, parts.get, RAW.get), first)
            h = select("horizontal", H, scores, parts.get, RAW.get)
            self.assertEqual(h, dict(first, choice=40, reason=reason, witness=None, rank=1))

    def test_witness_barriers(self):
        planted = [prior._b.PAGE, *KEY[1:], 262, 19, *H]
        for h, change, reason in ((bounded(8, 10), {}, "insufficient_budget"),
                                  (bounded(9, 9), {}, "insufficient_budget"),
                                  (H, {63: None}, "uncertified_tail"),
                                  (planted, {}, "blocked_witness")):
            scores = vector(223, 40, 81, 45, 262, 46)
            piece = {**PARTS, **change}.get
            first = select("first", h, scores, piece, RAW.get)
            self.assertEqual(first["choice"], 45)
            self.assertEqual(select("second", h, scores, piece, RAW.get), first)
            self.assertEqual(select("horizontal", h, scores, piece, RAW.get)["reason"], reason)


if __name__ == "__main__":
    unittest.main(verbosity=2)
