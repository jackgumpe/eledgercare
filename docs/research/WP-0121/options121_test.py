"""Constructed decision controls. Scores and ordinary ID spellings are synthetic."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from options121 import select, _b as b

KEY = [*range(500, 529), b.BLOCK, 2067, 61, 2315, 14]
H = [b.PAGE, *KEY, 223, 900, b.PAGE, *KEY]
FULL = "172,606,206]<FORK>"
PARTS = {b.BLOCK: "<BLOCK>", 2067: "text", 61: "[", 2315: "55", 14: ",",
         223: " ", 201: "\n", 262: "  ", 19: "1", 8834: "999", 63: "]",
         b.FORK: "<FORK>", 27: "9", 40: " (", 42: "107,5,", 44: "172,",
         45: "\n" + FULL, 46: FULL, 47: "\t", 48: "\n６", 49: "1,\n"}
SUFFIX = [19, 14, 8834, 14, 8834, 63, b.FORK]


def vector(*tokens):
    values = [-100.0] * b.VOCAB
    for i, k in enumerate(tokens):
        values[k] = float(len(tokens) - i)
    return values


def bounded(page_left, total_left):
    length = 20000 - page_left
    start = 24000 - total_left - length
    return ([b.PAGE, b.PAGE] + [900]*(start-3) + [b.PAGE] +
            [901]*(length-69) + KEY + [223] + KEY)


class Options(unittest.TestCase):
    def check_barrier(self, reason, values, pieces=PARTS, h=H):
        old = b.decide("B", h, values, pieces.get, set())
        self.assertEqual(old["reason"], "legal_survivor")
        self.assertEqual(select("second", h, values, pieces.get), old)
        horizontal = select("horizontal", h, values, pieces.get)
        self.assertEqual(horizontal, dict(old, choice=old["native"], rank=1,
                                         reason=reason, witness=None))

    def test_first_is_B_and_second_is_next_certified(self):
        h = H.copy()
        scores = vector(223, b.EOS, 40, 201, 42, 262, 44)
        old = b.decide("B", h, scores, PARTS.get, set())
        self.assertEqual(select("first", h, scores, PARTS.get), old)
        self.assertEqual((old["choice"], old["rank"], old["witness"]), (201, 2, SUFFIX))
        snapshot = scores.copy()
        for mode in ("second", "horizontal"):
            got = select(mode, h, scores, PARTS.get)
            self.assertEqual(got, dict(old, choice=262, rank=4, witness=SUFFIX,
                                       reason=mode + "_survivor"))
            json.dumps(got, allow_nan=False)
        self.assertEqual((h, scores), (H, snapshot))

    def test_native_and_B_abstentions(self):
        for top, reason in ((201, "viable_native"), (81, "unknown_native"),
                            (b.BLOCK, "control"), (40, "unknown_candidate")):
            values = vector(223, top, 227, 262)
            expected = b.decide("B", H, values, PARTS.get, set())
            self.assertEqual(expected["reason"], reason)
            for mode in ("first", "second", "horizontal"):
                self.assertEqual(select(mode, H, values, PARTS.get), expected)
        for h in ([b.PAGE] + KEY, [b.PAGE] + [300]*20000, H + [201]):
            values = vector(223, 40, 201, 262)
            old = b.decide("B", h, values, PARTS.get, set())
            for mode in ("second", "horizontal"):
                self.assertEqual(select(mode, h, values, PARTS.get), old)

    def test_unknowns_and_controls_cannot_be_skipped(self):
        for text in (None, "", "\ufffd", "\ud800", FULL + "payload"):
            self.check_barrier("unknown_candidate", vector(223, 40, 201, 227, 262),
                               {**PARTS, 227: text})
        for k in (0, b.PAGE, b.EOS, b.BLOCK, b.FORK):
            self.check_barrier("control", vector(223, 40, 201, k, 262), h=[b.PAGE] + H)

    def test_tie_break_and_second_has_no_spacing_filter(self):
        values = vector(223, 40, 262, 201, 48, 44)
        values[201] = values[262]
        self.assertEqual(select("first", H, values, PARTS.get)["choice"], 201)
        self.assertEqual(select("second", H, values, PARTS.get)["choice"], 262)
        values = vector(223, 40, 201, 48, 47)
        self.assertEqual(select("second", H, values, PARTS.get)["choice"], 48)
        self.assertEqual(select("horizontal", H, values, PARTS.get)["choice"], 47)

    def test_horizontal_applies_only_before_first_digit(self):
        for fragment in ("\r", "\u00a0", " \n１７", "\v", "\u2003"):
            values = vector(223, 40, 72, 49)
            got = select("horizontal", H, values, {**PARTS, 72: fragment}.get)
            self.assertEqual((got["choice"], got["rank"]), (49, 3))
        for fragment in ("\t６", " 172,", "0", "  ", FULL):
            got = select("horizontal", H, vector(223, 40, 72), {**PARTS, 72: fragment}.get)
            self.assertEqual((got["choice"], got["rank"]), (72, 2))

    def test_exclusions_even_on_a_witness(self):
        values = vector(223, 40, 201, 262, 44)
        h = [b.PAGE, *KEY[1:], 262, 19, *H]
        self.assertEqual(b._bans(h), {223})
        self.assertIn(19, b._bans(h + [262]))
        self.check_barrier("blocked_witness", values, h=h)
        h = [*KEY, 262, *H]
        self.assertEqual(b._bans(h), {223, 262})
        self.assertEqual(select("second", h, values, PARTS.get)["choice"], 44)

    def test_no_skipping_short_budget_or_missing_spelling(self):
        values = vector(223, 40, 45, 262, 46)
        for page, total in ((8, 10), (9, 9)):
            self.check_barrier("insufficient_budget", values, h=bounded(page, total))
        for mode in ("second", "horizontal"):
            got = select(mode, bounded(9, 10), values, PARTS.get)
            self.assertEqual((got["choice"], got["witness"]), (262, SUFFIX))
        self.check_barrier("uncertified_tail", values, {**PARTS, 63: None})

    def test_deep_rank_and_bad_inputs(self):
        dead = range(1000, 1500)
        got = select("second", H, vector(223, 40, 201, *dead, 262),
                     {**PARTS, **dict.fromkeys(dead, ".")}.get)
        self.assertEqual((got["choice"], got["rank"]), (262, 503))
        with self.assertRaises(ValueError):
            select("other", H, vector(223), PARTS.get)
        with self.assertRaises(ValueError):
            select("second", H, [float("nan")]*b.VOCAB, PARTS.get)


if __name__ == "__main__":
    unittest.main(verbosity=2)
