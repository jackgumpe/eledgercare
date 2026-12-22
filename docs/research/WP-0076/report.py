"""Offline replay of the balanced timing experiment. Durations in ns."""
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha
from inputs import PLAN, PAGE, CASES, FILES, prompt, validate, expected_rgb, candidates
from series import SCHEDULE, BLOCKS, STEPS, DEPTH, slots, check_trace, check_cutoff, labels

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
    require(release["schedule"] == list(SCHEDULE) and release["slots"] == len(SCHEDULE)
            and release["installed"] == sha((COORD/"installed.json").read_bytes()) and
            opened["release_sha256"] == sha((PLAN / "release.json").read_bytes())
            and release["preflight"] == sha((COORD / "preflight.json").read_bytes()), "release pin")
    require(release["from"] <= opened["utc"] <= ended["utc"] < release["until"]
            and opened["mono"] < loaded["ready_ns"] <= opened["mono"]+600*10**9
            and verified["mono"] <= ended["mono"] <= opened["mono"]+2400*10**9, "time envelope")
    require(ended["attempted"] == ended["valid"] == list(range(len(SCHEDULE))) and not ended["not_started"]
            and ended["status"] == "complete" and ended["released"] and ended["returncode"] == 0
            and not (folder/"failure.json").exists(), "series incomplete")
    require(opened["gpu"]["compute"] == ended["gpu"]["compute"] == 0
            and opened["gpu"]["free_mib"] >= 10240 and len(samples) == ended["observations"]
            and any(s["owned_mib"] > 0 for s in samples)
            and all(s["compute"] in (0,1) and s["free"] >= 15*GIB and s["bytes"] <= 256*2**20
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
        else:
            require(reference == (HERE.parent/"WP-0074/evidence/output-5.json").read_bytes(),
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
            require(phase[1] <= t["callbacks"]["setup"][0] < t["callbacks"]["cleanup"][1] <= phase[2], "clock envelope")
            page.update(first_choice_ns=e[0][0]-phase[0], post_first_ns=e[-1][0]-e[0][0],
                        tail_ns=phase[4]-e[-1][0])
        pages.append(page)
    require(last<verified["mono"] and ended["mono"]<=start+360*10**9,"final verification")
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


def measure(trace):
    """Take consecutive choice intervals at the same hit locations in all three arms."""
    choices = trace["choices"]
    total = sum(choices[s+1][0] - choices[s][0] for s in STEPS)
    arm = trace["arm"]
    stats = trace["callbacks"]
    row = dict(slot=trace["slot"], T=total, tagged=stats["sites"], untagged=stats["untagged"],
               setup_ns=stats["setup"][1]-stats["setup"][0],
               cleanup_ns=stats["cleanup"][1]-stats["cleanup"][0],
               gen_other=stats["generator_other"], changes=stats["set_region_events"],
               arm_ns=sum(b-a for _, on, a, b in stats["switches"] if on),
               disarm_ns=sum(b-a for _, on, a, b in stats["switches"] if not on))
    if arm == "A":
        return row
    width = len(labels(arm))
    keys = "PS" if arm == "B" else "PSQW"
    for k in keys:
        row[k] = 0
    for step in STEPS:
        events = trace["marks"][str(step)]
        for i in range(DEPTH):
            t = {tag: stamp for stamp, tag in events[i*width:(i+1)*width]}
            for k in keys:
                row[k] += t["/"+k] - t[k]
    require(0 < row["P"] + row["S"] < total, "outer coverage")
    row["shares"] = {k: row[k]/total for k in keys}
    row["gap"] = row["S"] - row["P"]
    if arm == "C":
        require(0 < row["W"] < row["S"] and 0 < row["Q"] < row["P"], "nested coverage")
        row["inner"] = row["W"] - row["Q"]
        row["remainder"] = row["gap"] - row["inner"]
    return row


def spread(xs):
    return max(xs)-min(xs)


def rank(gaps, hurdle):
    if min(gaps) > hurdle:
        return "selection"
    if max(gaps) < -hurdle:
        return "preparation"
    return "unresolved"


def summarize(blocks):
    require(len(blocks) == 6 and all(set(b) == set("ABC") for b in blocks), "six triplets")
    gaps = {arm: [b[arm]["gap"] for b in blocks] for arm in "BC"}
    both = gaps["B"] + gaps["C"]
    paired = [c-b for b,c in zip(gaps["B"],gaps["C"],strict=True)]
    deltas = {y+"-"+x: [b[y]["T"]-b[x]["T"] for b in blocks] for x,y in ("AB","AC","BC")}
    ranges = {k: spread(v) for k,v in gaps.items()}
    h = max(map(abs,paired))
    threshold = max(*ranges.values(),h)
    by_block = [max(abs(paired[i]), *(abs(x[i]) for x in deltas.values())) for i in range(6)]
    d = max(by_block)
    return dict(gaps=gaps, range_ns=ranges, C_minus_B_gap=paired, H=h,
                largest_change_blocks=[i+1 for i,v in enumerate(paired) if abs(v)==h],
                hurdle=threshold, outer_only=rank(gaps["B"],ranges["B"]),
                direction=rank(both,threshold), T_differences=deltas,
                sensitivity_D=d, sensitivity_blocks=[i+1 for i,v in enumerate(by_block) if v==d],
                original_screen=rank(both,d),
                medians={a:{k:median(b[a][k] for b in blocks)
                            for k in blocks[0][a] if k not in ("shares","slot")} for a in "ABC"})


def analyze(folder):
    pages, traces = audit(folder)
    blocks = []
    for i, order in enumerate(BLOCKS):
        block = {}
        for j, arm in enumerate(order):
            slot = 3+3*i+j
            require(SCHEDULE[slot] == ["boundary", arm], "balanced order")
            block[arm] = measure(traces[slot])
        blocks.append(block)
    return dict(pages=pages, steps=STEPS, orders=list(BLOCKS), blocks=blocks,
                decision=summarize(blocks), paired_visits=traces[2]["gate"]["visits"])


if __name__=="__main__":
    folder = HERE/"evidence"
    inventory = read(PLAN/"checks.json")
    require({f.name:sha(f.read_bytes()) for f in folder.iterdir()}==inventory["files"],"inventory")
    result = analyze(folder)
    require(json.loads(json.dumps(result))==read(PLAN/"summary.json"),"summary")
    print(json.dumps(result,indent=2))
