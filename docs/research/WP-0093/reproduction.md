# Rebuild the attention projection result offline

Use CPython 3.12 at the repository root. The [frozen reader](report.py) checks the release, inventory, runtime, memory and paired decision. The following commands use no GPU or model.

```bash
python3 -I -B docs/research/WP-0093/check.py
python3 -I -B docs/research/WP-0093/report.py --brief
```

## Timings without the experiment modules

The supplemental chair calculation below was drafted before acquisition. It reads the raw choice clocks, schedule positions and control labels. It checks each result against the frozen reader and divides measured time into four disjoint parts. Subtracting acquisition and disposal time is descriptive only.

```bash
python3 -I -B - <<'PY'
"""Rebuild every timing contrast from raw clocks and fixed B slot numbers."""
from pathlib import Path
from statistics import median
import json,hashlib
e=Path("docs/research/WP-0093/evidence")
c=Path("docs/coordination/WP-0093")
stock=e.parents[1]/"WP-0086/evidence"
def read(k):
    return json.loads((e/f"{k}.json").read_bytes())
def plan(k):
    return json.loads((c/f"{k}.json").read_bytes())
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
files=plan("checks")["files"]
assert files=={p.name:digest(p) for p in e.iterdir()}
assert read("terminal")["attempted"]==read("return")["valid"]==list(range(38))
assert read("terminal")["released"] and read("return")["file_lock_reacquired_and_returned"]
print(len(files),"records verified")
summary=plan("summary")
B=[3,6,10,17,21,24,28,31]
pairs=[]
repeats=[]
for j,b in enumerate(B):
    ab=j%4 in (0,3)
    a=b-1 if ab else b+1
    pairs.append((a,b))
    repeats.append(tuple(sorted(set(range(4*j+2,4*j+6))-{a,b},reverse=not ab)))
times={}
assert (e/"output-0.json").read_bytes()==(stock/"output-0.json").read_bytes()
for i in range(1,38):
    dest=e/f"output-{i}.json"
    assert dest.read_bytes()==(stock/"output-9.json").read_bytes()
    assert digest(dest)==read(f"valid-{i}")["sha256"]
    out=read(f"output-{i}")
    ids=out["token_ids"]
    assert len(ids)==210 and [p["source_page"] for p in out["parsed"]]==[25,26,27]
    assert len(out["witness"]["prompt_ids"])==827
    assert out["witness"]["layers"]["coords"]==[211]*12
    assert out["witness"]["decode_positions_checked"]==2520 and out["witness"]["decode_positions_ok"]
    t=read(f"trace-{i}")
    a=t["attention"]
    treatment=i in B+[36,37]
    assert a["arm"]==("B" if treatment else "A")
    assert a["restored"] and t["reset"] and t["restored"] and t["binding"]==["B","B"]
    ticks=[r[0] for r in t["choices"]]
    assert [r[1] for r in t["choices"]]==ids+[1]
    assert [r[2] for r in t["choices"]]==list(range(211))
    q=read(f"time-{i}")
    start,*_,end=q["phase_ns"]
    assert end-start==q["elapsed_ns"] and start<ticks[0]<ticks[-1]<end
    intervals=[v-u for u,v in zip(ticks,ticks[1:])]
    assert len(intervals)==210 and min(intervals)>0
    assert len(a["capture"])==12*(i in B+[36]) and bool(a["disposal"])==(i in B+[37])
    assert all(ticks[0]<x<y<ticks[1] for x,y in a["capture"])
    if a["disposal"]:
        x,y=a["disposal"]
        assert ticks[-1]<x<y<end
    setup=sum(y-x for x,y in a["capture"])
    release=(a["disposal"][1]-a["disposal"][0]) if a["disposal"] else 0
    times[i]=dict(elapsed_ns=end-start,decode_ns=sum(intervals),first_step_ns=intervals[0],
                  rest_ns=sum(intervals[1:]),adjusted_ns=end-start-setup-release,
                  before=ticks[0]-start,after=end-ticks[-1],setup=setup,disposal=release)
    assert all(times[i][k]==summary["pages"][i][k] for k in summary["tests"])

def stats(v):
    q=[(v[i]+v[i+1])/2 for i in (0,2,4,6)]
    r=[abs(v[i]-v[i+1])/2 for i in (0,2,4,6)]
    m=median(q)
    h=2*max(median(r),median(abs(x-m) for x in q))
    def wins(sign):
        # Seven wins out of four in each order imply at least three per order.
        return sum(sign*x>0 for x in v)>=7 and min(sign*z for z in q)>0 and sign*m>h
    return m,h,int(wins(1))-int(wins(-1))
def check(key,test):
    def diff(seq):
        return [times[a][key]-times[b][key] for a,b in seq]
    d=diff(pairs)
    repeat=diff(repeats)
    m,h,sign=stats(d)
    veto=bool(stats(repeat)[2])
    floor=max((abs(repeat[i])+abs(repeat[i+1]))/2 for i in (0,2,4,6))
    decision=sign if not veto and abs(m)>floor else 0
    pct=median(100*x/times[a][key] for x,(a,b) in zip(d,pairs,strict=True))
    assert test["veto"]==veto and test["floor"]==floor and test["sign"]==decision
    for name,data in (("R",repeat),("G",d)):
        v=test["results"][name]
        assert (v["m"],v["hurdle"])==stats(data)[:2] and [x["d"] for x in v["pairs"]]==data
    assert test["results"]["G"]["median"]["pct"]==pct
    return decision,sum(d)
decisions={k:check(k,v) for k,v in summary["tests"].items()}
primary=decisions["elapsed_ns"]
speed=primary[0]==decisions["decode_ns"][0]==1 and primary[1]>0
assert primary[1]==summary["net_ns"] and speed==summary["faster"]
def elapsed(i):
    return times[i]["elapsed_ns"]
assert [elapsed(i-1)-elapsed(i) for i in B]==summary["preceding"]
assert [elapsed(i+1)-elapsed(i+2) for i in B]==summary["following"]
print("Directions and totals in ns",decisions)
for name in ("before","first_step_ns","rest_ns","after"):
    ds=[times[a][name]-times[b][name] for a,b in pairs]
    print(name,"median, total in ms",median(ds)/1e6,sum(ds)/1e6)
print("Preceding A total in ms",sum(summary["preceding"])/1e6)
print("First minus second A after B in ms",median(summary["following"])/1e6)
print("Median main setup and disposal in ms",*[median(times[b][k] for b in B)/1e6 for k in ("setup","disposal")])
print("Median combined cost in ms",median(times[b]["setup"]+times[b]["disposal"] for b in B)/1e6)
PY
```

