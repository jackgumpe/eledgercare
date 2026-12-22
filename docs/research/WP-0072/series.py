"""Shared schedule, parity and accounting contracts. No model dependencies."""
from audit import require

P, N, DEPTH = 279, 363, 12
SCHEDULE = ("warm", "stock_gate", "full_gate", "append_gate", *"ABBABAAB")
PAIRS = ((4,5),(7,6),(9,8),(10,11))  # (full, incremental) within adjacent pairs
REFRESH = [P]+[p for p in range(P+1,P+N) if p%32==0]
GATES = {1,2,3}
REPLAY = ("AB","AB","BA","BA","AB","AB","BA","BA","AB")  # excluded AB, then ABBA BAAB twice
FULL = [p//32+1 for p in REFRESH]
ADDED = [P//32]+[1]*(len(REFRESH)-1)


def method(slot):
    return {"warm":"native", "stock_gate":"native", "full_gate":"full",
            "append_gate":"append", "A":"full", "B":"append"}[SCHEDULE[slot]]


def work(mode):
    require(mode in ("full","append"),"method")
    return dict(reduced=FULL if mode=="full" else ADDED,
                allocations=[] if mode=="full" else [16,32],
                copied=[] if mode=="full" else [15])


STAGES = ("scores","decisions","attention")


def check_cutoff(result):
    require(result["positions"]==[639,640,641] and result["widths"]==[20,21,21]
            and result["eligible"]==[16,17,17] and result["builds"]==2
            and result["mask_cases"]==15 and result["stale_masked"]==1, "cutoff fixture")


def check_trace(trace,slot,ids):
    require(trace["slot"]==slot and trace["arm"]==SCHEDULE[slot] and slot>0, "slot")
    edges = trace["choices"]
    require(len(ids)==N and [e[1] for e in edges]==ids+[1]
            and [e[2] for e in edges]==list(range(N+1))
            and all(0<a[0]<b[0] for a,b in zip(edges,edges[1:])), "token choices")
    require(trace["restored"] and trace["native_prefill"] and trace["reset"], "restoration")
    require(trace["score_path"]==method(slot), "score path")
    if method(slot)!="native":
        records = trace["layers"]
        require(len(records)==DEPTH, "cache count")
        for i,r in enumerate(records):
            require(r==dict(layer=i, calls=N, builds=len(REFRESH), hits=N-len(REFRESH),
                            positions=REFRESH, block_vectors=N, **work(method(slot))), "cache lifetime")
    else:
        require(trace["layers"]==[], "cache on stock")
    gate = trace["gate"]
    if slot in GATES:
        require(gate["stages"]==list(STAGES) and gate["per_layer"]==[N]*DEPTH
                and gate["prefix_extensions"]==(N-1)*DEPTH and gate["visits"]==N*DEPTH
                and gate["compared"]==(slot!=1) and len(gate["digests"])==DEPTH
                and all(len(bytes.fromhex(v))==32 for v in gate["digests"]), "gate coverage")
    else:
        require(gate is None, "timed gate overhead")
