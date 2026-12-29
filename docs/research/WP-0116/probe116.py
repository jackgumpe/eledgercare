"""Observe the page 186 choice. Only the earlier WP-0115 exception is active."""
from pathlib import Path
import json
import math
from struct import unpack
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"WP-0115"
sys.path.insert(0,str(PREV))
import rules115 as parent
import tap115
from rules115 import (N, PAGE, EOS, PRIOR, PLAN, KEY, SPACE, digest, intervene,
                      leaders, need, prefix_hash, reference_path, suppress, unwrap, wrap)

SCHEDULE = [[62,184,822,864,223,59799]]
SLOTS, POLICIES, GROUPS, SUITE = 1, "S", {"S":[0]}, 1200
ROW, = SCHEDULE
LATE, EARLIER, COMMA = 1995, 1909, 14
OUTPUT = PREV/"evidence/output-w62.json"
SCORES = PREV/"evidence/scores-w62.json"
PINS = ["ab265f242c3362d51a826a01eb240f72ae2141a176380e23a057250a9fead7bf",
        "e3251cadedc7f9b34b1a100fca5d7127f5660d54f30f6ba33f984309ada6e1bc"]


def references():
    prior = [digest(p.read_bytes()) for p in (OUTPUT,SCORES)]
    need(prior==PINS,"WP-0115 comparator")
    return prior+[digest(reference_path(ROW).read_bytes())]


def history():
    references()
    return json.loads(OUTPUT.read_bytes())["token_ids"]


def target(ids):
    h = ids[:LATE]
    matches = [k for k in range(max(0,LATE-1024)+34,LATE) if h[k-34:k]==h[-34:]]
    markers = [k for k,v in enumerate(h) if v==PAGE]
    need(len(ids)==2888 and ids[864:866]==[SPACE,32718] and ids[LATE]==COMMA and
         markers==[0,962,1924] and matches==[EARLIER] and ids[EARLIER]==SPACE,
         "page 186 decision")
    return dict(position=LATE,prefix=prefix_hash(h),earlier=EARLIER,excluded=SPACE,
                emitted=COMMA,state=dict(marker_cum=3,scanned=LATE,page_len=70))


class Capture(tap115.Capture):
    def __init__(self,repeat,page,row,ids,device="cuda:0"):
        # Keep both earlier observations on page 184 and add one read-only snapshot.
        need(row==ROW,"unexpected window")
        super().__init__(repeat,page,row,ids,device)
        self.targets[LATE] = target(history())


def compare(vectors):
    need(set(vectors)=={"before","repeat","page"},"capture coverage")
    before,mid,final=[unwrap(vectors[k]) for k in ("before","repeat","page")]
    values=unpack(f"<{N}f",before)
    need(all(map(math.isfinite,values)),"nonfinite score")
    need(mid==suppress(before,SPACE) and final==mid,"late guard delta")
    free=leaders(values)
    issued=leaders(unpack(f"<{N}f",final))
    gap=values[SPACE]-values[COMMA]
    need(issued["token"]==COMMA and free["token"]==(SPACE if gap>0 else COMMA),
         "late winner")
    return dict(space=values[SPACE],comma=values[COMMA],gap=gap,changed=gap>0,
                unrestricted=free,native=issued,
                outcome="displaced space" if gap>0 else "comma preferred" if gap<0 else "tie retained")


def evaluate(row,ids,trace):
    need(row==ROW and ids==history(),"replayed token IDs")
    records=trace["observations"]
    need(len(records)==3 and records[-1]["target"]==target(ids),"late prefix")
    old=json.loads(SCORES.read_bytes())
    controls=dict(trace,observations=records[:2])
    need(controls==old,"earlier score or guard drift")
    parent.evaluate(row,ids,controls)
    return dict(window=62,page=186,position=LATE,earlier=EARLIER,count=len(ids),
                **compare(records[-1]["vectors"]))


def retain(directory,row,out,tap,inputs):
    from raw113 import source
    from audit import publish, encode

    try:
        out["parsed"]=source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"]=None
    h=publish(directory/"output-w62.json",out)
    trace=tap.snapshot()
    obs=publish(directory/"scores-w62.json",trace)
    # Preserve both returned records before checking page counts, scores or equality.
    source.validate(out,"w62",inputs)
    tap.verify(out["count"])
    need(encode(out)==OUTPUT.read_bytes(),"replay byte drift")
    return h,obs,evaluate(row,out["token_ids"],trace)
