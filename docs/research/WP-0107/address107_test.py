"""Exercise the operand sweep on CPU without importing GPU kernels."""

import json
from pathlib import Path
import struct
import sys
import unittest

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import address107 as probe


def _cpu(bank, x, ids, per_slot):
    """Independent integer-valued products on small synthetic shapes."""
    x = x.reshape(-1, x.shape[-1])
    if not per_slot:
        x = x.repeat_interleave(6, dim=0)
    products = bank[ids.flatten()].float() * x.float()[:, None, :]
    return products.sum(-1).bfloat16().view(*ids.shape, -1)


def _word(value):
    return struct.unpack(">H", struct.pack(">f", value)[:2])[0]


class AddressTests(unittest.TestCase):
    def test_routes_and_dimensions(self):
        routes = probe._routes()
        self.assertEqual(list(routes), ["one", "apart", "reverse"])
        self.assertEqual(routes["one"][0][2], 4)
        self.assertEqual(routes["one"][0], routes["apart"][0])
        self.assertEqual(routes["reverse"], [row[::-1] for row in routes["apart"][::-1]])
        self.assertEqual(len({e for row in routes["apart"] for e in row}), 12)
        for n, k in ((896, 1280), (1280, 896)):
            words = n * k * 12
            self.assertLess(65535 * words * (words + 1) // 2, 2**63)

    def test_full_address_at_each_output(self):
        # Exercise the production layout and packing at the first failed coordinate.
        bank = torch.empty(64, 896, 1280, dtype=torch.bfloat16)
        ids = torch.tensor(probe._routes()["one"])
        for m in range(3):
            n, k = (1280, 896) if m == 2 else (896, 1280)
            view = bank.view(64, n, k)
            scale = 256**2 if m == 2 else 1
            for digit in range(4):
                probe._fill(view, m, digit)
                expected = probe._expected(m, n, k, digit, ids, 128, 129)[0, 2]
                selected = view[4, :, 128]
                for j in range(n):
                    a = ((64*m + 4)*n + j)*k + 128
                    code = 1 + (a // 128**digit) % 128
                    self.assertEqual(int(selected[j]), code)
                    self.assertEqual(int(expected[j]), _word(scale * code))

    def test_complete_small_sweep(self):
        # Cross the batch boundary, exercise both physical input indexing rules.
        bank = torch.empty(64, 8, 66, dtype=torch.bfloat16)
        checks = []
        for m in range(3):
            for digit in probe._DIGITS:
                probe._fill(bank, m, digit)
                for route, rows in probe._routes().items():
                    entry = probe._sweep(bank, m, digit, route, rows, _cpu)
                    checks.append(entry)
                    for arm in ("native", "grid"):
                        self.assertEqual(entry[arm], dict(bad=0, nonfinite=0, first=None))
                    self.assertEqual(entry["disagree"], 0)
                    self.assertEqual(entry["words"], (1 if digit == "dense" else 66)*len(rows)*6*8)
                    self.assertEqual(len(set(entry["checksum"].values())), 1)
        self.assertEqual(len(checks), 45)
        self.assertLess(len(json.dumps(checks, allow_nan=False)), 100 * 1024)

    def test_substitution_and_blind_control(self):
        # Weight column 5 is silently taken from column 7. Their dense signs match.
        bank = torch.empty(64, 8, 66, dtype=torch.bfloat16)
        ids = probe._routes()["one"]
        for digit in ("dense", 0):
            probe._fill(bank, 0, digit)
            altered = bank.clone()
            altered[4, 3, 5] = bank[4, 3, 7]

            def substitute(_, x, route, down):
                return _cpu(altered, x, route, down)

            check = probe._sweep(bank, 0, digit, "one", ids, substitute)
            self.assertEqual(check["native"]["bad"], 0)
            self.assertEqual(check["grid"]["bad"], int(digit == 0))
            if digit == 0:
                self.assertEqual(check["grid"]["first"][:3], [5, 2, 3])

    def test_output_and_scale_faults(self):
        bank = torch.empty(64, 8, 66, dtype=torch.bfloat16)
        rows = probe._routes()["reverse"]
        probe._fill(bank, 2, 0)

        def swap(_, x, ids, down):
            result = _cpu(bank, x, ids, down)
            return result.flip(-1)

        def wrong_input(_, x, ids, down):
            return _cpu(bank, x.flip(0), ids, down)

        for error in (swap, wrong_input):
            record = probe._sweep(bank, 2, 0, "reverse", rows, error)
            self.assertEqual(record["grid"]["bad"], record["words"])
            self.assertEqual(record["disagree"], record["words"])
            self.assertEqual(record["native"]["bad"], 0)

    def test_first_mismatch_late_and_nonfinite(self):
        # Two errors can hit the same word in both arms. Count against truth too.
        good = torch.ones(66, 6, 3, dtype=torch.bfloat16)
        ref, grid = good.clone(), good.clone()
        ref[64, 4, 1] = grid[64, 4, 1] = -1
        grid[65, 0, 0] = float("inf")
        batches = [probe._compare(probe._words(good[:64]), ref[:64], grid[:64], 0),
                   probe._compare(probe._words(good[64:]), ref[64:], grid[64:], 64)]
        result = probe._record("gate", "one", 0, 66, 6, 3, batches)
        self.assertEqual(result["grid"]["first"], [64, 4, 1, 0x3f80, 0xbf80])
        self.assertEqual(result["grid"]["bad"], 2)
        self.assertEqual(result["native"]["bad"], 1)
        self.assertEqual(result["grid"]["nonfinite"], 1)
        self.assertEqual(result["disagree"], 1)
        for name, tensor in (("oracle", good), ("native", ref), ("grid", grid)):
            total = sum(i * _word(x) for i, x in enumerate(tensor.flatten().tolist(), 1))
            self.assertEqual(result["checksum"][name], total)
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
