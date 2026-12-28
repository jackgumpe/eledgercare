"""Five-arm WP-0109 replay schedule and descriptive paired timing summaries."""

ARMS = ("packed", "direct", "gate", "up", "both")
BLOCKS = 10


def timing_order(arms, n, block):
    """WP-0107 order with one reversed pair per rotation of all five arms."""
    if (type(arms) not in (tuple, list) or tuple(arms) != ARMS
            or type(n) is not int or n not in (1, 2)
            or type(block) is not int or not 0 <= block < BLOCKS):
        raise RuntimeError("clock order")
    shift = block // 2
    order = list(ARMS[shift:] + ARMS[:shift])
    if n == 2:
        order += [name + "-split" for name in order]
    return order[::-1] if block % 2 else order


def _validate(series):
    if (type(series) is not list or len(series) != BLOCKS
            or any(type(t) is not int or t <= 0 for t in series)):
        raise RuntimeError("clock grid")


def _middle_sum(values):
    ordered = sorted(values)
    return ordered[BLOCKS // 2 - 1] + ordered[BLOCKS // 2]


def _half(value):
    return value // 2 if value % 2 == 0 else value / 2


def screen(control, candidate):
    """Use WP-0108's all-block direction and strict larger-span rule."""
    _validate(control)
    _validate(candidate)
    diffs = [a - b for a, b in zip(control, candidate, strict=True)]
    span = max(max(v) - min(v) for v in (control, candidate))
    twice_delta = _middle_sum(diffs)
    # Compare doubled integers so rounding a displayed median cannot change a decision.
    if min(diffs) > 0 and twice_delta > 2 * span:
        outcome = "faster"
    elif max(diffs) < 0 and -twice_delta > 2 * span:
        outcome = "slower"
    else:
        outcome = "unresolved"
    return dict(wins=sum(x > 0 for x in diffs), median_delta_ns=_half(twice_delta),
                span_ns=span, outcome=outcome)


def interaction(times):
    """Extra ns saved by adding up to gate versus adding up to packed, per block.

    Supply one matched panel. Direct must be present as the fifth schedule but
    does not enter the contrast. Positive values favor the second substitution.
    """
    if type(times) is not dict or set(times) != set(ARMS):
        raise RuntimeError("clock arms")
    for series in times.values():
        _validate(series)
    savings = [(g - b) - (p - u) for g, b, p, u in zip(
        times["gate"], times["both"], times["packed"], times["up"], strict=True)]
    return dict(blocks_ns=savings, median_ns=_half(_middle_sum(savings)),
                min_ns=min(savings), max_ns=max(savings))
