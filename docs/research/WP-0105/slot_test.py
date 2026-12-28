"""CPU-only WP-0105 checks. Run directly with CUDA_VISIBLE_DEVICES empty."""

import os
from pathlib import Path
import subprocess
import sys
import unittest

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("hide all devices before running these offline checks")

import torch
import triton
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton.runtime.interpreter import InterpretedFunction

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slot


class SlotTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def test_compile_offline(self):
        # Both production specializations. Supply the target explicitly to avoid
        # device discovery and compile through the bundled offline assembler.
        for k, n, per_slot in [(1280, 896, False), (896, 1280, True)]:
            constants = dict(K=k, N=n, PER_SLOT=per_slot, TN=slot._TILE_N, TK=slot._TILE_K)
            pointers = dict(X="*bf16", W="*bf16", IDs="*i64", Y="*bf16")
            signature = pointers | dict.fromkeys(constants, "constexpr")
            aligned = {(i,): [["tt.divisibility", 16]] for i in range(4)}
            for attrs in ({}, aligned):
                source = ASTSource(slot._matvec, signature, constants, attrs)
                compiled = triton.compile(source, target=GPUTarget("cuda", 120, 32),
                                          options=slot._LAUNCH)
                self.assertTrue(compiled.asm["cubin"])
                self.assertIn(".target sm_120", compiled.asm["ptx"])
                self.assertIsNone(compiled.module)

    def test_metadata(self):
        def bf(*shape):
            return torch.empty(shape, dtype=torch.bfloat16, device="meta")

        bank = dict(gate=bf(64, 896, 1280), up=bf(64, 896, 1280), down=bf(64, 1280, 896))
        for rows in (1, 2):
            x = bf(rows, 1280)
            ids = torch.empty((rows, 6), dtype=torch.int64, device="meta")
            slot._validate(bank, x, ids)
            with self.assertRaisesRegex(ValueError, "CUDA"):
                slot.project(bank, x, ids)
            for args in (
                (bank, bf(3, 1280), ids), (bank, bf(rows, 1279), ids),
                (bank, x.float(), ids), (bank, x, ids.int()), (bank, x, ids[:, :5]),
                (bank, x, torch.zeros_like(ids, device="cpu")),
                (bank, bf(rows, 2560)[:, ::2], ids),
                (bank | dict(gate=bf(63, 896, 1280)), x, ids),
                (bank | dict(up=bank["up"].float()), x, ids),
                (bank | dict(down=bank["gate"].transpose(1, 2)), x, ids),
            ):
                with self.assertRaises(ValueError):
                    slot._validate(*args)

    def test_interpreted_addresses(self):
        # Exercise the production grid and actual kernel via Triton's CPU
        # interpreter. Integral dot products stay exactly representable in BF16.
        # Include Triton's own JIT helpers by setting the mode before import.
        if os.environ.get("TRITON_INTERPRET") != "1":
            subprocess.run([sys.executable, "-I", "-B", __file__,
                            "SlotTests.test_interpreted_addresses"],
                           env=dict(os.environ, TRITON_INTERPRET="1"), check=True)
            return
        self.assertIsInstance(slot._matvec, InterpretedFunction)
        self.check_grid(1280, 896, False)
        self.check_grid(896, 1280, True)

    def check_grid(self, k, n, per_slot):
        weights = torch.zeros((64, n, k), dtype=torch.bfloat16)
        weights[:, :, 0] = torch.arange(64)[:, None]
        weights[:, :, 128] = -1
        weights[:, :, -1] = torch.arange(n) % 11
        routes = torch.tensor([[63, 31, 0, 32, 9, 8], [8, 9, 32, 0, 31, 63]])
        for rows in (1, 2):
            ids = routes[:rows].clone()
            shape = (rows, 6, k) if per_slot else (rows, k)
            x = torch.zeros(shape, dtype=torch.bfloat16)
            x[..., 0] = 1
            x[..., 128] = 3
            x[..., -1] = torch.arange(1, x.numel() // k + 1).reshape(shape[:-1])
            # Reuse the same route storage for a new order and hostile bounds.
            for replacement in (routes[:rows], routes[:rows].roll(2, 1),
                                torch.tensor([[-2**63, -1, 2**63-1, 2**32, 64, 64]]).expand(rows, 6)):
                ids.copy_(replacement)
                got = slot._linear(weights, x, ids, per_slot)
                expected = torch.empty((rows, 6, n), dtype=torch.bfloat16)
                for r in range(rows):
                    for s in range(6):
                        expert = min(63, max(0, int(ids[r, s])))
                        vector = x[r, s] if per_slot else x[r]
                        expected[r, s] = (weights[expert].float() * vector.float()).sum(1)
                self.assertTrue(got.is_contiguous())
                self.assertEqual(got.dtype, torch.bfloat16)
                self.assertTrue(torch.equal(got.view(torch.uint8), expected.view(torch.uint8)),
                                (per_slot, rows, ids))


if __name__ == "__main__":
    unittest.main(verbosity=2)
