"""CPU challenges against saved copies of the actual position study."""
from copy import deepcopy
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"research/WP-0103"))
from recount import read, summarize
from judgment import judge, status
from design import check, reference, SCHEDULE
from scoring import score, assess


def main():
    summary = summarize()
    check(summary["decision"]["status"] == "pass","requires full series")
    for case,first in (("w09",0),("w02",4)):
        slot = first+3
        retained = read(f"trial-{first}")["retained"]
        ref = reference(case)
        record = read(f"trial-{slot}")
        actual = record["position_checks"]
        for site in range(25):
            for attempt in [0,len(actual)-1]:
                actual[attempt][site] += 1
                issue = judge(slot,record,retained,ref)
                check(issue=="position snapshots" and status(slot,issue)=="difference", "changed site")
                actual[attempt][site] -= 1
        actual.reverse()
        check(judge(slot,record,retained,ref)=="position snapshots","reversed samples")
        actual.reverse()
        check(judge(slot,record,retained,ref) is None,"restored samples")
        for i, (c, arm, block) in enumerate(SCHEDULE):
            if c != case or not block:
                continue
            r=read(f"trial-{i}")
            r["position_checks"]=[actual[0]]
            reason=judge(i,r,retained,ref)
            check(reason=="position snapshots" and
                  status(i,reason)==("difference" if arm=="C" else "inconclusive"), "timed diagnostic")
        result=summary["performance"][case]
        rows=result["blocks"]
        for incomplete in (rows[:3],rows[:2]+rows[3:],list(reversed(rows)),rows+[rows[0]]):
            try:
                score(case,incomplete)
            except RuntimeError as e:
                check(str(e)=="all four matched blocks","other objection")
            else:
                raise AssertionError("accepted incomplete blocks")
        check(score(case,deepcopy(rows))==result, "unchanged")
        for k in ("P","A"):
            d=result[k+"_minus_C"]
            limit=d["variation_ns"]
            floor=d["practical_floor_ns"]
            check(assess([limit]*4,floor,limit)=="unresolved","equal to range")
            win=max(limit+1,floor)
            check(assess([win]*4,floor,limit)=="improves" and
                  assess([win]*3+[0],floor,limit)=="unresolved" and
                  assess([-limit-1]*4,floor,limit)=="slower","directions")
        print(case, "50 altered positions, reversed attempts, 12 timed leaks and four invalid series rejected")
        print(case, "both comparison boundaries, tied block and slower direction passed")


if __name__=="__main__":
    main()
