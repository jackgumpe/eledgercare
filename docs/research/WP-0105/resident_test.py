"""CPU-only synthetic checks for resident.project. No checkpoint or capture."""
from contextlib import ExitStack
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("run this test with CUDA_VISIBLE_DEVICES empty")

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resident


class ResidentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if torch.cuda.is_initialized():
            raise RuntimeError("CPU test requires an uninitialized CUDA runtime")
        rng = torch.Generator(device="cpu").manual_seed(105)
        cls.bank = {}
        for name, dims in (("gate", (896, 1280)), ("up", (896, 1280)), ("down", (1280, 896))):
            weight = torch.empty((64, *dims), dtype=torch.bfloat16, device="cpu")
            cls.bank[name] = weight.uniform_(-1/32, 1/32, generator=rng)
        # For a signed unit input on channel zero this expert has a known result.
        cls.bank["gate"][61, :, 0] = 1
        cls.bank["up"][61, :, 0] = 2
        cls.bank["down"][61].zero_()
        cls.bank["down"][61, :, 0] = 1
        cls.x = torch.randn((2, 1280), dtype=torch.bfloat16, generator=rng, device="cpu")

    @classmethod
    def tearDownClass(cls):
        del cls.bank
        if torch.cuda.is_initialized():
            raise RuntimeError("CPU test initialized CUDA")

    def check_stages(self, actual, expected, rows):
        for outputs in (actual, expected):
            self.assertIsInstance(outputs, tuple)
            self.assertEqual(len(outputs), 5)
        for name, width, got, want in zip(("gate", "up", "silu", "product", "down"),
                                          (896, 896, 896, 896, 1280), actual, expected, strict=True):
            for value in (got, want):
                self.assertEqual(value.shape, (rows, 6, width), name)
                self.assertEqual(value.device.type, "cpu", name)
                self.assertEqual(value.dtype, torch.bfloat16, name)
                self.assertTrue(value.is_contiguous(), name)
            self.assertTrue(torch.equal(got.view(torch.uint8), want.view(torch.uint8)), name)

    def test_dynamic_ids_and_inputs(self):
        ids = torch.empty((2, 6), dtype=torch.int64)
        x = self.x.clone()
        seen = set()
        first = saved = None
        for start in range(0, 64, 12):
            ids.copy_(((torch.arange(start, start + 12) * 17 + 3) % 64).view(2, 6))
            seen.update(ids.flatten().tolist())
            before = ids.clone()
            expected = resident.reference(self.bank, x, ids)
            result = resident.project(self.bank, x, ids)
            self.check_stages(result, expected, 2)
            self.assertTrue(torch.equal(before, ids))
            if first is None:
                first, saved = result, tuple(v.clone() for v in result)
        self.assertEqual(seen, set(range(64)))
        x.neg_()
        changed = resident.project(self.bank, x, ids)
        self.check_stages(changed, resident.reference(self.bank, x, ids), 2)
        self.assertFalse(torch.equal(result[0], changed[0]))
        self.check_stages(first, saved, 2)

    def test_reversed_shared_slots_and_singleton(self):
        x = torch.zeros_like(self.x)
        x[0, 0], x[1, 0] = 1, -1
        ids = torch.tensor([[61, 0, 22, 34, 12, 63], [63, 12, 34, 22, 0, 61]])
        result = resident.project(self.bank, x, ids)
        self.check_stages(result, resident.reference(self.bank, x, ids), 2)
        for r, s, values in ((0, 0, (1, 2, 0.73046875, 1.4609375, 1.4609375)),
                             (1, 5, (-1, -2, -0.26953125, 0.5390625, 0.5390625))):
            for stage, v in zip(result, values, strict=True):
                got = stage[r, s]
                expected = torch.full_like(got, v)
                self.assertTrue(torch.equal(got.view(torch.uint8), expected.view(torch.uint8)))
        single = resident.project(self.bank, x[:1], ids[:1])
        self.check_stages(single, resident.reference(self.bank, x[:1], ids[:1]), 1)
        self.check_stages(single, tuple(t[:1] for t in result), 1)

    def test_static_dispatch(self):
        ids = torch.tensor([[8, 17, 1, 6, 33, 4], [9, 8, 0, 61, 1, 2]])
        expected = resident.reference(self.bank, self.x, ids)
        linear, select = torch.nn.functional.linear, torch.index_select
        calls, gathers = [], []

        def inspect_linear(x, w):
            calls.append((tuple(x.shape), tuple(w.shape)))
            return linear(x, w)

        def inspect_select(w, dim, index):
            gathers.append((dim, tuple(index.shape)))
            return select(w, dim, index)

        def forbidden(*args, **kwargs):
            raise AssertionError("host extraction from device schedule")

        with ExitStack() as stack:
            for name in ("item", "cpu", "tolist", "numpy", "data_ptr", "__int__", "__index__", "__bool__"):
                stack.enter_context(patch.object(torch.Tensor, name, forbidden))
            stack.enter_context(patch.object(torch.nn.functional, "linear", inspect_linear))
            stack.enter_context(patch.object(torch, "index_select", inspect_select))
            actual = resident.project(self.bank, self.x, ids)
        self.check_stages(actual, expected, 2)
        self.assertEqual(gathers, [(0, (12,))] * 3)
        self.assertEqual(calls, [((1, 1280), (896, 1280))] * 24 + [((1, 896), (1280, 896))] * 12)

    def test_invalid_metadata(self):
        bank, x, ids = self.bank, self.x, torch.arange(12).view(2, 6)
        for args in ((bank, x[:, :-1], ids), (bank, x.float(), ids), (bank, x[:0], ids[:0]),
                     (bank, x.repeat(2, 1), ids.repeat(2, 1)), (bank, x.t().contiguous().t(), ids),
                     (bank, x, ids[:1]), (bank, x, ids.int()), (bank, x, ids.t().contiguous().t()),
                     (bank, x, ids.to("meta")), ({}, x, ids), (dict(bank, gate=bank["gate"][:63]), x, ids),
                     (dict(bank, up=bank["down"].transpose(1, 2)), x, ids),
                     (dict(bank, down=bank["gate"]), x, ids)):
            for fn in (resident.project, resident.reference):
                with self.assertRaises(ValueError):
                    fn(*args)

    def test_range_safety_is_not_validation(self):
        x = self.x[:1]
        for invalid in ([-2**63, 11, 12, 13, 14, 15], [2**63-1, 1, 2, 3, 4, 5], [7, 7, 0, 1, 2, 3]):
            ids = torch.tensor([invalid])
            with self.assertRaises(ValueError):
                resident.reference(self.bank, x, ids)
            # Only the external validity fence can permit a result to be used.
            stages = resident.project(self.bank, x, ids)
            if invalid[0] != 7:
                self.check_stages(stages, resident.reference(self.bank, x, ids.clamp(0, 63)), 1)
            else:
                for stage in stages:
                    self.assertTrue(torch.equal(stage[:, 0], stage[:, 1]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