## Projection, position and memory evidence

This separate calculation rebuilds the expected coordinate sequence and per-layer counts. It reconciles the observation boundaries with each pool and stream. The byte comparisons themselves ran in the worker on the diagnostic requests. The archived checks contain their counts and digests. These observations cannot reveal unrecorded changes between snapshots.

```bash
python3 -I -B - <<'PY'
"""Check diagnostic sequences, capture identities and disjoint storage changes."""
from pathlib import Path
from collections import Counter
import json
e=Path("docs/research/WP-0093/evidence")
s=json.loads(Path("docs/coordination/WP-0093/summary.json").read_bytes())
def read(name):
    return json.loads((e/(name+".json")).read_bytes())
def cells(z):
    rows=z["cells"]
    table={(v[0],v[1]):sum(v[2:6]) for v in rows}
    assert len(table)==len(rows) and sum(table.values())==z["reserved"]
    assert sum(v[2] for v in rows)==z["allocated"] and sum(v[2]+v[3] for v in rows)==z["active"]
    return table
def level(table):
    return sum(table.values()),sum(n for (_,p),n in table.items() if p)
def graph(i,main):
    return read(f"trace-{i}")["attention" if main else "projection"]
weights=read("loaded-S")["main_weights"]
assert len(weights)==36 and weights==read("verified-S")["main_weights"]
stock=read("output-1")
ids=stock["token_ids"]
assert [i for i,x in enumerate(ids) if x==128827]==[0,70,141]
assert len(stock["witness"]["prompt_ids"])==827
counts=[0]*4
p=0
for token in stock["witness"]["prompt_ids"][:-4]:
    if token==128827:
        p+=1
    counts[p]+=1
assert counts==[1,274,274,274]
p=0
pos=4
coordinates=[]
for x in ids:
    if x==128827:
        p+=1
        pos=counts[p]
    else:
        pos+=1
    coordinates.append([pos,p])
assert len(coordinates)==210 and coordinates[-1]==[342,3]
router_pin=json.loads((e.parents[1]/"WP-0090/evidence/trace-1.json").read_bytes())["projection"]["digests"]
B=[3,6,10,17,21,24,28,31,36]
pools=set()
sides=set()
totals=Counter()
source=Counter()
drift=[]
gap=[]
transitions=[]
objects=True
retries=0
for i in range(1,38):
    router=graph(i,False)
    main=graph(i,True)
    m=read(f"memory-{i}")
    a,live,done,r_live,r_done,b=[cells(m[k]) for k in
        ("before","main_live","main_released","live","released","after")]
    if i==1:
        base=level(a)[0]
    else:
        gap.append(level(a)[0]-level(previous)[0])
        if a!=previous:
            transitions.append((i,"gap"))
    previous=b
    retries+=m["after"]["retries"]-m["before"]["retries"]
    rb=1 if i<=34 else 35
    mb=i if i in B else 36 if i==37 else None
    for proj,bank,lbl,alive in [(router,rb,"router",r_live),(main,mb,"main",live)]:
        assert proj["bank"]==bank
        if bank is None:
            assert not proj["counts"] and not proj["pools"]
            continue
        sides.add(proj["side"])
        assert proj["counts"]==[(i-bank+1)*210]*12 and proj["incoming"]==(i-bank)*210
        assert proj["pools"]==graph(bank,lbl=="main")["pools"]
        tags=set(proj["pools"])
        assert len(tags)==12 and tags<={p for _,p in alive}
        assert len(proj["capture"])==12*(i==bank)
        if i==bank:
            assert tags.isdisjoint(pools)
            pools.update(tags)
        for k in ("compared","rechecked"):
            totals[lbl,k]+=proj[k]
    if i>=35:
        assert main["coordinates"]==coordinates and main["checked"]==2520
        assert main["digests"]==graph(35,True)["digests"] and len(main["digests"])==12
        assert router["digests"]==router_pin
    objects&=m["references"]==72 and m["alive"]==(0 if i in (34,37) else 72)
    objects&=m["main_refs"]==60*(mb is not None) and m["main_alive"]==60*(i==36)
    if i not in (rb,mb):
        if a!=b:
            transitions.append((i,"reuse"))
        if level(a)!=level(b):
            drift.append(i)
    for key in a.keys()|b.keys():
        stream,pool=key
        change=b.get(key,0)-a.get(key,0)
        if change:
            kind=("main" if pool in main["pools"] else "router" if pool in router["pools"] else
                  "other tagged" if pool else "ordinary side" if stream==router["side"] else "other ordinary")
            source[kind]+=change
    if i in (rb,mb):
        print(i,"increase MiB",(level(b)[0]-level(a)[0])/2**20,
              "tagged",(level(b)[1]-level(a)[1])/2**20)
    if i in (34,37):
        change=level(b)[0]-base
        assert sum(source.values())+sum(gap)==change
        print(i,"cumulative MiB",change/2**20,{k:v/2**20 for k,v in source.items()})
assert len(pools)==132 and len(sides)==1
assert totals=={("router","compared"):7560,("router","rechecked"):7548,
                ("main","compared"):5040,("main","rechecked"):5028}
flat=level(cells(read("memory-36")["after"]))==level(a)==level(b)
stable=flat and objects and not (drift or retries or any(gap))
assert s["memory"]["stable"]==stable
assert s["combined"]==(s["faster"] and stable and sum(s["preceding"])>0)
print("Counter checks",dict(totals))
print("Changes outside acquisition",transitions,"objects",objects,"retries",retries,"stable",stable)
PY
```

