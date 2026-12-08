"""Read the hash-bound private Kineto export; retain only the stock worker's CPU ranges."""
import gzip
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path


def save_gz(path, value):
    path.write_bytes(gzip.compress(json.dumps(value,separators=(",",":"),ensure_ascii=True).encode(),mtime=0))


def extract(path, timeline, output):
    data=path.read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    assert digest==timeline["source_hashes"]["window-trace.json"]
    tr=json.loads(data,parse_float=Decimal)
    ops=[]
    overhead=[]
    for e in tr["traceEvents"]:
        if e.get("ph")!="X" or (e.get("pid"),e.get("tid"))!=(timeline["pid"],timeline["tid"]):
            continue
        cat=e.get("cat","")
        if cat not in ("cpu_op","overhead","user_annotation"):
            continue
        row=dict(name=e["name"],start=round(e["ts"]*1000),end=round((e["ts"]+e["dur"])*1000))
        args=e.get("args",{})
        if cat=="cpu_op":
            ops.append(dict(**row,id=args["External id"],ev=args["Ev Idx"],dims=args.get("Input Dims"),
                            types=args.get("Input type"),strides=args.get("Input Strides")))
        elif cat=="overhead" or not e["name"].startswith("wp55/"):
            overhead.append(dict(**row,category=cat))
    assert len(ops)==len({q["id"] for q in ops})==len({q["ev"] for q in ops})
    parents={}
    crossing=[]
    active=[]
    for r in sorted(ops,key=lambda r:(r["start"],-r["end"],r["ev"])):
        active=[a for a in active if a["end"]>r["start"]]
        enclosing=[a for a in active if r["end"]<=a["end"] and (a["start"],a["end"])!=(r["start"],r["end"])]
        candidates=[a for a in enclosing if all(b["start"]<=a["start"] and a["end"]<=b["end"] for b in enclosing)]
        parents[r["id"]]=[a["id"] for a in candidates]
        if any(a["end"]<r["end"] for a in active):
            crossing.append(r["id"])
        active.append(r)
    for r in ops:
        r["parents"]=parents[r["id"]]
    save_gz(output,dict(raw_sha256=digest,trace_id=tr["trace_id"],pid=timeline["pid"],tid=timeline["tid"],
                        zero_duration=sum(r["start"]==r["end"] for r in ops),crossing_ids=crossing,ops=ops,
                        observer_records=overhead))


if __name__=="__main__":
    trace, public, dest=map(Path,sys.argv[1:])
    extract(trace,json.loads(gzip.decompress(public.read_bytes())),dest)
