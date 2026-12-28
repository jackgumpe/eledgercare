"""Deterministic expert IDs for the WP-0105 scheduling challenge.

Both functions return fresh dictionaries in replay order. Each value contains
one or two independent lists of six IDs in the original gate slot order.
These are synthetic routes. No checkpoint, device or random source is used.
"""


def _row(start: int, offsets: tuple[int, ...]) -> list[int]:
    # A window starts at start - 1 so the first route crosses the 63/0 boundary.
    return [(start - 1 + offset) % 64 for offset in offsets]


def cases() -> dict[str, list[list[int]]]:
    """Return 16 valid cases, 30 rows and 180 slots.

    Two singletons are followed by two pairs for each overlap size 0..6.
    Each of the two paired row positions visits all 64 experts.
    """
    left = (4, 0, 5, 2, 1, 3)
    right = (2, 5, 1, 3, 0, 4)
    a, b = _row(0, left), _row(6, right)
    routes = {
        "one": [a],
        "next": [b],
        "apart": [a.copy(), b.copy()],
        "aligned": [a.copy(), a.copy()],
        "reverse": [a.copy(), a[::-1]],
        "swap": [b.copy(), a.copy()],
    }
    # Move the second six-ID window by 6 - overlap before permuting.
    # The first windows advance by six, the second by five or six.
    # Thus both positions cover the ID range without holes.
    for i in range(1, 11):
        overlap = (i + 1) // 2
        start = 6 * i
        suffix = "a" if i % 2 else "b"
        routes[f"share{overlap}{suffix}"] = [
            _row(start, left),
            _row(start + 6 - overlap, right),
        ]
    return routes


def invalid() -> dict[str, list[list[int]]]:
    """Return six shape-correct rejection controls, three per row count.

    Each test has a single defect. A paired control has a valid first row.
    Clamping a bad index alone would produce a distinct, in-range route.
    """
    bad = {
        "negative": [-1, 37, 5, 21, 18, 6],
        "large": [43, 37, 5, 21, 18, 64],
        "duplicate": [43, 37, 5, 21, 18, 43],
    }
    return {
        **{name: [row] for name, row in bad.items()},
        **{f"pair_{name}": [[3, 63, 4, 1, 0, 2], row.copy()] for name, row in bad.items()},
    }
