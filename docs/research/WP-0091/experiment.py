"""Per-worker lifetime schedule, frozen Linux references and offline tests."""
from pathlib import Path
import sys
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0087")]
import study as previous
from study import (REQUEST, scale, render, parse, check_fixtures, check_cutoff, prompt)
from inputs import validate
from fixture import TRUTH
sys.path.insert(0,str(HERE))
from audit import ROOT, GIB, require, read, encode, sha

PLAN = ROOT/"docs/coordination/WP-0091"
DEPTH, PREFIX, SUITE = 12,827,4800
CASE, SHORT = "w02", "w09"
N = {CASE:2878,SHORT:210,"warm":0}
MARKERS = {CASE:[0,959,1919],SHORT:[0,70,141]}
FILES = {k:scale.FILES[k] for k in ("warm",CASE,SHORT)}
DENSE_FILE = HERE.parent/"WP-0086/evidence/output-2.json"
DENSE_HASH = "a6fd2ec34a2180cda7d1059289bcf18b86fe2ac05cf1495a3bdb46a11e9d42a3"
PRIOR_FILE = HERE.parent/"WP-0089/replay.py"
PRIOR_HASH = "93e3ae51d8720964c1f142acffc2a64b5791e80f47c974121747a7d37064bc3f"
# Global slot numbers let the supervisor preserve one serial ledger.
POLICIES = "FSP"
ROUNDS = 40
SCHEDULE, GROUPS, BANKS = [], {}, {}
for policy in POLICIES:
    start = len(SCHEDULE)
    SCHEDULE.extend([["warm","W"],[SHORT,"E"],[SHORT,"E"]])
    first = len(SCHEDULE)
    for j in range(ROUNDS):
        slot = len(SCHEDULE)
        SCHEDULE.append([SHORT,policy])
        BANKS[slot] = first if policy=="P" else slot
    SCHEDULE.append([SHORT,"E"])
    diagnostic = len(SCHEDULE)
    for case in (CASE,SHORT):
        BANKS[len(SCHEDULE)] = diagnostic
        SCHEDULE.append([case,"D"])
    GROUPS[policy] = list(range(start,len(SCHEDULE)))
SLOTS = len(SCHEDULE)
require(SLOTS==138,"population")
OWNER = {slot:k for k,slots in GROUPS.items() for slot in slots}
PIN = HERE.parent/"WP-0090/evidence"


def lifecycle(slot):
    bank = BANKS.get(slot)
    if bank is None:
        return None,0,False
    before = sum(N[SCHEDULE[i][0]] for i in range(bank,slot))
    return bank,before,BANKS.get(slot+1)!=bank


def diagnostic(case):
    return read(PIN/("trace-1.json" if case==SHORT else "trace-2.json"))["projection"]["digests"]


def expected_inputs():
    old=read(scale.PLAN/"rasters.json")
    return {c:old[c] for c in FILES}


def sources():
    require(sha(DENSE_FILE.read_bytes())==DENSE_HASH and sha(PRIOR_FILE.read_bytes())==PRIOR_HASH,
            "dense source or prior projection drift")
    return dict(previous.sources(),dense=DENSE_HASH,projection=PRIOR_HASH,
                digests=sha(encode([diagnostic(k) for k in (SHORT,CASE)])))


def reference():
    sources()
    rows={CASE:read(DENSE_FILE),SHORT:previous.reference()}
    truth=read(TRUTH)
    for case,row in rows.items():
        validate(row,case,expected_inputs())
        require(row["count"]==N[case] and len(prompt(case))==PREFIX and
                [i for i,x in enumerate(row["token_ids"]) if x==scale.PAGE]==MARKERS[case],
                "token reference")
        for p,num in zip(row["parsed"],FILES[case][3],strict=True):
            require(p["source_page"]==num and p["output"]["text"]==
                    " ".join(line[0] for line in truth[num-1]["lines"]),"source text")
    return rows


def verify_output(row,slot,inputs,ref):
    if SCHEDULE[slot][1]=="W":
        previous.verify_output(row,0,inputs,ref[SHORT])
        return
    case=SCHEDULE[slot][0]
    validate(row,case,inputs)
    require(encode(row)==encode(ref[case]),"stock projection")


def check_trace(t,slot,ids):
    case,m=SCHEDULE[slot]
    n=N[case]
    require(m!="W","warm trace")
    require(0<slot<SLOTS and slot==t["slot"] and [t["case"],t["mode"]]==SCHEDULE[slot] and
            t["restored"] and t["reset"] and t["native_prefill"] and t["skip"] and
            t["binding"]==["B","B"],"slot binding")
    p,e=t["prefill"],t["choices"]
    require(len(ids)==n and len(p)==2 and len(e)==n+1 and 0<p[0]<p[1]<e[0][0] and
            [x[1] for x in e]==ids+[1] and [x[2] for x in e]==list(range(n+1)) and
            all(a[0]<b[0] for a,b in zip(e,e[1:])),"choices")
    builds=scale.refresh(PREFIX,n)
    require(t["layers"]==[dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),
            positions=builds,block_vectors=n) for i in range(DEPTH)],"history lifetime")
    g=t["projection"]
    bank,before,finish=lifecycle(slot)
    graph=bank is not None
    capture=slot==bank
    require(g["bank"]==bank and g["incoming"]==before and
            g["counts"]==([before+n]*DEPTH if graph else []) and
            g["visits"]==(n*DEPTH if graph else 0) and g["restored"] is True and
            g["remaining"]==(DEPTH if graph and not finish else 0),"graph counts")
    require((type(g["side"]) is int and g["side"]>0 and len(g["pools"])==DEPTH and
             len(set(g["pools"]))==DEPTH and min(g["pools"])>0) if graph else
            (g["side"] is None and g["pools"]==[]),"capture stream and pool labels")
    spans=g["capture"]
    require(len(spans)==(DEPTH if capture else 0) and
            all(e[0][0]<a<b<e[1][0] for a,b in spans) and
            all(x[1]<y[0] for x,y in zip(spans,spans[1:])), "first-use setup")
    reset=g["disposal"]
    require((len(reset)==2 and e[-1][0]<reset[0]<reset[1]) if finish else reset==[],
            "graph disposal")
    require(g["compared"]==(n*DEPTH if m=="D" else 0) and
            g["rechecked"]==((n-int(capture))*DEPTH if m=="D" else 0),"diagnostic count")
    require(g["digests"]==(diagnostic(case) if m=="D" else []),"projection digest")


if __name__=="__main__":
    import json
    sources()
    reference()
    result={}
    for case in FILES:
        images,result[case]=render(case)
        for image in images:
            image.close()
    require(result==expected_inputs(),"render mismatch")
    print(json.dumps(result,indent=2))
