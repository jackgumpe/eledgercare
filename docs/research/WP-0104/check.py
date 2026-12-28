"""Offline architecture tests. Use CPython 3.12, no device or third-party packages."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "WP-0101"))
from proposal import propose
import oracle

PINS = {
    "w09": (3, "5baa9dbb54da279623c5b5df4ed7818297d79621b1d58825ee095376270c5c1c"),
    "w02": (7, "a6f2546a9eb159aac6b2bc673e8e5d78bbe5d2745ba62cef427826f45be57029"),
}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def pinned(path, digest):
    b = path.read_bytes()
    need(sha256(b).hexdigest() == digest, str(path))
    return json.loads(b)


def eligible(ids):
    # The decision sees only the emitted prefix. A second search checks every start,
    # including those bypassed by a hit in the original schedule.
    choices = {}
    for t in range(1, len(ids)+1):
        prefix = ids[:t]
        row = propose(prefix, 1)
        length, end, guess = oracle.propose(tuple(prefix[-1024:]), 1)
        pos = None if end is None else max(0,t-1024) + end
        need(row == [t,length,pos,guess], "independent prefix search")
        choices[t] = row
    return choices


def walk(ids, proposals, threshold):
    attempts, hits, rounds = set(), set(), []
    t = 1
    while t <= len(ids):
        _,length,end,guess = proposals[t]
        if length < threshold:
            rounds.append([t,0,None,None])
            t += 1
            continue
        attempts.add(t)
        rounds.append([t,length,end,guess])
        if t < len(ids) and ids[t] == guess:
            hits.add(t)
            t += 2
        else:
            # First-row stop consumes the final decision and discards the guess.
            t += 1
    counts = oracle.account(ids,1,rounds)
    b,h = len(attempts),len(hits)
    need(counts[3:7] == (b,h,b-h,len(ids)+b-h), "accounting")
    return attempts,hits,rounds


def interval(points):
    # Intersection of the linear comparisons H - z*B >= h - z*b over z in [0,1].
    hull = []
    for name,(b,h) in points.items():
        lo,hi = Q(0),Q(1)
        for a,g in points.values():
            if a > b:
                lo = max(lo,Q(g-h,a-b))
            elif a < b:
                hi = min(hi,Q(h-g,b-a))
            elif g > h:
                hi = Q(-1)
        if lo <= hi:
            for z in (lo, (lo+hi)/2, hi):
                need(h-z*b == max(v-z*u for u,v in points.values()), "line comparison")
            hull.append((name,str(lo),str(hi)))
    return hull


def bound(gap, serial, d, b0,h0,b,h):
    # Fixed cost F>=0, common row saving 0<=v<=serial/d, unchanged pair premium.
    return Q(b,b0)*gap - max(0, h-Q(b*h0,b0))*serial/d


def one(case, score):
    slot,pin = PINS[case]
    audit = pinned(HERE.parent/f"WP-0103/evidence/trial-{slot}.json",pin)
    ids = audit["retained"]["streamed"]
    d = len(ids)
    need(ids == oracle.load(*next(spec for spec in oracle.WINDOWS if spec[0]==case)), "token identity")
    need(audit["retained"]["choices"] == ids+[1], "including stop")
    proposals = eligible(ids)
    initial,actual,rows = walk(ids,proposals,2)
    need(rows == audit["rounds"] and audit["design"]==[case,"C",0], "observed path")
    b0,h0 = len(initial),len(actual)
    need(b0 == len(audit["position_checks"]) and audit["graph_calls"]==[d+b0-h0]*12, "counts")
    blocks = score["blocks"]
    need([x["order"] for x in blocks]==["APC","CPA","ACP","PCA"], "order")
    for block in blocks:
        for arm in "APC":
            i = block[arm]["slot"]
            path = HERE.parent/"WP-0103/evidence"
            receipt = json.loads((path/f"valid-{i}.json").read_bytes())
            trial = pinned(path/f"trial-{i}.json",receipt["sha256"])
            need(trial["design"]==[case,arm,block["block"]] and receipt["difference"] is None
                 and trial["closed"]-trial["opened"]==block[arm]["ns"], "raw clocks")
    means = {a:Q(sum(row[a]["ns"] for row in blocks),4_000_000) for a in "APC"}
    gap = means["C"]-means["A"]
    need(gap > 0 and means["P"]>means["A"], "measured gaps")
    print(case,"mean A/P/C in ms",*[round(float(means[a]),3) for a in "APC"])
    print("k   B    H    X   new starts   previous passing k   minimum modeled gap ms from P/C")
    points = {}
    for k in range(2,9):
        attempts, hits, _ = walk(ids,proposals,k)
        b,h = points[k] = len(attempts),len(hits)
        lower = [bound(means[a]-means["A"],means["A"],d,b0,h0,b,h) for a in "PC"]
        need(all(x>0 for x in lower), "conditional lower bound")
        old = sum(proposals[t][1]>=k for t in initial)
        print(k,b,h,b-h,len(attempts-initial),old,*[round(float(x),3) for x in lower])
    points["serial"] = 0,0
    print("winning intervals including ties",interval(points))
    if case=="w02":
        b,h = points[6]
        old = sum(proposals[t][1]>=6 for t in initial)
        need((b,h,old)==(715,654,711), "dense replay")
        bounds = []
        for block in blocks:
            a,c = (Q(block[key]["ns"],10**6) for key in "AC")
            bounds.append(bound(c-a,a,d,b0,h0,b,h))
        need(sum(x<0 for x in bounds)==2, "sensitivity")
        print("per-triple k=6 lower bounds in ms",*[round(float(x),3) for x in bounds])
        # Two possible cost laws. Both fit the same A and C means exactly.
        v = 40
        u = (gap+h0*v)/b0
        long,short = u-2,u+Q(2*old,b0-old)
        need(0<v*d<means["A"] and min(long,short)>0, "positive cost")
        need(long*old+short*(b0-old)-h0*v == gap, "same measured clocks")
        need(b*u-h*v>0>b*long-h*v, "ranking reversal")
        print("flat, length-dependent k=6 example gaps in ms",
              round(float(b*u-h*v),3),round(float(b*long-h*v),3))
    architecture(case,initial,d,h0,means)
    return points


def routes():
    # Integer stand-ins exercise row/slot identity only, never device precision.
    def check_pair(pair):
        k = len(pair[0])
        work = [(expert,row,slot) for row,es in enumerate(pair) for slot,expert in enumerate(es)]
        values = {(r,j):100*r+e for e,r,j in work}
        for reverse in (False,True):
            groups = {}
            for e,r,j in sorted(work,reverse=reverse):
                groups.setdefault(e,[]).append((r,j))
            n = len(set(pair[0]) & set(pair[1]))
            need(len(groups)==2*k-n, "unique routed experts")
            restored = {(r,j):100*r+e for e,items in groups.items() for r,j in items}
            need(restored==values and len(restored)==2*k, "stable inverse")
            need(sum((j+1)*restored[0,j] for j in range(k)) ==
                 sum((j+1)*pair[0][j] for j in range(k)), "discard leaves row zero")
    for pair in product(permutations(range(4),2),repeat=2):
        check_pair(pair)
    for common in range(7):
        check_pair((tuple(range(6)),tuple(reversed(range(6-common,12-common)))))
    need(2*1+7*3 != 7*1+2*3, "permutation counterexample")
    print("144 ordered two-of-four pairs and all seven overlap counts for six slots passed")


def architecture(case, starts, d, h, means):
    config = json.loads((DOCS.parent/"research/astra/sources/hf-config.json.txt").read_bytes())
    w,m = config["hidden_size"],config["moe_intermediate_size"]
    layers = config["num_hidden_layers"]
    routed = layers-config["first_k_dense_replace"]
    need((w,m,layers,routed,config["ep_size"],config["num_key_value_heads"],
          config["num_experts_per_tok"],config["n_routed_experts"])==
         (1280,896,12,11,1,10,6,64), "source geometry")
    f = 2*3*w*(config["intermediate_size"]+routed*m*config["n_shared_experts"])
    q = 2*layers*3*w*w
    hist = 2*layers*w*6
    need((f,q,hist, f//hist+1)==(203980800,117964800,184320,1107), "byte crossover")
    hits = sum(hist*(827+t)>f for t in starts)
    need(hits=={"w09":0,"w02":1247}[case],"history opportunity")
    print("history ideal bytes exceed fixed feed-forward",hits,"of",len(starts))
    b,x = len(starts), len(starts)-h
    for arm in "PC":
        gap = means[arm]-means["A"]
        simple = gap*66*d / (means["A"]*11*b)
        tighter = gap*66*(d+x) / (means[arm]*11*b)
        print(arm,"mean overlap needed at ideal one-call saving, A bound and predictor bound",
              *[round(float(z),4) for z in (simple,tighter)])
    if case=="w02":
        # Two nonnegative exposed-time decompositions with identical old totals.
        for a,c in [(Q(12,100),Q(18,100)),(Q(96,100),Q(4,100))]:
            need(a+6*c==Q(6,5) and 11*d*(a+6*c)<means["A"]
                 and 11*(d+x)*(a+6*c)<means["C"], "feasible residual")
            gamma,omega = c*2*11*b,a*11*b
            need((gamma>omega)==(a<Q(1,2)), "opposite rankings")
            print("grouping and combined dispatch examples in ms",float(gamma),float(omega))
        for arm in "PC":
            slots = means[arm]-means["A"]-11*(Q(1,5)*x+Q(3,5)*b)
            expert = [slots-11*b*(overlap-1)*Q(1,10) for overlap in [0,2]]
            need(slots>0 and expert[0]>slots and (expert[1]<0)==(arm=="C"),"dispatch reversal")
            print(arm,"disjoint slot model, expert grid at 0 and 2 common, ms",
                  *[round(float(z),3) for z in [slots,*expert]])
    # Two changes each save time, yet lose when combined. Synthetic control.
    baseline, left, right, both = 100,94,96,101
    interaction = both-left-right+baseline
    need(interaction==11 and baseline-both==6+4-interaction,"interaction")


def main():
    data = pinned(DOCS/"coordination/WP-0103/summary.json",
                  "13566aa423dfbfd8bd4c84e577bbb6a23f60b00e26f7083963e50a46cfcd4226")
    need(data["decision"]=={"completed":32,"difference":None,"status":"pass"}, "historical controls")
    routes()
    for n in range(1,9):
        for ids in product((2,3),repeat=n):
            ids = list(ids)
            prop = eligible(ids)
            for k in range(2,9):
                walk(ids,prop,k)
    tiny = [7]*4
    need([walk(tiny,eligible(tiny),k)[0] for k in (2,3)]==[{3},{4}],"two stop sites")
    print("3,570 tiny schedules and both stop sites passed")
    for case in PINS:
        one(case,data["performance"][case])


if __name__=="__main__":
    main()
