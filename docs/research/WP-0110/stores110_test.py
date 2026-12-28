"""CPU-only launch substitutes and verification of WP-0110 store evidence."""

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stores110 as s


class Stores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        torch.set_num_threads(1)
        cls.calls = 0
        sums = None

        def reference(w, x, ids, out):
            nonlocal sums
            cls.calls += 1
            for t in (w, x, ids, out):
                if t.data_ptr() % 16 or not t.is_contiguous():
                    raise AssertionError("unaligned or strided launch")
            if len({t.untyped_storage().data_ptr() for t in (w, x, ids, out)}) != 4:
                raise AssertionError("shared buffers")
            if w.shape != (64, 1280, 896) or ids.shape not in ((1, 6), (2, 6)):
                raise AssertionError((w.shape, ids.shape))
            if x.shape != (*ids.shape, 896) or out.shape != (*ids.shape, 1280):
                raise AssertionError((x.shape, out.shape))
            if ids.dtype != torch.int64 or any(t.dtype != torch.bfloat16 for t in (w, x, out)):
                raise AssertionError("wrong dtype")
            # Read the actual operands. Sparse columns need only a gather.
            active = x[0, 0].nonzero().flatten()
            if active.numel() == 1:
                c = int(active[0])
                out.copy_(w[:, :, c][ids] * x[:, :, c, None])
            else:
                if sums is None:
                    sums = torch.stack([a.sum(dim=1, dtype=torch.float32) for a in w])
                out.copy_(sums[ids] * x[:, :, 0, None])

        cls.good = s.run("cpu", reference)

    def test_sweep(self):
        raw = json.dumps(self.good)
        self.assertLess(len(raw), 400 * 1024)
        summary = s.verify(json.loads(raw))
        self.assertTrue(summary["passed"])
        self.assertEqual(summary["checks"], 395)
        self.assertEqual(self.calls, 38534)
        self.assertEqual(summary["launches"], self.calls)
        self.assertEqual(summary["guard_words"], self.calls * 64)
        self.assertEqual(summary["words"], 2 * (4 * (8 * 896 + 33 * 15) + 41) * 6 * 1280)
        for key in ("bad", "poison", "paired", "guards"):
            self.assertEqual(summary[key], 0)

    def test_routes(self):
        full = list(s._layouts())[:5]
        self.assertEqual(full[3][1], tuple(r[::-1] for r in full[2][1][::-1]))
        shared = full[4][1]
        self.assertCountEqual(shared[0], shared[1])
        self.assertTrue(all(a != b for a, b in zip(*shared)))
        for p in s._plan():
            self.assertEqual(len(p.scales), 6 * len(p.ids))
            self.assertTrue(all(len(set(row)) == 6 for row in p.ids))
            self.assertEqual([abs(t) for t in p.scales], [256**q for q in range(len(p.scales))])
            self.assertTrue(all(a*b < 0 for a, b in zip(p.scales, p.scales[1:])))
        for width in (1, 2):
            experts = {e for _, rows, _, _ in full if len(rows) == width for r in rows for e in r}
            self.assertEqual(experts, set(range(11)) | {63})
            for digit in range(4):
                for name, rows, _, _ in full:
                    if len(rows) == width:
                        cols = [c for p in s._plan() if p.name == name and p.digit == digit for c in p.cols]
                        self.assertEqual(cols, list(range(896)))
            spots = [r for _, r, _, _ in list(s._layouts())[5:] if len(r) == width]
            for row in range(width):
                self.assertEqual({e for r in spots for e in r[row]}, set(range(64)))
            self.assertTrue(any(r[0][2] == 4 for r in spots))
        self.assertTrue({5, 7}.issubset(s.SPOTS))

    def test_store_vs_address(self):
        import torch
        p = next(s._plan())
        expected = torch.frombuffer(bytearray(s._expected(p)), dtype=torch.int16).view(64, 2, -1)
        for missing in (False, True):
            actual = expected.clone()
            i = s.G + 2 * s.N + 31
            if missing:
                for j, value in enumerate(s.POISON):
                    actual[5, j, i] = value
            else:
                actual[5, :, i] = expected[7, :, i]
            checks = self.good["checks"].copy()
            checks[0] = s._compare(torch, p, actual)
            result = s.verify(dict(s._summary(checks), checks=checks))
            self.assertFalse(result["passed"])
            self.assertEqual((result["bad"], result["poison"], result["paired"]),
                             (2, 2, 1) if missing else (2, 0, 0))
            self.assertEqual([result["first"][k] for k in ("column", "slot", "expert", "output")],
                             [5, 2, 4, 31])

    def test_shared_expert_wrong_slot(self):
        import torch
        index, p = next((i, p) for i, p in enumerate(s._plan()) if p.name == "shared")
        self.assertEqual(p.ids[0][2], p.ids[1][1])
        actual = torch.frombuffer(bytearray(s._expected(p)), dtype=torch.int16).view(64, 2, -1)
        # Expert 4 at q=7 reads the product from q=2 in the other row.
        dst, src = s.G + 7 * s.N, s.G + 2 * s.N
        actual[0, :, dst:dst + s.N] = actual[0, :, src:src + s.N]
        checks = self.good["checks"].copy()
        checks[index] = s._compare(torch, p, actual)
        record = dict(s._summary(checks), checks=checks)
        result = s.verify(record)
        self.assertFalse(result["passed"])
        self.assertEqual((result["bad"], result["poison"], result["guards"]), (2560, 0, 0))
        self.assertEqual([result["first"][k] for k in ("row", "slot", "q", "expert", "output")],
                         [1, 1, 7, 4, 0])
        record["first"]["slot"] = True
        with self.assertRaises(ValueError):
            s.verify(record)

    def test_guard_stop(self):
        calls = 0

        def corrupt(w, x, ids, out):
            nonlocal calls
            c = int(x[0, 0].argmax())
            out.copy_(x[:, :, c, None] * (c + 1))
            if calls in (0, 1):
                offset = out.storage_offset() + (-1 if calls == 0 else out.numel())
                out.as_strided((1,), (1,), storage_offset=offset).zero_()
            calls += 1

        record = s.run("cpu", corrupt)
        result = s.verify(record)
        self.assertFalse(result["passed"])
        self.assertEqual((result["guards"], result["bad"], calls), (2, 0, 128))
        self.assertEqual(result["first"]["guard"], "prefix")
        record["checks"].append(self.good["checks"][1])
        with self.assertRaises(ValueError):
            s.verify(record)

    def test_malformed(self):
        for changes in (dict(sha256="0" * 64), dict(column=True), dict(digit=False),
                        dict(witness=[0, 0]), dict(bad=1), dict(paired=1), dict(extra=0)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                r = copy.deepcopy(self.good)
                r["checks"][0].update(changes)
                s.verify(r)
        for changes in (dict(checks=[]), dict(checks=self.good["checks"][:1]),
                        dict(passed=1), dict(guards=False), dict(first={})):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                s.verify(dict(self.good, **changes))

    def test_impossible_witness(self):
        # Two claimed errors cannot start at the final guard word.
        p = next(s._plan())
        end = len(s._expected(p)) // 2 - 1
        check = dict(self.good["checks"][0], guards=2, witness=[end, 0], sha256="0" * 64)
        with self.assertRaises(ValueError):
            s.verify(dict(s._summary([check]), checks=[check]))

    def test_runtime_propagates(self):
        def broken(*args):
            raise RuntimeError("injected launch error")

        with self.assertRaisesRegex(RuntimeError, "injected launch error"):
            s.run("cpu", broken)


if __name__ == "__main__":
    unittest.main()
