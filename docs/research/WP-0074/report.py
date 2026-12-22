"""Device-free replay of the exact page returns, parity receipts and paired requests."""
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha
from inputs import PLAN, PAGE, CASES, FILES, prompt, validate, expected_rgb, candidates
from collections import Counter
from series import SCHEDULE, DEPTH, refresh, pairs, slots, check_trace, check_cutoff

REFERENCE = HERE.parent / "WP-0067/evidence"



def audit(folder):
    release = read(PLAN / "release.json")
    inputs = read(PLAN / "rasters.json")
    require(release["rasters"] == sha((PLAN/"rasters.json").read_bytes()), "frozen inputs")
    for case, (src, digest, _, pages) in FILES.items():
        require(sha((HERE.parents[2]/src).read_bytes())==digest and
                [(r["source"],r["source_sha256"],r["page"],r["rgb_sha256"]) for r in inputs[case]] ==
                [(src,digest,p,h) for p,h in zip(pages,expected_rgb(case),strict=True)], "source identity")
    opened = read(folder / "opening.json")
    ended = read(folder / "terminal.json")
    samples = read(folder / "observations.json")
    loaded, verified = read(folder / "loaded.json"), read(folder / "verified.json")
    require(release["schedule"] == list(SCHEDULE) and
            opened["release_sha256"] == sha((PLAN / "release.json").read_bytes())
            and release["preflight"] == sha((COORD / "preflight.json").read_bytes()), "release pin")
    require(release["from"] <= opened["utc"] <= ended["utc"] < release["until"]
            and opened["mono"] < loaded["ready_ns"] <= opened["mono"]+600*10**9
            and verified["mono"] <= ended["mono"] <= opened["mono"]+2400*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == list(range(49)) and not ended["not_started"]
            and ended["status"] == "complete" and ended["released"] and ended["returncode"] == 0
            and not (folder/"failure.json").exists(), "series incomplete")
    require(opened["gpu"]["compute"] == ended["gpu"]["compute"] == 0
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 16*GIB and s["bytes"] <= 2*GIB
                    and opened["mono"] <= s["mono"] <= ended["mono"] for s in samples), "resource observations")
    require(read(folder/"platform.json") == read(REFERENCE/"platform.json")
            and loaded["modules"] == verified["modules"] == read(REFERENCE/"loaded.json")["modules"]
            and loaded["weights"] == verified["weights"] == read(REFERENCE/"loaded.json")["weights"],
            "runtime drift")
    pages, traces = [], {}
    last = loaded["ready_ns"]
    refs = {}
    for slot,(case,mode) in enumerate(SCHEDULE):
        def item(kind):
            return read(folder / f"{kind}-{slot}.json")
        row, raw, time, valid = map(item, ("output","raw","time","valid"))
        validate(row,case,inputs)
        reference = refs.setdefault(case,encode(row))
        require(encode(row) == reference == (folder/f"output-{slot}.json").read_bytes()
                and valid["path"] == "triton" and time["sha256"] == valid["sha256"] == sha(reference),
                "stock mismatch")
        if slot==0:
            warm = read(REFERENCE/"output-0.json")
            require(all(row[k]==warm[k] for k in ("token_ids","raw","stop","witness"))
                    and row["parsed"][0]["output"]==warm["page"], "warm reference")
        native, = raw["native"]
        require(native["text"] == raw["raw"] == row["raw"] and native["token_ids"] == row["token_ids"]
                and raw["count"] == row["count"] and native["prompt_len"] == len(row["witness"]["prompt_ids"])
                and native["finish_reason"] == row["stop"] and native["num_pages_out"] == row["pages"]
                and native["expected_pages"] == row["expected"] and valid["modules"] == loaded["modules"], "raw linkage")
        phase = time["phase_ns"]
        start = item("start")["mono"]
        require(last <= start <= phase[0] and sorted(phase) == phase and len(phase) == 5
                and phase[4] <= valid["mono"] <= start+360*10**9 and phase[4]-phase[0] == time["elapsed_ns"]
                and 0 < time["cuda_max_reserved_bytes"] <= 12*GIB, "slot envelope")
        last = valid["mono"]
        page = dict(slot=slot, case=case, mode=mode, elapsed_ns=time["elapsed_ns"], output_sha256=valid["sha256"],
                    peak_reserved_bytes=time["cuda_max_reserved_bytes"],
                    peak_allocated_bytes=time["cuda_max_allocated_bytes"])
        require(0<page["peak_allocated_bytes"]<=page["peak_reserved_bytes"]
                and valid["same_as_first"] is True, "memory or identity")
        require((folder/f"trace-{slot}.json").exists() == (slot>0), "trace schedule")
        if slot>0:
            t = traces[slot] = item("trace")
            check_trace(t, slot, row["token_ids"])
            e = t["choices"]
            require(phase[1] <= e[0][0] < e[-1][0] <= phase[2], "selection envelope")
            page.update(first_choice_ns=e[0][0]-phase[0], post_first_ns=e[-1][0]-e[0][0],
                        tail_ns=phase[4]-e[-1][0])
        pages.append(page)
    require(last<verified["mono"],"final verification")
    for case in CASES:
        a,b = slots(case,"GH")
        require(traces[a]["gate"]["digests"]==traces[b]["gate"]["digests"],"parity linkage")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==ended["valid"] and returned["samples"]==len(samples)
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=64*2**20, "return")
    return pages,traces


