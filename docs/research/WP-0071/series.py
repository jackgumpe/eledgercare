"""Shared schedule, parity and accounting contracts. No model dependencies."""
from audit import require

P, N, DEPTH = 279, 363, 12
SCHEDULE = ("warm", "stock_gate", "reuse_gate", *"ABBABAAB")
PAIRS = ((3,4),(6,5),(8,7),(9,10))  # (stock, reuse) within each adjacent pair
REFRESH = [P]+[p for p in range(P+1,P+N) if p%32==0]
TREATED = {i for i,arm in enumerate(SCHEDULE) if arm in ("reuse_gate","B")}
GATES = {1,2}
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
                and gate["compared"]==(slot==2) and len(gate["digests"])==DEPTH
                and all(len(bytes.fromhex(v))==32 for v in gate["digests"]), "gate coverage")
    else:
        require(gate is None, "timed gate overhead")
