"""Audit this one-call experiment offline, without a model or device."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rules115 as r
from rules115 import need, digest
sys.path.insert(0,str(r.PRIOR))
from raw113 import source
import register113
from audit import encode

E=HERE/"evidence"
C=HERE.parents[1]/"coordination/WP-0115"
GIB=2**30


def read(name):
    return json.loads((E/f"{name}.json").read_bytes())


def custody():
    release=json.loads((C/"release.json").read_bytes())
    receipt=json.loads((C/"source-review.json").read_bytes())
    opening, terminal, ret = (read(k) for k in ("opening","terminal","return"))
    need(release["source"]==receipt["start_revision"]=="3421b6e5a9d3ea7377110b3fb3de6700b526a2c9" and
         release["review"]==receipt["publication"]=="966b7d909d749bc2c5138ebc9ff9292267ad0d19" and
         receipt["owner"]=="eld-owner-probe" and receipt["exit"]==0 and receipt["worktree_clean"]
         and receipt["metered_models"]==["claude-opus-5-6"] and receipt["effort_requested"]=="xhigh"
         and receipt["disposition"]=="accepted" and receipt["status"]=="success"
         and digest((HERE.parents[2]/receipt["report"]).read_bytes())==receipt["return_sha256"],"source review")
    need(release["schedule"]==r.SCHEDULE and release["slots"]==4 and release["groups"]==r.GROUPS
         and release["references"]==r.references() and release["register"]==register113.identity()
         and release["rasters"]==digest((r.PLAN/"rasters.json").read_bytes())
         and ret["release_commit"]=="1888c680c8c61a672fe6c1ecf471240e3efad7a6"
         and opening["release_sha256"]==digest((C/"release.json").read_bytes()),"input bindings")
    need(release["from"]<=opening["utc"]<terminal["utc"]<=release["until"]<=release["from"]+2400
         and 0<terminal["mono"]-opening["mono"]<=r.SUITE*10**9,"lease duration")
    need(terminal["released"] and terminal["status"]==ret["status"]=="complete"
         and terminal["attempted"]==terminal["valid"]==ret["attempted"]==ret["valid"]==list(range(4))
         and terminal["not_started"]==ret["not_started"]==[] and read("decision")==dict(status="pass",completed=4)
         and not (E/"failure.json").exists(),"complete coverage")
    need(ret["supervisor_and_worker_absent"] and ret["service_inactive"] and ret["file_lock_reacquired_and_returned"]
         and ret["compute_jobs_at_recheck"]==terminal["gpu"]["compute"]==opening["gpu"]["compute"]==0,
         "independent return")
    samples=read("observations")
    need(len(samples)==ret["samples"]==terminal["observations"] and
         all(x["compute"] in (0,1) for x in samples) and
         max(x["owned_mib"] for x in samples)==ret["peak_owned_mib"]>0 and
         min(x["free"] for x in samples)==ret["min_free_disk_bytes"]>=10*GIB and
         max(x["bytes"] for x in samples)==ret["peak_directory_sample_bytes"]<=64*2**20
         and ret["log_size"]<=16*2**20 and opening["gpu"]["free_mib"]>=10240
         and opening["disk"]["free"]>=10*GIB+256*2**20,"resource bounds")
    platform=read("platform-S")
    need(platform["device_uuid"]==release["gpu"]["uuid_sha256"] and platform["device_count"]==1
         and platform["bf16"] and platform["python"]=="3.12.10" and platform["torch"]=="2.13.0+cu130"
         and platform["os"]=="Linux","platform")
    begin,loaded,check,done=(read(k+"-S") for k in ("begin","loaded","verified","exit"))
    need(begin["pid"]==done["pid"] and ret["workers"]==[done["pid"]]
         and terminal["returncode"]==done["returncode"]==0 and done["gpu"]["compute"]==0
         and loaded["weights"]==check["weights"] and loaded["modules"]==check["modules"],"worker")
    warm=read("warm-verified")
    prior=HERE.parent/"WP-0098/evidence"
    need(digest((E/"warm-output.json").read_bytes())==warm["sha256"]==release["warm_sha256"]
         and (E/"warm-output.json").read_bytes()==(prior/"output-0.json").read_bytes()
         and all(warm[k]==json.loads((prior/f"{k}-S.json").read_bytes()) for k in ("cutoff","fixtures"))
         and 0<warm["peak"]<=12*GIB,"warm-up")
    need(opening["mono"]<=begin["mono"]<=loaded["ready_ns"]<=read("warm-start")["mono"]<=warm["mono"]
         <=read("start-0")["mono"]<=begin["mono"]+600*10**9 and
         warm["mono"]-read("warm-start")["mono"]<=420*10**9,"startup")
    last=warm["mono"]
    for i in range(4):
        start, valid = read(f"start-{i}"),read(f"valid-{i}")
        need(start["slot"]==valid["slot"]==i and last<=start["mono"]<valid["mono"]<=start["mono"]+420*10**9
             and digest((E/f"trial-{i}.json").read_bytes())==valid["sha256"],"slot receipt")
        last=valid["mono"]
    need(last<=check["mono"]<=done["mono"]<=terminal["mono"] and
         terminal["mono"]-start["mono"]<=420*10**9,"retirement")
    expected={f"{k}-{i}.json" for k in ("trial","start","valid") for i in range(4)}
    expected.update(f"{k}-w{row[0]:02}.json" for k in ("scores","output") for row in r.SCHEDULE)
    expected.update(k+".json" for k in ("begin-S","exit-S","loaded-S","verified-S","platform-S",
        "opening","terminal","observations","return","warm-output","warm-start","warm-verified","decision"))
    need(expected=={f.name for f in E.iterdir()},"record inventory")
    return ret


def score(i,row,inputs):
    case=f"w{row[0]:02}"
    trial=read(f"trial-{i}")
    out,trace = read(f"output-{case}"),read(f"scores-{case}")
    need(trial["target"]==row and 0<trial["peak"]<=12*GIB and
         digest(encode(trace))==trial["scores"] and digest(encode(out))==trial["output"]
         and encode(trace)==(E/f"scores-{case}.json").read_bytes()
         and encode(out)==(E/f"output-{case}.json").read_bytes(),
         "capture integrity")
    if i==0:
        need(encode(out)==r.reference_path(row).read_bytes(),"control drift")
    source.validate(out,case,inputs)
    verdict=r.evaluate(row,out["token_ids"],trace)
    need(verdict==trial["verdict"],"independent score readback")
    return dict(verdict,count=out["count"],peak_reserved=trial["peak"],
                hashes=[{k:v["sha256"] for k,v in x["vectors"].items()} for x in trace["observations"]])


def collect():
    ret=custody()
    inputs=register113.validate(json.loads((r.PLAN/"rasters.json").read_bytes()))
    results=[score(i,row,inputs) for i,row in enumerate(r.SCHEDULE)]
    return dict(replays=results,generated_ids=sum(a["count"] for a in results),
                complete_windows=len(results),peak_owned_mib=ret["peak_owned_mib"])


if __name__=="__main__":
    print(json.dumps(collect(),sort_keys=True,indent=2))
