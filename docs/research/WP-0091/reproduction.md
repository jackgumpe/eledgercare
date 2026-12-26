# Recompute stream recurrence and pool ownership

From the repository root run `python3 -I -B docs/research/WP-0091/check.py` and `python3 -I -B docs/research/WP-0091/report.py --brief`. The [frozen reader](report.py) verifies the protocol and reconstructs the main result. The two additional chair checks below use CPython 3.12 and the standard library. Neither imports the candidate, accesses a GPU or reads a checkpoint. Both were developed while the study was running. They use the same recorded observations as the primary reader and are separate from [Neon's independent review](../../agent-reports/eld-math-reviewer/WP-0091/003_2026-12-26_review_eld-math-reviewer.md).

## Rebuild outcomes and counters

Assign each process 46 consecutive slots directly from the design. Validate the inventory and stock records, reconstruct per-layer counters and diagnostic digest continuity, reconcile every memory sample and compare the 40-call totals with the frozen summary. Columns in the printed component differences are ordinary bytes, tagged bytes, wholly idle ordinary bytes and wholly idle tagged bytes, in MiB. The two idle values are subsets of the corresponding totals.

```bash
python3 -I -B - <<'PY'
"""Stand-alone reconstruction from recorded cells and output bytes. Standard library only."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import median

root=Path("docs/research/WP-0091/evidence")
coord=Path("docs/coordination/WP-0091")
def read(k):
    return json.loads((root/(k+".json")).read_bytes())
def row(k,i):
    return read(f"{k}-{i}")
def mib(x):
    return x/2**20
def partition(s):
    cells=s["cells"]
    assert len(cells)==len({(a,b) for a,b,*_ in cells})
    for c in cells:
        assert len(c)==7 and min(c)>=0 and c[-1]>0
    out=[[sum(c[i] for c in cells if int(c[1]!=0)==p) for i in range(2,6)] for p in (0,1)]
    assert sum(map(sum,out))==s["reserved"]
    assert sum(z[0]+z[1] for z in out)==s["active"]
    assert sum(z[0] for z in out)==s["allocated"]
    return [sum(out[0]),sum(out[1]),out[0][3],out[1][3]]
def diff(a,b):
    return [mib(u-v) for u,v in zip(a,b,strict=True)]
def show(x):
    return dict(Counter(x))

seal=json.loads((coord/"checks.json").read_bytes())
assert seal["files"]=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}
assert read("terminal")["valid"]==read("return")["attempted"]==list(range(138))
assert read("return")["file_lock_reacquired_and_returned"] and read("terminal")["released"]
print(len(seal["files"]),"verified files")
previous=read("opening")["mono"]
all_digests={}
all_results={}
for worker,policy in enumerate("FSP"):
    start=46*worker
    begin,end=read("begin-"+policy),read("exit-"+policy)
    assert previous<=begin["mono"]<end["mono"] and begin["pid"]==end["pid"]
    assert begin["gpu"]["compute"]==end["gpu"]["compute"]==end["returncode"]==0
    previous=end["mono"]
    seen={}
    captured=set()
    deltas=[]
    memory=[]
    modes="WEE"+policy*40+"EDD"
    immediate=retained=visits=sets=0
    for j,mode in enumerate(modes):
        i=start+j
        time=row("time",i)
        m=row("memory",i)
        before,after=m["before"],m["after"]
        partition(before)
        part=partition(after)
        assert 0<time["cuda_max_reserved_bytes"]<=12*2**30
        assert time["phase_ns"][-1]-time["phase_ns"][0]==time["elapsed_ns"]
        assert before["ns"]<=time["phase_ns"][0]<time["phase_ns"][-1]<=after["ns"]
        assert row("valid",i)["stock_checked"]
        if j==0:
            assert (root/f"output-{i}.json").read_bytes()==(root.parents[1]/"WP-0090/evidence/output-0.json").read_bytes()
            continue
        file="output-2.json" if j==44 else "output-9.json"
        assert (root/f"output-{i}.json").read_bytes()==(root.parents[1]/"WP-0086/evidence"/file).read_bytes()
        trace=row("trace",i)
        assert trace["mode"]==mode and trace["reset"] and trace["restored"]
        n=2878 if j==44 else 210
        assert len(trace["choices"])==n+1
        live,drop=m["live"],m["released"]
        partition(live)
        partition(drop)
        assert before["ns"]<live["ns"]<=drop["ns"]<after["ns"]
        g=trace["projection"]
        assert g["restored"]
        if mode=="E":
            assert g["visits"]==0 and g["side"] is None and not g["capture"]
            continue
        assert g["visits"]==12*n
        acquired=(j==44 if j>=44 else policy!="P" or j==3)
        retire=(j==45 if j>=44 else policy!="P" or j==42)
        assert len(g["capture"])==12*int(acquired)
        assert len(g["disposal"])==2*int(retire) and g["remaining"]==12*int(not retire)
        if retire:
            assert live["ns"]<=g["disposal"][0]<g["disposal"][1]<=drop["ns"]
        assert m["references"]==72
        if acquired:
            bank=g["bank"],g["side"],g["pools"]
            assert bank[0]==i
            captured.update(g["pools"])
            count=0
        assert bank==(g["bank"],g["side"],g["pools"]) and g["incoming"]==count
        count+=n
        assert g["counts"]==[count]*12
        if j>=44:
            assert g["compared"]==12*n and g["rechecked"]==12*(n-int(j==44))
            key=2 if j==44 else 1
            ref=json.loads((root.parents[1]/f"WP-0090/evidence/trace-{key}.json").read_bytes())
            assert g["digests"]==ref["projection"]["digests"]
            assert all_digests.setdefault(j,g["digests"])==g["digests"]
            immediate+=g["compared"]
            retained+=g["rechecked"]
            continue
        visits+=g["visits"]
        sets+=int(acquired)
        new=g["side"] not in seen
        first=seen.setdefault(g["side"],j-2)
        gain=diff(part,partition(before))
        delta=mib(after["reserved"]-before["reserved"])
        assert sum(gain[:2])==delta
        deltas.append((new,delta))
        live_tags={c[1] for c in live["cells"] if c[1]}
        other_tags={c[1] for c in after["cells"] if c[1]}-captured
        memory.append(dict(i=i,j=j-2,side=g["side"],first=first,delta=delta,composition=gain,
            live_tags=len(set(g["pools"])&live_tags),unmapped=len(other_tags),
            before=mib(before["reserved"]),after=mib(after["reserved"]),
            live=mib(live["reserved"]),released=mib(drop["reserved"]),
            refs=m["alive"],peak=mib(time["cuda_max_reserved_bytes"]),
            allocated=mib(after["allocated"]),active=mib(after["active"]),
            elapsed=time["elapsed_ns"]/1e9,peak_allocate=mib(time["cuda_max_allocated_bytes"])))
    assert (visits,sets,immediate,retained)==(100800,1 if policy=="P" else 40,37056,37044)
    eager=[row("memory",start+j) for j in (1,2,43)]
    gaps=[row("memory",start+j+1)["before"]["reserved"]-row("memory",start+j)["after"]["reserved"] for j in range(1,43)]
    eager_delta=[mib(m["after"]["reserved"]-m["before"]["reserved"]) for m in eager]
    retries=sum(row("memory",start+j)["after"]["retries"]-row("memory",start+j)["before"]["retries"] for j in range(1,44))
    survived=sum(row("memory",start+j)["alive"] for j in range(1,46) if j in (42,43,45) or j<=41 and policy!="P")
    controls=not (any(gaps) or any(eager_delta[1:]) or retries or survived)
    print(policy,"handles",len(seen),"new/repeat",show(x for b,x in deltas if b),show(x for b,x in deltas if not b))
    print("ordinary, private and wholly idle subcategories",show(tuple(x["composition"]) for x in memory))
    print("eager MiB",eager_delta,"gaps",show(gaps),"retries",retries,"survivors",survived)
    print("endpoints",memory[0]["before"],memory[-1]["after"],"MiB","median time",median(x["elapsed"] for x in memory))
    print("live matched pools",show(x["live_tags"] for x in memory),"unmatched exit tags",show(x["unmapped"] for x in memory))
    print("alive",show(x["refs"] for x in memory),"allocation",show(x["allocated"] for x in memory))
    all_results[policy]=dict(memory=memory,controls=controls,net=sum(x for b,x in deltas),
                             handles=len(seen),sets=sets)
assert previous<=read("terminal")["mono"]
summary=json.loads((coord/"summary.json").read_bytes())
for k,r in all_results.items():
    stats=summary["stats"][k]
    assert r["net"]==mib(stats["sum_bytes"]) and r["handles"]==stats["handles"]
    assert [x["first"] for x in r["memory"]]==stats["first_occurrences"]
assert all(r["controls"] for r in all_results.values())==summary["controls_clear"]
print("Primary decision",summary["pattern"])
PY
```

## Locate each change

For every main request, group allocated, pending and inactive bytes by the two labels. Take differences on the union of entry and exit keys, using zero for absent keys. Charge a tagged change to the current graphs only if its pool label occurs in the worker's live graph receipt. Group ordinary storage according to whether the label matches the actual capture stream. The final check also tabulates the live, release and exit composition of the ordinary stream and matching graph pools. No amount is assigned from the presumed number of distinct streams.

```bash
python3 -I -B - <<'PY'
"""Classify changes within each stream and pool using recorded segment subtotals."""
from pathlib import Path
from collections import Counter
import json

e=Path("docs/research/WP-0091/evidence")
def record(name,i):
    return json.loads((e/f"{name}-{i}.json").read_bytes())

def bytes_per_cell(snapshot):
    return {(stream,pool):a+b+c+d for stream,pool,a,b,c,d,_ in snapshot["cells"]}

def measure(j):
    streams=set()
    tags=set()
    counts=Counter()
    increases=Counter()
    for i in range(j*46+3,j*46+43):
        g=record("trace",i)["projection"]
        m=record("memory",i)
        a,b=map(bytes_per_cell,[m["before"],m["after"]])
        side=g["side"]
        live_tags=set(g["pools"])
        fresh=side not in streams
        created=bool(g["capture"])
        streams.add(side)
        if created:
            assert live_tags.isdisjoint(tags)
            tags.update(live_tags)
        else:
            assert live_tags<=tags
        part=Counter()
        for k in a.keys()|b.keys():
            stream,pool=k
            delta=b.get(k,0)-a.get(k,0)
            if not delta:
                continue
            if pool in live_tags:
                kind="current pools"
            elif pool:
                kind="other tagged pools"
            else:
                kind="ordinary side" if stream==side else "other ordinary"
            part[kind]+=delta
            increases[kind]+=delta
        assert sum(part.values())==m["after"]["reserved"]-m["before"]["reserved"]
        pool_bytes=tuple(sorted(size for (stream,pool),size in b.items() if pool in live_tags))
        counts[(fresh,created,tuple(sorted(part.items())),pool_bytes)]+=1
    return counts,increases

for j,k in enumerate("FSP"):
    counts,increases=measure(j)
    print(k,{kind:value/2**20 for kind,value in increases.items()},"MiB")
    for (fresh,created,parts,amounts),n in counts.items():
        print(n,"calls, new handle",fresh,"new graphs",created,
              {kind:value/2**20 for kind,value in parts},"MiB, current pool segments",
              dict(Counter(amounts)))
# Describe live allocations and disposal without trying to identify individual blocks.
profiles=Counter()
for i in range(138):
    if i%46 in (0,1,2,43):
        continue
    m=record("memory",i)
    g=record("trace",i)["projection"]
    tags=set(g["pools"])
    for stage in ("live","released","after"):
        cells=m[stage]["cells"]
        side=[tuple(c[2:]) for c in cells if c[:2]==[g["side"],0]]
        pools=[tuple(c[2:]) for c in cells if c[1] in tags]
        assert len(side)==1 and len(pools)==12
        profiles[(stage,side[0],tuple(sorted(set(pools))))]+=1
for profile,n in profiles.items():
    print("calls",n,"stage, ordinary side and per-pool byte partition with segment count",profile)
PY
```

Changes are signed net byte differences per cell. A zero change cannot distinguish inactivity from offsetting allocations and frees. Graph pool tags show recorded origin. The public snapshots cannot determine how the allocator might react to later pressure.
