"""Document-level stock and component comparisons, Linux schedule and evidence contracts."""
from importlib import import_module
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,74,77)]
from audit import GIB, PAGE, read, require
from inputs import prompt, render, FILES, CASES, PLAN, DOC, TRUTH, PDF_HASH, TRUTH_HASH
sys.path.insert(0,str(HERE))
sys.path.append(str(HERE.parent))
prior = import_module("WP-0077.series")
# Required by the existing WP-0077 isolate module at import.
LOCAL, verify_local, VISITS = prior.LOCAL, prior.verify_local, prior.VISITS
check_fixtures, check_cutoff, refresh = prior.check_fixtures, prior.check_cutoff, prior.refresh

from audit import sha
from statistics import median
from fixture import material

REQUEST = prior.REQUEST
COMPARATORS = ("A","R","E")
PAIRS = tuple(order.replace("A",ref) for ref in COMPARATORS for order in REQUEST)
DOCUMENTS = "".join(PAIRS)
WIDTH = len(CASES)
GROUP = 2*len(REQUEST)
SUITE = 22800

DEPTH = 12
SCHEDULE = [["warm","W"]]+[[c,m] for m in DOCUMENTS for c in CASES]


SLOTS = len(SCHEDULE)


def sources():
    doc,text = material()
    require(DOC.read_bytes()==doc and TRUTH.read_bytes()==text and
            sha(doc)==PDF_HASH and sha(text)==TRUTH_HASH, "source identity")
    return dict(pdf=PDF_HASH,truth=TRUTH_HASH)


def check_trace(t,slot,ids):
    case,arm = SCHEDULE[slot]
    n = len(ids)
    require(slot>0 and [t["case"],t["arm"]]==[case,arm] and t["slot"]==slot and
            t["restored"] and t["reset"] and t["native_prefill"] and t["skip"] is (arm in "BE")
            and t["reuse"] is (arm in "BR") and t["binding"]==[arm,arm],"arm")
    edges = t["choices"]
    require([x[1] for x in edges]==ids+[1] and [x[2] for x in edges]==list(range(n+1)) and
            all(0<a[0]<b[0] for a,b in zip(edges,edges[1:])),"choices")
    builds = refresh(len(prompt(case)),n)
    expected = [dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),
                     positions=builds,block_vectors=n) for i in range(DEPTH)]
    require(t["layers"]==(expected if arm in "BR" else []),"reuse coverage")
    require(len(prompt(case))==827 and ids.count(PAGE)==3 and ids[0]==PAGE,"three pages")
    require(len(t["prefill"])==2 and 0<t["prefill"][0]<t["prefill"][1]<edges[0][0],
            "input preparation clocks")


# WP-0077 rule on exactly eight pairs. Bound requests separately from documents.
def decide(orders, durations):
    """All comparisons use ns. Even-sample medians are exact binary halves or quarters here."""
    require(orders==REQUEST and len(durations)==2*len(orders)
            and all(type(t) is int and 0<t<=SUITE*10**9 for t in durations), "timing population")
    pairs, blocks = [], []
    for i,order in enumerate(orders):
        a,b = durations[2*i:2*i+2]
        if order=="BA":
            a,b = b,a
        pairs.append(dict(order=order, A=a, B=b, d=a-b, pct=100*(a-b)/a))
        if i%2:
            group = {p["order"]:p["d"] for p in pairs[-2:]}
            x,y = group["AB"],group["BA"]
            blocks.append(dict(AB=x, BA=y, q=(x+y)/2, r=(x-y)/2))
    q = [b["q"] for b in blocks]
    m = median(q)
    v = median(abs(x-m) for x in q)
    o = median(abs(b["r"]) for b in blocks)
    need = 7
    by_order = {k:[p["d"] for p in pairs if p["order"]==k] for k in ("AB","BA")}
    def screen(sign):
        counts = {k:sum(sign*d>0 for d in vals) for k,vals in by_order.items()}
        win = sum(counts.values())>=need and min(counts.values())>=len(q)-1
        positive = all(sign*x>0 for x in q)
        margin = sign*m>2*max(v,o)
        return dict(counts=counts, wins=win, blocks=positive, margin=margin,
                    passed=win and positive and margin)
    faster, slower = screen(1), screen(-1)
    return dict(advance=faster["passed"], slowdown=slower["passed"],
                faster=faster, slower=slower, m=m, V=v, O=o, hurdle=2*max(v,o),
                pairs=pairs, blocks=blocks,
                totals={k:sum(p[k] for p in pairs) for k in ("A","B","d")},
                median={k:median(p[k] for p in pairs) for k in ("A","B","d","pct")},
                order_medians={k:median(vals) for k,vals in by_order.items()})


if __name__=="__main__":
    import json
    sources()
    data = {}
    for name in FILES:
        images, data[name] = render(name)
        for image in images:
            image.close()
    print(json.dumps(data,indent=2))
