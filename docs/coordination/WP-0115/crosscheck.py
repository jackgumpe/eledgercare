"""Separate arithmetic using only the archives, Python arrays and first maxima."""
from array import array
import base64
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import zlib

C = Path(__file__).resolve().parent
D = C.parents[1]/"research/WP-0115/evidence"
P = D.parents[1]/"WP-0113"
read = lambda p: json.loads(p.read_bytes())
items = read(C/"summary.json")
baseline = D.parents[1]/"WP-0114/evidence"
pieces = read(C/"pieces.json")["parts"]
conflicts = read(C.parent/"WP-0113/mechanism.json")["conflicts"]
assert len(conflicts)==len(items["replays"])==4
assert sys.byteorder=="little" and array("f").itemsize==4


def numbers(record):
    body=zlib.decompress(base64.b64decode(record["zlib_b64"],validate=True))
    assert hashlib.sha256(body).hexdigest()==record["sha256"]
    a=array("f")
    a.frombytes(body)
    assert len(a)==129280
    return a


def check(a,verdict):
    peak=max(a)
    token=a.index(peak)
    m=a.count(peak)
    other=array("f",a)
    other[token]=-math.inf
    runner=other.index(max(other))
    assert verdict==dict(token=token,score=peak,ties=m,runner=runner,
                         next_score=other[runner],margin=peak-other[runner])
    return token


total=0
for i,(hit,res) in enumerate(zip(conflicts,items["replays"],strict=True)):
    w = hit["window"]
    j = hit["position"]
    assert w==[2,23,42,62][i] and j==[236,447,656,864][i]
    old=read(baseline/f"output-w{w:02}.json")
    out=read(D/f"output-w{w:02}.json")
    score=read(D/f"scores-w{w:02}.json")
    prev=read(baseline/f"scores-w{w:02}.json")
    ids=out["token_ids"]
    assert "".join(pieces[str(k)] for k in ids)==out["raw"]
    assert out["stop"]=="stop" and len(ids)==res["count"] and 1 not in ids
    assert score["calls"]==[len(ids)+1]*2
    assert score["exceptions"]==([j] if i else [])
    assert ids[:j]==old["token_ids"][:j]
    if not i:
        assert (D/"output-w02.json").read_bytes()==(baseline/"output-w02.json").read_bytes()
    else:
        assert ids[j]==223 and ids[j]!=old["token_ids"][j]
    # Exhaustive sliding reconstruction over the complete generation including the stop call.
    seen={}
    hits={}
    for z,value in enumerate(ids+[1]):
        if z<34:
            continue
        key=tuple(ids[z-34:z])
        deny={t for a,t in seen.get(key,[]) if a-34>=z-1024}
        if deny:
            hits[z]=sorted(deny)
        if z in score["exceptions"]:
            assert deny=={223}
            deny.remove(223)
        assert value not in deny
        seen.setdefault(key,[]).append((z,value))
    total+=len(ids)
    assert len(score["observations"])==1+bool(i)
    for k,(capture,d) in enumerate(zip(score["observations"],res["decisions"],strict=True)):
        z=j+k
        t=capture["target"]
        h=ids[:z]
        assert hashlib.sha256(struct.pack("<"+"I"*z,*h)).hexdigest()==t["prefix"]
        assert t["position"]==d["position"]==z
        assert h.count(128827)==1 and h[0]==128827 and z<20000
        assert t["state"]==dict(marker_cum=1,scanned=z,page_len=z-1)
        b,=hits[z]
        assert d["conflict"]==b==ids[t["earlier"]]==t["excluded"]
        raw,mid,end=[numbers(capture["vectors"][name]) for name in ("before","repeat","page")]
        assert all(map(math.isfinite,raw))
        if k==0:
            assert raw.tobytes()==numbers(prev["vectors"]["before"]).tobytes()
        assert d["exempt"]==(z in score["exceptions"])
        assert raw[b]==d["conflict_score"]
        want=array("f",raw)
        if not d["exempt"]:
            want[b]=-math.inf
        assert want.tobytes()==mid.tobytes()
        want[1]=-math.inf
        assert want.tobytes()==end.tobytes()
        raw[1]=-math.inf
        a=check(raw,d["page_only"])
        y=check(end,d["issued"])
        assert y==ids[z]
        print("Page",res["page"],"index",z,"conflict",b,"exempt",d["exempt"],"page-only",a,"issued",y)
    print("Window",w,"IDs",len(ids),"conflicts",hits)
assert total==items["generated_ids"]
print("Checked",total,"generated IDs and four final decisions")
