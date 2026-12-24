"""Offline comparison of paired clocks on identical tokens. Raw units are ns."""
from collections import Counter
from statistics import median
from study import ARMS, CASE
from study import BASE, HISTORICAL, N, PAIRS, REQUEST, SCHEDULE, SLOTS, WARM, scale
from audit import read, require, sha
from regions import STEP


def prior_drift():
    archive = scale.PLAN/"summary.json"
    require(sha(archive.read_bytes())==HISTORICAL,"history summary")
    records = read(archive)
    seals = read(scale.PLAN/"checks.json")["files"]
    def receipt(name):
        p = BASE/"evidence"/(name+".json")
        require(sha(p.read_bytes())==seals[p.name],"prior hash")
        return read(p)
    rows = []
    for j,arm in enumerate(scale.DOCUMENTS):
        if arm!="B":
            continue
        doc = receipt(f"duration-{j}")
        total = tokens = 0
        require(doc["arm"]==arm and doc["doc"]==j and doc["ns"]==doc["end"]-doc["begin"]
                ==records["documents"][j]["ns"], "prior document")
        for k,case in enumerate(scale.CASES):
            slot = 1+j*16+k
            trace=receipt(f"trace-{slot}")
            clocks=receipt(f"time-{slot}")
            row=records["segments"][slot]
            edges=trace["choices"]
            n=len(edges)-1
            ns=edges[-1][0]-edges[0][0]
            require(trace["binding"]==["B","B"] and trace["case"]==case and
                    n==row["tokens"] and ns==row["post_first_ns"] and clocks["elapsed_ns"]==row["elapsed_ns"]
                    and sum(row["quarters_ns"])==ns,"prior choices")
            total+=ns
            tokens+=n
            if case==CASE:
                control=dict(control_ns=clocks["elapsed_ns"],control_per_id=ns/n,
                             control_cpu_us=sum(clocks["thread_user_system_us"]))
        require(tokens==6105 and total==records["documents"][j]["decode_ns"],"prior decode")
        rows.append(dict(doc=j,group="ARE"[j//16],whole_ns=doc["ns"],decode_per_id=total/tokens,**control))
    require(len(rows)==24,"prior population")
    central={k:[median(x[k] for x in rows[i:i+8]) for i in (0,8,16)]
             for k in ("whole_ns","decode_per_id","control_per_id","control_ns","control_cpu_us")}
    return dict(trajectories=rows,group_medians=central)


def partition(t):
    """Process N consecutive intervals without assigning unobserved gaps to neighbors."""
    pieces = Counter()
    width = len(STEP)
    for j,(a,b) in enumerate(zip(t["choices"],t["choices"][1:])):
        cells=t["marks"][width*j:width*(j+1)]
        pieces["other"]+=cells[0]-a[0]
        for key,x,y in zip(STEP,cells,cells[1:]+[b[0]],strict=True):
            pieces[key]+=y-x
    require(sum(pieces.values())==t["choices"][-1][0]-t["choices"][0][0] and
            set(pieces)==set(STEP) and min(pieces.values())>0,"partition")
    return dict(pieces)


def pairs(rows):
    require(len(rows)==SLOTS and [(x["case"],x["mode"]) for x in rows]==list(map(tuple,SCHEDULE))
            and all(r["slot"]==i for i,r in enumerate(rows)), "controls")
    grouped={m:[] for m in ARMS}
    for j,name in enumerate(PAIRS):
        a,b = rows[WARM+2*j:WARM+2*j+2]
        seq=REQUEST[j//4]
        if seq=="BA":
            a,b=b,a
        require(a["mode"]=="F" and name in ("F"+b["mode"],b["mode"]+"F"),"pair orientation")
        grouped[b["mode"]].append((a,b))
    require(all(len(v)==8 for v in grouped.values()),"group counts")
    return grouped


def decisions(grouped,key,arms):
    values={}
    for m in arms:
        seq=grouped[m]
        timing=[]
        for order,(a,b) in zip(REQUEST,seq,strict=True):
            timing.extend([a[key],b[key]] if order=="AB" else [b[key],a[key]])
        values[m]=scale.decide(REQUEST,timing)
    controls=[abs(v["d"]) for v in values["F"]["pairs"]]
    repeat=max((a+b)/2 for a,b in zip(controls[::2],controls[1::2]))
    placebo=values["F"]["advance"] or values["F"]["slowdown"]
    for m,v in values.items():
        clear=abs(v["m"])>repeat and m!="F" and not placebo
        v["result"]="faster" if clear and v["advance"] else "slower" if clear and v["slowdown"] else "unresolved"
    return dict(repeat=repeat,placebo=placebo,median_absolute=median(controls),by_mode=values)


def host(grouped,repeat):
    observations=grouped["D"]
    per_arm=[d["regions"] for f,d in observations]
    shifts=[abs(d["decode_ns"]-f["decode_ns"]) for f,d in observations]
    regions=sorted(set(STEP)-{"other"})
    leaders={k:median(z[k] for z in per_arm) for k in regions}
    rank=sorted(regions,key=leaders.get,reverse=True)
    winner=rank[0]
    gaps=[row[winner]-max(row[q] for q in regions if q!=winner) for row in per_arm]
    threshold=max(max(shifts),repeat)
    return dict(ranking=rank,median_ns=leaders,gaps=gaps,absolute_decode_shifts=shifts,
                threshold=threshold,individual_lead=min(gaps)>threshold,
                totals={k:sum(z[k] for z in per_arm) for k in sorted(set(STEP))},
                measured=sum(d["decode_ns"] for _,d in observations))


def comparisons(rows):
    grouped=pairs(rows)
    elapsed=decisions(grouped,"elapsed_ns",ARMS)
    decode=decisions(grouped,"decode_ns","FLD")
    return dict(elapsed=elapsed,decode=decode,regions=host(grouped,decode["repeat"]),
                paired_slots={m:[[a["slot"],b["slot"]] for a,b in v] for m,v in grouped.items()})
