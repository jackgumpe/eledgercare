"""One-call intervention and auditable decisions. No torch or model imports."""
from contextlib import contextmanager
import json
import math
from pathlib import Path
from struct import unpack
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"WP-0114"
sys.path.insert(0,str(PREV))
from rules114 import (N, PAGE, EOS, SCHEDULE, SLOTS, GROUPS, POLICIES, SUITE, PRIOR,
                      PLAN, digest, expected, leaders, need, prefix_hash, reference_path,
                      references, suppress, unwrap, wrap)
import rules114 as old

KEY = "_uocr_no_repeat_ngram"
SPACE = 223


def targets(row, ids):
    """First record is always the historical decision. Second is on the new prefix."""
    first = expected(row,ids)
    if row[0]==2:
        return [first]
    _,_,i,j,b,_ = row
    h = ids[:j]+[SPACE]
    matches = [k for k in range(max(0,j+1-1024)+34,j+1) if h[k-34:k]==h[-34:]]
    need(b==SPACE and matches==[i+1] and ids[i+1] not in (EOS,SPACE), "next conflict")
    return [first,dict(prefix=prefix_hash(h),earlier=i+1,position=j+1,
                       excluded=ids[i+1],state=dict(marker_cum=1,scanned=j+1,page_len=j))]


@contextmanager
def intervene(scope, row, ids):
    """The caller is a single resident worker. Restore before entering the target guard."""
    j = targets(row,ids)[0]["position"]
    original = scope[KEY]
    if row[0]==2:
        yield
        need(scope[KEY] is original,"control changed")
        return

    def once(logits, gen_ids, ngram_size, window_size, whitelist):
        need(scope[KEY] is once and len(gen_ids)<=j and (ngram_size,window_size)==(35,1024)
             and whitelist==set(),"unexpected guard call")
        if len(gen_ids)==j:
            need(gen_ids==ids[:j],"wrong live prefix")
            scope[KEY] = original
            whitelist = {SPACE}
        return original(logits,gen_ids,ngram_size,window_size,whitelist)

    scope[KEY] = once
    try:
        yield
        # A short return must reach persistence. verify and evaluate reject missed targets.
    finally:
        scope[KEY] = original


def evaluate(row, ids, trace):
    historical = json.loads(reference_path(row).read_bytes())["token_ids"]
    specs = targets(row,historical)
    w,p,_,j,b,y = row
    changed = w!=2
    prior = json.loads((PREV/f"evidence/scores-w{w:02}.json").read_bytes())
    old.evaluate(row,historical,prior)
    need(trace["calls"]==[len(ids)+1]*2 and trace["exceptions"]==([j] if changed else [])
         and ids[:j]==historical[:j] and (changed or ids==historical) and EOS not in ids
         and len(trace["observations"])==len(specs),"trajectory")
    results = []
    for k,(spec,record) in enumerate(zip(specs,trace["observations"],strict=True)):
        z = spec["position"]
        exempt = changed and k==0
        need(record["target"]==spec and len(ids)>z and prefix_hash(ids[:z])==spec["prefix"]
             and set(record["vectors"])=={"before","repeat","page"},"decision binding")
        raw,mid,final = [unwrap(record["vectors"][s]) for s in ("before","repeat","page")]
        if k==0:
            need(raw==unwrap(prior["vectors"]["before"]),"raw score drift")
        v = unpack(f"<{N}f",raw)
        deny = spec["excluded"]
        need(all(map(math.isfinite,v)) and mid==(raw if exempt else suppress(raw,deny))
             and final==suppress(mid,EOS),"wrong mask")
        free = leaders(v,{EOS})
        chosen = leaders(unpack(f"<{N}f",final))
        need(chosen["token"]==ids[z] and (k or ids[z]==(SPACE if changed else y)),
             "emission linkage")
        results.append(dict(position=z,conflict=deny,exempt=exempt,page_only=free,
                            issued=chosen,conflict_score=v[deny]))
    return dict(window=w,page=p,count=len(ids),stock=y,decisions=results)
