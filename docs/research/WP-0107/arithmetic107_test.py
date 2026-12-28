"""Offline fixture, rotation and evidence checks. No CUDA calls or model data."""

import base64
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
import zlib

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("hide all devices for these offline checks")

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0105")]
import arithmetic107 as arithmetic
import fixtures

spec = importlib.util.spec_from_file_location("check106", HERE.parent / "WP-0106/check.py")
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


class ArithmeticTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def test_operands_and_controls(self):
        with self.assertRaises(ValueError):
            arithmetic.run("cpu")
        self.assertEqual([list(arithmetic.ROUTE)], fixtures.cases()["one"])
        for k in (896, 1280):
            rows = arithmetic._probes(k).tolist()
            sparse = [{i: x for i, x in enumerate(row) if x} for row in rows]
            self.assertEqual(sparse[:12], study.probes())
            self.assertEqual(arithmetic.PANEL, study.signatures(k))
            triples = [(0, 256, 1), (512, 0, 768), (k//2, 0, k//2+1)]
            self.assertEqual(sparse[12:15], [{i: 2**26, j: 1, m: -2**26}
                                              for i, j, m in triples])
            self.assertEqual([study.word(study.fold(row)) for row in rows[15:19]],
                             [0x3f80, 0x3f82, 0xbf80, 0xbf82])
            self.assertEqual(sparse[19], {i*128: x for i, x in enumerate(
                (1, -2**-27, -1, -176/4096, -1/8192))})
            self.assertEqual(study.word(study.fold(rows[19])), 0xbd30)
            self.assertEqual(sparse[20:], [{k-1: 1}, {k-1: -1}])

    def test_each_turn_and_destination(self):
        # Keep the native singleton calls on synthetic CPU matrices. Substitute
        # a marked result for the GPU grid only in this test of the observer.
        size = 0
        for k, n in ((1280, 896), (896, 1280)):
            probes = arithmetic._probes(k)
            written = []

            def marker(bank, x, ids, down):
                self.assertEqual(down, k == 896)
                self.assertEqual(tuple(x.shape), (1, 6, k) if down else (1, k))
                self.assertTrue(bool((x == 1).all()))
                self.assertEqual(ids.tolist(), fixtures.cases()["one"])
                repeat, turn = divmod(len(written), 22)
                written.append(turn)
                for start, count in [(0, 12), (12, 3), (15, 4), (19, 1), (20, 2)]:
                    if start <= turn < start + count:
                        break
                p = torch.tensor([start + (turn-start+j) % count for j in range(n)])
                target = probes.index_select(0, p)
                for e in fixtures.cases()["one"][0]:
                    self.assertTrue(torch.equal(bank[e], target))
                tagged = repeat*256 + p + torch.arange(6)[:, None]*32
                return tagged.to(torch.int16).view(torch.bfloat16)[None]

            with patch.object(arithmetic.slot, "_linear", marker):
                words = arithmetic._observe("cpu", k)
            self.assertEqual(len(written), 44)
            self.assertEqual(list(words.shape), [2, 2, 22, 6, n])
            for r in range(2):
                for p in range(22):
                    for s in range(6):
                        self.assertTrue(bool((words[1, r, p, s] == r*256 + p + s*32).all()))
            record = arithmetic._record(words)
            size += len(json.dumps(record))
            self.assertEqual(record["summary"]["native"]["off_code"][15:19], [0]*4)
            self.assertEqual(record["summary"]["native"]["off_code"][20:], [0]*2)
        self.assertLess(size + 1024, 2**20)

    def test_unknown_unstable_and_raw_words(self):
        # All slots start with the exact-sum signature. Inject an unstable
        # NaN payload, stable negative zero and an odd-midpoint truncation.
        codes = [0xbd31]*5 + [0x3f80]*10 + [0x3f80, 0x3f82, 0xbf80, 0xbf82,
                                            0xbd30, 0x3f80, 0xbf80]
        words = torch.tensor(codes).to(torch.int16).view(1, 1, 22, 1, 1)
        words = words.expand(2, 2, 22, 6, 3).clone()
        words[1, 0, 0, 0, 0] = 0x7fc1
        words[1, :, 5, 1, 1] = -32768
        words[1, 1, 16, 5, 2] = 0x3f81
        record = json.loads(json.dumps(arithmetic._record(words)))
        raw = zlib.decompress(base64.b64decode(record["words"], validate=True))
        self.assertEqual(list(struct.unpack(f"<{words.numel()}H", raw)),
                         [w & 65535 for w in words.flatten().tolist()])
        summary = record["summary"]
        self.assertEqual(summary["native"]["panel12"]["Exact"], 18)
        grid = summary["grid"]
        counts = grid["panel12"]
        self.assertEqual((counts["Exact"], counts["unknown"], counts["unstable"]), (16, 1, 1))
        self.assertEqual(sum(counts.values()), 18)
        self.assertEqual(grid["off_code"], summary["word_mismatches"])
        self.assertEqual(sum(grid["off_code"]), 4)
        self.assertEqual(sum(grid["repeat_changes"]), 2)
        self.assertEqual(grid["slot_variation"][5], 2)
        self.assertEqual(grid["output_variation"][5], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
