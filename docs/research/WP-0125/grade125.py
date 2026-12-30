"""Keep WP-0118 grading. Only the truth file and obsolete band diagnostic differ."""
from grade118 import prev,one,p,short
from pathlib import Path
HERE=Path(__file__).resolve().parent

def score(row, out, trace, inputs):
    case, arm = row
    prev.raw113.source.validate(out,case,inputs)
    history = out["token_ids"]
    loop = prev.token_loop(history)
    truth = p.read((p.HERE if case=="prior" else HERE)/"truth.json")
    pages = [one(case,truth[v["source_page"]-1],v["raw"]) for v in out["parsed"]]
    if case!="prior":
        for page in pages:
            page["geometry"].pop("following_band",None)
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
    return dict(result,passed=out["stop"]=="stop" and complete and loop is None and all(page["passed"] for page in pages))
