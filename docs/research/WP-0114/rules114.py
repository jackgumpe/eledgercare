"""Four frozen stock decisions. Standard library, no model or torch imports."""
from base64 import b64decode, b64encode
from hashlib import sha256
import json
import math
from pathlib import Path
from struct import pack, unpack
import zlib

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"WP-0113"
PLAN = HERE.parents[1]/"coordination/WP-0113"
N = 129280
EOS, PAGE = 1, 128827
# window, page, prior continuation position, current position, excluded ID, emitted ID
SCHEDULE = [[2, 4, 195, 236, 11342, 17508], [23, 67, 405, 447, 223, 14],
            [42, 124, 614, 656, 223, 59799], [62, 184, 822, 864, 223, 59799]]
SLOTS = len(SCHEDULE)
GROUPS = {"S":list(range(SLOTS))}
POLICIES = "S"
SUITE = 1800


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(b):
    return sha256(b).hexdigest()


def reference_path(row):
    return PRIOR/f"raw-evidence/output-0-{row[0]-1}.json"


def references():
    return [digest(reference_path(row).read_bytes()) for row in SCHEDULE]


def prefix_hash(ids):
    return digest(pack(f"<{len(ids)}I",*ids))


def expected(row, ids):
    w, page, i, j, denied, actual = row
    h = ids[:j]
    matches = [k for k in range(max(0,j-1024)+34,j) if h[k-34:k]==h[-34:]]
    markers = [k for k,v in enumerate(h) if v==PAGE]
    need(row in SCHEDULE and len(ids)>j and matches==[i] and ids[i]==denied
         and ids[j]==actual and denied!=actual and EOS not in ids, "prefix linkage")
    need(markers==[0] and page==3*w-2 and j<20000, "page identity")
    return dict(prefix=prefix_hash(h), earlier=i, position=j, excluded=denied, emitted=actual,
                state=dict(marker_cum=1,scanned=j,page_len=j-1))


def wrap(data):
    need(type(data) is bytes and len(data)==4*N, "vector length")
    return dict(sha256=digest(data), zlib_b64=b64encode(zlib.compress(data)).decode("ascii"))


def unwrap(record):
    obj = zlib.decompressobj()
    raw = obj.decompress(b64decode(record["zlib_b64"],validate=True),4*N+1)
    need(obj.eof and not obj.unused_data and not obj.unconsumed_tail and
         len(raw)==4*N and digest(raw)==record["sha256"], "vector receipt")
    return raw


def suppress(raw, idx):
    start = 4*idx
    return raw[:start]+pack("<f",-math.inf)+raw[start+4:]


def leaders(scores, excluded=()):
    # Preserve first index for ties. Retain the runner-up even when its score ties.
    pairs = sorted(((x,k) for k,x in enumerate(scores) if k not in excluded),
                   key=lambda p:(-p[0],p[1]))
    first, second = pairs[:2]
    return dict(token=first[1],score=first[0],runner=second[1],next_score=second[0],
                margin=first[0]-second[0],ties=sum(x==first[0] for x,k in pairs))


def evaluate(row, ids, trace):
    spec = expected(row,ids)
    need(trace["target"]==spec and trace["calls"]==[len(ids)+1]*2, "observed history")
    need(set(trace["vectors"])=={"before","repeat","page"}, "capture coverage")
    before, repeat, page = [unwrap(trace["vectors"][k]) for k in ("before","repeat","page")]
    b, y = spec["excluded"],spec["emitted"]
    scores = unpack(f"<{N}f",before)
    need(all(map(math.isfinite,scores)), "nonfinite raw score")
    need(suppress(before,b)==repeat and suppress(repeat,EOS)==page, "guard delta")
    raw = leaders(scores)
    free = leaders(scores,{EOS})
    final = leaders(unpack(f"<{N}f",page))
    need(final["token"]==y and free["token"] in (b,y), "greedy linkage")
    gap = scores[b]-scores[y]
    outcome = ("unique change" if gap>0 else "already preferred" if gap<0 else
               "tie changed" if free["token"]!=y else "tie retained")
    return dict(window=row[0],page=row[1],position=row[3],denied=b,chosen=y,
                before=raw,page_only=free,native=final,denied_score=scores[b],
                gap=gap,changed=free["token"]!=y,outcome=outcome)
