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
D = C.parents[1]/"research/WP-0114/evidence"
P = D.parents[1]/"WP-0113"
read = lambda p: json.loads(p.read_bytes())
items = read(C/"summary.json")
matches = read(C/"boundary.json")["matches"]
conflicts = read(C.parent/"WP-0113/mechanism.json")["conflicts"]
assert len(matches)==len(conflicts)==len(items["replays"])==4
assert [x["page"] for x in matches]==[4,67,124,184]
assert [x["window"] for x in matches]==[2,23,42,62]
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
for i,(x,hit,res) in enumerate(zip(matches,conflicts,items["replays"],strict=True)):
    assert all(x[k]==v for k,v in hit.items())
    window=x["window"]
    out=D/f"output-w{window:02}.json"
    assert all(out.read_bytes()==(P/f"raw-evidence/output-{d}-{window-1}.json").read_bytes() for d in range(4))
    scores=D/f"scores-w{window:02}.json"
    trial=read(D/f"trial-{i}.json")
    assert hashlib.sha256(scores.read_bytes()).hexdigest()==trial["scores"]
    assert hashlib.sha256(out.read_bytes()).hexdigest()==trial["output"]
    score=read(scores)
    ids=read(out)["token_ids"]
    assert score["calls"]==[len(ids)+1]*2
    total+=len(ids)
    j=x["position"]
    prefix=ids[:j]
    assert hashlib.sha256(b"".join(struct.pack("<I",t) for t in prefix)).hexdigest()==score["target"]["prefix"]
    assert prefix.count(128827)==1 and prefix[0]==128827 and j<20000
    # Form literal n-grams and collect all 35th IDs with the right preceding 34.
    seq=[prefix[k:k+35] for k in range(max(0,j-1024),j-34)]
    excluded=[s[-1] for s in seq if s[:-1]==prefix[-34:]]
    b,=excluded
    assert b==x["excluded_id"] and b==ids[x["earlier"]]
    if b==223:
        # Position i+1 directly follows the earlier identical suffix and its space.
        # This checks an observed earlier token only, without extending the replay.
        prior=x["earlier"]+1
        assert prefix[prior]=={67:22741,124:28455,184:30802}[x["page"]]
        assert prior-35>=max(0,j+1-1024) and prior<j+1
        assert prefix[prior-35:prior-1]==prefix[-34:] and prefix[prior-1]==223
        fragment=read(P/"fragments.json")["parts"][str(prefix[prior])]
        assert fragment=={67:"434",124:"638",184:"842"}[x["page"]]
        print("Earlier row coordinate following the recorded space",fragment)
    raw,repeat,page=(numbers(score["vectors"][k]) for k in ("before","repeat","page"))
    assert all(map(math.isfinite,raw))
    assert [k for k,v in enumerate(raw) if v!=repeat[k]]==[b] and repeat[b]==-math.inf
    assert [k for k,v in enumerate(repeat) if v!=page[k]]==[1] and page[1]==-math.inf
    check(raw,res["before"])
    raw[1]=-math.inf
    a=check(raw,res["page_only"])
    y=check(page,res["native"])
    assert y==ids[j]==x["emitted_id"]==res["chosen"] and b==res["denied"]
    assert (a!=y)==res["changed"] and res["gap"]==raw[b]-raw[y] and res["denied_score"]==raw[b]
    assert a==(b if (raw[b],-b)>(raw[y],-y) else y)
    print(f'Page {x["page"]} at {j}, repeat excluded {b}, page alone {a}, both {y}, signed gap {raw[b]-raw[y]:g}')
assert total==items["matched_tokens"]==11562
print("Verified 12 full vectors and four complete outputs against all prior passes")
