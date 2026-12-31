"""One local, scale-relative whitespace partition. No reader or corpus inputs."""


def _gap(runs, height, i):
    """Blank width and six times the pair's scale, before run i."""
    left, right = runs[i-1], runs[i]
    a, b = left[3] - left[1], right[3] - right[1]
    return right[0] - left[2], 2*(a+b) + min(2*height, 3*max(a, b))


def _split(runs, height, i, share):
    g, u = _gap(runs, height, i)
    if not share or 18*g <= u or 12*g >= u:
        return 15*g >= u
    # Ambiguous gap. Borrow a scale from each neighbor except a clear word break.
    total, count = u, 1
    for j in (i-1, i+1):
        if 0 < j < len(runs):
            gap, scale = _gap(runs, height, j)
            if 12*gap < scale:
                total += scale
                count += 1
    return 15*g*count >= total


def _partition(runs, height, share):
    if type(height) is not int or height <= 0 or type(runs) is not tuple:
        raise ValueError("expected positive integer height and tuple of runs")
    previous_right = -1
    for box in runs:
        if (type(box) is not tuple or len(box) != 4
                or any(type(v) is not int for v in box)):
            raise ValueError("expected an integer box")
        left, top, right, bottom = box
        if not (previous_right < left < right and 0 <= top < bottom <= height):
            raise ValueError("invalid extent, order or gap")
        previous_right = right

    result = []
    start = 0
    for i in range(1, len(runs)):
        if _split(runs, height, i, share):
            result.append((start, i))
            start = i
    if runs:
        result.append((start, len(runs)))
    return result


def propose(runs, height):
    """Return disjoint half-open run intervals, left to right."""
    return _partition(runs, height, True)


def _exchange():
    from itertools import product

    def line(heights, gaps):
        x, boxes = 0, []
        for h, g in zip(heights, (*gaps, 0), strict=True):
            boxes.append((x, 0, x+5, h))
            x += 5 + g
        return tuple(boxes)

    # /004. Either labeling is possible on these exact boxes.
    r = ((0, 0, 30, 50), (52, 18, 82, 68), (103, 31, 133, 68))
    original, revised = [(0, 2), (2, 3)], [(0, 1), (1, 3)]
    assert _partition(r, 68, False) == original
    assert propose(r, 68) == revised and original != revised
    # More neighbors can restore the reversal even after sharing.
    r = line((68, 50, 50, 37, 2), (3, 22, 21, 3))
    assert propose(r, 68) == [(0, 3), (3, 5)]

    # /006. Preserve tiny isolated words when wide flanking gaps indicate a break.
    r = line((12, 2, 2, 12), (1, 1, 1))
    assert _partition(r, 12, False) == [(0, 2), (2, 4)]
    assert propose(r, 12) == [(0, 4)]
    tiny = line((12, 2, 2, 12), (6, 1, 6))
    assert propose(tiny, 12) == [(i, i+1) for i in range(4)]
    # Nearer flanks hide the tiny break. A true break here is lost.
    assert propose(line((12, 2, 2, 12), (4, 1, 4)), 12) == [(0, 1), (1, 3), (3, 4)]

    count = 0
    for hs in product((2, 12), repeat=4):
        for gaps in product((1, 2, 4, 6), repeat=3):
            r = line(hs, gaps)
            words = propose(r, 12)
            assert [j for a, b in words for j in range(a, b)] == list(range(4))
            reflected = line(hs[::-1], gaps[::-1])
            assert propose(reflected, 12) == [(4-b, 4-a) for a, b in reversed(words)]
            assert propose(tuple(tuple(v*3 for v in box) for box in r), 36) == words
            for i in range(1, 4):
                g, u = _gap(r, 12, i)
                if 18*g <= u or 12*g >= u:
                    assert _split(r, 12, i, True) == _split(r, 12, i, False)
            count += 1
    print("Critic and opposite controls passed. Mixed neighborhoods:", count)


def _checks():
    from fractions import Fraction

    assert propose((), 10) == []
    assert propose(((2, 1, 9, 3),), 5) == [(0, 1)]
    # Constructed gaps 22, 9, 21 and 26. No archived run geometry.
    runs = ((0, 0, 10, 38), (32, 2, 42, 52), (51, 2, 61, 52),
            (82, 2, 92, 52), (118, 18, 128, 68))
    assert propose(runs, 68) == [(0, 1), (1, 4), (4, 5)]
    # A real internal 21-pixel gap can also split at a different local scale.
    assert propose(((0, 0, 9, 50), (30, 0, 39, 50)), 50) == [(0, 1), (1, 2)]
    # Horizontal compression only and a one-pixel rounding change.
    assert propose(((0, 0, 8, 10), (12, 0, 20, 10)), 10) == [(0, 1), (1, 2)]
    assert propose(((0, 0, 6, 10), (9, 0, 15, 10)), 10) == [(0, 2)]
    assert propose(((0, 0, 8, 10), (11, 0, 19, 10)), 10) == [(0, 2)]

    count = 0
    for height in range(1, 11):
        for a in range(1, height + 1):
            for b in range(1, height + 1):
                scale = Fraction(a + b + min(height, Fraction(3, 2) * max(a, b)), 3)
                for gap in range(1, 9):
                    split = gap / scale >= Fraction(2, 5)
                    expected = [(0, 1), (1, 2)] if split else [(0, 2)]
                    for k in (1, 3):
                        boxes = ((0, 0, k, a*k), ((1+gap)*k, 0, (2+gap)*k, b*k))
                        assert propose(boxes, k*height) == expected
                        count += 1
    for bad in (((0, 0, 2, 1), (2, 0, 3, 1)), ((0, 0, 1, 2),), ((0, 0, True, 1),)):
        try:
            propose(bad, 1)
        except ValueError:
            continue
        raise AssertionError(bad)
    print("Local partition controls passed:", count, "gap and scale checks")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    _checks()
    _exchange()
