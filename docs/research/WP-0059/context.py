"""Report which recorded operations enclose a blocked thread and stratify the running subset."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys
from time_join import load, bounds, DELTAS
from operator_join import read_rows
from intervals import Partition, intervals

def add_time(a,b,x,y):
    return max(0,min(b,y)-max(a,x))

def run(t, out):
    envelope=read_rows(out/"target-rows.jsonl.gz")
    windows=read_rows(out/"attribution-rows.jsonl.gz")
    joint=read_rows(out/"operator-rows.jsonl.gz")
    projection=load(out/"operators.json.gz")
    ops=projection["ops"]; byid={op["id"]:op for op in ops}
    inv=read_rows(out/"source-invocations.jsonl.gz")
    where={a["id"]:a["root_candidates"] for a in read_rows(out/"operator-site-map.jsonl.gz")}
    v,w=bounds(t); schedule=json.loads((out/"waits.json").read_bytes())
    # All wait intersections use the original continuous scheduling interval.
    waits=[]
    for wait in schedule["waits"]:
        l,h=wait["out_ns"],wait["end_wait_ns"]
        definite=[r for r in ops if r["start"]+w<=l<h<=r["end"]+v]
        hulls=[r for r in ops if r["start"]+v<h and l<r["end"]+w]
        gpu={}
        for c,(p,q) in DELTAS.items():
            candidates=[r["corr"] for r in t["gpu"] if r["start"]+p+v<h and l<r["end"]+q+w]
            gpu[c]=candidates
        cells=defaultdict(Counter)
        for r in windows:
            dur=add_time(l,h,r["start"],r["end"])
            if dur: cells[(r["key"][1],r["tag"])][r["key"][2]]+=dur
        waits.append(dict(out_ns=l,end_ns=h,covered_operator_ids=[r["id"] for r in definite],
            feasible_operator_ids=[r["id"] for r in hulls],
            full_op_sites=[dict(id=r["id"],name=r["name"],ev=r["ev"],candidates=where.get(r["id"],[])) for r in definite],
            device_possible_corrs=gpu,intersections=[dict(calibration=c,target=k,ns=cnt) for (c,k),cnt in cells.items()]))
    lookup={(r["gap_index"],r["calibration"]):r for r in envelope}
    layers=sorted((s["start"],s["end"]) for s in t["scopes"] if s["name"]=="wp55/decoder_layer")
    forwards=sorted((s["start"],s["end"]) for s in t["scopes"] if s["name"]=="wp55/model_forward")
    info=[]; groups=defaultdict(Counter)
    for x in inv:
        forward,=[201+i for i,(l,h) in enumerate(forwards) if l<=x["start"]<=x["end"]<=h]
        layer,=[i for i,(l,h) in enumerate((s for s in layers if forwards[forward-201][0]<=s[0]<=s[1]<=forwards[forward-201][1])) if l<=x["start"]<=x["end"]<=h]
        info.append(dict(scope=x["scope"],subtype=x["subtype"],forward=forward,decoder_layer_call_ordinal=layer))
    for r,o in zip(windows,joint,strict=True):
        assert r["key"]==o["key"]
        idx,cal,tau=r["key"]; n=lookup[idx,cal];a,b=n["entry_H"],n["return_H"]
        z,=[x for x in inv if x["tag"]==r["tag"] and x["start"]<=a<=b<=x["end"]]
        g=groups[(cal,r["tag"],r["forward"],z["subtype"],tau)]
        g["scheduled_rows"]+=1;g["nonempty"]+=r["end"]>r["start"];g["J_ns"]+=r["J_ns"];g["W_ns"]+=r["end"]-r["start"]
        for prefix,k in (("oplabel","J_opname_ns"),("opid","J_op_id_ns"),("site","J_site_ns"),("root","J_root_id_ns")):
            v=o.get(k,{})
            g[prefix+"_resolved_ns"]+=sum(n for name,n in v.items() if name not in ("unknown","uncertain","outside","ambiguous","unresolved site"))
    return dict(waits=waits,invocation_context=info,strata=[dict(calibration=c,target=k,forward=f,subtype=s,horizon_us=h,**v) for (c,k,f,s,h),v in sorted(groups.items())])

if __name__=="__main__":
    t,d=map(Path,sys.argv[1:])
    (d/"context.json").write_bytes((json.dumps(run(load(t),d),indent=2)+"\n").encode())
