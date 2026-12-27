"""WP-0097 example. Observe only page, width and the right to stop for each retained row."""
from collections import namedtuple

Pair = namedtuple("Pair", "t entry marker_first marker_second retain_second")
CASES = {
    "69": Pair(69, 1, False, False, True),
    "70": Pair(70, 1, False, True, True),
    "141": Pair(141, 2, False, True, True),
    "209": Pair(209, 3, False, False, True),
    "210": Pair(210, 3, False, False, False),  # first decision stops
    "71": Pair(71, 1, True, False, True),
    "69-miss": Pair(69, 1, False, True, False),  # draft marker must disappear
}
DEFECTS = ("last-only", "shared-page", "fixed-width", "locked-stop", "leaked-draft")
ORIGINAL = ("69", "70", "141", "209", "210")


def trace(pair, defect=None):
    page = pair.entry
    result = []
    for i, marker in enumerate((pair.marker_first, pair.marker_second)):
        if i and not pair.retain_second and not (marker and defect == "leaked-draft"):
            break
        if marker and not (defect == "last-only" and i == 0):
            page += 1
        visible = result[0][0] if i and defect == "shared-page" else page
        position = 827 + pair.t - 1 + (0 if defect == "fixed-width" else i)
        can_stop = visible == 3
        if defect == "locked-stop" and pair.entry < 3:
            can_stop = False
        result.append((visible, position // 32 + 1, can_stop))
    return result


def matrix():
    return {d: [name for name, pair in CASES.items() if trace(pair, d) != trace(pair)]
            for d in DEFECTS}


def survivors(names):
    return [d for d, hits in matrix().items() if not set(names).intersection(hits)]


def demonstrate():
    return {"detected_by": matrix(), "initial_survivors": survivors(ORIGINAL),
            "after_first_marker": survivors(ORIGINAL + ("71",)),
            "after_first_marker_and_miss": survivors(CASES)}