## Locate variation after seeing the result

The six printed columns are time before the first choice, the first step, the other 209 steps together, stop to the inference phase boundary, parsing and witness checks, and durable output with final drain. Values in each row sum to the corresponding whole-request saving. The two tail clocks include multiple operations. No single operation can be identified as the cause from these data. Matched step indices within a request are dependent. This post-run calculation keeps every observation.

```bash
python3 -I -B - <<'PY'
"""Descriptive decomposition only. All eight comparisons remain in the decision."""
from pathlib import Path
from statistics import median
import json
e=Path("docs/research/WP-0093/evidence")
def read(key,i):
    return json.loads((e/f"{key}-{i}.json").read_bytes())
def spans(i):
    trace=read("trace",i)
    t=read("time",i)
    edges=[r[0] for r in trace["choices"]]
    start,_,finish,parsed,end=t["phase_ns"]
    step=[v-u for u,v in zip(edges,edges[1:])]
    parts=[edges[0]-start,step[0],sum(step[1:]),finish-edges[-1],parsed-finish,end-parsed]
    assert sum(parts)==t["elapsed_ns"]
    return parts,step
pairs=[(2,3),(7,6),(11,10),(16,17),(20,21),(25,24),(29,28),(30,31)]
rows=[]
for j,(a,b) in enumerate(pairs,1):
    left,x=spans(a)
    right,y=spans(b)
    ds=[(u-v)/1e6 for u,v in zip(left,right)]
    rows.append(ds)
    print(j,"A minus B in ms",*[round(z,4) for z in ds])
    u=[(v-w)/1e6 for v,w in zip(x[1:],y[1:])]
    print("209 later steps, wins, median, min, max",sum(z>0 for z in u),median(u),min(u),max(u))
print("Column totals in ms",[sum(z) for z in zip(*rows)])
for i in (6,7,10,11,20,21):
    parts,step=spans(i)
    print("Slot",i,"tail ms",sum(parts[3:])/1e6,"longest later step, index and ms",
          max((v,k) for k,v in enumerate(step) if k)[1],max(step[1:])/1e6)
print("Observed setup and paired first-step loss, ms")
for a,b in pairs:
    setup=sum(y-x for x,y in read("trace",b)["attention"]["capture"])
    print(b,setup/1e6,(spans(b)[1][0]-spans(a)[1][0])/1e6)
PY
```

