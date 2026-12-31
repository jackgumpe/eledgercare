"""One local, scale-relative whitespace partition. No reader or corpus inputs."""


def propose(runs, height):
    """Return disjoint half-open run intervals, left to right."""
    if type(height) is not int or height <= 0 or type(runs) is not tuple:
        raise ValueError("expected positive integer height and tuple of runs")
    result = []
    start = 0
    previous_right = -1
    previous_height = 0
    for i, box in enumerate(runs):
        if (type(box) is not tuple or len(box) != 4
                or any(type(v) is not int for v in box)):
            raise ValueError("expected an integer box")
        left, top, right, bottom = box
        if not (previous_right < left < right and 0 <= top < bottom <= height):
            raise ValueError("invalid extent, order or gap")
        h = bottom - top
        if i:
            gap = left - previous_right
            # Compare gap to 2/5 of the mean of two ink heights and a capped line height.
            twice_line = min(2 * height, 3 * max(previous_height, h))
            if 15 * gap >= 2 * (previous_height + h) + twice_line:
                result.append((start, i))
                start = i
        previous_right, previous_height = right, h
    if runs:
        result.append((start, len(runs)))
    return result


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
