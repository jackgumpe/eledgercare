"""Rebuild the first two decisions from archived scores and check routing without hardware."""
from pathlib import Path
from struct import pack_into
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe126 as r
from grade118 import one

CASES=(0,3,6,9,15)


def fork(k):
    # G ended the private attempt at the restart, before issuing BLOCK.
    left=r.read(r.BASE/f"evidence/abort-{k}-0.json")
    trace=r.read(r.BASE/f"evidence/scores-{k+1}.json")
    out=r.read(r.BASE/f"evidence/output-{k+1}.json")
    assert left["fork"]==trace["fork"]==196 and trace["arm"]=="I"
    return left,trace,out


def logits(tok):
    data=bytearray(4*r.p.N)
    pack_into("<f",data,4*tok,30)
    return bytes(data)


def replace_next(obs,tok):
    h,events=obs
    old=events[-1]
    event=r.p.record("first",h,logits(tok),r.Receipt(old),set())
    return h,events[:-1]+[dict(event,guard=old["guard"],follow=True)]


def reject(fn):
    try:
        fn()
    except (RuntimeError,ValueError):
        return
    raise AssertionError("mismatch accepted")


def check(pieces=None):
    assert r.SCHEDULE==[[c,a] for c in ("y404","y424","y444","y464","offset","prior")
                       for a in "LIA"] and r.SLOTS==18 and r.completion()["slots"]==list(range(18))
    assert r.route(None,None)["reason"]=="no_fork"
    for slot in CASES:
        left,right,out=fork(slot)
        h=left["ids"][:-1]
        raw=r.unwrap(left["events"][0]["raw"])
        first,other=left["events"][0],right["events"][0]
        q=r.instant("L",h,raw,pieces,False,other)
        assert dict(q,follow=False,guard=first["guard"])==dict(first,comparison=other["comparison"])
        assert q["decision"]["choice"]==201 and other["decision"]["choice"]==262
        assert r.instant("I",h,raw,pieces,True,first)==q["comparison"]["first"]
        # Only the case key is substituted for this archived CPU replay.
        assert out["case"]==("near","far","inset_near","inset_far","offset","prior")[slot//3]
        label=r.CASES[slot//3]
        r.verify([label,"I"],dict(out,case=label),right,pieces)
        a=r.view(left["ids"],[dict(first,comparison=q["comparison"]),left["events"][1]],196)
        b=r.view(out["token_ids"],right["events"],196)
        result=r.route(a,b)
        assert result["pick"]=="I" and result["reason"]=="l_block"
        assert result["soft"]==("L" if slot in (0,3,6) else "I")
        # Appending arbitrary bytes or scores beyond the observation cannot change it.
        assert a==r.view(left["ids"]+[9,11],a[1]+[dict(position=198)],196)
        assert len(b[0])==197 and len(out["token_ids"])>197
        reject(lambda:r.route(None,b))
        reject(lambda:r.route(([-1]+a[0][1:],a[1]),b))
        reject(lambda:r.route(b,a))
        reject(lambda:r.view(left["ids"],a[1][:1],196))
        assert r.route(a,replace_next(b,r.p.BLOCK))["reason"]=="both_block"
        assert r.route(replace_next(a,r.PAGE),b)["reason"]=="protected"
        win=r.route(replace_next(a,2722),replace_next(b,r.p.BLOCK))
        assert win["pick"]=="L" and r.bind(win,"left","right")["selected"]=="left"
        print(out["case"],"archived gap",round(result["gap"],6),"soft",result["soft"],"pick",result["pick"])
    row=r.read(r.BASE/"truth.json")[1]
    text=fork(0)[2]["parsed"][1]["raw"]
    assert text.count("85,  196,")==1
    good=text.replace("85,  196,","85,\n196,")
    bad=text.replace("85,  196,","85,\n458,")
    assert one("near",row,good)["passed"] and not one("near",row,bad)["passed"]
    print("Constructed LF with 196 passes, 458 fails. Both route outcomes, drift, controls and suffix isolation passed.")


if __name__=="__main__":
    check()
