"""A second pass over gate, up and down regressions, per-stage counts, times and peak snapshots.
Uses only the saved JSON records, with no imports from the trial code or main reader.
"""
from pathlib import Path
from statistics import median
from collections import Counter
import json

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]/"research"
def load(p):
    return json.loads(p.read_bytes())

def trial(k, packet=110):
    return load(R/f"WP-{packet:04d}/evidence/trial-{k}.json")

summary = load(HERE/"summary.json")
audit = trial(10)
prior = trial(10,107)
targets = {}
for label,group in prior["predictions"].items():
    stage=label.split("-")[-1]
    assert stage in ("gate","up","down")
    for r in group:
        for arm in ("down" if stage=="down" else "both","all"):
            key=r["case"],stage,arm
            assert key not in targets
            targets[key]=r
found = {(r["case"],r["stage"],r["arm"]):r for r in audit["witnesses"]}
assert found.keys()==targets.keys() and len(audit["witnesses"])==len(found)==832
assert len(set(tag for tag,_,_ in targets))==257
saved = Counter()
for key,test in targets.items():
    tag,stage,arm=key
    hit = found[key]
    assert hit["coordinate"]==test["coordinate"] and hit["expert"]==test["expert"]
    assert [hit["native"],hit["previous_grid"]]==test["actual"]
    assert hit["native"]!=hit["previous_grid"]
    assert type(hit["candidate"]) is int and 0<=hit["candidate"]<65536
    if hit["native"]!=hit["candidate"]:
        assert audit["cases"][tag]["variants"][arm][1][{"gate":0,"up":1,"down":4}[stage]]>0
    saved[stage+"-"+arm]+=int(hit["native"]==hit["candidate"])
print("Corrected coordinates per projection and schedule",dict(sorted(saved.items())))
frozen=load(HERE/"compiled.json")
copies=trial(6)["result"]
assert not copies["passed"] or all(r["compiled"]["cubin"]==frozen["cubin"]
        and r["compiled"]["ptx"]==frozen["ptx"] for r in copies["arms"])
prev_code = load(HERE.parent/"WP-0109/compiled.json")
assert not copies["passed"] or all(r["compiled"]["cubin"]==prev_code["cubin"]
        and r["compiled"]["ptx"]==prev_code["ptx"] for r in copies["upstream"]["arms"])
old = trial(6,105)["cases"]
assert set(old)==set(audit["cases"])==set(prior["cases"]) and len(old)==2086
names = ("packed","direct","both","down","all")
pairs = rows = matched = 0
diff = Counter()
for tag,rec in audit["cases"].items():
    width = old[tag]["rows"]
    assert rec["reference"]==prior["cases"][tag]["reference"]==old[tag]["reference"]
    rows += width
    pairs += int(width==2)
    for name in names:
        for key in ([name,name+"-split"] if width==2 else [name]):
            digest,counts=rec["variants"][key]
            assert len(counts)==7 and (digest==rec["reference"])==(not any(counts))
            if any(counts):
                diff[key]+=1
            else:
                matched+=1
for j,p in [(0,"gate"),(1,"up"),(4,"down")]:
    expected=[val["grid"][1][j] if j!=4 else val["cross"][prior["cross_fields"].index("D00:D10")]
              for tag,val in prior["cases"].items() if not tag.startswith("forced-")]
    assert sum(expected)==summary["audit"]["totals"]["natural"]["old_"+p+"_bad"]
    assert sum(bool(x) for x in expected)==summary["audit"]["totals"]["natural"]["old_"+p+"_bad_rounds"]
assert rows==3499 and pairs==1413
assert sum(diff.values())+matched==5*(2086+pairs)
print("Audited rows",rows,"pairs",pairs,"exact seven-stage replays",matched,"exceptions",dict(diff))
assert all(arm not in audit["eligible"] for arm in names if diff[arm] or diff[arm+"-split"])
assert set(audit["first"])==set(names)-set(audit["eligible"])
assert len(audit["rejected"])==30
clocks=trial(11)
blocks=clocks["blocks"]
assert bool(blocks)==(set(audit["eligible"])==set(names))
assert set(summary["timings"])==set(blocks)
previous=trial(11,107)["blocks"]
for label,entry in blocks.items():
    assert entry["tags"]==previous[label]["tags"] and entry["sha256"]==previous[label]["sha256"]
    n=len(entry["tags"])
    panel=entry["times"]
    assert len(panel)==10
    order=[[k for k,ns in row] for row in panel]
    assert all(order[i]==order[i+1][::-1] for i in range(0,10,2))
    stats=summary["timings"][label]
    assert stats["rounds"]==n
    values={}
    for arm in order[0]:
        series = [dict(row)[arm] for row in panel]
        assert all(Counter(seq).get(arm)==10//len(order[0]) for seq in zip(*order))
        assert round(median(series)/(1000*n),3)==stats["median_us"][arm]
        values[arm]=series
    for suffix in (["","-split"] if len(order[0])==10 else [""]):
        arms = {a+suffix for a in names}
        groups = [[k for k in visit if k in arms] for visit in order]
        adj = Counter(pair for g in groups for pair in zip(g,g[1:]))
        assert adj=={(a,b):2 for a in arms for b in arms if a!=b}
    effects = [v["packed"]*-1+v["down"]+v["both"]-v["all"] for v in map(dict,panel)]
    assert stats["interaction"]["blocks_ns"]==effects
    assert stats["interaction"]["median_ns"]==median(effects)
    assert stats["interaction"]["min_ns"]==min(effects)
    assert stats["interaction"]["max_ns"]==max(effects)
    assert len(stats["decisions"])==(10 if len(order[0])==5 else 15)
    for title,result in stats["decisions"].items():
        a,c=title.split("_vs_")
        paired=[y-x for x,y in zip(values[a],values[c],strict=True)]
        spread=max(max(values[z])-min(values[z]) for z in (a,c))
        assert spread==result["span_ns"] and median(paired)==result["median_delta_ns"]
        assert result["wins"]==sum(v>0 for v in paired)
        assert result["ratio"]==round(median(values[c])/median(values[a]),5)
        state="unresolved"
        if abs(median(paired))>spread:
            if all(x>0 for x in paired): state="faster"
            if all(x<0 for x in paired): state="slower"
        assert state==result["outcome"]
    print(label,n,"rounds",len(order[0]),"balanced schedules",len(stats["decisions"]),"decisions")
allocation = trial(9)
for k,row in allocation["runs"].items():
    s = summary["memory"][k]
    for metric,key in [("allocated","extra_peak"),("reserved","reserved_peak")]:
        assert row["live"]["peak_"+metric]-row["start"][metric]==s[key]
    assert row["end"]["allocated"]-row["start"]["allocated"]==s["end"]
    assert row["end"]["reserved"]-row["start"]["reserved"]==s["reserved_end"]
peaks = [load(R/"WP-0110/evidence/loaded-S.json")["reserved"],
         load(R/"WP-0110/evidence/warm-verified.json")["peak"],
         allocation["before"]["peak_reserved"]]
for row in allocation["warm"] + list(allocation["runs"].values()):
    for key in ("start","after_source","live","end"):
        peaks.append(row[key]["peak_reserved"])
for i in range(12):
    peaks.append(trial(i)["peak"])
assert max(peaks)<=12*2**30
print("Highest Torch reservation",max(peaks)/2**20,"MiB")
