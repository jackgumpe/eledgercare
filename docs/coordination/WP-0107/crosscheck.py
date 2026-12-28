"""Another pass over clocks and visible word predictions using only the saved records."""
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
E = HERE.parents[1]/"research/WP-0107/evidence"
summary = json.loads((HERE/"summary.json").read_bytes())
read = lambda i:json.loads((E/f"trial-{i}.json").read_bytes())
timing = read(11)["blocks"]
samples = read(10)["predictions"]
for name in ("forced","w09","w02"):
    rows = [r for k,g in samples.items() if k.startswith(name+"-") for r in g]
    assert all(r["actual"]==[r["predicted"]["native"],r["predicted"]["grid"]]
               and r["actual"][0]!=r["actual"][1] for r in rows)
    print(name,len(rows),"coordinates in",len({r["case"] for r in rows}),"distinct rounds")
for label,panel in timing.items():
    rows = panel["times"]
    assert len(rows)==8
    assert all([x for x,t in row]==[x for x,t in rows[i+1][::-1]]
               for i,row in enumerate(rows) if not i%2)
    a = summary["timings"][label]
    assert a["rounds"]==len(panel["tags"])
    for key,outcome in a["decisions"].items():
        x,y = key.split("_vs_")
        diffs = [dict(row)[y]-dict(row)[x] for row in rows]
        spans = []
        for z in (x,y):
            values = [dict(row)[z] for row in rows]
            assert round(median(values)/a["rounds"]/1000,3)==a["median_us"][z]
            spans.append(max(values)-min(values))
        wins = len([i for i in diffs if i>0])
        assert wins==outcome["wins"] and max(spans)==outcome["span_ns"]
        answer = "unresolved"
        if abs(median(diffs))>max(spans):
            if min(diffs)>0:
                answer = "faster"
            if max(diffs)<0:
                answer = "slower"
        assert answer==outcome["outcome"]
    print(label,len(rows),"blocks with",len(rows[0]),"variants")
life = read(9)
peaks = [life["before"]["peak_reserved"]]
for row in life["warm"]+list(life["runs"].values()):
    for key in ("start","after_source","live","end"):
        peaks.append(row[key]["peak_reserved"])
peaks.extend(read(i)["peak"] for i in range(12))
peaks.append(json.loads((E/"warm-verified.json").read_bytes())["peak"])
peaks.append(json.loads((E/"loaded-S.json").read_bytes())["reserved"])
print("Highest reserved across snapshots and slots",max(peaks)/2**20,"MiB")
