"""Fixed order of controls and shadow work, with no device access on import."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0]=[str(HERE), str(HERE.parent/"WP-0105")]
from protocol105 import (SCHEDULE as PREVIOUS, STAGES, WIDTH, check, screen,
                         index_rounds, legal, BLOCKS, order)

SCHEDULE = PREVIOUS[:6] + [["gpu", arm, None] for arm in
                           ("address", "arithmetic", "triples", "resources", "audit", "timing")]
SLOTS = len(SCHEDULE)
GROUPS = {"S": list(range(SLOTS))}
POLICIES = "S"
SUITE = 3600
ARMS = ("gather", "packed", "direct")
MATRIX = ("gate","up","down")
BANK = 64 * 896 * 1280 * 3 * 2
CROSS = ("P0:P1","D00:D11","D00:D10","D00:D01","D01:D11","D10:D11")
REPEATS = 32
HISTORY = HERE.parent/"WP-0105/evidence"


def sequences(rows):
    # Predictive rows in original order within each window and shape.
    out = {}
    for win in ("w09","w02"):
        for n in (1,2):
            part = [tag for tag,count in rows.items() if count==n and tag.startswith(win+"-")]
            check(len(part)>1,"sequence coverage")
            out[win+"-"+str(n)] = part
            out[win+"-"+str(n)+"-repeated"] = [part[0]]*REPEATS
    return out


def stages(arms, n):
    return [name+suffix for name in arms for suffix in (["","-split"] if n==2 else [""])]


def timing_order(arms, n, block):
    # Alternate the order of split and joint variants across each reversed pair of blocks.
    keys = order(list(arms), block)
    if n==1:
        return keys
    split = [k+"-split" for k in keys]
    return split+keys if block%2 else keys+split
