# Reproduce the complete document comparison

Use CPython 3.12 at the repository root. The [frozen reader](report.py) checks the release, evidence, timing decisions and return. Run both commands first.

```bash
python3 -I -B docs/research/WP-0092/check.py
python3 -I -B docs/research/WP-0092/report.py --brief
```

The following supplemental chair checks use only the standard library. The first two were drafted during acquisition. The last examines observed variation after the run. All use the same records as the frozen reader. They do not extend the timing rule or issue a device call. See also [Neon's independent review](../../agent-reports/eld-math-reviewer/WP-0092/003_2026-12-26_review_eld-math-reviewer.md).

## Recreate paired timings

Assign documents by their one-based position and read the monotonic timestamps, choice by choice. Check the archive and all assembled pages against the earlier stock record. Derive the paired comparisons, control floors, six percent margins and surrounding eager contrasts directly.

```bash
python3 -I -B - <<'PY'
"""Recreate paired decisions from raw clocks and the eight replay positions."""
from pathlib import Path
from statistics import median
import hashlib
import json

e=Path("docs/research/WP-0092/evidence")
c=Path("docs/coordination/WP-0092")
ref=e.parents[1]/"WP-0086/evidence"
def obs(name):
    return json.loads((e/f"{name}.json").read_bytes())
def plan(name):
    return json.loads((c/f"{name}.json").read_bytes())
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
inventory=plan("checks")["files"]
assert inventory=={p.name:digest(p) for p in e.iterdir()}
assert obs("terminal")["valid"]==obs("return")["attempted"]==list(range(545))
assert obs("return")["file_lock_reacquired_and_returned"] and obs("terminal")["released"]
assert (e/"output-0.json").read_bytes()==(ref/"output-0.json").read_bytes()
print(len(inventory),"seals verified")

# All indices here are one-based document IDs, except for filenames and list offsets.
replays=[2,5,9,16,20,23,27,30]
pairs=[]
repeats=[]
for j,p in enumerate(replays):
    block=set(range(1+4*j,5+4*j))
    ahead=j%4 in (0,3)
    a=p-1 if ahead else p+1
    pairs.append((a,p))
    repeats.append(tuple(sorted(block-{a,p},reverse=not ahead)))
spans={}
joined=ref/"document-0.json"
expected=json.loads(joined.read_bytes())
assert [p["source_page"] for p in expected["pages"]]==list(range(1,49))
for j in range(1,35):
    mode="D" if j>32 else "P" if j in replays else "E"
    doc=obs(f"duration-{j-1}")
    assert (e/f"document-{j-1}.json").read_bytes()==joined.read_bytes()
    assert doc["mode"]==mode and doc["sha256"]==digest(joined)
    windows=[]
    stamps=[]
    decode=0
    ids=0
    for w in range(1,17):
        slot=16*(j-1)+w
        out=e/f"output-{slot}.json"
        assert out.read_bytes()==(ref/f"output-{w}.json").read_bytes()
        assert digest(out)==expected["outputs"][w-1]
        assert obs(f"output-{slot}")["parsed"]==expected["pages"][3*(w-1):3*w]
        q=obs(f"time-{slot}")
        trace=obs(f"trace-{slot}")
        assert trace["mode"]==mode and trace["reset"] and trace["restored"]
        assert [x[1] for x in trace["choices"]]==obs(f"output-{slot}")["token_ids"]+[1]
        steps=[a for a,b,z in trace["choices"]]
        assert all(u<v for u,v in zip(steps,steps[1:]))
        ids+=len(steps)-1
        decode+=sum(v-u for u,v in zip(steps,steps[1:]))
        clock=q["phase_ns"]
        stamps.append((clock[0],clock[-1]))
        assert clock[0]<steps[0]<steps[-1]<clock[-1]
        windows.append(clock[-1]-clock[0])
        assert windows[-1]==q["elapsed_ns"]
    between=sum(b[0]-a[1] for a,b in zip(stamps,stamps[1:]))
    tail=doc["end"]-stamps[-1][1]
    elapsed=sum(windows)+between+tail
    assert ids==6105 and doc["begin"]==stamps[0][0] and elapsed==doc["ns"]==doc["end"]-doc["begin"]
    spans[j]=dict(ns=elapsed,decode_ns=decode,dense_ns=windows[1],light_ns=sum(windows)-windows[1],
                  between=between,tail=tail,other=sum(windows)-decode)
    spans[j].update({f"w{i:02}":v for i,v in enumerate(windows,1)})

def stats(v):
    q=[(v[i]+v[i+1])/2 for i in (0,2,4,6)]
    r=[abs(v[i]-v[i+1])/2 for i in (0,2,4,6)]
    m=median(q)
    h=2*max(median(r),median(abs(x-m) for x in q))
    def wins(sign):
        # Seven wins out of four in each order imply at least three per order.
        return sum(sign*x>0 for x in v)>=7 and min(sign*z for z in q)>0 and sign*m>h
    return m,h,int(wins(1))-int(wins(-1))
summary=plan("summary")
def check(key,test):
    def diff(seq):
        return [spans[a][key]-spans[b][key] for a,b in seq]
    d=diff(pairs)
    repeat=diff(repeats)
    m,h,sign=stats(d)
    veto=bool(stats(repeat)[2])
    floor=max((abs(repeat[i])+abs(repeat[i+1]))/2 for i in (0,2,4,6))
    decision=sign if not veto and abs(m)>floor else 0
    pct=median(100*x/spans[a][key] for x,(a,b) in zip(d,pairs,strict=True))
    assert test["veto"]==veto and test["floor"]==floor and test["sign"]==decision
    for name,data in (("R",repeat),("G",d)):
        v=test["results"][name]
        assert (v["m"],v["hurdle"])==stats(data)[:2] and [x["d"] for x in v["pairs"]]==data
    assert test["results"]["G"]["median"]["pct"]==pct
    if key in ("ns","dense_ns"):
        s=[100*x-6*spans[a][key] for x,(a,b) in zip(d,pairs,strict=True)]
        center,margin,qual=stats(s)
        charge=summary["six_pct"][key]
        assert [center,margin,s]==[charge["balanced"],charge["hurdle"],charge["d"]]
        assert (qual==1 and not veto and center>100*floor)==charge["passed"]
    return decision,sum(d)
decisions={k:check(k,v) for k,v in summary["tests"].items()}
wins={k:check(k,v)[0] for k,v in summary["windows"].items()}
net=decisions["ns"][1]
speed=decisions["ns"][0]==decisions["decode_ns"][0]==1 and net>0
assert speed==summary["faster"] and net==summary["net_ns"]
assert summary["preceding"]==[spans[p-1]["ns"]-spans[p]["ns"] for p in replays]
assert summary["following"]==[spans[p+1]["ns"]-spans[p+2]["ns"] for p in replays]
print("Timing decisions and net ns",decisions)
print("Window directions",wins)
for key in ["decode_ns","other","between","tail"]:
    print(key,"net s",sum(spans[a][key]-spans[b][key] for a,b in pairs)/1e9)
print("Preceding E net s",sum(summary["preceding"])/1e9,"post-P eager median s",median(summary["following"])/1e9)
PY
```

## Rebuild graph lifetime and memory

This separate pass sums the recorded byte partitions per stream and pool at each observation. It checks graph identity, layer counts, history rebuilds, lifetime, digest recurrence and the combined decision. A gap is the interval from one request exit snapshot to the next entry snapshot. Individual allocation addresses and driver memory are outside this accounting.

```bash
python3 -I -B - <<'PY'
"""Reconstruct retention, overwrite checks and reservation by stream and pool."""
from pathlib import Path
from collections import Counter
import json
e=Path("docs/research/WP-0092/evidence")
s=json.loads(Path("docs/coordination/WP-0092/summary.json").read_bytes())
def read(k,i,d=e):
    return json.loads((d/f"{k}-{i}.json").read_bytes())
def segment_bytes(snap):
    # Allocated, pending, idle in active segments, idle in wholly inactive segments.
    rows=snap["cells"]
    reserved={(a,b):sum(parts[:4]) for a,b,*parts in rows}
    assert len(reserved)==len(rows) and sum(reserved.values())==snap["reserved"]
    assert sum(row[2] for row in rows)==snap["allocated"]
    assert sum(sum(row[2:4]) for row in rows)==snap["active"]
    return reserved
def level(cells):
    return sum(cells.values()),sum(n for (_,tag),n in cells.items() if tag!=0)

mib=2**20
starts=[16*(p-1)+1 for p in (2,5,9,16,20,23,27,30,33)]
ready={}
held=Counter()
sequences={}
labels=set()
streams=set()
direct=delayed=publications=retries=0
eager=[]
gaps=[]
deviations=[]
source=Counter()
changed=[]
for i in range(1,545):
    j,k=divmod(i-1,16)
    t=read("trace",i)
    n=len(read("output",i)["token_ids"])
    assert [x[2] for x in t["choices"]]==list(range(n+1))
    assert all(l["positions"]==[827]+list(range(832,827+n,32)) and
               l["calls"]==l["block_vectors"]==n for l in t["layers"]) and len(t["layers"])==12
    g=t["projection"]
    m=read("memory",i)
    a,live,done,b=[segment_bytes(m[q]) for q in ("before","live","released","after")]
    retries+=m["after"]["retries"]-m["before"]["retries"]
    if i==1:
        baseline=level(a)
    else:
        gaps.append(level(a)[0]-level(previous)[0])
        if previous!=a:
            changed.append((i,"gap"))
    previous=b
    born=1+16*min(j,32)
    d=level(b)[0]-level(a)[0]
    diag=i>=513
    if born not in starts:
        assert t["mode"]=="E" and g["bank"] is None and not g["pools"]
        assert m["alive"]==m["references"]==g["visits"]==0
        eager.append(d)
        if a!=b:
            changed.append((i,"eager"))
    else:
        assert t["mode"]==("D" if diag else "P") and g["bank"]==born
        finish=i==born+(31 if diag else 15)
        assert len(g["capture"])==12*(i==born) and bool(g["disposal"])==finish
        assert g["remaining"]==12*(not finish) and m["references"]==72
        streams.add(g["side"])
        if i==born:
            assert len(set(g["pools"]))==12 and labels.isdisjoint(g["pools"])
            labels.update(g["pools"])
            ready[born]=(b,g["pools"])
            incoming=0
        else:
            held[t["mode"]]+=1
            first,tags=ready[born]
            assert tags==g["pools"]
            if level(first)!=level(a) or level(a)!=level(b):
                deviations.append((i,level(first),level(a),level(b)))
            if first!=a or first!=b:
                changed.append((i,"retained"))
        assert g["incoming"]==incoming and g["visits"]==12*n
        incoming+=n
        assert g["counts"]==[incoming]*12
        publications+=g["visits"]
        if finish:
            assert incoming==(12210 if diag else 6105)
        if m["alive"]!=72*(not finish):
            deviations.append((i,"objects",m["alive"]))
        if diag:
            assert g["compared"]==12*n and g["rechecked"]==12*(n-(i==513))
            direct+=g["compared"]
            delayed+=g["rechecked"]
            if i<=528:
                sequences[k]=g["digests"]
            assert len(g["digests"])==12 and sequences[k]==g["digests"]
            if k in (1,8):
                pin=read("trace",2 if k==1 else 1,e.parents[1]/"WP-0090/evidence")
                assert g["digests"]==pin["projection"]["digests"]
        else:
            assert g["compared"]==g["rechecked"]==0 and g["digests"]==[]
    for cell in a.keys()|b.keys():
        stream,pool=cell
        amount=b.get(cell,0)-a.get(cell,0)
        if amount:
            kind=("current pools" if pool in g["pools"] else "other pools" if pool else
                  "side" if stream==g["side"] else "other ordinary")
            source[kind]+=amount
    if i in starts:
        print("Acquisition",i,"MiB",d/mib,"tagged",(level(b)[1]-level(a)[1])/mib,
              "current pool sizes",dict(Counter(n/mib for (_,p),n in b.items() if p in g["pools"])))
    if i in (512,544):
        add=level(b)[0]-baseline[0]
        assert sum(source.values())+sum(gaps)==add
        print(i,"baseline, observed increase, prediction (MiB)",baseline[0]/mib,add/mib,
              226 if i==512 else 250,{k:v/mib for k,v in source.items()},"gap MiB",sum(gaps)/mib)
assert len(streams)==1 and len(labels)==108 and len(ready)==9 and len(sequences)==16
assert (publications,direct,delayed)==(732600,146520,146508)
assert held=={"P":120,"D":31} and len(eager)==384 and len(gaps)==543
stable=not (any(eager) or any(gaps) or retries or deviations)
assert (eager,gaps,retries,stable)==tuple(s["memory"][k] for k in ("eager","gaps","retries","stable"))
assert s["combined"]==(stable and s["faster"] and sum(s["preceding"])>0)
print("Direct, delayed, publications",direct,delayed,publications)
print("Eager, gap deltas in bytes",Counter(eager),Counter(gaps),"retries",retries)
print("Exit deviations",deviations,"cell reservation changes outside capture",changed)
print("Stability",stable,"joint decision",s["combined"])
PY
```

## Examine the first pair and late variation

The next calculation is descriptive. It inspects the single losing window, the first dense call and two unusual rounds. The decision above retains every pair. Capture time lies inside decode.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
from statistics import median
import json
s=json.loads(Path("docs/coordination/WP-0092/summary.json").read_bytes())
p=s["pages"]
d=s["documents"]
pairs=s["tests"]["ns"]["results"]["G"]["pairs"]
print("First pair",pairs[0])
eager=[v for v in p if v["case"]=="w01" and v["mode"]=="E"]
for field in ("elapsed_ns","first_choice_ns"):
    print(field,"first eager less median of remaining eager openings in s",
          (eager[0][field]-median(v[field] for v in eager[1:]))/1e9)
for exclude in ({1},{6,7}):
    kept=[v for j,v in enumerate(pairs,1) if j not in exclude]
    print("Omit",sorted(exclude),"descriptive medians in seconds and percent",
          median(t["d"] for t in kept)/1e9,median(t["pct"] for t in kept))
for case,r in s["windows"].items():
    for i,u in enumerate(r["results"]["G"]["pairs"],1):
        if u["d"]<=0:
            print("Non-win",case,i,u)
for i in [417,433]:
    t=p[i]
    print(i,"elapsed, before first choice, decode, tail, capture in ms",
          [t[k]/1e6 for k in ("elapsed_ns","first_choice_ns","decode_ns","tail_ns","setup_ns")])
print("Medians of capture and disposal in ms",
      [median(v[k] for v in d if v["mode"]=="P")/1e6 for k in ("setup_ns","release_ns")])
for j in [22,23,24,25,26,27,28,29]:
    v=d[j-1]
    print("Document",j,v["mode"],"seconds elapsed, decode, CPU time on worker thread",
          v["ns"]/1e9,v["decode_ns"]/1e9,sum(x["thread_cpu_us"] for x in p[16*j-15:16*j+1])/1e6)
print("Decode fraction of net",s["tests"]["decode_ns"]["results"]["G"]["totals"]["d"]/s["net_ns"])
PY
```
