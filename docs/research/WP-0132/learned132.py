"""Finite geometry controls only. No recognizer or learned parameters."""
from fractions import Fraction
from itertools import product
from math import ceil


def intervals(columns, cuts):
    starts = [0] + [i for i in range(1, len(columns)) if i in cuts]
    return [(columns[a], columns[b - 1] + 1)
            for a, b in zip(starts, starts[1:] + [len(columns)])]


def runs(columns):
    return intervals(columns, {i for i in range(1, len(columns))
                               if columns[i] > columns[i - 1] + 1})


def features(height, left, right):
    """Exact binary band averages on the two divisible fixture heights."""
    assert height in (64, 128)
    full = frozenset(range(height))
    columns = (full, {left}, {right}, full)
    width = height // 32
    bands = tuple(tuple(Fraction(len(col.intersection(range(i, i + width))), width)
                        for i in range(0, height, width)) for col in columns)
    contact = (0,) + tuple(int(bool(l & r)) for l, r in zip(columns, columns[1:]))
    return bands, contact


def collisions():
    for h, row, other in ((64, 30, 31), (128, 60, 63)):
        means, join = features(h, row, row)
        same, split = features(h, row, other)
        assert means == same
        assert means[1][15] == means[2][15] == Fraction(32, h)
        assert (join, split) == ((0, 1, 1, 1), (0, 1, 0, 1))
        assert [1-2*z for z in join[1:]] == [-1, -1, -1]
        assert [1-2*z for z in split[1:]] == [-1, 1, -1]
        print("height", h, "identical means, contact distinguishes", row, other)
    assert features(128, 60, 61) == features(128, 60, 63)
    print("residual collision at height 128 for diagonal and separated ink")


def main():
    if not __debug__:
        raise RuntimeError("checks require assertions")
    collisions()
    cases = 0
    for bits in product((0, 1), repeat=7):
        c = [i for i, bit in enumerate(bits) if bit]
        if not c:
            continue
        for flags in product((0, 1), repeat=len(c)-1):
            boxes = intervals(c, {i for i, bit in enumerate(flags, 1) if bit})
            assert len(boxes) == 1 + sum(flags)
            assert all(sum(a <= x < b for a, b in boxes) == 1 for x in c)
            assert all(b <= d for (_, b), (d, _) in zip(boxes, boxes[1:]))
            cases += 1
    assert cases == (3**7-1)//2
    print(cases, "nonempty support and cut pairs, unique coverage")
    # Four columns each, top to bottom from most to least significant bit.
    solid, neck = (15, 15, 15, 15), (15, 8, 1, 15)
    for image in (solid, neck):
        assert runs([x for x, ink in enumerate(image) if ink]) == [(0, 4)]
    assert (solid[1] & solid[2]) != 0 and (neck[1] & neck[2]) == 0
    assert intervals(range(4), {2}) == [(0, 2), (2, 4)]
    print("same run box, distinct middle contact, two representable crops")
    whole, tight = [ceil(8 * 18 / h) for h in (68, 50)]
    minimum = len("344") + 1
    assert (whole, tight, minimum) == (3, 3, 4)
    print("18 px wide toy, both heights short of four frames for 344")
    macs = (7*3*32**2+33)*8192
    tests = 512*(8192-1)
    assert (macs, tests) == (176431104, 4193792)
    print("locator MAC upper bound", macs, "contact pair test limit", tests)


if __name__ == "__main__":
    main()
