"""One order page, with two excluded diagnostics and two matched warm requests."""
from statistics import median
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,78,74)]
from audit import GIB, PAGE, read, require
from inputs import prompt, FILES as PREVIOUS, PLAN as PREVIOUS_PLAN
from inputs import render

CASES = ("order",)
FILES = {k:PREVIOUS[k] for k in ("warm","order")}
PLAN = PREVIOUS_PLAN.parent/"WP-0080"

DEPTH = 12
LENGTH = {"order":222}
STOCK = {"order":3}
VISITS = {k:DEPTH*n for k,n in LENGTH.items()}
STAGES = ("scores", "threshold", "weight", "decisions", "attention")
LOCAL = ()  # Compatibility with the WP-0078 weighting module. No local replay.
REQUEST = ("AB","BA","BA","AB") * 2
SCHEDULE = [["warm","W"]] + [[c,a] for c in CASES for a in "GHab"+"".join(REQUEST)]
GATES = {i for i,(_,arm) in enumerate(SCHEDULE) if arm in "GH"}
TREATED = set(range(1,len(SCHEDULE)))


def slots(case, arms):
    return [i for i, (c, a) in enumerate(SCHEDULE) if c == case and a in arms]


def width(position):
    return min(16,position//32+1)


def widths(case):
    start = len(prompt(case))
    return [width(start+s) for s in range(LENGTH[case]) for _ in range(DEPTH)]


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
        require(gate["zero_permutations"] == 0
                and all(len(bytes.fromhex(gate["capture"][k]))==32 for k in ("inputs","priors"))
                and gate["widths"]==widths(case) and gate["stages"]==list(STAGES) and gate["per_layer"]==[N]*DEPTH
                and gate["prefix_extensions"]==(N-1)*DEPTH and gate["visits"]==N*DEPTH
                and gate["compared"]==(arm=="H") and len(gate["digests"])==DEPTH
                and all(len(bytes.fromhex(v))==32 for v in gate["digests"]), "gate coverage")
    else:
        require(gate is None, "timed gate overhead")
    which = "B" if arm in "HbB" else "A"
    require(trace["dispatch"] == dict(arm=which, prefill=11, visits=N*11, restored=True),
            "schedule receipt")
    proof = trace["expert_gate"]
    if slot in GATES:
        seals = proof["digests"]
        require(len(seals)==11 and all(len(bytes.fromhex(s))==32 for s in seals)
                and proof == dict(compared=which=="B",visits=N*11,experts=N*66,shared=N*11,
                                  host_reads=N*11,bytes_per_read=512 if which=="A" else 48,
                                  scalar_reads=0,digests=seals), "expert diagnostics")
    else:
        require(proof is None, "unexpected expert probes")
    require(trace["skip"] is True and N==LENGTH[case] and P==279
            and [j for j,x in enumerate(ids) if x==PAGE]==[0], "arm or markers")


def check_fixtures(result):
    require(result["routes"]==200 and result["rows"]==15 and result["zero_orders"]==2
            and 0<=result["zero_sort_changes"]<=2, "fixture coverage")


def decide(orders, durations):
    """All comparisons use ns. Even-sample medians are exact binary halves or quarters here."""
    require(orders == REQUEST and len(durations)==2*len(orders)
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

def contrast(rows):
    require(len(rows)==16 and [p["mode"] for p in rows]==list("".join(REQUEST)),
            "timed population")
    phases = ("first_choice_ns","post_first_ns","tail_ns")
    for p in rows:
        require(all(type(p[k]) is int and p[k]>0 for k in phases)
                and sum(p[k] for k in phases)==p["elapsed_ns"], "phase partition")
    result = decide(REQUEST, [p["elapsed_ns"] for p in rows])
    for i,pair in enumerate(result["pairs"]):
        a,b = sorted(rows[2*i:2*i+2], key=lambda p:p["mode"])
        pair["phases"] = {k:a[k]-b[k] for k in phases}
        require(sum(pair["phases"].values()) == pair["d"], "paired times")
    for k in phases:
        values = [p["phases"][k] for p in result["pairs"]]
        means = [(a+b)/2 for a,b in zip(values[::2],values[1::2],strict=True)]
        result[k] = dict(wins=sum(v>0 for v in values), total=sum(values),
                         median=median(values), blocks=means, block_median=median(means))
    result["decode_positive"] = result["post_first_ns"]["block_median"] > 0
    result["supported"] = result["advance"] and result["decode_positive"]
    return result


if __name__=="__main__":
    import json
    result = {}
    for name in FILES:
        images, result[name] = render(name)
        for image in images:
            image.close()
    print(json.dumps(result, indent=2))