def contrast(pages,field,match):
    a = [pages[i][field] for i,j in match]
    b = [pages[j][field] for i,j in match]
    reductions = [x-y for x,y in zip(a,b)]
    return dict(stock_median=median(a), reuse_median=median(b), stock_range=max(a)-min(a),
                paired_reductions=reductions, median_reduction=median(reductions),
                median_fraction=median(d/x for d,x in zip(reductions,a)),
                wins=sum(d>0 for d in reductions), lower_median_bound=min(reductions),
                stock_first_median=median(d for d,(i,j) in zip(reductions,match) if i<j),
                reuse_first_median=median(d for d,(i,j) in zip(reductions,match) if i>j))


def decision(whole,decode):
    return (whole["wins"]==decode["wins"]==6
            and whole["median_reduction"]>whole["stock_range"])


REGIONS = dict(projection_norm=["projection_norm"],
               selection=["eligibility","topk","weighting","bias_validity"],
               history=["main_history","router_history"],
               expert_dispatch=["sort_pack","count_read","dispatch","combine"])


def profile(deep, light):
    marks, edges = deep["marks"], deep["choices"]
    cost = Counter()
    total = baseline = 0
    require(marks and all(t["case"]==deep["case"] for t in light), "profile inputs")
    for step, rows in marks.items():
        i = int(step)
        chain = [[edges[i][0],"other"], *rows, [edges[i+1][0],"end"]]
        for (start,kind),(end,_) in zip(chain,chain[1:]):
            cost[kind] += end-start
        total += chain[-1][0]-chain[0][0]
    require(sum(cost.values())==total, "coverage")
    controls = [sum(t["choices"][int(k)+1][0]-t["choices"][int(k)][0] for k in marks) for t in light]
    baseline = median(controls)
    amounts = {key:sum(cost[n] for n in group) for key,group in REGIONS.items()}
    order = sorted(amounts, key=amounts.get, reverse=True)
    return dict(sample_steps=sorted(map(int,marks)), total_ns=total, controls_ns=controls,
                control_median_ns=baseline, shift_ns=total-baseline,
                detail_ns=dict(cost), regions_ns=amounts, shares={k:v/total for k,v in amounts.items()},
                leader=order[0], lead_ns=amounts[order[0]]-amounts[order[1]])


def analyze(folder):
    pages,traces = audit(folder)
    cases = {}
    for case in CASES:
        match = pairs(case)
        gate = slots(case,"H")[0]
        row = read(folder/f"output-{gate}.json")
        ids = row["token_ids"]
        n,p = len(ids),len(prompt(case))
        times = {k:contrast(pages,k,match) for k in ("elapsed_ns","post_first_ns","first_choice_ns",
                                                   "tail_ns","peak_reserved_bytes","peak_allocated_bytes")}
        profiles = [profile(traces[s],[traces[b] for _,b in match]) for s in slots(case,"D")]
        leader = profiles[0]["leader"]
        separated = (all(r["leader"]==leader for r in profiles) and
                     min(r["lead_ns"] for r in profiles)>max(abs(r["shift_ns"]) for r in profiles))
        markers = [i for i,t in enumerate(ids) if t==PAGE]
        masks = list(candidates(case,ids))
        switches = [i for i in range(1,n) if masks[i][:len(masks[i-1])]!=masks[i-1]]
        require(switches==markers[1:], "marker switches")
        builds = DEPTH*len(refresh(p,n))
        cases[case] = dict(prompt=p,tokens=n,markers=markers,switches=switches,
            page_columns=[[k for k,flag in enumerate(masks[i]) if flag] for i in markers],
            visits=DEPTH*n, builds=builds, hits=DEPTH*n-builds, pairs=match,
            parity=traces[gate]["gate"], timing=times, profiles=profiles,
            separated_leader=leader if separated else None,
            advance=decision(times["elapsed_ns"],times["post_first_ns"]))
    return dict(pages=pages,cases=cases,all_pass=all(c["advance"] for c in cases.values()))


if __name__=="__main__":
    folder = HERE/"evidence"
    inventory = read(PLAN/"checks.json")
    require({f.name:sha(f.read_bytes()) for f in folder.iterdir()}==inventory["files"],"inventory")
    result = analyze(folder)
    require(json.loads(json.dumps(result))==read(PLAN/"summary.json"),"summary")
    print(json.dumps(result,indent=2))
