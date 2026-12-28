"""WP-0110. Complete the three projections, keeping their boundaries visible."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "WP-0109"))
from protocol109 import (STAGES, WIDTH, check, index_rounds, legal, order, sequences, stages,
                         MATRIX, BANK, HISTORY, REPEATS, SCHEDULE, SLOTS, GROUPS, POLICIES, SUITE,
                         BLOCKS, screen)
from clock109 import interaction as contrast
sys.path.insert(0, str(HERE))

ARMS = ("packed", "direct", "both", "down", "all")
ALLOCATION_ORDER = ("direct", "packed", "both", "down", "all")
CUSTOM = {"both": ("gate","up"), "down": ("down",), "all": ("gate","up","down")}


def interaction(times):
    """(both - all) - (packed - down), using the same paired contrast as WP-0109."""
    check(type(times) is dict and set(times)==set(ARMS), "clock arms")
    return contrast(dict(packed=times["packed"], direct=times["direct"],
                         gate=times["both"], up=times["down"], both=times["all"]))


def timing_order(arms, n, block):
    """Balance position and each directed neighbor within each dispatch mode."""
    check(tuple(arms)==ARMS and type(n) is int and n in (1,2) and
          type(block) is int and 0<=block<BLOCKS, "clock order")
    names = [ARMS[(i+block//2)%5] for i in (0,1,4,2,3)]
    if n==2:
        names += [name+"-split" for name in names]
    return names[::-1] if block%2 else names


def conforms(offline, arms):
    import emission110
    return (emission110.conforms(offline, arms) and
            all(a["compiled"]["cubin"] == offline["cubin"] for a in arms))
