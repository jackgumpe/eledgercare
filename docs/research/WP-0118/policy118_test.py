"""Local controls for the two first-comma selectors, with no runtime or tokenizer."""
import ast
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import policy118 as p

KEY = [300]*29 + [p.BLOCK, 2067, 61, 3661, 14]
PREFIX = [p.PAGE, *KEY, 223, 7792, p.PAGE, *KEY]
PARTS = {p.PAGE:"<PAGE>", p.BLOCK:"<BLOCK>", p.FORK:"<FORK>", 2067:"text",
         61:"[", 3661:"56", 14:",", 63:"]", 19:"1", 8834:"999", 27:"9",
         223:" ", 201:"\n", 262:"  ", 7792:"107", 40:"poly"}


def scores(*ids):
    s = [-100.0]*p.VOCAB
    for i, token in enumerate(ids):
        s[token] = float(len(ids)-i)
    return s


def call(arm, x=PREFIX, s=None, pieces=PARTS, used=None):
    return p.decide(arm, x, s if s is not None else scores(223, 40, 201),
                    pieces.get, used if used is not None else set())


class Policy(unittest.TestCase):
    def test_controls_and_exposure(self):
        used = set()
        a = call("A", used=used)
        self.assertEqual((a["choice"], a["native"], a["free"], a["blocked"]), (223, 40, 223, [223]))
        self.assertEqual(used, {tuple(KEY)})
        self.assertEqual(call("A", PREFIX+[223, p.PAGE]+KEY, used=used)["reason"], "used_suffix")
        self.assertEqual(call("S")["choice"], 40)
        self.assertEqual(call("B")["choice"], 201)
        self.assertEqual(p._bans(PREFIX+[223]), {7792})
        self.assertFalse(p._bans(PREFIX+[201]))
        self.assertTrue(call("B")["witness"])
        json.dumps(a, allow_nan=False)

    def test_preserve_native(self):
        for fragment in ("1", " 107,", "0", "１０7", "107, 5", "107, 624, 140]", "\n", "  "):
            r = call("A", pieces={**PARTS, 40:fragment})
            self.assertEqual((r["choice"], r["reason"]), (40, "viable_native"), fragment)
        for fragment in (None, "", "\ufffd", "1,624,140]<FORK>payload"):
            self.assertEqual(call("B", pieces={**PARTS, 40:fragment})["reason"], "unknown_native")
        for token in (p.PAGE, p.FORK, p.BLOCK):
            self.assertEqual(call("A", s=scores(223,token,201))["choice"], token)

    def test_full_fragment_errors(self):
        for fragment in ("999", " 107,,", "107,56,", "107,624,107]", " ١٠٧, 624,140]x"):
            a = call("A", pieces={**PARTS,40:fragment})
            self.assertEqual(a["reason"], "restore_space", fragment)
        for fragment in ("0,", "107, 5", "107, 624, 1", "１０7,624,140]<FORK>"):
            pieces = {**PARTS, 201:fragment}
            b = call("B", pieces=pieces)
            self.assertEqual(b["choice"], 201)
            suffix = "".join(pieces[i] for i in b["witness"])
            self.assertEqual(p._completion(56, fragment+suffix), "")

    def test_lazy_ranking_ties_and_uncertainty(self):
        # Ten impossible native choices and a tie between viable survivors.
        bad = list(range(500,510))
        s = scores(223,*bad,201,262)
        s[262] = s[201]
        pieces = {**PARTS, **dict.fromkeys(bad,"107,,")}
        b = call("B", s=s, pieces=pieces)
        self.assertEqual((b["choice"], b["rank"]), (201, 11))
        pieces[bad[7]] = None
        self.assertEqual(call("B", s=s, pieces=pieces)["reason"], "unknown_candidate")
        s[14] = s[223]
        self.assertEqual(call("A", s=s)["free"], 14)

    def test_current_block_only(self):
        # IDs in earlier payloads and title levels need no decoding.
        x = PREFIX[:-34] + [p.BLOCK, 99, 100, p.FORK] + KEY
        self.assertEqual(call("A", x)["choice"], 223)
        for change in ({3661:"999"}, {2067:"title"}, {3661:"56, 7"}, {2067:None}):
            self.assertEqual(call("A", pieces={**PARTS, **change})["reason"], "unsupported_context")
        key = [300]*34
        self.assertEqual(call("B", [p.PAGE]+key+[223]+key)["choice"], 40)
        split = [300]*28+[p.BLOCK,2067,61,3661,p.PAGE,14]
        self.assertEqual(call("A", [p.PAGE]+split+[223]+split)["reason"], "unsupported_context")

    def test_budget_exact_boundaries(self):
        # Seven tail IDs, one choice, one payload and one stop.
        for page_left, total_left, choice in ((9,10,223), (8,10,40), (9,9,40)):
            on_page = 20000-page_left
            before = 24000-total_left-on_page
            x = ([p.PAGE,p.PAGE]+[50]*(before-3)+[p.PAGE]+
                 [50]*(on_page-69)+KEY+[223]+KEY)
            a = call("A", x)
            self.assertEqual(a["choice"], choice, a)
        self.assertEqual(call("B", pieces={**PARTS,63:None})["reason"], "uncertified_tail")

    def test_masks_limits_and_bad_evidence(self):
        for gap in (990,991):
            x = KEY+[223]+[90]*(gap-35)+KEY
            self.assertEqual(p._bans(x), {223} if gap == 990 else set())
        self.assertEqual(call("A", [p.PAGE]+[2]*20000)["native"], p.PAGE)
        self.assertEqual(call("B", [p.PAGE]*3+[2]*20000)["choice"], p.EOS)
        self.assertEqual(call("B", [p.PAGE]*4)["free"], p.EOS)
        with self.assertRaisesRegex(ValueError, "empty native support"):
            call("A", [p.PAGE]*3+[2]*19960+[p.EOS]+[2]*39)
        for s in ([], [float("nan")]*p.VOCAB):
            with self.assertRaises(ValueError):
                call("S", s=s)


class Grammar(unittest.TestCase):
    def test_completed_and_partial_values_against_pinned_reader(self):
        src = (HERE.parent/"WP-0015/astra/formats.py").read_bytes()
        node, = [n for n in ast.parse(src).body if isinstance(n, ast.Assign)
                 and getattr(n.targets[0],"id",None) == "BLOCK"]
        rule = re.compile(ast.literal_eval(node.value.args[0]))
        for top in ("0","006","１０7","998","999"):
            for right in ("5","56","57","999","1000"):
                for bottom in ("0","107","999"):
                    text = f"{top}, {right}, {bottom}]<FORK>"
                    valid = 56 < int(right) <= 999 and int(top) < int(bottom) <= 999
                    self.assertEqual(p._completion(56, text) == "", valid)
                    if valid:
                        for j in range(len(text)+1):
                            tail = p._completion(56, text[:j])
                            m = rule.fullmatch("<BLOCK>text[56," + text[:j] + tail)
                            l,t,r,b = map(int, m.groups()[1:])
                            self.assertTrue(0 <= l < r <= 999 and 0 <= t < b <= 999)


if __name__ == "__main__":
    unittest.main(verbosity=2)
