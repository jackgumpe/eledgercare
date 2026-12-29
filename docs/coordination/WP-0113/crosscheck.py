"""Independent arithmetic using only serialized records and standard Python."""
from hashlib import sha256
from pathlib import Path
import json
from fractions import Fraction

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
D=R/"WP-0113/raw-evidence"
B=D
def get(i):
    path=D/f"trial-{i}.json"
    valid=json.loads((D/f"valid-{i}.json").read_bytes())
    assert valid["difference"] is None and valid["slot"]==i
    assert sha256(path.read_bytes()).hexdigest()==valid["sha256"]
    return json.loads(path.read_bytes())

assert sorted(int(x.stem[6:]) for x in D.glob("trial-*.json"))==list(range(278))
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

order=["stock","all","all","stock"]
panels={arm:[] for arm in order}
keys=[f"w{i:02d}" for i in range(1,65)]
last=experts=routers=0
for d,arm in enumerate(order):
    parts=[get(22+d*64+j) for j in range(64)]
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
        assert raw==(B/f"output-0-{j}.json").read_bytes() and w["output"]==sha256(raw).hexdigest()
        assert w["tokens"]==len(json.loads(raw)["token_ids"])
        n+=w["tokens"]
        if arm=="all":
            assert part["experts"]==dict(prompt=[j+1]*11,decode=[n]*11)
            experts+=w["tokens"]*11
        if arm!="stock":
            assert part["projection"]["counts"]==[n]*12
            routers+=part["projection"]["visits"]
    if d==0:
        tokens=n
    assert n==tokens
    durations=list(mapped.values())
    dense=sum(durations[k-1] for k in [2,23,42,62])
    wide=sum(durations[k-1] for k in [1,16,17,32,33,48,49,64])
    total=sum(durations)
    for i in range(4):
        mapped[f"q{i+1}"]=sum(durations[i*16:i*16+16])
    mapped.update(dense=dense,other=total-dense,expanded=wide,ordinary=total-dense-wide,
                  max=max(durations),p95=sorted(durations,reverse=True)[3],
                  tail=sum(durations[-2:]),total=doc["end_ns"]-doc["start_ns"])
    panels[arm].append(mapped)
    last=doc["end_ns"]
    print(d,arm,mapped["total"],"ns",n,"tokens")
assert experts==22*tokens and routers==24*tokens
print("Identical stock records for all 256 windows and 4 joins",experts,"expert calls",routers,"router calls")
for a,b in (("stock","all"),):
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
            n=dict(total=192,dense=12,other=180,expanded=24,ordinary=156,tail=6).get(key, 48 if key.startswith("q") else 3)
            row=summary["clocks"]["arms"][arm][key]
            assert row["mean_ns"]==avg and abs(row["seconds_per_page"]-float(avg/(n*10**9)))<1e-11
            assert abs(row["pages_per_minute"]-float(60*n*10**9/avg))<1e-10
    print(b,"vs",a,summary["clocks"]["comparisons"][f"{b}_vs_{a}"]["total"]["outcome"])
print("All 76 time decisions, means, rates and spreads reconstructed")

from collections import Counter
import re
def edits(x,y):
    # Diagonal band widens only when the bound is insufficient.
    if x==y:
        return 0
    bound=1+abs(len(x)-len(y))
    while True:
        row={j:j for j in range(min(bound,len(y))+1)}
        for i,t in enumerate(x,1):
            old,row=row,{}
            if i<=bound:
                row[0]=i
            for j in range(max(1,i-bound),1+min(i+bound,len(y))):
                row[j]=min(old.get(j,bound)+1,row.get(j-1,bound)+1,
                           old.get(j-1,bound+1)+(t!=y[j-1]))
        if row.get(len(y),bound+1)<=bound:
            return row[len(y)]
        bound*=2

truth=json.loads((R/"WP-0113/truth.json").read_bytes())
rows=json.loads((D/"document-0.json").read_bytes())["pages"]
score=summary["quality"]
import sys
sys.path.insert(0,str(D.parent))
import register113
rasters=json.loads((C/"rasters.json").read_bytes())
counts=Counter()
failures=[]
raw_exact=0
for i,(source,got) in enumerate(zip(truth,rows,strict=True),1):
    assert source["page"]==got["source_page"]==i
    txt=" ".join(k[0] for k in source["lines"])
    fields=re.findall(r"<FORK>([^<]*)",got["raw"])
    content=" ".join(" ".join(fields).split())
    raw_exact+=content==txt
    ref=rasters[source["case"]][(i-1)%3]
    assert ref["page"]==i
    try:
        parsed,=register113.reader.parse(got["raw"],[ref])
        read=" ".join(parsed["output"]["text"].split())
    except RuntimeError as error:
        failures.append(dict(page=i,reason=str(error)))
        read=""
    a,b=(re.findall("[a-z0-9]+",x.lower()) for x in (txt,read))
    num=[x for x in a if x.isdecimal()]
    seen=[x for x in b if x.isdecimal()]
    counts.update(words=len(a),edits=edits(a,b),expected_ids=len(num),actual_ids=len(seen),
                  missing_ids=(Counter(num)-Counter(seen)).total(),
                  extra_ids=(Counter(seen)-Counter(num)).total(),literal_pages=int(txt==read),
                  exact_pages=int(a==b),ids_in_order_pages=int(num==seen))
check=json.loads((C/"mechanism.json").read_bytes())
assert raw_exact==check["payload"]["metrics"]["literal_pages"]==192
assert [x["page"] for x in check["conflicts"] if x["excluded"]==" "]==[x["page"] for x in failures]
print(raw_exact,"exact field-text pages. Rejected by strict reader",failures)
assert failures==summary["rejected"]
assert all(score[k]==v for k,v in counts.items())
print("Independent page and occurrence counts",dict(counts))
sizes=[get(i)["window"]["tokens"] for i in range(22,86)]
for label in ["adjacent","fifo"]:
    pair=single=0
    queue=iter(sizes)
    left=right=0
    while True:
        if label=="fifo" or left==right==0:
            left=left or next(queue,0)
            right=right or next(queue,0)
        if left==right==0:
            break
        pair+=int(left>0 and right>0)
        single+=int(left==0 or right==0)
        left=max(0,left-1)
        right=max(0,right-1)
    assert dict(paired=pair,singletons=single,rounds=pair+single)==summary["clocks"]["schedules"][label]
    print(label,"by simulation",pair,"pairs",single,"singletons")
