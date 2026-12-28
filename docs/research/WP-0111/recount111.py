"""Offline reconstruction of the eleven-layer and six-pass study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from protocol111 import (SCHEDULE, GROUPS, SLOTS, STAGES, WIDTH, legal, index_rounds,
                         check, BANK, LAYERS, ORDER, CASES, FIRST, HISTORY, LIMIT,
                         counts as expected_calls, projection_check, bank_check, conforms)
import witnesses110, clocks111, observe111
import re
from collections import Counter
import fixtures, emission110, probes110, stores110
import protocol109
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import reference
from judgment import judge, counts

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0111"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["source"] == "7d6a770aa8ea76e2b85cf52a6cd6bc603eac2515" and r["slots"] == len(SCHEDULE) == 118
          and r["groups"] == GROUPS == {"S":list(range(118))} and r["until"]-r["from"] <= 4200
          and r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted" and
          r["review"]=="adc80fcde89d700100e2909daf92836ea953d22a" and Path(review["report"]).name.startswith("004_"),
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
    check(ret["release_commit"] == "2f554fc5f6b89f219a23e09015b3079edb850e66"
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
    check(len(valid)==SLOTS and not end["not_started"],"incomplete series")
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
        old=json.loads((HISTORY/f"routes-{c}.json").read_bytes())
        check(record["capture"]==observe111.verify(ledger,old,record["graph_calls"][0]),"native ledger")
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
    offline = json.loads((C.with_name("WP-0110")/"compiled.json").read_bytes())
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


def bank_memory(rec, widths):
    bank_check(rec,widths,True)
    for label in ("before","packed","ready","last","after"):
        v=rec[label]
        check(0<v["free"]<v["total"] and v["total"]==rec["before"]["total"]
              and all(type(j) is int for j in v.values()),"physical samples")
    check(0<rec["pack_ns"] and 0<rec["capture_ns"],"setup clocks")
    return rec


def audit(cases):
    capture=read("trial-9")["snapshot"]
    retire=read("trial-21")
    mem=bank_memory(retire["snapshot"],(1,2))
    check(retire["qualified"]==list(LAYERS) and capture=={k:v for k,v in mem.items()
          if k not in ("last","after")},"changed residence")
    originals=json.loads((HISTORY/"trial-6.json").read_bytes())["cases"]
    targets=witnesses110.targets()
    check(set(cases)==set(originals) and len(cases)==2086 and len(targets)==416,"oracle set")
    bad=list(fixtures.invalid())
    layers=[]
    for l in LAYERS:
        slot=9+l
        rec=read(f"trial-{slot}")
        check(rec["layer"]==l and rec["passed"] is True and rec["first"] is None
              and set(rec["cases"])==set(cases) and rec["rejected"]==bad and
              rec["recovery"]==dict.fromkeys(bad,[True]*6),"layer coverage")
        n=rows=checks=0
        for tag,ids in cases.items():
            entry=rec["cases"][tag]
            ref=entry["reference"]
            check(re.fullmatch("[0-9a-f]{64}",ref) and
                  (l>1 or ref==originals[tag]["reference"]),"reference digest")
            modes=["joint"]+(["split"] if len(ids)==2 else [])
            check(set(entry)=={"reference",*modes},"joint and split coverage")
            for mode in modes:
                got,wrong=entry[mode]
                check(got==ref and wrong==[0]*7 and all(type(j) is int for j in wrong),
                      "projection or combination mismatch")
                n+=1
                rows+=len(ids)
                checks+=len(ids)*sum(WIDTH)
        check((n,rows,checks)==(3499,6325,200780800),"seven-stage denominator")
        expected={}
        if l==1:
            for (tag,stage),v in targets.items():
                r,s,j=v["coordinate"]
                check(cases[tag][r][s]==v["expert"],"old witness route")
                expected[tag,stage]=dict(case=tag,stage=stage,arm="all",coordinate=[r,s,j],
                        native=v["actual"][0],candidate=v["actual"][0],
                        previous_grid=v["actual"][1],expert=v["expert"])
        check(len(rec["witnesses"])==len(expected) and
              {(v["case"],v["stage"]):v for v in rec["witnesses"]}==expected,"regressions")
        layers.append(dict(layer=l,comparisons=n,rows=rows,words=checks,wrong=0,rejections=len(bad),
                           recovered=len(bad),witnesses=len(expected),peak=rec["peak"]))
    return dict(layers=layers,memory=mem,comparisons=sum(i["comparisons"] for i in layers),
                words=sum(i["words"] for i in layers),rejected=sum(i["rejections"] for i in layers),
                natural_rows=3469*11,forced_rows=30*11,split_rows=2826*11)


def document(d,arm):
    stock=HERE.parent/"WP-0086/evidence"
    first=FIRST+d*16
    last=first+15
    sealed=read(f"trial-{last}")
    doc=sealed["document"]
    check(doc["arm"]==arm and read(f"start-{first}")["mono"]<=doc["start_ns"]<
          doc["end_ns"]<=read(f"valid-{last}")["mono"],"document interval")
    raw=(E/f"document-{d}.json").read_bytes()
    check(raw==(stock/"document-0.json").read_bytes() and
          sha256(raw).hexdigest()==doc["joined"]==clocks111.JOIN_HASH,"stock join")
    pages=[]
    digests=[]
    setup_peak=sealed["setup_peak"]
    peak=setup_peak
    peak_live=0
    ns=visits=expert_calls=0
    pools=side=None
    for j,case in enumerate(CASES):
        i=first+j
        record=read(f"trial-{i}")
        row=record["window"]
        start=read(f"start-{i}")["mono"]
        stop=read(f"valid-{i}")["mono"]
        check(record["arm"]==arm and record["doc"]==d and row==doc["windows"][j]
              and start<=row["start_ns"]<row["end_ns"]<=stop and row["case"]==case
              and record["setup_peak"]==setup_peak and 0<setup_peak<=LIMIT
              and record["binding"]==(["A","A"] if arm=="stock" else ["B","B"])
              and ("document" in record)==(j==15)
              and ("banks" in record)==(arm=="all" and j==15),"window evidence")
        ns+=row["end_ns"]-row["start_ns"]
        projection=record["projection"]
        projection_check(projection,arm,j)
        if arm!="stock":
            visits+=projection["visits"]
            for a,b in projection["capture"]+([projection["disposal"]] if j==15 else []):
                check(row["start_ns"]<=a<b<=row["end_ns"],"router clocks")
            if not j:
                pools,side=projection["pools"],projection["side"]
            check(projection["pools"]==pools and projection["side"]==side and
                  len(set(pools))==12,"router continuity")
        check(record["experts"]==(expected_calls(j+1) if arm=="all" else None),"expert counts")
        if arm=="all":
            expert_calls+=11*row["tokens"]
        mem=record["memory"]
        check(0<mem["cuda_max_allocated_bytes"]<=mem["cuda_max_reserved_bytes"]
              <=record["peak"]<=LIMIT,"document memory")
        peak=max(peak,record["peak"])
        peak_live=max(peak_live,mem["cuda_max_allocated_bytes"])
        payload=(E/f"output-{d}-{j}.json").read_bytes()
        out=json.loads(payload)
        digest=sha256(payload).hexdigest()
        check(payload==(stock/f"output-{j+1}.json").read_bytes() and digest==row["output"]
              and out["case"]==case and out["count"]==len(out["token_ids"])==row["tokens"]
              and out["native_match"] and out["stop"]=="stop" and out["pages"]==out["expected"]==3
              and out["raw_sha256"]==sha256(out["raw"].encode()).hexdigest(),"stock window")
        pages.extend(out["parsed"])
        digests.append(digest)
    check(json.loads(raw)==dict(pages=pages,outputs=digests)
          and [p["source_page"] for p in pages]==list(range(1,49)),"page order")
    bank=bank_memory(sealed["banks"],(1,)) if arm=="all" else None
    if bank:
        check(bank["pack_ns"]+bank["capture_ns"]<=doc["windows"][0]["start_ns"]-doc["start_ns"],
              "included setup")
    total=doc["end_ns"]-doc["start_ns"]
    summary=dict(arm=arm,doc=d,tokens=sum(row["tokens"] for row in doc["windows"]),
                 peak_reserved=peak,window_peak_allocated=peak_live,setup_peak=setup_peak,banks=bank,
                 router_calls=visits,expert_calls=expert_calls,elapsed_ns=total,window_ns=ns,
                 outside_windows_ns=total-ns)
    return doc,summary


def collect():
    custody()
    routes,cases,_=measure_routes()
    diag=diagnostics()
    check(all(v["passed"] is True for v in diag.values()),"diagnostics")
    report=audit(cases)
    docs,passes=zip(*(document(d,arm) for d,arm in enumerate(ORDER)),strict=True)
    clocks=clocks111.verify(list(docs))
    check(sum(d["tokens"] for d in passes)==36630 and sum(d["expert_calls"] for d in passes)==134310
          and sum(d["router_calls"] for d in passes)==293040,"decode population")
    score=json.loads((HERE.parent/"WP-0086/evidence/first-stock.json").read_bytes())
    check(score["exact_pages"]==48 and score["words"]==2423 and score["edits"]==0,"archived score")
    ret=read("return")
    return dict(routes=routes,diagnostics=diag,qualification=report,passes=list(passes),clocks=clocks,
                matched_windows=96,matched_documents=6,exact_pages=score["exact_pages"],
                archived_words=score["words"],joined=clocks111.JOIN_HASH,worker_peak_mib=ret["peak_owned_mib"],
                elapsed_ns=read("terminal")["mono"]-read("opening")["mono"])


if __name__=="__main__":
    print(json.dumps(collect(),sort_keys=True,indent=2))
