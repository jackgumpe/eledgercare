"""Independent denominator checks, clock sensitivity and retained inert-control selection."""
import collections
import json
import sys
from pathlib import Path
from intervals import Partition, intervals, joins, scheduler, core, terminal
from time_join import bounds, load, TARGETS, DELTAS
from operator_join import read_rows

def save(path,obj):
    path.write_bytes((json.dumps(obj,indent=2)+"\n").encode())

def control(trace,original,out):
    from decimal import Decimal
    import hashlib
    t=load(trace)
    raw=original.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==t["source_hashes"]["control.json"]
    u=json.loads(raw,parse_float=Decimal)
    k,=[a for a in t["scopes"] if a["name"]=="wp58/intentional"]
    first=min(round(a["ts"]*1000) for a in u["traceEvents"] if a.get("name")=="aten::add_" and a.get("tid")==t["tid"] and k["start"]<=round(a["ts"]*1000)<k["end"])
    v,w=bounds(t); lo=k["start"]+w; hi=first+v
    ev=sorted((r for r in t["events"] if r[1]!="sample"),key=lambda x:x[0])
    waits=[]
    for a,b,z in Partition(scheduler(ev,(ev[0][0],ev[-1][0]))).cut(lo,hi):
        if z=="waiting" and b-a>20_000_000 and a>lo and b<hi:
            inc=next(e[0] for e in ev if e[0]>=b and e[1]=="switch" and e[2])
            waits.append(dict(out_ns=a,end_wait_ns=b,next_in_ns=inc,duration_ns=b-a))
    assert waits,"no positive archived sleep-window witness"
    save(out,dict(pid=t["pid"],tid=t["tid"],min_ns=min(a["out_ns"] for a in waits),max_ns=max(a["next_in_ns"] for a in waits),waits=waits,
                  annotation=k["name"],source_sleep_ms=35,first_add_H=first,trace_sha256=hashlib.sha256(trace.read_bytes()).hexdigest()))

def sensitivity(trace,out):
    t=load(trace); keys=read_rows(out/"target-rows.jsonl.gz")
    ev=sorted(t["events"],key=lambda e:e[0]);v,w=bounds(t)
    schedule=Partition(scheduler(ev,(ev[0][0],ev[-1][0])))
    native=[s for s in t["scopes"] if s["name"].startswith("wp55/")]
    lim=(min(r["start"] for r in t["scopes"]),max(r["end"] for r in t["scopes"]))
    hnative=Partition(intervals(native,lim,lambda r:r["name"]))
    hapi=Partition(intervals(t["api"],lim,lambda r:r["name"]))
    result=[]
    for inflate in (0,100,500):
        eta=(v-inflate,w+inflate)
        n=hnative.eroded(eta);api=hapi.eroded(eta);tab=collections.Counter()
        for r in keys:
            k=(r["calibration"],r["successor_tag"]); delta=DELTAS[k[0]]
            cx=core(r["preceding_end_D"],r["next_start_D"],r["earliest_later_entry_H"],delta,eta)
            bx=terminal(cx,r["entry_H"],100000,eta)
            tab[k]+=sum(b-a for a,b,z in joins(bx,(schedule,n,api)) if z==("running",k[1],"outside"))
        result.extend(dict(inflation_each_side_ns=inflate,calibration=c,label=k,joint_ns=n) for (c,k),n in sorted(tab.items()))
    save(out/"clock-sensitivity.json",result)
    rows=read_rows(out/"attribution-rows.jsonl.gz")
    tab=collections.defaultdict(collections.Counter)
    for r in rows:
        c,k=r["key"][1],r["tag"]; tau=r["key"][2]
        for sample in r["samples"]:
            q=sample["qpc_ns"]; domain=["window"]
            if next(schedule.cut(q,q+1))[2]=="running":domain.append("window_running")
            if any(a<=q<b for a,b in r["J"]):domain.append("J")
            for d in domain:
                key=(c,k,tau,d)
                tab[key]["samples"]+=1;tab[key]["exact"]+=bool(sample["exact"]);tab[key]["empty_stack"]+=not sample["stack_ids"]
    save(out/"sample-denominators.json",[dict(calibration=c,target=k,horizon_us=tau,domain=d,**counts) for (c,k,tau,d),counts in sorted(tab.items())])

if __name__=="__main__":
    if sys.argv[1]=="control":control(*map(Path,sys.argv[2:]))
    else:sensitivity(*map(Path,sys.argv[2:]))
