"""Offline replay of the balanced timing experiment. Durations in ns."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha
from inputs import PLAN, CASES, FILES, validate, expected_rgb
from series import (SCHEDULE, LOCAL, REQUEST, slots, check_trace, check_cutoff,
                    check_fixtures, decide, load_replay, active_slots, STOCK)

REFERENCE = HERE.parent / "WP-0067/evidence"



def audit(folder):
    release = read(PLAN / "release.json")
    inputs = read(PLAN / "rasters.json")
    replays = {case:load_replay(folder,case) for case in CASES}
    valid_slots = active_slots({case:r["result"]["advance"] for case,r in replays.items()})
    held = [i for i in range(len(SCHEDULE)) if i not in valid_slots]
    require(release["pairs"]==list(LOCAL), "local schedule")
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
            and verified["mono"] <= ended["mono"] <= opened["mono"]+2400*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == valid_slots
            and ended["not_started"]==held
            and ended["status"] == "complete" and ended["released"] and ended["returncode"] == 0
            and not (folder/"failure.json").exists(), "series incomplete")
    require(opened["gpu"]["compute"] == ended["gpu"]["compute"] == 0
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 16*GIB and s["bytes"] <= 256*2**20
                    and opened["mono"] <= s["mono"] <= ended["mono"] for s in samples), "resource observations")
    require(read(folder/"platform.json") == read(REFERENCE/"platform.json")
            and loaded["modules"] == verified["modules"] == read(REFERENCE/"loaded.json")["modules"]
            and loaded["weights"] == verified["weights"] == read(REFERENCE/"loaded.json")["weights"],
            "runtime drift")
    pages, traces = [], {}
    last = loaded["ready_ns"]
    refs = {}
    for slot in valid_slots:
        case,mode = SCHEDULE[slot]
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
        else:
            require(reference == (HERE.parent/f"WP-0074/evidence/output-{STOCK[case]}.json").read_bytes(),
                    "archived stock mismatch")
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
        if mode=="H":
            replay = replays[case]
            require(last<=replay["start"]<replay["end"], "replay after diagnostic")
            last = replay["end"]
            start = replay["start"]
    require(last<verified["mono"] and ended["mono"]<=start+360*10**9,"final verification")
    for case in CASES:
        replay = replays[case]
        a,b = slots(case,"GH")
        require(traces[a]["gate"]["capture"]==traces[b]["gate"]["capture"]==
                {k:replay[k] for k in ("inputs","priors")}, "capture linkage")
        require(traces[a]["gate"]["digests"]==traces[b]["gate"]["digests"],"parity linkage")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples)
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=64*2**20, "return")
    for slot in held:
        for prefix in ("start","time","output","valid","trace","raw"):
            require(not (folder/f"{prefix}-{slot}.json").exists(), "held request present")
    return pages,traces,replays


def analyze(folder):
    pages,traces,replays = audit(folder)
    results = {}
    for case in CASES:
        a,b = slots(case,"GH")
        measured = [p for p in pages if p["case"]==case and p["mode"] in "AB"]
        replay = replays[case]
        require(bool(measured)==replay["result"]["advance"], "gating")
        summary = {k:v for k,v in replay.items() if k!="widths"}
        counts = {str(m):replay["widths"].count(m) for m in sorted(set(replay["widths"]))}
        results[case] = dict(local=summary, paired_visits=traces[b]["gate"]["visits"],
                rows_by_width=counts, fp32_values=sum(replay["widths"]),
                zero_permutations=[traces[i]["gate"]["zero_permutations"] for i in (a,b)],
                request=decide(REQUEST,[p["elapsed_ns"] for p in measured]) if measured else None)
    return dict(pages=pages, cases=results)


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


if __name__=="__main__":
    print(json.dumps(verify(HERE/"evidence"),indent=2))
