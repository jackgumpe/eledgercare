"""Account separately for site residence, recorded operators and exact point samples."""
import bisect
from collections import Counter,defaultdict
import gzip
import json
import sys
from pathlib import Path
from intervals import Partition, intervals
from time_join import load, bounds, write_rows
from bind_sites import bindings, MLP_SITES, ROUTER_SITES


def read_rows(path):
    return [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]


def tally(counter, parts):
    for l,h,k in parts:
        counter[k]+=h-l


def run(t,projection,out):
    rows=read_rows(out/"attribution-rows.jsonl.gz")
    ops=projection["ops"];eta=bounds(t)
    scopes=[s for s in t["scopes"] if (s["pid"],s["tid"])==(t["pid"],t["tid"])]
    limits=(min(s["start"] for s in scopes),max(s["end"] for s in scopes))
    def partition(records,key):
        return Partition(intervals(records,limits,key)).eroded(eta)
    opname=partition(ops,lambda r:r["name"]);opid=partition(ops,lambda r:r["id"])
    sites,invocations,links=bindings(scopes,ops)
    roots=partition(sites,lambda r:r["name"]);rootid=partition(sites,lambda r:r["id"])
    observed=partition(projection["observer_records"],lambda r:r["name"])
    callback=Partition((l,h,"callback bracket") for l,h in json.loads((out/"observer.json").read_bytes())["guaranteed_observer_enclosure_qpc"])
    evidence=[];stats=defaultdict(lambda:defaultdict(Counter))
    for row in rows:
        key=row["key"]
        totals=defaultdict(Counter);ip=[]
        for l,h in row["J"]:
            tally(totals["J_callback_ns"],callback.cut(l,h,"unclassified"));tally(totals["J_site_ns"],roots.cut(l,h));tally(totals["J_root_id_ns"],rootid.cut(l,h))
            tally(totals["J_opname_ns"],opname.cut(l,h));tally(totals["J_op_id_ns"],opid.cut(l,h))
            tally(totals["J_observer_ns"],observed.cut(l,h))
            ip.extend(v for v in row["samples"] if l<=v["qpc_ns"]<h)
        tally(totals["whole_window_opname_ns"],opname.cut(row["start"],row["end"]))
        assert sum(totals["whole_window_opname_ns"].values())==row["end"]-row["start"]
        assert all(sum(totals[k].values())==row["J_ns"] for k in ("J_site_ns","J_root_id_ns","J_opname_ns","J_op_id_ns","J_observer_ns"))
        evidence.append(dict(key=key,**totals,J_point_samples=ip))
        g=stats[(key[1],row["tag"],row["forward"],key[2])]
        for axis in ("J_site_ns","J_opname_ns","J_observer_ns","J_callback_ns"):
            g[axis].update(totals[axis])
        g["points"].update("exact" if v["exact"] else "module" if v["module"]!="unknown" else "unresolved" for v in ip)
        g["named_leaves"].update(v["module"]+"!"+v["exact"] for v in ip if v["exact"])
        g["J_ns"]["all"]+=row["J_ns"]
    output=[]
    for (cal,tag,fwd,tau),g in sorted(stats.items()):
        total=g["J_ns"]["all"];res=g["J_site_ns"]
        names=set(MLP_SITES if tag=="wp55/mlp" else ROUTER_SITES)|{"other / instrumentation"}
        unknown=sum(n for k,n in res.items() if k not in names)
        bounds_by_site={k:[res[k],res[k]+unknown] for k in sorted(names)}
        winner=[k for k,(l,_) in bounds_by_site.items() if l>max(h for m,(_,h) in bounds_by_site.items() if k!=m)]
        output.append(dict(calibration=cal,target=tag,forward=fwd,horizon_us=tau,**g,unclassified_residence_ns=unknown,
                           residence_bounds_ns=bounds_by_site,dominant=winner,
                           exclusive_unobserved_function_bounds_ns=[0,total],recorded_cuda_within_J_ns=0))
    write_rows(out/"operator-rows.jsonl.gz",evidence)
    write_rows(out/"source-invocations.jsonl.gz",invocations)
    write_rows(out/"operator-site-map.jsonl.gz",({"id":k,"root_candidates":v} for k,v in sorted(links.items())))
    (out/"operator-summary.json").write_bytes((json.dumps(output,indent=2)+"\n").encode())


if __name__=="__main__":
    trace,proj,out=map(Path,sys.argv[1:]);run(load(trace),load(proj),out)
