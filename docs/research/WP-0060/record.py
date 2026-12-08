"""Acquire a single assigned CRC worker with its own named memory-mode recorder."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
import shutil
from telemetry import sessions,host

HERE=Path(__file__).resolve().parent
WPR=Path(os.environ["SystemRoot"])/"System32/wpr.exe"
WORKER=Path(os.environ["LOCALAPPDATA"])/"Programs/Python/Python312/pythonw.exe"
PRIVATE=Path.home()/"eLedgerCare-Speed/WP-0060"

def save(path,value):
    path.write_bytes((json.dumps(value,indent=2)+"\n").encode())

def run(argv,path,limit):
    p=subprocess.run(list(map(str,argv)),capture_output=True,timeout=limit)
    path.write_bytes(p.stdout+p.stderr)
    return p.returncode

def acquire(unit,arm):
    if os.environ.get("CODEX_THREAD_ID")!="01a20a53-eec1-72c1-864c-9f8be8f4aff5":raise ValueError("coordinator binding")
    gate=json.loads((PRIVATE/"acquisition-release.json").read_bytes())
    if gate["allowed"].get(unit)!=arm:raise ValueError("unreleased unit")
    if unit.startswith("p") and not gate.get("qualified"):raise ValueError("qualification incomplete")
    for rel,digest in gate["sources"].items():
        if hashlib.sha256((HERE/rel).read_bytes()).hexdigest()!=digest:raise ValueError("source binding: "+rel)
    out=PRIVATE/"native"/unit
    out.mkdir(parents=True,exist_ok=False)
    profile=HERE/"profiles"/(arm.lower()+".wprp")
    guid=uuid.uuid4().hex;name="eld060-"+guid
    receipt=dict(unit=unit,arm=arm,instance=name,profile_sha256=hashlib.sha256(profile.read_bytes()).hexdigest(),
                 start_utc_ns=time.time_ns(),owned=False,workspace_free_before=shutil.disk_usage(out).free)
    try:
        if receipt["workspace_free_before"]<4*2**30:raise RuntimeError("free space floor")
        occupied=sum(f.stat().st_size for f in (PRIVATE/"native").rglob("*") if f.is_file())
        if occupied+300*2**20>6*2**30:raise RuntimeError("reserved capture budget")
        before=sessions()
        if any(x.lower().startswith("wpr_initiated") for x in before):raise RuntimeError("existing WPR recording")
        receipt["other_session_keys"]=sorted(hashlib.sha256(x.encode()).hexdigest()[:16] for x in before)
        receipt["telemetry_start"]=host(out)
        receipt["start_rc"]=run([WPR,"-start",str(profile)+"!Fixed.Verbose","-instancename",name],out/"start.log",20)
        if receipt["start_rc"]:raise RuntimeError("WPR start failed")
        receipt["owned"]=True
        begun=sessions();owned=[x for x in begun if x not in before and name.lower() in x.lower()]
        receipt["owned_names"]=owned
        receipt["start_stats"]={x:begun[x] for x in owned}
        receipt["effective_status_rc"]=run([WPR,"-status","profiles","collectors","-details","-instancename",name],out/"effective.log",15)
        receipt["worker_rc"]=run(["pwsh","-NoProfile","-File",HERE/"limited.ps1",WORKER,HERE/"worker.py",out/"worker.json",name],out/"worker.log",60)
        final=sessions()
        receipt["end_stats"]={x:final[x] for x in owned if x in final}
        receipt["unrelated_sessions_changed"]=set(final)-set(owned)!=set(before)
    except Exception as exc:
        receipt["failure"]=str(exc)
    finally:
        if receipt["owned"]:
            stop_start=time.monotonic_ns()
            try:
                receipt["stop_rc"]=run([WPR,"-stop",out/"capture.etl","-skipPdbGen","-instancename",name],out/"stop.log",40)
            finally:
                receipt["stop_duration_ns"]=time.monotonic_ns()-stop_start
                remaining=sessions()
                if any(name.lower() in x.lower() for x in remaining):
                    receipt["cancel_owned_rc"]=run([WPR,"-cancel","-instancename",name],out/"cancel.log",20)
        receipt["returned"]=not any(name.lower() in x.lower() for x in sessions())
        receipt["telemetry_end"]=host(out);receipt["end_utc_ns"]=time.time_ns()
        save(out/"capture.json",receipt)
    return receipt
if __name__=="__main__":
    result=acquire(*sys.argv[1:]);print(result["unit"],result.get("start_rc"),result.get("worker_rc"),result.get("stop_rc"),result["returned"])
