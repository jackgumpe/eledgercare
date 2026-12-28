"""Offline reconstruction of the two-window study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from statistics import median
from protocol110 import (conforms, interaction, SCHEDULE, GROUPS, SLOTS, ARMS, STAGES, WIDTH, BLOCKS,
                         REPEATS, legal, screen, index_rounds, check, order, BANK, MATRIX, ALLOCATION_ORDER,
                         sequences, stages, timing_order)
import itertools
import witnesses110
from collections import Counter
import fixtures, emission110, probes110, stores110
import protocol109
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import reference
from judgment import judge, counts

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0110"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["source"] == "782eeec0b9ea847eacdc53235e74d0dd04340855" and r["slots"] == len(SCHEDULE) == 12
          and r["groups"] == GROUPS == {"S":list(range(12))} and r["until"]-r["from"] <= 4200
          and r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted" and
          r["review"]=="252748a29cafc49fc3f289f7188f235727a08f2d" and Path(review["report"]).name.startswith("007_"),
          "binding")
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
    check(ret["release_commit"] == "70d77e2da19771561cfd2f1f2f5354cb7155e93b"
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
        check((E/f"routes-{c}.json").read_bytes()==(HERE.parent/f"WP-0105/evidence/routes-{c}.json").read_bytes(),"original ledger")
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




def diagnostics():
    offline = json.loads((C/"compiled.json").read_bytes())
    emission = read("trial-6")["result"]
    arms = emission["arms"]
    check(offline["sha256"]=="0839608fd4d9756136fe20d89e828ed570428ffcfd1b929b1e9563faf61e48eb" and offline["cubin"]=="c5e44673caa8ea3c6fb4ddf7701ab1569312637659acef3db286f58a8462dc8a"
          and emission110.verified(offline), "reviewed PTX")
    upstream = emission["upstream"]
    fixed = json.loads((C.with_name("WP-0109")/"compiled.json").read_bytes())
    check(fixed["sha256"]=="aecd461f1eef189cca8c9bca98bbf63e8fe824d6eee7ba15d350020f4f5a164a"
          and fixed["cubin"]=="222297080a11c2f26ae89c9caade9b5fce6d589ce680ba99d917adda67592598"
          and fixed==json.loads((C.with_name("WP-0108")/"compiled.json").read_bytes()),
          "upstream binary")
    check(upstream["passed"] is protocol109.conforms(fixed,upstream["arms"]), "upstream specialization")
    check(emission["passed"] is (conforms(offline,arms) and upstream["passed"]), "live specialization")

    def sample(launches, frozen, columns):
        check([a["rows"] for a in launches]==[1,2] and all(type(a["wrong"]) is int
              and 0<=a["wrong"]<=a["rows"]*6*columns and len(a["observed"])==a["rows"]
              for a in launches), "hand example")
        return dict(offline=frozen["sha256"], live=[a["compiled"]["sha256"] for a in launches],
                    cubins=[a["compiled"]["cubin"] for a in launches],
                    checked=sum(a["rows"]*6*columns for a in launches),
                    bad=sum(a["wrong"] for a in launches))

    code = dict(passed=emission["passed"], **sample(arms,offline,1280),
                upstream=sample(upstream["arms"],fixed,896))
    probes = probes110.verify(read("trial-7")["result"])
    panel = probes110.precheck()
    check(panel["fresh"]==4096 and panel["old_triples"]==2748 and panel["old_panel"]==5
          and panel["triples_sha256"]=="72e5de8f3341f51082cf6f78e5e0cf92010195c33a956a34dc4bef3786aa3848",
          "probe denominator")
    stores = stores110.verify(read("trial-8")["result"])
    check(stores["guards"]==0 and stores["launches"]==38534 and stores["checks"]==395 and
          stores["words"]==471444480 and stores["guard_words"]==2466176, "store safety")
    return dict(emitted=code, probes=probes, stores=stores)


def resources():
    r = read("trial-9")
    order = ALLOCATION_ORDER
    fail = set()
    summary = {}
    check(set(r["runs"])==set(order) and set(r["oracle"])=={"1","2"},"memory coverage")
    for name,first in zip(order,r["warm"],strict=True):
        row = r["runs"][name]
        for rec in (first,row):
            check(rec["bank_bytes"]==(0 if name=="direct" else BANK)
                  and all(rec[f]>0 for f in ("source_ns","capture_ns","drop_ns")),"resource identity")
            if rec["payload"]!=r["oracle"]:
                fail.add(name)
            for key in ("start","after_source","live","end"):
                u = rec[key]
                check(0<u["allocated"]<=u["peak_allocated"]<=u["peak_reserved"]<=12*2**30
                      and u["allocated"]<=u["reserved"]<=u["peak_reserved"],"allocator samples")
        base = row["start"]["allocated"]
        summary[name] = dict(base=base,reserved_base=row["start"]["reserved"],
                             reserved_end=row["end"]["reserved"]-row["start"]["reserved"],
                             source=row["after_source"]["allocated"]-base,
                             extra_peak=row["live"]["peak_allocated"]-base,
                             reserved_peak=row["live"]["peak_reserved"]-row["start"]["reserved"],
                             end=row["end"]["allocated"]-base,source_ns=row["source_ns"],
                             capture_ns=row["capture_ns"],drop_ns=row["drop_ns"])
    return summary,fail


def audit(cases,failed):
    data = read("trial-10")
    original = json.loads((HERE.parent/"WP-0105/evidence/trial-6.json").read_bytes())["cases"]
    earlier = json.loads((HERE.parent/"WP-0107/evidence/trial-10.json").read_bytes())
    check(earlier["cross_fields"][2]=="D00:D10" and set(earlier["cases"])==set(cases),"crossed control")
    checks = data["cases"]
    check(set(checks)==set(original)==set(cases),"audit coverage")
    forced = [k for k in cases if k.startswith("forced-")]
    check(data["rejected"]==[[arm,key] for arm in ARMS for key in fixtures.invalid()],"rejections")
    markers = data["markers"]
    for arm in ARMS:
        for group,targets in ((markers[arm],forced),(data["recovery"][arm],fixtures.invalid())):
            check(set(group)==set(targets),"test coverage")
            for values in group.values():
                check(len(values)==6 and all(type(v)==bool for v in values),"tag format")
                if not all(values):
                    failed.add(arm)
    for arm in ("packed","direct"):
        copy = data["copies"][arm]
        check(set(copy)==set(forced),"poison coverage")
        for values in copy.values():
            check(len(values)==3 and all(type(v)==int and v>=0 for v in values),"word comparison")
            if any(values):
                failed.add(arm)
    events = data["witnesses"]
    covered = witnesses110.verify(events)
    check(data["covered"]==covered and len(events)==832, "witness count")
    mismatched = set()
    for event in events:
        key,stage,arm = (event[k] for k in ("case","stage","arm"))
        r,s,j = event["coordinate"]
        check(cases[key][r][s]==event["expert"], "witness route")
        if event["native"] != event["candidate"]:
            check(checks[key]["variants"][arm][1][STAGES.index(stage)]>0,"witness consistency")
            mismatched.add(arm)
    check(covered["passed"] is (not mismatched),"witness disposition")
    failed.update(mismatched)
    variants = {v:Counter() for v in stages(ARMS,2)}
    totals = {name:Counter() for name in ("forced","w09","w02","natural")}
    for key,rows in cases.items():
        n = len(rows)
        label = key.split("-")[0]
        cur = checks[key]
        gold = original[key]
        check(cur["reference"]==gold["reference"] and n==gold["rows"],"native reference")
        check(set(cur["variants"])==set(stages(ARMS,n)),"missing replay")
        for variant,(digest,mismatches) in cur["variants"].items():
            check(len(mismatches)==7 and all(type(x)==int and 0<=x<=v*n
                  for x,v in zip(mismatches,WIDTH)) and len(digest)==64
                  and (digest==cur["reference"])==(sum(mismatches)==0),"stage comparison")
            if any(mismatches):
                failed.add(variant.removesuffix("-split"))
            tally = variants[variant]
            tally.update(rounds=1, rows=n, bad_rounds=int(any(mismatches)), words=n*sum(WIDTH))
            for name,bad in zip(STAGES,mismatches,strict=True):
                tally[name+"_bad"] += bad
        for name in ([label] if label=="forced" else [label,"natural"]):
            totals[name].update(rounds=1,rows=n,pairs=int(n==2))
            for stage in MATRIX:
                index = STAGES.index(stage)
                old = (earlier["cases"][key]["cross"][2] if stage=="down"
                       else gold["variants"]["grid"][1][index])
                arm = "down" if stage=="down" else "both"
                few = cur["variants"][arm][1][index]
                full = cur["variants"]["all"][1][index]
                totals[name].update({stage+"_words":WIDTH[index]*n, "old_"+stage+"_bad":old,
                                     "old_"+stage+"_bad_rounds":int(old>0),
                                     arm+"_"+stage+"_bad":few, "all_"+stage+"_bad":full})
    survivors = [arm for arm in ARMS if arm not in failed]
    check(set(data["first"])==failed and data["eligible"]==survivors,"eligibility")
    return dict(eligible=survivors,first=data["first"],totals=totals,variants=variants,
                regressions=covered)


def timing(cases,eligible):
    clock = read("trial-11")
    check(clock["arms"]==eligible,"timing arms")
    if eligible!=list(ARMS):
        check(clock["blocks"]=={} and clock["reason"]=="no valid comparison","timing withheld")
        return {}
    previous = json.loads((HERE.parent/"WP-0107/evidence/trial-11.json").read_bytes())["blocks"]
    matrix = sequences({k:len(v) for k,v in cases.items()})
    check(set(clock["blocks"])==set(matrix),"timing labels")
    out = {}
    for label,tags in matrix.items():
        panel = clock["blocks"][label]
        n = len(cases[tags[0]])
        check(panel["tags"]==tags and len(panel["times"])==BLOCKS and panel["sha256"]==previous[label]["sha256"],
              "timing population")
        levels = {name:[] for name in stages(eligible,n)}
        for i,row in enumerate(panel["times"]):
            check([k for k,x in row]==timing_order(eligible,n,i),"timing order")
            for name,ns in row:
                check(type(ns)==int and ns>0,"timing units")
                levels[name].append(ns)
        tests = list(itertools.combinations(eligible,2))
        if n==2:
            tests.extend((a+"-split",a) for a in eligible)
        stat = {}
        for control,candidate in tests:
            t = levels[control]
            u = levels[candidate]
            d = screen(t,u)
            stat[candidate+"_vs_"+control] = dict(d,ratio=round(median(t)/median(u),5))
        us = {name:round(median(v)/(len(tags)*1000),3) for name,v in levels.items()}
        out[label] = dict(rounds=len(tags),median_us=us,decisions=stat,
                          interaction=interaction({name:levels[name] for name in ARMS}))
    return out


def collect():
    custody()
    _,cases,_ = measure_routes()
    diagnostics_report = diagnostics()
    mem, failed = resources()
    if not all(entry["passed"] for entry in diagnostics_report.values()):
        failed.update(("both","down","all"))
    status = audit(cases,failed)
    return dict(diagnostics=diagnostics_report, memory=mem, audit=status,
                timings=timing(cases,status["eligible"]))


if __name__=="__main__":
    print(json.dumps(collect(),indent=2,sort_keys=True))
