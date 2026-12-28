"""CPU and sm_120 offline checks for the per-slot down projection."""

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
import down110 as d


def warp_sum(terms):
    """CPU model of the PTX shuffle sequence. Triton cannot interpret inline PTX."""
    acc = terms[:, :32].clone()
    for start in range(32, 896, 32):
        acc = acc + terms[:, start:start+32]
    lanes = torch.arange(32)
    for delta in (16, 8, 4, 2, 1):
        acc = acc + acc[:, lanes ^ delta]
    return acc[:, 0].bfloat16()


class DownTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    def test_offline_arithmetic(self):
        kernel = d.compile_offline()
        self.assertIsNone(kernel.module)
        self.assertTrue(kernel.asm["cubin"])
        ptx = kernel.asm["ptx"]
        report = d.inspect_ptx(ptx)
        print(report, "PTX SHA256", hashlib.sha256(ptx.encode()).hexdigest(), flush=True)
        self.assertEqual(report, dict(passed=True, reason=None, lanes=32, products=28,
                                      fp32_adds=32, merges=[16, 8, 4, 2, 1], bf16_rounds=1))
        q = re.search(r"mov\.u32\s+(%r\d+), %ctaid\.y;", ptx)[1]
        n = re.search(r"mov\.u32\s+(%r\d+), %ctaid\.x;", ptx)[1]
        # Mutate the slot operand itself, product and output strides, signed clamp,
        # arithmetic dependencies, full-warp participation and final store.
        for pattern, replacement in (
            (r"\.reqntid 32", ".reqntid 64"),
            (r"_down_param_1,", "_down_param_0,"),
            (r"max\.s64", "max.u64"),
            (r"min\.s64", "min.s32"),
            (r"(mad\.lo\.s32\s+%r\d+, %r\d+, )1280,", r"\g<1>896,"),
            (rf"(mul\.lo\.s32\s+%r\d+, ){q}, 896;", rf"\g<1>{n}, 896;"),
            (rf"{q}, 896;", f"{q}, 1280;"),
            (rf"{q}, 1280;", f"{q}, 896;"),
            (r"(add\.s64\s+%rd\d+, %rd\d+, )1728;", r"\g<1>1664;"),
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
            self.assertFalse(d.inspect_ptx(changed)["passed"], pattern)
        self.assertFalse(d.inspect_ptx("")["passed"])

    def test_buffers(self):
        def bf(*shape):
            return torch.empty(shape, dtype=torch.bfloat16)

        w = bf(64, 1280, 896)
        for rows in (1, 2):
            x = bf(rows, 6, 896)
            ids = torch.empty(rows, 6, dtype=torch.int64)
            arena = bf(rows * 6 * 1280 + 64)
            out = arena[32:-32].view(rows, 6, 1280)
            self.assertEqual(d._metadata(w, x, ids, out), rows)
            self.assertEqual(out.storage_offset(), 32)
            for wrong in ((w.transpose(1, 2), x, ids, out),
                          (w, bf(3, 6, 896), ids, out),
                          (w, bf(rows, 896), ids, out),
                          (w, bf(rows, 6, 1792)[:, :, ::2], ids, out),
                          (w, x._neg_view(), ids, out),
                          (w, x, ids.int(), out),
                          (w, x, ids[:, :5], out),
                          (w, x, ids.to("meta"), out),
                          (w, x, ids, out.view(torch.int16)),
                          (w, x, ids, arena[1:1+out.numel()].view_as(out)),
                          (w, x, ids, w.flatten()[:out.numel()].view_as(out)),
                          (w, out.flatten()[8:8+x.numel()].view_as(x), ids, out),
                          (w, w.flatten()[:x.numel()].view_as(x), ids, out),
                          (w, x, out.view(torch.int64).flatten()[:ids.numel()].view_as(ids), out)):
                with self.assertRaises(ValueError):
                    d._metadata(*wrong)
            with self.assertRaisesRegex(ValueError, "CUDA"):
                d.launch(w, x, ids, out)
            with self.assertRaisesRegex(ValueError, "CUDA"):
                d.down(w, x, ids)

    def test_address_limits(self):
        for raw in (-2**63, -2**32+1, -1, 0, 63, 64, 2**32+3, 2**63-1):
            expert = min(max(raw, 0), 63)
            for n in (0, 71, 1279):
                for t in range(28):
                    for lane in range(32):
                        k = lane + 32*t
                        offset = (expert*1280 + n)*896 + k
                        self.assertEqual(divmod(offset, 896), (expert*1280+n, k))
                        self.assertTrue(0 <= offset < 64*1280*896 < 2**31)
        for rows in (1, 2):
            for width in (896, 1280):
                self.assertEqual([q*width+n for q in range(6*rows) for n in range(width)],
                                 list(range(rows*6*width)))

    def test_shared_expert_different_products(self):
        # Reverse expert ownership across rows and give each slot a distinct scale.
        ids = torch.tensor([[63, 0, 4, 7, 31, 8], [8, 31, 7, 4, 0, 63]])
        scales = torch.tensor([[1, 2, 3, 4, 5, 6], [-7, -8, -9, -10, -11, -12]])
        x = torch.zeros((2, 6, 896), dtype=torch.bfloat16)
        x[:, :, 895] = scales
        w = torch.empty(64, 1280, 896, dtype=torch.bfloat16)
        q = torch.arange(12)[:, None]
        k = torch.arange(896)
        values = x.flatten()[q*896 + k]
        for n in (0, 71, 1279):
            w[:, n, :].zero_()
            w[:, n, 895] = torch.arange(64) + 1
            offsets = (ids.view(-1, 1)*1280+n)*896 + k
            weights = w.flatten()[offsets]
            got = warp_sum(values.float() * weights.float()).view_as(ids)
            self.assertTrue(torch.equal(got, ((ids+1)*scales).bfloat16()))
            self.assertEqual((got[0, 2].item(), got[1, 3].item()), (15, -50))
            wrong = x.flatten()[(q//6)*896 + k]
            self.assertFalse(torch.equal(got.flatten(), warp_sum(wrong.float()*weights.float())))

    def test_cpu_fold(self):
        terms = torch.randn(19, 896, generator=torch.Generator().manual_seed(110))
        terms[:6].zero_()
        terms[0, [863, 895, 894]] = torch.tensor([2.**26, -2.**26, 1.])
        terms[1, [0, 16, 1]] = torch.tensor([2.**26, -2.**26, 1.])
        terms[2:6, 0] = torch.tensor([1., 1., -1., -1.])
        terms[2:6, 1] = torch.tensor([1., 3., -1., -3.]) / 256
        got = warp_sum(terms)
        # Independent literal folds and repeated half merges.
        stripes = []
        for lane in range(32):
            value = terms[:, lane]
            for k in range(lane+32, 896, 32):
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
