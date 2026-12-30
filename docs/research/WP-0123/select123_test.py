"""Archived WP-0122 rankings and adversarial native-LF controls. CPU only."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from struct import pack, unpack
import sys
import unittest
from zlib import decompress

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0121")]
from select123 import select, _prior
from options121_test import H, KEY, PARTS, SUFFIX, bounded, vector, b

MODES = ("first", "second", "horizontal")
RETRY = MODES[1:]
MARK = ROOT / "docs/coordination/WP-0122"
EVIDENCE = HERE.parent / "WP-0122/evidence"


def never(k):
    raise AssertionError(f"unexpected byte request {k}")


class Archived(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = {}
        for line in (MARK / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ", 1)
            cls.manifest[ROOT / name] = digest

    def read(self, path, pin=None):
        data = path.read_bytes()
        self.assertEqual(sha256(data).hexdigest(), pin or self.manifest[path])
        return json.loads(data)

    def setUp(self):
        recent = self.read(MARK / "parts.json")
        self.recent = {int(k): v["part"] for k, v in recent.items()}
        self.assertNotIn(291, self.recent)
        older = self.read(MARK.parent / "WP-0120/pieces.json",
                          "1f3420b95e32236c8a72d314d0574839bddd3b40880013d81719da8e55f14b4d")
        self.assertEqual(older["tokenizer"],
                         "c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589")
        for k in recent.keys() & older["records"].keys():
            r = older["records"][k]
            self.assertEqual(recent[k], dict(part=r["part"],
                                             raw=r["raw"] if r["kind"] == "ordinary" else None))
        extra = older["records"]["291"]
        self.assertEqual(extra, dict(kind="ordinary", raw="Ġb", part=" b"))
        self.parts = {**self.recent, 291: extra["part"]}

    def snapshot(self, slot):
        out = self.read(EVIDENCE / f"output-{slot}.json")
        trace = self.read(EVIDENCE / f"scores-{slot}.json")
        e = trace["events"][0]
        self.assertEqual(e["position"], 196)
        ids = out["token_ids"][:196]
        self.assertEqual(sha256(pack("<196I", *ids)).hexdigest(), e["prefix"])
        data = decompress(b64decode(e["raw"]["zlib_b64"], validate=True))
        self.assertEqual(sha256(data).hexdigest(), e["raw"]["sha256"])
        scores = unpack("<129280f", data)
        self.assertEqual(b._bans(ids), {223})
        self.assertEqual(ids.count(b.PAGE), 2)
        ranking = sorted((k for k in range(len(scores)) if k not in (1, 223)),
                         key=lambda k: (-scores[k], k))
        for key, part in e["parts"].items():
            self.assertEqual(self.parts[int(key)], part)
        return ids, scores, ranking, trace

    def test_near(self):
        for slot, ranks in ((5, (10, 17)), (11, (9, 19))):
            ids, scores, ranked, trace = self.snapshot(slot)
            old = trace["events"][0]["decision"]
            self.assertEqual((ranked[0], ranked[14]), (201, 291))
            self.assertEqual(old["reason"], "viable_native")
            self.assertEqual(select("first", ids, scores, self.parts.__getitem__, never), old)
            for mode, k, rank in zip(RETRY, (271, 262), ranks, strict=True):
                self.assertEqual(_prior.select(mode, ids, scores, self.parts.__getitem__, never), old)
                d = select(mode, ids, scores, self.parts.__getitem__, never)
                self.assertEqual(d, dict(old, choice=k, rank=rank, reason=mode+"_survivor",
                                         witness=SUFFIX))
                self.assertEqual(ranked[rank-1], k)
            # An omitted spelling remains a barrier even when a lower choice is known.
            self.assertEqual(select("horizontal", ids, scores, self.recent.get, {}.get), old)

    def test_far(self):
        for slot, ranks in ((8, (10, 24, 44)), (14, (8, 23, 50))):
            ids, scores, ranked, trace = self.snapshot(slot)
            other_ids, other_scores, _, horizontal = self.snapshot(slot+1)
            self.assertEqual(ids, other_ids)
            self.assertEqual(scores, other_scores)
            initial = trace["discarded"][0]["events"][0]
            self.assertEqual(initial["raw"], trace["events"][0]["raw"])
            expected = (initial, trace["events"][0], horizontal["events"][0])
            for mode, e, rank in zip(MODES, expected, ranks, strict=True):
                d = select(mode, ids, scores, self.recent.__getitem__, never)
                self.assertEqual(d, e["decision"])
                self.assertEqual((d["rank"], d["choice"]), (rank, ranked[rank-1]))


class Controls(unittest.TestCase):
    def unchanged(self, scores, ids=H, pieces=PARTS, raw=never):
        for mode in MODES:
            self.assertEqual(select(mode, ids, scores, pieces.get, raw),
                             _prior.select(mode, ids, scores, pieces.get, raw))

    def test_strict_scope(self):
        for override in ({201: "\n\n"}, {201: " \n"}, {201: "172,"}, {201: None},
                         {223: "\t"}, {2315: "999"}, {2067: "title"}):
            self.unchanged(vector(223, 201, 262), pieces={**PARTS, **override})
        self.unchanged(vector(223, 80, 262), pieces={**PARTS, 80: "\n"})
        self.unchanged(vector(80, 201, 262), ids=[b.PAGE, *KEY, 80, *KEY],
                       pieces={**PARTS, 80: " "})
        self.unchanged(vector(223, 201, 262), ids=[b.PAGE, *KEY])
        self.unchanged(vector(223, 201, 262), ids=[b.PAGE]+[300]*20000)
        self.unchanged(vector(223, 40, 201, 262))

    def test_unknown_and_control_barriers(self):
        scores = vector(223, 201, 81, 262)
        for data in (None, b"\xc2", b"\xef", b"1"):
            self.unchanged(scores, raw={14: b",", 81: data}.get)
        self.unchanged(scores, raw={14: None, 81: b"\x82"}.get)
        self.unchanged(scores, pieces={**PARTS, 14: "5,", 2315: "5"})
        self.unchanged(scores, pieces={**PARTS, 81: "\ufffd"})
        for k in (0, b.BLOCK, b.FORK, b.PAGE, b.EOS):
            self.unchanged(vector(223, 201, k, 262), ids=[b.PAGE]+H)
        for mode in RETRY:
            d = select(mode, H, scores, PARTS.get, {14: b",", 81: b"\x82"}.get)
            self.assertEqual((d["choice"], d["rank"]), (262, 3))

    def test_certify_first_and_alternative(self):
        scores = vector(223, 201, 262, 46)
        self.unchanged(scores, pieces={**PARTS, 63: None})
        for k in (201, 262):
            planted = [b.PAGE, *KEY[1:], k, 19, *H]
            self.assertIn(19, b._bans(planted+[k]))
            self.unchanged(scores, ids=planted)
        for page, total in ((8, 10), (9, 9)):
            self.unchanged(scores, ids=bounded(page, total))
        ids = bounded(9, 10)
        for mode in RETRY:
            self.assertEqual(select(mode, ids, scores, PARTS.get, never)["choice"], 262)

    def test_guards_ties_and_distinct_modes(self):
        scores = vector(223, b.EOS, 201, 42, 262, 48)
        scores[48] = scores[262]
        self.assertEqual(select("second", H, scores, PARTS.get, never)["choice"], 48)
        self.assertEqual(select("horizontal", H, scores, PARTS.get, never)["choice"], 262)
        ids = [*KEY, 262, *H]
        d = select("horizontal", ids, vector(223, 201, 262, 47), PARTS.get, never)
        self.assertEqual((d["choice"], d["rank"], d["blocked"]), (47, 2, [223, 262]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
