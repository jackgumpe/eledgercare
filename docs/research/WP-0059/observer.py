"""Align outer QPC callback marks to the enclosed Kineto annotations."""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib
import json
import sys
from intervals import Partition
from time_join import bounds, load


def map_tags(t, tags):
    local=defaultdict(list);kin=defaultdict(list)
    for r in tags["records"]:local["wp55/"+r["tag"]].append(r)
    for s in t["scopes"]:
        if s["name"].startswith("wp55/") and (s["pid"],s["tid"])==(t["pid"],t["tid"]):
            kin[s["name"]].append(s)
    lo,hi=bounds(t)
    assert set(local)==set(kin)
    segments=[];matched=[];unknown=[]
    for k in local:
        a=sorted(local[k],key=lambda r:r["host_start_ns"]);b=sorted(kin[k],key=lambda s:s["start"])
        assert len(a)==len(b)
        for ordinal,(r,s) in enumerate(zip(a,b)):
            q0,q1=r["host_start_ns"],r["host_end_ns"]
            if q0>s["start"]+hi or s["end"]+lo>q1 or r.get("flag"):
                unknown.append([k,ordinal]);continue
            matched.append(dict(tag=k,ordinal=ordinal,decode=r["decode"],q_start=q0,q_end=q1,kineto_start=s["start"],kineto_end=s["end"]))
            if q0<s["start"]+lo:segments.append((q0,s["start"]+lo))
            if s["end"]+hi<q1:segments.append((s["end"]+hi,q1))
    union=[]
    for l,h in sorted(segments):
        if union and l<=union[-1][1]:
            union[-1][1]=max(union[-1][1],h)
        else:union.append([l,h])
    return dict(matched=matched,unqualified_pairs=unknown,guaranteed_observer_enclosure_qpc=union)


if __name__=="__main__":
    trace,tags,out=map(Path,sys.argv[1:])
    result=map_tags(load(trace),json.loads(tags.read_bytes()))
    result["tags_sha256"]=hashlib.sha256(tags.read_bytes()).hexdigest()
    out.write_bytes((json.dumps(result,separators=(",",":"))+"\n").encode())
