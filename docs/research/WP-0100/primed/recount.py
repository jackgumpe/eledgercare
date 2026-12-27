"""Offline reconstruction of the w09 record. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from design import SCHEDULE
from judgment import replay
from transaction import check, SAMPLE

E = HERE / "evidence"
C = HERE.parents[2] / "coordination/WP-0100/primed"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted", "binding")
    check(sha256((HERE.parents[3]/review["report"]).read_bytes()).hexdigest()
          == review["return_sha256"], "review receipt")
    opened, end, ret = read("opening"), read("terminal"), read("return")
    check(opened["release_sha256"] == sha256((C/"release.json").read_bytes()).hexdigest()
          and r["from"] <= opened["utc"] <= end["utc"] < r["until"]
          and 0 <= end["mono"] - opened["mono"] <= 2400*10**9, "lease interval")
    check(ret["service_inactive"] and ret["supervisor_and_worker_absent"] and
          ret["file_lock_reacquired_and_returned"] and ret["status"] == end["status"] and
          ret["compute_jobs_at_recheck"] == end["gpu"]["compute"] == opened["gpu"]["compute"] == 0,
          "retirement")
    rows = read("observations")
    check(len(rows) == ret["samples"] == end["observations"] and
          min(x["free"] for x in rows) == ret["min_free_disk_bytes"] >= 10*2**30
          and max(x["bytes"] for x in rows) == ret["peak_directory_sample_bytes"] <= 64*2**20
          and max(x["owned_mib"] for x in rows) == ret["peak_owned_mib"] > 0
          and all(x["compute"] in (0, 1) for x in rows), "resource samples")
    begin, exit_row, loaded, verified = map(read, ["begin-S", "exit-S", "loaded-S", "verified-S"])
    check(begin["pid"] == exit_row["pid"] and ret["workers"] == [begin["pid"]]
          and exit_row["returncode"] == end["returncode"] == 0
          and loaded["weights"] == verified["weights"] and loaded["modules"] == verified["modules"]
          and 0 <= loaded["ready_ns"] - begin["mono"] <= 600*10**9, "worker")
    warmup = read("warm-verified")
    check(r["startup"] == ["warm", "cutoff", "fixtures"] and loaded["ready_ns"] <=
          read("warm-start")["mono"] <= warmup["mono"] <= read("start-0")["mono"]
          <= begin["mono"]+600*10**9 and warmup["mono"]-read("warm-start")["mono"] <= 420*10**9
          and warmup["peak"] <= 12*2**30, "startup")
    old = HERE.parents[1]/"WP-0098/evidence"
    check((E/"warm-output.json").read_bytes() == (old/"output-0.json").read_bytes()
          and sha256((E/"warm-output.json").read_bytes()).hexdigest() ==
          r["warm_sha256"] == warmup["sha256"], "warm-up")
    for kind in ("fixtures","cutoff"):
        check(warmup[kind] == json.loads((old/(kind+"-S.json")).read_bytes()), kind)
    last = warmup["mono"]
    valid = end["valid"]
    check(valid == ret["valid"] == list(range(len(valid))) and
          end["not_started"] == ret["not_started"] == list(range(len(valid),len(SCHEDULE))), "slots")
    for kind in ("valid", "start", "trial"):
        check({p.name for p in E.glob(kind+"-*.json")} == {f"{kind}-{i}.json" for i in valid}, kind)
    for i in valid:
        start, receipt = read(f"start-{i}"), read(f"valid-{i}")
        check(start["slot"] == i and last <= start["mono"] < receipt["mono"] <= start["mono"]+420*10**9,
              "sequence")
        last = receipt["mono"]
    check(last <= verified["mono"] <= exit_row["mono"] <= end["mono"], "final checks")


def recount():
    output = (HERE.parents[1]/"WP-0092/evidence/output-25.json").read_bytes()
    check(sha256(output).hexdigest() ==
          "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf", "fixture")
    ref = json.loads(output)
    custody()
    replay(E, ref)
    cold = json.loads((HERE.parent/"evidence/trial-0.json").read_bytes())["retained"]
    current = read("trial-0")["retained"]
    for key in ("raw", "masked"):
        diff = [i for i, (a,b) in enumerate(zip(cold["scores"],current["scores"],strict=True))
                if a[key] != b[key]]
        print("Unwarmed versus restored startup",key,len(diff),"differences, first",diff[:1])
    print("Choice differences between initial controls",
          [i for i,(a,b) in enumerate(zip(cold["choices"],current["choices"],strict=True)) if a!=b])
    if read("decision")["status"] != "pass":
        print("No full agreement claim")
        return
    ids = ref["token_ids"]
    controls = read("trial-0")["retained"]
    totals = dict(physical=0, visits=0, singleton=0, accepted=0, choices=0, layers=0)
    for slot, (name, t, d) in enumerate(SCHEDULE):
        row = read(f"trial-{slot}")
        a = row["retained"]
        check(a == controls, "control drift")
        useful = t > 0 and t < len(ids) and ids[t] == d
        physical = len(ids) + int(bool(t) and not useful)
        check(row["singleton_forwards"] == 1+physical-2*int(t>0) and
              row["observed_positions"] == sum(row["graph_calls"]) == physical*12, "work")
        for i, score in enumerate(a["scores"]):
            prefix = ids[:i]
            distance = prefix[::-1].index(128827) if prefix else 0
            check(score["guard"] == dict(marker_cum=prefix.count(128827), scanned=i, page_len=distance)
                  and len(score["raw"]) == len(score["masked"]) == 64, "guard state")
        for i in SAMPLE:
            state = a["rows"][str(i)]
            p = 826+i
            page = ids[:i].count(128827)
            offset = 274 + ids[:i][::-1].index(128827)
            span = {1:(0,9), 2:(8,18), 3:(17,26)}[page]
            refresh = [827]+list(range(832,p+1,32))
            check(state["length"] == p+1 and state["blocks"] == list(range(*span)), "layout")
            for layer, route in zip(state["state"],state["routes"],strict=True):
                check((layer["page"],layer["token"]) == (page,offset)
                      and layer["builds"] == len(refresh) and layer["refreshed"] == refresh[-1]
                      and route["width"] == p//32+1, "state counts")
                totals["layers"] += 1
        check(all((score["raw"] == score["masked"]) == (i>=142)
                  for i,score in enumerate(a["scores"])), "observed guard transition")
        if t:
            b = row["staged"]
            check(b["length"] == 828+t and len(b["state"]) == 12, "tentative length")
            if useful:
                check(b == controls["rows"][str(t+1)], "accepted")
            elif t == 69:
                recovery = a["rows"]["70"]
                check(b["length"] == recovery["length"] and b["blocks"] != recovery["blocks"]
                      and all(x[k] != y[k] for x,y in zip(b["state"],recovery["state"],strict=True)
                              for k in ("rotary","kv","router","summary")), "rejected marker")
            else:
                check(t == 210 and a["choices"][-1] == 1 and "211" not in a["rows"], "stop")
        totals["accepted"] += int(useful)
        totals["singleton"] += row["singleton_forwards"]
        totals["physical"] += physical
        totals["visits"] += row["observed_positions"]
        totals["choices"] += len(a["choices"])
    print("Common retained SHA-256", digest(controls))
    print(totals)


if __name__ == "__main__":
    recount()
