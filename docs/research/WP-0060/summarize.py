"""Report the frozen paired endpoints in milliseconds per completed fixed workload."""
from fractions import Fraction
import gzip
import json
from pathlib import Path
import statistics
from score import test

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"


def describe(values):
    if not values:
        return None
    return dict(min=min(values), median=statistics.median(values), max=max(values),
                mean=statistics.mean(values))


def report():
    assessments = json.loads(gzip.decompress((EVIDENCE / "endpoints.json.gz").read_bytes()))
    by_unit = {row["unit"]: row for row in assessments}
    schedule = json.loads((HERE.parents[1] / "coordination/WP-0060/schedule.json").read_bytes())["scored"]
    rows = []
    for slot in schedule:
        assessed = by_unit.get(slot["id"])
        if not assessed:
            rows.append(dict(**slot, valid=False, errors=["unavailable"]))
            continue
        s = assessed["summary"]
        scale = Fraction(1000, s["freq"])
        ms = lambda ticks: float(ticks * scale)
        comp = [s["phases"][k] for k in ("compute1", "compute2")]
        sleeps = [s["phases"][k] for k in ("sleep1", "sleep2")]
        waits = [w for phase in comp for w in phase["waits"]
                 if w["guaranteed_ticks"] * scale >= 10]
        rows.append(dict(**slot, valid=assessed["scored_valid"], freq=s["freq"],
                         scheduler_observed=s["clock"] is not None, blocked_ticks=s["blocked"], elapsed_ticks=s["elapsed"],
                         blocked_ms=[ms(x) for x in s["blocked"]], elapsed_ms=ms(s["elapsed"][0]),
                         compute_states_ms={k: ms(sum(p["ticks"][k] for p in comp)) for k in comp[0]["ticks"]},
                         full_states_ms={k: ms(t) for k,t in s["phases"]["full"]["ticks"].items()},
                         sleep_blocked_ms=[ms(p["ticks"]["blocked"]) for p in sleeps],
                         sleep_elapsed_ms=[ms(p["elapsed"]) for p in sleeps],
                         compute_long_waits=len(waits), long_wait_ms=ms(sum(w["guaranteed_ticks"] for w in waits)),
                         censored_long_waits=sum(w["phase_boundary_censored"] for w in waits),
                         errors=[k for k,v in assessed["checks"].items()
                                 if not v and k not in {"sleep_blocked","compute_running","crc_on_witness"}]))
    results = {}
    for endpoint in ("blocked","elapsed"):
        pairs = []
        inputs = []
        for pair in range(1,9):
            first, second = [r for r in rows if r["pair"] == pair]
            sign = 1 if second["arm"] == "ON" else -1
            if endpoint+"_ticks" not in first or endpoint+"_ticks" not in second:
                pairs.append(dict(pair=pair, order=first["order"], interval_ms=None))
                continue
            first_bounds, second_bounds = [
                [Fraction(t*1000,r["freq"]) for t in r[endpoint+"_ticks"]] for r in (first,second)]
            on, off = (second_bounds,first_bounds) if sign==1 else (first_bounds,second_bounds)
            pairs.append(dict(pair=pair,order=first["order"],
                              interval_ms=[float(on[0]-off[1]),float(on[1]-off[0])]))
            inputs.append((sign,first_bounds,second_bounds))
        groups = {}
        for key,keep in [("ON first",lambda p:p["order"]=="ON/OFF"),("OFF first",lambda p:p["order"]=="OFF/ON"),
                         ("pairs 1-4",lambda p:p["pair"]<=4),("pairs 5-8",lambda p:p["pair"]>4)]:
            ints = [p["interval_ms"] for p in pairs if keep(p) and p["interval_ms"] is not None]
            groups[key] = [statistics.mean(i[j] for i in ints) for j in (0,1)] if ints else None
        out = dict(available_pairs=len(inputs),valid_runs=sum(r["valid"] for r in rows),
                   pairs=pairs,group_mean_intervals_ms=groups,
                   confirmatory="incomplete",alpha="1/40",engineering_screen_ms=1)
        if len(inputs)==8:
            _,lo,hi,tail=test(inputs)
            complete=all(r["valid"] for r in rows)
            out.update(mean_interval_ms=[float(lo),float(hi)],mean_exact_ms=[str(lo),str(hi)],
                       upper_tail=[tail,70],confirmatory=("positive" if tail<=1 and lo>=1 else "threshold not met")
                       if complete else "incomplete; descriptive arithmetic only")
        results[endpoint]=out
    arm={}
    for a in ("ON","OFF"):
        selected=[r for r in rows if r["arm"]==a and "elapsed_ms" in r]
        arm[a]=dict(available=len(selected),valid=sum(r["valid"] for r in selected),
                    elapsed_ms=describe([r["elapsed_ms"] for r in selected]),
                    blocked_lo_ms=describe([r["blocked_ms"][0] for r in selected]),
                    blocked_hi_ms=describe([r["blocked_ms"][1] for r in selected]),
                    long_waits=sum(r["compute_long_waits"] for r in selected),
                    long_wait_ms=sum(r["long_wait_ms"] for r in selected),
                    left_or_right_censored=sum(r["censored_long_waits"] for r in selected))
    return dict(scored=rows,arm=arm,endpoints=results)


if __name__=="__main__":
    print(json.dumps(report(),indent=2))
