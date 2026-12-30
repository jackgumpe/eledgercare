"""Replay actual historical first decisions only. No new next vector is assumed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe122 as p


def archived(arm):
    return tuple(p.read(p.OLD/f"evidence/{k}-{8 if arm=='B' else 7}.json") for k in ("output","scores"))


class Table:
    def __init__(self):
        self.r=p.read(p.PLAN.parent/"WP-0120/pieces.json")["records"]

    def __call__(self,k):
        return self.r[str(k)]["part"]

    def spelling(self,k):
        r=self.r[str(k)]
        return r["raw"] if r["kind"]=="ordinary" else None


def check(parts):
    out,q=archived("B")
    e=q["events"][0]
    ids=out["token_ids"][:196]
    assert ids[-1]==14 and p.exact_bytes(parts.spelling(14))==b","
    assert parts(227) is None and p.exact_bytes(parts.spelling(227))==bytes([130])
    for mode,token,rank in (("B",343,1),("first",201,10),("second",262,37),
                            ("horizontal",262,37),("A",223,None)):
        x=p.record(mode,ids,p.unwrap(e["raw"]),parts,set())
        d=x["decision"]
        assert d["choice"]==token and d["rank"]==rank
        assert all(x[k]==e[k] for k in ("page","repeat","prefix","raw"))
        assert x==p.record(mode,ids,p.unwrap(e["raw"]),p.Receipt(x),set())
        if mode in ("A","B"):
            assert x["spellings"]=={}
        else:
            assert x["spellings"]=={"14":",","227":"Ĥ"} and 227 in x["cut"]
        if mode=="B":
            assert x==dict({k:v for k,v in e.items() if k!="follow"},spellings={})
        if hasattr(parts,"certify"):
            parts.certify(ids,d,x["parts"])
        print("archived",mode,d["reason"],token,rank)
    assert len(p.SCHEDULE)==17 and p.SCHEDULE[:5]==[["prior",arm] for arm in "BUFHA"]
    assert len(p.CASES)==5 and p.completion()["slots"]==list(range(17))


if __name__=="__main__":
    check(Table())
