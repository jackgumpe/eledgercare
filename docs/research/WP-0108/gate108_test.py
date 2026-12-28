"""CPU and offline sm_120 checks. No model, CUDA context or device launch."""

import hashlib
import os
from pathlib import Path
import re
import sys
import unittest

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("run with CUDA_VISIBLE_DEVICES empty")

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate108 as g


class GateTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def test_offline_arithmetic(self):
        kernel = g.compile_offline()
        self.assertIsNone(kernel.module)
        self.assertTrue(kernel.asm["cubin"])
        ptx = kernel.asm["ptx"]
        report = g.inspect_ptx(ptx)
        print(report, "PTX SHA256", hashlib.sha256(ptx.encode()).hexdigest(), flush=True)
        self.assertTrue(report["passed"], report)
        self.assertEqual(report["merges"], [16, 8, 4, 2, 1])
        self.assertEqual(report["fp32_adds"], 44)
        # Some faults preserve the exact instruction counts. Check operands too.
        for pattern, replacement in (
            (r"\.reqntid 32", ".reqntid 64"),
            (r"max\.s64", "max.u64"),
            (r"(?m)(add\.s64\s+%rd\d+, %rd\d+, )64;", r"\g<1>128;"),
            (r"mul\.rn\.f32", "mul.rz.f32"),
            (r"(mul\.rn\.f32\s+%r\d+, )(%r\d+), %r\d+;", r"\1\2, \2;"),
            (r"(add\.rn\.f32\s+%r\d+, )(%r\d+), %r\d+;", r"\1\2, \2;"),
            (r"16, 31, 0xffffffff", "8, 31, 0xffffffff"),
            (r"0xffffffff;", "0xfffffffe;"),
            (r"setp\.eq\.b32", "setp.ne.b32"),
            (r"cvt\.rn\.bf16\.f32", "cvt.rz.bf16.f32"),
            (r"st\.global\.b16", "st.global.b32"),
        ):
            changed, count = re.subn(pattern, replacement, ptx, count=1)
            self.assertEqual(count, 1, pattern)
            self.assertFalse(g.inspect_ptx(changed)["passed"], pattern)
        self.assertFalse(g.inspect_ptx("")["passed"])

    def test_buffers(self):
        def bf(*shape):
            return torch.empty(shape, dtype=torch.bfloat16)

        w = bf(64, 896, 1280)
        for rows in (1, 2):
            x = bf(rows, 1280)
            ids = torch.empty(rows, 6, dtype=torch.int64)
            arena = bf(rows * 6 * 896 + 64)
            out = arena[32:-32].view(rows, 6, 896)
            self.assertEqual(g._metadata(w, x, ids, out), rows)
            self.assertEqual(out.storage_offset(), 32)
            for wrong in ((w.transpose(1, 2), x, ids, out),
                          (w, bf(3, 1280), ids, out),
                          (w, bf(rows, 2560)[:, ::2], ids, out),
                          (w, x._neg_view(), ids, out),
                          (w, x, ids.int(), out),
                          (w, x, ids[:, :5], out),
                          (w, x, ids.to("meta"), out),
                          (w, x, ids, out.view(torch.int16)),
                          (w, x, ids, arena[1:1+out.numel()].view_as(out)),
                          (w, x, ids, w.flatten()[:out.numel()].view_as(out)),
                          (w, x, out.view(torch.int64).flatten()[:ids.numel()].view_as(ids), out)):
                with self.assertRaises(ValueError):
                    g._metadata(*wrong)
            with self.assertRaisesRegex(ValueError, "CUDA"):
                g.launch(w, x, ids, out)
            with self.assertRaisesRegex(ValueError, "CUDA"):
                g.gate(w, x, ids)

    def test_address_limits(self):
        # Signed clamp precedes narrowing. Repeated IDs still have disjoint outputs.
        for raw in (-2**63, -2**32+1, -1, 0, 63, 64, 2**32+3, 2**63-1):
            expert = min(max(raw, 0), 63)
            for n in (0, 71, 895):
                for t in range(40):
                    for s in range(32):
                        offset = (expert*896 + n)*1280 + s + 32*t
                        self.assertEqual(divmod(offset, 1280), (expert*896+n, s+32*t))
                        self.assertTrue(0 <= offset < 64*896*1280 < 2**31)
        for q in range(12):
            self.assertEqual((q * (-21845 & 65535)) >> 18, q // 6)
        for rows in (1, 2):
            self.assertEqual([q*896+n for q in range(6*rows) for n in range(896)],
                             list(range(rows*6*896)))

    def test_cpu_fold(self):
        # CPU simulation of the inspected PTX. Triton's interpreter does not
        # implement inline assembly. Compare with literal repeated half merges.
        terms = torch.randn(19, 1280, generator=torch.Generator().manual_seed(108))
        terms[:6].zero_()
        terms[0, [0, 32, 33]] = torch.tensor([2.**26, -2.**26, 1.])
        terms[1, [0, 16, 1]] = torch.tensor([2.**26, -2.**26, 1.])
        terms[2:6, 0] = torch.tensor([1., 1., -1., -1.])
        terms[2:6, 1] = torch.tensor([1., 3., -1., -3.]) / 256
        acc = terms[:, :32].clone()
        for start in range(32, 1280, 32):
            acc = acc + terms[:, start:start+32]
        lanes = torch.arange(32)
        for d in (16, 8, 4, 2, 1):
            acc = acc + acc[:, lanes ^ d]
        got = acc[:, 0].bfloat16()
        stripes = []
        for lane in range(32):
            value = terms[:, lane]
            for k in range(lane+32, 1280, 32):
                value = value + terms[:, k]
            stripes.append(value)
        while len(stripes) > 1:
            half = len(stripes) // 2
            stripes = [stripes[i] + stripes[i+half] for i in range(half)]
        self.assertTrue(torch.equal(got.view(torch.int16), stripes[0].bfloat16().view(torch.int16)))
        self.assertEqual(got[:6].view(torch.uint16).tolist(),
                         [0x3f80, 0x3f80, 0x3f80, 0x3f82, 0xbf80, 0xbf82])


if __name__ == "__main__":
    unittest.main(verbosity=2)
