"""Frozen two-workload observation schedule, with no change to storage or arithmetic."""
from importlib import import_module
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,74,77,69)]
from audit import GIB, PAGE, read, require
from inputs import prompt, render, FILES as PREVIOUS
sys.path.insert(0,str(HERE))
sys.path.append(str(HERE.parent))
prior = import_module("WP-0077.series")
# Required by the existing WP-0077 isolate module at import.
LOCAL, verify_local, VISITS = prior.LOCAL, prior.verify_local, prior.VISITS
check_fixtures, check_cutoff, refresh = prior.check_fixtures, prior.check_cutoff, prior.refresh
PLAN = HERE.parents[1]/"coordination/WP-0083"
O, B = CASES = ("order","boundary")
FILES = {k:PREVIOUS[k] for k in ("warm",O,B)}
DEPTH = 12
LENGTH = {O:222, B:210}
STOCK = {O:3, B:5}
CENTERS = {O:(288,384,480), B:(832,928,1024)}
REQUEST = [[O,"LH"],[B,"HL"],[B,"LH"],[O,"HL"],
           [B,"HL"],[O,"LH"],[O,"HL"],[B,"LH"]]
SCHEDULE = ([["warm","W"],[O,"D"],[B,"D"]] +
            [[case,arm] for case,pair in REQUEST for arm in pair] + [[B,"H"],[B,"T"]])
BINARY = "2886a903a907a3a7fcc17e58a8ed6ca848cf886ad96ef5b3f360cae54d968fce"
CUPTI = "e2f9ed861fe27c492b8bb52b5e3220ef5120f3edcda36312e96b7fd8a186be3e"
CACHE = "948b63ada8229fa46cc0d6eb28bf9a4f2e0a4721c1eb1b1d19b967019d96e4ac"

# Each label names the interval up to the next anchor. The unassigned gaps stay separate.
SITES = {"dec":{509:"main",510:"projection",516:"index",517:"bind",520:"scores",521:"selection",530:"post"},
         "attend":{462:"mask",475:"casts",477:"math"},
         "experts":{790:"count",792:"dispatch"}}
LAYER = ("main","projection","index","bind","scores","selection","mask","casts","math","post")
ORDER = LAYER + (LAYER+("count","dispatch"))*11
REGIONS = ("main","index","casts","scores","selection","mask","math","count")
LAYOUT = {"dec":{509:"prior",520:"append"}, "attend":{477:"cast"}}


def positions(case):
    return [p for c in CENTERS[case] for p in range(c-3,c+5)]


def volume_model(case):
    p,n = len(prompt(case)), LENGTH[case]
    old = DEPTH*(n*p+n*(n-1)//2)
    rows = old+DEPTH*n
    return dict(old_rows=old, output_rows=rows,
                old_main_bytes=5120*old, old_index_bytes=512*old, old_cast_bytes=10240*old,
                main_bytes=5120*rows,index_bytes=512*rows,cast_bytes=10240*rows)


def check_trace(t,slot,ids):
    case,arm = SCHEDULE[slot]
    n,p = LENGTH[case],len(prompt(case))
    edges = t["choices"]
    require((t["case"],t["slot"],t["arm"])==(case,slot,arm) and t["tid"]>0, "trace slot")
    require(len(ids)==n and [i for i,x in enumerate(ids) if x==PAGE]==([0] if case==O else [0,71,209])
            and [x[1] for x in edges]==ids+[1] and [x[2] for x in edges]==list(range(n+1))
            and all(0<a[0]<b[0] for a,b in zip(edges,edges[1:])), "token clocks")
    require(t["restored"] and t["reset"] and t["skip"] and t["native_prefill"], "state")
    builds = refresh(p,n)
    require(t["layers"]==[dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),
                              positions=builds,block_vectors=n) for i in range(DEPTH)],"summary lifetime")
    marks = t["marks"]
    sample = positions(case) if arm in ("H","T") else []
    require(set(marks)=={str(pos) for pos in sample}, "sample positions")
    for pos in sample:
        rows = marks[str(pos)]
        require(tuple(row[1] for row in rows)==ORDER, "anchor sequence")
        times = [edges[pos-p][0]]+[r[0] for r in rows]+[edges[pos+1-p][0]]
        require(all(a<b for a,b in zip(times,times[1:])), "anchor order")
    d = t["layout"]
    if arm=="D":
        require(d["visits"]==n*DEPTH and d["main_cats"]==2*n*DEPTH
                and d["index_cats"]==n*DEPTH and d["fp32_casts"]==2*n*DEPTH
                and d["logical"]==volume_model(case) and len(d["seed_strides"])==len(d["seed_offsets"])==DEPTH
                and all(len(row)==3 and all(x>=0 for x in row) for row in d["seed_offsets"])
                and all([len(x) for x in row]==[4,4,3] and
                        all(type(k) is int and k>=0 for x in row for k in x) for row in d["seed_strides"]),
                "history coverage")
    else:
        require(d is None,"unexpected layout")
    if arm=="T":
        a,b = t["span"]
        require(edges[1019-p][0]<a<edges[1021-p][0]<edges[1029-p][0]<b<edges[1032-p][0]
                and 0<t["activity"]["rows"]<=800000, "activity bounds")
    else:
        require(t["span"]==[] and t["activity"] is None,"unexpected activity")


if __name__=="__main__":
    import json
    result = {}
    for name in FILES:
        images, result[name] = render(name)
        for image in images:
            image.close()
    print(json.dumps(result, indent=2))
