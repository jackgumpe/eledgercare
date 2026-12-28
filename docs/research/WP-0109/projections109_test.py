"""CPU schedule tests. Only the two CUDA entry points receive test adapters."""

import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("run with CUDA_VISIBLE_DEVICES empty")

import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parent / f"WP-{p}") for p in ("0108", "0107", "0105"))]
import gate108
import projections109 as p
import resident
import transport107


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())
        torch.set_num_threads(1)

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def check_schedule(self, arm, bank, x, ids, expected):
        """Track exact bank identity, native slot order and custom output ownership."""
        count = ids.numel()
        linear, silu = F.linear, F.silu
        names = {id(weight): name for name, weight in bank.items()}
        events, custom = [], {}
        slot_ptrs = []

        def launch(weight, value, route):
            self.assertIs(value, x)
            self.assertIs(route, ids)
            name = names[id(weight)]
            events.append(("custom", name))
            # Host selection is confined to this adapter and the reference.
            out = torch.cat([linear(value[i//6:i//6+1], weight[e])
                             for i, e in enumerate(route.flatten().tolist())]).view(len(x), 6, 896)
            gate108._metadata(weight, value, route, out)
            custom[name] = out
            return out

        def copy(weight, route, out):
            self.assertIs(route, ids)
            name = names[id(weight)]
            events.append(("copy", name))
            self.assertEqual(out.shape, (count, *weight.shape[1:]))
            self.assertTrue(out.is_contiguous())
            torch.index_select(weight, 0, route.flatten(), out=out)
            self.assertFalse(slot_ptrs)
            slot_ptrs.extend(t.data_ptr() for t in out.unbind())

        def native(value, weight):
            events.append(("linear", weight.shape[0]))
            self.assertEqual(weight.data_ptr(), slot_ptrs.pop(0))
            self.assertEqual(value.shape, (1, weight.shape[1]))
            return linear(value, weight)

        def activate(value):
            events.append(("silu", 896))
            self.assertEqual(value.shape, (1, 896))
            return silu(value)

        before_x, before_ids = x.clone(), ids.clone()
        with (patch.object(gate108, "gate", launch),
              patch.object(transport107, "copy_packed", copy),
              patch.object(F, "linear", native), patch.object(F, "silu", activate)):
            result = arm(bank, x, ids)

        prefix = ([("copy", "gate")] + [("linear", 896)] * count
                  if arm is p.up else [("custom", "gate")])
        self.assertEqual(events, prefix + [("silu", 896)] * count
                         + [("custom", "up"), ("copy", "down")] + [("linear", 1280)] * count)
        self.assertFalse(slot_ptrs)
        self.assertTrue(torch.equal(x, before_x) and torch.equal(ids, before_ids))
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 5)
        self.assertEqual(len({t.untyped_storage().data_ptr() for t in result}), 5)
        self.assertIs(result[1], custom["up"])
        if arm is p.both:
            self.assertIs(result[0], custom["gate"])
        for stage, (actual, target) in enumerate(zip(result, expected, strict=True)):
            self.assertTrue(actual.is_contiguous())
            self.assertEqual(actual.dtype, torch.bfloat16)
            self.assertEqual(actual.shape, (len(x), 6, 1280 if stage == 4 else 896))
            self.assertTrue(torch.equal(actual.view(torch.int16), target.view(torch.int16)), stage)
        return result

    @torch.inference_mode()
    def test_dense_replacements(self):
        rng = torch.Generator().manual_seed(109)
        bank = {key: torch.empty(64, *shape, dtype=torch.bfloat16).uniform_(-1/32, 1/32, generator=rng)
                for key, shape in transport107._SHAPES.items()}
        for rows in (1, 2):
            x = torch.empty(rows, 1280, dtype=torch.bfloat16)
            ids = torch.empty(rows, 6, dtype=torch.int64)
            first = None
            for route in ([[63, 0, 4, 8, 31, 1], [1, 31, 8, 4, 0, 63]],
                          [[16, 33, 5, 42, 7, 11], [32, 62, 12, 19, 3, 13]]):
                ids.copy_(torch.tensor(route[:rows]))
                x.normal_(generator=rng)
                expected = resident.reference(bank, x, ids)
                outputs = [self.check_schedule(arm, bank, x, ids, expected) for arm in (p.up, p.both)]
                if first is None:
                    first = [(v, v.clone()) for result in outputs for v in result]
                else:
                    for previous, saved in first:
                        self.assertTrue(torch.equal(previous.view(torch.int16), saved.view(torch.int16)))

    @torch.inference_mode()
    def test_two_term_oracle(self):
        # No dot product or matrix indexing in the expected results.
        bank = {key: torch.zeros(64, *shape, dtype=torch.bfloat16)
                for key, shape in transport107._SHAPES.items()}
        expert = torch.arange(64)[:, None]
        column = torch.arange(896)
        bank["gate"][:, :, 0] = expert + 1
        bank["gate"][:, :, 1] = column % 7 + 1
        bank["up"][:, :, 0] = column % 11 + 3
        bank["up"][:, :, 1] = 64 - expert
        bank["down"][:, :, 0] = expert + 1
        x = torch.zeros(2, 1280, dtype=torch.bfloat16)
        x[:, :2] = torch.tensor([[1, 2], [2, 1]])
        ids = torch.tensor([[63, 2, 4, 13, 51, 7], [7, 30, 58, 4, 17, 63]])
        a, b = torch.tensor([1, 2])[:, None, None], torch.tensor([2, 1])[:, None, None]
        e = ids[:, :, None]
        gate = (a * (e+1) + b * (column % 7 + 1)).bfloat16()
        up = (a * (column % 11 + 3) + b * (64-e)).bfloat16()
        act = F.silu(gate)
        product = act * up
        down = (product[:, :, :1] * (e+1).bfloat16()).expand(-1, -1, 1280)
        for arm in (p.up, p.both):
            self.check_schedule(arm, bank, x, ids, (gate, up, act, product, down))


if __name__ == "__main__":
    unittest.main(verbosity=2)
