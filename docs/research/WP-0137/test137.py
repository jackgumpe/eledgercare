"""Run from any directory with python3 -I -B test137.py."""

import copy
from math import exp, inf, nan
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases137 import RULES, asymmetric, cancellation, pair, scalar
from liquid137 import scalar_paths, simulate


class ReferenceTests(unittest.TestCase):
    def near(self, vector, target):
        self.assertEqual(len(vector), len(target))
        for value, expected in zip(vector, target):
            self.assertAlmostEqual(value, expected, delta=2e-13 * max(1, abs(expected)))

    def test_elapsed_clock(self):
        trace = simulate(cancellation(), [1], [[0]])
        for i, state in enumerate(trace.states[0], 1):
            self.near(state, (5**-i,))
        self.near(simulate(cancellation(3), [1], [[0]]).final, ((3/5)**6,))
        self.assertNotAlmostEqual(trace.final[0], 1/5)
        self.assertNotAlmostEqual(trace.final[0], (3/5)**6)

    def test_zero_but_different_gradients(self):
        for name, slope, mode, numerator in RULES:
            with self.subTest(name=name):
                result = simulate(scalar(slope), [0], [[0]], mode=mode, wrt=("initial", 0))
                self.assertEqual(result.final, (0,))
                self.near(result.derivative, (numerator/4096,))

    def test_moving_and_mirrored_coordinates(self):
        for mirror in (False, True):
            m = pair(mirror)
            order = -1 if mirror else 1
            a = simulate(m, [0, 0], [[0]], steps=2).states[0]
            self.near(a[0], (1/6, 1/6))
            self.near(a[1][::order], (7/36, 10/39))
            stale = simulate(m, [0, 0], [[0]], mode="held", steps=2)
            self.near(stale.final, (7/36, 7/36))
            # Simulate computing the driven coordinate first and reusing it early.
            early = simulate(m, (1/6, 0)[::order], [[0]], steps=1).final[1 - int(mirror)]
            self.near((early,), (3/13,))
            self.assertNotEqual(early, a[0][1 - int(mirror)])
            m["recurrent"] = list(zip(*m["recurrent"]))
            wrong = simulate(m, [0, 0], [[0]], steps=1)
            self.near(wrong.final[::order], (1/3, 0))

    def test_permutation_equivariance(self):
        m, h, xs = asymmetric()
        perm = copy.deepcopy(m)
        for key in ("c", "g", "v"):
            perm[key].reverse()
        perm["recurrent"].reverse()
        for key in ("sensory", "recurrent"):
            for row in perm[key]:
                row.reverse()
        for mode in ("refresh", "held"):
            a = simulate(m, h, xs, mode=mode, wrt=("initial", 0))
            b = simulate(perm, h[::-1], xs, mode=mode, wrt=("initial", 1))
            self.near(a.final, b.final[::-1])
            self.near(a.derivative, b.derivative[::-1])

    def test_mask_versus_real_zero(self):
        m = cancellation()
        self.assertEqual(simulate(m, [1], [None], wrt=("initial", 0)).derivative, (1,))
        self.assertEqual(simulate(m, [1], [None]).final, (1,))
        self.near(simulate(m, [1], [[0]]).final, (5**-6,))
        m, h, xs = asymmetric()
        for mode in ("refresh", "held"):
            a = simulate(m, h, xs, mode=mode, wrt=("samples", 1, 0))
            b = simulate(m, h, [xs[0], None, *xs[1:]], mode=mode, wrt=("samples", 2, 0))
            self.assertEqual(b.states[1], [])
            self.assertEqual(a.final, b.final)
            self.assertEqual(a.derivative, b.derivative)

    def test_one_stage_and_observation_boundary(self):
        m, h, xs = asymmetric()
        before = copy.deepcopy((m, h, xs))
        for path in (("initial", 0), ("samples", 1, 1), ("recurrent", 1, 0, 3)):
            self.assertEqual(simulate(m, h, xs, wrt=path, steps=1),
                             simulate(m, h, xs, wrt=path, steps=1, mode="held"))
        first = simulate(m, h, xs[:1], mode="held").final
        self.assertEqual(simulate(m, first, xs[1:], mode="held").final,
                         simulate(m, h, xs, mode="held").final)
        self.assertEqual((m, h, xs), before)

    def test_conductance_scale(self):
        m, h, xs = asymmetric()
        scaled = copy.deepcopy(m)
        for key in ("c", "g"):
            scaled[key][0] *= 3
        for key in ("sensory", "recurrent"):
            for row in scaled[key]:
                row[0][0] *= 3
        self.near(simulate(scaled, h, xs).final, simulate(m, h, xs).final)

    def test_dimension_and_parameter_validation(self):
        for key, bad in (("c", [0]), ("g", [-1]), ("v", [inf]), ("scale", [nan]),
                         ("bias", []), ("recurrent", [[[1, 0]]]),
                         ("sensory", [[[-1, 0, 0, 1]]])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                simulate({**scalar(), key: bad}, [0], [[0]])
        for kwargs in ({"steps": 0}, {"steps": True}, {"mode": "sticky"},
                       {"wrt": ("samples", 1, 1)}):
            with self.assertRaises(ValueError):
                simulate(scalar(), [0], [[0]], **kwargs)
        for initial, sequence in (([nan], [[0]]), ([1], []), ([1], [[inf]]),
                                  ([1, 2], [[1]]), ([1], [[0], [1, 2]])):
            with self.assertRaises(ValueError):
                simulate(scalar(), initial, sequence)
        self.assertEqual(len(set(scalar_paths(*asymmetric()))), 50)

    def test_nonzero_saturated_derivative(self):
        # At +40 a naive p*(1-p) is zero after rounding. The true slope survives.
        m = scalar(0)
        t = simulate(m, [0], [[10]], steps=1, wrt=("samples", 0, 0))
        self.assertLess(t.derivative[0], 0)
        self.assertAlmostEqual(t.derivative[0] / exp(-40), -2 * (1 - 1/9) / 2.25, places=12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
