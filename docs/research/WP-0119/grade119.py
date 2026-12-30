"""Strict, per-occurrence scoring. Count failed and non-triggering pages."""
from collections import Counter
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/"WP-0115")]
import probe119 as p
from grade118 import against, short
import recovery115 as prev
import layout119


def one(case, row, raw):
    summary = prev.page_score(row,raw)
    spans = [] if summary["failure"] else prev.reader.visible_page(raw,[792,1224])["spans"]
    geometry = layout119.assess(row,spans)
    level = re.match(r"<PAGE><BLOCK>title(<LEVEL\d+>)?",raw)
    return dict(summary,geometry=geometry,title=(level[0] if level else None),
                passed=summary["ok"] and geometry["ok"])


def score(row, out, trace, inputs):
    case, arm = row
    prev.raw113.source.validate(out,case,inputs)
    history = out["token_ids"]
    loop = prev.token_loop(history)
    truth = p.read(HERE/"truth.json")
    pages = [one(case,truth[v["source_page"]-1],v["raw"]) for v in out["parsed"]]
    pairs = prev.duplicate_pairs(pages)
    complete = all(r["retained_pages"]==r["expected_pages"] for r in pairs.values())
    totals = {}
    for k in ("lines","ids"):
        t = {f:sum(len(page[k][f]) for page in pages) for f in ("expected","missing","extra")}
        totals[k] = dict(t,matched=t["expected"]-t["missing"])
    events = []
    for e in trace["events"]:
        d = e["decision"]
        j = e["position"]
        changes = d["native"]!=d["choice"]
        after = history[j+1:j+2] if changes else []
        events.append(dict(position=j,page=pages[history[:j].count(p.PAGE)-1]["page"],
                           blocked=d["blocked"],free=d["free"],native=d["native"],
                           choice=d["choice"],rank=d.get("rank"),reason=d["reason"],
                           follow=e["follow"],displaced=e["displaced"],next_id=after))
    result = dict(case=case,arm=arm,pages=pages,totals=totals,pairs=pairs,events=events,
                  count=out["count"],loop=loop,stopped=out["stop"]=="stop")
    return dict(result,passed=complete and loop is None and all(page["passed"] for page in pages))



def paired(i,control,trial,control_trace,trace,gate):
    """A shared prefix ends when a different ID is issued. Never conflate two later histories."""
    ids = trial["token_ids"]
    h = control["token_ids"]
    j = next((k for k,(x,y) in enumerate(zip(ids,h)) if x!=y),min(len(h),len(ids)))
    a = {e["position"]:e for e in control_trace["events"]}
    b = {e["position"]:e for e in trace["events"]}
    shared = [k for k in a if k<=j]
    identical = shared==[k for k in b if k<=j] and all(
        all(a[k][key]==b[k][key] for key in ("raw","prefix","repeat","page")) for k in shared)
    edits = [k for k,e in b.items() if e["decision"]["native"]!=e["decision"]["choice"]]
    linked = identical and (j==edits[0] if edits else trial==control)
    target = gate["position"]
    result = dict(common_ids=j,identical_shared_scores=identical,linked=linked,same_output=trial==control,
                  target_shared=linked and target<=j,target=target,changes=edits)
    if not linked or not edits or edits[0]!=target:
        return result
    d = b[target]["decision"]
    follow = b[target+1]
    old = gate["prior_id"]
    values = p.scores(p.unwrap(follow["raw"]))
    f = follow["decision"]
    if p.SCHEDULE[i][1]=="A":
        p.need(old in f["blocked"] and d["choice"]==223,"shifted match")
    result["next"] = dict(blocked=f["blocked"],free=f["free"],chosen=f["choice"],
        old=old,old_score=values[old],free_score=values[f["free"]],displaced=follow["displaced"],
        old_won_before_ban=old==f["free"])
    return result
