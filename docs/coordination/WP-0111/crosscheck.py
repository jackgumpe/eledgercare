"""Independent arithmetic using only serialized records and standard Python."""
from hashlib import sha256
from pathlib import Path
import json
from fractions import Fraction

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
D=R/"WP-0111/evidence"
B=R/"WP-0086/evidence"
def get(i):
    path=D/f"trial-{i}.json"
    valid=json.loads((D/f"valid-{i}.json").read_bytes())
    assert valid["difference"] is None and valid["slot"]==i
    assert sha256(path.read_bytes()).hexdigest()==valid["sha256"]
    return json.loads(path.read_bytes())

assert sorted(int(x.stem[6:]) for x in D.glob("trial-*.json"))==list(range(118))
summary=json.loads((C/"summary.json").read_bytes())
old=json.loads((R/"WP-0105/evidence/trial-6.json").read_bytes())["cases"]
widths={}
for i in range(10):
    r=get(i)
    if i in (2,5):
        case=r["design"][0]
        route=(D/f"routes-{case}.json").read_bytes()
        assert r["ledger"]==sha256(route).hexdigest()
        cap=json.loads(route)
        prev=json.loads((R/f"WP-0105/evidence/routes-{case}.json").read_bytes())
        assert all(cap[k]==v for k,v in prev.items()) and len(cap["layers"])==11
        assert len(cap["ids"])==11 and len(cap["ids"][0])==(246 if i==2 else 3223)
        for t,_,_,draft in r["rounds"]:
            widths[f"{case}-{t}"]=1+int(draft is not None)
    if i in (6,7,8):
        assert r["result"]["passed"]
for k in old:
    if k.startswith("forced-"):
        widths[k]=old[k]["rows"]
assert all(widths[k]==old[k]['rows'] for k in old) and set(widths)==set(old) and sum(k.startswith("forced-") for k in widths)==16
words=checks=0
for i in range(10,21):
    r=get(i)
    assert r["layer"]==i-9 and r["passed"] and r["first"] is None and r["cases"].keys()==old.keys()
    assert len(set(r["rejected"]))==6 and set(r["recovery"])==set(r["rejected"])
    assert all(len(lst)==6 and all(lst) for lst in r["recovery"].values())
    for k,entry in r["cases"].items():
        n=widths[k]
        assert (n==2)==("split" in entry)
        if i==10:assert entry["reference"]==old[k]["reference"]
        for mode in (["joint","split"] if n==2 else ["joint"]):
            assert entry[mode]==[entry["reference"],[0]*7]
            checks+=1
            words+=n*(4*6*896+6*1280+2*1280)
assert checks==38489 and words==2208588800==summary["qualification"]["words"]
q=get(21)
assert q["qualified"]==list(range(1,12))
assert q["snapshot"]["bank_bytes"]==11*64*3*1280*896*2 and q["snapshot"]["graph_count"]==22
print(checks,"seven-stage comparisons",words,"BF16 words",66,"invalid controls")

order=["stock","current","all","all","current","stock"]
panels={arm:[] for arm in order}
keys=[f"w{i:02d}" for i in range(1,17)]
last=experts=routers=0
for d,arm in enumerate(order):
    parts=[get(22+d*16+j) for j in range(16)]
    doc=parts[-1]["document"]
    assert doc["arm"]==arm and last<doc["start_ns"]<doc["end_ns"]
    assert (D/f"document-{d}.json").read_bytes()==(B/"document-0.json").read_bytes()
    mapped={}
    cursor=doc["start_ns"]
    n=0
    for j,(key,part) in enumerate(zip(keys,parts,strict=True)):
        w=part["window"]
        assert w==doc["windows"][j] and w["case"]==key
        assert cursor<=w["start_ns"]<w["end_ns"]<=doc["end_ns"]
        cursor=w["end_ns"]
        mapped[key]=w["end_ns"]-w["start_ns"]
        raw=(D/f"output-{d}-{j}.json").read_bytes()
        assert raw==(B/f"output-{j+1}.json").read_bytes() and w["output"]==sha256(raw).hexdigest()
        assert w["tokens"]==len(json.loads(raw)["token_ids"])
        n+=w["tokens"]
        if arm=="all":
            assert part["experts"]==dict(prompt=[j+1]*11,decode=[n]*11)
            experts+=w["tokens"]*11
        if arm!="stock":
            assert part["projection"]["counts"]==[n]*12
            routers+=part["projection"]["visits"]
    assert n==6105
    mapped.update(dense=mapped["w02"],other=sum(v for k,v in mapped.items() if k!="w02"),
                  total=doc["end_ns"]-doc["start_ns"])
    panels[arm].append(mapped)
    last=doc["end_ns"]
    print(d,arm,mapped["total"],"ns",n,"tokens")
assert experts==134310 and routers==293040
print("Identical stock records for all 96 windows and 6 joins",experts,"expert calls",routers,"router calls")
for a,b in (("stock","current"),("stock","all"),("current","all")):
    for key in panels[a][0]:
        ta,ua=(r[key] for r in panels[a])
        tb,ub=(r[key] for r in panels[b])
        x=Fraction(ta+ua,2)
        y=Fraction(tb+ub,2)
        h=max(abs(ta-ua),abs(tb-ub))
        label="unresolved"
        if x-y>h and ta>tb and ua>ub:label="faster"
        if y-x>h and ta<tb and ua<ub:label="slower"
        item=summary["clocks"]["comparisons"][f"{b}_vs_{a}"][key]
        assert item["mean_delta_ns"]==x-y and item["outcome"]==label
        assert item["span_ns"]==h and abs(item["reduction_pct"]-float(100*(1-y/x)))<1e-10
        for arm,avg in ((a,x),(b,y)):
            n=48 if key=="total" else 45 if key=="other" else 3
            row=summary["clocks"]["arms"][arm][key]
            assert row["mean_ns"]==avg and abs(row["seconds_per_page"]-float(avg/(n*10**9)))<1e-11
            assert abs(row["pages_per_minute"]-float(60*n*10**9/avg))<1e-10
    print(b,"vs",a,summary["clocks"]["comparisons"][f"{b}_vs_{a}"]["total"]["outcome"])
print("All 57 time decisions, means, rates and spreads reconstructed")
