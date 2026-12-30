"""Constructed WP-0120 controls. No model, tokenizer, archived ranking or policy change."""
from pathlib import Path
import re
import runpy
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BLOCK = runpy.run_path(str(ROOT / "WP-0015/astra/formats.py"))["BLOCK"]
P = runpy.run_path(str(ROOT / "WP-0118/policy118.py"))
classify = runpy.run_path(str(ROOT / "WP-0119/bytes119.py"))["classify"]
OPEN = "<BLOCK>text[55,"
CONTROL = object()


def fragment(s):
    """Constructed complete ordinary pieces only. Grammar feasibility before ID checks."""
    if not s or "\ufffd" in s:
        return "unknown"
    tail = P["_completion"](55, s)
    if tail is P["UNKNOWN"]:
        return "unknown"
    if tail is None:
        return "dead"
    match = BLOCK.fullmatch(OPEN + s + tail)
    assert match and 55 < int(match[4]) <= 999 and 0 <= int(match[3]) < int(match[5]) <= 999
    if s.isspace():
        return "spacing"
    assert re.match(r"\s*\d", s)
    return "digit"


def first(pieces, immediate):
    """Synthetic rank order only. Assume token spelling and budget pass on viable text."""
    for s in pieces:
        if s is CONTROL:
            return None
        state = fragment(s)
        if state == "unknown":
            return None
        if state == "digit" or (state == "spacing" and not immediate):
            return s
    return None


def scalar_index():
    """Map each proper nonempty UTF-8 prefix to legal next classes, -1 for space."""
    all_prefixes, legal = set(), {}
    for n in range(0x80, 0x110000):
        if 0xD800 <= n <= 0xDFFF:
            continue
        c = chr(n)
        data = c.encode()
        tag = -1 if c.isspace() else unicodedata.decimal(c, None)
        # A following 1 keeps every one-digit prefix below 999 and permits spaces.
        match = BLOCK.fullmatch(OPEN + c + "1,999,999]<FORK>")
        assert bool(match) == (tag is not None)
        if match:
            assert int(match[3]) == 10 * max(0, tag) + 1
        for j in range(1, len(data)):
            u = data[:j]
            all_prefixes.add(u)
            if tag is not None:
                legal.setdefault(u, set()).add(tag)
    return all_prefixes, legal


def partial(data, closed, legal):
    """Only a proven incomplete scalar within the first top field is in scope."""
    if closed is not True or type(data) is not bytes or not data:
        return "unknown"
    if classify(data, closed) != "unknown":
        return "outside"
    try:
        data.decode()
    except UnicodeDecodeError as exc:
        left, u = data[:exc.start].decode(), data[exc.start:]
    else:
        raise AssertionError("expected a partial scalar")
    m = re.fullmatch(r"\s*(\d*)", left)
    limit = sys.get_int_max_str_digits()
    if not m or (limit and len(m[1]) >= limit):
        return "unknown"
    tags = legal.get(u, ())
    if not m[1]:
        possible = bool(tags)
    else:
        v = int(m[1])
        possible = any(d >= 0 and 10 * v + d <= 998 for d in tags)
    return "unknown" if possible else "dead"


def tops(digits):
    """Optimistic character-level upper bound for short unterminated prefixes."""
    assert digits.isdecimal() and len(digits) <= 8
    v = int(digits)
    return {i for m in (1, 10, 100, 1000) for i in range(v*m, min((v+1)*m, 999))}


def main():
    assert unicodedata.unidata_version == "15.0.0"
    groups = {
        "spacing": ["  ", "\n", "\u00a0"],
        "digit": ["0", " ６", "\n１０", " 172,", "172,606,206]<FORK>", "107,5"],
        "dead": ["²", " (", "999", "107,,", "107,5,", "172,606,172]"],
        "unknown": [None, "", "\ufffd", "172,606,206]<FORK>x"],
    }
    for label, cases in groups.items():
        for s in cases:
            assert fragment(s) == label, (s, label)
    frontier = [" (", "\n", "107,5,", "۶", " 172,"]
    assert first(frontier, False) == "\n" and first(frontier, True) == "۶"
    for barrier in (None, CONTROL):
        assert first([" (", "\n", barrier, " 172,"], True) is None
    for lead in ("\n", "  ", "1"):
        assert fragment(lead) in ("spacing", "digit")
        broken = OPEN + lead + OPEN + "172,606,206]<FORK>"
        assert len(BLOCK.findall(broken)) == 1 < broken.count("<BLOCK>")
    print("Fragment controls", sum(map(len, groups.values())), "restart failures", 3)

    prefixes, legal = scalar_index()
    assert len(prefixes) == 17651 and set(legal) <= prefixes
    for u in prefixes:
        assert partial(u, True, legal) == ("unknown" if u in legal else "dead")
    for raw in (b"\xc2", b" \xd9", b"\xf0\x9f", b"\n99\xef\xbc", b"1,\xc3", None):
        assert partial(raw, True, legal) == "unknown"
    for raw in (b"\xc3", b"\xf0\x9f\x98", b"1\xc2", b"100\xd9"):
        assert partial(raw, True, legal) == "dead"
        assert partial(raw, False, legal) == "unknown"
    assert partial(b"\x82", True, legal) == "outside"
    assert classify(b"\x82", True) == "impossible"
    assert classify(b"\xc2\x82", True) == "complete"
    for c in ("\u00a0", "٦", "\U0001fbf0"):
        assert fragment(c) in ("digit", "spacing")
    assert fragment("99８") == "digit" and fragment("99９") == "dead"
    print("Proper scalar prefixes at empty top", len(prefixes),
          "still unknown", len(legal), "dead", len(prefixes) - len(legal))

    bands = [{t for t in range(999) if abs(round(t*1224/999, 3) - ref) <= 8}
             for ref in (212.4, 392.4)]
    for s in ("0", "1", "3", "۶", "１０", "172", "319", "０1"):
        possible = tops(s)
        canon = "".join(str(unicodedata.decimal(c)) for c in s)
        exact = {t for t in range(999) if any(("0"*k + str(t)).startswith(canon)
                                             for k in range(len(s)+1))}
        assert possible == exact
        print(ascii(s), "possible", len(possible),
              "in aligned/moved bands", [len(possible & b) for b in bands])
    assert tops("0") == set(range(999))
    assert all(not tops(s) & b for s in ("۶", "１０") for b in bands)
    assert 172 in bands[0] and 319 in bands[1] and 172 not in bands[1]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    main()
