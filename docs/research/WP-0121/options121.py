"""One history, one score vector. The caller owns rollback and contextual decoding."""
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_spec = spec_from_file_location("policy118", Path(__file__).resolve().parents[1] /
                                "WP-0118/policy118.py")
_b = module_from_spec(_spec)
_spec.loader.exec_module(_b)
_CONTROL = frozenset((0, _b.EOS, _b.PAGE, _b.BLOCK, _b.FORK))


def _check(ids, token, witness, budget):
    """WP-0120 projected spelling check, including future exclusions on these IDs."""
    if witness is None:
        return "uncertified_tail"
    cost = 1 + len(witness)
    if cost + 1 > budget["page_left"] or cost + budget["reserve"] > budget["total_left"]:
        return "insufficient_budget"
    # The spelling alphabet contains neither a page marker nor EOS. Entry is an
    # unforced B success and the length check reserves at least one payload ID.
    here = list(ids[-1024:])
    for k in (token, *witness):
        if k in _b._bans(here):
            return "blocked_witness"
        here.append(k)
    return None


def select(mode, ids, scores, piece):
    """Return B's keys. An unavailable second choice returns B exactly."""
    if mode not in ("first", "second", "horizontal"):
        raise ValueError("unknown option mode")
    if mode == "first":
        return _b.decide("B", ids, scores, piece, set())

    @cache
    def stable(k):
        s = piece(k)
        if not s or "\ufffd" in s or any(0xD800 <= ord(c) <= 0xDFFF for c in s):
            return None
        return s

    first = _b.decide("B", ids, scores, stable, set())
    if first["reason"] != "legal_survivor":
        return first

    def unavailable(reason):
        if mode == "second":
            return first
        return dict(first, reason=reason, choice=first["native"], rank=1, witness=None)

    # A B success proves a current page, an open field and no forced transition.
    length = ids[::-1].index(_b.PAGE)
    left = _b._context(ids[len(ids)-length:], stable)
    excluded = set(first["blocked"])
    if ids.count(_b.PAGE) < 3:
        excluded.add(_b.EOS)
    ranked = sorted((k for k in range(_b.VOCAB) if k not in excluded),
                    key=lambda k: -scores[k])  # stable, lower ID first
    start = first["rank"] - 1
    if left is None or ranked[start] != first["choice"]:
        raise ValueError("inconsistent B prefix or ranking")

    # Every higher survivor was already proved dead by the same B call.
    for index in range(start, len(ranked)):
        token = ranked[index]
        if token in _CONTROL:
            return unavailable("control")
        s = stable(token)
        tail = _b._completion(left, s)
        if tail is None:
            continue
        if tail is _b.UNKNOWN:
            return unavailable("unknown_candidate")
        witness = _b._spell(tail, stable)
        failure = _check(ids, token, witness, first["budget"])
        if failure:
            return unavailable(failure)
        if mode == "second":
            if index == start:
                continue
        else:
            padding = s[:len(s) - len(s.lstrip())]
            if padding.strip(" \t"):
                continue
        return dict(first, choice=token, rank=index+1, witness=witness,
                    reason=mode + "_survivor")
    return unavailable("no_survivor")
