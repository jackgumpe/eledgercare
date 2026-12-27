"""Replay the complete diagnostic and count reply readiness, transfer and guard costs."""
from pathlib import Path
from statistics import median
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (SCHEDULE, GROUPS, OWNER, POLICIES, sources, check_trace, check_cutoff,
                        check_fixtures, PLAN, FILES, SUITE, SLOTS, expected_inputs, reference,
                        verify_output, PAIRS, ARMS,
                        CASES, JOIN_HASH, STOCK, assemble, accuracy, coverage, scale)
import allocator
import bridge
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
    require(release["pairs"]==PAIRS and release["groups"]==GROUPS and release["disk"] ==
            dict(floor_bytes=10*GIB, admission_extra_bytes=128*2**20, run_limit_bytes=64*2**20)
            and release["observed"]["free_disk_bytes"]>=10*GIB+128*2**20, "schedule and disk")
    require(release["rasters"] == sha((PLAN/"rasters.json").read_bytes()), "frozen inputs")
    for case, (src, digest, _, pages) in FILES.items():
        require(sha((HERE.parents[2]/src).read_bytes())==digest and
                [(r["source"],r["source_sha256"],r["page"],r["rgb_sha256"]) for r in inputs[case]] ==
                [(src,digest,p,h) for p,h in zip(pages,expected_rgb(case),strict=True)], "source identity")
    opened = read(folder / "opening.json")
    ended = read(folder / "terminal.json")
    samples = read(folder / "observations.json")
    require(release["schedule"] == list(SCHEDULE) and release["slots"] == len(SCHEDULE)
            and release["installed"] == sha((COORD/"installed.json").read_bytes()) and
            opened["release_sha256"] == sha((PLAN / "release.json").read_bytes())
            and release["preflight"] == sha((COORD / "preflight.json").read_bytes()), "release pin")
    require(release["from"] <= opened["utc"] <= ended["utc"] < release["until"]
            and opened["mono"] < ended["mono"] <= opened["mono"]+SUITE*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == valid_slots
            and ended["not_started"]==held
            and ended["status"] == "complete" and ended["released"] and ended["returncode"] == 0
            and not (folder/"failure.json").exists(), "series incomplete")
    require(opened["gpu"]["compute"] == ended["gpu"]["compute"] == 0
            and opened["disk"]["free"] >= 10*GIB+128*2**20
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 10*GIB and s["bytes"] <= 64*2**20
                    and opened["mono"] <= s["mono"] <= s["observed_ns"] <= ended["mono"] for s in samples), "resource observations")
    require([s["mono"] for s in samples]==sorted(s["mono"] for s in samples)
            and all(s["owner"] in POLICIES for s in samples),"sample order")
    pages = []
    last = opened["mono"]
    ref = reference()
    require(inputs==expected_inputs(),"inputs")
    pids=set()
    for owner in POLICIES:
        def item(key):
            return read(folder/f"{key}-{owner}.json")
        begin,exit_row,loaded,verified=map(item,("begin","exit","loaded","verified"))
        require(begin["pid"]==exit_row["pid"] and begin["pid"] not in pids and
                begin["gpu"]["compute"]==exit_row["gpu"]["compute"]==exit_row["returncode"]==0 and
                begin["gpu"]["free_mib"]>=10240 and last<=begin["gpu"]["mono"]<=begin["mono"] and
                begin["mono"]<=loaded["start_ns"]<loaded["ready_ns"]<=begin["mono"]+600*10**9,
                "fresh worker")
        pids.add(begin["pid"])
        batch=[s for s in samples if s["owner"]==owner]
        require(any(s["owned_mib"]>0 for s in batch) and
                all(begin["mono"]<=s["mono"]<=s["observed_ns"]<=exit_row["mono"] for s in batch),
                "observation envelope")
        require(item("platform")==read(REFERENCE/"platform.json") and
                loaded["modules"]==verified["modules"]==read(REFERENCE/"loaded.json")["modules"] and
                loaded["weights"]==verified["weights"]==read(REFERENCE/"loaded.json")["weights"],
                "runtime drift")
        check_fixtures(item("fixtures"))
        check_cutoff(item("cutoff"))
        last=loaded["ready_ns"]
        for slot in GROUPS[owner]:
            page,last=inspect_slot(folder,slot,ref,inputs,loaded,last)
            pages.append(page)
        start=read(folder/f"start-{slot}.json")["mono"]
        require(last<verified["mono"]<=exit_row["gpu"]["mono"]<=exit_row["mono"]<=ended["mono"]
                and exit_row["mono"]<=start+420*10**9,"retirement order")
        last=exit_row["mono"]
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0098-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return summarize(folder,pages,ref)


