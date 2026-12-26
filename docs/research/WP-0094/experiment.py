"""Fixed collection and paired sweeps of the main projections."""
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

PLAN=ROOT/"docs/coordination/WP-0094"
PRIOR=HERE.parent/"WP-0093"
sys.path[:0]=[str(HERE),str(ENGINE),str(PRIOR)]
ATTENTION_SHA="54a07953d699facfd65385d3b338bef4283192cd7c72d7e4879a9ae2464dad2c"
TRACE_SHA="9369a8572c6a60f21615d4c300c77b516704b25c887a78e9db4b1bf04614656c"
WEIGHTS_SHA="cf15a940ba21cf28c278a51ff1b6ea56bb820687c804b1acd2d7cf83b7885bf6"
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

# Two requests. D collects real native outputs with diagnostic router replay.
SIZE=DEPTH*N[CASE]
ARMS=["W","A"]
DIAGNOSTIC=(1,)
SLOTS=2
SCHEDULE=[["warm","W"],[CASE,"D"]]
GROUPS={"S":[0,1]}
OWNER={0:"S",1:"S"}

# The isolated sweep numbers start at zero, independent of the request slots.
SWEEPS=[]
PAIRS=[]
for j,order in enumerate(REQUEST):
    for kind in ("GR" if j in (0,1,2,7) else "RG"):
        PAIRS.append(dict(test=kind,order=order,first=len(SWEEPS)))
        SWEEPS.extend(order if kind=="G" else "AA")
require(len(SWEEPS)==32 and [i for i,a in enumerate(SWEEPS) if a=="B"]==
        [1,4,8,15,19,22,26,29],"sweep order")


def lifecycle(slot):
    require(slot==1,"collection only")
    return 1,0,True


def main_life(slot):
    require(slot==1,"native collection only")
    return None,0,False


def collected_digests():
    trace=PRIOR/"evidence/trace-35.json"
    require(sha(trace.read_bytes())==TRACE_SHA,"collection oracle")
    return read(trace)["attention"]["digests"]


def main_weights():
    data=PRIOR/"evidence/loaded-S.json"
    require(sha(data.read_bytes())==WEIGHTS_SHA,"main weights pin")
    return read(data)["main_weights"]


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
    require(sha((PRIOR/"attention.py").read_bytes())==ATTENTION_SHA,"main projection code")
    return dict(previous.sources(),decoder=MODEL_HASH,base=BASE_HASH,engine=IMPLEMENTATION,
                router=sha(encode(prior_digest())),arms=ARMS,sweeps=SWEEPS,
                attention=ATTENTION_SHA,diagnostic=sha(encode(collected_digests())),
                main_weights=sha(encode(main_weights())))


def reference():
    sources()
    row=previous.reference()
    require([i for i,x in enumerate(row["token_ids"]) if x==scale.PAGE]==MARKERS and
            len(prompt(CASE))==PREFIX and row["count"]==N[CASE],"anchor input")
    return row


def verify_output(row,slot,inputs,ref):
    previous.verify_output(row,0 if slot==0 else 1,inputs,ref)


def check_main(y,slot):
    require(slot==1 and y==dict(arm="A",bank=None,incoming=0,side=None,pools=[],counts=[],
            capture=[],disposal=[],remaining=0,calls=SIZE,restored=True,checked=SIZE,
            coordinates=[coords(j) for j in range(N[CASE])],compared=0,rechecked=0,
            digests=collected_digests()),"native projection, page and history oracle")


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
    check_main(t["attention"],slot)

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
