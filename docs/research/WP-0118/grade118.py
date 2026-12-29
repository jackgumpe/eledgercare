"""Strict, per-occurrence scoring. Count failed and non-triggering pages."""
from collections import Counter
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/"WP-0115")]
import probe118 as p
import recovery115 as prev
import layout118


def dense(row, spans):
    """One title, 22 two-line orders and a footer. Compare to printed origins, not fitted OCR."""
    lines = row["lines"]
    blocks = [[lines[0]]]+[lines[k:k+2] for k in range(1,45,2)]+[[lines[-1]]]
    offsets = []
    for group, span in zip(blocks,spans):
        x,y,r,b = span["bbox"]
        l = group[0]
        delta = [round(x-l[2],3),round(y-(l[3]-.8*l[1]),3),round(b-(group[-1][3]+.25*group[-1][1]),3)]
        literal = " ".join(span["text"].split())==" ".join(a[0] for a in group)
        offsets.append(dict(delta_pt=delta,ok=literal and max(map(abs,delta))<=8))
    return dict(ok=len(spans)==len(blocks)==24 and all(x["ok"] for x in offsets),rows=offsets)


def one(case, row, raw):
    summary = prev.page_score(row,raw)
    spans = [] if summary["failure"] else prev.reader.visible_page(raw,[792,1224])["spans"]
    geometry = dense(row,spans) if case=="w62" else layout118.assess(row,spans)
    level = re.match(r"<PAGE><BLOCK>title(<LEVEL\d+>)?",raw)
    return dict(summary,geometry=geometry,title=(level[0] if level else None),
                passed=summary["ok"] and geometry["ok"])


def score(row, out, trace, inputs):
    case, arm = row
    prev.raw113.source.validate(out,case,inputs)
    history = out["token_ids"]
    loop = prev.token_loop(history)
    truth = prev.TRUTH if case=="w62" else p.read(HERE/"truth.json")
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


def against(stock, proposed):
    changes = []
    for a,b in zip(stock["pages"],proposed["pages"],strict=True):
        same = len(a["boxes"])==len(b["boxes"])>0
        delta = [[round(y-x,3) for x,y in zip(u,v,strict=True)]
                 for u,v in zip(a["boxes"],b["boxes"])] if same else None
        changes.append(dict(page=a["page"],title_changed=a["title"]!=b["title"],
                            lost_pass=a["passed"] and not b["passed"],edge_deltas_pt=delta))
    return changes


def short(result):
    t = result["totals"]
    return dict(case=result["case"],arm=result["arm"],passed=result["passed"],count=result["count"],
                lines=t["lines"],orders=t["ids"],repetitions=result["pairs"],
                pages=[dict(page=v["page"],strict_error=v["failure"],text=v["ok"],
                    title=v["title"],registered=v["geometry"]["ok"],overlap=v["vertical_overlap_after"],
                    band=v["geometry"].get("following_band"),passed=v["passed"]) for v in result["pages"]],
                loop=result["loop"],events=result["events"])
