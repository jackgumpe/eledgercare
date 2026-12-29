"""WP-0113 mirrored clocks, adapted from clocks111. Standard library only.

The first stock pass anchors the identities. All intervals are half-open.
Total includes gaps. Group durations sum only their windows. The two window
order statistics are computed separately per pass. Rates divide page counts
by mean elapsed time. Schedule counts describe a hypothetical two-slot queue,
never elapsed time. None of these checks scores text against synthetic truth.
"""

import re

ORDER = ("stock", "all", "all", "stock")
CASES = tuple(f"w{i:02}" for i in range(1, 65))
DENSE = ("w02", "w23", "w42", "w62")
EXPANDED = ("w01", "w16", "w17", "w32", "w33", "w48", "w49", "w64")
_GROUPS = {
    "dense": DENSE,
    "other": tuple(k for k in CASES if k not in DENSE),
    "expanded": EXPANDED,
    "ordinary": tuple(k for k in CASES if k not in DENSE + EXPANDED),
    **{f"q{q+1}": CASES[16*q:16*(q+1)] for q in range(4)},
    "tail": CASES[-2:],  # w63 and w64 follow the last dense window.
}
_PAGES = {"total": 192, **{k: 3 * len(v) for k, v in _GROUPS.items()},
          "p95": 3, "max": 3, **dict.fromkeys(CASES, 3)}
_DOCUMENT = {"arm", "start_ns", "end_ns", "windows", "joined"}
_WINDOW = {"case", "start_ns", "end_ns", "tokens", "output"}


def _digest(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def _elapsed(row, keys, earliest, label):
    if type(row) is not dict or row.keys() != keys:
        raise ValueError(f"{label} fields")
    start, end = row["start_ns"], row["end_ns"]
    if type(start) is not int or type(end) is not int or not earliest <= start < end:
        raise ValueError(f"{label} interval or order")
    return end - start


def _document(doc, arm, earliest, reference):
    total = _elapsed(doc, _DOCUMENT, earliest, arm)
    if doc["arm"] != arm or not _digest(doc["joined"]):
        raise ValueError(f"{arm} order or joined digest")
    if reference is not None and doc["joined"] != reference["joined"]:
        raise ValueError(f"{arm} joined digest differs from stock")
    windows = doc["windows"]
    if type(windows) is not list or len(windows) != len(CASES):
        raise ValueError(f"{arm} window count")
    cursor = doc["start_ns"]
    durations = {}
    for i, (case, row) in enumerate(zip(CASES, windows, strict=True)):
        durations[case] = _elapsed(row, _WINDOW, cursor, f"{arm} {case}")
        cursor = row["end_ns"]
        if cursor > doc["end_ns"]:
            raise ValueError(f"{arm} {case} outside document")
        if (row["case"] != case or not _digest(row["output"])
                or type(row["tokens"]) is not int or not 0 < row["tokens"] < 24000):
            raise ValueError(f"{arm} {case} identity or token count")
        if reference is not None:
            stock = reference["windows"][i]
            if row["tokens"] != stock["tokens"] or row["output"] != stock["output"]:
                raise ValueError(f"{arm} {case} differs from stock")

    groups = {k: sum(durations[case] for case in cases) for k, cases in _GROUPS.items()}
    ordered = sorted(durations.values())
    # Nearest rank ceil(0.95 * 64) = 61. Different passes may select different cases.
    return dict(total=total, **groups, p95=ordered[60], max=ordered[-1], **durations)


def _mean(pair):
    total = sum(pair)
    return total // 2 if total % 2 == 0 else total / 2


def _summary(pair, pages):
    mean_ns = _mean(pair)
    return dict(elapsed_ns=pair, mean_ns=mean_ns, span_ns=abs(pair[1] - pair[0]),
                mean_s=mean_ns / 1_000_000_000,
                seconds_per_page=mean_ns / (pages * 1_000_000_000),
                pages_per_minute=pages * 60_000_000_000 / mean_ns)


def _compare(control, candidate):
    a, b = control["elapsed_ns"], candidate["elapsed_ns"]
    delta = [x - y for x, y in zip(a, b, strict=True)]
    spread = max(control["span_ns"], candidate["span_ns"])
    # Compare doubled integer ns. Equality with the larger span is unresolved.
    if min(delta) > 0 and sum(delta) > 2 * spread:
        outcome = "faster"
    elif max(delta) < 0 and sum(delta) < -2 * spread:
        outcome = "slower"
    else:
        outcome = "unresolved"
    return dict(delta_ns=delta, mean_delta_ns=_mean(delta), span_ns=spread,
                reduction_pct=100 * sum(delta) / sum(a), outcome=outcome)


def _schedules(lengths):
    """Each window omits its prefill choice and includes one terminal decision.

    Each busy slot advances one decision per unit round with zero setup delay.
    Fixed neighbors wait for each other. FIFO admits the next window as soon
    as either slot empties, choosing slot zero on ties. No future length is
    needed for assignment. The capacity floor ignores window dependencies.
    """
    decisions = sum(lengths)

    def counts(rounds):
        # D = 2*paired + singletons and R = paired + singletons.
        return dict(rounds=rounds, paired=decisions - rounds, singletons=2 * rounds - decisions)

    adjacent = sum(max(lengths[i:i+2]) for i in range(0, len(lengths), 2))
    finish = [0, 0]
    for n in lengths:
        slot = 0 if finish[0] <= finish[1] else 1
        finish[slot] += n
    return dict(decisions=decisions, capacity_floor=(decisions + 1) // 2,
                adjacent=counts(adjacent), fifo=counts(max(finish)))


def verify(documents):
    """Validate four complete passes before returning timings and offline counts."""
    if type(documents) is not list or len(documents) != len(ORDER):
        raise ValueError("expected four measured documents")
    passes = {"stock": [], "all": []}
    cursor = 0
    stock = None
    for doc, arm in zip(documents, ORDER, strict=True):
        passes[arm].append(_document(doc, arm, cursor, stock))
        cursor = doc["end_ns"]
        if stock is None:
            stock = doc

    arms = {}
    for arm, pair in passes.items():
        arms[arm] = {k: _summary([d[k] for d in pair], pages) for k, pages in _PAGES.items()}
    comparison = {k: _compare(arms["stock"][k], arms["all"][k]) for k in _PAGES}
    return dict(arms=arms, comparisons=dict(all_vs_stock=comparison),
                schedules=_schedules([w["tokens"] for w in stock["windows"]]))
