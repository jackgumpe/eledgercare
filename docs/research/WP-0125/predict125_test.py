"""Numerical controls and five paired decision replays. No runtime dependencies."""
from base64 import b64decode
from collections import Counter
from decimal import Decimal, localcontext
from hashlib import sha256
import json
from math import exp, inf, isclose, log, log1p, nan
from pathlib import Path
from struct import pack, unpack
import sys
import unittest
from zlib import decompress

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from predict125 import BLOCK, N, decide


def vector(*items):
    values = [-inf] * N
    for k, value in items:
        values[k] = value
    return values


def reference(scores):
    # Evaluate the probability ratio directly in decimal, grouping equal scores.
    with localcontext() as ctx:
        ctx.prec = 55
        masses = Counter(scores)
        del masses[-inf]
        masses[scores[BLOCK]] -= 1
        nonblock = sum(n * Decimal(x).exp() for x, n in masses.items())
        return float((nonblock / (nonblock + Decimal(scores[BLOCK]).exp())).ln())


def raw(event):
    v = decompress(b64decode(event["raw"]["zlib_b64"], validate=True))
    assert sha256(v).hexdigest() == event["raw"]["sha256"]
    return v


def guarded(event, ids):
    # All five decisions are on page two, far from the limit, with no repeat ban.
    assert len(ids) == event["position"] == 197
    assert event["prefix"] == sha256(pack("<197I", *ids)).hexdigest()
    assert ids.count(128827) == 2 and ids[::-1].index(128827) == 70
    assert event["guard"] == dict(marker_cum=2, scanned=197, page_len=70)
    d = event["decision"]
    assert not d["blocked"] and d["free"] == d["native"] == d["choice"]
    v = raw(event)
    assert sha256(v).hexdigest() == event["repeat"]
    v = v[:4] + pack("<f", -inf) + v[8:]  # mask EOS 1 only
    assert sha256(v).hexdigest() == event["page"] == event["issued"]
    return unpack("<129280f", v)


