"""Device-free replay of the exact page returns, parity receipts and paired requests."""
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha, validate
from series import REPLAY, work, SCHEDULE, PAIRS, N, P, DEPTH, REFRESH, check_trace, check_cutoff

REFERENCE = HERE.parent / "WP-0067/evidence"
PLAN = HERE.parents[1] / "coordination/WP-0072"


def audit(folder):
    release = read(PLAN / "release.json")
    pre = read(COORD / "preflight.json")
    opened = read(folder / "opening.json")
    ended = read(folder / "terminal.json")
    samples = read(folder / "observations.json")
    loaded, verified = read(folder / "loaded.json"), read(folder / "verified.json")
    require(release["schedule"] == list(SCHEDULE) and release["update_order"]==list(REPLAY) and
            opened["release_sha256"] == sha((PLAN / "release.json").read_bytes())
            and release["preflight"] == sha((COORD / "preflight.json").read_bytes()), "release pin")
    require(release["from"] <= opened["utc"] <= ended["utc"] < release["until"]
            and opened["mono"] < loaded["ready_ns"] <= opened["mono"]+600*10**9
            and verified["mono"] <= ended["mono"] <= opened["mono"]+2400*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == list(range(12)) and not ended["not_started"]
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
    for slot,mode in enumerate(SCHEDULE):
        def item(kind):
            return read(folder / f"{kind}-{slot}.json")
        row, raw, time, valid = map(item, ("output","raw","time","valid"))
        reference = (REFERENCE / f"output-{int(slot>0)}.json").read_bytes()
        require(encode(row) == reference == (folder/f"output-{slot}.json").read_bytes()
                and validate(row,pre,int(slot>0)) == valid["path"] == "triton"
                and time["sha256"] == valid["sha256"] == sha(reference), "stock mismatch")
        native, = raw["native"]
        require(native["text"] == raw["raw"] == row["raw"] and native["token_ids"] == row["token_ids"]
                and raw["count"] == row["count"] and native["prompt_len"] == len(row["witness"]["prompt_ids"])
                and native["finish_reason"] == row["stop"] and native["num_pages_out"] == row["pages"]
                and native["expected_pages"] == 1 and valid["modules"] == loaded["modules"], "raw linkage")
        phase = time["phase_ns"]
        start = item("start")["mono"]
        require(last <= start <= phase[0] and sorted(phase) == phase and len(phase) == 5
                and phase[4] <= valid["mono"] <= start+360*10**9 and phase[4]-phase[0] == time["elapsed_ns"]
                and 0 < time["cuda_max_reserved_bytes"] <= 12*GIB, "slot envelope")
        last = valid["mono"]
        page = dict(slot=slot, mode=mode, elapsed_ns=time["elapsed_ns"], output_sha256=valid["sha256"],
                    peak_reserved_bytes=time["cuda_max_reserved_bytes"],
                    peak_allocated_bytes=time["cuda_max_allocated_bytes"])
        require(0<page["peak_allocated_bytes"]<=page["peak_reserved_bytes"]
                and valid["same_as_first"] is (True if slot else None), "memory or identity")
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
    require(traces[1]["gate"]["digests"]==traces[2]["gate"]["digests"]==traces[3]["gate"]["digests"],"parity linkage")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==ended["valid"] and returned["samples"]==len(samples)
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=64*2**20, "return")
    return pages,traces,update_comparison(folder,last,verified["mono"])


def paired(a,b):
    reductions = [x-y for x,y in zip(a,b,strict=True)]
    return dict(full_median=median(a),append_median=median(b),full_range=max(a)-min(a),
                paired_reductions=reductions,median_reduction=median(reductions),
                median_fraction=median(d/x for d,x in zip(reductions,a)),
                wins=sum(d>0 for d in reductions))


def update_comparison(folder,last,verified):
    init = read(folder/"updates-start.json")
    stamp = init["mono"]
    require(last<=stamp<verified<=stamp+600*10**9 and init["samples"]==DEPTH*len(REFRESH),
            "update envelope")
    times = []
    for j,order in enumerate(REPLAY):
        pair = read(folder/f"updates-{j}.json")
        require(pair["pair"]==j and pair["order"]==order,"pair order")
        row = {}
        for arm,r in zip(order,pair["results"],strict=True):
            mode = {"A":"full","B":"append"}[arm]
            start = read(folder/f"attempt-{j}-{arm}.json")
            require(start["pair"]==j and start["arm"]==arm and r["mode"]==mode
                    and r==read(folder/f"pass-{j}-{arm}.json")
                    and stamp<=start["mono"]<=r["begin"]<r["end"]<=r["checked"]<verified
                    and 0<r["peak"]<=12*GIB and r["calls"]==DEPTH*len(REFRESH)
                    and r["per_layer"]==work(mode) and r["layers"]==DEPTH
                    and r["all_columns_checked"] is (j==0), "update linkage")
            stamp = r["checked"]
            row[arm] = r["end"]-r["begin"]
        if j:
            times.append(row)
    result = paired([r["A"] for r in times],[r["B"] for r in times])
    return dict(rows_ns=times,elapsed_ns=result,consistent=result["wins"]==len(times))


def contrast(pages,field):
    return paired([pages[i][field] for i,j in PAIRS],[pages[j][field] for i,j in PAIRS])


def decision(whole,decode):
    return (whole["wins"]==decode["wins"]==len(PAIRS)
            and whole["median_reduction"]>whole["full_range"])


def analyze(folder):
    pages,traces,updates = audit(folder)
    times = {k:contrast(pages,k) for k in ("elapsed_ns","post_first_ns","first_choice_ns","tail_ns",
                                         "peak_reserved_bytes","peak_allocated_bytes")}
    return dict(pages=pages,pairs=PAIRS,timing=times,parity=traces[3]["gate"],updates=updates,
                blocks_reduced={m:DEPTH*sum(work(m)["reduced"]) for m in ("full","append")},
                positions=[P,P+N-1],advance=decision(times["elapsed_ns"],times["post_first_ns"]))


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"evidence"),indent=2))
