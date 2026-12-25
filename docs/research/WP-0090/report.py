"""Offline reconstruction of dense requests, first use and the last 512 steps. Durations in ns."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (WINDOWS, CASE, interaction, full_decision, SCHEDULE, sources, check_trace, check_cutoff, check_fixtures, PLAN, FILES, PAIRS,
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
    valid_slots=list(range(SLOTS))
    held=[]
    require(release["windows"]==WINDOWS and release["pairs"]==list(PAIRS) and release["disk"] ==
            dict(floor_bytes=10*GIB, admission_extra_bytes=GIB, run_limit_bytes=64*2**20)
            and release["observed"]["free_disk_bytes"]>=10*GIB+GIB, "schedule and disk")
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
            and opened["disk"]["free"] >= 10*GIB+GIB
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 10*GIB and s["bytes"] <= 64*2**20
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
                and phase[4] <= valid["mono"] <= start+420*10**9 and phase[4]-phase[0] == time["elapsed_ns"]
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
            require(page["first_choice_ns"]+page["decode_ns"]+page["tail_ns"]==page["elapsed_ns"],
                    "elapsed decomposition")
            g=t["projection"]
            begin,end=g["disposal"] or (0,0)
            require(end<=phase[2],"late disposal")
            if slot==3:
                require(g["digests"]==read(folder/"trace-1.json")["projection"]["digests"],
                        "reset mismatch")
            page.update(setup_ns=sum(b-a for a,b in g["capture"]),disposal_ns=end-begin,
                        first_step_ns=e[1][0]-e[0][0],visits=g["visits"],compared=g["compared"])
            if case==CASE:
                for key,(a,b) in WINDOWS.items():
                    page[key]=e[b][0]-e[a][0]
        pages.append(page)
    require(last < verified["mono"] and ended["mono"]<=start+420*10**9,"final verification")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0090-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return pages


def summarize(pages):
    require(len(pages)==SLOTS and [[p["case"],p["mode"]] for p in pages]==SCHEDULE and
            all(p["slot"]==i for i,p in enumerate(pages)),"population")
    tests={k:full_decision(pages,k) for k in ("elapsed_ns","decode_ns",*WINDOWS)}
    net=tests["elapsed_ns"]["results"]["G"]["totals"]["d"]
    passed=net>0 and all(tests[k]["decision"]=="faster" for k in ("elapsed_ns","decode_ns"))
    late=tests["late_ns"]["decision"]=="faster"
    persistent=late and tests["early_ns"]["decision"]=="faster"
    setups=[p["setup_ns"]+p["disposal_ns"] for p in pages if p["mode"]=="G"]
    require(len(setups)==8 and min(setups)>0,"first-use costs")
    return dict(pages=pages,contrasts=tests,net_ns=net,passed=passed,
                late_passed=late,persistent=persistent,combined=passed and persistent,costs_ns=setups,change=interaction(tests))


def analyze(folder):
    return summarize(audit(folder))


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
    print("change",summary["change"]["decision"])
    print("net",summary["net_ns"],"passed",summary["passed"],"late",summary["late_passed"],"persistent",summary["persistent"])


if __name__=="__main__":
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        brief(summary)
    else:
        print(json.dumps(summary,indent=2))
