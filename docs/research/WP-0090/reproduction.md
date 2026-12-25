# Reconstruct the results from the clocks

Run these Bash blocks at the repository root with CPython 3.12. They read only committed files and use the standard library. For the full validation of the protocol, including the warm-up, guards, device and lease, also run `python3 -I -B docs/research/WP-0090/report.py --brief`. Neither path requires the model or a GPU.

## Test the frozen decisions

This second implementation by the chair reconstructs the order from the round index. It reads each choice timestamp, checks complete output files against the two stock references and counts the immediate and delayed comparisons recorded by the worker. It rebuilds the signed margins and the eager repeat threshold for each outcome and checks the sealed summary. Seven wins among eight balanced pairs imply at least three in each order. An unresolved sign includes both a small effect and a noisy estimate.

```bash
python3 -I -B - <<'PY'
"""Recompute from archived raw clocks without importing the experiment."""
from pathlib import Path
import hashlib
import json
from statistics import median

e=Path("docs/research/WP-0090/evidence")
c=Path("docs/coordination/WP-0090")
def obj(k):
    return json.loads((e/(k+".json")).read_bytes())
def plan(k):
    return json.loads((c/(k+".json")).read_bytes())
seal=plan("checks")
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in e.iterdir()}==seal["files"]
summary=plan("summary")
print(len(seal["files"]),"seals")
assert obj("terminal")["valid"]==obj("return")["attempted"]==list(range(36))
assert obj("return")["file_lock_reacquired_and_returned"] and not obj("terminal")["not_started"]
assert obj("trace-1")["projection"]["digests"]==obj("trace-3")["projection"]["digests"]
assert obj("trace-1")["projection"]["digests"]!=obj("trace-2")["projection"]["digests"]
# Rebuild each order directly. R marks the two eager repeats, G the replay comparison.
pairs={"R":[],"G":[]}
graph_slots=set()
for i in range(8):
    for arm,offset in (("R",2*(i%2)),("G",2*(1-i%2))):
        first=4+i*4+offset
        a,b=(first,first+1) if i%4 in (0,3) else (first+1,first)
        pairs[arm].append((a,b))
        if arm=="G":
            graph_slots.add(b)
totals=[0,0,0,0]
times={}
for i in range(1,36):
    short=i in (1,3)
    m=210 if short else 2878
    ref="output-9.json" if short else "output-2.json"
    assert (e/f"output-{i}.json").read_bytes()==(e.parents[1]/"WP-0086/evidence"/ref).read_bytes()
    t=obj(f"trace-{i}")
    q=obj(f"time-{i}")
    p=t["projection"]
    g=i in graph_slots
    assert t["mode"]==("D" if i<=3 else "G" if g else "E")
    totals[0]+=p["compared"]
    totals[1]+=p["rechecked"]
    totals[2]+=p["visits"]
    totals[3]+=len(p["capture"])
    assert p["visits"]==(m*12 if g or i<4 else 0)
    assert len(p["capture"])==(12 if g or i==1 else 0)
    assert p['remaining']==(12 if i<3 else 0)
    assert len(p["disposal"])==(2 if g or i==3 else 0)
    stamps=t["choices"]
    assert [tok for _,tok,_ in stamps]==obj(f"output-{i}")["token_ids"]+[1]
    edges=[stamp for stamp,_,_ in stamps]
    span=[b-a for a,b in zip(edges,edges[1:])]
    assert len(span)==m and min(span)>0
    start,end=q["phase_ns"][0],q["phase_ns"][-1]
    assert end-start==edges[0]-start+sum(span)+end-edges[-1]==q["elapsed_ns"]
    if i<=3:
        continue
    x=dict(elapsed_ns=end-start,decode_ns=sum(span))
    for k,j in zip(("early_ns","middle_ns","late_ns"),(30,1054,2366),strict=True):
        x[k]=sum(span[j:j+512])
        assert [j0-827-j for j0 in t["layers"][0]["positions"] if 827+j<=j0<827+j+512]==list(range(7,512,32))
    assert all(summary["pages"][i][k]==v for k,v in x.items())
    x["change"]=x["early_ns"]-x["late_ns"]
    times[i]=x
    if g:
        assert p["counts"]==[2878]*12 and p["bank"]==i
        assert all(edges[0]<a<b<edges[1] for a,b in p["capture"])
        a,b=p["disposal"]
        assert edges[-1]<a<b<end
        cost=sum(v-u for u,v in p["capture"])+b-a
        assert cost==summary["pages"][i]["setup_ns"]+summary["pages"][i]["disposal_ns"]
print("immediate, retained, total published and setup",totals)
assert totals==[39576,39564,39576+34536*8,108]
results={}
for metric in times[4]:
    signed=metric=="change"
    t=summary["change"] if signed else summary["contrasts"][metric]
    for k in ["R","G"]:
        v=t["results"][k]
        ds=[times[a][metric]-times[b][metric] for a,b in pairs[k]]
        av=[sum(ds[j:j+2])/2 for j in range(0,8,2)]
        gap=[abs(ds[j]-ds[j+1])/2 for j in range(0,8,2)]
        m=median(av)
        h=2*max(median(gap),median(abs(q-m) for q in av))
        assert m==v["m"] and h==v["hurdle"]
        def win(s):
            return s*m>h and min(s*d for d in av)>0 and sum(s*d>0 for d in ds)>=7
        if signed:
            assert ds==v["d"] and (win(1),win(-1))==(v["erosion"],v["growth"])
        else:
            assert ds==[p["d"] for p in v["pairs"]] and sum(ds)==v["totals"]["d"]
            assert (win(1),win(-1))==(v["advance"],v["slowdown"])
            assert v["median"]["pct"]==median(100*d/times[a][metric] for d,(a,b) in zip(ds,pairs[k]))
        if k=="R":
            floor=max(sum(abs(x) for x in ds[j:j+2])/2 for j in range(0,8,2))
            veto=win(1) or win(-1)
    clear=not veto and abs(m)>floor
    d=("erosion" if signed else "faster") if clear and win(1) else (
        ("growth" if signed else "slower") if clear and win(-1) else "unresolved")
    results[metric]=d
    assert floor==t["repeat"] and d==t["decision"]
    if metric=="elapsed_ns":
        net=sum(ds)
    print(metric,d,"balanced",m,"hurdle",h,"repeat",floor,"veto",veto)
assert net==summary["net_ns"]
recovery=net>0 and results["elapsed_ns"]==results["decode_ns"]=="faster"
persistent=results["early_ns"]==results["late_ns"]=="faster"
assert recovery==summary["passed"] and persistent==summary["persistent"]
assert (recovery and persistent)==summary["combined"]
print("net ns",net,"recovery",recovery,"persistent",persistent)
PY
```

