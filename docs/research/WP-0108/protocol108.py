"""Pinned single-projection experiment. Standard library only."""
from pathlib import Path
from statistics import median
import sys
HERE = Path(__file__).resolve().parent
OLDER = HERE.parent / "WP-0107"
sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0105"), str(OLDER)]
from protocol105 import (SCHEDULE as PREVIOUS, STAGES, WIDTH, check, index_rounds,
                         legal, order)
from protocol107 import sequences, stages, timing_order, MATRIX, BANK, HISTORY, REPEATS
sys.path.insert(0, str(HERE))

SCHEDULE = PREVIOUS[:6] + [["gpu", arm, None] for arm in
                           ("emitted", "probes", "stores", "resources", "audit", "timing")]
SLOTS = len(SCHEDULE)
GROUPS = {"S": list(range(SLOTS))}
POLICIES = "S"
SUITE = 3600
ARMS = ("packed", "direct", "gate")
ALLOCATION_ORDER = ("direct", "packed", "gate")
BLOCKS = 12


def screen(control, candidate):
    check(len(control) == len(candidate) == BLOCKS and all(
        type(t) is int and t > 0 for t in control+candidate), "clock grid")
    diffs = [a-b for a,b in zip(control,candidate,strict=True)]
    span = max(max(v)-min(v) for v in (control, candidate))
    delta = median(diffs)
    return dict(wins=sum(x>0 for x in diffs), median_delta_ns=delta, span_ns=span,
                outcome="faster" if min(diffs)>0 and delta>span else
                "slower" if max(diffs)<0 and -delta>span else "unresolved")
