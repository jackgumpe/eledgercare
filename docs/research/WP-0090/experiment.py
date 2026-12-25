"""Dense first-use schedule, frozen Linux references and offline tests."""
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

PLAN = ROOT/"docs/coordination/WP-0090"
DEPTH, PREFIX, SUITE = 12,827,7200
CASE, SHORT = "w02", "w09"
N = {CASE:2878,SHORT:210,"warm":0}
MARKERS = {CASE:[0,959,1919],SHORT:[0,70,141]}
FILES = {k:scale.FILES[k] for k in ("warm",CASE,SHORT)}
DENSE_FILE = HERE.parent/"WP-0086/evidence/output-2.json"
DENSE_HASH = "a6fd2ec34a2180cda7d1059289bcf18b86fe2ac05cf1495a3bdb46a11e9d42a3"
PRIOR_FILE = HERE.parent/"WP-0089/replay.py"
PRIOR_HASH = "93e3ae51d8720964c1f142acffc2a64b5791e80f47c974121747a7d37064bc3f"
# One unmodified warm-up, one diagnostic graph bank across three requests.
SCHEDULE = [["warm","W"],[SHORT,"D"],[CASE,"D"],[SHORT,"D"]]
PAIRS = []
for j,order in enumerate(REQUEST):
    for name in ("RG" if j%2==0 else "GR"):
        PAIRS.append(dict(test=name,order=order,first=len(SCHEDULE)))
        arms = "EE" if name=="R" else "EG"
        SCHEDULE.extend([[CASE,m] for m in (arms if order=="AB" else arms[::-1])])
SLOTS = len(SCHEDULE)
require(SLOTS==36,"population")
WINDOWS = dict(early_ns=[30,542],middle_ns=[1054,1566],late_ns=[2366,2878])


def expected_inputs():
    old=read(scale.PLAN/"rasters.json")
    return {c:old[c] for c in FILES}


def sources():
    require(sha(DENSE_FILE.read_bytes())==DENSE_HASH and sha(PRIOR_FILE.read_bytes())==PRIOR_HASH,
            "dense source or prior projection drift")
    return dict(previous.sources(),dense=DENSE_HASH,projection=PRIOR_HASH)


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
    if slot==0:
        previous.verify_output(row,0,inputs,ref[SHORT])
        return
    case=SCHEDULE[slot][0]
    validate(row,case,inputs)
    require(encode(row)==encode(ref[case]),"stock projection")


def check_trace(t,slot,ids):
    case,m=SCHEDULE[slot]
    n=N[case]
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
    graph=m!="E"
    capture=slot==1 or m=="G"
    finish=slot==3 or m=="G"
    before={2:N[SHORT],3:N[SHORT]+N[CASE]}.get(slot,0)
    require(g["bank"]==(1 if m=="D" else slot if graph else None) and
            g["incoming"]==before and g["counts"]==([before+n]*DEPTH if graph else [])
            and g["visits"]==(n*DEPTH if graph else 0) and g["restored"] is True and
            g["remaining"]==(DEPTH if slot in (1,2) else 0),"graph counts")
    spans=g["capture"]
    require(len(spans)==(DEPTH if capture else 0) and
            all(e[0][0]<a<b<e[1][0] for a,b in spans) and
            all(x[1]<y[0] for x,y in zip(spans,spans[1:])), "first-use setup")
    reset=g["disposal"]
    require((len(reset)==2 and e[-1][0]<reset[0]<reset[1]) if finish else reset==[],
            "graph disposal")
    require(g["compared"]==(n*DEPTH if m=="D" else 0) and
            g["rechecked"]==((n-int(slot==1))*DEPTH if m=="D" else 0),"diagnostic count")
    hashes=g["digests"]
    require(len(hashes)==(DEPTH if m=="D" else 0) and
            all(len(x)==64 and int(x,16)>=0 for x in hashes),"diagnostic digest")


def full_decision(rows,key):
    require(len(rows)==SLOTS,"request population")
    results={}
    for arm in "RG":
        times=[]
        for p in PAIRS:
            if p["test"]!=arm:
                continue
            for i in (p["first"],p["first"]+1):
                row=rows[i]
                require(row["slot"]==i and row["mode"]==SCHEDULE[i][1],"request order")
                times.append(row[key])
        results[arm]=scale.decide(REQUEST,times)
    repeat,g=results["R"],results["G"]
    gaps=[abs(p["d"]) for p in repeat["pairs"]]
    floor=max((x+y)/2 for x,y in zip(gaps[::2],gaps[1::2]))
    veto=repeat["advance"] or repeat["slowdown"]
    clear=not veto and abs(g["m"])>floor
    decision="faster" if clear and g["advance"] else "slower" if clear and g["slowdown"] else "unresolved"
    return dict(repeat=floor,veto=veto,decision=decision,results=results)


def interaction(tests):
    """A positive signed change means erosion. No percentages for differences of differences."""
    arms={}
    for name in "RG":
        x,y=(tests[key]["results"][name]["pairs"] for key in ("early_ns","late_ns"))
        require([p["order"] for p in x]==[p["order"] for p in y]==list(REQUEST),"order")
        ds=[a["d"]-b["d"] for a,b in zip(x,y,strict=True)]
        blocks=[(u+v)/2 for u,v in zip(ds[::2],ds[1::2])]
        order=[abs(u-v)/2 for u,v in zip(ds[::2],ds[1::2])]
        m=median(blocks)
        hurdle=2*max(median(abs(q-m) for q in blocks),median(order))
        def direction(sign):
            return sum(sign*d>0 for d in ds)>=7 and all(sign*q>0 for q in blocks) and sign*m>hurdle
        arms[name]=dict(d=ds,m=m,hurdle=hurdle,erosion=direction(1),growth=direction(-1))
    u,g=arms["R"],arms["G"]
    h=[abs(d) for d in u["d"]]
    threshold=max((a+b)/2 for a,b in zip(h[::2],h[1::2]))
    clear=not (u["erosion"] or u["growth"]) and abs(g["m"])>threshold
    return dict(results=arms,repeat=threshold,decision="erosion" if clear and g["erosion"] else
                "growth" if clear and g["growth"] else "unresolved")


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
