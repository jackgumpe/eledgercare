"""Replay archived forks and exercise rule I on synthetic score vectors, CPU only."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / "WP-0123"
sys.path[:0] = [str(HERE), str(PRIOR), str(HERE.parent / "WP-0121")]
from immediate124 import choose, eligible
from options121_test import H, PARTS, vector
import probe123 as probe


def synthetic(*ranking, ids=H):
    # WP-0121 synthetic text[55, with an earlier matching continuation 223.
    raw = pack(f"<{probe.N}f", *vector(*ranking))
    pieces = probe.Receipt(dict(parts={str(k): v for k, v in (PARTS | {81: None}).items()},
                                spellings={"14": ",", "81": None}))
    return tuple(probe.record(mode, ids, raw, pieces, set()) for mode in ("first", "horizontal"))


class Immediate(unittest.TestCase):
    def check(self, first, candidate, expected):
        before = deepcopy((first, candidate))
        self.assertEqual(eligible(first), probe.watch("G", first))
        self.assertIs(choose(first, candidate), expected)
        self.assertEqual((first, candidate), before)

    def test_archived_forks(self):
        manifest = ROOT / "docs/coordination/WP-0123/SHA256SUMS"
        pins = {ROOT / name: digest for digest, name in
                (line.split("  ", 1) for line in manifest.read_text().splitlines())}
        for slot, arm, native, first_rank, new_rank in (
                (2, "G", 201, 1, 17), (5, "R", 14, 10, 44),
                (9, "G", 201, 1, 19), (12, "R", 14, 8, 50)):
            with self.subTest(slot=slot):
                path = PRIOR / "evidence" / f"scores-{slot}.json"
                data = path.read_bytes()
                self.assertEqual(sha256(data).hexdigest(), pins[path])
                trace = json.loads(data)
                self.assertEqual(trace["arm"], arm)
                attempt, = trace["discarded"]
                fork, alarm = attempt["events"]
                candidate = attempt["alert"]["candidate"]
                self.assertTrue(probe.restart(attempt["ids"], alarm))
                self.assertEqual((fork["position"], attempt["ids"][-1]), (196, 201))
                # Recreate both records before guard metadata from the first vector.
                ids, raw = attempt["ids"][:-1], probe.unwrap(fork["raw"])
                first = probe.record("first", ids, raw, probe.Receipt(fork), set())
                alt = probe.record("horizontal", ids, raw, probe.Receipt(candidate), set())
                self.assertEqual(fork, dict(first, follow=False, guard=fork["guard"]))
                self.assertEqual(candidate, alt)
                self.assertEqual(trace["events"][0], dict(alt, follow=False, guard=fork["guard"]))
                self.assertEqual([e["decision"]["native"] for e in (first, alt)], [native]*2)
                self.assertEqual([e["decision"]["rank"] for e in (first, alt)], [first_rank, new_rank])
                self.assertEqual([e["decision"]["choice"] for e in (first, alt)], [201, 262])
                self.check(first, alt, alt)

    def test_valid_newline_and_digit(self):
        first, alt = synthetic(223, 201, 46)
        self.assertTrue(eligible(first))
        self.assertEqual(first["decision"]["reason"], "viable_native")
        self.assertEqual(alt["decision"]["choice"], 46)
        self.check(first, alt, alt)
        # A legal decimal continuation after the LF would leave G silent.
        after, _ = synthetic(46, ids=H + [201])
        self.assertEqual(after["decision"]["choice"], 46)
        self.assertFalse(probe.restart(H + [201], after))

    def test_valid_newline_can_be_lost(self):
        first, alt = synthetic(223, 201, 262)
        self.check(first, alt, alt)
        self.assertEqual([e["decision"]["choice"] for e in (first, alt)], [201, 262])
        after_lf, _ = synthetic(46, ids=H + [201])
        after_spaces, _ = synthetic(probe.BLOCK, ids=H + [262])
        self.assertFalse(probe.restart(H + [201], after_lf))
        self.assertTrue(probe.restart(H + [262], after_spaces))

    def test_other_certificate(self):
        first, alt = synthetic(223, 201, 262)
        second = probe.record("second", H, probe.unwrap(first["raw"]), probe.Receipt(alt), set())
        self.assertEqual(second["decision"]["reason"], "second_survivor")
        self.assertEqual(second["decision"]["choice"], alt["decision"]["choice"])
        self.check(first, second, first)

    def test_same_choice_already_horizontal(self):
        first, alt = synthetic(223, 14, 262, 201)
        self.assertTrue(eligible(first))
        self.assertTrue(probe.success("G", alt))
        self.assertEqual([e["decision"]["choice"] for e in (first, alt)], [262, 262])
        self.check(first, alt, first)

    def test_unknown_and_absent(self):
        for ranking in ((223, 201, 81, 262), (223, 14, 201, 81, 262)):
            first, alt = synthetic(*ranking)
            self.assertTrue(eligible(first))
            self.assertEqual(first["decision"]["choice"], 201)
            self.assertIn("81", alt["parts"])
            self.assertFalse(probe.success("G", alt))
            self.check(first, alt, first)
            self.check(first, None, first)

    def test_ineligible(self):
        _, unrelated = synthetic(223, 201, 262)
        digit, _ = synthetic(223, 14, 46)
        boundary, _ = synthetic(223, 201, 262, ids=[probe.PAGE] + [900]*20000)
        self.assertEqual(digit["decision"]["reason"], "legal_survivor")
        self.assertEqual(boundary["decision"]["reason"], "forced_boundary")
        self.assertEqual(boundary["decision"]["choice"], probe.PAGE)
        for first in (digit, boundary):
            self.assertFalse(eligible(first))
            self.check(first, unrelated, first)

    def test_mismatched_sources_fail_even_on_abstention(self):
        for ranking in ((223, 201, 262), (223, 14, 201, 81, 262)):
            first, alt = synthetic(*ranking)
            wrong = dict(position=first["position"]+1, prefix="a"*64,
                         raw=dict(first["raw"], zlib_b64=""), repeat="b"*64,
                         page="c"*64, earlier=first["earlier"]+[35])
            for field, value in wrong.items():
                changed = dict(alt, **{field: value})
                before = deepcopy((first, changed))
                with self.subTest(field=field, ranking=ranking):
                    with self.assertRaisesRegex(ValueError, field):
                        choose(first, changed)
                    self.assertEqual((first, changed), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
