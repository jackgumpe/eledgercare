"""Verify attention-only replay, intermediate parity, lifetime and incremental paired time."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (SCHEDULE, GROUPS, OWNER, POLICIES, sources, check_trace, check_cutoff,
                        check_fixtures, PLAN, FILES, SUITE, SLOTS, expected_inputs, reference,
                        verify_output, PAIRS, REQUEST, MEASURED, DIAGNOSTIC, ARMS, DEPTH, scale)
import allocator
from audit import COORD, GIB, encode, read, require, sha
from inputs import expected_rgb

REFERENCE = HERE.parent / "WP-0067/evidence"



def audit(folder):
    release = read(PLAN / "release.json")
    inputs = read(PLAN / "rasters.json")
    require(release["sources"]==sources() and release["until"]-release["from"]==2400,"fixture")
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
        main=loaded["main_weights"]
        require(main==verified["main_weights"] and set(main)=={
            f"model.layers.{i}.self_attn.{v}_proj.weight" for v in "qkv" for i in range(DEPTH)}
            and all(len(v)==64 and int(v,16)>=0 for v in main.values()),"main weights")
        check_fixtures(item("fixtures"))
        check_cutoff(item("cutoff"))
        last=loaded["ready_ns"]
        for slot in GROUPS[owner]:
            page,last=inspect_slot(folder,slot,ref,inputs,loaded,last)
            pages.append(page)
        start=read(folder/f"start-{slot}.json")["mono"]
        require(last<verified["mono"]<=exit_row["gpu"]["mono"]<=exit_row["mono"]<=ended["mono"]
                and exit_row["mono"]<=start+180*10**9,"retirement order")
        last=exit_row["mono"]
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0093-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return pages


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
            and phase[4] <= valid["mono"] <= start+180*10**9 and phase[4]-phase[0] == time["elapsed_ns"]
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
        a=t["attention"]
        lo,hi=a["disposal"] or (0,0)
        setup=sum(y-x for x,y in a["capture"])
        page.update(arm=a["arm"],main_bank=a["bank"],main_side=a["side"],main_pools=a["pools"],
                    main_setup_ns=setup,main_disposal_ns=hi-lo,main_counts=a["counts"],
                    main_compared=a["compared"],main_rechecked=a["rechecked"],
                    main_digests=a["digests"],checked=a["checked"],
                    first_step_ns=e[1][0]-e[0][0],rest_ns=e[-1][0]-e[1][0],
                    adjusted_ns=page["elapsed_ns"]-setup-(hi-lo))
    m=item("memory")
    qlive,qdone=m["main_live"],m["main_released"]
    if mode=="W":
        require(qlive is qdone is None and not m["main_refs"] and not m["main_alive"],"warm scope")
    else:
        require(e[-1][0]<qlive["ns"]<=qdone["ns"]<=m["live"]["ns"] and
                (not hi or qlive["ns"]<=lo<hi<=qdone["ns"]),"main disposal bracket")
        require(m["main_refs"]==(60 if ARMS[slot]=="B" else 0) and
                0<=m["main_alive"]<=m["main_refs"],"main references")
    first,live,released,after=(m[k] for k in ("before","live","released","after"))
    require(start<=first["ns"]<=phase[0]<phase[-1]<=after["ns"]<=last,"snapshot bracket")
    require((live is None and released is None) if mode=="W" else
            e[-1][0]<live["ns"]<=released["ns"]<phase[2] and
            (not end or live["ns"]<=begin<end<=released["ns"]),"disposal bracket")
    require(m["references"]==(72 if mode not in "WE" else 0)
            and 0<=m["alive"]<=m["references"],"weak references")
    for snap in (first,qlive,qdone,live,released,after):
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
    page.update(main_alive=m["main_alive"])
    if mode!="W":
        for pools,snap in ((page["main_pools"],qlive),(page["pools"],live)):
            require(set(pools)<={c[1] for c in snap["cells"] if sum(c[2:6])},"missing live pool")
    return page,last


def contrast(values):
    require(len(values)==SLOTS,"comparison population")
    results={}
    for arm in "RG":
        seq=[values[i] for p in PAIRS if p["test"]==arm for i in (p["first"],p["first"]+1)]
        results[arm]=scale.decide(REQUEST,seq)
    r,g=results["R"],results["G"]
    d=[abs(p["d"]) for p in r["pairs"]]
    floor=max((x+y)/2 for x,y in zip(d[::2],d[1::2]))
    veto=r["advance"] or r["slowdown"]
    clear=not veto and abs(g["m"])>floor
    sign=1 if clear and g["advance"] else -1 if clear and g["slowdown"] else 0
    return dict(sign=sign,veto=veto,floor=floor,results=results)


def memory(pages):
    require(len(pages)==SLOTS and all([p["case"],p["mode"]]==SCHEDULE[i] and p["slot"]==i
            for i,p in enumerate(pages)),"population")
    rows=pages[1:]
    require(all(ARMS[p["slot"]]==p["arm"] for p in rows),"actual arm")
    require(len({p["side"] for p in rows})==1 and
            all(p["main_side"]==p["side"] for p in rows if p["main_bank"] is not None),
            "shared side stream")
    births=[]
    pools=set()
    for i in range(1,SLOTS):
        p=pages[i]
        for field,labels in (("bank","pools"),("main_bank","main_pools")):
            slot=p[field]
            if slot is None:
                continue
            require(p[labels]==pages[slot][labels],"pool continuity")
            if slot==i:
                tags=set(p[labels])
                require(len(tags)==12 and not tags&pools,"pool reuse")
                pools.update(tags)
                births.append(i)
    require(births==[1,3,6,10,17,21,24,28,31,35,36] and len(pools)==132,"set lifetimes")
    require(all(pages[i]["main_digests"]==pages[35]["main_digests"] for i in DIAGNOSTIC)
            and sum(p["main_compared"] for p in rows)==5040
            and sum(p["main_rechecked"] for p in rows)==5028
            and sum(p["checked"] for p in rows)==7560 and
            sum(p["compared"] for p in rows)==7560 and sum(p["rechecked"] for p in rows)==7548,
            "diagnostic coverage")
    main=[i for i in births if i not in (1,35)]
    objects=all(p["main_alive"]==(60 if p["slot"]==36 else 0) and
                p["alive"]==(0 if p["slot"] in (34,37) else 72) for p in rows)
    gaps=[b["before"]-a["after"] for a,b in zip(rows,rows[1:])]
    reserved=[p["delta"] for p in rows if p["slot"] not in births]
    tagged=[p["tagged_after"]-p["tagged_before"] for p in rows if p["slot"] not in births]
    retries=sum(p["retries"] for p in rows)
    flat=all(pages[37][k]==pages[36][f] for k,f in
             [("before","after"),("after","after"),("tagged_before","tagged_after"),
              ("tagged_after","tagged_after")])
    return dict(sets=births,main_sets=main,objects=objects,retries=retries,
                gaps=gaps,noncapture=reserved,noncapture_tagged=tagged,retained=flat,
                stable=objects and flat and not (any(gaps) or any(reserved) or any(tagged) or retries))


def summarize(pages):
    mem=memory(pages)
    tests={key:contrast([p.get(key) for p in pages]) for key in
           ("elapsed_ns","decode_ns","first_step_ns","rest_ns","adjusted_ns")}
    treatment=[i for i in MEASURED if ARMS[i]=="B"]
    preceding=[pages[i-1]["elapsed_ns"]-pages[i]["elapsed_ns"] for i in treatment]
    following=[pages[i+1]["elapsed_ns"]-pages[i+2]["elapsed_ns"] for i in treatment]
    net=tests["elapsed_ns"]["results"]["G"]["totals"]["d"]
    whole=tests["elapsed_ns"]["sign"]
    decode=tests["decode_ns"]["sign"]
    faster=whole==decode==1 and net>0
    return dict(pages=pages,tests=tests,memory=mem,net_ns=net,preceding=preceding,following=following,
                faster=faster,combined=faster and sum(preceding)>0 and mem["stable"])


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
    print(len(summary["pages"]),"valid slots, 32 timed requests")
    for key,c in summary["tests"].items():
        g=c["results"]["G"]
        print(key,"sign",c["sign"],"median",g["median"],"balanced",g["m"],
              "hurdle",g["hurdle"],"repeat",c["floor"],"veto",c["veto"])
    print("net ns",summary["net_ns"],"preceding",sum(summary["preceding"]),
          "faster",summary["faster"],"stable",summary["memory"]["stable"],"combined",summary["combined"])


if __name__=="__main__":
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        brief(summary)
    else:
        print(json.dumps(summary,indent=2))
