"""Frozen schedule, parity records, decision rules and input bindings. CPython only."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0087")]
import study as previous
from study import (CASE, N, FILES, SUITE, REQUEST, scale, reference, expected_inputs, render,
                   parse, check_fixtures, check_cutoff, prompt, sources)
sys.path.insert(0,str(HERE))
from audit import ROOT, GIB, require, read

PLAN = ROOT/"docs/coordination/WP-0089"
DEPTH = 12
SIZE = N*DEPTH
PREFIX = 827
# W stock warm, C collect, D eager diagnostic, V replay diagnostic, E eager, G replay.
SCHEDULE = [["warm","W"]]+[[CASE,m] for m in "CDV"]
PAIRS = []
LOCAL = []
for j, order in enumerate(REQUEST):
    for name in ("RG" if j%2==0 else "GR"):
        idx = len(SCHEDULE)
        arms = "EE" if name=="R" else "EG"
        SCHEDULE.extend([[CASE,m] for m in (arms if order=="AB" else arms[::-1])])
        PAIRS.append(dict(test=name, order=order, first=idx))
    for endpoint in (["project","append"] if j%2==0 else ["append","project"]):
        LOCAL.extend([[endpoint,m] for m in ("EG" if order=="AB" else "GE")])
SLOTS = len(SCHEDULE)
require(SLOTS==36 and len(LOCAL)==32, "population")


def verify_output(row, slot, inputs, ref):
    previous.verify_output(row,int(bool(slot)),inputs,ref)


def check_trace(t,slot,ids):
    require(0<slot<SLOTS and slot==t["slot"] and [t["case"],t["mode"]]==SCHEDULE[slot],"slot")
    previous.check_trace(dict(t,slot=1,mode="F"),1,ids)
    m=t["mode"]
    require(t["projection"]==dict(graph=m in "VG", visits=SIZE if m!="E" else 0,
            saved=m in "CDV", restored=True), "projection binding")


def check_bytes(d):
    require(d["visits"]==SIZE and len(d["layers"])==DEPTH,"tensor coverage")
    for i,x in enumerate(d["layers"]):
        require(x["layer"]==i and x["matched"] is True and len(x["sha256"])==6 and
                all(len(h)==64 and int(h,16)>=0 for h in x["sha256"]),"byte comparison")


def local_result(r):
    require(len(r["specs"])==DEPTH and r["captures"]==DEPTH and
            r["warm_passes"]==3 and r["saved"]==SIZE, "capture totals")
    for spec in r["specs"]:
        require(len(spec)==3 and spec[1]==spec[2] and all(len(v)==4 and len(v[0])==len(v[3])==3 and
                v[0][:2]==[1,1] and v[0][-1]>0 and v[2]=="cuda:0" for v in spec),
                "projection inputs")
    checks = r["checks"]
    for name in ("eager","graph","revisit"):
        check_bytes(checks[name])
        require(checks[name]==checks["eager"],"different tensor digest")
    require(r["replays"]==SIZE*18 and r["peak"]<=12*GIB, "replay total or memory")
    a,b=r["setup"]
    require(0<a<b<r["parity_end"], "setup interval")
    require([[x["endpoint"],x["mode"]] for x in r["runs"]]==LOCAL, "local schedule")
    last=r["parity_end"]
    verdict={}
    for x in r["runs"]:
        require(last<x["start"]<=x["issued"]<=x["end"] and x["end"]>x["start"]
                and x["visits"]==SIZE,"completion")
        last=x["end"]
    for key in ("project","append"):
        rows=[x for x in r["runs"] if x["endpoint"]==key]
        verdict[key]=scale.decide(REQUEST,[x["end"]-x["start"] for x in rows])
    return dict(advance=all(x["advance"] for x in verdict.values()), results=verdict,
                setup_ns=b-a)


def full_decision(rows,key,charge=0):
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
                times.append(row[key]+(charge if row["mode"]=="G" else 0))
        results[arm]=scale.decide(REQUEST,times)
    repeat,g=results["R"],results["G"]
    gaps=[abs(p["d"]) for p in repeat["pairs"]]
    floor=max((x+y)/2 for x,y in zip(gaps[::2],gaps[1::2]))
    veto=repeat["advance"] or repeat["slowdown"]
    clear=not veto and abs(g["m"])>floor
    decision="faster" if clear and g["advance"] else "slower" if clear and g["slowdown"] else "unresolved"
    return dict(repeat=floor,veto=veto,setup_and_reset_ns=charge,decision=decision,results=results)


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
