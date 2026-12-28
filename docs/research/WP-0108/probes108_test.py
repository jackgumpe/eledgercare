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
import probes108 as p
from triple107 import paths, classify

if "torch" in sys.modules:
    raise RuntimeError("offline verifier imported torch")

import torch
import arithmetic107


def simulate(x, weights):
    # Explicit CPU fixture only. Use vector operations on the actual full matrix.
    stripes = weights.float().view(896, 40, 32).unbind(1)
    v = reduce(torch.add, stripes)
    while v.size(1) > 1:
        v = torch.add(*v.chunk(2, dim=1))
    return (v.T * x[0, 0]).to(torch.bfloat16)


class ProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.rows, cls.digest = p._fixtures()
        calls = []

        def launch(w, x, ids, out):
            if any(t.data_ptr() % 16 or not t.is_contiguous() for t in (w, x, ids, out)):
                raise AssertionError("layout")
            calls.append(len(x))
            for r, route in enumerate(ids.tolist()):
                for j, expert in enumerate(route):
                    out[r, j].copy_(simulate(x[r:r+1], w[expert])[0])

        # The CPU library is not the CUDA reference. Exercise both paths with
        # a known tree while leaving the production observer unchanged.
        with patch.object(torch.nn.functional, "linear", simulate):
            cls.record = p.run("cpu", launch)
        cls.calls = calls

    def test_prior_and_holdout(self):
        old = arithmetic107._probes(1280).tolist()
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
        # Independent prior evidence supplies the old panel and tree topology.
        panel = json.loads((PREV/"evidence/trial-7.json").read_bytes())["widths"]["1280"]
        raw = zlib.decompress(base64.b64decode(panel["words"]))
        branches = json.loads((PREV/"evidence/trial-8.json").read_bytes())["trees"]["1280"]
        for arm, name in enumerate(("native", "grid")):
            labels = classify(paths(1280, branches[name]["edges"]), triples)
            expected = [struct.unpack_from("<H", raw, arm*len(raw)//2+i*6*896*2)[0]
                        for i in range(22)]
            expected.extend(0x3f80 if j == y else 0 for y in labels for j in range(3))
            self.assertEqual([p._predict(t, bool(arm)) for t in self.rows[:-1]], expected)

    def test_complete(self):
        self.assertEqual(self.calls, [1]*72 + [2]*72)
        data = json.dumps(self.record)
        self.assertLess(len(data), 2**20)
        summary = p.verify(json.loads(data))
        self.assertTrue(summary["passed"], summary)
        self.assertEqual(summary["counts"]["old_panel"], 4)
        self.assertGreater(summary["counts"]["old_triples"], 0)
        self.assertFalse(torch.cuda.is_initialized())
        print("Synthetic evidence bytes", len(data), "summary", summary)

    def test_scientific_failure(self):
        raw = bytearray(zlib.decompress(base64.b64decode(self.record["words"])))
        # Identical wrong words defeat both arms, plus a single bad custom store.
        for offset in (0, 6*896*2, len(raw)-2):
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

    def test_reject_damage(self):
        good = self.record
        packed = base64.b64decode(good["words"])
        for change in ({"extra": 0}, {"words": "!"}, {"version": True},
                       {"words": base64.b64encode(packed[:-1]).decode()},
                       {"words": base64.b64encode(packed + b"x").decode()},
                       {"words_sha256": "0"*64}, {"triples_sha256": "0"*64},
                       {"passed": 1}, {"counts": {}}, {"first": {}}):
            with self.assertRaises(ValueError):
                p.verify(good | change)


if __name__ == "__main__":
    unittest.main(verbosity=2)
