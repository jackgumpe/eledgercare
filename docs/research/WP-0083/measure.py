"""Replay matched host brackets and the one CUPTI window, using integer nanoseconds."""
from bisect import bisect_right
from collections import Counter
from itertools import pairwise
from statistics import median
import gzip
import struct

from audit import require,sha
from series import CENTERS, REGIONS, REQUEST, B, O, prompt

COPY = ("main","index","casts")


def window(t,c):
    start = c-3-len(prompt(t["case"]))
    edges = t["choices"]
    return edges[start+8][0]-edges[start][0]


def host(t,c):
    total,refresh = Counter(),Counter()
    for p in range(c-3,c+5):
        for (a,name),(b,_) in pairwise(t["marks"][str(p)]):
            if name in REGIONS:
                total[name] += b-a
                if p==c:
                    refresh[name] += b-a
    require(set(total)==set(refresh)==set(REGIONS) and min(total.values())>0 and
            sum(total.values())<window(t,c),"host partition")
    return dict(regions=dict(total),refresh=dict(refresh))


def paired(traces,pages):
    rows = []
    for i,(case,order) in enumerate(REQUEST):
        start = 3+2*i
        l,h = sorted((start,start+1),key=lambda j:traces[j]["arm"]=="H")
        require([traces[k]["case"] for k in (l,h)]==[case,case] and
                [traces[k]["arm"] for k in (l,h)]==["L","H"],"observation arms")
        parts = []
        for c in CENTERS[case]:
            light,detailed = (window(traces[k],c) for k in (l,h))
            parts.append(dict(center=c,light=light,detailed=detailed,
                              delta=detailed-light,**host(traces[h],c)))
        rows.append(dict(case=case,order=order,light=l,detailed=h,windows=parts,
                         page_delta=pages[h]["elapsed_ns"]-pages[l]["elapsed_ns"]))
    return rows


def summary(rows,case):
    data = [x for x in rows if x["case"]==case]
    require(len(data)==4 and sorted(x["order"] for x in data)==["HL","HL","LH","LH"],"balance")
    result = []
    for j,c in enumerate(CENTERS[case]):
        group = [x["windows"][j] for x in data]
        totals = {key:sum(x["regions"][key] for x in group) for key in REGIONS}
        shifts = [x["delta"] for x in group]
        spread = max(abs(x) for x in shifts)
        lead = max(COPY,key=totals.get)
        smallest = min(x["regions"][lead]-max(x["regions"][k] for k in COPY if k!=lead) for x in group)
        result.append(dict(center=c,light=sum(x["light"] for x in group),
                           detailed=sum(x["detailed"] for x in group),regions=totals,
                           median_shift=median(shifts), max_abs_shift=spread,
                           largest=lead, min_gap=smallest, separated=smallest>spread))
    return result


def unpack(folder,trace):
    info = trace["activity"]
    packed = folder/"activity.u64.gz"
    require(sha(packed.read_bytes())==info["sha256"] and 0<info["rows"]<=800000, "activity seal")
    with gzip.open(packed,"rb") as f:
        raw = f.read(56*info["rows"]+1)
    require(len(raw)==56*info["rows"] and sha(raw)==info["uncompressed_sha256"], "activity size")
    return struct.iter_unpack("<7Q",raw)


def union_ns(spans):
    total = end = 0
    for a,b in sorted(spans):
        total += max(0,b-max(a,end))
        end = max(end,b)
    return total


def join(trace,records):
    stamps,labels = [],[]
    def edge(p):
        return trace["choices"][p-827][0]
    for p in range(1021,1029):
        stamps.append(edge(p))
        labels.append("other")
        for t,label in trace["marks"][str(p)]:
            stamps.append(t)
            labels.append(label if label in REGIONS else "other")
    stamps.append(edge(1029))
    require(all(a<b for a,b in pairwise(stamps)), "trace clock order")
    reads = [(a,b) for (a,b),name in zip(pairwise(stamps),labels,strict=True) if name=="count"]
    entries = [a for a,_ in reads]
    calls,kernels,transfers = {},{},[]
    for kind,a,b,lane,detail,corr,aux in records:
        require(1<=kind<=5 and 0<a<=b, "activity record")
        if b<=stamps[0] or a>=stamps[-1]:
            continue
        if kind==2 and detail==512 and aux==2:
            transfers.append((a,b))
        if kind==1 or (kind==4 and detail==211):
            require(stamps[0]<=a<=b<=stamps[-1] and aux==0 and corr>0, "crossing activity")
            if kind==1:
                require(corr not in kernels, "duplicate kernel")
                kernels[corr] = a,b
            else:
                require(corr not in calls and lane==trace["tid"], "launch identity")
                calls[corr] = a,bisect_right(stamps,a)-1
    require(calls.keys()==kernels.keys() and len(reads)==len(transfers)==88, "activity coverage")
    for (a,b),(x,y) in zip(reads,sorted(transfers),strict=True):
        require(a<=x<=y<=b,"count transfer location")
    result = {k:dict(kernels=0,ns=0,after_host=0) for k in (*REGIONS,"other")}
    hits = Counter()
    overlaps = {k:[] for k in COPY}
    for name in COPY:
        result[name].update(after_read_start=0)
    for key,(launch,i) in calls.items():
        a,b = kernels[key]
        require(launch<=a, "launch after kernel")
        name = labels[i]
        hits[i] += 1
        region = result[name]
        region["kernels"] += 1
        region["ns"] += b-a
        region["after_host"] += int(b>stamps[i+1])
        if name in COPY:
            j = bisect_right(entries,launch)
            require(j<len(reads) and stamps[i+1]<=entries[j],"next count")
            x,y = reads[j]
            region["after_read_start"] += int(b>x)
            if max(a,x)<min(b,y):
                overlaps[name].append((max(a,x),min(b,y)))
    for name,n in zip(COPY,(2,1,2),strict=True):
        require(labels.count(name)==96 and all(hits[i]==n for i,k in enumerate(labels) if k==name),
                "copy launch coverage")
        result[name]["read_overlap_ns"] = union_ns(overlaps[name])
    return dict(count_transfers=len(transfers),kernel_count=len(calls),regions=result,
                kernel_union_ns=union_ns(kernels.values()),
                copy_read_overlap_ns=union_ns(sum(overlaps.values(),[])))


def analyze_windows(folder,pages,traces):
    pairs = paired(traces,pages)
    controls = {case:summary(pairs,case) for case in (O,B)}
    device = join(traces[20],unpack(folder,traces[20]))
    reference = [dict(slot=i,elapsed=window(traces[i],1024),**host(traces[i],1024)) for i in (19,20)]
    return dict(pages=pages,layouts={traces[i]["case"]:traces[i]["layout"] for i in (1,2)},
                pairs=pairs,controls=controls,trace_comparison=reference,device=device)
