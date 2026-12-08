"""Compare rebuilt integer witnesses to the separately supplied handoff materials."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
from operator_join import read_rows
from time_join import load, bounds


def logical(v):
    if isinstance(v,dict):
        return {k:logical(x) for k,x in v.items() if x!=0}
    return v


def compare(out,bundle,trace):
    expected=json.loads((bundle/"expected.json").read_bytes())
    timeline=load(trace);syms=timeline["symbols"]
    assert expected["trace_sha256"]==hashlib.sha256(trace.read_bytes()).hexdigest()
    assert expected["qpc_offset_ns"]==list(bounds(timeline))
    provided=list(csv.DictReader((bundle/"witness-rows.csv").read_text().splitlines()))
    built=read_rows(out/"target-rows.jsonl.gz")
    assert len(built)==len(provided)==3624
    for record,original in zip(built,provided):
        assert set(record)==set(original) and all(str(record[k])==v for k,v in original.items()),original
    windows=read_rows(out/"attribution-rows.jsonl.gz");summary=json.loads((out/"time-summary.json").read_bytes())
    s={(v["calibration"],v["successor"],v["forward"],v["horizon_us"]):v for v in summary["sensitivity"]}
    n=0
    for row in csv.DictReader((bundle/"sensitivity.csv").read_text().splitlines()):
        v=s[row["calibration"],row["successor"],int(row["forward"]),int(row["horizon_us"])]
        for k in ("windows","subset_ns","running_ns","waiting_ns","joint_ns","exact_samples","all_samples"):
            assert int(row[k])==v["ns" if k=="subset_ns" else k],(k,row,v)
        n+=1
    assert n==24
    names={"uncertain":"clock boundary or unavailable","outside":"outside recorded ranges","ambiguous":"ambiguous ranges"}
    for cal,targets in expected["calibrations"].items():
        for target,result in targets.items():
            assert sum(row["minimum_ns"] for row in built if row["calibration"]==cal and row["successor_tag"]==target)==result["lower_ns"]
            for horizon,which in ((0,"core"),(100,"tail_100us")):
                rows=[v for v in windows if v["key"][1:]==[cal,horizon] and v["tag"]==target]
                hist={k:Counter() for k in ("states_ns","quality","leaves","inclusive","cuda_api","native_scope")}
                num=0
                for r in rows:
                    hist["states_ns"].update(r["states_ns"])
                    for axis,field in (("cuda_api","running_api"),("native_scope","running_native")):
                        hist[axis].update({names.get(k,k):v for k,v in r[field].items()})
                    for hit in r["samples"]:
                        m,f=hit["module"],hit["exact"];num+=1
                        hist["leaves"][m+"!"+(f or "?")]+=1
                        hist["quality"]["function" if f else "module" if m!="unknown" else "unresolved"]+=1
                        hist["inclusive"].update({syms[i][0]+"!"+syms[i][1] for i in hit["stack_ids"] if syms[i][1]})
                actual=dict(nonempty=sum(r["end"]>r["start"] for r in rows),core_ns=sum(r["end"]-r["start"] for r in rows),
                            sample_count=num,joint_same_scope_outside_api_running_ns=sum(r["J_ns"] for r in rows),
                            running_context_ns={axis:hist.pop(axis) for axis in ("cuda_api","native_scope")},**hist)
                assert logical(actual)==logical(result[which]),(target,cal,which,actual,result[which])
    return dict(all_gap_keys=summary["gaps"],calibrated_target_rows=len(built),sensitivity_rows=n,entries_per_sensitivity_row=7,
                core_terminal_profiles_compared=8,all_integer_counts_equal=True,
                map_comparison="absent and explicit zero bins are equivalent; every nonzero bin including inclusive callers is compared")


if __name__=="__main__":
    out,bundle,trace=map(Path,sys.argv[1:])
    result=compare(out,bundle,trace)
    (out/"attachment-comparison.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())
