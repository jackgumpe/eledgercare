"""Conservative source-expression bindings in complete tagged invocations."""
from collections import Counter, defaultdict
from intervals import innermost

MLP=["linear","silu","linear","mul","linear"]
MLP_SITES=["gate projection","activation","up projection","gate product","down projection"]
NORM=["to","nan_to_num","pow","mean","add","rsqrt","mul","clamp","to","add","mul","clamp","to"]
ROPE=["alias","alias","unsqueeze","unsqueeze"]+["mul","slice","slice","neg","cat","mul","add"]*2
ROUTER=["nan_to_num"]+(["linear","view"]+NORM+["transpose"])*2+ROPE+["select","to","nan_to_num"]*2
ROUTER_SITES=["input sanitize"]
for side in ("query","key"):
    ROUTER_SITES += [side+" projection",side+" reshape"]+[side+" normalization"]*len(NORM)+[side+" transpose"]
ROUTER_SITES+=["rotary application"]*len(ROPE)+["query output"]*3+["key output"]*3


def linear_shape(roots,which):
    linear=[r["dims"] for r in roots if r["name"]=="aten::linear"]
    if which=="wp55/mlp":
        if len(linear)!=3 or not all(len(x)>=2 and len(x[1])==2 and x[0] for x in linear):
            return False
        w0,w1,w2=[x[1] for x in linear]
        return w0==w1 and w2==w0[::-1] and all(x[0][-1]==x[1][-1] for x in linear)
    return len(linear)==2 and all(x[:2]==[[1,1,1280],[128,1280]] for x in linear)


def bindings(scopes, ops):
    targets=sorted((r for r in scopes if r["name"] in ("wp55/mlp","wp55/router_qk")),key=lambda r:r["start"])
    ids={r["id"]:r for r in ops}
    site_by_id={};sites=[];summaries=[]
    for ordinal,scope in enumerate(targets):
        tag=scope["name"]
        inside=[r for r in ops if scope["start"]<=r["start"] and r["end"]<=scope["end"]]
        inside_ids={r["id"] for r in inside}
        roots=sorted((r for r in inside if not (set(r["parents"]) & inside_ids)),key=lambda r:(r["start"],r["end"]))
        names=[r["name"].removeprefix("aten::") for r in roots]
        seq,labels=(MLP,MLP_SITES) if tag=="wp55/mlp" else (ROUTER,ROUTER_SITES)
        qualified=(names==seq and all(a["end"]<=b["start"] for a,b in zip(roots,roots[1:])) and linear_shape(roots,tag))
        parents={j["name"] for j in scopes if j["start"]<=scope["start"] and scope["end"]<=j["end"]}
        subtype=("routed expert" if "wp55/moe_infer" in parents else "shared expert" if "wp55/moe" in parents else "dense") if tag=="wp55/mlp" else "router"
        summaries.append(dict(subtype=subtype,scope=ordinal,tag=tag,start=scope["start"],end=scope["end"],matched=qualified,
                              root_ids=[r["id"] for r in roots],observed_sequence=names))
        for index,r in enumerate(roots):
            source=labels[index] if qualified else "unresolved site"
            sites.append(dict(id=r["id"],name=source,scope=ordinal,tag=tag,start=r["start"],end=r["end"],ordinal=index))
            for child in inside:
                if r["start"]<=child["start"] and child["end"]<=r["end"]:
                    site_by_id.setdefault(child["id"],[]).append([ordinal,r["id"],source])
    return sites,summaries,site_by_id
