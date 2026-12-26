"""Frozen short-input comparison. The WP-0091 router engine serves both arms."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/"WP-0087")]
import study as previous
from study import (REQUEST, scale, render, parse, check_fixtures, check_cutoff, prompt,
                   CASE, FILES, expected_inputs)
ENGINE=HERE.parent/"WP-0091"
sys.path[:0]=[str(HERE),str(ENGINE)]
from audit import ROOT, GIB, require, read, encode, sha

PLAN=ROOT/"docs/coordination/WP-0093"
DEPTH,PREFIX,SUITE=12,827,1800
N={CASE:210,"warm":0}
MARKERS=[0,70,141]
POLICIES="S"
PIN=HERE.parent/"WP-0090/evidence"
IMPLEMENTATION={"replay":"c6e7b58af714138e0818916efd4f875dd131e1d62bc352a78e248bf08e7e9e30",
                "allocator":"0629a26e063750d4957f68aecd2bf58f0755668abc3ea0ccc6162cf2d6b45553"}
NATIVE=ROOT/"research/astra/sources/hf-modeling_deepseekv2.py.txt"
BASE=ROOT/"research/astra/sources/hf-_sparse_base_impl.py.txt"
MODEL_HASH="24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2"
BASE_HASH="86da9c5638704bb9338575040568a97b3e10820bbeb426f51c07e866f3423ccd"

# A runs native main projections. B captures just those three modules.
# P and D are the retained and diagnostic modes of the existing router engine.
ARMS=["W","A"]
PAIRS=[]
for j,order in enumerate(REQUEST):
    for kind in ("GR" if j in (0,1,2,7) else "RG"):
        PAIRS.append(dict(test=kind,order=order,first=len(ARMS)))
        ARMS.extend(order if kind=="G" else "AA")
MEASURED=range(2,34)
ARMS.extend("AABB")
DIAGNOSTIC=range(35,38)
SLOTS=len(ARMS)
SCHEDULE=[["warm","W"]]+[[CASE,"D" if i in DIAGNOSTIC else "P"] for i in range(1,SLOTS)]
GROUPS={"S":list(range(SLOTS))}
OWNER={i:"S" for i in range(SLOTS)}
require(SLOTS==38 and [i for i in MEASURED if ARMS[i]=="B"]==[3,6,10,17,21,24,28,31],"schedule")


def lifecycle(slot):
    # Router lifetime. The observed main comparison never re-acquires the router.
    require(0<slot<SLOTS,"router slot")
    first=35 if slot>=35 else 1
    return first,(slot-first)*N[CASE],slot in (34,37)


def main_life(slot):
    if ARMS[slot]!="B":
        return None,0,False
    first=36 if slot in DIAGNOSTIC else slot
    return first,(slot-first)*N[CASE],slot!=36


def coords(step):
    # Each prompt page has one marker and 273 image tokens.
    require(0<=step<N[CASE],"position step")
    page=sum(step>=start for start in MARKERS)
    return [274+step-MARKERS[page-1],page]


def prior_digest():
    data=read(PIN/"trace-1.json")["projection"]["digests"]
    require(sha(encode(data))=="ed6d32b82a9ea64092e22a6da8e278325784965f261270971c8f730f237deba3",
            "router diagnostic pin")
    return data


def sources():
    require(sha(NATIVE.read_bytes())==MODEL_HASH and sha(BASE.read_bytes())==BASE_HASH,"decoder pin")
    for name,h in IMPLEMENTATION.items():
        require(sha((ENGINE/(name+".py")).read_bytes())==h,"router engine drift")
    return dict(previous.sources(),decoder=MODEL_HASH,base=BASE_HASH,engine=IMPLEMENTATION,
                router=sha(encode(prior_digest())),arms=ARMS)


def reference():
    sources()
    row=previous.reference()
    require([i for i,x in enumerate(row["token_ids"]) if x==scale.PAGE]==MARKERS and
            len(prompt(CASE))==PREFIX and row["count"]==N[CASE],"anchor input")
    return row


def verify_output(row,slot,inputs,ref):
    previous.verify_output(row,0 if slot==0 else 1,inputs,ref)


def check_main(y,slot,edges,ids):
    bank,before,finish=main_life(slot)
    diag=slot in DIAGNOSTIC
    graph=bank is not None
    n=len(ids)
    number=DEPTH*n
    require(y["arm"]==ARMS[slot] and y["bank"]==bank and y["incoming"]==before
            and y["counts"]==([n+before]*DEPTH if graph else [])
            and y["remaining"]==(DEPTH if graph and not finish else 0)
            and y["restored"] and y["calls"]==(number if graph or diag else 0),"main binding")
    require((type(y["side"]) is int and y["side"]>0 and len(y["pools"])==DEPTH and
             len(set(y["pools"]))==DEPTH and min(y["pools"])>0) if graph else
             (y["side"] is None and y["pools"]==[]),"main stream and pools")
    spans=y["capture"]
    require(len(spans)==(DEPTH if bank==slot else 0) and
            all(edges[0][0]<a<b<edges[1][0] for a,b in spans) and
            all(x[1]<z[0] for x,z in zip(spans,spans[1:])),"main capture")
    reset=y["disposal"]
    require((len(reset)==2 and edges[-1][0]<reset[0]<reset[1]) if finish else reset==[],
            "main disposal")
    require(y["compared"]==(number if diag and graph else 0) and
            y["rechecked"]==((n-int(slot==bank))*DEPTH if diag and graph else 0),
            "main byte counts")
    require(y["checked"]==(number if diag else 0) and
            y["coordinates"]==([coords(j) for j in range(n)] if diag else []),
            "page position sequence")
    digests=y["digests"]
    require(len(digests)==(DEPTH if diag else 0) and
            all(len(x)==64 and set(x)<=set("0123456789abcdef") for x in digests),
            "main diagnostic digest")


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
                (hashes==prior_digest()),"projection digest")
    else:
        require(g["digests"]==[],"unexpected diagnostic")
    check_main(t["attention"],slot,e,ids)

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
