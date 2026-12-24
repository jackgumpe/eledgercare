"""Offline paired decisions and host, scheduler and process-local activity measurements."""
from collections import Counter
from statistics import median
from placement import PAIRS,REQUEST,MASKS,SCHEDULE,SLOTS,N,scale,require,read
from topology import brackets,LO,HI
import timeline


def handoffs(t):
    edges=t["choices"]
    cpus=t["cpus"]
    a,b=[t["policy"][k]["values"] for k in ("entry","exit")]
    stats={k:b[k]-x for k,x in a.items()}
    samples=Counter(cpus)
    changed=sum(x!=y for x,y in zip(cpus,cpus[1:]))
    require(len(MASKS[t["slot"]])>1 or (len(samples)==1 and stats["nr_migrations"]==0),"pinned movement")
    result=dict(mask=MASKS[t["slot"]],counters=stats,cpu_samples={str(k):samples[k] for k in sorted(samples)},
                cpu_changes=changed,new_threads=t["policy"]["new_threads"],window_ns=edges[HI][0]-edges[LO][0])
    if t["mode"]!="F":
        sums=[0,0]
        ready=[0,0]
        probes=[0,0]
        for i,j,x,y in brackets(t):
            k=int(j==11)
            sums[k]+=y-x
            if t["queries"]:
                r,end=t["queries"][i*12+j]
                ready[k]+=int(r)
                probes[k]+=end-x
        result.update(count_ns=sums[0],choice_ns=sums[1],read_ns=sum(sums))
        if t["queries"]:
            result.update(ready=ready,query_ns=probes)
    return result


def pairs(rows):
    require(len(rows)==SLOTS and [[r["case"],r["mode"]] for r in rows]==SCHEDULE
            and all(x["slot"]==i for i,x in enumerate(rows)),"full schedule")
    data={k:[] for k in "UPST"}
    for p in PAIRS:
        a,b=[rows[p[k]] for k in ("reference","candidate")]
        require(a["mode"]==b["mode"]=="H" and a["mask"]==MASKS[a["slot"]]
                and b["mask"]==MASKS[b["slot"]],"paired masks")
        data[p["test"]].append((a,b))
    require(all(len(v)==8 for v in data.values()),"pairs")
    return data


def spread(rows,key):
    values=[x[key] for x in rows]
    center=median(values)
    out=dict(median=center,mad=median(abs(v-center) for v in values),low=min(values),high=max(values))
    by_mask={}
    for row in rows:
        by_mask.setdefault(tuple(row["mask"]),[]).append(row[key])
    if len(by_mask)>1:
        require(len(by_mask)==4 and all(len(v)==2 for v in by_mask.values()),"repetition")
        reps=[abs(a-b) for a,b in by_mask.values()]
        out.update(same_mask_gaps=reps,median_same_mask_gap=median(reps))
    return out


def decision(groups,key):
    result={}
    for name,seq in groups.items():
        physical=[]
        for i,(x,y) in enumerate(seq):
            physical.extend([z[key] for z in sorted((x,y),key=lambda z:z["slot"])])
            require((x["slot"]<y["slot"])==(REQUEST[i]=="AB"),"pair direction")
        result[name]=dict(scale.decide(REQUEST,physical),
                          spread=[spread(v,key) for v in zip(*seq)])
    u=result["U"]
    gaps=[abs(p["d"]) for p in u["pairs"]]
    floor=max((x+y)/2 for x,y in zip(gaps[::2],gaps[1::2]))
    veto=u["advance"] or u["slowdown"]
    for name,row in result.items():
        clear=not veto and name!="U" and abs(row["m"])>floor
        row["decision"]="faster" if clear and row["advance"] else "slower" if clear and row["slowdown"] else "unresolved"
    return dict(repeat=floor,veto=veto,results=result)


def summarize(folder,rows):
    groups=pairs(rows)
    findings={k:decision(groups,k) for k in ("elapsed_ns","decode_ns","read_ns")}
    captured=timeline.analyze(folder,read(folder/"trace-79.json"))
    require(captured["window_ns"]==rows[79]["window_ns"],"captured interval")
    archive=timeline.historical()
    # Side controls stay outside the topology comparison.
    q=[(70,71),(73,72),(75,74),(76,77)]
    changes=[rows[y]["decode_ns"]-rows[x]["decode_ns"] for x,y in q]
    ready=[rows[y]["ready"] for _,y in q]
    probes=dict(ready=ready,query_extra_ns=changes,probe_ns=[rows[y]["query_ns"] for _,y in q],
                clock_extra_ns=[rows[x]["decode_ns"]-rows[y]["decode_ns"] for x,y in [(3,2),(68,69)]],
                trace_extra_ns=rows[79]["window_ns"]-rows[78]["window_ns"])
    return dict(pages=rows,contrasts=findings,prior=archive,activity=captured,probes=probes)
