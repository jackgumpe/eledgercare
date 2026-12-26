"""Rebuild isolated projection timings only after validating the entire series."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (SCHEDULE, GROUPS, OWNER, POLICIES, sources, check_trace, check_cutoff,
                        check_fixtures, PLAN, FILES, SUITE, SLOTS, expected_inputs, reference,
                        verify_output, PAIRS, REQUEST, DEPTH, scale,
                        SWEEPS, SIZE, N, CASE, main_weights)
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
            and not (folder/"failure.json").exists() and not (folder/"partial.json").exists(), "series incomplete")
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
        require(main==verified["main_weights"]==main_weights() and set(main)=={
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
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0094-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["workers"]==sorted(pids) and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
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
            == (HERE.parent/"WP-0086/evidence"/f"output-{9*slot}.json").read_bytes()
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
        page.update(arm=a["arm"],main_digests=a["digests"],checked=a["checked"])
    m=item("memory")
    qlive,qdone=m["main_live"],m["main_released"]
    if mode=="W":
        require(qlive is qdone is None and not m["main_refs"] and not m["main_alive"],"warm scope")
    else:
        require(e[-1][0]<qlive["ns"]<=qdone["ns"]<=m["live"]["ns"],"collection bracket")
        require(m["main_refs"]==m["main_alive"]==0,"native collection")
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
        require(set(page["pools"])<={c[1] for c in live["cells"] if c[2]},"missing router pool")
    return page,last


def contrast(values):
    require(len(values)==len(SWEEPS),"comparison population")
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


def clock_rows(rows, arms, start, end, parity=False):
    require(len(rows)==len(arms), "sweep population")
    result=[]
    for j,(row,arm) in enumerate(zip(rows,arms,strict=True)):
        a,b,c=row["clock"]
        count=SIZE if arm=="B" else 0
        require(all(type(x) is int for x in (a,b,c)) and start<a<b<c<end and
                row["arm"]==arm and row["visits"]==SIZE and row["project_calls"]==count and
                row["delta"]==[count//DEPTH]*DEPTH and
                (row.get("compared")==SIZE if parity else "compared" not in row),
                "clock, route or coverage")
        result.append(dict(index=j,arm=arm,start=a,issue_ns=b-a,drain_ns=c-b,total_ns=c-a))
        start=c
    return result


def check_local(data, parity, page, collection_end):
    require(page["slot"]==1 and page["arm"]=="A" and page["alive"]==page["main_alive"]==0
            and page["visits"]==SIZE and page["checked"]==SIZE and page["retries"]==0
            and page["compared"]==SIZE and page["rechecked"]==SIZE-DEPTH,"collection")
    hashes=data["hashes"]
    require(data["saved"]==SIZE and hashes==data["final"] and len(hashes)==DEPTH and
            all(len(col)==4 and all(len(v)==64 and set(v)<=set("0123456789abcdef")
                    for v in col) for col in hashes),"saved bytes")
    before,live,timed,after=(data[k] for k in ("before","live","timed","after"))
    for snap in (before,live,timed,after):
        allocator.check(snap)
    require(before["retries"]==live["retries"]==timed["retries"]==after["retries"]==0,
            "allocator retry")
    a,b=data["setup"]
    c,d=data["disposal"]
    captures=data["captures"]
    require(page["finish"]<=collection_end<before["ns"]<a<b<parity["finished"]<live["ns"]
            <timed["ns"]<c<d<after["ns"]<page["valid_ns"] and len(captures)==DEPTH
            and all(a<=u<v<=b for u,v in captures)
            and all(p[1]<=q[0] for p,q in zip(captures,captures[1:])),"acquisition and retirement")
    require(parity["distinct"]==4*SIZE+4*DEPTH+9*SIZE and parity["boundary"]==2*DEPTH
            and parity["rechecked"]==SIZE,"published storage or delayed check")
    clock_rows(parity["passes"],"ABB",b,parity["finished"],True)
    runs=clock_rows(data["runs"],SWEEPS,live["ns"],timed["ns"])
    require(data["counts"]==[N[CASE]*(2+SWEEPS.count("B"))]*DEPTH and
            data["alive"]==DEPTH*5 and data["remaining"]==0, "graph lifetimes")
    pools=set(data["pools"])
    require(len(data["pools"])==len(pools)==DEPTH and min(pools)>0 and
            not pools.intersection(page["pools"]) and data["side"]==page["side"] and
            all(pools<={r[1] for r in snap["cells"] if r[2]>0} for snap in (live,timed)),
            "separate resident pools")
    return runs,b-a,d-c


def summarize(runs,setup,disposal):
    require(len(runs)==32 and [r["arm"] for r in runs]==SWEEPS and
            all(r["index"]==i and r["total_ns"]==r["issue_ns"]+r["drain_ns"]
                for i,r in enumerate(runs)), "decomposition")
    tests={key:contrast([r[key] for r in runs]) for key in ("issue_ns","total_ns")}
    times=[r["total_ns"] for r in runs]
    positions=[i for i,arm in enumerate(SWEEPS) if arm=="B"]
    preceding=[times[i-1]-times[i] for i in positions]
    following=[times[i+1]-times[i+2] for i in positions]
    gate=tests["total_ns"]
    net=gate["results"]["G"]["totals"]["d"]
    faster=gate["sign"]==1 and net>0 and sum(preceding)>0
    cost=setup+disposal
    return dict(runs=runs,tests=tests,preceding=preceding,following=following,
                setup_ns=setup,disposal_ns=disposal,cost_ns=cost,net_ns=net,
                paid_ns=net-cost,faster=faster,recovered=faster and net>cost)


def analyze(folder):
    pages=audit(folder)
    data=read(folder/"sweeps.json")
    parity=read(folder/"parity.json")
    end=read(folder/"memory-1.json")["after"]["ns"]
    result=summarize(*check_local(data,parity,pages[1],end))
    return dict(result,pages=pages,checks=sum(p["compared"] for p in parity["passes"]),
                rechecked=parity["rechecked"],boundary=parity["boundary"],
                snapshots={k:data[k]["reserved"] for k in ("before","live","timed","after")})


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
    print(len(summary["pages"]),"valid requests,",len(summary["runs"]),"timed sweeps")
    for key,c in summary["tests"].items():
        g=c["results"]["G"]
        print(key,"sign",c["sign"],"median",g["median"],"balanced",g["m"],
              "hurdle",g["hurdle"],"repeat",c["floor"],"veto",c["veto"])
    print("setup + disposal ns",summary["cost_ns"],"net before cost",summary["net_ns"],
          "paid",summary["paid_ns"],"preceding",sum(summary["preceding"]),
          "local",summary["faster"],"recovered",summary["recovered"])


if __name__=="__main__":
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        brief(summary)
    else:
        print(json.dumps(summary,indent=2))
