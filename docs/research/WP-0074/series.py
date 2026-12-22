"""A is stock. B uses WP-0071. G and H are diagnostic, D profiles reuse."""
from inputs import CASES, prompt
from audit import require, PAGE

DEPTH = 12
STAGES = ("scores","decisions","attention")
SCHEDULE = [["warm","W"]] + [[c, a] for c in CASES for a in "GH"]
SCHEDULE += [[c, a] for c in CASES for a in "DBAABABBABAABD"]
GATES = {s for s, (_, a) in enumerate(SCHEDULE) if a in "GH"}
TREATED = {s for s, (_, a) in enumerate(SCHEDULE) if a in "HBD"}


def slots(case, arms):
    return [i for i, (c, a) in enumerate(SCHEDULE) if c == case and a in arms]


def pairs(case):
    s = slots(case, "AB")
    return [(i,j) if SCHEDULE[i][1] == "A" else (j,i) for i,j in zip(s[::2],s[1::2],strict=True)]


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
    expected = sample(case, ids) if arm=="D" else []
    require(set(marks)=={str(s) for s in expected}, "sample coverage")
    for s in expected:
        rows = marks[str(s)]
        require([x[1] for x in rows] == labels(), "profile sequence")
        t = [edges[s][0]] + [x[0] for x in rows] + [edges[s+1][0]]
        require(all(a<b for a,b in zip(t,t[1:])), "profile chronology")


SITES = {"dec":{486:"attention_input",509:"main_history",516:"router_history",
                520:"score",521:"eligibility",530:"attention_output",531:"other"},
         "indexer":{132:"index_setup"},
         "qk":{367:"projection_norm",372:"index_rotation"},
         "select":{353:"topk",354:"weighting",355:"bias_validity"},
         "attend":{462:"attention_mask",475:"casts",477:"attention_math"},
         "route":{729:"gate",746:"shared",748:"other"},
         "experts":{752:"sort_pack",790:"count_read",792:"dispatch",
                    800:"expert_call",801:"dispatch",804:"combine"}}


def labels():
    chain = []
    for i in range(DEPTH):
        chain += ["attention_input","main_history","index_setup","projection_norm","index_rotation",
                  "router_history","score","eligibility","topk","weighting","bias_validity",
                  "attention_mask","casts","attention_math","attention_output","other"]
        if i:
            chain += ["gate","sort_pack","count_read","dispatch"]+["expert_call","dispatch"]*6
            chain += ["combine","shared","other"]
    return chain