def inspect_slot(folder,slot,ref,inputs,loaded,last):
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
    require((folder/f"trace-{slot}.json").exists() == (mode!="W"), "trace schedule")
    page.update(infer_ns=phase[2]-phase[1],finish_ns=phase[3]-phase[2],write_ns=phase[4]-phase[3],
                thread_cpu_us=sum(time["thread_user_system_us"]),decode_ns=None,
                side=None,bank=None,pools=[],alive_graphs=0)
    if mode!="W":
        t = item("trace")
        check_trace(t, slot, row["token_ids"])
        e,p = t["choices"],t["prefill"]
        hist = item("history")
        bridge.verify(hist,slot,ARMS[slot],row["token_ids"],e,phase)
        page.update(arm=ARMS[slot],host=counts(hist))
        require(phase[1] <= p[0] < p[1] < e[0][0] < e[-1][0] <= phase[2], "selection envelope")
        page.update(input_ns=p[1]-p[0], first_choice_ns=e[0][0]-phase[0],
                    decode_ns=e[-1][0]-e[0][0],tail_ns=phase[4]-e[-1][0])
        require(page["first_choice_ns"]+page["decode_ns"]+page["tail_ns"]==page["elapsed_ns"],
                "elapsed decomposition")
        g=t["projection"]
        begin,end=g["disposal"] or (0,0)
        require(end<=phase[2],"late disposal")
        page.update(bank=g["bank"],side=g["side"],pools=g["pools"],alive_graphs=g["remaining"],
                    setup_ns=sum(b-a for a,b in g["capture"]),disposal_ns=end-begin,
                    visits=g["visits"],compared=g["compared"],rechecked=g["rechecked"])
    m=item("memory")
    first,live,released,after=(m[k] for k in ("before","live","released","after"))
    require(start<=first["ns"]<=phase[0]<phase[-1]<=after["ns"]<=last,"snapshot bracket")
    require((live is None and released is None) if mode=="W" else
            e[-1][0]<live["ns"]<=released["ns"]<phase[2] and
            (not end or live["ns"]<=begin<end<=released["ns"]),"disposal bracket")
    require(m["references"]==(72 if mode not in "WE" else 0)
            and 0<=m["alive"]<=m["references"],"weak references")
    for snap in (first,live,released,after):
        if snap is not None:
            allocator.check(snap)
    require(first["retries"]<=after["retries"] and
            after["peak_allocated"]>=page["peak_allocated_bytes"] and
            after["peak_reserved"]>=page["peak_reserved_bytes"],"peak history")
    def tagged(s):
        return sum(sum(c[2:6]) for c in s["cells"] if c[1])
    page.update(start=phase[0],finish=phase[-1],valid_ns=last,tagged_before=tagged(first),
                tagged_after=tagged(after),owner=OWNER[slot],before=first["reserved"],after=after["reserved"],
                delta=after["reserved"]-first["reserved"],allocated=after["allocated"],
                active=after["active"],components=allocator.components(after),
                retries=after["retries"]-first["retries"],alive=m["alive"])
    return page,last


def counts(h):
    life = h["lifecycle"]
    if life is None:
        return None
    # 'received' includes parsing and reply identity checks, not check_row or writes.
    def cohort(rows):
        total = lambda right,left: sum(x[right]-x[left] for x in rows)
        return dict(n=len(rows),ready=sum(x["ready"] is True for x in rows),
                    finished=sum(x["end"]<=x["guard"] for x in rows),
                    send_ns=total("sent","send"), compute_ns=total("end","begin"),
                    cpu_ns=sum(x["cpu"] for x in rows), blocked_ns=total("available","polled"),
                    guard_ns=total("received","guard"), after_poll_ns=total("received","available"),
                    lead_median_ns=median(x["guard"]-x["end"] for x in rows),
                    nonempty=sum(bool(x["ids"]) for x in rows))
    rows=h["records"]
    return dict(post_prefill=cohort(rows[1:]), eligible=cohort(rows[35:]),
                prefill=cohort(rows[:1]), before_width=cohort(rows[1:35]),
                open_ns=life["opened"]-life["start"],close_ns=life["closed"]-life["closing"])


def summarize(folder,pages,ref):
    # Rerun two windows, keeping each of the other fourteen frozen.
    joins={}
    for arm in "RIHCN":
        outputs=dict(ref)
        for b in PAIRS:
            outputs[b["case"]]=read(folder/f'output-{b["arms"][arm]}.json')
        combined=assemble([outputs[c]["parsed"] for c in CASES],[sha(encode(outputs[c])) for c in CASES])
        joins[arm]=sha(encode(combined))
        require(joins[arm]==JOIN_HASH,"hybrid register mismatch")
    blocks=[]
    for b in PAIRS:
        t={k:pages[v]["elapsed_ns"] for k,v in b["arms"].items()}
        shift=t["C"]-t["H"]
        premium=t["C"]-t["I"]
        require(shift-premium==t["I"]-t["H"],"matched block")
        blocks.append(dict(case=b["case"], elapsed_ns=t, advance_ns=shift,
                           late_premium_ns=premium, inline_minus_early_ns=shift-premium))
    return dict(joins=joins, blocks=blocks, pages=pages)


if __name__=="__main__":
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"evidence"
    print(json.dumps(audit(folder),indent=2))
