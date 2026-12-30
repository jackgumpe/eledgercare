"""Synthetic CPU checks only. No optimizer, checkpoint, data files or fitting."""
from importlib.util import module_from_spec, spec_from_file_location
from math import log
from pathlib import Path
import sys
import unittest

from PIL import Image
import torch

path_before = sys.path.copy()
spec = spec_from_file_location("reader130", Path(__file__).resolve().with_name("reader130.py"))
r = module_from_spec(spec)
spec.loader.exec_module(r)


class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.default_generator.manual_seed(130)
        cls.net = r.LineReader()

    def test_import_and_size(self):
        self.assertEqual(sys.path, path_before)
        self.assertFalse(any(isinstance(x, torch.nn.Module) for x in vars(r).values()))
        self.assertEqual(sum(v.numel() for v in self.net.parameters()), 87088)
        self.assertFalse(any(m.training for m in self.net.modules()))

    def test_alphabet(self):
        printable = "".join(chr(k) for k in range(32, 127))
        self.assertEqual(r.BLANK, 0)
        self.assertEqual(r.encode(printable), list(range(1, 96)))
        self.assertEqual(r.decode(r.encode(printable)), printable)
        self.assertEqual(r.minimum(""), 0)
        self.assertEqual(r.decode([]), "")
        self.assertEqual(r.decode([0, 0, 0]), "")
        self.assertEqual(r.decode([1, 1, 0, 1]), "  ")
        self.assertEqual(r.minimum("AAA"), 5)
        self.assertEqual(r.minimum("bookkeeper"), 13)
        a, b = r.encode("AB")
        self.assertEqual(r.decode([a, a, 0, a, b, b, a]), "AABA")
        for target in ("\n", "\t", "\x7f", "\x00", "é", b"A", None):
            with self.assertRaises(ValueError):
                r.minimum(target)
        for path in ([96], [-1], [False], [1.0], "A"):
            with self.assertRaises(ValueError):
                r.decode(path)

    def test_geometry(self):
        for w, h in ((1, 100), (5, 32), (9, 17), (128, 1), (4096, 32)):
            crop = Image.new("L", (w, h), 0)
            strip = r.prepare(crop)
            width = (32*w+h-1)//h
            self.assertEqual(strip.shape, (1, 32, 4*((8*w+h-1)//h)))
            self.assertEqual(strip.dtype, torch.float32)
            self.assertEqual(strip.device.type, "cpu")
            self.assertTrue(torch.all(strip[..., :width] == 1))
            self.assertTrue(torch.all(strip[..., width:] == 0))
            self.assertEqual(crop.size, (w, h))
        crop = Image.new("L", (4, 32), 255)
        crop.putpixel((1, 0), 127)
        self.assertAlmostEqual(r.prepare(crop)[0, 0, 1].item(), 128/255)
        for crop in (None, Image.new("RGB", (3, 4)), Image.new("L", (0, 4)),
                     Image.new("L", (2, 0)), Image.new("L", (20, 10), 128),
                     Image.new("L", (8, 4), 255), Image.new("L", (4097, 32)),
                     Image.new("L", (129, 1))):
            with self.assertRaises(ValueError):
                r.prepare(crop)

    @torch.no_grad()
    def test_width_and_locality(self):
        for width in (4, 8, 68, 4096):
            y = self.net(torch.zeros(1, 1, 32, width))
            self.assertEqual(y.shape, (width//4, 1, 96))
            self.assertTrue(torch.isfinite(y).all())
        x = torch.zeros(2, 1, 32, 128)
        x[1, :, :, 96:] = 1
        y = self.net(x)
        # Frame 16 has center column 64 and receptive field ending at 95.
        torch.testing.assert_close(y[:17, 0], y[:17, 1], atol=0, rtol=0)
        self.assertFalse(torch.equal(y[24:, 0], y[24:, 1]))

    def test_input_checks(self):
        for shape in ((0, 1, 32, 8), (1, 2, 32, 8), (1, 1, 31, 8), (1, 32, 8),
                      (1, 1, 32, 0), (1, 1, 32, 5), (1, 1, 32, 4100)):
            with self.assertRaises(ValueError):
                self.net(torch.zeros(shape))
        for value in (-.01, 1.1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                self.net(torch.full((1, 1, 32, 4), value))
        with self.assertRaises(ValueError):
            self.net(torch.zeros(1, 1, 32, 4, dtype=torch.uint8))

    def test_exact_loss_and_tail(self):
        scores = torch.zeros(3, 2, 96, dtype=torch.float64, requires_grad=True)
        # AA at T=3 has one path. A at T=2 has A-blank, blank-A, AA.
        want = (3*log(96)/2 + 2*log(96)-log(3))/2
        got = r.loss(scores, ["AA", "A"], torch.tensor([3, 2]))
        self.assertAlmostEqual(got.item(), want, places=10)
        grad, = torch.autograd.grad(got, scores)
        self.assertEqual(torch.count_nonzero(grad[2, 1]).item(), 0)
        self.assertGreater(torch.count_nonzero(grad[1, 1]).item(), 0)
        changed = scores.detach().clone()
        changed[2, 1, 0] = 50
        self.assertEqual(r.loss(changed, ("AA", "A"), (3, 2)).item(), got.item())
        self.assertAlmostEqual(r.loss(scores[:, :1], [""], [3]).item(), 3*log(96))

    def test_real_gradient_no_updates(self):
        before = {k: v.clone() for k, v in self.net.state_dict().items()}
        strips = [r.prepare(Image.new("L", (w, 32), 0)) for w in (20, 32)]
        x = torch.stack([torch.nn.functional.pad(t, (0, 32-t.size(2))) for t in strips])
        logits = self.net(x)
        self.assertEqual(logits.shape, (8, 2, 96))
        objective = r.loss(logits, ["AAA", "A B"], [5, 8])
        grads = torch.autograd.grad(objective, tuple(self.net.parameters()))
        self.assertTrue(all(torch.isfinite(g).all() for g in grads))
        self.assertGreater(grads[0].abs().sum().item(), 0)
        self.assertGreater(grads[-1].abs().sum().item(), 0)
        for k, value in self.net.state_dict().items():
            self.assertTrue(torch.equal(before[k], value), k)

    def test_reject_loss(self):
        z = torch.zeros(4, 1, 96)
        with self.assertRaisesRegex(ValueError, "need 3 frames, got 2"):
            r.loss(z, ["AA"], [2])
        for lengths in ([5], [0], [-1], [True], [1.5], [1, 1], [], torch.tensor([1.]),
                        torch.tensor([[1]])):
            with self.assertRaises(ValueError):
                r.loss(z, ["A"], lengths)
        for targets in (["é"], "A", [], ["A", "A"]):
            with self.assertRaises(ValueError):
                r.loss(z, targets, [3])
        for scores in (z.long(), z.squeeze(1), z[:, :, :95], torch.zeros(1025, 1, 96),
                       z + float("nan"), z + float("inf")):
            with self.assertRaises(ValueError):
                r.loss(scores, ["A"], [3])


if __name__ == "__main__":
    unittest.main(verbosity=2)
