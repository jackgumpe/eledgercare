"""Device-free replay of the stock observer, paired regions and ordered comparison receipts."""
from collections import Counter
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha, validate
from positions import (SCHEDULE, SAMPLE, P, N, LAYER, ARMS, ORDERS, validate as validate_trace)

REFERENCE = HERE.parent / "WP-0067/evidence"
PLAN = HERE.parents[1] / "coordination/WP-0070"
REGIONS = dict(preparation=("rotary_setup","project_norm","rotate_clean","end_preparation"),
               selection=("eligibility","topk","entmax","bias_validity","end_selection"))


def audit(folder):
    release = read(PLAN / "release.json")
    pre = read(COORD / "preflight.json")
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
    require(ended["attempted"] == ended["valid"] == list(range(10)) and not ended["not_started"]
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
        page = dict(slot=slot, mode=mode, elapsed_ns=time["elapsed_ns"], output_sha256=valid["sha256"])
        require((folder/f"trace-{slot}.json").exists() == (slot>0), "trace schedule")
        if slot>0:
            t = traces[slot] = item("trace")
            validate_trace(t, slot, row["token_ids"])
            e = t["choices"]
            require(phase[1] <= e[0][0] < e[-1][0] <= phase[2], "selection envelope")
            spans = [b[0]-a[0] for a,b in zip(e,e[1:])]
            page.update(post_first_ns=sum(spans), median_step_ns=median(spans),
                        matched_ns=sum(spans[SAMPLE.start-P:SAMPLE.stop-P]))
        pages.append(page)
    require(last < verified["mono"], "final verification")
    return pages, traces, last, verified["mono"]


def totals(trace):
    result = Counter()
    for pos in SAMPLE:
        tick = {(layer,label):t for t,label,layer in trace["marks"][str(pos)]}
        for i in range(12):
            for parent,seq in REGIONS.items():
                result[parent] += tick[i,seq[-1]]-tick[i,seq[0]]
                if trace["arm"]=="B":
                    for a,b in zip(seq,seq[1:]):
                        result[a] += tick[i,b]-tick[i,a]
    if trace["arm"]=="B":
        for name,seq in REGIONS.items():
            require(sum(result[key] for key in seq[:-1])==result[name],"partition")
    return dict(result)


def contrast(records):
    pairs = [sorted([i,i+1],key=lambda j:SCHEDULE[j]) for i in range(1,9,2)]
    out = {}
    for parent,seq in REGIONS.items():
        delta = [records[b][parent]-records[a][parent] for a,b in pairs]
        ranks = [sorted(seq[:-1],key=records[b].get,reverse=True) for a,b in pairs]
        gaps = [records[b][rank[0]]-records[b][rank[1]] for (a,b),rank in zip(pairs,ranks)]
        leaders = [rank[0] for rank in ranks]
        clear = len(set(leaders))==1 and median(gaps)>max(map(abs,delta)) and min(gaps)>0
        out[parent] = dict(deltas_ns=delta, gaps_ns=gaps, leaders=leaders,
                           separated=leaders[0] if clear else None,
                           median_ns={k:median(records[b][k] for a,b in pairs) for k in seq[:-1]})
    return out


def replay(folder,last,end):
    init = read(folder/"bench-start.json")
    stamp = init["mono"]
    require(last<=stamp<end<=stamp+600*10**9 and init["layer"]==LAYER,"replay envelope")
    data = []
    digest = None
    for i,order in enumerate((ARMS,*ORDERS)):
        receipt = read(folder/f"bench-{i:02d}.json")
        if i==0:
            digest = receipt["reference_sha256"]
        require(receipt["block"]==i and receipt["edge_trials"]==30
                and receipt["reference_sha256"]==digest and len(bytes.fromhex(digest))==32, "reference")
        row = {}
        for arm,r in zip(order,receipt["results"],strict=True):
            start = read(folder/f"attempt-{i}-{arm}.json")
            require(r==read(folder/f"pass-{i}-{arm}.json") and start["block"]==i
                    and start["arm"]==r["arm"]==arm and r["verified_rows"]==N
                    and stamp<=start["mono"]<=r["begin"]<r["end"]<=r["checked"]<end
                    and 0<r["peak"]<=12*GIB and r["research_builds"]==
                    dict(native=0,fresh=N,vectors=N,summaries=13)[arm] and r["research_vectors"]==
                    dict(native=0,fresh=2*N,vectors=21,summaries=2*N)[arm], "arm linkage")
            row[arm] = r["end"]-r["begin"]
            stamp = r["checked"]
        if i:
            data.append(row)
    outcomes = {}
    for arm in ARMS[1:]:
        for base in (("native",) if arm=="fresh" else ("fresh","native")):
            diff = [r[base]-r[arm] for r in data]
            ratios = [d/r[base] for d,r in zip(diff,data)]
            outcomes[base+"_minus_"+arm] = dict(ns=diff,median_ns=median(diff),
                    wins=sum(d>0 for d in diff),median_fraction=median(ratios))
    return dict(rows_ns=data, reference_sha256=digest,
                median_ns={k:median(row[k] for row in data) for k in ARMS}, comparisons=outcomes)


def analyze(folder):
    pages,traces,last,end = audit(folder)
    measurements = {i:totals(traces[i]) for i in range(1,9)}
    return dict(pages=pages, regions_ns=measurements, partition=contrast(measurements),
                replay=replay(folder,last,end))


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"evidence"),indent=2))
