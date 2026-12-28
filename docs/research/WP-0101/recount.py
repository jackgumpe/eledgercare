"""Offline reconstruction of the two-window study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from statistics import median
from design import SCHEDULE, SAMPLE, INPUT, PAIRS, reference, check
from judgment import judge, counts, status

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0101"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted", "binding")
    check(sha256((HERE.parents[2]/review["report"]).read_bytes()).hexdigest()
          == review["return_sha256"], "review receipt")
    opened, end, ret = read("opening"), read("terminal"), read("return")
    check(opened["release_sha256"] == sha256((C/"release.json").read_bytes()).hexdigest()
          and r["from"] <= opened["utc"] <= end["utc"] < r["until"]
          and 0 <= end["mono"] - opened["mono"] <= 2400*10**9, "lease interval")
    check(ret["service_inactive"] and ret["supervisor_and_worker_absent"] and
          ret["file_lock_reacquired_and_returned"] and ret["status"] == end["status"] and
          ret["compute_jobs_at_recheck"] == end["gpu"]["compute"] == opened["gpu"]["compute"] == 0,
          "retirement")
    host = read("platform-S")
    check(host["device_uuid"] == r["gpu"]["uuid_sha256"] and host["device_name"] == r["gpu"]["name"]
          and host["device_count"] == 1 and host["bf16"] and host["os"] == "Linux"
          and host["torch"] == "2.13.0+cu130" and host["python"] == "3.12.10", "platform")
    check(ret["release_commit"] == "4d50c0aa297fad2a166cb6bc2f6f1d1023ae2f07"
          and ret["log_size"] <= 16*2**20 and opened["gpu"]["free_mib"] >= 10240
          and opened["disk"]["free"] >= 10*2**30+128*2**20
          and sha256((C/"rasters.json").read_bytes()).hexdigest() == r["rasters"], "admission")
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
    old = HERE.parent/"WP-0098/evidence"
    check((E/"warm-output.json").read_bytes() == (old/"output-0.json").read_bytes()
          and sha256((E/"warm-output.json").read_bytes()).hexdigest() ==
          r["warm_sha256"] == warmup["sha256"], "warm-up")
    for kind in ("fixtures","cutoff"):
        check(warmup[kind] == json.loads((old/(kind+"-S.json")).read_bytes()), kind)
    last = warmup["mono"]
    valid = end["valid"]
    check(end["released"] and end["status"]=="complete" and not (E/"failure.json").exists()
          and end["attempted"] == ret["attempted"] == valid == ret["valid"] == list(range(len(valid))) and
          end["not_started"] == ret["not_started"] == list(range(len(valid),len(SCHEDULE))), "slots")
    for kind in ("valid", "start", "trial"):
        check({p.name for p in E.glob(kind+"-*.json")} == {f"{kind}-{i}.json" for i in valid}, kind)
    for i in valid:
        start, receipt = read(f"start-{i}"), read(f"valid-{i}")
        check(start["slot"] == i and last <= start["mono"] < receipt["mono"] <= start["mono"]+420*10**9,
              "sequence")
        last = receipt["mono"]
    check(last <= verified["mono"] <= exit_row["mono"] <= end["mono"], "final checks")


def reconstruct(ids, k):
    # Scan from the longest to the shortest key, then from latest to earliest
    # absolute endpoint. This uses neither live string lookup nor the CPU oracle.
    rows, events, positions = [], [], []
    t = 1
    while t <= len(ids):
        end, draft, size = None, None, 0
        if k:
            for length in range(8,1,-1):
                for e in range(t-k, max(0,t-1024)+length-1, -1):
                    if ids[e-length:e] == ids[t-length:t]:
                        end,draft,size = e,ids[e],length
                        break
                if draft is not None:
                    break
        rows.append([t,size,end,draft])
        event = ("single" if draft is None else "first-stop" if t==len(ids) else
                 "hit" if draft==ids[t] else "miss")
        events.append(event)
        for i in range(12):
            positions.append([i,826+t])
            if draft is not None:
                positions.append([i,827+t])
        t += 1+int(event=="hit")
    check(t==len(ids)+1,"termination")
    return rows,events,digest(positions)


def characterize(record):
    """Descriptive only, on the actual one-follower path. No alternative policy is scored."""
    from itertools import groupby
    from collections import Counter
    rows, outcomes = record["rounds"], record["verdicts"]
    seq = list(zip(rows,outcomes,strict=True))
    def earlier(t, end):
        # A marker labels the beginning of the new page, including the marker itself.
        return end is not None and 128827 in record["retained"]["streamed"][end+1:t]

    lengths = {}
    for key in range(2,9):
        block = [v for (_,length,_,_),v in seq if length==key]
        lengths[str(key)] = [block.count("hit"),len(block)]
    return dict(
        by_length_hit_attempt=lengths,
        longest_hit_chain=max((len(list(g)) for v,g in groupby(outcomes) if v=="hit"),default=0),
        longest_rejection_chain=max((len(list(g)) for v,g in groupby(outcomes) if v=="miss"),default=0),
        immediately_after_miss=dict(Counter(b for a,b in zip(outcomes,outcomes[1:]) if a=="miss")),
        after_1024=dict(Counter(v for (t,_,_,_),v in seq if t>1024)),
        prior_page_source=dict(Counter(v for (t,_,end,_),v in seq if earlier(t,end))),
        same_page_source=dict(Counter(v for (t,_,end,_),v in seq if end is not None and not earlier(t,end))),
        final=rows[-1],
        staged_samples=len(record["staged"]),
        accepted_samples=sum(str(t+1) in record["staged"] and v=="hit" for (t,_,_,_),v in seq))


def summarize():
    custody()
    result = read("decision")
    valid = read("terminal")["valid"]
    check(result["completed"]==len(valid)>0, "issued slots")
    baselines, proof, audit, pairs = {}, {}, [], {}
    descriptive = {}
    for i in valid:
        case,k,pair = SCHEDULE[i]
        record,receipt = read(f"trial-{i}"),read(f"valid-{i}")
        check(receipt["slot"]==i and receipt["sha256"]==sha256((E/f"trial-{i}.json").read_bytes()).hexdigest()
              and 0 < record["peak"] <= 12*2**30 and
              read(f"start-{i}")["mono"] <= record["opened"] < record["closed"] <= receipt["mono"],"record")
        ref = reference(case)
        issue = judge(i,record,baselines.get(case),ref)
        check(receipt["difference"]==issue and (not issue or i==valid[-1]), "first objection")
        if issue:
            break
        kept = record["retained"]
        stats = counts(record)
        if (case,k) not in proof:
            proof[case,k] = reconstruct(ref["token_ids"],k)
        check((record["rounds"],record["verdicts"],record["positions_sha256"]) == proof[case,k],
              "independent reconstruction")
        n = ref["count"]
        check(stats["decisions"]==n and stats["rounds"]==n-stats["hits"]
              and stats["physical"]==n+stats["misses"] and
              stats["physical"]*12==record["observed_positions"],"partition")
        if pair:
            check(case in baselines and len(audit)==8, "timing order")
            pairs.setdefault(pair, {})[k] = dict(slot=i, ns=record["closed"]-record["opened"])
        else:
            check(kept == baselines.setdefault(case,kept), "retained bytes")
            for t in SAMPLE[case]:
                row = kept["rows"][str(t)]
                pg = ref["token_ids"][:t].count(128827)
                span = {1:(0,9),2:(8,18),3:(17,26)}[pg]
                check(row["blocks"]==list(range(*span)) and len(row["state"])==12
                      and all(r["builds"]==1+len(range(832,827+t,32)) for r in row["state"]), "state")
            if k==1:
                descriptive[case] = characterize(record)
            audit.append(dict(slot=i,case=case,k=k,retained=digest(kept),rounds_digest=digest(record["rounds"]),
                              stats=stats, choices=n+1, samples=len(kept["rows"]),peak=record["peak"]))
    check(result==dict(status=status(valid[-1],issue),difference=issue,completed=len(valid)), "decision")
    if issue:
        return dict(decision=result,passed_audits=audit,performance=None)
    check(len(valid)==len(SCHEDULE) and len(pairs)==len(PAIRS), "complete comparison")
    for case in INPUT:
        ids = reference(case)["token_ids"]
        check(not any(a==b for a,b in zip(ids,ids[1:])) and proof[case,1]==proof[case,2],
              "observed policy tie")
    timing = {}
    for case in INPUT:
        rows = []
        for i,(name,order) in enumerate(PAIRS,1):
            if case!=name:
                continue
            a,b=pairs[i][0],pairs[i][1]
            check((a["slot"]<b["slot"])==(order=="01"),"pair order")
            rows.append(dict(pair=i,order=order,serial=a,predictive=b,change_pct=100*(b["ns"]/a["ns"]-1)))
        timing[case]=dict(pairs=rows,median_pct=median(r["change_pct"] for r in rows),
                          serial_ns=sum(r["serial"]["ns"] for r in rows),
                          predictive_ns=sum(r["predictive"]["ns"] for r in rows),
                          faster=sum(r["change_pct"]<0 for r in rows))
    screen = all(timing[c]["faster"]==len(timing[c]["pairs"]) for c in timing)
    return dict(decision=result,passed_audits=audit,performance=timing,all_faster=screen,
                descriptive=descriptive)


if __name__ == "__main__":
    print(json.dumps(summarize(),indent=2))
