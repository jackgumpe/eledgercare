"""Narrow paired test on fourteen requests. Does not use the live watch or selector."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
E=HERE/"evidence"
C=HERE.parents[1]/"coordination/WP-0123"
BLOCK=128828


def read(path):
    return json.loads(path.read_bytes())


def evidence(q):
    return [(e["position"],e["prefix"],e["raw"],e["page"],e["repeat"],
             e["issued"],e["guard"],e["earlier"]) for e in q["events"]]


def main():
    results=read(C/"results.json")
    rows=results["summary"]
    assert len(rows)==14 and results["release"]==read(E/"return.json")["release_commit"]
    by={(r["case"],r["arm"]):r for r in rows}
    assert len(by)==14
    for case in ("near","far","inset_near","inset_far"):
        near=case.endswith("near")
        arms="FTGA" if near else "FRA"
        start={}
        for arm in arms:
            row=by[case,arm]
            i=row["slot"]
            q=read(E/f"scores-{i}.json")
            out=read(E/f"output-{i}.json")
            assert (out["case"],q["arm"])==(case,arm)
            assert row["ids"]==2*sum(row["pages"]) and row["lines"]==3*row["ids"]
            assert row["extra"]==sum(len(t["ids"]) for t in q["discarded"])
            if arm in ("F","A"):
                comp=row["archive"]
                print(case,arm,"archive match",all(comp[t] for t in ("raw","ids","initial")))
            initial=(q["discarded"]+[q])[0]
            start[arm]=initial
            assert initial["stage"]==0
            first,following=initial["events"][:2]
            d,n=first["decision"],following["decision"]
            j=first["position"]
            hist=initial["ids"] if q["discarded"] else out["token_ids"]
            assert j==196 and following["position"]==j+1 and following["follow"]
            assert hist[j]==d["choice"] and d["free"]==223 and 223 in d["blocked"]
            if near:
                assert d["reason"]=="viable_native" and d["native"]==d["choice"]==201
                assert first["issued"]==first["page"] and d["rank"]==1
                assert first["parts"]["201"]=="\n"
            elif arm!="A":
                assert d["reason"]=="legal_survivor" and d["native"]!=d["choice"]==201
            armed=arm in (("T","G") if near else ("F","R"))
            assert initial["fork"]==(j if armed else None)
            # This follows one comma in the middle page, far below either forced bound.
            assert hist[:j].count(128827)==2 and following["guard"]["page_len"]<20000
            alarm=(not n["blocked"] and n["free"]==n["native"]==n["choice"]==BLOCK)
            assert bool(initial["alert"])==(alarm and armed)
            if not q["discarded"]:
                assert out["token_ids"][j+1]==n["choice"]
            attempts=[]
            for t in q["discarded"]+[q]:
                e,f=t["events"][:2]
                attempts.append((e["decision"]["choice"],e["decision"]["rank"],f["decision"]["choice"]))
            print(case,arm,"armed",armed,"restart",alarm,"attempts",attempts,"pages",row["pages"])
        # The first choice and observed successor must match across these pairs.
        for a,b in (("FT","TG") if near else ("FR",)):
            u,v=start[a],start[b]
            pair=results["pairs"][case][a+b]
            assert len(u["events"])>=2 and len(v["events"])>=2
            paired=pair["paired"] and evidence(u)[:2]==evidence(v)[:2]
            assert paired, (case,a,b,"unpaired")
            earlier,later=by[case,a],by[case,b]
            print(case,a+b,"paired initial scores",paired,"first final change",pair["first_different"],
                  "middle gain",int(later["pages"][1])-int(earlier["pages"][1]),
                  "recovery",not earlier["pages"][1] and later["passed"])
        if near:
            assert evidence(start["A"])[:2]==evidence(start["F"])[:2]
    for family,arms in results["totals"].items():
        for arm,x in arms.items():
            print(family,arm,x["ids"],"/ 12 orders",x["pages"],"/ 6 pages",x["complete"],
                  "/ 2 windows",x["extra"],"discarded",x["prefills"],"extra prompt passes")


if __name__=="__main__":
    main()
