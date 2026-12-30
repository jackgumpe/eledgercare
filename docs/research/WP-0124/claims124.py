"""Direct pairing and loss audit, independent of selector calls. No device or model."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
CO=HERE.parents[1]/"coordination/WP-0124"
E=HERE/"evidence"
BLOCK,PAGE=128828,128827


def read(p):
    return json.loads(p.read_bytes())


def triggered(e):
    d=e["decision"]
    if d["reason"]=="legal_survivor":
        return d["choice"]!=d["native"] and e["parts"][str(d["choice"])].isspace()
    return (d["reason"]=="viable_native" and e["displaced"] and d["free"]==223 and
            223 in d["blocked"] and d["choice"]==d["native"]==201 and 201 not in d["blocked"]
            and d["rank"]==1 and e["parts"]["201"]=="\n" and e["parts"]["223"]==" ")


def same_first(g,i,go,io):
    g0=(g["discarded"]+[g])[0]
    gh=g0.get("ids",go["token_ids"])
    ih=io["token_ids"]
    assert not i["discarded"] and not i["alert"] and i["stage"]==0
    gf=next((e for e in g0["events"] if triggered(e)),None)
    saved=[e for e in i["events"] if "comparison" in e]
    assert len(saved)<=1
    if not gf or not saved:
        return (not gf and not saved and gh==ih and g0["events"]==i["events"]
                and g0["fork"] is None and i["fork"] is None and go["raw"]==io["raw"]),None
    j=gf["position"]
    ev=saved[0]
    pair=ev["comparison"]
    paired=(ev["position"]==j==g0["fork"]==i["fork"] and gh[:j]==ih[:j]
            and go["rasters"]==io["rasters"] and go["witness"]["prompt_ids"]==io["witness"]["prompt_ids"]
            and [e for e in g0["events"] if e["position"]<j]==[e for e in i["events"] if e["position"]<j]
            and gf==dict(pair["first"],guard=ev["guard"],follow=ev["follow"]))
    if not paired:
        return False,None
    d,b=gf["decision"],pair["candidate"]["decision"]
    available=(b["reason"]=="horizontal_survivor" and b["choice"] not in (d["choice"],b["native"]))
    assert ih[j]==(b if available else d)["choice"]==ev["decision"]["choice"]
    assert gh[j]==d["choice"]
    after=next(e for e in g0["events"] if e["position"]==j+1)
    n=after["decision"]
    alarm=(after["guard"]["page_len"]<20000 and after["guard"]["marker_cum"]<=3 and
           not n["blocked"] and n["choice"]==n["free"]==n["native"]==BLOCK)
    assert bool(g0["alert"])==alarm and bool(g["discarded"])==(alarm and available)
    if alarm:
        assert g0["alert"]["candidate"]==pair["candidate"]
    if g["discarded"]:
        attempt=(g["discarded"]+[g])[1]
        assert attempt.get("ids",go["token_ids"])[:j+1]==ih[:j+1]
        assert all(len(t["ids"])==j+1 for t in g["discarded"])
    page=gh[:j].count(PAGE)-1
    assert 0<=page<3
    return True,dict(j=j,page=page,first=gh[j],next=n["choice"],alternative=ih[j],
                     available=available,alarm=alarm,kept_lf=(
                         "\n" in gf["parts"][str(gh[j])] and gh[:j+1]==go["token_ids"][:j+1]))


def main():
    data=read(CO/"results.json")
    cases=("near","far","inset_near","inset_far","offset","prior")
    rows=data["summary"]
    assert [(r["case"],r["arm"]) for r in rows]==[(c,a) for c in cases for a in "GIA"]
    totals={k:[0]*5 for k in "GIA"}
    for t,c in enumerate(cases):
        group=rows[3*t:3*t+3]
        out,trace,pages={},{},{}
        for r in group:
            i,a=r["slot"],r["arm"]
            out[a],trace[a]=(read(E/f"{key}-{i}.json") for key in ("output","scores"))
            assert out[a]["case"]==c and trace[a]["arm"]==a
            assert r["ids"]==2*sum(r["pages"]) and r["lines"]==3*r["ids"]
            assert r["extra"]==sum(len(at["ids"]) for at in trace[a]["discarded"])
            assert r["prefills"]==len(trace[a]["discarded"])
            assert out[a]["token_ids"].count(PAGE)==3 and out[a]["stop"]=="stop"
            pages[a]=r["pages"]
            if t<4:
                metrics=(r["ids"],sum(r["pages"]),r["passed"],r["prefills"],r["extra"])
                totals[a]=[x+y for x,y in zip(totals[a],metrics,strict=True)]
        assert out["G"]["rasters"]==out["I"]["rasters"]==out["A"]["rasters"]
        paired,detail=same_first(trace["G"],trace["I"],out["G"],out["I"])
        if detail:
            page=detail["page"]
            detail["passing_lf"]=detail["kept_lf"] and pages["G"][page]
            detail["G_only_lf"]=detail["passing_lf"] and not pages["I"][page]
        print(c,"paired",paired,"opportunity",detail,"equal final IDs and text",
              all(out["G"][k]==out["I"][k] for k in ("token_ids","raw")))
        for x,y in ("GI","GA","IA"):
            gains=[j+1 for j in range(3) if pages[x][j] and not pages[y][j]]
            losses=[j+1 for j in range(3) if pages[y][j] and not pages[x][j]]
            print(x+" vs "+y,"page gains",gains,"losses",losses)
    for n,a,previous in ((2,"G","F"),(3,"I","H"),(4,"A","A")):
        hist=read(HERE.parent/f"WP-0122/evidence/output-{n}.json")
        arm=read(HERE.parent/f"WP-0122/evidence/scores-{n}.json")["arm"]
        assert arm==previous and hist["case"]=="prior" and hist["rasters"]==out[a]["rasters"]
        print("Prior",a,"vs archive",arm,"same IDs",out[a]["token_ids"]==hist["token_ids"],
              "same text",out[a]["raw"]==hist["raw"])
    print("Four challenges only. Orders, pages, windows, added prompts, discarded forwards")
    for a in "GIA":
        print(a,*totals[a])


if __name__=="__main__":
    main()
