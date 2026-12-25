"""Offline replay of the projection and whole-request gates. Durations in ns."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (local_result, LOCAL, N, DEPTH, full_decision, SCHEDULE, sources, check_trace, check_cutoff, check_fixtures, PLAN, FILES, PAIRS,
                   SUITE, SLOTS, expected_inputs, reference, verify_output)
from audit import COORD, GIB, encode, read, require, sha
from inputs import expected_rgb


REFERENCE = HERE.parent / "WP-0067/evidence"



def audit(folder):
    release = read(PLAN / "release.json")
    inputs = read(PLAN / "rasters.json")
    require(release["sources"]==sources(),"fixture")
    receipt = read(PLAN/"source-review.json")
    require(receipt["publication"]==release["review"] and receipt["start_revision"]==release["source"]
            and receipt["metered_models"]==["claude-opus-5-6"] and receipt["effort_requested"]=="xhigh"
            and receipt["exit"]==0 and receipt["worktree_clean"] and receipt["owner"]=="eld-owner-probe"
            and receipt["return_sha256"]==sha((HERE.parents[2]/receipt["report"]).read_bytes()), "review receipt")
    benchmark = read(folder/"local.json")
    gate = local_result(benchmark)
    require(gate==read(folder/"gate.json") and release["local"]==LOCAL and
            benchmark["checks"]==read(folder/"parity.json"),"local gate")
    count=SLOTS if gate["advance"] else 2
    valid_slots=list(range(count))
    held=list(range(count,SLOTS))
    for mode in "DV":
        require((folder/f"live-{mode}.json").exists()==gate["advance"],"diagnostic gate")
    if gate["advance"]:
        x=read(folder/"live-D.json")
        require(x==read(folder/"live-V.json") and x["visits"]==N*DEPTH and
                len(x["downstream"])==64 and x["tensors"]==benchmark["checks"]["eager"],
                "downstream parity")
    require(all(not (folder/f"{key}-{i}.json").exists() for i in held for key in
                ("valid","start","raw","trace","output","time")),"ineligible slot")
    require(release["pairs"]==list(PAIRS) and release["disk"] ==
            dict(floor_bytes=13*GIB, admission_extra_bytes=512*2**20, run_limit_bytes=64*2**20)
            and release["observed"]["free_disk_bytes"]>=13*GIB+512*2**20, "schedule and disk")
    check_fixtures(read(folder/"fixtures.json"))
    require(release["rasters"] == sha((PLAN/"rasters.json").read_bytes()), "frozen inputs")
    for case, (src, digest, _, pages) in FILES.items():
        require(sha((HERE.parents[2]/src).read_bytes())==digest and
                [(r["source"],r["source_sha256"],r["page"],r["rgb_sha256"]) for r in inputs[case]] ==
                [(src,digest,p,h) for p,h in zip(pages,expected_rgb(case),strict=True)], "source identity")
    opened = read(folder / "opening.json")
    ended = read(folder / "terminal.json")
    samples = read(folder / "observations.json")
    loaded, verified = read(folder / "loaded.json"), read(folder / "verified.json")
    require(release["schedule"] == list(SCHEDULE) and release["slots"] == len(SCHEDULE)
            and release["installed"] == sha((COORD/"installed.json").read_bytes()) and
            opened["release_sha256"] == sha((PLAN / "release.json").read_bytes())
            and release["preflight"] == sha((COORD / "preflight.json").read_bytes()), "release pin")
    require(release["from"] <= opened["utc"] <= ended["utc"] < release["until"]
            and opened["mono"] < loaded["ready_ns"] <= opened["mono"]+600*10**9
            and verified["mono"] <= ended["mono"] <= opened["mono"]+SUITE*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == valid_slots
            and ended["not_started"]==held
            and ended["status"] == "complete" and ended["released"] and ended["returncode"] == 0
            and not (folder/"failure.json").exists(), "series incomplete")
    require(opened["gpu"]["compute"] == ended["gpu"]["compute"] == 0
            and opened["disk"]["free"] >= 13*GIB+512*2**20
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 13*GIB and s["bytes"] <= 64*2**20
                    and opened["mono"] <= s["mono"] <= s["observed_ns"] <= ended["mono"] for s in samples), "resource observations")
    require(read(folder/"platform.json") == read(REFERENCE/"platform.json")
            and loaded["modules"] == verified["modules"] == read(REFERENCE/"loaded.json")["modules"]
            and loaded["weights"] == verified["weights"] == read(REFERENCE/"loaded.json")["weights"],
            "runtime drift")
    pages = []
    last = loaded["ready_ns"]
    ref = reference()
    require(inputs==expected_inputs(),"inputs")
    for slot in valid_slots:
        case,mode = SCHEDULE[slot]
        def item(kind):
            return read(folder / f"{kind}-{slot}.json")
        row, raw, time, valid = map(item, ("output","raw","time","valid"))
        verify_output(row,slot,inputs,ref)
        require(encode(row) == (folder/f"output-{slot}.json").read_bytes()
                and valid["path"] == "triton" and time["sha256"] == valid["sha256"] == sha(encode(row)),
                "stock mismatch")
        native, = raw["native"]
        require(native["text"] == raw["raw"] == row["raw"] and native["token_ids"] == row["token_ids"]
                and raw["count"] == row["count"] and native["prompt_len"] == len(row["witness"]["prompt_ids"])
                and native["finish_reason"] == row["stop"] and native["num_pages_out"] == row["pages"]
                and native["expected_pages"] == row["expected"] and valid["modules"] == loaded["modules"], "raw linkage")
        phase = time["phase_ns"]
        require(item("start")["slot"] == slot, "start identity")
        start = item("start")["mono"]
        require(last <= start <= phase[0] and sorted(phase) == phase and len(phase) == 5
                and phase[4] <= valid["mono"] <= start+360*10**9 and phase[4]-phase[0] == time["elapsed_ns"]
                and 0 < time["cuda_max_reserved_bytes"] <= 12*GIB, "slot envelope")
        last = valid["mono"]
        page = dict(slot=slot, case=case, mode=mode, elapsed_ns=time["elapsed_ns"], output_sha256=valid["sha256"],
                    peak_reserved_bytes=time["cuda_max_reserved_bytes"],
                    peak_allocated_bytes=time["cuda_max_allocated_bytes"], peak_host_kib=time["peak_host_kib"],
                    render_ns=phase[1]-phase[0],tokens=row["count"])
        require(0<page["peak_allocated_bytes"]<=page["peak_reserved_bytes"]
                and valid["stock_checked"] is True, "memory or identity")
        require((folder/f"trace-{slot}.json").exists() == (slot>0), "trace schedule")
        page.update(infer_ns=phase[2]-phase[1],finish_ns=phase[3]-phase[2],write_ns=phase[4]-phase[3],
                    thread_cpu_us=sum(time["thread_user_system_us"]),decode_ns=None,
                    context=[s["context"] for s in samples if phase[0]<=s["mono"]<=s["observed_ns"]<=phase[4]])
        if slot>0:
            t = item("trace")
            check_trace(t, slot, row["token_ids"])
            e,p = t["choices"],t["prefill"]
            require(phase[1] <= p[0] < p[1] < e[0][0] < e[-1][0] <= phase[2], "selection envelope")
            page.update(input_ns=p[1]-p[0], first_choice_ns=e[0][0]-phase[0],
                        decode_ns=e[-1][0]-e[0][0],tail_ns=phase[4]-e[-1][0])
            if slot==1:
                require(phase[4]<benchmark["setup"][0] and benchmark["runs"][-1]["end"]<last,
                        "local benchmark timing")
        pages.append(page)
    require(last < verified["mono"] and ended["mono"]<=start+360*10**9,"final verification")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0089-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    final=read(folder/"reset.json")
    a,b=final["interval"]
    require(final["released"] and final["per_layer"]==[N*(27 if gate["advance"] else 18)]*DEPTH
            and 0<final["peak"]<=12*GIB and max(phase[4],benchmark["runs"][-1]["end"])<a<b<last,
            "reset time or coverage")
    return pages,gate,b-a


def analyze(folder):
    pages,gate,reset=audit(folder)
    cost=gate["setup_ns"]+reset
    summary=dict(pages=pages,local=gate,reset_ns=reset,overhead_ns=cost,recovery_ns=None,
                 contrasts={},passed=False)
    if gate["advance"]:
        tests={k:full_decision(pages,k) for k in ("elapsed_ns","decode_ns")}
        tests["charged_ns"]=full_decision(pages,"elapsed_ns",cost)
        net=tests["elapsed_ns"]["results"]["G"]["totals"]["d"]-cost
        passed=net>0 and all(tests[k]["decision"]=="faster" for k in ("elapsed_ns","decode_ns"))
        summary.update(contrasts=tests,recovery_ns=net,passed=passed)
    return summary


def verify(folder):
    inventory = read(PLAN/"checks.json")
    require({str(f.relative_to(folder)):sha(f.read_bytes())
             for f in folder.rglob("*") if f.is_file()}==inventory["files"],"inventory")
    release = read(PLAN/"release.json")
    require(inventory["source"]==release["source"] and
            inventory["release_revision"]==read(folder/"return.json")["release_commit"] and
            inventory["matches_before_and_after"]=={k:release[k] for k in ("installed","preflight","rasters")},
            "checks and release")
    result = analyze(folder)
    require(json.loads(json.dumps(result))==read(PLAN/"summary.json"),"summary")
    return result


def brief(summary):
    print(len(summary["pages"]),"valid slots")
    for key,test in summary["contrasts"].items():
        print(key,test["decision"],test["repeat"],test["veto"])
        for name,r in test["results"].items():
            print(name,r["advance"],r["slowdown"],r["median"],r["m"],r["hurdle"])
    for k,r in summary["local"]["results"].items():
        print(k,r["advance"],r["median"],r["m"],r["hurdle"])
    print("cost",summary["overhead_ns"],"net",summary["recovery_ns"],"passed",summary["passed"])


if __name__=="__main__":
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        brief(summary)
    else:
        print(json.dumps(summary,indent=2))
