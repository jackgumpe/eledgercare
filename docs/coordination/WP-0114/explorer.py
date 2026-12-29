"""Publish the measured scores for a small, offline comparison. No alternate decoding."""
import json
from pathlib import Path

here=Path(__file__).resolve().parent
prior=here.parents[1]/"research/WP-0113"
rd=prior.parent/"WP-0114"
pieces=json.loads((prior/"fragments.json").read_bytes())["parts"]
hits=json.loads((here/"boundary.json").read_bytes())["matches"]
rows=json.loads((here/"summary.json").read_bytes())["replays"]
cases=[]
for hit,row in zip(hits,rows,strict=True):
    assert row["page"]==hit["page"] and row["position"]==hit["position"]
    ids=(row["page_only"]["token"],row["page_only"]["runner"],row["denied"])
    values=(row["page_only"]["score"],row["page_only"]["next_score"],row["denied_score"])
    scores=dict(zip(ids,values))
    options=[dict(token=k,text=pieces[str(k)],score=v) for k,v in scores.items()]
    assert max(scores,key=scores.get)==row["page_only"]["token"]
    kept=[k for k in scores if k!=row["denied"]]
    assert max(kept,key=scores.get)==row["native"]["token"]
    cases.append(dict(page=row["page"],order=hit["order"],position=row["position"],
                      n=len(hit["content"]),prefix=hit["prefix"],denied=row["denied"],
                      options=options,actual=row["native"]["token"],free=row["page_only"]["token"]))
packed=json.dumps(cases,ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")
template=(here/"explorer.template").read_text()
assert template.count("__DATA__")==1
(rd/"explorer.html").write_text(template.replace("__DATA__",packed))
