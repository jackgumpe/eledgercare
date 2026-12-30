"""One frozen conflict. Only an irreparable ordinary byte string may clear a missing piece."""
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def _load(name, packet):
    path = Path(__file__).resolve().parents[1] / packet / (name + ".py")
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_previous = _load("options121", "WP-0121")
_b = _previous._b
_classify = _load("bytes119", "WP-0119").classify


def select(mode, ids, scores, piece, raw):
    """WP-0121 keys and reasons. raw(k) returns exact ordinary bytes or None."""
    if mode not in ("first", "second", "horizontal"):
        raise ValueError("unknown option mode")
    text = cache(piece)
    ordinary = cache(raw)

    @cache
    def stable(k):
        s = text(k)
        if not s or "\ufffd" in s or any(0xD800 <= ord(c) <= 0xDFFF for c in s):
            return None
        return s

    # Only these two exits occur inside B's candidate loop after a proven
    # conflict with a textually dead native winner. Never repair the trigger.
    old = _b.decide("B", ids, scores, stable, set())
    if old["reason"] not in ("unknown_candidate", "legal_survivor"):
        return old
    if mode == "first" and old["reason"] == "legal_survivor":
        return old

    def impossible(k):
        if text(k) is not None or stable(ids[-1]) != ",":
            return False
        last = ordinary(ids[-1])
        return (type(last) is bytes and last == b"," and
                _classify(ordinary(k), True) == "impossible")

    first = None

    def stop(reason):
        if mode == "second" and first is not None:
            return first
        return dict(old, choice=old["native"], rank=1, reason=reason, witness=None)

    length = ids[::-1].index(_b.PAGE)
    left = _b._context(ids[len(ids)-length:], stable)
    excluded = set(old["blocked"])
    if ids.count(_b.PAGE) < 3:
        excluded.add(_b.EOS)
    ranked = sorted((k for k in range(_b.VOCAB) if k not in excluded),
                    key=lambda k: -scores[k])
    if left is None or ranked[0] != old["native"]:
        raise ValueError("inconsistent B prefix or ranking")

    for rank, k in enumerate(ranked, 1):
        if k in _previous._CONTROL:
            return stop("control")
        s = stable(k)
        if s is None and impossible(k):
            continue
        tail = _b._completion(left, s)
        if tail is None:
            continue
        if tail is _b.UNKNOWN:
            return stop("unknown_candidate")
        witness = _b._spell(tail, stable)
        if witness is None:
            return stop("uncertified_tail")
        cost, budget = 1 + len(witness), old["budget"]
        if cost + 1 > budget["page_left"] or cost + budget["reserve"] > budget["total_left"]:
            return stop("insufficient_budget")

        initial = first is None
        if initial:
            first = dict(old, choice=k, rank=rank, reason="legal_survivor", witness=witness)
            if mode == "first":
                return first

        # Second and horizontal additionally check the projected witness masks.
        failure = _previous._check(ids, k, witness, budget)
        if failure:
            return stop(failure)
        if mode == "second" and initial:
            continue
        if mode == "horizontal" and s[:len(s) - len(s.lstrip())].strip(" \t"):
            continue
        return dict(old, choice=k, rank=rank, reason=mode + "_survivor", witness=witness)
    return stop("no_survivor")
