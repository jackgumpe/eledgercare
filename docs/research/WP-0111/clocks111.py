"""WP-0111 identity and timing checks. Two descriptive passes, no inference.

Elapsed time is measured in half-open intervals. Total includes any time outside
the 16 windows. Dense and other sum window durations only. Rates use the page
count divided by mean elapsed time. Positive deltas are savings vs the control.
"""

import hashlib
import json
from pathlib import Path

ORDER = ("stock", "current", "all", "all", "current", "stock")
CASES = tuple(f"w{i:02}" for i in range(1, 17))
DENSE = "w02"
# WP-0092 experiment.N, omitting warmup. Importing experiment loads its engine.
N = dict(zip(CASES, (253, 2878, 209, 209, 210, 209, 209, 209,
                     210, 209, 209, 209, 211, 209, 209, 253), strict=True))
JOIN_HASH = "3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396"


def _reference():
    raw = (Path(__file__).resolve().parents[1] / "WP-0086/evidence/document-0.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != JOIN_HASH:
        raise ValueError("WP-0086 stock document changed")
    return dict(zip(CASES, json.loads(raw)["outputs"], strict=True))


OUTPUTS = _reference()
_PAGES = {"total": 48, "dense": 3, "other": 45, **dict.fromkeys(CASES, 3)}
_DOCUMENT = {"arm", "start_ns", "end_ns", "windows", "joined"}
_WINDOW = {"case", "start_ns", "end_ns", "tokens", "output"}


def _elapsed(row, keys, earliest, label):
    if type(row) is not dict or row.keys() != keys:
        raise ValueError(f"{label} fields")
    start, end = row["start_ns"], row["end_ns"]
    if type(start) is not int or type(end) is not int or not earliest <= start < end:
        raise ValueError(f"{label} interval or order")
    return end - start


def _document(doc, arm, earliest):
    total = _elapsed(doc, _DOCUMENT, earliest, arm)
    if doc["arm"] != arm or doc["joined"] != JOIN_HASH:
        raise ValueError(f"{arm} order or joined digest")
    windows = doc["windows"]
    if type(windows) is not list or len(windows) != len(CASES):
        raise ValueError(f"{arm} window count")
    cursor = doc["start_ns"]
    durations = {}
    for case, row in zip(CASES, windows, strict=True):
        durations[case] = _elapsed(row, _WINDOW, cursor, f"{arm} {case}")
        cursor = row["end_ns"]
        if cursor > doc["end_ns"]:
            raise ValueError(f"{arm} {case} outside document")
        if (row["case"] != case or row["output"] != OUTPUTS[case]
                or type(row["tokens"]) is not int or row["tokens"] != N[case]):
            raise ValueError(f"{arm} {case} identity or token count")
    return dict(total=total, dense=durations[DENSE],
                other=sum(durations.values()) - durations[DENSE], **durations)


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
    # Compare twice the mean to twice the spread before any conversion to float.
    if min(delta) > 0 and sum(delta) > 2 * spread:
        outcome = "faster"
    elif max(delta) < 0 and sum(delta) < -2 * spread:
        outcome = "slower"
    else:
        outcome = "unresolved"
    return dict(delta_ns=delta, mean_delta_ns=_mean(delta), span_ns=spread,
                reduction_pct=100 * sum(delta) / sum(a), outcome=outcome)


def verify(documents):
    """Check all six documents before comparing arms by chronological pass."""
    if type(documents) is not list or len(documents) != len(ORDER):
        raise ValueError("expected six measured documents")
    passes = {arm: [] for arm in ORDER[:3]}
    cursor = 0
    for doc, arm in zip(documents, ORDER, strict=True):
        passes[arm].append(_document(doc, arm, cursor))
        cursor = doc["end_ns"]

    arms = {}
    for arm, pair in passes.items():
        arms[arm] = {k: _summary([d[k] for d in pair], pages) for k, pages in _PAGES.items()}
    comparisons = {}
    for candidate, control in (("all", "stock"), ("current", "stock"), ("all", "current")):
        comparisons[f"{candidate}_vs_{control}"] = {
            k: _compare(arms[control][k], arms[candidate][k]) for k in _PAGES}
    return dict(arms=arms, comparisons=comparisons)
