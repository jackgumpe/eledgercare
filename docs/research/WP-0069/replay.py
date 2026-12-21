"""CPU-only audit and descriptive attribution for the single scheduled Linux series."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import median
import gzip
import json
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, encode, read, require, sha, validate
from timing import HI, LO, PROMPT, SCHEDULE, validate_trace

REFERENCE = HERE.parent / "WP-0067/evidence"
PLAN = HERE.parents[1] / "coordination/WP-0069"


class Coverage:
    """Union measure for half-open intervals, without summing simultaneous activities."""
    def __init__(self, intervals):
        self.starts = []
        self.stops = []
        for a,b in sorted(intervals):
            require(0 < a <= b, "bad interval")
            if self.stops and a <= self.stops[-1]:
                self.stops[-1] = max(b, self.stops[-1])
            else:
                self.starts.append(a)
                self.stops.append(b)
        self.prefix = [0]
        for a,b in zip(self.starts, self.stops):
            self.prefix.append(self.prefix[-1]+b-a)

    def through(self, t):
        i = bisect_right(self.starts, t) - 1
        return 0 if i < 0 else self.prefix[i]+min(t,self.stops[i])-self.starts[i]

    def measure(self, a, b):
        return self.through(b) - self.through(a)


def activities(folder, trace):
    info = trace["activity"]
    packed = (folder / "activity.u64.gz").read_bytes()
    require(sha(packed) == info["sha256"] and 0 < info["rows"] <= 800000, "packed trace")
    with gzip.open(folder / "activity.u64.gz","rb") as f:
        data = f.read(56*info["rows"]+1)
    require(len(data) == 56*info["rows"] and sha(data) == info["uncompressed_sha256"], "trace seal")
    return list(struct.iter_unpack("<7Q", data))


def device_coverage(rows, trace):
    edges = trace["decisions"]
    left, right = edges[LO-PROMPT][0], edges[HI-PROMPT][0]
    require(all(1 <= k <= 5 and 0 < a <= b for k,a,b,*_ in rows), "invalid activity")
    gpu = [(a,b) for k,a,b,*_ in rows if k <= 3]
    api = [(a,b) for k,a,b,tid,*_ in rows if k > 3 and tid == trace["tid"]]
    require(gpu and api and all(min(a for a,b in spans) < left and max(b for a,b in spans) > right
                              for spans in (gpu, api)), "activity clock coverage")
    detail = {}
    for pos in range(LO,HI):
        a,b = edges[pos-PROMPT][0], edges[pos-PROMPT+1][0]
        items = [r for r in rows if a <= r[1] < b]
        cnt = Counter(row[0] for row in items)
        copies = Counter(r[4] for r in items if r[0]==2 and r[6]==2)
        require(cnt[1] and cnt[4] and cnt[5] and copies[512] == 11 and copies[8] >= 1,
                f"missing step activity {pos}")
        detail[str(pos)] = dict(kinds=dict(cnt), dtoh_bytes_histogram=dict(copies),
                                streams=sorted({r[3] for r in items if r[0] <= 3}),
                                runtime_131=sum(r[0]==4 and r[4]==131 for r in items))
    return (Coverage(gpu), Coverage(api), Coverage(gpu+api)), detail


def breakdown(trace, coverage=None):
    total = Counter()
    cpu = Counter()
    counts = Counter()
    inside_gpu = Counter()
    inside_api = Counter()
    neither = Counter()
    individual = {}
    edges = trace["decisions"]
    for pos in range(LO, HI):
        j = pos-PROMPT
        chain = [[*edges[j][:2],"between"], *trace["sites"][str(pos)], edges[j+1]]
        per_step = Counter()
        for x,y in zip(chain, chain[1:]):
            a,b,site = x[0],y[0],x[2]
            require(a < b and y[1] >= x[1], "step boundaries")
            total[site] += b-a
            counts[site] += 1
            per_step[site] += b-a
            cpu[site] += y[1]-x[1]
            if coverage:
                gpu,api,either = coverage
                inside_gpu[site] += gpu.measure(a,b)
                inside_api[site] += api.measure(a,b)
                neither[site] += b-a-either.measure(a,b)
        require(sum(per_step.values()) == edges[j+1][0]-edges[j][0], "step conservation")
        individual[str(pos)] = dict(per_step)
    result = dict(wall_ns=dict(total), cpu_ns=dict(cpu), counts=dict(counts), by_position_ns=individual)
    if coverage:
        result.update(gpu_overlap_ns=dict(inside_gpu), api_overlap_ns=dict(inside_api),
                      neither_ns=dict(neither))
    return result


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
    require(ended["attempted"] == ended["valid"] == list(range(7)) and not ended["not_started"]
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
                and validate(row,pre,slot) == valid["path"] == "triton"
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
        require((folder/f"trace-{slot}.json").exists() == (slot in (2,3,5,6)), "trace schedule")
        if slot in (2,3,5,6):
            t = traces[slot] = item("trace")
            validate_trace(t, slot, row["token_ids"])
            e = t["decisions"]
            require(phase[1] <= e[0][0] < e[-1][0] <= phase[2], "selection envelope")
            spans = [b[0]-a[0] for a,b in zip(e,e[1:])]
            page.update(post_first_ns=sum(spans), median_step_ns=median(spans),
                        matched_ns=sum(spans[LO-PROMPT:HI-PROMPT]))
        pages.append(page)
    require(last < verified["mono"], "final verification")
    return pages, traces


def analyze(folder):
    pages,traces = audit(folder)
    host = breakdown(traces[5])
    rows = activities(folder,traces[6])
    coverage,steps = device_coverage(rows,traces[6])
    activity = breakdown(traces[6],coverage)
    span = pages[6]["matched_ns"]
    g = sum(activity["gpu_overlap_ns"].values())
    a = sum(activity["api_overlap_ns"].values())
    z = sum(activity["neither_ns"].values())
    both = g+a+z-span
    require(0 <= both <= min(a,g) and z >= 0, "union accounting")
    ordinary = (pages[1]["elapsed_ns"]+pages[4]["elapsed_ns"])/2
    light = (pages[2]["elapsed_ns"]+pages[3]["elapsed_ns"])/2
    matched = (pages[2]["matched_ns"]+pages[3]["matched_ns"])/2
    return dict(pages=pages, positions=list(range(LO,HI)), activity_records=len(rows),
                perturbation=dict(light_vs_ordinary=light/ordinary-1, host_vs_light=pages[5]["matched_ns"]/matched-1,
                                  activity_vs_host=span/pages[5]["matched_ns"]-1),
                activity_union_ns=dict(gpu_only=g-both, api_only=a-both, both=both, neither=z, span=span),
                host=host, activity=activity, device_steps=steps)


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"evidence"), indent=2))
