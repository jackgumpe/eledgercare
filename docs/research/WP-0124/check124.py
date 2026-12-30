"""Archived decisions and constructed reader controls. No model or installed tokenizer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe124 as r
import check123 as old
from grade118 import one


class Table(old.Table):
    """Verify archived piece spellings only. The installed check verifies the full decode."""
    def certify(self,h,d,table):
        assert all(self(int(k))==part for k,part in table.items())
        if d["choice"]!=d["native"]:
            assert all(table[str(k)] for k in [d["choice"]]+d["witness"])


def check(pieces):
    assert r.SCHEDULE==[[c,a] for c in ("near","far","inset_near","inset_far","offset","prior")
                       for a in "GIA"] and r.SLOTS==18 and r.completion()["slots"]==list(range(18))
    for case,(_,_,rank) in old.EXPECTED.items():
        h,e=old.fork(case)
        raw=r.unwrap(e["raw"])
        q=r.instant(h,raw,pieces,False)
        first,other=q["comparison"]["first"],q["comparison"]["candidate"]
        assert first["decision"]==e["decision"] and first["decision"]["choice"]==201
        assert q["decision"]==other["decision"] and q["decision"]["choice"]==262
        assert q["decision"]["rank"]==rank
        assert r.instant(h,raw,None,False,q)==q
        assert r.instant(h,raw,pieces,True)==first
        print(case,"first 201, horizontal 262 at rank",rank,"once only")
    old_output=r.read(r.LAST/"evidence/output-2.json")
    row=r.read(r.LAST.parent/"WP-0122/truth.json")[1]
    text=old_output["parsed"][1]["raw"]
    assert text.count("55,  212,")==1
    good=text.replace("55,  212,","55,\n212,")
    bad=text.replace("55,  212,","55,\n458,")
    assert one("near",row,good)["passed"] and not one("near",row,bad)["passed"]
    print("Constructed newline with 212 passes. Same text with stale 458 fails.")


if __name__=="__main__":
    check(Table())
