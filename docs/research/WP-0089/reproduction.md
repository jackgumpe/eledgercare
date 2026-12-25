# Arithmetic and step-by-step checks

These two independent calculations use CPython 3.12 standard library functions. They read the archived observations, without importing the candidate or touching a device. Run either block from the repository root. The [primary reader](report.py) is the frozen implementation. Both checks here were written by the chair before seeing complete pair outcomes. [Neon's separate review](../../agent-reports/eld-math-reviewer/WP-0089/003_2026-12-25_review_eld-math-reviewer.md) assesses the primary evidence.

## Reconstruct both timing decisions

Compute the actual order directly from each round index, verify all file seals, compare the output files against stock, sum the 210 intervals per request, and reproduce margins and cost recovery. With four pairs per order, seven wins imply at least three in each order.

```bash
python3 -I -B - <<'PY'
"""Independent arithmetic from immutable observations, no imports from the study."""
import hashlib,json,sys
from pathlib import Path
from statistics import median as mid
base=Path('docs/research/WP-0089/evidence')
ledger=Path('docs/coordination/WP-0089')
def obj(k):return json.loads((base/(k+'.json')).read_bytes())
def plan(k):return json.loads((ledger/(k+'.json')).read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=plan('checks')
assert {f.name:digest(f) for f in base.iterdir()}==checks["files"]
print(len(checks["files"]),"seals")
t=plan('summary')
r=obj('local')
assert r['checks']==obj('parity') and len(r['checks'])==3
assert r["checks"]["eager"]==r["checks"]["graph"]==r["checks"]["revisit"]
assert len(r['specs'])==r['captures']==12 and r['saved']==2520
assert r["replays"]==45360
def forward(i):return i%4 in (0,3)
def contrast(a,b,e):
    ds=[i-j for i,j in zip(a,b,strict=True)]
    assert len(ds)==8
    avg=[(u+v)/2 for u,v in zip(ds[::2],ds[1::2])]
    shift=[abs(u-v)/2 for u,v in zip(ds[::2],ds[1::2])]
    m=mid(avg)
    hurdle=2*max(mid(shift),mid(abs(x-m) for x in avg))
    def wins(s):
        return (sum(x*s>0 for x in ds)>=7 and min(s*x for x in avg)>0 and s*m>hurdle)
    assert e['m']==m and e['hurdle']==hurdle and e['advance']==wins(1) and e['slowdown']==wins(-1)
    assert [q['d'] for q in e['pairs']]==ds and e['totals']['d']==sum(ds)
    assert mid(a)==e['median']['A'] and mid(b)==e['median']['B']
    assert abs(e['median']['pct']-mid(100*d/x for d,x in zip(ds,a)))<1e-10
    return (m,hurdle,wins(1),wins(-1),sum(ds),ds)
passes=[]
for z,k in enumerate(['project','append']):
    seq=[]
    for i in range(8):
        p=4*i+2*((z+i)%2)
        pair=r['runs'][p:p+2]
        assert all(x['endpoint']==k and x['visits']==2520 and x['start']<=x['issued']<=x['end'] for x in pair)
        if not forward(i):pair.reverse()
        assert [x['mode'] for x in pair]==['E','G']
        seq.append([o['end']-o['start'] for o in pair])
    v=contrast(*zip(*seq),t['local']['results'][k])
    print(k,v[:4])
    passes.append(v[2])
assert t['local']['advance']==all(passes)
count=36 if all(passes) else 2
assert obj('terminal')['valid']==obj('return')['attempted']==list(range(count))
assert obj('terminal')['not_started']==list(range(count,36))
assert obj('reset')['per_layer']==[210*(27 if count==36 else 18)]*12
assert len(t['pages'])==count
b,e=r['setup']
x,y=obj('reset')['interval']
C=e-b+y-x
assert C==t['overhead_ns']
ref=Path('docs/research/WP-0086/evidence/output-9.json').read_bytes()
dur=[]
for i in range(count):
    f=obj('time-'+str(i))
    dt=f['phase_ns'][-1]-f['phase_ns'][0]
    assert dt==f['elapsed_ns']==t['pages'][i]['elapsed_ns']
    dec=None
    if i:
        assert (base/f'output-{i}.json').read_bytes()==ref
        trace=obj('trace-'+str(i))
        edges=trace['choices']
        assert len(edges)==211 and [e[1] for e in edges]==json.loads(ref)['token_ids']+[1]
        dec=sum(b[0]-a[0] for a,b in zip(edges,edges[1:]))
        assert dec==t['pages'][i]['decode_ns']
    dur.append([dt,dec])
print('outputs',count-1,'charge',C)
if count==2:
    assert not t['passed'] and not t['contrasts']
    sys.exit()
assert obj('live-D')==obj('live-V') and obj('live-D')['tensors']==r['checks']['graph']
success=[]
for key,col,cost in [('elapsed_ns',0,0),('decode_ns',1,0),('charged_ns',0,C)]:
    results=t['contrasts'][key]
    for z,k in enumerate(['R','G']):
        tests=[]
        for i in range(8):
            p=4+4*i+2*((z+i)%2)
            a,b=(p,p+1) if forward(i) else (p+1,p)
            assert obj(f'trace-{a}')['mode']=='E' and obj(f'trace-{b}')['mode']==('E' if z==0 else 'G')
            tests.append([dur[a][col],dur[b][col]+z*cost])
        v=contrast(*zip(*tests),results['results'][k])
        if z==0:
            veto=v[2] or v[3]
            ds=list(map(abs,v[5]))
            floor=max((i+j)/2 for i,j in zip(ds[::2],ds[1::2]))
        else:
            m,h,win,lose,total,_=v
            clear=abs(m)>floor and not veto
            assert results['repeat']==floor and results['veto']==veto
            assert results['decision']==('faster' if clear and win else 'slower' if clear and lose else 'unresolved')
            if key=='elapsed_ns':assert total-C==t['recovery_ns']
            success.append(clear and win)
            print(key,m,h,floor,veto,results['decision'])
assert t["passed"]==(all(success[:2]) and t["recovery_ns"]>0)
print("net",t["recovery_ns"],"passed",t["passed"])
PY
```

## Describe the position of the gain

The following breakdown did not enter the primary decision. Use the choice interval beginning at each indicated offset. The marker at 141 is the point where the [previous study](../WP-0088/findings.md#a-shift-at-the-last-page-marker) saw stream readiness change. Calculate a mean duration difference over positions separately in each pair, then take the median of eight such means. The last two groups partition the same positions a second way. Do not add them to the first three. R compares two eager requests. G compares eager with graph replay.

```bash
python3 -I -B - <<'PY'
"""Descriptive checks only. Use after verifying the primary evidence."""
import json
from pathlib import Path
from statistics import median
root=Path(__file__).resolve().parent
if not (root/"evidence").is_dir():
    root=Path("docs/research/WP-0089")
def read(f):
    return json.loads(f.read_bytes())
def get(tag,slot):
    return read(root/f"evidence/{tag}-{slot}.json")
items=read(root.parent.parent/"coordination/WP-0089/release.json")["pairs"]
def request(slot):
    t=get("trace",slot)
    choices=t["choices"]
    assert [i for i,(_,tok,_) in enumerate(choices) if tok==128827]==[0,70,141]
    assert len(choices)==211 and choices[-1][1:]==[1,210]
    positions=[827]+list(range(832,1025,32))
    assert all(layer["positions"]==positions for layer in t["layers"])
    spans=[b[0]-a[0] for a,b in zip(choices,choices[1:])]
    assert min(spans)>0 and sum(spans)==choices[-1][0]-choices[0][0]
    return spans
def sample(p):
    a=p["first"]+int(p["order"]=="BA")
    b=2*p["first"]+1-a
    x,y=get("time",a),get("time",b)
    left,right=request(a),request(b)
    d=[i-j for i,j in zip(left,right,strict=True)]
    assert sum(left)<x["elapsed_ns"] and sum(right)<y["elapsed_ns"]
    return d,1000*(sum(x["thread_user_system_us"])-sum(y["thread_user_system_us"])),x["elapsed_ns"]-y["elapsed_ns"]-sum(d)
def group(seq):
    deltas,cpu,other=zip(*seq)
    assert len(deltas)==8
    out=dict()
    for k,positions in (("0-69",range(70)),("70-140",range(70,141)),("141-209",range(141,210)),
                        ("rebuild",[i for i in range(210) if i==0 or (i+827)%32==0]),
                        ("reuse",[i for i in range(1,210) if (i+827)%32])):
        savings=[sum(d[i] for i in positions)/len(positions) for d in deltas]
        out[k]=dict(n=len(positions),wins=sum(d>0 for d in savings),
                    ms=median(savings)/1e6)
    return dict(steps=out,positions=sum(median(v)>0 for v in zip(*deltas)),
                thread_cpu_ms=median(cpu)/1e6,outside_decode_ms=median(other)/1e6)
if __name__=="__main__":
    result={k:group([sample(p) for p in items if p["test"]==k]) for k in ("R","G")}
    print(json.dumps(result,indent=2))
PY
```

The code reports a position as favorable when the median paired duration difference at that position is positive. The same eight pairs supply every position. CPU time is the sum of user and system time for the calling worker thread. Neither thread time nor elapsed time alone measures GPU utilization.
