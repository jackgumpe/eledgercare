"""One three-page call, with two excluded diagnostics and two matched warm requests."""
from statistics import median
from importlib import import_module
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,77,74,80)]
from audit import GIB, PAGE, read, require
from inputs import prompt, FILES as PREVIOUS, PLAN as PREVIOUS_PLAN
from inputs import render
sys.path.insert(0,str(HERE))

CASES = ("boundary",)
FILES = {k:PREVIOUS[k] for k in ("warm","boundary")}
PLAN = PREVIOUS_PLAN.parent/"WP-0082"

# Reuse exactly the previous timing rule and router helpers. The existing
# isolate module imports its replay symbols even though we do no replay here.
sys.path.append(str(HERE.parent))
prior = import_module("WP-0077.series")
LOCAL, verify_local = prior.LOCAL, prior.verify_local
check_fixtures, check_cutoff = prior.check_fixtures, prior.check_cutoff
refresh = prior.refresh
DEPTH = 12
LENGTH = {"boundary":210}
STOCK = {"boundary":5}
VISITS = prior.VISITS
STAGES = ("scores", "threshold", "weight", "decisions", "attention")
REQUEST = ("BA","AB","AB","BA") * 2
SCHEDULE = [["warm","W"]] + [[c,a] for c in CASES for a in "GHab"+"".join(REQUEST)]
GATES = {i for i,(_,arm) in enumerate(SCHEDULE) if arm in "GH"}
TREATED = set(range(1,len(SCHEDULE)))


def slots(case, arms):
    return [i for i, (c, a) in enumerate(SCHEDULE) if c == case and a in arms]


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
                and gate["stages"]==list(STAGES) and gate["per_layer"]==[N]*DEPTH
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
    require(trace["skip"] is True and N==LENGTH[case] and P==827
            and [j for j,x in enumerate(ids) if x==PAGE]==[0,71,209], "arm or markers")


def decide(orders, durations):
    """Retain WP-0077's screen, reversing the pair order within each block only."""
    require(orders == REQUEST and len(durations) == 16, "reversed order")
    # The old helper requires AB,BA then BA,AB. Each of our adjacent
    # two-pair blocks has those same pairs in opposite chronological order.
    indices = [j ^ 1 for j in range(8)]
    require(tuple(orders[j] for j in indices) == prior.REQUEST, "paired mapping")
    original = [durations[2*j+k] for j in indices for k in (0,1)]
    result = prior.decide(prior.REQUEST, original)
    result["pairs"] = [result["pairs"][j] for j in indices]
    require([p["order"] for p in result["pairs"]] == list(orders), "restored order")
    return result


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
