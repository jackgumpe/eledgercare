"""Reconcile two frozen and separately authored returns using integer witnesses."""
import csv
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
from operator_join import read_rows

def csv_rows(path):
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))

def reconcile(out,review):
    left=read_rows(out/"target-rows.jsonl.gz")
    right={(1+int(r["gap_index"]),r["calibration"]):r for r in csv_rows(review/"target_gaps_3624.csv")}
    mapping=dict(forward="succ_forward",device="device",context="context",stream="stream",
                 predecessor_corr="pred_corr",successor_corr="succ_corr",suffix_witness_corr="earliest_future_corr",preceding_end_D="e_ns",
                 next_start_D="s_ns",entry_H="a_ns",return_H="b_ns",earliest_later_entry_H="f_ns",delta_lo="d_to_h_lo_ns",
                 delta_hi="d_to_h_hi_ns",eta_lo="h_to_q_lo_ns",eta_hi="h_to_q_hi_ns",minimum_ns="L_ns",
                 core_start_Q="C_start_ns",core_end_Q="C_end_ns",terminal_start_Q="B100_start_ns",terminal_end_Q="B100_end_ns")
    mismatch=Counter(); first={}; checked=Counter(); missing=Counter()
    def test(kind,key,observed,other):
        checked[kind]+=1
        if observed!=other:
            mismatch[kind]+=1
            first.setdefault(kind,dict(key=key,chair=observed,peer=other))
    for r in left:
        key=(r["gap_index"],r["calibration"])
        q=right[key]
        for a,b in mapping.items():
            if not q[b] and b.startswith(("C_", "B100_")):
                prefix=b.split("_")[0]
                assert q[prefix+"_empty"]=="1" and int(q[prefix+"_len_ns"])==0
                assert (r["core_start_Q"]==r["core_end_Q"] if prefix=="C" else r["terminal_start_Q"]==r["terminal_end_Q"])
            else:test(a,key,r[a],int(q[b]))
        test("successor",key,r["successor_tag"],q["target_label"])
    att=read_rows(out/"attribution-rows.jsonl.gz")
    independent={(1+int(r["gap_index"]),r["calibration"],r["window"]):r for r in csv_rows(review/"target_attribution_rows.csv")}
    op=read_rows(out/"operator-rows.jsonl.gz")
    for r,o in zip(att,op,strict=True):
        i,c,t=r["key"];win="C" if t==0 else "B"+str(t)
        q=independent.get((i,c,win))
        if q is None:
            missing[win]+=1;continue
        z=r["states_ns"];fields={"W_ns":r["end"]-r["start"],"J_merged_ns":r["J_ns"],"samples_W":len(r["samples"]),
            "samples_W_exact":sum(bool(a["exact"]) for a in r["samples"]),"samples_J":len(o["J_point_samples"]),
            "samples_J_exact":sum(bool(a["exact"]) for a in o["J_point_samples"]),
            "running_outside_api_ns":r["running_api"].get("outside",0),
            "running_cudaLaunchKernel_ns":r["running_api"].get("cudaLaunchKernel",0),
            "running_matching_scope_ns":r["running_native"].get(r["tag"],0)}
        for k in ("running","ready","waiting","unknown"):fields[k+"_ns"]=z.get(k,0)
        for k,v in fields.items():test(k,(i,c,win),v,int(q[k]))
        label="C" if t==0 else "B"+str(t)
        for side,where in (("start","start"),("end","end")):
            value=right[i,c][label+"_"+side+"_ns"]
            if value:test(label+"_"+side+"_ns",r["key"],r[where],int(value))
            else:test(label+"_empty",r["key"],r["start"]==r["end"],right[i,c][label+"_empty"]=="1")
    return dict(gap_numbering="chair uses successor index, peer uses predecessor index; chair=peer+1. Every paired predecessor/successor correlation is checked.",target_rows=len(left),unique_peer_target_keys=len(right),chair_window_rows=len(att),unique_peer_window_keys=len(independent),
                checks=dict(checked),differences=dict(mismatch),first_difference=first,missing_windows=dict(missing))
if __name__=="__main__":
    out,rev=map(Path,sys.argv[1:]);result=reconcile(out,rev)
    (out/"independent-comparison.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())
