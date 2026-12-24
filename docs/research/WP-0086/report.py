"""Offline replay of the 48-page comparison. Durations in ns."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,74,77)]
from audit import COORD, GIB, encode, read, require, sha
from series import (SCHEDULE, REQUEST, CASES, sources, decide, check_trace, check_cutoff,
                    check_fixtures, PLAN, FILES, WIDTH, DOCUMENTS, PAIRS, COMPARATORS, GROUP, SUITE, SLOTS)
# Import the local series before the older input helper changes the search path.
from grading import assemble,accuracy,coverage
from fixture import DENSE
from inputs import validate, expected_rgb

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
    valid_slots = list(range(SLOTS))
    held = []
    require(release["pairs"]==list(PAIRS) and release["disk"] ==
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
            and verified["mono"] <= ended["mono"] <= opened["mono"]+SUITE*10**9, "time envelope")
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
        elif slot<=WIDTH:
            require(mode=="A","stock first")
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
                    peak_allocated_bytes=time["cuda_max_allocated_bytes"], peak_host_kib=time["peak_host_kib"],
                    render_ns=phase[1]-phase[0],tokens=row["count"])
        require(0<page["peak_allocated_bytes"]<=page["peak_reserved_bytes"]
                and valid["same_as_first"] is True, "memory or identity")
        require((folder/f"trace-{slot}.json").exists() == (slot>0), "trace schedule")
        if slot>0:
            t = traces[slot] = item("trace")
            check_trace(t, slot, row["token_ids"])
            e = t["choices"]
            p = t["prefill"]
            pos = [j for j,v in enumerate(row["token_ids"]) if v==128827]+[row["count"]]
            q = [e[j*row["count"]//4][0] for j in range(5)]
            page.update(input_ns=p[1]-p[0],quarters_ns=[b-a for a,b in zip(q,q[1:])],
                        choices_per_page=[b-a for a,b in zip(pos,pos[1:])])
            require(phase[1] <= p[0] < p[1] < e[0][0] < e[-1][0] <= phase[2], "selection envelope")
            page.update(first_choice_ns=e[0][0]-phase[0], post_first_ns=e[-1][0]-e[0][0],
                        tail_ns=phase[4]-e[-1][0])
            n = row["count"]
            if case==DENSE and n>=2100:
                # Adjacent windows in saturated history. Same number of refreshes.
                page["late512_ns"] = [e[n-512][0]-e[n-1024][0],e[n][0]-e[n-512][0]]
        pages.append(page)
    require(last < verified["mono"] and ended["mono"]<=start+360*10**9,"final verification")
    check_cutoff(read(folder/"cutoff.json"))
    returned = read(folder/"return.json")
    require(returned["service_inactive"] and returned["supervisor_and_worker_absent"]
            and returned["file_lock_reacquired_and_returned"] and returned["compute_jobs_at_recheck"]==0
            and returned["valid"]==returned["attempted"]==valid_slots and returned["not_started"]==held
            and returned["samples"]==len(samples) and returned["service"]=="eld-wp0086-native-01.service"
            and returned["peak_owned_mib"]==max(s["owned_mib"] for s in samples)
            and returned["status"]=="complete" and returned["log_size"]<=16*2**20, "return")
    require(returned["min_free_disk_bytes"]==min(s["free"] for s in samples) and
            returned["peak_directory_sample_bytes"]==max(s["bytes"] for s in samples),
            "observed limits")
    return pages, traces


def documents(folder,pages):
    docs = []
    gold = None
    for j,arm in enumerate(DOCUMENTS):
        ids = list(range(1+WIDTH*j,1+WIDTH*(j+1)))
        parts = [pages[i] for i in ids]
        require([p["case"] for p in parts]==list(CASES) and all(p["mode"]==arm for p in parts),
                "document order")
        parsed = [read(folder/f"output-{i}.json")["parsed"] for i in ids]
        doc = assemble(parsed,[p["output_sha256"] for p in parts])
        target = folder/f"document-{j}.json"
        require(encode(doc)==target.read_bytes(),"materialized document")
        if j==0:
            gold = doc
        require(doc==gold,"document stock")
        row = read(folder/f"duration-{j}.json")
        begin,end = row["begin"],row["end"]
        first = read(folder/f"time-{ids[0]}.json")["phase_ns"][0]
        last = read(folder/f"time-{ids[-1]}.json")["phase_ns"][-1]
        valid = read(folder/f"valid-{ids[-1]}.json")["mono"]
        require(begin==first and (not docs or docs[-1]["end"]<=begin) and last<=end<=valid and end-begin==row["ns"] and
                row["sha256"]==sha(encode(doc)) and (row["doc"],row["arm"])==(j,arm) and
                row["peak_host_kib"]>=max(p["peak_host_kib"] for p in parts)>0,"document envelope")
        gaps = row["ns"]-sum(p["elapsed_ns"] for p in parts)
        require(gaps>=0,"request accounting")
        docs.append(dict(row,other_ns=gaps,tokens=sum(p["tokens"] for p in parts),
                         decode_ns=sum(p["post_first_ns"] for p in parts)))
    truth = accuracy(gold)
    require(truth==read(folder/"first-stock.json"),"truth replay")
    return score(pages, docs, truth)


def score(pages, docs, truth):
    require(len(docs)==len(DOCUMENTS) and len(pages)==SLOTS,"population")
    complete = coverage(truth)
    correct = complete and truth["edits"]==0
    targets = pages[1+CASES.index(DENSE)]["tokens"]>=2100
    results = {}
    for k,ref in enumerate(COMPARATORS):
        first,last = k*GROUP,(k+1)*GROUP
        batch = docs[first:last]
        order = "".join(REQUEST).replace("A",ref)
        require("".join(r["arm"] for r in batch)==order, "contrast order")
        # A in the arithmetic is the local comparator (stock, R or E).
        overall = decide(REQUEST,[r["ns"] for r in batch])
        windows = {}
        for i,case in enumerate(CASES):
            entries = pages[1+i::WIDTH][first:last]
            require("".join(x["mode"] for x in entries)==order and
                    all(x["case"]==case and x["tokens"]==pages[i+1]["tokens"]
                        and x["elapsed_ns"]<=360*10**9 for x in entries),"window identity")
            w = decide(REQUEST,[x["elapsed_ns"] for x in entries])
            windows[case] = dict(w,tokens=entries[0]["tokens"])
        document_pass = correct and overall["advance"]
        dense_pass = correct and targets and windows[DENSE]["advance"]
        results[ref] = dict(overall=overall,windows=windows,document_pass=document_pass,
                        dense_pass=dense_pass,across_all=document_pass and targets and
                        all(w["advance"] for w in windows.values()))
    return dict(segments=pages, documents=docs, truth=truth, complete=complete, correct=correct,
                targets=targets, contrasts=results)


def analyze(folder):
    pages,traces = audit(folder)
    return documents(folder,pages)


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
    summary = verify(HERE/"evidence")
    if sys.argv[1:]==["--brief"]:
        print({k:summary[k] for k in ("complete","correct","targets")})
        print({k:summary["truth"][k] for k in ("edits","words","exact_pages")})
        for ref,c in summary["contrasts"].items():
            print(ref, {k:c[k] for k in ("document_pass","dense_pass","across_all")})
            for label,record in [("all",c["overall"]),*c["windows"].items()]:
                print(label,record["median"],record["advance"],record["slowdown"])
    else:
        print(json.dumps(summary,indent=2))
