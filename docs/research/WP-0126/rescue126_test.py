"""Constructed sensitivity checks and the frozen WP-0125 preflight only."""
from math import inf, nextafter
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rescue126 as r

OLD = HERE.parent / "WP-0125/evidence"


def scores(block):
    v = [-1000.0] * r.N
    v[19], v[r.BLOCK] = 0.0, block
    return v


class Sensitivity(unittest.TestCase):
    def test_quiet_flip_and_nonflip(self):
        near, far = scores(-0.01), scores(-10.0)
        for a, b, pick in ((near, far, "I"), (far, near, "L")):
            p, flags = r.sensitivity(0.125, 0.0, a, b)
            self.assertEqual((p["top_l"], p["top_i"]), (19, 19))
            self.assertEqual(p["pick"], pick)
            self.assertEqual(flags, dict(quiet=True, small=True, veto="L", changed=pick == "I"))

    def test_closed_boundary_and_tie(self):
        # Sparse numerical limit. The lower ID beats BLOCK on an exact score tie.
        for lead, small in ((r.LIMIT, True), (nextafter(r.LIMIT, inf), False)):
            p, flags = r.sensitivity(lead, 0.0, scores(0.0), scores(-inf))
            self.assertEqual(flags["small"], small)
            self.assertEqual(flags["changed"], small)
            self.assertEqual(p["pick"], "I" if small else "L")

    def test_vetoes(self):
        for a, b, pick in ((1, -1, "I"), (-1, 1, "L"), (1, 1, "I")):
            p, flags = r.sensitivity(0.125, 0.0, scores(a), scores(b))
            self.assertEqual(p["pick"], pick)
            self.assertEqual(flags, dict(quiet=False, small=False, veto=pick, changed=False))

    def test_rescue_is_local_and_requires_eligibility(self):
        grades = dict(L=dict(pages=[True, True, False]), I=dict(pages=[True, False, True]))
        for eligible, page in ((True, 2), (True, 1), (False, 2)):
            q = r.compare(dict(page=page, eligible=eligible), grades)
            self.assertEqual((q["gains"]["L"], q["losses"]["L"]), ([2], [3]))
            self.assertEqual(q["rescues"], [2] if eligible else [])
            self.assertEqual(q["fork_rescue"], eligible and page == 2)


class Archive(unittest.TestCase):
    def test_endpoints_and_controls(self):
        rows = r.study("WP-0125")
        self.assertEqual([x["reason"] for x in rows],
                         ["no_fork", "no_fork", "same", "l_block", "no_fork", "l_block"])
        self.assertEqual([x["lead"] for x in rows], [None, None, -1.8125, 2.9375, None, 2.4375])
        self.assertEqual(rows[2]["choices"], (262, 262))
        self.assertEqual(rows[2]["tops"], (16704, 16704))
        self.assertIsNone(rows[2]["quiet"])
        self.assertEqual(rows[3]["tops"], (r.BLOCK, 8778))
        self.assertEqual(rows[5]["tops"], (r.BLOCK, 18085))
        self.assertEqual([x["eligible"] for x in rows], [False, False, False, True, False, True])
        self.assertTrue(all(x["veto"] == x["pick"] == "I" and not x["rescues"] for x in rows))
        self.assertEqual([x["losses"]["S"] for x in rows], [[], [], [], [2], [], []])
        self.assertEqual([x["losses"]["L"] for x in rows], [[], [], [], [2], [], [2]])
        self.assertEqual([sum(x["grades"][a]["ids"] for x in rows[:4]) for a in "ILASPV"],
                         [24, 22, 24, 22, 24, 24])

    def test_missing_and_mismatched_evidence(self):
        with patch.object(r, "read", return_value={"slots": 17, "summary": []}):
            with self.assertRaisesRegex(ValueError, "incomplete"):
                r.study("WP-0125")
        outputs, traces = ([r.read(OLD / f"{k}-{n}.json") for n in (9, 10)]
                           for k in ("output", "scores"))
        sel = r.read(OLD / "trial-10.json")["selection"]
        with self.assertRaisesRegex(ValueError, "score disagreement"):
            r.analyze(outputs, traces, dict(sel, pick="L"))
        traces[0]["events"].pop()
        with self.assertRaises(ValueError):
            r.analyze(outputs, traces, sel)
        outputs[0]["token_ids"][10] += 1
        with self.assertRaisesRegex(ValueError, "prefix"):
            r.analyze(outputs, traces, sel)


if __name__ == "__main__":
    unittest.main(verbosity=2)
