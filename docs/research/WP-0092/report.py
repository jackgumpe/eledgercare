"""Verify the full register, graph persistence, memory and paired timing claims."""
from pathlib import Path
from statistics import median
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from experiment import (SCHEDULE, GROUPS, OWNER, POLICIES, sources, check_trace, check_cutoff,
                        check_fixtures, PLAN, FILES, SUITE, SLOTS, expected_inputs, reference,
                        verify_output, PAIRS, REQUEST, DOCUMENTS, WIDTH, MEASURED,
                        CASES, JOIN_HASH, STOCK, assemble, accuracy, coverage, scale)
import allocator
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
            dict(floor_bytes=10*GIB, admission_extra_bytes=GIB, run_limit_bytes=128*2**20)
            and release["observed"]["free_disk_bytes"]>=10*GIB+GIB, "schedule and disk")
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
            and opened["disk"]["free"] >= 10*GIB+GIB
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 10*GIB and s["bytes"] <= 128*2**20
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
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0092-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return pages,joins(folder,pages)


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


def joins(folder,pages):
    documents=[]
    stock=read(STOCK/"document-0.json")
    for j,mode in enumerate(DOCUMENTS):
        group=pages[1+j*WIDTH:1+(j+1)*WIDTH]
        rows=[read(folder/f"output-{p['slot']}.json") for p in group]
        output=assemble([r["parsed"] for r in rows],[p["output_sha256"] for p in group])
        data=(folder/f"document-{j}.json").read_bytes()
        require(output==stock and encode(output)==data and sha(data)==JOIN_HASH,"assembled stock")
        if not j:
            score=accuracy(output)
            require(coverage(score) and score==read(STOCK/"first-stock.json"),"truth")
        clock=read(folder/f"duration-{j}.json")
        start,end=clock["begin"],clock["end"]
        require(start==group[0]["start"] and group[-1]["finish"]<end<group[-1]["valid_ns"]
                and clock==dict(doc=j,mode=mode,begin=start,end=end,ns=end-start,sha256=JOIN_HASH),
                "document bracket")
        windows=[p["elapsed_ns"] for p in group]
        gaps=[b["start"]-a["finish"] for a,b in zip(group,group[1:])]
        tail=end-group[-1]["finish"]
        require(min(gaps)>0 and sum(windows)+sum(gaps)+tail==end-start,"duration partition")
        documents.append(dict(clock,window_ns=windows,between_ns=gaps,join_tail_ns=tail,
             decode_ns=sum(p["decode_ns"] for p in group),light_ns=sum(windows)-windows[1],
             dense_ns=windows[1],setup_ns=sum(p["setup_ns"] for p in group),
             release_ns=sum(p["disposal_ns"] for p in group),
             visits=sum(p["visits"] for p in group),tokens=sum(p["tokens"] for p in group)))
    for i in range(1+WIDTH*MEASURED,1+WIDTH*(MEASURED+1)):
        def digests(slot):
            return read(folder/f"trace-{slot}.json")["projection"]["digests"]
        require(digests(i)==digests(i+WIDTH),"cross-document digest")
    return documents


def contrast(values):
    require(len(values)==MEASURED,"comparison population")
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


def six_percent(test):
    # Positive remaining savings after charging 6% of eager time. Units are ns times 100.
    ds=[94*p["A"]-100*p["B"] for p in test["results"]["G"]["pairs"]]
    q=[(u+v)/2 for u,v in zip(ds[::2],ds[1::2],strict=True)]
    r=[abs(u-v)/2 for u,v in zip(ds[::2],ds[1::2],strict=True)]
    m=median(q)
    hurdle=2*max(median(abs(v-m) for v in q),median(r))
    floor=100*test["floor"]
    passed=(not test["veto"] and sum(x>0 for x in ds)>=7 and min(q)>0 and m>max(hurdle,floor))
    return dict(d=ds,balanced=m,hurdle=hurdle,floor=floor,passed=passed)


