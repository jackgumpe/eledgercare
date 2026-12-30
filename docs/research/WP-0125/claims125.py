"""Direct audit of the score, choice, return, page differences and opportunity ceiling.
Uses only Python's standard library. Does not import the model, predictor or scorer.
"""
from base64 import b64decode
from collections import Counter
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from struct import unpack
from zlib import decompress

HERE=Path(__file__).resolve().parent
E=HERE/"evidence"
CO=HERE.parents[1]/"coordination/WP-0125"
BLOCK,PAGE=128828,128827
CASES=("near","far","inset_near","inset_far","offset","prior")


def read(p):
    return json.loads(p.read_bytes())


def vector(event):
    raw=decompress(b64decode(event["raw"]["zlib_b64"],validate=True))
    assert sha256(raw).hexdigest()==event["raw"]["sha256"]
    return unpack("<129280f",raw)


def partition(event):
    # Sum repeated exact float32 values in high precision, directly in probability space.
    assert not event["decision"]["blocked"] and event["guard"]["page_len"]<20000
    pages=event["guard"]["marker_cum"]
    assert pages in (1,2,3)
    v=vector(event)
    allowed=[k for k in range(len(v)) if k!=1 or pages==3]
    top=max(allowed,key=v.__getitem__)
    assert top==event["decision"]["choice"]==event["decision"]["native"]
    groups=Counter(v[k] for k in allowed if k!=BLOCK)
    other=sum(n*D(x).exp() for x,n in groups.items())
    return top,other/(other+D(v[BLOCK]).exp())


def audit(out,tr,s):
    x,y=(out[b]["token_ids"] for b in "LI")
    assert out["L"]["witness"]["prompt_ids"]==out["I"]["witness"]["prompt_ids"]
    j=s["j"]
    assert j==tr["L"]["fork"]==tr["I"]["fork"]
    if j is None:
        assert x==y and tr["L"]["events"]==tr["I"]["events"]
        assert s["reason"]=="no_fork" and s["pick"]==s["soft"]=="I"
        return "no eligible event"
    assert x[:j]==y[:j]
    events={k:{e["position"]:e for e in tr[k]["events"]} for k in "LI"}
    assert [e for t,e in events["L"].items() if t<j]==[e for t,e in events["I"].items() if t<j]
    l,i=(events[b][j] for b in "LI")
    for key in ("prefix","raw","guard","page","repeat","comparison"):
        assert l[key]==i[key]
    first,other=(l["comparison"][k]["decision"] for k in ("first","candidate"))
    distinct=other["reason"]=="horizontal_survivor" and other["choice"] not in (first["choice"],other["native"])
    assert x[j]==first["choice"] and y[j]==(other if distinct else first)["choice"]
    if not distinct:
        assert x==y and s["reason"]=="same" and s["pick"]==s["soft"]=="I"
        return "same candidate"
    if x[j]!=201 or i["parts"][str(y[j])].strip(" \t"):
        assert s["reason"]=="unsupported" and s["pick"]==s["soft"]=="I"
        return "unsupported pair"
    cont=[events[b][j+1] for b in "LI"]
    for ev in cont:
        d=ev["decision"]
        if (d["blocked"] or d["native"]!=d["choice"] or ev["guard"]["page_len"]>=20000
                or d["choice"] in (0,1,PAGE,128829)):
            assert s["reason"]=="protected" and s["pick"]==s["soft"]=="I"
            return "protected"
    with localcontext() as ctx:
        ctx.prec=60
        (a,ql),(b,qi)=map(partition,cont)
        v=vector(l)
        assert (s["top_l"],s["top_i"])==(a,b)==(x[j+1],y[j+1])
        assert (s["z_l"],s["z_i"])==(v[x[j]],v[y[j]])
        ratio=(D(v[x[j]])-D(v[y[j]])).exp()*ql/qi
        for key,value in (("gap",ratio.ln()),("logq_l",ql.ln()),("logq_i",qi.ln())):
            assert isclose(s[key],float(value),rel_tol=1e-12,abs_tol=1e-14)
        soft="L" if ratio>1 else "I"
        # First rank by the veto, then by predicted joint mass. Resolve dual restart to I.
        pick="I" if a==BLOCK else "L" if b==BLOCK else soft
        assert (s["soft"],s["pick"])==(soft,pick)
        return f"j {j} first {x[j]}/{y[j]} next {a}/{b} q {ql:.6g}/{qi:.6g} gap {ratio.ln():.6f}"


def main():
    data=read(CO/"results.json")
    rows={(q["case"],q["arm"]):q for q in data["summary"]}
    assert len(rows)==30
    for idx,c in enumerate(CASES):
        out,tr,hashes={},{},{}
        for k,b in enumerate("LIA",3*idx):
            p=E/f"output-{k}.json"
            out[b],tr[b]=read(p),read(E/f"scores-{k}.json")
            hashes[b]=sha256(p.read_bytes()).hexdigest()
            assert (out[b]["case"],tr[b]["arm"])==(c,b)
            assert out[b]["stop"]=="stop" and out[b]["token_ids"].count(PAGE)==3
            assert not tr[b]["discarded"] and tr[b]["alert"] is None
            assert out[b]["count"]==len(out[b]["token_ids"])==rows[c,b]["count"]
        assert out["L"]["rasters"]==out["I"]["rasters"]==out["A"]["rasters"]
        selection=read(E/f"trial-{3*idx+1}.json")["selection"]
        assert selection==data["selections"][c]
        print(c,audit(out,tr,selection))
        for name,key,digest in (("P","pick","selected"),("S","soft","soft_selected")):
            b=selection[key]
            assert selection[digest]==hashes[b]
            q=rows[c,name]
            assert q["source"]==b and q["slot"]==rows[c,b]["slot"]
            assert q["pages"]==rows[c,b]["pages"] and q["passed"]==rows[c,b]["passed"]
            assert q["extra"]+q["count"]==sum(out[a]["count"] for a in "LI") and q["prefills"]==1
        print(" S",selection["soft"],"P",selection["pick"],"reason",selection["reason"],
              "orders",*(b+str(rows[c,b]["ids"]) for b in "LIASP"))
    prior=read(HERE.parent/"WP-0122/evidence/output-4.json")
    print("Historical A",[(k,prior[k]==out["A"][k]) for k in ("rasters","token_ids","raw")])
    for zone,cases in (("challenges",CASES[:4]),("controls",CASES[4:])):
        print(zone,"orders pages windows prompts total_decode")
        for b in "LIASP":
            seq=[rows[c,b] for c in cases]
            assert all(q["ids"]==2*sum(q["pages"]) and q["lines"]==3*q["ids"] for q in seq)
            print(b,sum(q["ids"] for q in seq),sum(sum(q["pages"]) for q in seq),
                  sum(q["passed"] for q in seq),sum(1+q["prefills"] for q in seq),
                  sum(q["count"]+q["extra"] for q in seq))
            if b=="I":
                continue
            def differences(a,z):
                return [(c,t+1) for c in cases for t in range(3)
                        if rows[c,a]["pages"][t] and not rows[c,z]["pages"][t]]
            print(" vs I gains",differences(b,"I"),"losses",differences("I",b))
        ceiling=sum(max(rows[c,b]["ids"] for b in "LI") for c in cases)
        print("Best possible whole-window L/I routing, orders",ceiling)


if __name__=="__main__":
    main()
