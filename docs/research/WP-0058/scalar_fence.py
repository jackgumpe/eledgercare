"""Offline reconciliation. Derive a same-stream completion bound from *two named scalar reads*."""
import collections
import decimal
import gzip
import json
import sys
from pathlib import Path


def extract(raw):
    events=json.loads(raw.read_bytes(),parse_float=decimal.Decimal)["traceEvents"]
    def minimal(e):
        a=e["args"]
        return dict(name=e["name"],pid=e["pid"],tid=e["tid"],start_ns=round(e["ts"]*1000),
                    end_ns=round((e["ts"]+e["dur"])*1000),external=a.get("External id"),
                    correlation=a.get("correlation"),stream=a.get("stream"),bytes=a.get("bytes"))
    rows=[]
    for g in events:
        if g.get("cat")!="gpu_memcpy" or g["name"]!="Memcpy DtoH (Device -> Pinned)":
            continue
        key=g["args"]["External id"]
        peers=[e for e in events if e.get("args",{}).get("External id")==key]
        op,=[e for e in peers if e.get("cat")=="cpu_op" and e["name"]=="aten::_local_scalar_dense"]
        cp,=[e for e in peers if e.get("cat")=="cuda_runtime" and e["name"]=="cudaMemcpyAsync"]
        sy,=[e for e in peers if e.get("cat")=="cuda_runtime" and e["name"]=="cudaStreamSynchronize"]
        it,=[e for e in events if e.get("cat")=="cpu_op" and e["name"]=="aten::item" and e["tid"]==op["tid"]
             and e["ts"]<=op["ts"] and op["ts"]+op["dur"]<=e["ts"]+e["dur"]]
        rows.append({k:minimal(e) for k,e in dict(gpu=g,copy=cp,sync=sy,scalar=op,item=it).items()})
    assert len(rows)==2
    return rows


def replay(t,a,rows):
    apis={v["corr"]:v for v in t["api"] if v["tid"]==t["tid"] and v["pid"]==t["pid"]}
    gs=sorted(t["gpu"],key=lambda g:g["start"])
    bounds=[]
    for row in rows:
        g,c,s,o,i=[row[k] for k in ("gpu","copy","sync","scalar","item")]
        assert g["bytes"]==8 and g["correlation"]==c["correlation"]
        assert g["external"]==c["external"]==s["external"]==o["external"]
        assert all(v["tid"]==t["tid"] and v["pid"]==t["pid"] for v in (c,s,o,i))
        assert i["start_ns"]<=o["start_ns"]<=c["start_ns"]<c["end_ns"]<=s["start_ns"]<s["end_ns"]<=o["end_ns"]<=i["end_ns"]
        gg,=[v for v in gs if v["corr"]==g["correlation"]]
        assert (gg["start"],gg["end"],gg["stream"])==(g["start_ns"],g["end_ns"],g["stream"])
        assert all((apis[v["correlation"]]["start"],apis[v["correlation"]]["end"])==(v["start_ns"],v["end_ns"]) for v in (c,s))
        bounds.append(s["end_ns"]-g["end_ns"]+500)
    lo,hi=a["host_device_offset_ns"]
    hi=min(hi,*bounds)
    assert lo<=hi
    assert all(r["end"]<s["start"] for r,s in zip(gs,gs[1:]))
    suffix=None;totals=collections.defaultdict(lambda:[0,0]);pre=0
    for index in range(len(gs)-1,0,-1):
        prev,next_op=gs[index-1:index+1]
        a0=apis[next_op["corr"]];start,end=a0["start"],a0["end"]
        suffix=start if suffix is None else min(suffix,start)
        edge=prev["end"];n=next_op["start"]-edge
        status="issued" if end<edge+lo else ("late" if start>edge+hi else "ambiguous")
        totals[status][0]+=1;totals[status][1]+=n
        pre+=max(0,min(n,suffix-edge-hi))
    return dict(calibrants=2,per_read_upper_ns=bounds,clock_offset_ns=[lo,hi],
                successor_counts_and_full_ns=totals,minimum_before_any_future_issue_ns=pre)


if __name__=="__main__":
    d=Path(sys.argv[1])
    excerpt=d/"scalar-fences.json"
    if len(sys.argv)==3:
        excerpt.write_bytes((json.dumps(extract(Path(sys.argv[2])),indent=2)+"\n").encode())
    t=json.loads(gzip.decompress((d/"timeline.json.gz").read_bytes()))
    result=replay(t,json.loads((d/"analysis.json").read_bytes()),json.loads(excerpt.read_bytes()))
    print(json.dumps(result,indent=2))
