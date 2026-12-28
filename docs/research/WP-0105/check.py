"""Public CPU checks. No dependencies, checkpoint or device."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/"WP-0103")]
import protocol105 as p
import fixtures
from design import SCHEDULE, reference
from judgment import judge


def main():
    totals = [0,0,0]
    base = {}
    for c,arm,i in p.SCHEDULE[:6]:
        assert [c,arm,0]==SCHEDULE[i]
        r = json.loads((HERE.parent/f"WP-0103/evidence/trial-{i}.json").read_bytes())
        assert not judge(i,r,base.get(c),reference(c))
        if i in (0,4):
            base[c] = r["retained"]
        if arm=="P":
            rows = list(p.index_rounds(r))
            n = sum(w for _,w,_,_ in rows)
            assert [j for start,w,_,_ in rows for j in range(start,start+w)]==list(range(n))
            pairs = sum(w==2 for _,w,_,_ in rows)
            totals = [a+b for a,b in zip(totals,(len(rows),n,pairs),strict=True)]
            print(c, len(rows), "rounds", n, "physical", pairs, "pairs")
    assert totals==[2070,3469,1399]
    valid,bad = fixtures.cases(),fixtures.invalid()
    assert 0<len(valid)<=20 and len(next(iter(valid.values())))==1 and bad
    assert all(p.legal(a) for a in valid.values()) and not any(p.legal(a) for a in bad.values())
    assert {i for a in valid.values() for row in a for i in row}==set(range(64))
    assert {len(set(a)&set(b)) for r in valid.values() if len(r)==2 for a,b in [r]}==set(range(7))
    assert sum(p.WIDTH)==31744
    print(len(valid), "forced", len(bad), "invalid", "overlap 0..6")
    for n in range(1,7):
        names = list(range(n))
        for i in range(0,p.BLOCKS,2):
            a,b = p.order(names,i),p.order(names,i+1)
            assert sorted(a)==names and a==b[::-1]
    assert p.screen([30]*8,[10]*8)["outcome"]=="faster"
    assert p.screen([10]*8,[30]*8)["outcome"]=="slower"
    assert p.screen([30]*8,[10]*7+[20])["outcome"]=="faster"
    assert p.screen([30]*8,[10]*7+[30])["outcome"]=="unresolved"
    assert p.screen([30]*8,[20]*7+[10])["outcome"]=="unresolved"
    assert p.screen([30]*8,[20]*7+[31])["outcome"]=="unresolved"
    print("Prior retained controls, round partition, exact slot width and clock rules passed")


if __name__=="__main__":
    main()
