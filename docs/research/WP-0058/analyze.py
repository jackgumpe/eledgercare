"""Reconcile interior worker-activity gaps. The two clock joins are separate."""
import bisect
from collections import Counter, defaultdict
import gzip
import json
import sys
from pathlib import Path


def analyze(t):
    tid, pid = t["tid"], t["pid"]
    gpu = sorted(t["gpu"], key=lambda r:(r["start"],r["end"]))
    api = [r for r in t["api"] if r["pid"]==pid]
    lookup = defaultdict(list)
    for r in api:
        lookup[r["corr"]].append(r)
    def issuer(g):
        rs=lookup.get(g["corr"],[])
        return rs[0] if len(rs)==1 and g["corr"] is not None else None
    scopes = [s for s in t["scopes"] if (s["tid"],s["pid"])==(tid,pid)]
    brackets = {}
    for key, (a,b,c,d) in t["markers"].items():
        row, = [s for s in scopes if s["name"]=="wp58/"+key]
        brackets[key] = [max(a-row["start"],c-row["end"]),min(b-row["start"],d-row["end"])]
    # QPC = host trace time + delta. Common affine slope 1 on this short interval.
    dlo,dhi = max(v[0] for v in brackets.values()),min(v[1] for v in brackets.values())
    assert dlo<=dhi,brackets
    syncs=sorted((r["start"],r["end"]) for r in api if r["name"]=="cudaDeviceSynchronize" and r["tid"]==tid)
    lows,highs=[],[]
    assert len({(g["device"],g["context"]) for g in gpu})==1
    for g in gpu:
        a=issuer(g)
        if a is None or a["tid"]!=tid:
            continue
        lows.append(a["start"]-g["start"])
        i=bisect.bisect_left(syncs,(a["end"],0))
        if i<len(syncs):
            highs.append(syncs[i][1]-g["end"])
    # Device start is after host issue entry. Completion is before return from a subsequent
    # blocking synchronization on the same worker TID and sole device/context.
    lo,hi=max(lows)-500,min(highs)+500
    assert lo<=hi,(lo,hi)
    samples=sorted((e[0],e[2]) for e in t["events"] if e[1]=="sample")
    sample_times=[q for q,_ in samples]
    def stack_stats(start,end):
        piece=samples[bisect.bisect_left(sample_times,start):bisect.bisect_left(sample_times,end)]
        inclusive,leaf=Counter(),Counter()
        for _,frames in piece:
            named=[t["symbols"][i] for i in frames]
            inclusive.update({m+"!"+v for m,v in named if v})
            if named:
                m,v=named[0]
                leaf[m+"!"+(v or "[unresolved]")]+=1
        return {"samples":len(piece),"leaf":leaf.most_common(12),"stack_contains":inclusive.most_common(15)}
    start=min(g["start"] for g in gpu)
    end=max(g["end"] for g in gpu)
    islands=[]
    for g in gpu:
        if not islands or g["start"]>islands[-1][1]:
            islands.append([g["start"],g["end"],[g]])
        else:
            islands[-1][1]=max(islands[-1][1],g["end"])
            if g["start"]==islands[-1][0]:
                islands[-1][2].append(g)
    # Are there ANY later traced activities whose issue might already be pending?
    suffix, earliest, missing = {}, float("inf"), False
    for g in reversed(gpu):
        a=issuer(g)
        if a: earliest=min(earliest,a["start"])
        else: missing=True
        suffix[g["start"]]=(earliest,missing)
    scopes_cache={}
    def attribution(a):
        if a["tid"]!=tid:
            return []
        key=(a["start"],a["end"])
        if key not in scopes_cache:
            scopes_cache[key]=[s["name"] for s in scopes if s["start"]<=key[0] and key[1]<=s["end"]]
        return scopes_cache[key]
    def report(extra):
        lower,upper=lo-extra,hi+extra
        totals=defaultdict(lambda:[0,0]);rot=defaultdict(lambda:[0,0])
        parts=Counter();confirmed=Counter();cs=Counter()
        for left,right in zip(islands,islands[1:]):
            e=left[1];s=right[0];n=s-e
            rows=[issuer(g) for g in right[2]]
            label="ambiguous"
            if len(rows)==1 and rows[0]:
                a=rows[0];names=attribution(a)
                if a["end"]<e+lower:label="issued"
                elif a["start"]>e+upper:label="late"
                if "wp55/rotary2d" in names:
                    r=rot[label];r[0]+=1;r[1]+=n
                if "wp58/staged" in names or "wp58/intentional" in names:
                    cs[("staged" if "wp58/staged" in names else "intentional")+"/"+label]+=1
                # Nominal partition and lower/upper envelope for strictly pre-issue duration.
                h0,h1=a["start"],a["end"]
                clip=lambda x:min(max(x,0),n)
                parts["pre"]+=clip(h0-e);parts["in"]+=clip(h1-e)-clip(h0-e);parts["post"]+=n-clip(h1-e)
                parts["pre_lower"]+=clip(h0-e-upper);parts["pre_upper"]+=clip(h0-e-lower)
            else: parts["unmatched"]+=n
            bucket=totals[label];bucket[0]+=1;bucket[1]+=n
            earliest,missing=suffix[s]
            if not missing and earliest>e+upper:
                confirmed["gaps_with_no_future_traced_issue_at_boundary"]+=1
                confirmed["full_duration_of_these_gaps_ns"]+=n
                confirmed["definitely_before_any_future_issue_ns"]+=min(n,earliest-e-upper)
        return dict(by_successor=totals,rotary_successor=rot,partition_ns=parts,empty_observed_queue=confirmed,
                    control_scope=cs)
    rotary=[(g,issuer(g)) for g in gpu if issuer(g) and "wp55/rotary2d" in attribution(issuer(g))]
    rotspans=sorted((g["start"],g["end"]) for g,_ in rotary)
    def union(spans):
        last=-1;total=0
        for a,b in sorted(spans):
            total+=max(0,b-max(a,last));last=max(last,b)
        return total
    rotary_ranges=[(s["start"],s["end"]) for s in scopes if s["name"]=="wp55/rotary2d"]
    return dict(activity=len(gpu),categories=dict(Counter(g["cat"] for g in gpu)),streams=sorted({g["stream"] for g in gpu}),
                matched=sum(issuer(g) is not None for g in gpu),worker_issued=sum(bool(issuer(g) and issuer(g)["tid"]==tid) for g in gpu),
                nonzero_queued=sum(bool(g["queued"]) for g in gpu),nonzero_submitted=sum(bool(g["submitted"]) for g in gpu),
                api_sync=dict(Counter(a["name"] for a in api if any(k in a["name"] for k in ("Synchronize","Wait","Event")))),
                host_qpc_offset_ns=[dlo,dhi],host_device_offset_ns=[lo,hi],host_qpc_brackets_ns=brackets,
                activities_span_ns=end-start,busy_union_ns=union((g["start"],g["end"]) for g in gpu),
                gaps=len(islands)-1,total_gap_ns=sum(b[0]-a[1] for a,b in zip(islands,islands[1:])),
                nominal=report(0),sensitivity={str(us):report(us*1000)["by_successor"] for us in (5,25,100)},
                rotary=dict(ranges=len(rotary_ranges),host_scope_union_ns=union(rotary_ranges),
                            activities=len(rotary),device_union_ns=union(rotspans),
                            host_issue_union_ns=union((a["start"],a["end"]) for g,a in rotary)),
                wpr_inside_activity_span=stack_stats(start+hi+dhi,end+lo+dlo),lost=t["etl_lost"])


if __name__=="__main__":
    path=Path(sys.argv[1])
    t=json.loads(gzip.decompress((path/"timeline.json.gz").read_bytes()))
    (path/"analysis.json").write_text(json.dumps(analyze(t),indent=2)+"\n",encoding="utf8")
