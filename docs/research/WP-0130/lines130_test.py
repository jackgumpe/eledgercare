"""Synthetic pixel checks only. Run from any directory in Python isolated mode."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, groupby, product
from pathlib import Path
import unittest

from PIL import Image

spec = spec_from_file_location("lines130", Path(__file__).with_name("lines130.py"))
lines130 = module_from_spec(spec)
spec.loader.exec_module(lines130)
detect = lines130.detect


def page(*rows):
    image = Image.new("L", (len(rows[0]), len(rows)), 255)
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            if mark == "#":
                image.putpixel((x, y), 0)
    return image


def oracle(points, box):
    """Compute bounds from sets. Consecutive sorted rows share y minus rank."""
    l, t, r, b = box
    inside = {(x, y) for x, y in points if l <= x < r and t <= y < b}
    rows = sorted({y for _, y in inside})
    result = []
    for _, group in groupby(enumerate(rows), key=lambda item: item[1] - item[0]):
        ys = {y for _, y in group}
        xs = {x for x, y in inside if y in ys}
        result.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1))
    return result


class Projection(unittest.TestCase):
    def test_threshold_all_grays(self):
        image = Image.frombytes("L", (1, 512), bytes(v for i in range(256) for v in (i, 255)))
        expected = [(0, 2*i, 1, 2*i+1) for i in range(128)]
        self.assertEqual(detect(image), expected)
        self.assertEqual(detect(image, mode="raw"), expected)

    def test_tight_edges_and_blank(self):
        self.assertEqual(detect(page("....", "....")), [])
        self.assertEqual(detect(page("#")), [(0, 0, 1, 1)])
        image = page("...#", ".#..", "....", "#...", ".##.")
        self.assertEqual(detect(image), [(1, 0, 4, 2), (0, 3, 3, 5)])
        self.assertEqual(detect(image, []), [])
        self.assertEqual(detect(image, [(2, 2, 4, 5)]), [(2, 4, 3, 5)])

    def test_crop_before_projection(self):
        image = page("######", "###..#", "#....#", "#..###", "######")
        window = (1, 1, 5, 4)
        self.assertEqual(detect(image), [(0, 0, 6, 5)])
        expected = [(1, 1, 3, 2), (3, 3, 5, 4)]
        self.assertEqual(detect(image, [window]), expected)
        cleared = Image.new("L", image.size, 255)
        cleared.paste(image.crop(window), window)
        self.assertEqual(detect(cleared, [window]), expected)
        self.assertEqual(detect(image, [(1, 2, 5, 3)]), [])

    def test_clipping_has_no_repair(self):
        image = page("......", ".####.", ".####.", "......")
        self.assertEqual(detect(image, [(2, 2, 4, 4)]), [(2, 2, 4, 3)])
        self.assertEqual(detect(image, [(0, 0, 3, 4), (3, 0, 6, 4)]),
                         [(1, 1, 3, 3), (3, 1, 5, 3)])

    def test_repeated_inputs_and_region_order(self):
        image = page(".##.", "....", ".##.")
        a, b = (1, 0, 3, 1), (1, 2, 3, 3)
        self.assertEqual(detect(image), [a, b])
        regions = [list(b), (0, 0, 4, 3), list(b), (1, 0, 3, 3)]
        saved = image.tobytes(), deepcopy(regions)
        self.assertEqual(detect(image, regions), [b, a, b, b, a, b])
        self.assertEqual((image.tobytes(), regions), saved)

    def test_split_and_merge_counterexamples(self):
        # Blank gap between dot and stem, then a rule bridging two rows.
        self.assertEqual(detect(page(".#.", "...", ".#.", ".#.")),
                         [(1, 0, 2, 1), (1, 2, 2, 4)])
        self.assertEqual(detect(page("###", ".#.", "###")), [(0, 0, 3, 3)])
        # Two columns share occupied rows and have no unique inferred order.
        columns = page("#...#", "#...#")
        self.assertEqual(detect(columns), [(0, 0, 5, 2)])
        self.assertEqual(detect(columns, [(4, 0, 5, 2), (0, 0, 1, 2)]),
                         [(4, 0, 5, 2), (0, 0, 1, 2)])

    def test_bad_inputs(self):
        image = page("..", "..")
        valid = (0, 0, 2, 2)
        for box in (None, (), "0000", (0, 0, 1), (0, 0, 2, 2, 2),
                    (-1, 0, 1, 1), (0, -1, 1, 1), (0, 0, 3, 1), (0, 0, 1, 3),
                    (1, 0, 1, 1), (0, 1, 1, 1), (2, 0, 1, 1), (0, 2, 1, 1),
                    (False, 0, 1, 1), (0, 0, 1.0, 1)):
            with self.assertRaises(ValueError):
                detect(image, [valid, box])
        for bad in (None, Image.new("RGB", (2, 2)), Image.new("L", (0, 2))):
            with self.assertRaises(ValueError):
                detect(bad)
        with self.assertRaises(ValueError):
            detect(image, (valid,))
        with self.assertRaises(ValueError):
            detect(image, mode="merge")

    def test_all_binary_three_by_three_and_subrectangles(self):
        intervals = list(combinations(range(4), 2))
        boxes = [(l, t, r, b) for (l, r), (t, b) in product(intervals, repeat=2)]
        self.assertEqual(len(boxes), 36)
        for mask in range(512):
            points = {(i % 3, i // 3) for i in range(9) if mask & (1 << i)}
            image = Image.new("L", (3, 3), 255)
            for p in points:
                image.putpixel(p, 0)
            self.assertEqual(detect(image), oracle(points, (0, 0, 3, 3)))
            for box in boxes:
                got = detect(image, [box], mode="raw")
                self.assertEqual(got, oracle(points, box), (mask, box))
                self.assertTrue(all(type(v) is int for rect in got for v in rect))


if __name__ == "__main__":
    unittest.main()
