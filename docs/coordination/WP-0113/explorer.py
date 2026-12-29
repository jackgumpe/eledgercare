"""Build one standalone report with a local copy of the synthetic text and timings."""
from pathlib import Path
import json
import re

co=Path(__file__).resolve().parent
rd=co.parents[1]/"research/WP-0113"
read=lambda p:json.loads(p.read_bytes())
summary=read(co/"summary.json")
trace=read(co/"mechanism.json")
raw=read(rd/"raw-evidence/document-0.json")["pages"]
truth=read(rd/"truth.json")
clocks=summary["clocks"]["arms"]
failed={x["page"] for x in summary["rejected"]}
guards={x["page"]:x for x in trace["conflicts"]}
windows=[]
for j in range(64):
    a,b=(clocks[k][f"w{j+1:02}"] for k in ("stock","all"))
    windows.append(dict(a=a["mean_s"],b=b["mean_s"],
                        runs=[n/1e9 for n in a["elapsed_ns"][:1]+b["elapsed_ns"]+a["elapsed_ns"][1:]],
                        tokens=summary["passes"][0]["observations"]["lengths"][j]))
pages=[]
for i,(ref,got) in enumerate(zip(truth,raw,strict=True),1):
    assert ref["page"]==got["source_page"]==i
    text=[line[0] for line in ref["lines"]]
    fields=[field.strip() for field in re.findall("<FORK>([^<]*)",got["raw"])]
    assert " ".join(" ".join(fields).split())==" ".join(text)
    pages.append(dict(label=ref["label"],lines=text,raw=got["raw"],failed=i in failed,guard=guards.get(i)))
assert len(pages)==192 and len(windows)==64
data=json.dumps(dict(w=windows,p=pages),separators=(",",":"),ensure_ascii=True).replace("<",r"\u003c")
template=(co/"explorer.template").read_text()
assert template.count("__DATA__")==1
(rd/"explorer.html").write_text(template.replace("__DATA__",data))
