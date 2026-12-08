"""Locate TID samples and scheduler intervals relative to observed device gaps."""
from bisect import bisect_left, bisect_right
from collections import Counter
import gzip
import json
import sys
from pathlib import Path


def join(t,a):
    gpu=sorted(t["gpu"],key=lambda r:r["start"])
    hs=a["host_qpc_offset_ns"]
    ds=a["host_device_offset_ns"]
    qlo,qhi=hs[0]+ds[0],hs[1]+ds[1]
    islands=[]
    for g in gpu:
        if islands and g["start"]<=islands[-1][1]:
            islands[-1][1]=max(islands[-1][1],g["end"])
        else:
            islands.append([g["start"],g["end"]])
    start,end=islands[0][0]+qhi,islands[-1][1]+qlo
    starts=[i[0] for i in islands]
    rotary=sorted((s["start"],s["end"]) for s in t["scopes"] if s["name"]=="wp55/rotary2d" and s["tid"]==t["tid"])
    bins=Counter();leaf=Counter();incl=Counter();symleaf=Counter();scheduler=Counter();rot_count=0
    def charge(u,v,state):
        lo=max(u,start);hi=min(v,end)
        if lo<hi:scheduler[state]+=hi-lo
    state="unknown";last=start
    for row in sorted(t["events"],key=lambda r:r[0]):
        q,kind=row[:2]
        if q>end:break
        if kind=="sample":
            if q<start:continue
            l,r=q-qhi,q-qlo
            i=bisect_right(starts,l)-1
            if i<0:cat="boundary"
            elif r<=islands[i][1]:cat="activity"
            elif l>islands[i][1] and (i+1==len(islands) or r<starts[i+1]):cat="gap"
            else:cat="boundary"
            bins[cat]+=1
            frames=[t["symbols"][k] for k in row[2]]
            module,name=frames[0] if frames else ("unknown",None)
            symleaf[(cat,"exact" if name else "module" if module!="unknown" else "unresolved")]+=1
            if cat=="gap":
                leaf[module+"!"+(name or "[unresolved]")]+=1
                incl.update({m+"!"+v for m,v in frames if v})
            if any(b<=q-hs[1] and q-hs[0]<=e for b,e in rotary):rot_count+=1
        else:
            charge(last,q,state);last=q
            if kind=="ready":state="ready"
            elif row[2]:state="running"
            elif row[3] in ("Waiting","Wait"):state="waiting"
            elif row[3]=="Ready":state="ready"
            else:state="unknown"
    charge(last,end,state)
    return dict(interior_qpc_ns=[start,end],sample_positions=bins,
                leaf_resolution={k+"/"+v:n for (k,v),n in symleaf.items()},
                gap_exclusive_leaf_top=leaf.most_common(12),gap_inclusive_symbols_top=incl.most_common(16),
                inside_rotary_host_scope_samples=rot_count,scheduler_ns=scheduler,
                sample_weight_ms=t["sample_interval_ms"])


if __name__=="__main__":
    d=Path(sys.argv[1])
    t=json.loads(gzip.decompress((d/"timeline.json.gz").read_bytes()))
    a=json.loads((d/"analysis.json").read_bytes())
    (d/"stacks.json").write_bytes((json.dumps(join(t,a),indent=2)+"\n").encode())
