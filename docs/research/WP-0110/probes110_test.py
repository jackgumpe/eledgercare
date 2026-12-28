"""CPU-only tests of the observer, predictions and evidence integrity."""

import base64
from functools import reduce
import json
import os
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
import zlib

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("hide all devices before running the tests")

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "WP-0107"
sys.path[:0] = [str(HERE), str(PREV), str(HERE.parent / "WP-0105")]
import probes110 as p
from triple107 import paths, classify
from structure107 import implied

if "torch" in sys.modules:
    raise RuntimeError("offline verifier imported torch")

import torch
import arithmetic107


def simulate(x, weights):
    # Explicit CPU fixture only. Use vector operations on the actual full matrix.
    if x.shape != (1, 896) or weights.shape != (1280, 896):
        raise AssertionError("singleton projection shape")
    stripes = (weights.float() * x.float()).view(1280, 28, 32).unbind(1)
    v = reduce(torch.add, stripes)
    while v.size(1) > 1:
        v = torch.add(*v.chunk(2, dim=1))
    return v.T.to(torch.bfloat16)


class ProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.rows, cls.digest = p._fixtures()
        calls = []

        def launch(w, x, ids, out):
            if any(t.data_ptr() % 16 or not t.is_contiguous() for t in (w, x, ids, out)):
                raise AssertionError("layout")
            if w.shape != (64, 1280, 896) or out.shape != (len(x), 6, 1280):
                raise AssertionError("matrix or output shape")
            if x.shape != (len(x), 6, 896) or ids.shape != (len(x), 6):
                raise AssertionError("product or ID shape")
            if ids.dtype != torch.int64 or any(v.dtype != torch.bfloat16 for v in (w, x, out)):
                raise AssertionError("dtype")
            if len({t.data_ptr() for t in (w, x, ids, out)}) != 4:
                raise AssertionError("shared pointer")
            if not bool((out.view(torch.int16) == 0x7fc1).all()):
                raise AssertionError("missing poison")
            calls.append(len(x))
            for r, route in enumerate(ids.tolist()):
                for j, expert in enumerate(route):
                    if not bool((x[r, j] == 2**(6*r+j)).all()):
                        raise AssertionError("slot scale")
                    out[r, j].copy_(simulate(x[r, j:j+1], w[expert])[0])

        # The CPU library is not the CUDA reference. Exercise both paths with
        # a known tree while leaving the production observer unchanged.
        with patch.object(torch.nn.functional, "linear", simulate):
            cls.record = p.run("cpu", launch)
        cls.calls = calls

    def test_prior_and_holdout(self):
        old = arithmetic107._probes(896).tolist()
        self.assertEqual(self.rows[:22], [{i: v for i, v in enumerate(row) if v} for row in old])
        triples = [tuple(sorted(row)) for row in self.rows[22:-1:3]]
        self.assertEqual(len(triples), 4096)
        self.assertEqual(len(set(triples)), 4096)
        self.assertFalse(set(triples) & p._excluded())
        for i, triple in enumerate(triples):
            block = self.rows[22+i*3:25+i*3]
            for t, row in zip(triple, block, strict=True):
                self.assertEqual(sorted(row.values()), [-2**26, 1, 2**26])
                self.assertEqual(tuple(sorted(row)), triple)
                self.assertEqual(row[t], 1)
        # Use the archived 896-input topology, independent of our stripe loops.
        branches = json.loads((PREV/"evidence/trial-8.json").read_bytes())["trees"]["896"]
        for arm, name in enumerate(("native", "grid")):
            edges = branches[name]["edges"]
            labels = classify(paths(896, edges), triples)
            expected = [implied(896, edges, terms) for terms in self.rows[:22]]
            expected.extend(0x3f80 if j == y else 0 for y in labels for j in range(3))
            self.assertEqual([p._predict(t, bool(arm)) for t in self.rows[:-1]], expected)

    def test_complete(self):
        self.assertEqual(self.calls, [1]*64 + [2]*64)
        data = json.dumps(self.record)
        self.assertLess(len(data), 2**20)
        summary = p.verify(json.loads(data))
        self.assertTrue(summary["passed"], summary)
        self.assertEqual(summary["counts"]["old_panel"], 5)
        info = p.precheck()
        self.assertEqual(info["words_per_arm"], 1474560)
        self.assertEqual(info["triples_sha256"], self.digest)
        self.assertEqual(info["old_triples"], summary["counts"]["old_triples"])
        self.assertGreater(summary["counts"]["old_triples"], 0)
        self.assertFalse(torch.cuda.is_initialized())
        print("Synthetic evidence bytes", len(data), "summary", summary)

    def test_scientific_failure(self):
        raw = bytearray(zlib.decompress(base64.b64decode(self.record["words"])))
        # Identical wrong words defeat both arms, plus a single bad custom store.
        for offset in (0, 6*1280*2, len(raw)-2):
            struct.pack_into("<H", raw, offset, 0x8000)
        bad = p._record(raw, self.rows, self.digest)
        summary = p.verify(bad)
        self.assertFalse(summary["passed"])
        self.assertEqual(summary["first"]["native"], 0x8000)
        self.assertEqual(summary["counts"]["1"]["disagree"], 0)
        self.assertEqual(summary["counts"]["1"]["native_bad"], 1)
        self.assertEqual(summary["counts"]["1"]["custom_bad"], 1)
        self.assertEqual(summary["counts"]["2"]["disagree"], 1)
        with self.assertRaises(ValueError):
            p.verify(bad | {"passed": True})

    def test_wrong_product_slot(self):
        # Copy row zero slot zero over row one slot five on a paired turn.
        # The reversed route assigns both to expert 3. Each needs its own x.
        raw = bytearray(zlib.decompress(base64.b64decode(self.record["words"])))
        block = 1280 * 2
        custom = (2*32*2*6 + 12) * block
        dst = custom + 11*block
        raw[dst:dst+block] = raw[custom:custom+block]
        bad = p.verify(p._record(raw, self.rows, self.digest))
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["counts"]["2"]["native_bad"], 0)
        self.assertGreater(bad["counts"]["2"]["custom_bad"], 0)
        self.assertEqual([bad["first"][k] for k in ("width", "row", "slot", "expert")],
                         [2, 1, 5, 3])

    def test_reject_damage(self):
        good = self.record
        packed = base64.b64decode(good["words"])
        for change in ({"extra": 0}, {"words": "!"}, {"version": True}, {"version": 1},
                       {"words": base64.b64encode(packed[:-1]).decode()},
                       {"words": base64.b64encode(packed + b"x").decode()},
                       {"words_sha256": "0"*64}, {"triples_sha256": "0"*64},
                       {"passed": 1}, {"counts": {}}, {"first": {}}):
            with self.assertRaises(ValueError):
                p.verify(good | change)


if __name__ == "__main__":
    unittest.main(verbosity=2)
