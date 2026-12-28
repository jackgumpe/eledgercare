"""Predeclared descriptive screen for one window at a time. Durations use ns."""
from hashlib import sha256
from pathlib import Path
from statistics import median
import json

from design import ORDERS, check

PREVIOUS = Path(__file__).resolve().parents[1].parent / "coordination/WP-0101/summary.json"


def previous(case):
    raw = PREVIOUS.read_bytes()
    check(sha256(raw).hexdigest()=="1df6d66dc3e206e90d6b29ce3d6427cca8e97d2acac0daff226460c6d246e875",
          "historical gaps")
    data = json.loads(raw)["performance"][case]
    rows = data["pairs"]
    span = lambda key: spread([row[key]["ns"] for row in rows])
    gap = (data["predictive_ns"]-data["serial_ns"])/len(rows)
    check(gap>0, "historical positive signed gap")
    return gap, span("predictive"), span("serial")


def spread(values):
    return max(values)-min(values)


def assess(deltas, floor, variation):
    typical = median(deltas)
    if min(deltas)>0 and typical>variation and typical>=floor:
        return "improves"
    if max(deltas)<0 and -typical>variation:
        return "slower"
    return "unresolved"


def score(case, rows):
    check([r["order"] for r in rows] == list(ORDERS), "all four matched blocks")
    clock = {k:[r[k]["ns"] for r in rows] for k in "APC"}
    check(all(type(x) is int and x>0 for a in clock.values() for x in a),"positive integer times")
    gap, prior_p, prior_a = previous(case)
    result = dict(historical_mean_signed_gap_ns=gap, blocks=rows,
                  ranges_ns={k:spread(v) for k,v in clock.items()},
                  total_ns={k:sum(v) for k,v in clock.items()})
    for key, old_span in (("P",prior_p),("A",prior_a)):
        deltas = [v-c for v,c in zip(clock[key],clock["C"])]
        variation = max(old_span,spread(clock[key]),spread(clock["C"]))
        floor = gap/4 if key=="P" else 0
        result[key+"_minus_C"]=dict(
            saving_ns=deltas, median_saving_ns=median(deltas),
            median_saving_pct=median(100*(v-c)/v for v,c in zip(clock[key],clock["C"])),
            wins=sum(z>0 for z in deltas), prior_range_ns=old_span, variation_ns=variation,
            practical_floor_ns=floor, decision=assess(deltas,floor,variation))
    result["share_prior_pct"] = 100*result["P_minus_C"]["median_saving_ns"]/gap
    return result


def controls():
    check(assess([21]*4,21,20)=="improves", "effect floor inclusive")
    check(assess([20]*4,10,20)=="unresolved", "variation exclusive")
    check(assess([20]*4,21,0)=="unresolved", "tiny gain")
    check(assess([-21]*4,21,20)=="slower", "loss")
    check(assess([-1,40,40,40],10,20)=="unresolved", "mixed")
    check(assess([0]*4,0,0)=="unresolved", "tie")
    check(ORDERS == ("APC", "CPA", "ACP", "PCA") and
          all(sum(order.index(k) for order in ORDERS)==4 for k in "APC"), "order balance")
    for case in ["w09","w02"]:
        controls = [dict(order=o, A={"ns":1000}, P={"ns":10000000000}, C={"ns":5000000000})
                    for o in ORDERS]
        r = score(case,controls)
        check(r["P_minus_C"]["decision"]=="improves" and r["A_minus_C"]["decision"]=="slower",
              "different comparisons")
        print(case,"historical gap and P/A ranges in ns",previous(case))
    print("Resolution and direction controls passed")
