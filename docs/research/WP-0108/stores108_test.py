"""CPU-only launch substitutes and verification of WP-0108 store evidence."""

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stores108 as s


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
            if out.shape != (*ids.shape, 896):
                raise AssertionError(out.shape)
            # Read the actual operands. Sparse columns need only a gather.
            active = x[0].nonzero().flatten()
            if active.numel() == 1:
                c = int(active[0])
                out.copy_(w[:, :, c][ids] * x[:, c, None, None])
            else:
                if sums is None:
                    sums = torch.stack([a.sum(dim=1, dtype=torch.float32) for a in w])
                out.copy_(sums[ids] * x[:, 0, None, None])

        cls.good = s.run("cpu", reference)

    def test_sweep(self):
        raw = json.dumps(self.good)
        self.assertLess(len(raw), 300 * 1024)
        summary = s.verify(json.loads(raw))
        self.assertTrue(summary["passed"])
        self.assertEqual(summary["checks"], 353)
        self.assertEqual(self.calls, 33410)
        self.assertEqual(summary["launches"], self.calls)
        self.assertEqual(summary["guard_words"], self.calls * 64)
        self.assertEqual(summary["words"], 2 * (4 * (5 * 1280 + 33 * 15) + 38) * 6 * 896)
        for key in ("bad", "poison", "paired", "guards"):
            self.assertEqual(summary[key], 0)

    def test_routes(self):
        full = list(s._layouts())[:3]
        self.assertEqual(full[2][1], tuple(r[::-1] for r in full[1][1][::-1]))
        for width in (1, 2):
            spots = [r for _, r, _, _ in list(s._layouts())[3:] if len(r) == width]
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

    def test_guard_stop(self):
        calls = 0

        def corrupt(w, x, ids, out):
            nonlocal calls
            c = int(x[0].argmax())
            out.fill_(c + 1)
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

    def test_runtime_propagates(self):
        def broken(*args):
            raise RuntimeError("injected launch error")

        with self.assertRaisesRegex(RuntimeError, "injected launch error"):
            s.run("cpu", broken)


if __name__ == "__main__":
    unittest.main()
