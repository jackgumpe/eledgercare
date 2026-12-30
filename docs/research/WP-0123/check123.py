"""Use the observed first decision. The next decision on near was never recorded."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe123 as p

def archive(case,arm):
    i=5+3*list(p.ARMS).index(case)+"FHA".index(arm)
    out,q=(p.read(p.PREV/f"evidence/{k}-{i}.json") for k in ("output","scores"))
    assert (out["case"],q["arm"])==(case,arm)
    return out,q


def fork(case):
    out,q=archive(case,"F")
    initial=(q["discarded"]+[q])[0]
    ids=initial.get("ids",out["token_ids"])
    ev=initial["events"][0]
    assert ev["position"]==196
    return ids[:196],ev


class Table:
    def __init__(self):
        self.r=p.read(p.PLAN.parent/"WP-0120/pieces.json")["records"]
        self.v=p.read(p.PLAN.parent/"WP-0122/parts.json")

    def __call__(self,k):
        return (self.v.get(str(k)) or self.r[str(k)])["part"]

    def spelling(self,k):
        if str(k) in self.v:
            return self.v[str(k)]["raw"]
        r=self.r[str(k)]
        return r["raw"] if r["kind"]=="ordinary" else None


EXPECTED={"near":[1,10,17],"far":[10,24,44],"inset_near":[1,9,19],"inset_far":[8,23,50]}


def check(parts):
    assert list(p.ARMS)==list(EXPECTED) and len(p.SCHEDULE)==14
    assert p.completion()["slots"]==list(range(14))
    for case,ranks in EXPECTED.items():
        ids,e=fork(case)
        near=case.endswith("near")
        for mode,k,rank in zip(("first","second","horizontal"),(201,271,262),ranks):
            q=p.record(mode,ids,p.unwrap(e["raw"]),parts,set())
            d=q["decision"]
            assert d["choice"]==k and d["rank"]==rank
            assert all(q[t]==e[t] for t in ("page","repeat","prefix","raw"))
            assert q==p.record(mode,ids,p.unwrap(e["raw"]),p.Receipt(q),set())
            if hasattr(parts,"certify"):
                parts.certify(ids,d,q["parts"])
            if mode=="first":
                assert d==e["decision"] and p.native_lf(q)==near
                assert all(p.watch(a,q)==(a in ("T","G") or (not near and a in ("F","R")))
                           for a in "AFTGR")
                first=q
            else:
                assert p.distinct("T" if mode=="second" else "G",q,first)
                assert not p.distinct("R",q,q)
            print(case,mode,d["reason"],k,rank)


if __name__=="__main__":
    check(Table())
