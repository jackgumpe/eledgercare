"""Independent reconstruction from raw files without importing the replay probe."""
from array import array
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
from struct import pack
import sys
import zlib

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
D=R/"WP-0116/evidence"
A=R/"WP-0115/evidence"
read=lambda f:json.loads(f.read_bytes())
digest=lambda b:sha256(b).hexdigest()
assert sys.byteorder=="little"
assert (D/"output-w62.json").read_bytes()==(A/"output-w62.json").read_bytes()
out=read(D/"output-w62.json")
trace=read(D/"scores-w62.json")
prior=read(A/"scores-w62.json")
assert dict(trace,observations=trace["observations"][:2])==prior
assert len(trace["observations"])==3 and trace["exceptions"]==[864]
ids=out["token_ids"]
assert trace["calls"]==[2889,2889] and len(ids)==2888 and out["stop"]=="stop"
parts=read(C.parent/"WP-0115/pieces.json")["parts"]
assert "".join(parts[str(k)] for k in ids)==out["raw"]
assert "text[56,, 107, 624, 140]<FORK>Order 702" in out["parsed"][2]["raw"]
assert [j for j,v in enumerate(ids) if v==128827]==[0,962,1924]
assert ids[864]==223 and ids[1995]==14

# Rebuild actual completed 35-grams including the terminal decision.
seen={}
hits={}
for j,choice in enumerate(ids+[1]):
    if j<34:
        continue
    key=tuple(ids[j-34:j])
    active=[(i,t) for i,t in seen.get(key,[]) if j-i<=990]
    if active:
        hits[j]=active
    assert choice not in [t for _,t in active] or (j,choice)==(864,223)
    seen.setdefault(key,[]).append((j,choice))
assert hits=={864:[(822,223)],865:[(823,30802)],1995:[(1909,223)]}
assert ids[1875:1909]==ids[1961:1995]
print("All 2888 IDs, stop, earlier observations and three repeat matches agree.")


def vector(obj):
    data=zlib.decompress(b64decode(obj["zlib_b64"],validate=True))
    assert len(data)==129280*4 and digest(data)==obj["sha256"]
    scores=array("f")
    scores.frombytes(data)
    return scores


def rank(a):
    v=max(a)
    token=a.index(v)
    others=array("f",a)
    others[token]=-math.inf
    second=max(others)
    return dict(score=v,token=token,runner=others.index(second),next_score=second,
                ties=a.count(v),margin=v-second)


for z,d in zip([864,865,1995],trace["observations"],strict=True):
    t=d["target"]
    assert t["position"]==z and t["prefix"]==digest(pack("<"+"I"*z,*ids[:z]))
    markers=[k for k in range(z) if ids[k]==128827]
    assert t["state"]==dict(scanned=z,page_len=z-markers[-1]-1,marker_cum=len(markers))
    raw,mid,end=[vector(d["vectors"][k]) for k in ("before","repeat","page")]
    assert all(map(math.isfinite,raw))
    wanted=array("f",raw)
    if z!=864:
        wanted[hits[z][0][1]]=-math.inf
    assert wanted.tobytes()==mid.tobytes()
    if len(markers)<3:
        wanted[1]=-math.inf
    assert wanted.tobytes()==end.tobytes()
    assert rank(end)["token"]==ids[z]
    print("Index",z,"raw",rank(raw)["token"],"actual",ids[z],"page length",t["state"]["page_len"])

s=read(C/"summary.json")["replays"][0]
assert s["native"]==rank(end) and s["unrestricted"]==rank(raw)
delta=raw[223]-raw[14]
assert s["space"]==raw[223] and s["comma"]==raw[14] and s["gap"]==delta
assert s["changed"]==(delta>0)==(rank(raw)["token"]==223)
print("Space",raw[223],"comma",raw[14],"difference",delta,"in logit units")
print("Full page mask unchanged. Pre-mask best and runner-up",rank(raw))
print("After the repeat rule",rank(end))