def memory(pages):
    require(len(pages)==SLOTS and all([p["case"],p["mode"]]==SCHEDULE[i] and p["slot"]==i
            for i,p in enumerate(pages)),"population")
    data=pages[1:]
    require(len({p["side"] for p in data if p["bank"] is not None})==1,"side stream")
    births=[i for i,p in enumerate(pages) if p["bank"]==i]
    require(len(births)==9,"graph sets")
    for p in data:
        if p["bank"] is not None:
            require(p["pools"]==pages[p["bank"]]["pools"],"graph pool continuity")
    require(len({z for i in births for z in pages[i]["pools"]})==108,"pool identity")
    require(sum(p["compared"] for p in data)==146520 and
            sum(p["rechecked"] for p in data)==146508,"byte coverage")
    groups=[]
    for i in births:
        n=WIDTH if pages[i]["mode"]=="P" else 2*WIDTH
        seq=pages[i:i+n]
        require(all(p["bank"]==i for p in seq) and len(seq)==n,"bank interval")
        groups.append(dict(first=i,n=n,initial=seq[0]["delta"],
            initial_tagged=seq[0]["tagged_after"]-seq[0]["tagged_before"],
            subsequent=[p["delta"] for p in seq[1:]],
            flat=all(s[key]==seq[0]["after"] for s in seq[1:] for key in ("before","after")),
            tagged_flat=all(s[key]==seq[0]["tagged_after"] for s in seq[1:]
                            for key in ("tagged_before","tagged_after")),
            released=seq[-1]["alive"]==0,
            refs_held=all(p["alive"]==72 for p in seq[:-1])))
    control=[p["delta"] for p in data if p["mode"]=="E"]
    gaps=[b["before"]-a["after"] for a,b in zip(data,data[1:])]
    retries=sum(p["retries"] for p in data)
    stable=all(g["flat"] and g["tagged_flat"] and g["released"] and g["refs_held"] for g in groups)
    return dict(banks=groups,eager=control,gaps=gaps,retries=retries,
                stable=stable and not(any(gaps) or any(control) or retries))


def summarize(pages,docs):
    require(len(docs)==len(DOCUMENTS) and all(d["mode"]==DOCUMENTS[i] and d["doc"]==i
            and d["tokens"]==6105 and d["visits"]==(0 if d["mode"]=="E" else 73260)
            for i,d in enumerate(docs)),"document population")
    measured=docs[:MEASURED]
    tests={key:contrast([d[key] for d in measured]) for key in ("ns","decode_ns","dense_ns","light_ns")}
    windows={c:contrast([d["window_ns"][j] for d in measured]) for j,c in enumerate(CASES)}
    mem=memory(pages)
    whole=tests["ns"]
    net=whole["results"]["G"]["totals"]["d"]
    speed=whole["sign"]==tests["decode_ns"]["sign"]==1 and net>0
    six={k:six_percent(tests[k]) for k in ("ns","dense_ns")}
    ix=[i for i,d in enumerate(measured) if d["mode"]=="P"]
    check=[measured[i-1]["ns"]-measured[i]["ns"] for i in ix]
    follow=[measured[i+1]["ns"]-measured[i+2]["ns"] for i in ix]
    return dict(pages=pages,documents=docs,tests=tests,windows=windows,memory=mem,net_ns=net,
                faster=speed,six_pct=six,preceding=check,following=follow,
                combined=speed and mem["stable"] and sum(check)>0)


def analyze(folder):
    return summarize(*audit(folder))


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
    print(len(summary["pages"]),"valid slots,",len(summary["documents"]),"documents")
    for key,c in summary["tests"].items():
        g=c["results"]["G"]
        print(key,"sign",c["sign"],"median",g["median"],"balanced",g["m"],
              "hurdle",g["hurdle"],"repeat",c["floor"],"veto",c["veto"])
    print("six percent",{k:v["passed"] for k,v in summary["six_pct"].items()},"net ns",summary["net_ns"],
          "faster",summary["faster"],"stable",summary["memory"]["stable"],"combined",summary["combined"])


if __name__=="__main__":
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        brief(summary)
    else:
        print(json.dumps(summary,indent=2))
