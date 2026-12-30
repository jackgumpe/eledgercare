"""Primary comparisons and denominators. Count only the first watched LF, per protocol."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import recount122 as rc
from check122 import archived

def main():
    data=rc.r.read(rc.C/"results.json")
    assert data["release"]=="2db31fdd2436aae13ba76a967056272c8123141e" and len(data["summary"])==17
    rows={(x["case"],x["arm"]):x for x in data["summary"]}
    assert list(rows)==[tuple(key) for key in rc.r.SCHEDULE]
    for key,row in rows.items():
        q=data["results"][row["slot"]]
        assert row["ids"]==sum(2 for pg in q["pages"] if pg["passed"])
        assert row["lines"]==3*row["ids"]
        if row["archive"]:
            print("prior",row["arm"],"vs archive",row["archive"])
    print("paired",[(c,all(d["paired"] for d in links.values())) for c,links in data["pairs"].items()])
    # Native LF never arms F. Its next ID comes from the returned history,
    # not from a recorded next score unless that decision was captured too.
    for (c,a),x in rows.items():
        if c=="prior":
            continue
        raw=rc.read("output-"+str(x["slot"]))
        for k in x["conflicts"]:
            if k["native"]==k["choice"]==201 and not k["canceled"]:
                j=k["j"]
                ids=raw["token_ids"]
                assert ids[j]==201
                print(c,a,"native LF",j,"next",ids[j+1:j+2],
                      "page passed",k["page_passed"],"reason",k["reason"])
    attempts=0
    for case in rc.r.CASES:
        f,h=rows[case,"F"],rows[case,"H"]
        pair=data["pairs"][case]["FH"]
        link=pair["paired"]
        trace=rc.read("scores-"+str(f["slot"]))
        q=(trace["discarded"]+[trace])[0]
        assert q["stage"]==0
        candidates=[e for e in q["events"] if e["decision"]["choice"]!=e["decision"]["native"]
                    and e["parts"][str(e["decision"]["choice"])].isspace()]
        j=candidates[0]["position"] if candidates else None
        assert j==q["fork"]
        obs={"fork":j,"newline":False,"retained":False,"passing_lf":False,"F_advantage":False}
        if j is not None:
            ev=candidates[0]
            k=ev["decision"]["choice"]
            newline=ev["parts"][str(k)]=="\n"
            hist=q["ids"] if trace["discarded"] else rc.read(f'output-{f["slot"]}')["token_ids"]
            assert hist[j]==k
            pg=hist[:j].count(rc.r.PAGE)-1
            assert 0<=pg<3
            after=next(x["decision"]["choice"] for x in q["events"] if x["position"]==j+1)
            keep=newline and not trace["discarded"] and q["alert"] is None
            valid=bool(keep and f["pages"][pg])
            advantage=valid and link and pair["first_different"]==j and f["passed"] and not h["pages"][pg]
            obs.update(newline=newline,next=after,retained=keep,passing_lf=valid,F_advantage=advantage)
            attempts+=int(newline and case!="prior")
        print(case,obs,"FH same tokens",pair["ids"],"same text",pair["raw"],
              "page wins F/H",sum(a and not b for a,b in zip(f["pages"],h["pages"])),
              sum(b and not a for a,b in zip(f["pages"],h["pages"])))
    print("Prospective initial LF trials",attempts,"of 4")
    for arm in "FHA":
        cases=[rows[c,arm] for c in rc.r.CASES[1:]]
        observed=data["prospective"][arm]
        assert len(cases)==4 and observed["ids"]==sum(x["ids"] for x in cases)
        assert observed["pages"]==sum(sum(x["pages"]) for x in cases)
        print(arm,observed["ids"],"/ 24 orders",observed["pages"],"/ 12 pages")

if __name__=="__main__":
    main()
