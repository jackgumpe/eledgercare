"""Fixed geometry partitions and whole-transcript decisions. No OCR or reference input."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def _load(name, expected):
    source = Path(__file__).resolve().parents[1] / "WP-0132" / (name + ".py")
    if sha256(source.read_bytes()).hexdigest() != expected:
        raise RuntimeError(f"changed geometry source: {name}")
    spec = spec_from_file_location(name, source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_local = _load("local132", "3d7763c11c70c976a2d6dadc98fb892a0c732a37b6f193280b16a03e747932e3")
_global = _load("lattice132", "00ddbf73ae123ca2d2661a5ee9d867c1661fc4a499acbd08a98aafa3913d86ef")


def proposals(image):
    """Four independent lists of half-open, tight boxes in source line pixels."""
    from PIL import Image, ImageChops

    if not isinstance(image, Image.Image) or image.mode != "L" or min(image.size) <= 0:
        raise ValueError("expected a nonempty Pillow L line")
    w, h = image.size
    ink = image.point([255]*128 + [0]*128)
    if ink.getbbox() != (0, 0, w, h):
        raise ValueError("expected ink below 128 reaching all four crop edges")

    def tight(left, right):
        # The caller supplies occupied endpoints, even after a contact split.
        _, y, _, bottom = ink.crop((left, 0, right, h)).getbbox()
        return left, y, right, bottom

    occupied = ink.getprojection()[0]
    spans = []
    for x, active in enumerate(occupied + [0]):
        if active and (not x or not occupied[x-1]):
            start = x
        elif not active and x and occupied[x-1]:
            spans.append(tight(start, x))
    runs = tuple(spans)

    def boxes(pairs):
        return [tight(runs[i][0], runs[j-1][2]) for i, j in pairs]

    local = boxes(_local.propose(runs, h))
    primary = boxes(_global.partition(runs, h))
    # The same integer comparison as WP-0132 compare132.fixed(relative=True).
    cuts = [0] + [i for i in range(1, len(runs)) if 10*(runs[i][0]-runs[i-1][2]) >= 3*h]
    relative = boxes(zip(cuts, cuts[1:] + [len(runs)], strict=True))

    # Across adjacent columns, a product is positive exactly on shared dark rows.
    overlap = [] if w == 1 else ImageChops.multiply(
        ink.crop((0, 0, w-1, h)), ink.crop((1, 0, w, h))).getprojection()[0]
    contact = []
    for left, _, right, _ in local:
        start = left
        for x in range(left+1, right):
            if occupied[x-1] and occupied[x] and not overlap[x-1]:
                contact.append(tight(start, x))
                start = x
        contact.append(tight(start, right))
    return dict(local=local, primary=primary, relative=relative, contact=contact)


def parse(text, grammar):
    """Read literal positions. Count matches, including repeated equal values."""
    if type(text) is not str or grammar not in ("initial", "any"):
        raise ValueError("expected text and grammar 'initial' or 'any'")
    words = text.split(" ")
    found = None
    for i in range(len(words)-1):
        if i and grammar == "initial":
            break
        value = words[i+1]
        if words[i] == "Order" and len(value) == 3 and all("0" <= c <= "9" for c in value):
            if found is not None:
                return "?"
            found = value
    return found


def dual(local_text, primary_text, grammar):
    """Compare complete line returns without merging tokens or deduplicating lines."""
    a, b = parse(local_text, grammar), parse(primary_text, grammar)
    if "?" in (a, b) or (a is not None and b is not None and a != b):
        return "?"
    return a if a is not None else b


def _tests():
    from itertools import product
    from PIL import Image

    def expect_invalid(fn, *args):
        try:
            fn(*args)
        except ValueError:
            return
        raise AssertionError("expected rejection")

    for invalid in (None, Image.new("RGB", (1, 1)), Image.new("L", (0, 1)),
                    Image.new("L", (2, 1), 128), Image.frombytes("L", (2, 1), bytes([0, 255]))):
        expect_invalid(proposals, invalid)
    one = proposals(Image.new("L", (1, 1), 127))
    assert all(path == [(0, 0, 1, 1)] for path in one.values())

    # Heights 10, widths 8. Local splits at gap 4, relative and primary at 3.
    for gap in (0, 1, 2, 3, 4):
        im = Image.new("L", (16+gap, 10), 127)
        if gap:
            im.paste(128, (8, 0, 8+gap, 10))
        result = proposals(im)
        for arm, threshold in (("local", 4), ("primary", 3), ("relative", 3), ("contact", 4)):
            cut = [(0, 0, 8, 10), (8+gap, 0, 16+gap, 10)]
            assert result[arm] == (cut if gap >= threshold else [(0, 0, 16+gap, 10)])

    # Local scale sharing protects the middle gap. A blank column alone
    # never licenses a contact split.
    punctuation = Image.new("L", (7, 12), 255)
    for x, height in zip((0, 2, 4, 6), (12, 2, 2, 12)):
        punctuation.paste(0, (x, 0, x+1, height))
    result = proposals(punctuation)
    assert result["contact"] == result["local"] == [(0, 0, 7, 12)]

    # Both bounding ranges intersect, but the two columns share no dark row.
    separated = Image.frombytes("L", (2, 3), bytes([0,255,255,0,0,255]))
    result = proposals(separated)
    assert result["local"] == result["primary"] == result["relative"] == [(0, 0, 2, 3)]
    assert result["contact"] == [(0, 0, 1, 3), (1, 1, 2, 2)]
    separated.putpixel((0, 1), 0)
    assert proposals(separated)["contact"] == [(0, 0, 2, 3)]

    # Exhaust every tight three-by-four binary line. Verify ownership directly.
    count = 0
    for values in product((0, 255), repeat=12):
        points = {(k % 4, k//4) for k, value in enumerate(values) if value == 0}
        if not ({0, 3} <= {x for x, _ in points} and {0, 2} <= {y for _, y in points}):
            continue
        im = Image.frombytes("L", (4, 3), bytes(values))
        result = proposals(im)
        assert set(result) == {"local", "primary", "contact", "relative"}
        for path in result.values():
            remaining = points.copy()
            stop = 0
            for l, t, r, b in path:
                assert stop <= l < r and all(type(v) is int for v in (l, t, r, b))
                inside = {(x, y) for x, y in points if l <= x < r}
                assert min(inside)[0] == l and max(inside)[0] == r-1
                assert min(y for _, y in inside) == t and max(y for _, y in inside) == b-1
                remaining -= inside
                stop = r
            assert not remaining
        rows = [{y for x, y in points if x == j} for j in range(4)]
        cuts = {x for x in range(1, 4) if rows[x-1] and rows[x] and rows[x-1].isdisjoint(rows[x])}
        local = {l for l, *_ in result["local"]}
        assert {l for l, *_ in result["contact"]} == local | cuts
        count += 1
    print("Tight binary lines checked", count)

    for s in ("", "order 344", "Order344", "Order  344", "Order\t344", "Order 344.",
              "Order 344\n", "Order 0344", "Order 12", "Order １２３", "Order +12"):
        assert parse(s, "any") is None and parse(s, "initial") is None
    for s in ("Reference Order 007", " Order 007"):
        assert parse(s, "initial") is None and parse(s, "any") == "007"
    assert parse("Order 007 Order 007", "initial") == "007"
    assert parse("Order 007 Order 007", "any") == "?"
    assert parse("Order 007 Order 002", "any") == "?"
    assert dual("Order", "007", "any") is None
    assert dual("Order 007", "Order 007", "initial") == "007"
    assert dual("Order 007", "Order 008", "initial") == "?"
    assert dual("Order 007", "Order 007 Order 007", "any") == "?"
    assert dual("Order 007 Order 007", "", "any") == "?"
    assert [dual("", "Order 007", "any") for _ in range(2)] == ["007", "007"]
    expect_invalid(parse, None, "initial")
    expect_invalid(parse, "Order 007", "other")
    print("Thresholds, touch, merges, spacing, decoy, duplicates and conflicts passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    _tests()
