"""One timing decision for weighting, a second for complete requests only after a local pass."""
from statistics import median
from audit import GIB, PAGE, read, require
from inputs import prompt, CASES

DEPTH = 12
LENGTH = {"short":100, "order":222}
STOCK = {"short":1, "order":3}
VISITS = {k:DEPTH*n for k,n in LENGTH.items()}
STAGES = ("scores", "threshold", "weight", "decisions", "attention")
LOCAL = ("AB","BA","BA","AB") * 3
REQUEST = LOCAL[:8]
SCHEDULE = [["warm","W"]] + [[c,a] for c in CASES for a in "GH"+"".join(REQUEST)]
GATES = {i for i,(_,arm) in enumerate(SCHEDULE) if arm in "GH"}
TREATED = set(range(1,len(SCHEDULE)))


def slots(case, arms):
    return [i for i, (c, a) in enumerate(SCHEDULE) if c == case and a in arms]


def width(position):
    return min(16,position//32+1)


def widths(case):
    start = len(prompt(case))
    return [width(start+s) for s in range(LENGTH[case]) for _ in range(DEPTH)]


def active_slots(advance):
    require(set(advance)==set(CASES) and all(type(v) is bool for v in advance.values()),
            "case decisions")
    return [i for i,(case,arm) in enumerate(SCHEDULE) if arm in "WGH" or advance[case]]


def refresh(p, n):
    return [p] + [q for q in range(p+1, p+n) if q%32 == 0]


def check_cutoff(result):
    require(result["positions"]==[639,640,641] and result["widths"]==[20,21,21]
            and result["eligible"]==[16,17,17] and result["builds"]==2
            and result["mask_cases"]==15 and result["stale_masked"]==1, "cutoff fixture")


def check_trace(trace,slot,ids):
    case, arm = SCHEDULE[slot]
    N, P = len(ids), len(prompt(case))
    REFRESH = refresh(P,N)
    require(trace["case"]==case and trace["slot"]==slot and trace["arm"]==arm and slot>0, "slot")
    edges = trace["choices"]
    require(len(ids)==N and [e[1] for e in edges]==ids+[1]
            and [e[2] for e in edges]==list(range(N+1))
            and all(0<a[0]<b[0] for a,b in zip(edges,edges[1:])), "token choices")
    require(trace["restored"] and trace["native_prefill"] and trace["reset"], "restoration")
    require(trace["score_path"]==("reuse" if slot in TREATED else "native"), "score path")
    if slot in TREATED:
        records = trace["layers"]
        require(len(records)==DEPTH, "cache count")
        for i,r in enumerate(records):
            require(r==dict(layer=i, calls=N, builds=len(REFRESH), hits=N-len(REFRESH),
                            positions=REFRESH, block_vectors=N), "cache lifetime")
    else:
        require(trace["layers"]==[], "cache on stock")
    gate = trace["gate"]
    if slot in GATES:
        require(0<=gate["zero_permutations"]<=(VISITS[case] if arm=="G" else 0)
                and all(len(bytes.fromhex(gate["capture"][k]))==32 for k in ("inputs","priors"))
                and gate["widths"]==widths(case) and gate["stages"]==list(STAGES) and gate["per_layer"]==[N]*DEPTH
                and gate["prefix_extensions"]==(N-1)*DEPTH and gate["visits"]==N*DEPTH
                and gate["compared"]==(arm=="H") and len(gate["digests"])==DEPTH
                and all(len(bytes.fromhex(v))==32 for v in gate["digests"]), "gate coverage")
    else:
        require(gate is None, "timed gate overhead")
    require(trace["skip"] is (arm in "HB") and N==LENGTH[case] and P==279
            and [j for j,x in enumerate(ids) if x==PAGE]==[0], "arm or markers")


def check_fixtures(result):
    require(result["routes"]==200 and result["rows"]==15 and result["zero_orders"]==2
            and 0<=result["zero_sort_changes"]<=2, "fixture coverage")


def decide(orders, durations):
    """All comparisons use ns. Even-sample medians are exact binary halves or quarters here."""
    require(orders in (LOCAL, REQUEST) and len(durations)==2*len(orders)
            and all(type(t) is int and 0<t<=360*10**9 for t in durations), "timing population")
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
    need = 10 if orders==LOCAL else 7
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


def verify_local(case, header, records):
    last = header["start"]
    require(header["case"]==case and header["rows"]==VISITS[case] and header["widths"]==widths(case)
            and len(records)==2+2*len(LOCAL) and len(bytes.fromhex(header["inputs"]))==32
            and len(bytes.fromhex(header["priors"]))==32, "capture")
    for i,(arm,r) in enumerate(zip("AB"+"".join(LOCAL),records,strict=True)):
        require(r["case"]==case and r["sequence"]==i and r["arm"]==arm and r["skip"] is (arm=="B")
                and last <= r["begin"] < r["end"] and r["ns"]==r["end"]-r["begin"]
                and r["priors"]==header["priors"] and 0<r["peak"]<=12*GIB, "sequence")
        last = r["end"]
    require(last<=header["end"]<=header["start"]+360*10**9, "replay deadline")
    return decide(LOCAL, [r["ns"] for r in records[2:]])


def load_replay(folder,case):
    folder = folder/case
    header = read(folder/"replay.json")
    require(header["start"]==read(folder/"replay-start.json")["mono"], "start mismatch")
    records = [read(folder/f"sequence-{i}.json") for i in range(2+2*len(LOCAL))]
    last = header["start"]
    for i,r in enumerate(records):
        attempted = read(folder/f"attempt-{i}.json")
        require(attempted["arm"]==r["arm"] and attempted["sequence"]==i
                and last<=attempted["mono"]<=r["begin"], "attempt")
        last = r["end"]
    require(header["result"]==verify_local(case, header, records), "local decision")
    return header
