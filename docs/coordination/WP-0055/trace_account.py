"""Reaccount a saved Kineto trace by intervals. Chrome complete-event durations are microseconds."""
import argparse
import bisect
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import statistics

COLUMNS = ["ts_us", "dur_us", "category", "name", "pid", "tid", "external_id", "correlation", "stream", "input_dims"]
DEVICE = {"kernel", "gpu_memcpy", "gpu_memset"}
HOST = {"cuda_runtime", "cuda_driver"}

def project(source, destination):
    raw = source.read_bytes()
    data = json.loads(raw)
    records = []
    for e in data["traceEvents"]:
        if e.get("ph") != "X" or e.get("cat") not in DEVICE | HOST | {"cpu_op","user_annotation"}:
            continue
        args = e.get("args", {})
        name = e["name"]
        if any(s in name.lower() for s in ("users/", "users\\", "http://", "https://")):
            raise ValueError("nonpublic name in trace")
        records.append([e["ts"], e["dur"], e["cat"], name, e["pid"], e["tid"],
                        args.get("External id"), args.get("correlation"), args.get("stream"), args.get("Input Dims")])
    result = dict(source_sha256=hashlib.sha256(raw).hexdigest(), columns=COLUMNS,
                  scope="Complete host operators, marked ranges, CUDA runtime/driver, kernels and GPU copies/sets; original timestamps in microseconds. No metadata events or host identifiers beyond trace pid/tid.", records=records)
    encoded = json.dumps(result, separators=(",", ":"),ensure_ascii=True).encode("ascii")
    destination.write_bytes(gzip.compress(encoded, compresslevel=6,mtime=0))
    return records

def union(intervals):
    total = 0.0
    end = float("-inf")
    for left, right in sorted(intervals):
        total += max(0.0, right-max(left,end))
        end = max(end,right)
    return total

def analyze(rows, bounds=None):
    ts,dur,cat,name,pid,tid,ext,corr,stream,shape = range(len(COLUMNS))
    tags = [r for r in rows if r[cat]=="user_annotation" and r[name].startswith("wp55/")]
    if not tags:
        return {"coverage":"no named ranges", "record_counts":dict(Counter(r[cat] for r in rows))}
    t0=min(t[ts] for t in tags);t1=max(t[ts]+t[dur] for t in tags)
    if bounds is not None:
        t0,t1=bounds
    launches = defaultdict(list)
    ops = {r[ext]:r for r in rows if r[cat]=="cpu_op" and r[ext] is not None}
    # A tag may contain other tags; keep the innermost enclosing host scope.
    lanes = defaultdict(list)
    for r in tags:
        lanes[(r[pid],r[tid])].append(r)
    for lane in lanes.values():
        lane.sort(key=lambda r:(r[ts],-r[dur]))
    starts={k:[r[ts] for r in lane] for k,lane in lanes.items()}
    def scope(r):
        k=(r[pid],r[tid]);last=bisect.bisect_right(starts.get(k,[]),r[ts])
        if not last:return "outside tags"
        for i in range(last-1,-1,-1):
            t=lanes[k][i]
            if t[ts]<=r[ts] and r[ts]+r[dur]<=t[ts]+t[dur]+0.001:
                return t[name][5:]
        return "outside tags"
    for r in rows:
        if r[cat] in HOST and r[corr] is not None:
            launches[r[corr]].append(r)
    groups=defaultdict(list);counts=Counter();gaps=[];dev=[];kernels=[];coverage=Counter()
    for r in rows:
        if r[cat] not in DEVICE:continue
        l=max(t0,r[ts]);u=min(t1,r[ts]+r[dur])
        if l>=u:continue
        dev.append((l,u))
        if r[cat]=="kernel":kernels.append((l,u))
        assoc=launches.get(r[corr],[])
        # Driver and runtime may be nested. Never choose between ambiguous correlation events.
        if len(assoc)!=1:
            label="unmatched or ambiguous correlation"
            coverage[label]+=1
        else:
            host=assoc[0]; tag=scope(host);op=ops.get(host[ext]);operator=op[name] if op else ""
            label=tag
            if tag=="dash_decode" and operator=="aten::cat":
                dims=op[shape] or []
                parts=dims[0] if dims else []
                if len(parts)==2 and parts[0] in ([1,479,128],[1,480,128]) and parts[1]==[1,1,128]:
                    label="index-key history concat"
                elif parts==[[1,10,1,64],[1,10,1,64]]:
                    label="rotary half-vector concat"
                else:
                    label="other direct DASH concat"
            if tag=="decode_attend" and op and operator in {"aten::_to_copy","aten::copy_","aten::to"}:
                dims=op[shape] or []
                if operator=="aten::copy_" and dims[:1] in ([[1,10,480,128]], [[1,10,481,128]]):
                    label="full main K/V history widening"
                else:
                    label="other attention conversion/copy"
            coverage["unique correlation"]+=1
            gaps.append(r[ts]-host[ts])
        groups[label].append((l,u));counts[label]+=1
    busy=union(dev);span=t1-t0
    return dict(clock="first-to-last named host ranges, clipped to same Kineto timeline; ms",
                coverage=dict(coverage), span_ms=span/1000, device_interval_union_ms=busy/1000,
                kernel_union_ms=union(kernels)/1000, without_traced_device_activity_ms=(span-busy)/1000,
                traced_device_fraction=busy/span if span else None, events_by_category=dict(Counter(r[cat] for r in rows)),
                host_tag_counts=dict(Counter(t[name][5:] for t in tags if t0<=t[ts]<t1)), launch_to_device_start_us_median=statistics.median(gaps) if gaps else None,
                groups={k:dict(events=counts[k],clipped_device_union_ms=union(v)/1000) for k,v in sorted(groups.items())},
                limitations="Gaps are absence of this process's captured activity. Group unions can overlap. Block scoring includes padding, summary and query work. Reuse savings, host starvation and counterfactual critical-path time are unmeasured.")

def per_forward(rows):
    marks=sorted(r[0] for r in rows if r[2]=="user_annotation" and r[3]=="wp55/model_forward")
    tags=[r for r in rows if r[2]=="user_annotation" and r[3].startswith("wp55/")]
    if len(marks)!=2 or not tags:
        return {"coverage":"two sampled forward boundaries unavailable"}
    last=max(r[0]+r[1] for r in tags)
    return {str(d):analyze(rows,(left,right)) for d,left,right in
            [(201,marks[0],marks[1]),(202,marks[1],last)]}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("trace",type=Path);p.add_argument("--project",type=Path)
    args=p.parse_args()
    rows=project(args.trace,args.project) if args.project else json.loads(gzip.decompress(args.trace.read_bytes()))["records"]
    print(json.dumps(analyze(rows),indent=2))
