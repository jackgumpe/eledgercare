"""Offline replay of the balanced timing experiment. Durations in ns."""
from pathlib import Path
from itertools import pairwise
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,77,74,80)]
from audit import COORD, GIB, encode, read, require, sha
from series import (SCHEDULE, REQUEST, slots, check_trace, check_cutoff,
                    check_fixtures, contrast, STOCK, PLAN, FILES)
# Import the local series before the older input helper changes the search path.
from inputs import validate, expected_rgb

REFERENCE = HERE.parent / "WP-0067/evidence"



def audit(folder):
    release = read(PLAN / "release.json")
    inputs = read(PLAN / "rasters.json")
    valid_slots = list(range(21))
    held = []
    require(release["pairs"]==list(REQUEST) and release["disk"] ==
            dict(floor_bytes=14*GIB, admission_extra_bytes=512*2**20, run_limit_bytes=64*2**20)
            and release["observed"]["free_disk_bytes"]>=14*GIB+512*2**20, "schedule and disk")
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
            and opened["disk"]["free"] >= 14*GIB+512*2**20
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 14*GIB and s["bytes"] <= 64*2**20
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
    a,b = slots("boundary","GH")
    for kind in ("gate","expert_gate"):
        require(traces[a][kind]["digests"] == traces[b][kind]["digests"], "parity linkage")
    require(traces[a]["gate"]["capture"]==traces[b]["gate"]["capture"], "weighting linkage")
    require(last < verified["mono"] and ended["mono"]<=start+360*10**9,"final verification")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples)
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return pages, traces


def windows(trace):
    """Use only existing consecutive choice times, including the last step to stop."""
    edges = trace["choices"]
    gaps = [b[0]-a[0] for a,b in pairwise(edges)]
    require(len(gaps)==210 and all(type(x) is int and x>0 for x in gaps), "choice intervals")
    def part(lo, hi):
        data = gaps[lo:hi]
        return dict(ns=sum(data), slow=sum(x>60_000_000 for x in data), max_ns=max(data))
    return dict(slot=trace["slot"], arm=trace["arm"], left=part(69,101), middle=part(101,165),
                right=part(165,197), decode=part(0,210))


def episode(a, b):
    """Signed B minus A, opposite to savings. Detect costs of either sign."""
    require(a["arm"]=="A" and b["arm"]=="B" and abs(a["slot"]-b["slot"])==1, "window pair")
    left, mid, right = (b[k]["ns"]-a[k]["ns"] for k in ("left","middle","right"))
    adjusted = mid-left-right
    count = b["middle"]["slow"]-a["middle"]["slow"]
    def matches(sign):
        return sign*mid>=10**9 and sign*adjusted>=10**9 and sign*count>=16
    tag = "B" if matches(1) else "A" if matches(-1) else None
    return dict(A=a["slot"], B=b["slot"], middle_ns=mid, adjusted_ns=adjusted,
                extra_slow=count, flagged=tag)


def locations(traces, orders):
    calls = [windows(traces[j]) for j in range(5,21)]
    require(len(orders)==8 and [c["slot"] for c in calls]==list(range(5,21)) and
            "".join(c["arm"] for c in calls)=="".join(orders), "interval order")
    pairs = []
    for j in range(0,16,2):
        a,b = sorted(calls[j:j+2],key=lambda c:c["arm"])
        pairs.append(episode(a,b))
    return dict(calls=calls,pairs=pairs)


def analyze(folder):
    pages, traces = audit(folder)
    measured = [p for p in pages if p["mode"] in "AB"]
    diagnostic = traces[2]
    return dict(pages=pages, request=contrast(measured), windows=locations(traces,REQUEST),
                expert_gate=diagnostic["expert_gate"],
                attention_visits=diagnostic["gate"]["visits"],
                schedule_bytes=[traces[j]["expert_gate"]["bytes_per_read"]*
                                traces[j]["expert_gate"]["host_reads"] for j in (1,2)])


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
