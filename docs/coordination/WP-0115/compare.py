"""Summarize score receipts, later pages and raw geometry without editing output."""
from pathlib import Path
import json

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
read=lambda path:json.loads(path.read_bytes())
x=read(C/"recovery.json")
parts=read(C/"pieces.json")["parts"]
rows=[]
for row in read(C/"summary.json")["replays"]:
    w=row["window"]
    f=f"evidence/output-w{w:02}.json"
    a,b=[read(R/sub/f) for sub in ("WP-0114","WP-0115")]
    z=row["decisions"][0]["position"]
    eq=[u["raw"]==v["raw"] for u,v in zip(a["parsed"],b["parsed"],strict=True)]
    def header(sample):
        raw=sample["raw"]
        prefix="".join(parts[str(t)] for t in sample["token_ids"][:z])
        start=prefix.rindex("<BLOCK>")
        return raw[start:].split("<FORK>")[0].split("<BLOCK>")[1]
    def split(sample):
        return [i for i,k in enumerate(sample["token_ids"]) if k==128827]+[sample["count"]]
    def lengths(sample):
        p=split(sample)
        return [b-a for a,b in zip(p,p[1:])]
    def payload(sample):
        return [v.split("<FORK>",1)[-1].strip() for v in sample["raw"].split("<BLOCK>") if "<FORK>" in v]
    target=row["decisions"][-1]
    p=target["page_only"]
    rows.append(dict(window=w,page=row["page"],raw_identical=eq,
                     payload_identical=payload(a)==payload(b),prior=header(a),current=header(b),
                     dispatch_index=z,prior_lengths=lengths(a),current_lengths=lengths(b),
                     old_coordinate=parts[str(target["conflict"])],
                     chosen=parts[str(target["issued"]["token"])],
                     chosen_score=target["issued"]["score"],old_score=target["conflict_score"],
                     coordinate_gap=target["issued"]["score"]-target["conflict_score"],
                     coordinate_rule_changed_winner=p["token"]!=target["issued"]["token"]))
def stats(d):
    return dict(failed=d["failed_pages"],accepted=12-len(d["failed_pages"]),ids=d["ids"],
                lines=d["lines"],box_count=sum(len(p["boxes"]) for p in d["pages"]),
                overlap_count=sum(len(p["vertical_overlap_after"]) for p in d["pages"]),
                tops_increasing=sum(p["tops_increasing"] for p in d["pages"]),
                duplicate_occurrences=d["retained_duplicate_occurrences"],
                token_loop_windows=d["token_loop_windows"],raw_repeat_pages=d["raw_repeat_pages"])
print(json.dumps(dict(recovered=x["recovered"],control_byte_exact=x["control_byte_exact"],
                      archive=stats(x["archive"]),candidate=stats(x["candidate"]),
                      duplicates=x["candidate"]["duplicates"],windows=rows),indent=2))
