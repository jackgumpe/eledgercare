"""Build a local self-contained HTML reader from frozen observations."""
from pathlib import Path
import json
import hashlib

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"/"WP-0111"
E=R/"evidence"
def get(i):
    return json.loads((E/f"trial-{i}.json").read_bytes())
s=json.loads((C/"summary.json").read_bytes())
assert s["matched_windows"]==96 and s["qualification"]["words"]==2208588800
doc=get(37)["document"]
q=s["qualification"]
hist=[[a+b for a,b in zip(x,y,strict=True)] for x,y in
      zip(s["routes"]["w09"]["per_layer"],s["routes"]["w02"]["per_layer"],strict=True)]
assert len(hist)==11 and all(sum(row)==1399 for row in hist)
model=dict(pin="49ee6ac32205ae1269a1d784d264d49c96736121"[:12],layers=q["layers"],clocks=s["clocks"],coverage=hist,
           residence=[q["memory"]]+[p["banks"] for p in s["passes"] if p["banks"]],
           peaks=[max(get(i)["peak"] for i in range(9,22))]+[
               p["peak_reserved"] for p in s["passes"] if p["banks"]],
           keys=[r["case"] for r in doc["windows"]],tokens=[r["tokens"] for r in doc["windows"]])
assert len(model["residence"])==len(model["peaks"])==3
payload=json.dumps(model,sort_keys=True,separators=(",",":"))
assert "<" not in payload
html=(C/"explorer.template").read_text().replace("__PAYLOAD__",payload)
(R/"explorer.html").write_text(html)
print(hashlib.sha256(html.encode()).hexdigest(),"explorer.html")
