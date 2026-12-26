# Reproduce the isolated projection comparison

Use CPython 3.12 at the repository root. These checks use the published record and standard library. They require no model installation or GPU. The numerical equality tests ran against tensors inside the supervised worker. The archived digests and counts can verify their linkage and consistency. They cannot regenerate the hidden states.

[Findings](findings.md) · [All measurements](measurements.md) · [Frozen decision](README.md#completion-decides)

## Verify the sealed evidence

The [primary reader](report.py) rebuilds the timings and decision. It checks the full list of files, source references, request witnesses, collection digests, graph lifetimes and return. The [checks](check.py) include a fixture where quicker submission still finishes later.

```bash
python3 -I -B docs/research/WP-0094/check.py
python3 -I -B docs/research/WP-0094/report.py --brief
```

## Reconstruct each pair from raw clock readings

I wrote this separate calculation before the GPU run. It imports no experiment code. It uses fixed sweep indices and verifies the summary after calculating both directions. Seven wins necessarily include at least three in each order when there are four pairs per order.

```bash
python3 -I -B - <<'PY'
"""Reconstruct the fixed pairs using raw nanoseconds only. Run from the repository root."""
from pathlib import Path
from statistics import median
import hashlib,json

root=Path("docs/research/WP-0094")
e=root/"evidence"
c=Path("docs/coordination/WP-0094")
def load(p):return json.loads(p.read_bytes())
def receipt(name):return load(e/(name+".json"))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inventory=load(c/"checks.json")
assert inventory["files"]=={p.name:digest(p) for p in e.iterdir()}
summary=load(c/"summary.json")
assert receipt("terminal")["valid"]==receipt("return")["attempted"]==[0,1]
assert receipt("terminal")["released"] and receipt("return")["file_lock_reacquired_and_returned"]
assert receipt("return")["release_commit"]==inventory["release_revision"]
for i,k in [(0,0),(1,9)]:
    assert (e/f"output-{i}.json").read_bytes()==(root.parent/f"WP-0086/evidence/output-{k}.json").read_bytes()
trace=receipt("trace-1")
prior=load(root.parent/"WP-0093/evidence/trace-35.json")
main=trace["attention"]
assert main==prior["attention"]
assert trace["projection"]["digests"]==prior["projection"]["digests"]
assert main["checked"]==trace["projection"]["compared"]==2520
assert len(trace["choices"])==211 and trace["reset"] and trace["restored"]
assert all(main["coordinates"][j]==[274+j-max(m for m in (0,70,141) if m<=j),
            1+(j>=70)+(j>=141)] for j in range(210))
assert receipt("loaded-S")["main_weights"]==receipt("verified-S")["main_weights"]==load(
    root.parent/"WP-0093/evidence/loaded-S.json")["main_weights"]
local=receipt("sweeps")
parity=receipt("parity")
assert (parity["distinct"],parity["boundary"],parity["rechecked"])==(32808,24,2520)
assert [r["compared"] for r in parity["passes"]]==[2520]*3
assert local["saved"]==2520 and local["hashes"]==local["final"] and len(local["final"])==12
assert all(len(row)==4 for row in local["hashes"])
assert len(local["captures"])==12 and local["side"]==trace["projection"]["side"]
assert len(set(local["pools"]+trace["projection"]["pools"]))==24
assert (local["alive"],local["remaining"])==(60,0)
assert not any(local[k]["retries"] for k in ("before","live","timed","after"))
counts=[0]*12
last=local["setup"][1]
order="ABAA BAAA BAAA AAAB AAAB AABA AABA ABAA".replace(" ","")
for r,want in zip(parity["passes"]+local["runs"],"ABB"+order,strict=True):
    a,b,d=r["clock"]
    assert r["arm"]==want and r["visits"]==2520 and last<a<b<d
    assert r["delta"]==[210*int(want=="B")]*12 and sum(r["delta"])==r["project_calls"]
    counts=[n+m for n,m in zip(counts,r["delta"],strict=True)]
    last=d
assert counts==local["counts"]==[2100]*12 and last<local["disposal"][0]
print("Validated",len(inventory["files"]),"records, stock, collection, lifetimes and visit counts")
for k in ("before","live","timed","after"):
    snap=local[k]
    totals=[sum(row[2:6]) for row in snap["cells"]]
    assert sum(totals)==snap["reserved"]
    private=sum(n for n,row in zip(totals,snap["cells"]) if row[1] in local["pools"])
    print(k,"reserved and main pool MiB",snap["reserved"]/2**20,private/2**20)

pairs=[(0,1),(5,4),(9,8),(14,15),(18,19),(23,22),(27,26),(28,29)]
controls=[(2,3),(7,6),(11,10),(12,13),(16,17),(21,20),(25,24),(30,31)]
assert sorted(i for pair in pairs+controls for i in pair)==list(range(32))
clock=[r["clock"] for r in local["runs"]]
def gaps(times,plan):return [times[a]-times[b] for a,b in plan]
def orient(v):
    q=[(u+w)/2 for u,w in zip(v[::2],v[1::2])]
    r=[abs(u-w)/2 for u,w in zip(v[::2],v[1::2])]
    m=median(q)
    h=2*max(median(abs(x-m) for x in q),median(r))
    def passes(s):
        return sum(s*x>0 for x in v)>=7 and min(s*x for x in q)>0 and s*m>h
    return m,h,int(passes(1))-int(passes(-1))
def metric(name,times):
    d=gaps(times,pairs)
    noise=gaps(times,controls)
    m,h,direction=orient(d)
    floor=max((abs(x)+abs(y))/2 for x,y in zip(noise[::2],noise[1::2]))
    veto=bool(orient(noise)[-1])
    sign=direction if not veto and abs(m)>floor else 0
    percent=median(100*(times[a]-times[b])/times[a] for a,b in pairs)
    result=summary["tests"][name]
    assert (sign,veto,floor)==(result["sign"],result["veto"],result["floor"])
    paired=result["results"]["G"]
    assert (m,h,median(d),percent,sum(d))==(paired["m"],paired["hurdle"],
        paired["median"]["d"],paired["median"]["pct"],paired["totals"]["d"])
    for label,expected in (("G",d),("R",noise)):
        assert [r["d"] for r in result["results"][label]["pairs"]]==expected
    print(name,"wins",sum(x>0 for x in d),"sign",sign,"median ms",median(d)/1e6,"percent",percent)
    print("Balanced, hurdle, repeat floor and total ms",m/1e6,h/1e6,floor/1e6,sum(d)/1e6)
    return d,sign
issue=[b-a for a,b,c in clock]
drain=[c-b for a,b,c in clock]
total=[c-a for a,b,c in clock]
saved_issue,_=metric("issue_ns",issue)
saved_total,sign=metric("total_ns",total)
assert saved_total==[i+d for i,d in zip(saved_issue,gaps(drain,pairs))]
for label,x in (("issue",issue),("drain",drain),("completion",total)):
    print(label,"A and B medians ms",*[median(x[p[j]] for p in pairs)/1e6 for j in (0,1)])
setup,disposal=[local[k][1]-local[k][0] for k in ("setup","disposal")]
preceding=[total[b-1]-total[b] for _,b in pairs]
following=[total[b+1]-total[b+2] for _,b in pairs]
assert preceding==summary["preceding"] and following==summary["following"]
net=sum(saved_total)
cost=setup+disposal
faster=sign==1 and min(net,sum(preceding))>0
assert (summary["net_ns"],summary["cost_ns"],summary["paid_ns"])==(net,cost,net-cost)
assert (summary["faster"],summary["recovered"])==(faster,faster and net>cost)
print("Preceding total and following median ms",sum(preceding)/1e6,median(following)/1e6)
print("Setup, disposal and paid balance ms",setup/1e6,disposal/1e6,(net-cost)/1e6)
print("Local faster",faster,"recovered",faster and net>cost)
PY
```

## Check the scale against earlier experiments

This descriptive calculation follows the run. It locates recorded monitoring intervals, then compares differences observed under distinct conditions. Only part of each supervisor check has known endpoints. The earlier request-scale calculation assumes that all of the isolated gain transfers additively with no changed overlap. It cannot measure that transfer.

```bash
python3 -I -B - <<'PY'
"""Descriptive checks on intervals and relative scale. No observations removed."""
from pathlib import Path
from statistics import median
import json
research=Path("docs/research")
def load(p):return json.loads(p.read_bytes())
e=research/"WP-0094/evidence"
local=load(e/"sweeps.json")
runs=local["runs"]
z=load(Path("docs/coordination/WP-0094/summary.json"))
clock=[r["clock"] for r in runs]
observations=load(e/"observations.json")
for j,s in enumerate(observations):
    indices=[i for i,(a,b,c) in enumerate(clock) if s["mono"]<c and s["observed_ns"]>a]
    if indices:
        print("Post-query window",j,"intersects sweeps",indices,"paths",[runs[i]["arm"] for i in indices])
def reserved(k):
    cells=local[k]["cells"]
    return [sum(sum(row[2:6]) for row in cells if row[1]==0 and row[0]==s) for s in (0,1)]
for k in ("before","live","timed","after"):
    print(k,"untagged reservations in MiB by stream",[v/2**20 for v in reserved(k)])
assert local["live"]["cells"]==local["timed"]["cells"]
assert local["before"]["allocated"]==local["after"]["allocated"]
def saving(name):
    return z["tests"][name]["results"]["G"]["totals"]["d"]
print("Issue share of total saving (%)",100*saving("issue_ns")/saving("total_ns"))
g=z["tests"]["total_ns"]["results"]["G"]
d=g["median"]["d"]
print("Savings range (ms)",*[f(p["d"] for p in g["pairs"])/1e6 for f in (min,max)])
print("Paid aggregate percent",100*z["paid_ns"]/g["totals"]["A"])
print("Median less isolated cost (ms)",(d-z["cost_ns"])/1e6)
print("Smallest preceding A gap (ms)",min(z["preceding"])/1e6)
old=load(Path("docs/coordination/WP-0093/summary.json"))
t=old["tests"]["elapsed_ns"]
pages=old["pages"]
full=t["results"]["G"]["median"]["A"]
cost=median(p["main_setup_ns"]+p["main_disposal_ns"] for p in pages[2:34] if p["arm"]=="B")
print("Whole A (ms), measured first-use cost (ms)",full/1e6,cost/1e6)
print("Hypothetical full transfer (%) before and after first use",100*d/full,100*(d-cost)/full)
print("Earlier repeat floor / isolated saving",t["floor"]/d)
prior=load(research/"WP-0089/evidence/local.json")["runs"]
r=[row for row in prior if row["endpoint"]=="project"]
assert len(r)==16 and all(row["visits"]==2520 for row in r)
def elapsed(row):return row["end"]-row["start"]
def pair(x,y):
    assert {x["mode"],y["mode"]}=={"E","G"}
    return (elapsed(x)-elapsed(y))*(1 if x["mode"]=="E" else -1)
prior_median=median(pair(x,y) for x,y in zip(r[::2],r[1::2]))
print("Prior isolated router saving (ms) and ratio",prior_median/1e6,prior_median/d)
PY
```

## Rehearse collection and retirement

The chair also ran this control-flow fixture with stand-ins before admission. It overwrites the original inputs and outputs immediately after collection. The independent saved copies must survive. This exercise has no GPU timing content. The [CPU checks](../../coordination/WP-0094/cpu-checks.json) include a separate trial of BF16 copies under the pinned Torch installation.

```bash
python3 -I -B - <<'PY'
"""Coordinator's isolated stand-ins exercise the binding state machine without Torch."""
import sys
from contextlib import contextmanager
from types import SimpleNamespace as NS, FunctionType, ModuleType
sys.path.insert(0,"docs/research/WP-0094")
import experiment as s, attention as a, sweeps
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
    def untyped_storage(self):return self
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
att=sweeps.Collection(study,layers)
with att.bind(1,watch):
    f=ds._dash_decode_forward
    assert f is not old and watch.targets[f.__code__]=="native"
    env=f.__globals__
    for j in range(210):
        for i,layer in enumerate(layers):
            v=Tensor(12*j+i)
            out=env["_main_three"](layer,v)
            assert [x.x for x in out]==[v.x]*3
            cache=Tensor(v.x)
            cache.shape=(1,10,828+j,128)
            env["_after_cache"](layer,tuple(map(Tensor,s.coords(j))),*out,cache,cache)
            v.x=9999
            for x in out:x.x=9999
assert len(att.sample)==2520 and all([v.x for v in row]==[i]*4 for i,row in enumerate(att.sample))
assert ds._dash_decode_forward is old and not old.__globals__ and watch.targets=={code:"native"}
assert att.empty() and att.record["checked"]==2520
rows=tuple((layers[j%12],row[0]) for j,row in enumerate(att.sample))
caps=[att.capture(1,i,*rows[i]) for i in range(12)]
parity=att.parity(rows)
assert parity['distinct']==32808 and parity['rechecked']==2520 and parity['boundary']==24
for arm in s.SWEEPS:
    r,held=att.run(rows,arm,False)
    assert not held and r['project_calls']==2520*(arm=="B")
assert Graph.counter==12 and cuda.current is main and att.counts()==[2100]*12
refs=[a.weakref.ref(x) for g in att.graphs for x in (g.graph,g.buf,*g.out)]
assert sum(ref() is not None for ref in refs)==60
att.dispose()
assert sum(ref() is not None for ref in refs)==0 and att.empty()
print("One diagnostic binding with mutated originals, all 2,520 saved rows, 12 stand-in captures, 32,808 distinct storages, 2,100 replays per layer and clean disposal passed")
PY
```

## Try corrupting an in-memory copy

After the series I separately exercised the frozen reader on 248 changes to in-memory copies of the live records. The test covers incomplete sweeps, clocks, routing, counters, overwritten hashes, storage and disposal. No file or device is changed. This checks specific rejection paths and cannot certify every possible failure.

```bash
python3 -I -B - docs/research/WP-0094 <<'PY'
from pathlib import Path
import sys,copy,json
p=Path(sys.argv[1]);sys.path.insert(0,str(p))
import report
e=p/'evidence'
page=report.audit(e)[1]
def load(n):return json.loads((e/(n+'.json')).read_bytes())
parity=load("parity")
local=load("sweeps")
end=load("memory-1")["after"]["ns"]
def validate(d,h):return report.check_local(d,h,page,end)
validate(local,parity)
def try_bad(d,h):
    try:validate(d,h)
    except RuntimeError:return 1
    raise AssertionError("accepted mutation")
count=0
for i in range(32):
    for mode in range(6):
        d=copy.deepcopy(local)
        r=d["runs"][i]
        if mode==0:d["runs"].pop(i)
        elif mode==1:r["arm"]="B" if r["arm"]=="A" else "A"
        elif mode==2:r["clock"][1]=r["clock"][2]
        elif mode==3:r["delta"][i%12]+=1
        elif mode==4:r["visits"]-=1
        elif mode==5:r["project_calls"]+=1
        count+=try_bad(d,parity)
for k in ("boundary","distinct","rechecked"):
    h=dict(parity)
    h[k]-=1
    count+=try_bad(local,h)
for i in range(12):
    for j in range(4):
        d=copy.deepcopy(local)
        d["final"][i][j]="0"*64
        count+=try_bad(d,parity)
for field,value in (("remaining",1),("alive",59),("counts",[210]*12),("pools",page["pools"]),("side",-1)):
    count+=try_bad(dict(local,**{field:value}),parity)
assert count==248
print("Rejected",count,"in-memory mutations of actual records")
PY
```
