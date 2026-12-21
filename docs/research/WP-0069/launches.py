"""Post-hoc cross-check of activity counts on the sealed WP-0069 return. No GPU access."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from replay import LO, HI, PROMPT, activities, audit, read, require

# From nvidia-cuda-cupti 13.0.85 include/cupti_runtime_cbid.h on the admitted host.
# SHA-256 4b497c907a116db81a0b6cb363193b069f55410bbda0b34c8ed4638aee5d8910.
LAUNCH = 211  # cudaLaunchKernel_v7000
DEVICE = 17   # cudaGetDevice_v3020


def join(trace, records):
    edges = trace["decisions"]
    end = edges[HI-PROMPT][0]
    marks = []
    for p in range(LO,HI):
        marks.append((edges[p-PROMPT][0], "between"))
        marks.extend((m[0], m[2]) for m in trace["sites"][str(p)])
    times = [m[0] for m in marks]
    require(all(a < b for a,b in zip(times,times[1:])) and times[-1] < end, "markers")
    kernels, calls = {}, {}
    device_queries = Counter()
    for k,a,b,lane,detail,corr,aux in records:
        if k != 1 and not (k == 4 and detail in (LAUNCH,DEVICE)):
            continue
        if b <= times[0] or a >= end:
            continue
        require(times[0] <= a <= b <= end, "partial boundary record")
        site = marks[bisect_right(times,a)-1][1]
        if k == 1:
            require(corr > 0 and corr not in kernels and aux == 0, "kernel identity")
            kernels[corr] = (a,b)
        else:
            require(lane == trace["tid"] and aux == 0, "unexpected thread or runtime error")
            if detail == DEVICE:
                device_queries[site] += 1
            else:
                require(corr > 0 and corr not in calls, "launch identity")
                calls[corr] = (a,b,site)
    require(bool(calls) and calls.keys() == kernels.keys(), "unmatched correlation")
    require(all(calls[c][0] <= kernels[c][0] for c in calls), "inverted launch")
    launches = Counter(v[2] for v in calls.values())
    return dict(kernels=len(kernels), launches_by_site=dict(sorted(launches.items())),
                get_device_calls=sum(device_queries.values()),
                median_kernel_ns=median(b-a for a,b in kernels.values()),
                median_launch_ns=median(b-a for a,b,_ in calls.values()))


def check():
    # An operation launched at the end of a region can execute in the next one.
    edges = [[i*100] for i in range(364)]
    trace = dict(tid=7, decisions=edges, sites={str(i):[] for i in range(LO,HI)})
    t = edges[LO-PROMPT][0]
    trace["sites"][str(LO)] = [[t+10,0,"new"]]
    call = (4,t+8,t+9,7,LAUNCH,1,0)
    kernel = (1,t+15,t+16,2,0,1,0)
    require(join(trace,[kernel,call])["launches_by_site"] == {"between":1}, "start attribution")
    for bad in ([kernel],[call],[call,kernel,kernel],[call,call,kernel],
                [call,(1,t+6,t+8,2,0,1,0)],[call,(1,t+9,t+10,2,0,2,0)]):
        try:
            join(trace,bad)
        except RuntimeError:
            continue
        raise AssertionError("invalid launch mapping accepted")


if __name__ == "__main__":
    check()
    folder = HERE/"evidence"
    _, traces = audit(folder)
    t = traces[6]
    result = join(t,activities(folder,t))
    expected = read(HERE.parents[1]/"coordination/WP-0069/summary.json")["device_steps"]
    require(result["kernels"] == sum(v["kinds"]["1"] for v in expected.values()), "window mismatch")
    print(json.dumps(result,indent=2))