## Rehearse the successful control flow without a device

After [Opus's pre-run review](../../agent-reports/eld-owner-probe/WP-0093/002_2026-12-26_review_eld-owner-probe.md) and before acquisition the chair used this isolated script with stand-ins. It checks scope binding, arm selection, slot continuity and weak reference retirement. The stand-ins copy integers. This tests control flow only. Tensor behavior and graph execution require the live evidence above.

```bash
python3 -I -B - <<'PY'
"""Coordinator's isolated stand-ins exercise the binding state machine without Torch."""
import sys
from contextlib import contextmanager
from types import SimpleNamespace as NS, FunctionType, ModuleType
sys.path.insert(0,"docs/research/WP-0093")
import attention as a, experiment as s
from allocator import Labels

class Tensor:
    is_cuda=True
    dtype=0
    device="test"
    def __init__(self,x=0):
        self.x=x
        self.shape=(1,1,1280)
    def is_contiguous(self):return True
    def stride(self):return (1280,1280,1)
    def copy_(self,x):self.x=x.x
    def clone(self):return Tensor(self.x)
    def contiguous(self):return self
    def view(self,t):return self
    def item(self):return self.x
    def cpu(self):return self
    def numpy(self):return self
    def tobytes(self):return self.x.to_bytes(4,"little")
    def data_ptr(self):return id(self)
    def __getitem__(self,key):return self
class Graph:
    counter=0
    def capture_begin(self):
        Graph.counter+=1
        self.index=Graph.counter
        cuda.active=self
        self.ops=[]
    def capture_end(self):cuda.active=None
    def replay(self):
        for x,y in self.ops:y.copy_(x)
    def reset(self):self.ops.clear()
    def pool(self):return (self.index,0)
class Linear:
    bias=None
    training=False
    _forward_hooks={}
    _forward_pre_hooks={}
    def __init__(self):
        self.weight=Tensor()
        self.weight.shape=(1280,1280)
    def __call__(self,x):
        y=x.clone()
        if cuda.active:
            cuda.active.ops.append((x,y))
        return y
main=NS(cuda_stream=0)
side=NS(cuda_stream=1)
@contextmanager
def stream(s):
    cuda.current=s
    try:yield
    finally:cuda.current=main
cuda=NS(stream=stream,current=main,current_stream=lambda:cuda.current,CUDAGraph=Graph,
        active=None,synchronize=lambda:None)
t=NS(nn=NS(Linear=Linear),cuda=cuda,is_autocast_enabled=lambda x:False,
     is_grad_enabled=lambda:False,bfloat16=0,uint8=1,equal=lambda x,y:x.x==y.x)
ds=ModuleType("test_decoder")
code=a.decoder_code()
old=ds._dash_decode_forward=FunctionType(code,{})
layers=[NS(layer_idx=i,head_dim=128,main_rope_mode="page2d",config=NS(num_attention_heads=10,
         num_key_value_heads=10),q_proj=Linear(),k_proj=Linear(),v_proj=Linear()) for i in range(12)]
study=NS(torch=t,ds=ds,stream=main,reusable=side,labels=Labels(main))
study.labels.sample=lambda t:{}
watch=NS(targets={code:"native"},layers=layers)
att=a.Attention(study,layers)
digests=None
for slot in range(1,38):
    with att.bind(slot,watch):
        f=ds._dash_decode_forward
        if s.ARMS[slot]=="B" or slot>=35:
            assert f is not old and watch.targets[f.__code__]=="native"
            env=f.__globals__
            for j in range(210):
                for i,layer in enumerate(layers):
                    v=Tensor(12*j+i)
                    out=env["_main_three"](layer,v)
                    assert [x.x for x in out]==[v.x]*3
                    if slot>=35:
                        cache=Tensor(v.x)
                        cache.shape=(1,10,828+j,128)
                        env["_after_cache"](layer,tuple(map(Tensor,s.coords(j))),*out,cache,cache)
        else:assert f is old
    assert ds._dash_decode_forward is old and not old.__globals__ and watch.targets=={code:"native"}
    assert sum(ref() is not None for ref in att.refs)==(60 if slot==36 else 0)
    assert att.empty()==(slot!=36)
    if slot==35:digests=att.record["digests"]
    if slot>=35:assert digests==att.record["digests"] and att.record["checked"]==2520
    if slot>=36:assert att.record["compared"]==2520 and att.record["rechecked"]==(2508 if slot==36 else 2520)
assert Graph.counter==108 and cuda.current is main
print("37 successful main scopes, 108 test graphs, matching diagnostic sequences and 60-to-0 reference transition")
PY
```
