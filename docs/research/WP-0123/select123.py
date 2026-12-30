"""Certify a distinct retry after the displaced-space native LF. No watch or model."""
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_spec = spec_from_file_location("byte122", Path(__file__).resolve().parents[1] /
                                "WP-0122/byte122.py")
_prior = module_from_spec(_spec)
_spec.loader.exec_module(_prior)
_b = _prior._b
_options = _prior._previous


def select(mode, ids, scores, piece, raw):
    """Keep WP-0122 intact outside the native LF retry, including every first call."""
    if mode == "first":
        return _prior.select(mode, ids, scores, piece, raw)

    text = cache(piece)
    original = _prior.select(mode, ids, scores, text, raw)
    if not (original["reason"] == "viable_native" and original["free"] == 223 and
            223 in original["blocked"] and original["native"] == original["choice"] == 201
            and original["rank"] == 1 and text(223) == " " and text(201) == "\n"):
        return original

    # viable_native establishes the unforced open field, but supplies no witness.
    # Certify rank one as well as every later viable addition before passing it.
    ordinary = cache(raw)

    @cache
    def stable(k):
        s = text(k)
        if not s or "\ufffd" in s or any(0xD800 <= ord(c) <= 0xDFFF for c in s):
            return None
        return s

    def impossible(k):
        if text(k) is not None or stable(ids[-1]) != ",":
            return False
        last = ordinary(ids[-1])
        return (type(last) is bytes and last == b"," and
                _prior._classify(ordinary(k), True) == "impossible")

    length = ids[::-1].index(_b.PAGE)
    left = _b._context(ids[len(ids)-length:], stable)
    blocked = set(original["blocked"])
    if ids.count(_b.PAGE) < 3:
        blocked.add(_b.EOS)
    ranked = sorted((k for k in range(_b.VOCAB) if k not in blocked),
                    key=lambda k: -scores[k])  # stable over ascending IDs
    if left is None or ranked[0] != original["native"]:
        raise ValueError("inconsistent native LF context or ranking")

    for rank, k in enumerate(ranked, 1):
        if k in _options._CONTROL:
            return original
        s = stable(k)
        if s is None and impossible(k):
            continue
        tail = _b._completion(left, s)
        if tail is _b.UNKNOWN:
            return original
        if tail is None:
            if rank == 1:
                return original
            continue
        witness = _b._spell(tail, stable)
        if _options._check(ids, k, witness, original["budget"]):
            return original
        if rank == 1:
            continue
        if mode == "horizontal" and s[:len(s) - len(s.lstrip())].strip(" \t"):
            continue
        return dict(original, choice=k, rank=rank, reason=mode + "_survivor", witness=witness)
    return original
