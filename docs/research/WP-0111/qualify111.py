"""One native oracle per layer. All replay graphs stay resident for the entire audit."""
from hashlib import sha256
import json

import torch
from protocol111 import HISTORY, LAYERS, check
import challenge105 as c
import experiment110 as prior
import witnesses110


def split(graph, args):
    parts=[graph.run(row,True) for row in c.single_rows(args)]
    return tuple(torch.cat(v) for v in zip(*parts,strict=True))


def audit(model, live, histories, layer):
    check(layer in LAYERS and set(live.graphs)==set(live.banks)==set(LAYERS),"resident coverage")
    mlp=model.model.layers[layer].mlp
    bank, graphs=live.banks[layer],live.graphs[layer]
    cases, invalid, _=c.suite({case:h[layer] for case,h in histories.items()})
    prior_rows=json.loads((HISTORY/"trial-6.json").read_bytes())["cases"]
    check(len(cases)==2086 and cases.keys()==prior_rows.keys(),"round keys")
    targets=witnesses110.targets() if layer==1 else {}
    witnesses, records, rejected, recovery=[], {}, [], {}
    first=None
    for tag,args in invalid.items():
        n=len(args[0])
        graph=graphs[n]
        check(graph.run(args,accept=False) is None,"invalid route")
        rejected.append(tag)
        valid=next(a for a,y in cases.values() if len(a[0])==n)
        want=c.resident.reference(bank,*valid[:2])
        result=graph.run(valid,True)
        ok=[c.raw(a)==c.raw(b) for a,b in zip(result,(*want,c.combine(want[-1],valid[2])),strict=True)]
        recovery[tag]=ok
        if not all(ok) and first is None:
            first=dict(case=tag,mode="recovery")
    for key,(args,observed) in cases.items():
        x,ids,w=args
        n=len(x)
        ref,shared=c.baseline(mlp,bank,args,observed)
        a=c.bits(ref,n)
        digest=sha256(a.tobytes()).hexdigest()
        if layer==1:
            check(digest==prior_rows[key]["reference"] and
                  c.stamp(ref[-2])==prior_rows[key]["routed"],"first-layer native drift")
        item={"reference":digest}
        for mode in (("joint","split") if n==2 else ("joint",)):
            result=graphs[n].run(args,True) if mode=="joint" else split(graphs[1],args)
            b=c.bits((*result,result[-1]+shared),n)
            diffs=c.difference(a,b)
            item[mode]=[sha256(b.tobytes()).hexdigest(),diffs]
            if any(diffs) and first is None:
                first=dict(c.example(a,b,key),mode=mode)
            if targets and mode=="joint":
                for stage,index in [("gate",0),("up",1),("down",4)]:
                    target=targets.get((key,stage))
                    if target is not None:
                        witnesses.append(prior.witness(target,ids,ref[index],result[index],stage,"all"))
        records[key]=item
    torch.cuda.synchronize()
    check(len(witnesses)==len(targets),"regressions")
    return dict(layer=layer,cases=records,rejected=rejected,recovery=recovery,
                witnesses=witnesses,first=first,passed=first is None)
