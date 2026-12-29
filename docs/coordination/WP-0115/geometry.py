"""Secondary diagnostic only. Pair boxes by page and exact ordered field text."""
from pathlib import Path
import json
from statistics import median

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
read=lambda p: json.loads(p.read_bytes())
truth=read(R/"WP-0113/truth.json")
record=read(C/"recovery.json")
pages={}
paired=[]
differing=[]
for a,b in zip(record["archive"]["pages"],record["candidate"]["pages"],strict=True):
    n=b["page"]
    assert a["page"]==n
    sample=truth[n-1]
    lines=sample["lines"]
    groups=[[lines[0]]]+[lines[i:i+2] for i in range(1,45,2)]+[[lines[-1]]]
    expected=[" ".join(x[0] for x in g) for g in groups]
    assert len(groups)==24
    row={}
    pages[n]=row
    old=None
    for kind,src,p in [("archive","WP-0114",a),("candidate","WP-0115",b)]:
        if not p["ok"]:
            row[kind]=None
            continue
        data=read(R/src/"evidence"/("output-"+sample["case"]+".json"))
        page=data["parsed"][(n-1)%3]
        blocks=page["raw"].split("<BLOCK>")[1:]
        content=[" ".join(v.split("<FORK>")[1].split()) for v in blocks]
        assert page["source_page"]==n and content==expected and len(p["boxes"])==24
        missed=[]
        for idx,(box,group) in enumerate(zip(p["boxes"],groups,strict=True)):
            l,t,r,d=box
            for _,_,x,y in group:
                if not(l<=x<=r and t<=y<=d):
                    missed.append([idx,x,y])
        row[kind]=dict(boxes=24,origins=46,outside=missed)
        if kind=="archive":
            old=[x.split("[")[0] for x in blocks]
            continue
        if old is None:
            continue
        deltas=[round(max(abs(u-v) for u,v in zip(x,y,strict=True)),3)
                for x,y in zip(a["boxes"],b["boxes"],strict=True)]
        row["matched"]=dict(changed_boxes=sum(v>0 for v in deltas),
                            changed_types=[[i,u,v.split("[")[0]] for i,(u,v) in enumerate(zip(old,blocks))
                                           if u!=v.split("[")[0]],
                            median_max_edge_pt=median(deltas),largest_edge_pt=max(deltas))
        paired.extend(deltas)
        if n>6:
            differing.extend(deltas)


def stats(values):
    return dict(total=len(values),changed=sum(v>0 for v in values),
                median_max_edge_pt=median(values) if values else None,
                largest_edge_pt=max(values,default=None))


def origins(kind):
    x=[row[kind] for row in pages.values() if row[kind]]
    return dict(total=sum(y["origins"] for y in x),outside=sum(len(y["outside"]) for y in x))

print(json.dumps(dict(pages=pages,paired=stats(paired),later_pages=stats(differing),
                      origins={k:origins(k) for k in ("archive","candidate")}),indent=2))
