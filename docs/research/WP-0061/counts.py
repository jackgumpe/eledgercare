"""Exact counts of retained base samples, with integer half-open clock windows."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import gzip
import json

CLASSES=("C","H","K")
HERE=Path(__file__).resolve().parent


def location(e,ranges,expanded=False):
    mode,identity,rva=e["mode"],e["identity"],e["rva"]
    if identity=="kernel_image" and mode=="kernel":
        return {"K"}
    if mode=="user" and identity=="exact" and rva is not None:
        extents=ranges["leaf"]+(ranges["helper"] if expanded else [])
        is_crc=e["module"]=="ntdll" and any(a<=rva<b for a,b in extents)
        return {"C"} if is_crc else {"H"}
    if mode=="user":
        return {"C","H"}
    return set(CLASSES)


def period(run,ranges,expanded=False):
    tm=dict(run["trace_marks"])
    marks=run["worker_marks"]
    if set(tm)!=set(range(4)) or len(tm)!=len(marks) or {i for i,_,_ in marks}!=set(tm):
        raise ValueError("missing or duplicate marker")
    v=max(lo-tm[i] for i,lo,hi in marks)
    w=min(hi-tm[i] for i,lo,hi in marks)
    if v>w or [v,w]!=run["expected_map"]:raise ValueError("clock mismatch")
    ev=[(e["q"],location(e,ranges,expanded),e["reason"]) for e in run["events"]]
    if len({e["ordinal"] for e in run["events"]})!=len(ev):raise ValueError("duplicate key")
    phases=[(name,[(a,b)]) for name,a,b in run["phases"]]
    phases.append(("combined",[(a,b) for _,a,b in run["phases"]]))
    groups={}
    for name,windows in phases:
        points={v,w}
        lower=Counter();upper=Counter();counts=Counter();reasons=Counter()
        for q,candidates,reason in ev:
            certain=any(a<=q+v and q+w<b for a,b in windows)
            possible=any(a<=q+w and q+v<b for a,b in windows)
            if certain:
                counts["certain"]+=1
                if len(candidates)==1:lower.update(candidates)
                else:reasons[reason]+=1
            elif possible:counts["edge"]+=1
            else:counts["outside"]+=1
            if possible:upper.update(candidates)
            for a,b in windows:
                points.update(z for z in (a-q-1,a-q,b-q-1,b-q) if v<=z<=w)
        tight={k:[len(ev),0] for k in CLASSES}
        for delta in sorted(points):
            certain=Counter();possible=Counter()
            for q,opts,_ in ev:
                if any(a<=q+delta<b for a,b in windows):
                    possible.update(opts)
                    if len(opts)==1:certain.update(opts)
            for k in CLASSES:
                tight[k][0]=min(tight[k][0],certain[k]);tight[k][1]=max(tight[k][1],possible[k])
        assert sum(counts.values())==len(ev) and sum(lower.values())+sum(reasons.values())==counts["certain"]
        groups[name]=dict(base=len(ev),certain=counts["certain"],edge=counts["edge"],outside=counts["outside"],
                          unresolved=sum(reasons.values()),unknown_reasons=dict(reasons),offset_points=sorted(points),
                          singleton_shares={k:(str(Fraction(lower[k],counts["certain"])) if counts["certain"] else None) for k in CLASSES},
                          unresolved_share=str(Fraction(sum(reasons.values()),counts["certain"])) if counts["certain"] else None,
                          bounds={k:[lower[k],upper[k]] for k in CLASSES},tight=tight)
    return dict(id=run["id"],arm=run["arm"],qualification=run["qualification"],pair=run["pair"],period=run["period"],
                clock=[v,w],groups=groups,complete_prior=run["complete_prior"])


def contrasts(rows,field):
    scored=[r for r in rows if not r["qualification"]]
    out=[]
    for pair in range(1,9):
        members=[r for r in scored if r["pair"]==pair]
        if len(members)!=2:raise ValueError("unavailable pair")
        on=next(r for r in members if r["arm"]=="ON")
        off=next(r for r in members if r["arm"]=="OFF")
        O=on["groups"]["combined"][field];F=off["groups"]["combined"][field]
        out.append(dict(pair=pair,on_first=on["period"]==1,complete_prior=on["complete_prior"] and off["complete_prior"],
                        bounds={k:[O[k][0]-F[k][1],O[k][1]-F[k][0]] for k in CLASSES}))
    groups={}
    for name,members in [("eight",out),("seven",[r for r in out if r["pair"]!=5]),
                         ("ON_first",[r for r in out if r["on_first"]]),("OFF_first",[r for r in out if not r["on_first"]])]:
        groups[name]=dict(n=len(members),mean={k:[str(Fraction(sum(r["bounds"][k][j] for r in members),len(members)))
                                                  for j in (0,1)] for k in CLASSES})
    return dict(pairs=out,groups=groups)


def run():
    ranges=json.loads((HERE.parents[1]/"coordination/WP-0061/ranges.json").read_bytes())
    obs=[json.loads(gzip.decompress(p.read_bytes())) for p in sorted((HERE/"evidence").glob("*.json.gz"))]
    result={}
    for variant,expanded in (("leaf",False),("including_named_wrappers",True)):
        rows=[period(r,ranges,expanded) for r in obs]
        result[variant]=dict(rows=rows,robust=contrasts(rows,"bounds"),common_offset=contrasts(rows,"tight"))
    return result


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
