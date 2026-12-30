"""Offline selection and abort checks against archived scores. No counterfactual logits."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe121 as p

BASE = {"aligned":(p.WIDE,3),"moved":(p.WIDE,5),"prior":(p.OLD,8),"w62":(p.OLD,2)}


def archived(case,arm="B"):
    folder,slot = BASE[case]
    i = slot-int(arm=="A")
    return tuple(p.read(folder/f"evidence/{name}-{i}.json") for name in ("output","scores"))


def main():
    records = p.read(p.PLAN.parent/"WP-0120/pieces.json")["records"]
    expected = {"aligned":(201,262,262),"moved":(201,262,262),
                "prior":(343,343,343),"w62":(262,262)}
    for case in p.CASES:
        out,trace = archived(case)
        ids=out["token_ids"]
        first=trace["events"][0]
        j=first["position"]
        def piece(k):
            return first["parts"][str(k)] if str(k) in first["parts"] else records[str(k)]["part"]
        modes=["first","horizontal"]
        if case!="w62":
            modes.insert(1,"second")
        fork=[p.record(mode,ids[:j],p.unwrap(first["raw"]),piece,set()) for mode in modes]
        choices=tuple(e["decision"]["choice"] for e in fork)
        assert first==dict(fork[0],follow=False) and choices==expected[case]
        if case in ("aligned","moved"):
            assert fork[1]["decision"]["reason"]=="second_survivor"
            q=dict(stage=0,calls=j+2,fork=j,alert=dict(at=j+1,candidate=fork[1],cancel=True),events=[])
            for ev in trace["events"]:
                h=ids[:ev["position"]]
                q["events"].append(dict(ev,guard=dict(scanned=len(h),marker_cum=h.count(p.PAGE),
                                                     page_len=h[::-1].index(p.PAGE))))
            p.check_attempt("F",ids[:j+1],q,None,None,True)
            q["events"][1]["guard"]["scanned"]-=1
            try:
                p.check_attempt("F",ids[:j+1],q,None,None,True)
            except RuntimeError:
                pass
            else:
                raise AssertionError("altered guard accepted")
        print(case,j,dict(zip(modes,choices)))


if __name__=="__main__":
    main()
