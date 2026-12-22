"""G/H check the two routes. A/B/C all use the same WP-0071 cache."""
from inputs import prompt
from audit import require, PAGE

DEPTH = 12
STAGES = ("scores", "decisions", "attention")
BLOCKS = ("ABC", "CBA", "BCA", "ACB", "CAB", "BAC")
SCHEDULE = [["warm", "W"]] + [["boundary", a] for a in "GH" + "".join(BLOCKS)]
GATES = {1, 2}
TREATED = set(range(2, len(SCHEDULE)))
STEPS = [1, 15, 28, 43, 56, 71, 84, 97, 112, 125, 140, 153, 167, 181, 194, 209]
OUTER = {"indexer": {132: "P"}, "dec": {516: "/P", 521: "S"}, "attend": {462: "/S"}}
SITES = {**OUTER, "qk": {367: "Q", 372: "/Q"}, "select": {354: "W", 355: "/W"}}


def sites(arm):
    return SITES if arm == "C" else OUTER if arm == "B" else {}


def labels(arm):
    if arm == "B":
        return ["P", "/P", "S", "/S"]
    if arm == "C":
        return ["P", "Q", "/Q", "/P", "S", "W", "/W", "/S"]
    return []


def slots(case, arms):
    return [i for i, (c, a) in enumerate(SCHEDULE) if c == case and a in arms]


def refresh(p, n):
    return [p] + [q for q in range(p+1, p+n) if q%32 == 0]


def sample(case, ids):
    p = len(prompt(case))
    hits = [i for i in range(1,len(ids)) if (p+i)%32]
    # Up to 16 equally spaced non-refresh intervals, including the first and last.
    return sorted({hits[k*(len(hits)-1)//15] for k in range(16)}) if hits else []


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
        require(gate["stages"]==list(STAGES) and gate["per_layer"]==[N]*DEPTH
                and gate["prefix_extensions"]==(N-1)*DEPTH and gate["visits"]==N*DEPTH
                and gate["compared"]==(arm=="H") and len(gate["digests"])==DEPTH
                and all(len(bytes.fromhex(v))==32 for v in gate["digests"]), "gate coverage")
    else:
        require(gate is None, "timed gate overhead")
    marks = trace["marks"]
    require(N == 210 and P == 827 and [k for k, v in enumerate(ids) if v == PAGE] == [0, 71, 209]
            and sample(case, ids) == STEPS, "sample and switches")
    expected = STEPS if arm in "BC" else []
    require(set(marks)=={str(s) for s in expected}, "sample coverage")
    for s in expected:
        rows = marks[str(s)]
        require([x[1] for x in rows] == labels(arm)*DEPTH, "profile sequence")
        t = [edges[s][0]] + [x[0] for x in rows] + [edges[s+1][0]]
        require(all(a<b for a,b in zip(t,t[1:])), "profile chronology")
    callbacks = trace["callbacks"]
    switches = callbacks["switches"]
    require([(s,on) for s,on,_,_ in switches] ==
            [(v+off,off==0) for v in expected for off in (0,1)], "activation order")
    for s,on,a,b in switches:
        right = marks[str(s)][0][0] if on else edges[s+1][0] if s<N else None
        require(edges[s][0] <= a <= b and (right is None or b < right), "activation clocks")
    require(callbacks["sites"] == DEPTH*len(expected)*len(labels(arm))
            and callbacks["outside"] == 0 and callbacks["restart_events"] == 0
            and callbacks["set_region_events"] == len(switches)*len(sites(arm))
            and callbacks["untagged"] >= 0 and (expected or callbacks["untagged"] == 0)
            and callbacks["choices"] == N+1 and callbacks["generator_other"] >= 0, "hook coverage")
    start, ready = callbacks["setup"]
    stop, end = callbacks["cleanup"]
    require(0 < start <= ready <= edges[0][0] < edges[-1][0] <= stop <= end
            and all(b <= stop for _,_,_,b in switches)
            and callbacks["per_code"] == {k:32 for k in sites(arm)}, "setup and teardown")
