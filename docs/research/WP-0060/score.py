"""Fixed-work endpoints using half-open integer ticks and the actual 8-pair assignment law."""
from collections import defaultdict,Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

STATES=("running","ready","blocked","unknown")
STATE={"in":"running","wait":"blocked","ready":"ready","out_ready":"ready","other":"unknown"}

def stable_segments(events):
    stamps=defaultdict(set)
    for q,kind in events:
        stamps[int(q)].add(STATE[kind])
    ordered=[(q,next(iter(v)) if len(v)==1 else "unknown") for q,v in sorted(stamps.items())]
    # Treat a wait without its release event as unidentified until the next transition.
    seg=[]
    for (q,state),(end,nxt) in zip(ordered,ordered[1:]):
        if state=="blocked" and nxt!="ready":state="unknown"
        if seg and seg[-1][1]==q and seg[-1][2]==state:seg[-1]=(seg[-1][0],end,state)
        else:seg.append((q,end,state))
    return seg

def phase(events,window,offset):
    start,end=window;v,w=offset
    if start>end or v>w:raise ValueError("invalid bracket")
    dur=Counter({s:0 for s in STATES})
    long_waits=[]
    for a,b,state in stable_segments(events):
        lo=max(a+w,start);hi=min(b+v,end)
        if hi>lo:
            dur[state]+=hi-lo
            if state=="blocked":
                long_waits.append(dict(start=lo,end=hi,guaranteed_ticks=hi-lo,
                    phase_boundary_censored=(a+v<start or b+w>end)))
    dur["unknown"]+=(end-start)-sum(dur.values())
    assert min(dur.values())>=0 and sum(dur.values())==end-start
    return dict(window=[start,end],ticks=dict(dur),elapsed=end-start,blocked=[dur["blocked"],dur["blocked"]+dur["unknown"]],waits=long_waits)

def read_run(worker,trace):
    marks={index:q for index,q in trace["markers"]}
    assert sorted(marks)==[0,1,2,3] and len(trace["markers"])==4
    clock=[max(a-marks[i] for i,a,b in worker["markers"]),min(b-marks[i] for i,a,b in worker["markers"])]
    if clock[0]>clock[1]:raise ValueError("contradictory marker brackets")
    data={p["name"]:phase(trace["events"],[p["start"],p["end"]],clock) for p in worker["phases"]}
    data["full"]=phase(trace["events"],[worker["phases"][0]["start"],worker["phases"][-1]["end"]],clock)
    for p in data.values():
        waits=[w for w in p["waits"] if w["guaranteed_ticks"]*1000>=10*worker["freq"]]
        p["waits_ge_10ms"]=dict(n=len(waits),guaranteed_ticks=sum(w["guaranteed_ticks"] for w in waits),boundary_censored=sum(w["phase_boundary_censored"] for w in waits))
    return dict(clock=clock,freq=worker["freq"],phases=data,
                blocked=[sum(data[k]["blocked"][i] for k in ("compute1","compute2")) for i in range(2)],
                elapsed=[data["full"]["elapsed"]]*2)

def test(pairs):
    """Input is chronological (actual orientation, period-1 bounds, period-2 bounds)."""
    if len(pairs)!=8 or sum(p[0] for p in pairs)!=0:raise ValueError("Incomplete or invalid assignment")
    patterns=[tuple(1 if i in s else -1 for i in range(8)) for s in combinations(range(8),4)]
    low=[];high=[];actual=[];contrasts=[]
    for sign,(a,b),(c,d) in pairs:
        if (sign not in (-1,1)) or a>b or c>d:raise ValueError("invalid pair")
        x,y=c-b,d-a
        worst,best=(x,y) if sign==1 else (y,x)
        low.append(worst);high.append(best);actual.append(sign);contrasts.append([sign*worst,sign*best])
    limit=sum(t*v for t,v in zip(actual,low))
    count=sum(sum(t*v for t,v in zip(hyp,low))>=limit for hyp in patterns)
    return contrasts, Fraction(limit,8),Fraction(sum(t*v for t,v in zip(actual,high)),8),count

def checks():
    assert phase([[0,"in"],[3,"wait"],[7,"ready"],[9,"in"],[10,"other"]],(0,10),(0,0))["ticks"]==dict(running=4,ready=2,blocked=4,unknown=0)
    assert phase([[0,"in"],[3,"wait"],[9,"in"],[10,"other"]],(0,10),(0,0))["blocked"]==[0,6]
    assert phase([[0,"in"],[3,"wait"],[3,"in"],[9,"ready"],[10,"in"]],(0,10),(0,0))["ticks"]["unknown"]==6
    assert phase([[0,"in"],[5,"wait"],[10,"ready"]],(2,9),(-1,1))["ticks"]==dict(running=2,ready=0,blocked=3,unknown=2)
    signs=[1]*4+[-1]*4
    assert test([(s,(0,0),(0,0)) for s in signs])[3]==70
    assert test([(s,(0,0),(2*s,2*s)) for s in signs])[3]==1
if __name__=="__main__":
    checks()
    print("Six accounting and inference controls passed.")
