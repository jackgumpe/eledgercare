"""A single qualification, then four fresh 192-page passes. No trained changes."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"WP-0111"))
from protocol111 import (STAGES, WIDTH, legal, index_rounds, check, BANK, LAYERS, HISTORY,
                         LIMIT, bank_check, conforms, SCHEDULE as PRIOR, FIRST)
sys.path.insert(0,str(HERE))
ORDER = ("stock","all","all","stock")
CASES = tuple(f"w{i:02d}" for i in range(1,65))
DENSE = ("w02","w23","w42","w62")
EXPANDED = tuple(CASES[i] for i in range(64) if i%16 in (0,15))
SCHEDULE = PRIOR[:FIRST]+[[c,a,None] for a in ORDER for c in CASES]
SLOTS = len(SCHEDULE)
POLICIES = "S"
GROUPS = {"S":list(range(SLOTS))}
SUITE = 9000
check(FIRST==22 and SLOTS==278 and LAYERS==tuple(range(1,12)), "design")


def lengths(doc):
    """Lengths size checks and counters only. Never supply a token to the decoder."""
    if doc is None:
        return {}
    rows=doc["windows"]
    check(doc["arm"]=="stock" and len(rows)==len(CASES) and
          all(row["case"]==c and type(row["tokens"]) is int and 0<row["tokens"]<24000
              for row,c in zip(rows,CASES,strict=True)), "first stock coverage")
    return {row["case"]:row["tokens"] for row in rows}


def counts(j, tokens):
    return dict(prompt=[j]*11,decode=[sum(tokens[k] for k in CASES[:j])]*11)


def projection_check(data, arm, j, tokens):
    if arm=="stock":
        check(data is None,"unexpected router")
        return
    check(arm=="all","arm")
    n=tokens[CASES[j]]
    before=sum(tokens[c] for c in CASES[:j])
    last=j==len(CASES)-1
    check(data["bank"]==0 and data["restored"] is True and data["incoming"]==before
          and data["counts"]==[before+n]*12 and data["visits"]==12*n
          and data["compared"]==data["rechecked"]==0 and data["digests"]==[]
          and len(data["capture"])==(0 if j else 12) and len(data["pools"])==12
          and len(data["disposal"])==(2 if last else 0)
          and data["remaining"]==(0 if last else 12), "persistent router")


def assemble(groups,digests):
    pages=[p for group in groups for p in group]
    check(len(digests)==len(groups)==len(CASES) and all(len(group)==3 for group in groups)
          and [p["source_page"] for p in pages]==list(range(1,193)),"source coverage")
    return dict(outputs=digests,pages=pages)
