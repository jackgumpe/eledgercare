"""Audit the nine histories offline, without a model or device."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe118 as r
from probe118 import need, digest
sys.path.insert(0,str(r.PRIOR))
from raw113 import source
import register113
import grade118 as grade
from audit import encode

E=HERE/"evidence"
C=HERE.parents[1]/"coordination/WP-0118"
GIB=2**30


def read(name):
    return json.loads((E/f"{name}.json").read_bytes())


def custody():
    release=json.loads((C/"release.json").read_bytes())
    receipt=json.loads((C/"source-review.json").read_bytes())
    opening, terminal, ret = (read(k) for k in ("opening","terminal","return"))
    need(release["source"]==receipt["start_revision"] and
         release["review"]==receipt["publication"] and
         receipt["report"].startswith("docs/agent-reports/eld-owner-probe/WP-0118/") and
         receipt["owner"]=="eld-owner-probe" and receipt["exit"]==0 and receipt["worktree_clean"]
         and receipt["metered_models"]==["claude-opus-5-6"] and receipt["effort_requested"]=="xhigh"
         and receipt["disposition"]=="accepted" and receipt["status"]=="success"
         and digest((HERE.parents[2]/receipt["report"]).read_bytes())==receipt["return_sha256"],"source review")
    need(release["schedule"]==r.SCHEDULE and release["slots"]==r.SLOTS and release["groups"]==r.GROUPS
         and release["references"]==r.references() and release["register"]==register113.identity()
         and release["rasters"]==digest((r.PLAN/"rasters.json").read_bytes())
         and len(ret["release_commit"])==40
         and opening["release_sha256"]==digest((C/"release.json").read_bytes()),"input bindings")
    need(release["from"]<=opening["utc"]<terminal["utc"]<=release["until"]<=release["from"]+1800
         and 0<terminal["mono"]-opening["mono"]<=r.SUITE*10**9,"lease duration")
    need(terminal["released"] and terminal["status"]==ret["status"]=="complete"
         and terminal["attempted"]==terminal["valid"]==ret["attempted"]==ret["valid"]==list(range(r.SLOTS))
         and terminal["not_started"]==ret["not_started"]==[] and read("decision")==dict(status="pass",completed=r.SLOTS)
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
    for i in range(r.SLOTS):
        start, valid = read(f"start-{i}"),read(f"valid-{i}")
        need(start["slot"]==valid["slot"]==i and last<=start["mono"]<valid["mono"]<=start["mono"]+420*10**9
             and digest((E/f"trial-{i}.json").read_bytes())==valid["sha256"],"slot receipt")
        last=valid["mono"]
    need(last<=check["mono"]<=done["mono"]<=terminal["mono"] and
         terminal["mono"]-start["mono"]<=420*10**9,"retirement")
    expected={f"{k}-{i}.json" for k in ("trial","start","valid") for i in range(r.SLOTS)}
    expected.update(f"{k}-{i}.json" for k in ("scores","output") for i in range(r.SLOTS))
    expected.update(k+".json" for k in ("begin-S","exit-S","loaded-S","verified-S","platform-S",
        "opening","terminal","observations","return","warm-output","warm-start","warm-verified","decision"))
    need(expected=={f.name for f in E.iterdir()},"record inventory")
    return ret


def reconstruct():
    ret = custody()
    inputs = r.inputs()
    result = []
    for i,row in enumerate(r.SCHEDULE):
        trial = read(f"trial-{i}")
        out,trace = read(f"output-{i}"),read(f"scores-{i}")
        need(trial["target"]==row and 0<trial["peak"]<=12*GIB and
             digest(encode(trace))==trial["scores"] and digest(encode(out))==trial["output"]
             and encode(trace)==(E/f"scores-{i}.json").read_bytes()
             and encode(out)==(E/f"output-{i}.json").read_bytes(),"record binding")
        need(r.verify(row,out,trace)==trial["verdict"],"replay")
        if i==0:
            need(encode(out)==r.SOURCE.read_bytes(),"stock identity")
        res = grade.score(row,out,trace,inputs)
        res["changes"] = trial["verdict"]["changes"]
        if i%3:
            stock = result[i-i%3]
            res["versus_stock"] = grade.against(stock,res)
            ref = read(f"output-{i-i%3}")["token_ids"]
            ids = out["token_ids"]
            j = next((j for j,(a,b) in enumerate(zip(ref,ids)) if a!=b),min(len(ids),len(ref)))
            res["common_ids"] = j
            res["same_output"] = out==read(f"output-{i-i%3}")
            res["first_difference_explained"] = (j==res["changes"][0] if res["changes"] else res["same_output"])
        result.append(res)
    need(sum(len(q["events"]) for q in result)<=r.MAX_EVENTS,"event budget")
    short = []
    for q in result:
        info = grade.short(q)
        for key in ("changes","first_difference_explained","common_ids","same_output"):
            if key in q:
                info[key] = q[key]
        short.append(info)
    return dict(slots=len(result),summary=short,results=result,release=ret["release_commit"])


if __name__=="__main__":
    facts = reconstruct()
    if sys.argv[1:]==["details"]:
        print(json.dumps(facts,indent=2))
    else:
        assert not sys.argv[1:]
        print(json.dumps(facts["summary"],indent=2))