## Examine the path through the request

This exploratory calculation uses the recorded pair map. For each pair and page it divides the sum of decode savings by the actual number of steps from one marker to the next or to stop. It counts positions whose median signed saving across pairs is positive. For each treatment pair, the additional exploratory calculation reports the first positive cumulative decode saving and the first step after which it stays positive through stop. This uses decode time alone. Adjacent positions share history and timings. They are not independent observations. The preceding-mode comparison is descriptive because request order also determines when G can precede E. Peak memory values are in chronological order within mode.

```bash
python3 -I -B - <<'PY'
"""Secondary checks, conditioned on all full requests being eligible."""
from pathlib import Path
from statistics import median
import json
e=Path("docs/research/WP-0090/evidence")
r=json.loads(Path("docs/coordination/WP-0090/release.json").read_bytes())
def raw(k,i):
    return json.loads((e/f"{k}-{i}.json").read_bytes())
def distribution(v):
    return dict(n=len(v),minimum=min(v),median=median(v),maximum=max(v))
def compute(i):
    t=raw("trace",i)
    q=raw("time",i)
    clocks=[j[0] for j in t["choices"]]
    assert len(clocks)==2879 and [j[2] for j in t['choices'] if j[1]==128827]==[0,959,1919]
    g=t['projection']
    setup=sum(b-a for a,b in g["capture"])
    a,b=g["disposal"] or [0,0]
    elapsed=q["elapsed_ns"]
    d=clocks[-1]-clocks[0]
    return dict(mode=t["mode"],elapsed=elapsed,steps=[v-u for u,v in zip(clocks,clocks[1:])],
                first=clocks[1]-clocks[0],decode=d,outside=elapsed-d,setup=setup,
                disposal=b-a,total_cost=setup+b-a,thread=sum(q["thread_user_system_us"])*1000,
                reserve_mib=q["cuda_max_reserved_bytes"]/2**20,
                allocated_mib=q["cuda_max_allocated_bytes"]/2**20)
rows={i:compute(i) for i in range(4,36)}
def pairs(name):
    for p in r["pairs"]:
        if p["test"]==name:
            a,b=p["first"],p["first"]+1
            yield (rows[a],rows[b]) if p["order"]=="AB" else (rows[b],rows[a])
def deltas(name):
    seq=list(pairs(name))
    assert len(seq)==8
    mat=[[x-y for x,y in zip(a["steps"],b["steps"],strict=True)] for a,b in seq]
    groups={}
    for title,l,h in (("first_page",0,959),("second_page",959,1919),("third_page",1919,2878)):
        diffs=[sum(x[l:h])/(h-l)/1e6 for x in mat]
        groups[title]=dict(ms=distribution(diffs),wins=sum(d>0 for d in diffs))
    cols={}
    for key in ["first","decode","elapsed","outside","thread"]:
        diffs=[a[key]-b[key] for a,b in seq]
        cols[key]=dict(total_ms=sum(diffs)/1e6,median_ms=median(diffs)/1e6)
    return dict(pages=groups,positive_offsets=sum(median(x)>0 for x in zip(*mat)),deltas=cols)
def eager_after(prior):
    return distribution([v["elapsed"]/1e9 for i,v in rows.items()
                         if i>4 and v["mode"]=="E" and rows[i-1]["mode"]==prior])
result={k:deltas(k) for k in "RG"}
result["eager_after"]={k:eager_after(k) for k in "EG"}
result["fresh"]={k:distribution([v[k]/1e6 for v in rows.values() if v["mode"]=="G"])
                 for k in ["setup","disposal","total_cost","first"]}
result['ordinary_first_ms']=distribution([a["first"]/1e6 for a,b in pairs("G")])
result["peaks"]={m:{k:[x[k] for x in rows.values() if x["mode"]==m]
                       for k in ("reserve_mib","allocated_mib")} for m in "EG"}
# Exploratory decode recovery, including the first interval. k counts completed steps.
from itertools import accumulate
recovery=[]
for a,b in pairs("G"):
    saved=list(accumulate(u-v for u,v in zip(a["steps"],b["steps"],strict=True)))
    first=next(k for k,v in enumerate(saved,1) if v>0)
    lasting=1+max(k for k,v in enumerate(saved,1) if v<=0)
    assert first<=lasting<=len(saved) and min(saved[lasting-1:])>0
    recovery.append([first,lasting])
result["decode_prefix_first_and_lasting"]=recovery
print(json.dumps(result,indent=2))
PY
```

Both calculations use the same recorded clocks as the [frozen reader](report.py). They can detect arithmetic or grouping errors. They cannot reconstruct intermediate GPU tensors from digests or rule out a measurement error common to all readers. See the [independent review](../../agent-reports/eld-math-reviewer/WP-0090/003_2026-12-25_review_eld-math-reviewer.md) for its scope and disposition.
