"""Offline CPU interpreter and sm_120 code generation for WP-0107 transfers."""

import os
from pathlib import Path
import subprocess
import sys
import unittest

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("run with CUDA_VISIBLE_DEVICES empty")

import torch
import triton
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton.runtime.interpreter import InterpretedFunction

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0105")]
import resident
import transport107 as tx


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def test_offline_compile(self):
        # Explicit target avoids runtime discovery. The two shapes have identical
        # payload lengths. Both widths change the launch grid only.
        constants = dict(WORDS=tx._WORDS, BLOCK=tx._BLOCK)
        for kernel, count in ((tx._packed_copy, 1), (tx._direct_copy, 8)):
            names = ["W"] if count == 1 else [f"W{i}" for i in range(8)]
            sig = dict.fromkeys(names, "*i16") | dict(IDs="*i64", Out="*i16")
            if count == 8:
                sig["group"] = "i32"
            sig.update(dict.fromkeys(constants, "constexpr"))
            for pointers in ([], range(count+2), range(0, count+2, 2)):
                attrs = {(i,): [["tt.divisibility", 16]] for i in pointers}
                source = ASTSource(kernel, sig, constants, attrs)
                code = triton.compile(source, target=GPUTarget("cuda", 120, 32),
                                      options=tx._OPTIONS)
                self.assertIsNone(code.module)
                self.assertTrue(code.asm["cubin"])
                self.assertIn(".target sm_120", code.asm["ptx"])
                # One scalar ID load and one selected payload load in Triton IR.
                ir = code.asm["ttir"]
                self.assertEqual(ir.count("tt.load "), 2)
                self.assertEqual(ir.count("tt.store "), 1)
                ptx = code.asm["ptx"]
                print(kernel.__name__, len(attrs), "aligned pointers, PTX loads/stores",
                      ptx.count("ld.global"), ptx.count("st.global"), flush=True)

    def test_interpreter(self):
        if os.environ.get("TRITON_INTERPRET") != "1":
            subprocess.run([sys.executable, "-I", "-B", __file__, "TransportTests.test_interpreter"],
                           env=dict(os.environ, TRITON_INTERPRET="1"), check=True)
            return
        self.assertIsInstance(tx._direct_copy, InterpretedFunction)
        self.assertIsInstance(tx._packed_copy, InterpretedFunction)
        torch.set_num_threads(1)
        torch.manual_seed(107)
        with torch.inference_mode():
            self.check_copies()
            self.check_projections()

    def check_copies(self):
        n, k = 896, 1280
        # Use every possible 16-bit pattern, including signed zero, NaNs and
        # subnormals. Vary each expert's sequence independently.
        words = torch.randint(-32768, 32768, (64, n, k), dtype=torch.int16)
        words[0].view(-1)[:65536] = torch.arange(-32768, 32768).short()
        bank = words.view(torch.bfloat16)
        original = tuple(w.clone() for w in bank)
        # A nonzero offset challenges source pointer alignment.
        shifted = torch.empty(n*k+1, dtype=torch.bfloat16)[1:].view(n, k)
        original = (shifted.copy_(original[0]), *original[1:])
        ids = torch.empty((2, 6), dtype=torch.int64)
        storage = torch.full((12*n*k+2,), 123, dtype=torch.int16)
        out = storage[1:-1].view(torch.bfloat16).view(12, n, k)
        routes = ((torch.arange(72) * 17 + 3) % 64).view(6, 2, 6)
        self.assertEqual(len(set(routes.flatten().tolist())), 64)
        invalid = torch.tensor([[-2**63, -1, 2**63-1, 2**32+3, 64, 64],
                                [63, 0, 18, 18, -2**32+7, 2**32]])
        for route in (*routes, invalid):
            ids.copy_(route)
            expected = words.index_select(0, route.flatten().clamp(0, 63))
            for copy, weights in ((tx.copy_packed, bank), (tx.copy_direct, original)):
                out.view(torch.int16).copy_(~expected)
                copy(weights, ids, out)
                self.assertTrue(torch.equal(out.view(torch.int16), expected))
                self.assertTrue(torch.equal(ids, route))
                self.assertEqual((storage[0].item(), storage[-1].item()), (123, 123))
        for w, ref in zip(original, words, strict=True):
            self.assertTrue(torch.equal(w.view(torch.int16), ref))
        for copy, weights in ((tx.copy_packed, bank), (tx.copy_direct, original)):
            for bad_ids, bad_out in ((ids.int(), out), (ids[:, :5], out), (ids, out[:6]),
                                     (ids, out.transpose(1, 2)), (ids, out.view(torch.int16)),
                                     (ids, out._neg_view())):
                with self.assertRaises(ValueError):
                    copy(weights, bad_ids, bad_out)
        with self.assertRaisesRegex(ValueError, "overlaps"):
            tx.copy_packed(bank, ids, bank[1:13])
        with self.assertRaisesRegex(ValueError, "overlaps"):
            tx.copy_direct((*original[:-1], out[0]), ids, out)
        with self.assertRaises(ValueError):
            tx.copy_direct(original[:-1], ids, out)
        with self.assertRaises(ValueError):
            tx.copy_direct((*original[:-1], bank[0].t()), ids, out)

    def check_projections(self):
        bank = {name: torch.empty(64, *shape, dtype=torch.bfloat16).uniform_(-1/32, 1/32)
                for name, shape in tx._SHAPES.items()}
        original = {name: tuple(w.unbind()) for name, w in bank.items()}
        x = torch.randn(2, 1280, dtype=torch.bfloat16)
        route = torch.tensor([[63, 0, 7, 31, 8, 56], [56, 8, 31, 7, 0, 63]])
        for rows in (1, 2):
            ids = route[:rows]
            expected = resident.reference(bank, x[:rows], ids)
            for project, weights in ((tx.packed, bank), (tx.direct, original)):
                result = project(weights, x[:rows], ids)
                self.assertEqual(len(result), 5)
                for got, want in zip(result, expected, strict=True):
                    self.assertTrue(got.is_contiguous())
                    self.assertEqual(got.dtype, torch.bfloat16)
                    self.assertTrue(torch.equal(got.view(torch.int16), want.view(torch.int16)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
