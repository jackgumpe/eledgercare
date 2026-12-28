"""A second pass over gate regressions, per-stage counts, times and peak snapshots.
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

def trial(k, packet=108):
    return load(R/f"WP-{packet:04d}/evidence/trial-{k}.json")

summary = load(HERE/"summary.json")
audit = trial(10)
prior = trial(10,107)
witnesses = {r["case"]:r for label,group in prior["predictions"].items() if label.endswith("-gate")
             for r in group}
found = {tag:item["witness"] for tag,item in audit["cases"].items() if "witness" in item}
assert witnesses.keys()==found.keys() and len(found)==139
saved = Counter()
for tag,test in witnesses.items():
    hit = found[tag]
    assert hit["coordinate"]==test["coordinate"] and hit["expert"]==test["expert"]
    assert [hit["native"],hit["previous_grid"]]==test["actual"]
    saved[tag.partition("-")[0]]+=int(hit["native"]==hit["gate"])
print("Corrected witness counts",dict(sorted(saved.items())))
old = trial(6,105)["cases"]
assert set(old)==set(audit["cases"])==set(prior["cases"]) and len(old)==2086
names = ("packed","direct","gate")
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
assert rows==3499 and pairs==1413
assert sum(diff.values())+matched==3*(2086+pairs)
print("Audited rows",rows,"pairs",pairs,"exact seven-stage replays",matched,"exceptions",dict(diff))
assert all(arm not in audit["eligible"] for arm in names if diff[arm] or diff[arm+"-split"])
assert set(audit["first"])==set(names)-set(audit["eligible"])
assert len(audit["rejected"])==18
clocks=trial(11)
blocks=clocks["blocks"]
assert bool(blocks)==(set(audit["eligible"])==set(names))
assert set(summary["timings"])==set(blocks)
previous=trial(11,107)["blocks"]
for label,entry in blocks.items():
    assert entry["tags"]==previous[label]["tags"] and entry["sha256"]==previous[label]["sha256"]
    n=len(entry["tags"])
    panel=entry["times"]
    assert len(panel)==12
    order=[[k for k,ns in row] for row in panel]
    assert all(order[i]==order[i+1][::-1] for i in range(0,12,2))
    stats=summary["timings"][label]
    assert stats["rounds"]==n
    values={}
    for arm in order[0]:
        series = [dict(row)[arm] for row in panel]
        assert all(Counter(seq).get(arm)==12//len(order[0]) for seq in zip(*order))
        assert round(median(series)/(1000*n),3)==stats["median_us"][arm]
        values[arm]=series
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
peaks = [load(R/"WP-0108/evidence/loaded-S.json")["reserved"],
         load(R/"WP-0108/evidence/warm-verified.json")["peak"],
         allocation["before"]["peak_reserved"]]
for row in allocation["warm"] + list(allocation["runs"].values()):
    for key in ("start","after_source","live","end"):
        peaks.append(row[key]["peak_reserved"])
for i in range(12):
    peaks.append(trial(i)["peak"])
assert max(peaks)<=12*2**30
print("Highest Torch reservation",max(peaks)/2**20,"MiB")
