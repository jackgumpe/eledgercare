"""Evaluate one capture with the same treatment-blind scheduler extraction for either arm."""
import bisect
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys
import zlib
from score import read_run, stable_segments
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"WP-0058"))
from symbols import named_ranges

def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):
    return json.loads(path.read_bytes())
def crc_binding(rows,worker,clock):
    lib=Path(os.environ["SystemRoot"])/"System32/ntdll.dll"
    entries={};hits=[]
    for r in rows:
        key=(r["guid"],r["age"],r["size"])
        if key not in entries:
            table=named_ranges(lib,dict(pdb=key[0],age=key[1],size=key[2]))
            start=worker["crc_rva"]
            entries[key]=(start,table.get(start,(0,None))[0],table.get(start,(0,None))[1])
        lo,hi,name=entries[key]
        if name=="RtlComputeCrc32" and lo<=r["rva"]<hi and any(p["start"]<=r["q"]+clock[0]<=r["q"]+clock[1]<p["end"] for p in worker["phases"] if p["name"].startswith("compute")):
            hits.append(dict(**r,entry_rva=lo,end_exclusive=hi,symbol=name))
    return dict(count=len(hits),witness=hits[0] if hits else None,ntdll_sha256=sha(lib))

def assess(folder,expected_arm):
    cap=read(folder/"capture.json");worker=read(folder/"worker.json");tr=read(folder/"filtered.json")
    summary=read_run(worker,tr)
    profiles=cap["end_stats"];w=worker["phases"]
    observed={(r[0],r[1]):[] for r in tr["life"]}
    for kind,opcode,tick in tr["life"]:observed[kind,opcode].append(tick)
    starts=[observed.get((k,1),[]) for k in ("process","thread")]
    stops=[observed.get((k,2),[]) for k in ("process","thread")]
    v,u=summary["clock"];phase=summary["phases"];start=w[0]["start"];end=w[-1]["end"]
    expected=zlib.crc32(b"F"*2**22)
    joined=all(len(ts)==1 and ts[0]+u<=start for ts in starts) and all(len(ts)==1 and ts[0]+v>=end for ts in stops)
    report=crc_binding(tr["ntdll_samples"],worker,summary["clock"])
    types=("CSwitch","ReadyThread","SampledProfile");hist=tr["attachments"]
    on=expected_arm=="ON"
    coverage=[[int(v) for v in line.split(",")] for line in tr["core_coverage"]]
    cpu_retained=bool(coverage) and bool(starts[0]) and all(int(lo)<=starts[0][0] for cpu,lo,hi in coverage)
    raw_headers=tr["raw_headers"]
    segments=stable_segments(tr["events"])
    markers_in_running=all(any(a<=q<b and state=="running" for a,b,state in segments) for _,q in tr["markers"])
    witness=read(folder/"witness.json")
    intervals=[r["payload"] for r in witness["intervals"] if int(r["payload"]["SampleSource"])==0]
    expected_guid={r["guid"].lower() for r in tr["ntdll_samples"] if r["age"]==1}
    pdbh="44294cbd-55e8-cd67-b3d5-6b689f03152d"
    hits=[r for r in witness["ntdll"] if r["name"]=="crc32_sse42_simd_" and r["caller"]=="crc32_z"
          and r["guid"].lower()==pdbh and pdbh in expected_guid and r["age"]==1
          and any(p["start"]<=r["q"]+v<=r["q"]+u<p["end"] for p in w if p["calls"])]
    report.update(optimized_crc_leaf_count=len(hits),optimized_crc_witness=hits[0] if hits else None)

    checks=dict(header_clock=bool(raw_headers) and all(x["flags"]==1 and x["freq"]==worker["freq"] for x in raw_headers) and v<=0<=u,
        markers_in_running=markers_in_running, sample_interval_observed=bool(intervals) and all(int(r["NewInterval"])==10000 and int(r["OldInterval"])==10000 for r in intervals),
        no_wrap=cpu_retained,worker_images=tr["worker_image_events"]>0,
        raw_header_loss=bool(raw_headers) and all(x["lost"]==x["buffers_lost"]==0 for x in raw_headers),
        raw_stack_record=(sum(tr["raw_stack_counts"].values())>0 if on else sum(tr["raw_stack_counts"].values())==0),
        recorder=(cap.get("failure") is None and cap["arm"]==expected_arm and cap["start_rc"]==cap["worker_rc"]==cap["effective_status_rc"]==cap["stop_rc"]==0 and cap["returned"]),
        profile=cap["profile_sha256"]==sha(HERE/"profiles"/(expected_arm.lower()+".wprp")),
        both_collectors=len(profiles)==2 and set(profiles)==set(cap["start_stats"]),
        collector_losses=all(p[k]==0 for s in (profiles,cap["start_stats"]) for p in s.values() for k in ("events_lost","log_buffers_lost","rt_buffers_lost")),
        etlx_loss=tr["lost"]==0,interval_ms=tr["step_ms"]==1,raw_qpc=worker["freq"]==tr["freq"] and 0<worker["freq"] and u-v<=worker["freq"]//1000,
        bound_lifetime=joined,medium_normal_priority=worker["medium"] and worker["priority_class"]==32,
        work=[p["name"] for p in w]==["compute1","sleep1","compute2","sleep2"] and worker["input_bytes"]==2**22 and worker["warm"]==[expected]*8 and all(
            (p["calls"],p["sum"])==((256,(256*expected)%(2**32)) if p["name"].startswith("compute") else (0,0)) for p in w),
        base_events=all(hist.get(k,{}).get("base",0)>0 for k in types),
        stack_delivery=all(hist.get(k,{}).get("attached",0)>0 if on else hist.get(k,{}).get("attached",0)==0 for k in types),
        crc_on_witness=(not on or report["count"]>0 or bool(hits)),
        sleep_blocked=all(phase[k]["ticks"]["blocked"]*1000>=350*worker["freq"] for k in ("sleep1","sleep2")),
        compute_running=all(phase[k]["ticks"]["running"]>0 for k in ("compute1","compute2")),
        closure=all(sum(p["ticks"].values())==p["elapsed"] for p in phase.values()))
    # Magnitude-based qualification criteria are not used to select scored outcomes.
    scored_checks={k:b for k,b in checks.items() if k not in {"sleep_blocked","compute_running","crc_on_witness"}}
    return dict(unit=cap["unit"],arm=expected_arm,pid=worker["pid"],tid=worker["tid"],checks=checks,qualifies=all(checks.values()),
                scored_valid=all(scored_checks.values()),summary=summary,attachments=hist,crc=report)

def filtered(folder,assessed):
    tr=read(folder/"filtered.json");w=read(folder/"worker.json")
    return dict(id=assessed["unit"],arm=assessed["arm"],pid=w["pid"],tid=w["tid"],phases=w["phases"],t0=w["phases"][0]["start"],
                t1=w["phases"][-1]["end"],freq=w["freq"],map_lo=assessed["summary"]["clock"][0],map_hi=assessed["summary"]["clock"][1],
                events=tr["events"],life=tr["life"],worker_marks=w["markers"],trace_marks=tr["markers"],
                interval_events=read(folder/"witness.json")["intervals"],raw_headers=tr["raw_headers"],raw_stack_counts=tr["raw_stack_counts"],raw_stack_matches=tr["raw_stack_matches"],core_coverage=tr["core_coverage"],system_events=tr["system_events"],worker_image_events=tr["worker_image_events"],attachments=tr["attachments"],loss=tr["lost"],interval_ms=tr["step_ms"],crc=assessed["crc"])
