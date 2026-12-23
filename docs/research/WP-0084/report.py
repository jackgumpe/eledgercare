"""Rebuild every ordered contrast from raw CPU timings and the pinned guard."""
from pathlib import Path
from statistics import median
from hashlib import sha256
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from guard import load, need, PINS
from series import CASES, PLAN, reference, digest, schedule


def contrast(data,left,right,metric):
    delta = [d[left][metric]-d[right][metric] for d in data]
    need(len(delta)==12,"pair count")
    blocks = [sum(delta[i:i+4]) for i in range(0,12,4)]
    wins = sum(x>0 for x in delta)
    return dict(wins=wins,median=median(delta),total=sum(delta),block_sums=blocks,
                passes=wins>=10 and min(blocks)>0)


def audit(rows):
    head,*records = rows
    need(head["pins"]==PINS and head["python"]=="3.12.10" and head["units"]=="ns" and
         head["warm"]=="SIHQ" and head["clock"]["monotonic"] and not head["clock"]["adjustable"],
         "environment")
    fn,cases = load()
    ref = {k:reference(fn,*v) for k,v in cases.items()}
    seals = {k:digest(v) for k,v in ref.items()}
    result = {}
    need(len(records)==len(schedule())==144,"incomplete")
    by_case = {k:[{} for _ in range(12)] for k in CASES}
    for j,(r,(block,case,i,mode)) in enumerate(zip(records,schedule(),strict=True)):
        need((r["slot"],r["block"],r["case"],r["order"],r["mode"])==(j,block,case,i,mode)
             and r["seal"]==seals[case],"run identity")
        need(all(type(r[k]) is int and r[k]>0 for k in
                 ("setup","prep","collect","reset","removed","wall","charge"))
             and r["charge"]==sum(r[k] for k in ("setup","prep","collect","reset"))
             and r["wall"]>=r["charge"]+r["removed"],"clock partition")
        by_case[case][block*4+i][mode] = r
    for case,data in by_case.items():
        n = len(ref[case])-1
        result[case] = dict(tokens=n,window=cases[case][1],nonempty=sum(map(bool,ref[case])),
            unique_max=max(map(len,ref[case])),seal=seals[case],
            median_ns={m:{k:median(d[m][k] for d in data)
                          for k in ("setup","prep","collect","reset","removed","wall","charge")}
                       for m in "SIHQ"},
            contrasts={a+b:contrast(data,a,b,"charge") for a,b in
                       ("SI","IH","IQ","HI","QI")},immediate_wall=contrast(data,"I","H","wall"))
    return result


def analyze():
    path = HERE/"timing.jsonl"
    raw = path.read_bytes()
    return dict(sha256=sha256(raw).hexdigest(),cases=audit([json.loads(line) for line in raw.splitlines()]))


if __name__=="__main__":
    r = analyze()
    need(r==json.loads((PLAN/"summary.json").read_bytes()),"replay")
    print(json.dumps(r,indent=2))
