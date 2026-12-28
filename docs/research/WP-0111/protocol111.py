"""WP-0111. Only an exact 11-layer shadow permits document comparisons."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"WP-0110"))
from protocol110 import (STAGES, WIDTH, check, legal, index_rounds, BANK, HISTORY,
                         POLICIES, SUITE, SCHEDULE as PREVIOUS, conforms)
sys.path.insert(0,str(HERE))

LAYERS = tuple(range(1,12))
ORDER = ("stock","current","all","all","current","stock")
CASES = tuple(f"w{i:02d}" for i in range(1,17))
TOKENS = dict(zip(CASES,(253,2878,209,209,210,209,209,209,210,209,209,209,211,209,209,253),
                  strict=True))
SCHEDULE = (PREVIOUS[:9] + [["gpu","capture",None]] +
            [["gpu",f"layer-{i}",None] for i in LAYERS] + [["gpu","retire",None]])
FIRST = len(SCHEDULE)
SCHEDULE.extend([[c,a,None] for a in ORDER for c in CASES])
SLOTS = len(SCHEDULE)
GROUPS = {"S":list(range(SLOTS))}
GIB = 1<<30
LIMIT = 12*GIB
check(FIRST==22 and SLOTS==118 and sum(TOKENS.values())==6105,"design")


def counts(j):
    return dict(prompt=[j]*11,decode=[sum(TOKENS[k] for k in CASES[:j])]*11)


def bank_check(record, widths, closed):
    check(record["widths"]==list(widths) and record["layers"]==11 and
          record["bank_bytes"]==11*BANK and record["graph_count"]==len(widths)*11
          and record["checked_tensors"]==33 and record["checked_matrices"]==2112,
          "resident bank or graph coverage")
    for key in ["before","packed","ready"]+(["last","after"] if closed else []):
        v=record[key]
        check(0<v["allocated"]<=v["reserved"]<=v["peak_reserved"]<=LIMIT and
              v["allocated"]<=v["peak_allocated"]<=v["peak_reserved"],"allocator samples")
    check(record["packed"]["allocated"]-record["before"]["allocated"]>=11*BANK
          and record["ready"]["allocated"]-record["before"]["allocated"]>=11*BANK,
          "incomplete simultaneous residence")
    if closed:
        check(record["after"]["allocated"]<=record["before"]["allocated"]+32*(1<<20),
              "unreleased graph storage")


def projection_check(data, arm, j):
    if arm=="stock":
        check(data is None,"unexpected router")
        return
    n=TOKENS[CASES[j]]
    before=sum(TOKENS[c] for c in CASES[:j])
    check(data["bank"]==0 and data["restored"] is True and data["incoming"]==before
          and data["counts"]==[before+n]*12 and data["visits"]==12*n
          and data["compared"]==data["rechecked"]==0 and data["digests"]==[]
          and len(data["capture"])==(0 if j else 12) and len(data["pools"])==12
          and len(data["disposal"])==(2 if j==15 else 0)
          and data["remaining"]==(0 if j==15 else 12), "persistent router")