class Predict(unittest.TestCase):
    def test_all_routes(self):
        blocked = vector((BLOCK, 1.0), (19, 0.0))
        clear = vector((BLOCK, 0.0), (19, 1.0))
        for left, right, lead, soft, pick, reason in (
                (blocked, clear, 2.0, "L", "I", "l_block"),
                (clear, blocked, -2.0, "I", "L", "i_block"),
                (blocked, blocked, 1.0, "L", "I", "both_block"),
                (clear, clear, 0.0, "I", "I", "soft"),
                (clear, clear, 1.0, "L", "L", "soft")):
            before = left.copy(), right.copy()
            r = decide(lead, 0.0, left, right)
            self.assertEqual((r["soft"], r["pick"], r["reason"]), (soft, pick, reason))
            self.assertEqual((left, right), before)
            self.assertEqual(set(r), {"soft", "pick", "reason", "top_l", "top_i",
                                      "logq_l", "logq_i", "gap"})
            json.dumps(r, allow_nan=False)

    def test_ties_and_masks(self):
        low = vector((19, 5.0), (BLOCK, 5.0))
        high = vector((N-1, 5.0), (BLOCK, 5.0))
        r = decide(0.0, 0.0, low, high)
        self.assertEqual((r["gap"], r["soft"], r["pick"]), (0.0, "I", "L"))
        self.assertEqual((r["top_l"], r["top_i"]), (19, BLOCK))
        self.assertEqual(r["logq_l"], -log(2.0))
        a = decide(1.0, 1.0, (0.0,)*N, vector((19, 0.0)))
        self.assertEqual((a["top_l"], a["logq_i"]), (0, 0.0))
        self.assertTrue(isclose(a["logq_l"], log1p(-1/N), rel_tol=1e-14))

    def test_large_offsets_and_small_mass(self):
        a = vector((BLOCK, 10000.0), (19, -10000.0), (27, -10000.0))
        b = vector((BLOCK, 10000.0), (19, 10000.0), (27, 10000.0))
        r = decide(10000.0, 10000.0, a, b)
        self.assertEqual(r["logq_l"], -20000.0 + log(2.0))
        self.assertAlmostEqual(r["logq_i"], log(2/3))
        shifted = vector((BLOCK, -10000.0), (19, -10000.0), (27, -10000.0))
        self.assertEqual(r, decide(0.0, 0.0, a, shifted))
        # Computing 1 - p(BLOCK) first would round this strict positive gap to zero.
        r = decide(0.0, 0.0, vector((19, 0.0)), vector((19, 0.0), (BLOCK, -70.0)))
        self.assertEqual((r["gap"], r["pick"]), (log1p(exp(-70.0)), "L"))

    def test_invalid(self):
        good = vector((19, 0.0))
        for x in (inf, -inf, nan, True, "0", None, 10**1000):
            with self.assertRaises(ValueError):
                decide(x, 0.0, good, good)
            with self.assertRaises(ValueError):
                decide(0.0, x, good, good)
        for bad in (None, {}, bytes(N), good[:-1], good+[0.0], vector(), vector((BLOCK, 0.0)),
                    vector((19, 0.0), (BLOCK, inf)), vector((19, 0.0), (N-1, nan)),
                    vector((19, True)), vector((19, "0")), vector((19, -1e308), (BLOCK, 1e308))):
            with self.assertRaises(ValueError):
                decide(0.0, 0.0, bad, good)
        with self.assertRaises(ValueError):
            decide(0.0, 0.0, good, vector())
        with self.assertRaises(ValueError):
            decide(1e308, -1e308, good, good)

    def test_archived(self):
        manifest = ROOT / "docs/coordination/WP-0124/SHA256SUMS"
        pins = {ROOT / name: digest for digest, name in
                (line.split("  ", 1) for line in manifest.read_text().splitlines())}

        def read(name):
            path = HERE.parent / "WP-0124/evidence" / (name + ".json")
            data = path.read_bytes()
            self.assertEqual(sha256(data).hexdigest(), pins[path])
            return json.loads(data)

        for slot, top, soft in ((0, 2722, "L"), (3, 20282, "L"), (6, 14972, "L"),
                                (9, 24751, "I"), (15, 18085, "I")):
            with self.subTest(slot=slot):
                abort = read(f"abort-{slot}-0")
                immediate, out = read(f"scores-{slot+1}"), read(f"output-{slot+1}")
                first, left = abort["events"]
                chosen, right = immediate["events"]
                pair = chosen["comparison"]
                self.assertEqual(abort["rasters"], out["rasters"])
                self.assertEqual(abort["witness"]["prompt_ids"], out["witness"]["prompt_ids"])
                self.assertEqual(abort["ids"], out["token_ids"][:196] + [201])
                self.assertEqual(out["token_ids"][196:198], [262, top])
                self.assertEqual(first, dict(pair["first"], guard=chosen["guard"], follow=chosen["follow"]))
                self.assertEqual(abort["alert"]["candidate"], pair["candidate"])
                for k in ("raw", "repeat", "page", "earlier", "prefix", "position"):
                    self.assertEqual(first[k], chosen[k])
                self.assertEqual(first["position"], 196)
                self.assertEqual(chosen["decision"]["reason"], "horizontal_survivor")
                z = unpack("<129280f", raw(first))
                l, i = guarded(left, abort["ids"]), guarded(right, out["token_ids"][:197])
                r = decide(z[201], z[262], l, i)
                self.assertEqual((r["top_l"], r["top_i"]), (BLOCK, top))
                self.assertEqual((r["soft"], r["pick"], r["reason"]), (soft, "I", "l_block"))
                a, b = reference(l), reference(i)
                for actual, expected in ((r["logq_l"], a), (r["logq_i"], b),
                                         (r["gap"], z[201]-z[262] + a-b)):
                    self.assertTrue(isclose(actual, expected, rel_tol=5e-14))
                print(out["case"], "lead", z[201]-z[262], json.dumps(r, allow_nan=False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
