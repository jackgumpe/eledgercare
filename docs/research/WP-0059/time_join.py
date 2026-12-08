"""Rebuild all gaps from the public projection; emit keyed strata from the rebuilt rows."""
import argparse
import bisect
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from intervals import Partition, core, terminal, innermost, intervals, scheduler, joins

PIN="df811ddc5e6a9a5f0f307645afb72b362ca09c87ff9e00723e3e6468078ccd28"
TARGETS=("wp55/mlp","wp55/router_qk")
DELTAS={"primary":(-10646,104154),"scalar":(-10646,5256)}


def compact(x):
    return json.dumps(x,ensure_ascii=True,separators=(",",":"))


def write_rows(path,rows):
    data="".join(compact(x)+"\n" for x in rows).encode()
    path.write_bytes(gzip.compress(data,mtime=0))


def load(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def bounds(t):
    ranges={s["name"][5:]:s for s in t["scopes"] if s["name"].startswith("wp58/") and (s["pid"],s["tid"])==(t["pid"],t["tid"])}
    ls=[];hs=[]
    for key,(a,b,c,d) in t["markers"].items():
        q=ranges[key]
        ls.append(max(a-q["start"],c-q["end"]))
        hs.append(min(b-q["start"],d-q["end"]))
    assert max(ls)<=min(hs)
    return max(ls),min(hs)


def summed(parts):
    counts=Counter()
    for l,h,k in parts:
        counts[k]+=h-l
    return dict(counts)


def suffix_witness(entries):
    witness=[None]*len(entries)
    best=None
    complete=True
    for i in range(len(entries)-1,-1,-1):
        if entries[i] is None:
            complete=False
        if complete and (best is None or entries[i]<=entries[best]):
            best=i
        witness[i]=best if complete else None
    return witness


def run(trace,out):
    assert hashlib.sha256(trace.read_bytes()).hexdigest()==PIN
    t=load(trace)
    assert (t["pid"],t["tid"],t["etl_lost"])==(9300,20168,0)
    eta=bounds(t)
    native=[s for s in t["scopes"] if s["name"].startswith("wp55/") and (s["pid"],s["tid"])==(t["pid"],t["tid"])]
    all_api=[s for s in t["api"] if (s["pid"],s["tid"])==(t["pid"],t["tid"])]
    bycorr=defaultdict(list)
    for s in t["api"]:
        if s["pid"]==t["pid"]:bycorr[s["corr"]].append(s)
    gpu=sorted(t["gpu"],key=lambda s:(s["start"],s["end"]))
    assert {(g["context"],g["device"],g["stream"]) for g in gpu}=={(1,0,7)}
    assert all(g["end"]<h["start"] for g,h in zip(gpu,gpu[1:]))
    issue=[]
    for g in gpu:
        a,=bycorr[g["corr"]]
        assert a["tid"]==t["tid"] and g["corr"] is not None
        issue.append(a)
    suffix=suffix_witness([a["start"] for a in issue])
    limits=(min(s["start"] for s in t["scopes"]),max(s["end"] for s in t["scopes"]))
    native_part=Partition(intervals(native,limits,lambda s:s["name"])).eroded(eta)
    api_part=Partition(intervals(all_api,limits,lambda s:s["name"])).eroded(eta)
    events=sorted(t["events"],key=lambda r:r[0])
    sch=Partition(scheduler(events,(events[0][0],events[-1][0])))
    samples=[s for s in events if s[1]=="sample"];stamps=[s[0] for s in samples]
    fwd=sorted((s["start"],s["end"]) for s in native if s["name"]=="wp55/model_forward")
    counts=Counter(); keys=set(); detail=[]; envelope=[]; allgaps=[]; agg=defaultdict(lambda:defaultdict(int))
    for i in range(1,len(gpu)):
        g0,g=gpu[i-1:i+1];a=issue[i];f=issue[suffix[i]]["start"];e,s=g0["end"],g["start"]
        covers=[v for v in native if v["start"]<=a["start"] and a["end"]<=v["end"]]
        matches=innermost(covers)
        names={v["name"] for v in matches};tag=next(iter(names)) if len(names)==1 else "outside" if not covers else "ambiguous"
        origin=dict(gap_index=i,pid=t["pid"],tid=t["tid"],context=g["context"],device=g["device"],stream=g["stream"],
                    predecessor_corr=g0["corr"],successor_corr=g["corr"],suffix_witness_corr=gpu[suffix[i]]["corr"],successor_tag=tag,
                    preceding_end_D=e,next_start_D=s,entry_H=a["start"],return_H=a["end"],earliest_later_entry_H=f)
        allgaps.append(origin)
        for cal,delta in DELTAS.items():
            minimum=max(0,min(s-e,f-e-delta[1]));counts[cal]+=minimum
            if tag not in TARGETS:continue
            forward,=[201+j for j,(lo,hi) in enumerate(fwd) if lo<=a["start"]<=a["end"]<=hi]
            cx=core(e,s,f,delta,eta);bx=terminal(cx,a["start"],100000,eta)
            row=dict(**origin,forward=forward,calibration=cal,delta_lo=delta[0],delta_hi=delta[1],eta_lo=eta[0],eta_hi=eta[1],
                     minimum_ns=minimum,core_start_Q=cx[0],core_end_Q=cx[1],horizon_ns=100000,terminal_start_Q=bx[0],terminal_end_Q=bx[1])
            key=(i,cal)
            assert key not in keys
            keys.add(key);envelope.append(row)
            for tau in (0,25,100,250):
                window=cx if tau==0 else terminal(cx,a["start"],1000*tau,eta)
                l,h=window; length=h-l
                pieces=joins(window,(sch,native_part,api_part))
                assert sum(hh-ll for ll,hh,_ in pieces)==length
                jparts=[[ll,hh] for ll,hh,(z,n,api) in pieces if z=="running" and n==tag and api=="outside"]
                states=summed(sch.cut(l,h))
                running_native=Counter();running_api=Counter()
                for ll,hh,(z,n,ap) in pieces:
                    if z=="running":
                        running_native[n]+=hh-ll;running_api[ap]+=hh-ll
                assert sum(states.values())==length and sum(running_native.values())==sum(running_api.values())==states.get("running",0)
                hits=samples[bisect.bisect_left(stamps,l):bisect.bisect_left(stamps,h)]
                leaves=[]
                for q,_,frames in hits:
                    module,fn=t["symbols"][frames[0]] if frames else ("unknown",None)
                    leaves.append(dict(qpc_ns=q,module=module,exact=fn,stack_ids=frames))
                joint=sum(b-a for a,b in jparts)
                assert length==0 or cx[0]<=l<h<=cx[1]
                detail.append(dict(key=[i,cal,tau],forward=forward,tag=tag,start=l,end=h,states_ns=states,running_native=running_native,
                                   running_api=running_api,J=jparts,J_ns=joint,samples=leaves))
                acc=agg[(cal,tag,forward,tau)]
                for k,v in dict(windows=int(length>0),ns=length,joint_ns=joint,all_samples=len(leaves),
                                exact_samples=sum(bool(x["exact"]) for x in leaves),**{z+"_ns":states.get(z,0) for z in ("running","waiting","ready","unknown")}).items():
                    acc[k]+=v
    write_rows(out/"all-gaps.jsonl.gz",allgaps);write_rows(out/"target-rows.jsonl.gz",envelope);write_rows(out/"attribution-rows.jsonl.gz",detail)
    summary=dict(activity=len(gpu),gaps=len(allgaps),target_calibration_rows=len(keys),minimum_ns=counts,sensitivity=[
        dict(calibration=c,successor=k,forward=f,horizon_us=h,**v) for (c,k,f,h),v in sorted(agg.items())])
    (out/"time-summary.json").write_bytes((json.dumps(summary,indent=2)+"\n").encode())


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("trace",type=Path);parser.add_argument("out",type=Path)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True);run(args.trace,args.out)
