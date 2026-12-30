"""One-step lookahead on matched, guarded LF and horizontal continuations."""
from collections.abc import Sequence
from math import exp, fsum, inf, isfinite, log, log1p

N = 129280
BLOCK = 128828


def _score(value):
    if type(value) not in (float, int):
        raise ValueError("expected a numeric score")
    try:
        return float(value)
    except OverflowError as exc:
        raise ValueError("score outside floating-point range") from exc


def _next(scores):
    if (not isinstance(scores, Sequence) or isinstance(scores, (str, bytes, bytearray))
            or len(scores) != N):
        raise ValueError(f"expected {N} scores")
    values = tuple(map(_score, scores))
    if len(values) != N or any(not isfinite(x) and x != -inf for x in values):
        raise ValueError("invalid next vector")

    # Center the non-BLOCK partition independently, even if BLOCK wins by thousands.
    m = max(x for k, x in enumerate(values) if k != BLOCK)
    if m == -inf:
        raise ValueError("no finite non-BLOCK score")
    top = values.index(max(values))  # first maximum, including ties with BLOCK
    b = values[BLOCK]
    if b == -inf:
        return top, 0.0
    mass = fsum(exp(x - m) for k, x in enumerate(values) if k != BLOCK)
    d = (b - m) - log(mass)
    logq = -max(0.0, d) - log1p(exp(-abs(d)))
    if not isfinite(logq):
        raise ValueError("nonfinite log mass")
    return top, logq


def decide(z_l, z_i, next_l, next_i):
    """The caller verifies fork identity, branch eligibility and next-step guards."""
    z_l, z_i = _score(z_l), _score(z_i)
    if not (isfinite(z_l) and isfinite(z_i)):
        raise ValueError("nonfinite fork logit")
    top_l, logq_l = _next(next_l)
    top_i, logq_i = _next(next_i)
    try:
        gap = fsum((z_l, -z_i, logq_l, -logq_i))
    except OverflowError as exc:
        raise ValueError("gap outside floating-point range") from exc
    if not isfinite(gap):
        raise ValueError("nonfinite gap")
    soft = "L" if gap > 0 else "I"
    if top_l == top_i == BLOCK:
        pick, reason = "I", "both_block"
    elif top_l == BLOCK:
        pick, reason = "I", "l_block"
    elif top_i == BLOCK:
        pick, reason = "L", "i_block"
    else:
        pick, reason = soft, "soft"
    return dict(soft=soft, pick=pick, logq_l=logq_l, logq_i=logq_i, gap=gap,
                top_l=top_l, top_i=top_i, reason=reason)
