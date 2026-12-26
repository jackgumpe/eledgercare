"""Document-paired schedule, frozen Linux references and offline tests."""
from pathlib import Path
import sys
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0087")]
import study as previous
from study import (REQUEST, scale, render, parse, check_fixtures, check_cutoff, prompt)
from inputs import validate
from grading import accuracy, assemble, coverage
ENGINE=HERE.parent/"WP-0091"
sys.path[:0]=[str(HERE),str(ENGINE)]
from audit import ROOT, GIB, require, read, encode, sha

PLAN = ROOT/"docs/coordination/WP-0092"
DEPTH, PREFIX, SUITE = 12,827,15600
CASES,FILES=scale.CASES,scale.FILES
WIDTH=len(CASES)
CASE, SHORT = "w02", "w09"
N = dict(zip(CASES,[253,2878,209,209,210,209,209,209,210,209,209,209,211,209,209,253],strict=True))
N["warm"]=0
STOCK=HERE.parent/"WP-0086/evidence"
JOIN_HASH="3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396"
TRUTH_HASH="ba94f3394c4eb560c16fa458055a628090ad65c71635d33a8aefe7733ff34bb3"
PIN=HERE.parent/"WP-0090/evidence"
IMPLEMENTATION={"replay":"c6e7b58af714138e0818916efd4f875dd131e1d62bc352a78e248bf08e7e9e30",
                "allocator":"0629a26e063750d4957f68aecd2bf58f0755668abc3ea0ccc6162cf2d6b45553"}

# The WP-0091 S policy reuses one native side stream when acquiring a set.
# BANKS controls the lifetime of graphs independently of the capture stream.
POLICIES="S"
DOCUMENTS,PAIRS=[],[]
for j,order in enumerate(REQUEST):
    for name in ("GR" if j in (0,1,2,7) else "RG"):
        PAIRS.append(dict(test=name,order=order,first=len(DOCUMENTS)))
        arms="EE" if name=="R" else "EP"
        DOCUMENTS.extend(arms if order=="AB" else arms[::-1])
require("".join(DOCUMENTS)=="".join("EPEE PEEE PEEE EEEP EEEP EEPE EEPE EPEE".split()),"order")
MEASURED=len(DOCUMENTS)
DOCUMENTS.extend("DD")
SCHEDULE=[["warm","W"]]
BANKS={}
for doc,mode in enumerate(DOCUMENTS):
    bank=1+WIDTH*min(doc,MEASURED)
    for case in CASES:
        if mode!="E":
            BANKS[len(SCHEDULE)]=bank
        SCHEDULE.append([case,mode])
SLOTS=len(SCHEDULE)
GROUPS={"S":list(range(SLOTS))}
OWNER={i:"S" for i in GROUPS["S"]}
require(WIDTH==16 and MEASURED==32 and SLOTS==545 and sum(N.values())==6105,"population")


def lifecycle(slot):
    bank = BANKS.get(slot)
    if bank is None:
        return None,0,False
    before = sum(N[SCHEDULE[i][0]] for i in range(bank,slot))
    return bank,before,BANKS.get(slot+1)!=bank


def prior_digest(case):
    if case not in (SHORT,CASE):
        return None
    return read(PIN/("trace-1.json" if case==SHORT else "trace-2.json"))["projection"]["digests"]


def expected_inputs():
    return read(scale.PLAN/"rasters.json")


def sources():
    for name,h in IMPLEMENTATION.items():
        require(sha((ENGINE/(name+".py")).read_bytes())==h,"engine drift")
    require(sha((STOCK/"document-0.json").read_bytes())==JOIN_HASH and
            sha((STOCK/"first-stock.json").read_bytes())==TRUTH_HASH,"stock and truth pins")
    return dict(previous.sources(),joined=JOIN_HASH,score=TRUTH_HASH,engine=IMPLEMENTATION,
                digests=sha(encode([prior_digest(k) for k in (SHORT,CASE)])))


def reference():
    sources()
    rows={}
    joined=read(STOCK/"document-0.json")
    for i,c in enumerate(CASES,1):
        path=STOCK/f"output-{i}.json"
        row=read(path)
        validate(row,c,expected_inputs())
        require(path.read_bytes()==encode(row) and sha(encode(row))==joined["outputs"][i-1] and
                row["count"]==N[c] and len(prompt(c))==PREFIX,"window pin")
        rows[c]=row
    require(assemble([rows[c]["parsed"] for c in CASES],joined["outputs"])==joined,"join reference")
    score=accuracy(joined)
    require(score==read(STOCK/"first-stock.json") and coverage(score) and
            score["exact_pages"]==48 and score["edits"]==0 and score["words"]==2423 and
            sum(len(p["actual_ids"]) for p in score["pages"])==111,"truth")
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
    if m=="D":
        hashes=g["digests"]
        require(len(hashes)==DEPTH and all(len(x)==64 and int(x,16)>=0 for x in hashes) and
                (prior_digest(case) is None or hashes==prior_digest(case)),"projection digest")
    else:
        require(g["digests"]==[],"unexpected diagnostic")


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
