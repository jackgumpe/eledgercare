"""Causal first-comma decisions for WP-0118. No decoder, model or file access."""
from functools import lru_cache
from math import isfinite
import re

VOCAB = 129280
PAGE, EOS = 128827, 1
BLOCK, FORK = 128828, 128829
UNKNOWN = object()
OPEN = re.compile(r"text\s*\[\s*(\d+),")
DIGITS = re.compile(r"\d+")


def _context(ids, piece):
    """Only the last actual block on the active page can open this field."""
    start = next((i for i in range(len(ids)-1, -1, -1) if ids[i] == BLOCK), None)
    if start is None or piece(BLOCK) != "<BLOCK>":
        return None
    parts = [piece(k) for k in ids[start+1:]]
    if None in parts:
        return None
    m = OPEN.fullmatch("".join(parts))
    try:
        if m and (left := int(m[1])) < 999:
            return left
    except ValueError:  # oversized decimal, unsupported by the reader
        pass
    return None


def _completion(left, fragment):
    """One character tail, None for a proven dead prefix, UNKNOWN for uncertainty."""
    if fragment is None:
        return UNKNOWN
    s = fragment
    # Top, right and bottom. A bottom of 999 works at every allowed top.
    lower = [0, left+1, None]
    upper = [998, 999, 999]
    for i in range(3):
        s = s.lstrip()
        m = DIGITS.match(s)
        if not m:
            if s:
                return None
            return ("1,999,999", "999,999", "999")[i] + "]<FORK>"
        try:
            value = int(m[0])
        except ValueError:
            return UNKNOWN
        s = s[m.end():]
        if value > upper[i]:
            return None
        if not s:
            # If below the lower bound, take the largest possible k-digit
            # extension at the first width that intersects the allowed range.
            for k in range(4):
                lo = value * 10**k
                hi = min(upper[i], lo + 10**k - 1)
                if max(lower[i], lo) <= hi:
                    extra = str(hi-lo).zfill(k) if k else ""
                    return extra + (",999,999", ",999", "")[i] + "]<FORK>"
            return None
        if value < lower[i]:
            return None
        if i == 0:
            lower[2] = value+1
        if i < 2:
            if s[0] != ",":
                return None
            s = s[1:]
    s = s.lstrip()
    end = "]<FORK>"
    if end.startswith(s):
        return end[len(s):]
    return UNKNOWN if s.startswith(end) else None  # crossed into payload


def _spell(tail, piece):
    """Shortest spelling found in the known pieces, without forcing a future choice."""
    if not tail:
        return []
    # Pinned tail tokens plus a 9 for partial fields. Verify every spelling.
    spelling = {0: []}
    fragments = {}
    for k in (19, 14, 8834, 63, FORK, 27):
        if (s := piece(k)) and s in tail:
            fragments.setdefault(s, k)
    for start in range(len(tail)):
        if start in spelling:
            for s, k in fragments.items():
                end = start + len(s)
                if tail.startswith(s, start) and (
                        end not in spelling or len(spelling[start])+1 < len(spelling[end])):
                    spelling[end] = spelling[start] + [k]
    return spelling.get(len(tail))


def _bans(ids):
    n = len(ids)
    return {ids[i] for i in range(max(0, n-1024)+34, n) if ids[i-34:i] == ids[-34:]}


def decide(arm, ids, scores, piece, used):
    """Only A on success adds a tuple to used. piece returns a stable append or None."""
    if arm not in ("S", "A", "B") or len(scores) != VOCAB or not all(map(isfinite, scores)):
        raise ValueError("arm or score vector")
    if not all(type(k) is int and 0 <= k < VOCAB for k in ids):
        raise ValueError("invalid generated ID")
    markers = [j for j, token in enumerate(ids) if token == PAGE]
    pages = len(markers)
    start = markers[-1]+1 if pages else 0
    length = len(ids)-start
    # Current payload and final EOS, plus room for a marker, compact
    # twelve-ID box and payload on each remaining page.
    budget = dict(page_left=20000-length, total_left=min(24000, 131072-827)-len(ids),
                  reserve=2 + 14*max(0, 3-pages))
    banned = _bans(ids)
    forced = pages > 3 or length >= 20000
    if forced:
        allowed = [PAGE if pages < 3 else EOS]
    else:
        allowed = [0, *range(2, VOCAB)] if pages < 3 else range(VOCAB)
    free = max(allowed, key=scores.__getitem__)
    native = max((k for k in allowed if k not in banned), key=scores.__getitem__, default=None)
    if native is None:
        raise ValueError("empty native support")

    def result(reason, choice=native, rank=1, witness=None):
        return dict(choice=choice, native=native, free=free, blocked=sorted(banned),
                    reason=reason, rank=rank, budget=budget, witness=witness)

    if forced:
        return result("forced_boundary")
    if arm == "S" or free not in banned:
        return result("stock" if arm == "S" else "winner_unchanged")
    if not pages or native in (0, PAGE, EOS, BLOCK, FORK) or free in (0, PAGE, EOS, BLOCK, FORK):
        return result("control")

    @lru_cache(maxsize=None)
    def stable(k):
        text = piece(k)
        if not text or "\ufffd" in text or any(0xd800 <= ord(c) <= 0xdfff for c in text):
            return None
        return text

    if stable(free) != " ":
        return result("unknown_free" if stable(free) is None else "not_space")
    left = _context(ids[start:], stable)
    if left is None:
        return result("unsupported_context")
    original = _completion(left, stable(native))
    if original is not None:
        return result("unknown_native" if original is UNKNOWN else "viable_native")
    key = tuple(ids[-34:])
    if arm == "A" and key in used:
        return result("used_suffix")

    if arm == "A":
        candidates = [free]
    else:
        candidates = sorted((k for k in allowed if k not in banned), key=lambda k: -scores[k])
    for rank, token in enumerate(candidates, 1):
        if token in (0, PAGE, EOS, BLOCK, FORK):
            return result("control")
        tail = _completion(left, stable(token))
        if tail is None:
            continue
        if tail is UNKNOWN:
            return result("unknown_candidate")
        witness = _spell(tail, stable)
        if witness is None:
            return result("uncertified_tail")
        cost = 1 + len(witness)
        if cost+1 > budget["page_left"] or cost+budget["reserve"] > budget["total_left"]:
            return result("insufficient_budget")
        if arm == "A":
            used.add(key)
            return result("restore_space", token, None, witness)
        return result("legal_survivor", token, rank, witness)
    return result("no_survivor")
