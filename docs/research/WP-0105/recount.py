"""Offline reconstruction of the two-window study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from statistics import median
from protocol105 import (SCHEDULE, GROUPS, SLOTS, ARMS, STAGES, WIDTH, BLOCKS,
                         REPEATS, legal, screen, index_rounds, check, order)
import fixtures
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import reference
from judgment import judge, counts

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0105"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["source"] == "c9e0a9f56840d1c48da2a7089395061e192d796b" and r["slots"] == len(SCHEDULE) == 8
          and r["groups"] == GROUPS == {"S":list(range(8))} and r["until"]-r["from"] <= 4200
          and r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted", "binding")
    check(sha256((HERE.parents[2]/review["report"]).read_bytes()).hexdigest()
          == review["return_sha256"], "review receipt")
    opened, end, ret = read("opening"), read("terminal"), read("return")
    check(opened["release_sha256"] == sha256((C/"release.json").read_bytes()).hexdigest()
          and r["from"] <= opened["utc"] <= end["utc"] < r["until"]
          and 0 <= end["mono"] - opened["mono"] <= 3600*10**9, "lease interval")
    check(ret["service_inactive"] and ret["supervisor_and_worker_absent"] and
          ret["file_lock_reacquired_and_returned"] and ret["status"] == end["status"] and
          ret["compute_jobs_at_recheck"] == end["gpu"]["compute"] == opened["gpu"]["compute"] == 0,
          "retirement")
    host = read("platform-S")
    check(host["device_uuid"] == r["gpu"]["uuid_sha256"] and host["device_name"] == r["gpu"]["name"]
          and host["device_count"] == 1 and host["bf16"] and host["os"] == "Linux"
          and host["torch"] == "2.13.0+cu130" and host["python"] == "3.12.10", "platform")
    check(ret["release_commit"] == "674b8f1f1b587fd39f4e78b793106db29f665cd3"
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
    check(last <= verified["mono"] <= exit_row["mono"] <= end["mono"] and
          end["mono"]-read(f"start-{valid[-1]}")["mono"] <= 420*10**9, "final checks")


def measure_routes():
    base, schedule, summary = {}, {}, {}
    labels = []
    check(read("decision")==dict(completed=SLOTS,status="pass",difference=None),"completion")
    for i,(c,arm,prev) in enumerate(SCHEDULE):
        record = read(f"trial-{i}")
        valid = read(f"valid-{i}")
        check(valid["sha256"]==sha256((E/f"trial-{i}.json").read_bytes()).hexdigest()
              and valid["slot"]==i and not valid["difference"] and
              0<record["peak"]<=12*2**30,"trial record")
        if prev is None:
            check(record["design"]==SCHEDULE[i],"shadow binding")
            continue
        prior = json.loads((HERE.parent/f"WP-0103/evidence/trial-{prev}.json").read_bytes())
        check(not judge(prev,record,base.get(c),reference(c)) and all(record[k]==prior[k]
              for k in ("rounds","verdicts","retained","staged","positions_sha256")), "reference")
        if prev in (0,4):
            base[c]=record["retained"]
        if arm!="P":
            continue
        ledger = read("routes-"+c)
        check(sha256((E/f"routes-{c}.json").read_bytes()).hexdigest()==record["ledger"]
              and ledger["prompts"]==[1]*12 and len(ledger["ids"])==11
              and all(len(ledger[k])==64 for k in ("x","y","weights")),"route evidence")
        stats = counts(record)
        hist = [0]*7
        by_layer = []
        verdicts = {}
        for layer,ids in enumerate(ledger["ids"],1):
            check(len(ids)==stats["physical"] and all(legal([row]) for row in ids),"ID bounds")
            layer_hist = [0]*7
            seen = set()
            for start,width,t,v in index_rounds(record):
                if layer==1:
                    tag = f"{c}-{t}"
                    schedule[tag] = ids[start:start+width]
                    if v in ("single","hit","miss") and v not in seen:
                        labels.append(tag)
                        seen.add(v)
                if width==2:
                    common = len(set(ids[start])&set(ids[start+1]))
                    hist[common] += 1
                    layer_hist[common] += 1
                    verdicts.setdefault(v,[0]*7)[common] += 1
            check(sum(layer_hist)==stats["attempts"],"pair count")
            by_layer.append(layer_hist)
        matched = sum(i*n for i,n in enumerate(hist))
        summary[c] = dict(stats, histogram=hist, mean=matched/sum(hist), common=matched,
                          all_pairs=sum(hist), per_layer=by_layer, by_verdict=verdicts)
    forced = {}
    selected=set()
    for name,rows in fixtures.cases().items():
        key="forced-"+name
        forced[key]=rows
        if len(rows)==2:
            k = len(set(rows[0])&set(rows[1]))
            if k in (0,2,6) and k not in selected:
                selected.add(k)
                labels.append(key)
    check(len(schedule)==2070 and sum(map(len,schedule.values()))==3469 and len(labels)==9,
          "ledger population")
    return summary, {**forced, **schedule}, labels


def audit(cases, labels):
    a = read("trial-6")
    records = a["cases"]
    check(a["bank_bytes"]==440401920 and a["pack_ns"]>0 and
          all(a["setup_ns"][name]>0 for name in ARMS),"setup")
    check(a["timing"]==labels and set(cases)==set(records),"populations")
    check(a["rejected"]==[[arm,key] for key in fixtures.invalid() for arm in ARMS],"rejections")
    tags = [key for key in cases if key.startswith("forced-")]
    totals,first = {}, {}
    for arm in ARMS:
        results = a["markers"][arm]
        check(set(tags)==set(results),"tagged population")
        for tag in tags:
            tests = results[tag]
            check(len(tests)==6 and all(type(x)==bool for x in tests),"tagged stages")
            if not all(tests):
                first.setdefault(arm,(tag,"marker "+STAGES[tests.index(False)]))
    for tag,rows in cases.items():
        n = len(rows)
        r = records[tag]
        population = "forced" if tag.startswith("forced-") else tag.split("-")[0]
        part = totals.setdefault(population,dict(cases=0,rows=0,pairs=0,stages={},failed_cases={},
                                                split_disagreements={},counts_bad=0))
        part["rows"]+=n
        part["cases"]+=1
        part["pairs"]+=int(n==2)
        check(r["rows"]==n and len(r["reference"])==len(r["routed"])==64,"record")
        paths = [arm+s for arm in ARMS for s in (["","-split"] if n==2 else [""])]
        check(set(r["variants"])==set(paths) and ("counts" in r)==(n==2),"path coverage")
        if n==2:
            checksum, bad = r["counts"]
            check((checksum==r["routed"])==(bad==0) and 0<=bad<=n*1280,"counts")
            if bad:
                first.setdefault("counts",(tag,"routed"))
                part["counts_bad"]+=bad
            for arm in ARMS:
                same = r["variants"][arm][0]==r["variants"][arm+"-split"][0]
                part["split_disagreements"].setdefault(arm,0)
                part["split_disagreements"][arm]+=int(not same)
        for name in paths:
            checksum, values = r["variants"][name]
            check(len(checksum)==64 and (checksum==r["reference"])==(not any(values))
                  and all(type(x)==int and 0<=x<=n*w for x,w in zip(values,WIDTH,strict=True)),
                  "stage tally")
            accum = part["stages"].setdefault(name,[0]*7)
            part["failed_cases"].setdefault(name,0)
            for i,v in enumerate(values):
                accum[i]+=v
            if any(values):
                part["failed_cases"][name]+=1
                first.setdefault(name,(tag,None))
    check(set(first)==set(a["first"]),"first mismatches")
    for key,(tag,stage) in first.items():
        example = a["first"][key]
        check(example["case"]==tag, "first case")
        if stage:
            check(example["stage"]==stage,"first stage")
        else:
            j = STAGES.index(example["stage"])
            check(records[tag]["variants"][key][1][j]>0 and 0<=example["row"]<len(cases[tag])
                  and 0<=example["offset"]<WIDTH[j] and example["expected"]!=example["actual"],"words")
    good = [arm for arm in ARMS if arm not in first and arm+"-split" not in first]
    check(a["eligible"]==good and a["counts_ok"]==("counts" not in first),"quarantine")
    return dict(totals=totals, eligible=good, counts_ok=a["counts_ok"], first=a["first"],
                passed_markers={k:sum(all(x) for x in v.values()) for k,v in a["markers"].items()},
                rejected=len(a["rejected"]), pack_ns=a["pack_ns"], setup_ns=a["setup_ns"])


def clocks(analysis, cases, labels):
    data = read("trial-7")
    check(data["repeats"]==REPEATS and set(data["blocks"])==set(labels),"timing matrix")
    result={}
    for tag in labels:
        rows = cases[tag]
        pair = len(rows)==2
        keys = ["native"]
        if pair and analysis["counts_ok"]:
            keys.append("counts")
        for name in analysis["eligible"]:
            if pair:
                keys.append(name+"-split")
            keys.append(name)
        runs = data["blocks"][tag]
        check(len(runs)==BLOCKS and all([k for k,v in row]==order(keys,i)
              for i,row in enumerate(runs)), "balanced blocks")
        times={k:[dict(row)[k] for row in runs] for k in keys}
        delta={k:screen(times["native"],times[k]) for k in keys[1:]}
        paired={k:screen(times[k+"-split"],times[k]) for k in analysis["eligible"] if pair}
        result[tag] = dict(common=len(set(rows[0])&set(rows[1])) if pair else None,
                           median_us={k:median(v)/REPEATS/1000 for k,v in times.items()},
                           vs_native=delta, vs_split=paired)
    return result


def main():
    custody()
    overlap,cases,labels=measure_routes()
    scores=audit(cases,labels)
    check(scores["counts_ok"],"withhold performance on failed counts control")
    times=clocks(scores,cases,labels)
    print(json.dumps(dict(overlap=overlap,stages=STAGES,audit=scores,timing=times),
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()
