"""Five schedules for the two 1,280-input maps. Pure standard library."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GATE = HERE.parent / "WP-0108"
sys.path[:0] = [str(HERE), str(GATE)]
from clock109 import ARMS, BLOCKS, screen, timing_order, interaction
from protocol108 import (STAGES, WIDTH, check, index_rounds, legal, order, sequences, stages,
                         MATRIX, BANK, HISTORY, REPEATS, SCHEDULE, SLOTS, GROUPS, POLICIES, SUITE)
sys.path.insert(0, str(HERE))
ALLOCATION_ORDER = ("direct", "packed", "gate", "up", "both")
CUSTOM = {"gate": ("gate",), "up": ("up",), "both": ("gate","up")}


def conforms(offline, arms):
    """WP-0108 arithmetic and control checks, plus the frozen build's binary digest."""
    import emission108
    return (emission108.conforms(offline, arms) and
            all(a["compiled"]["cubin"] == offline["cubin"] for a in arms))
