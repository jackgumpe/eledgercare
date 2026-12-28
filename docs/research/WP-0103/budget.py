"""Full-window arithmetic for alternative designs. No time assigned to an individual read."""
from statistics import mean, median
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recount import summarize
from design import check
import json


def budgets(data):
    check(data["decision"]["status"]=="pass" and data["decision"]["completed"]==32, "incomplete")
    result = {}
    for case, series in data["performance"].items():
        p,c = [a for a in data["passed_audits"] if a["case"]==case and a["arm"]!="A"]
        check(p["stats"]==c["stats"] and p["arm"]=="P" and c["arm"]=="C", "matched proposals")
        stats = c["stats"]
        b,h,x,d = (stats[k] for k in ("attempts","hits","misses","decisions"))
        check(b==h+x and b*h*x>0 and stats["physical"]==d+x, "row arithmetic")
        rows=series["blocks"]
        means={k:mean(block[k]["ns"] for block in rows)/1e6 for k in "APC"}
        before,after=means["P"]-means["A"],means["C"]-means["A"]
        check(abs(before-after-mean(series["P_minus_C"]["saving_ns"])/1e6)<1e-8, "same triples")
        # For a net benefit common to every physical row, only excess rows affect the gap.
        # An independent incremental benefit per paired attempt applies to all attempts.
        def residual(row_ms, pair_ms):
            return after - x*row_ms - b*pair_ms
        check(abs(residual(0,after/b))<1e-8 and abs(residual(after/x,0))<1e-8, "tie")
        # Illustrate why equal gains per round can still increase the relative deficit.
        check(d-(d-h)==h and after-((d-h)-d)==after+h, "round direction")
        by_arm={}
        for arm in "APC":
            clocks = [row[arm] for row in rows]
            by_arm[arm] = dict(mean_ms=means[arm], first_median_ms=median(c["first_ns"] for c in clocks)/1e6,
                               peak_range_mib=[op(c["peak"] for c in clocks)/2**20 for op in (min,max)])
        result[case] = dict(arms=by_arm, original_gap_ms=before, remaining_gap_ms=after,
            mean_recovered_ms=before-after, removed_reads=25*b, extra_rows=x,
            per_attempt_to_tie_original_ms=before/b, per_attempt_to_tie_reuse_ms=after/b,
            per_routed_pair_layer_ms=after/(11*b), per_common_physical_row_ms=after/x,
            per_common_routed_row_layer_ms=after/(11*x), per_hit_ms=after/h,
            per_attempt_after_1ms_per_row_ms=(after-x)/b)
    return result


if __name__=="__main__":
    print(json.dumps(budgets(summarize()),indent=2))
