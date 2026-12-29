"""Offline reconstruction of the eleven-layer and four-pass study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from protocol113 import (SCHEDULE, GROUPS, SLOTS, STAGES, WIDTH, legal, index_rounds,
                         check, BANK, LAYERS, ORDER, CASES, FIRST, HISTORY, LIMIT,
                         lengths, counts as expected_calls, projection_check, bank_check, conforms)
import raw113
import witnesses110, clocks113, observe111, quality113, register113
from audit import encode
import re
from collections import Counter
import fixtures, emission110, probes110, stores110
import protocol109
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import reference, SCHEDULE as CONTROL
from judgment import judge, counts

E = HERE / "raw-evidence"
C = HERE.parents[1] / "coordination/WP-0113"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody(primary=False):
    folder = C if primary else C/"raw"
    source, publication, seq, released = (
        ("08469ce70435d8185d9392b24b6f6125a8b80c0a", "04b9c792870782ec9782fc79070334e344df30e1", "004_",
         "1a148de73aa63c70b7c57af807bf0a298aace607") if primary else
        ("b91cf58f26e3e33a7b9fd36afdad36cbab9a88e3", "2f85bb24c7f90c931009bd57e491c600bc2b3caf", "007_",
         "f0354b27ed843ce26d94fe784a65de9d3183ac7c"))
    r = json.loads((folder/"release.json").read_bytes())
    review = json.loads((folder/"source-review.json").read_bytes())
    check(r["source"] == source and r["slots"] == len(SCHEDULE) == 278
          and r["groups"] == GROUPS == {"S":list(range(278))} and r["until"]-r["from"] <= 9600
          and r["schedule"] == SCHEDULE and review["publication"] == r["review"] and
          review["start_revision"] == r["source"] and review["disposition"] == "accepted" and
          r["review"]==publication and Path(review["report"]).name.startswith(seq),
          "binding")
    check(sha256((HERE.parents[2]/review["report"]).read_bytes()).hexdigest()
          == review["return_sha256"], "review receipt")
    check(review["metered_models"]==["claude-opus-5-6"] and review["effort_requested"]=="xhigh"
          and r["register"]==register113.identity() and review["status"]=="success"
          and review["worktree_clean"] and review["exit"]==0,"review or fixture")
    opened, end, ret = read("opening"), read("terminal"), read("return")
    check(opened["release_sha256"] == sha256((folder/"release.json").read_bytes()).hexdigest()
          and r["from"] <= opened["utc"] <= end["utc"] < r["until"]
          and 0 <= end["mono"] - opened["mono"] <= 9000*10**9, "lease interval")
    check(ret["service_inactive"] and ret["supervisor_and_worker_absent"] and
          ret["file_lock_reacquired_and_returned"] and ret["status"] == end["status"] and
          ret["compute_jobs_at_recheck"] == end["gpu"]["compute"] == opened["gpu"]["compute"] == 0,
          "retirement")
    host = read("platform-S")
    check(host["device_uuid"] == r["gpu"]["uuid_sha256"] and host["device_name"] == r["gpu"]["name"]
          and host["device_count"] == 1 and host["bf16"] and host["os"] == "Linux"
          and host["torch"] == "2.13.0+cu130" and host["python"] == "3.12.10", "platform")
    check(ret["release_commit"] == released
          and ret["log_size"] <= 16*2**20 and opened["gpu"]["free_mib"] >= 10240
          and opened["disk"]["free"] >= 10*2**30+256*2**20
          and sha256((C/"rasters.json").read_bytes()).hexdigest() == r["rasters"], "admission")
    rows = read("observations")
    check(len(rows) == ret["samples"] == end["observations"] and
          min(x["free"] for x in rows) == ret["min_free_disk_bytes"] >= 10*2**30
          and max(x["bytes"] for x in rows) == ret["peak_directory_sample_bytes"] <= 64*2**20
          and max(x["owned_mib"] for x in rows) == ret["peak_owned_mib"] > 0
          and all(x["compute"] in (0, 1) for x in rows), "resource samples")
    begin, loaded, verified = map(read, ["begin-S", "loaded-S", "verified-S"])
    if primary:
        check(not (E/"exit-S.json").exists() and ret["workers"] == [begin["pid"]]
              and end["returncode"] == 1, "failed worker")
    else:
        exit_row = read("exit-S")
        check(begin["pid"] == exit_row["pid"] and ret["workers"] == [begin["pid"]]
              and exit_row["returncode"] == end["returncode"] == 0, "successful worker")
    check(loaded["weights"] == verified["weights"] and loaded["modules"] == verified["modules"]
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
    attempted = end["attempted"]
    check(end["released"] and ret["attempted"] == attempted and valid == ret["valid"]
          and end["not_started"] == ret["not_started"] == list(range(len(attempted),SLOTS)), "slots")
    if primary:
        check(valid == list(range(44)) and attempted == list(range(45))
              and end["status"]=="worker failure S", "interrupted after w22")
    else:
        check(valid == attempted == list(range(SLOTS)) and end["status"]=="complete"
              and not (E/"failure.json").exists(), "incomplete series")
    for kind in ("valid", "start", "trial"):
        expected = attempted if kind=="start" else valid
        check({p.name for p in E.glob(kind+"-*.json")} == {f"{kind}-{i}.json" for i in expected}, kind)
    for i in valid:
        start, receipt = read(f"start-{i}"), read(f"valid-{i}")
        check(start["slot"] == receipt["slot"] == i and last <= start["mono"] < receipt["mono"] <= start["mono"]+420*10**9,
              "sequence")
        check(receipt["difference"] is None and read(f"trial-{i}")["design"] == (CONTROL[SCHEDULE[i][2]] if SCHEDULE[i][2] is not None else SCHEDULE[i])
              and sha256((E/f"trial-{i}.json").read_bytes()).hexdigest()==receipt["sha256"],"trial receipt")
        last = receipt["mono"]
    if primary:
        start, error = read("start-44"), read("failure")
        check(start["slot"]==44 and SCHEDULE[44]==["w23","stock",None]
              and error["kind"]=="RuntimeError" and error["reason"]=="malformed token"
              and last<=start["mono"]<verified["mono"]<=error["mono"]<=end["mono"]
              and end["mono"]-start["mono"]<=420*10**9,"failure interval")
    else:
        check(last <= verified["mono"] <= exit_row["mono"] <= end["mono"] and
              end["mono"]-read(f"start-{valid[-1]}")["mono"] <= 420*10**9, "final checks")


def measure_routes():
    base, schedule, summary = {}, {}, {}
    labels = []
    if E.name=="evidence":
        check(not (E/"decision.json").exists(),"incomplete decision")
        schedule_rows=SCHEDULE[:44]
    else:
        check(read("decision")==dict(completed=SLOTS,status="pass",difference=None),"completion")
        schedule_rows=SCHEDULE
    for i,(c,arm,prev) in enumerate(schedule_rows):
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


def document(d,arm,inputs,tokens):
    first=FIRST+d*64
    last=first+63
    sealed=read(f"trial-{last}")
    doc=sealed["document"]
    check(doc["arm"]==arm and read(f"start-{first}")["mono"]<=doc["start_ns"]<
          doc["end_ns"]<=read(f"valid-{last}")["mono"],"document interval")
    raw=(E/f"document-{d}.json").read_bytes()
    check(raw==(E/"document-0.json").read_bytes() and
          sha256(raw).hexdigest()==doc["joined"],"stock join")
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
              and ("document" in record)==(j==63)
              and ("banks" in record)==(arm=="all" and j==63),"window evidence")
        ns+=row["end_ns"]-row["start_ns"]
        projection=record["projection"]
        projection_check(projection,arm,j,tokens)
        if arm!="stock":
            visits+=projection["visits"]
            for a,b in projection["capture"]+([projection["disposal"]] if j==63 else []):
                check(row["start_ns"]<=a<b<=row["end_ns"],"router clocks")
            if not j:
                pools,side=projection["pools"],projection["side"]
            check(projection["pools"]==pools and projection["side"]==side and
                  len(set(pools))==12,"router continuity")
        check(record["experts"]==(expected_calls(j+1,tokens) if arm=="all" else None),"expert counts")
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
        check(payload==(E/f"output-0-{j}.json").read_bytes() and digest==row["output"] and payload==encode(out)
              and out["case"]==case and out["count"]==len(out["token_ids"])==row["tokens"]
              and out["native_match"] and out["stop"]=="stop" and out["pages"]==out["expected"]==3
              and out["raw_sha256"]==sha256(out["raw"].encode()).hexdigest(),"stock window")
        raw113.source.validate(out,case,inputs)
        pages.extend(out["parsed"])
        digests.append(digest)
    check(raw==encode(dict(pages=pages,outputs=digests))
          and [p["source_page"] for p in pages]==list(range(1,193)),"page order")
    bank=bank_memory(sealed["banks"],(1,)) if arm=="all" else None
    if bank:
        check(bank["pack_ns"]+bank["capture_ns"]<=doc["windows"][0]["start_ns"]-doc["start_ns"],
              "included setup")
    total=doc["end_ns"]-doc["start_ns"]
    summary=dict(arm=arm,doc=d,tokens=sum(row["tokens"] for row in doc["windows"]),
                 peak_reserved=peak,window_peak_allocated=peak_live,setup_peak=setup_peak,banks=bank,
                 router_calls=visits,expert_calls=expert_calls,elapsed_ns=total,window_ns=ns,
                 outside_windows_ns=total-ns)
    summary["observations"]=environmental(doc)
    return doc,summary


def environmental(doc):
    rows=[x for x in read("observations") if doc["start_ns"]<=x["mono"]<=doc["end_ns"]]
    temps=[row["context"]["temp_c"] for row in rows if row.get("context",{}).get("temp_c") is not None]
    m=[w["tokens"] for w in doc["windows"]]
    return dict(samples=len(rows),peak_mib=max(x["owned_mib"] for x in rows),
                temperatures=len(temps),min_c=min(temps,default=None),max_c=max(temps,default=None),
                lengths=m,quarters=[sum(m[j:j+16]) for j in range(0,64,16)],
                dense_tokens=sum(m[j-1] for j in (2,23,42,62)))


def interrupted():
    custody(primary=True)
    _,cases,_=measure_routes()
    diag=diagnostics()
    check(all(v["passed"] is True for v in diag.values()),"strict diagnostics")
    admission=audit(cases)
    inputs=register113.validate(json.loads((C/"rasters.json").read_bytes()))
    check({x.name for x in E.glob("output-*.json")}==
          {f"output-0-{j}.json" for j in range(22)} and not list(E.glob("document-*.json")),"primary records")
    tokens=0
    for j in range(22):
        idx=j+FIRST
        trial=read(f"trial-{idx}")
        row=trial["window"]
        body=(E/f"output-0-{j}.json").read_bytes()
        output=json.loads(body)
        check(trial["arm"]=="stock" and trial["doc"]==0 and trial["binding"]==["A","A"]
              and trial["projection"] is trial["experts"] is None and row["case"]==CASES[j]
              and row["tokens"]==output["count"] and sha256(body).hexdigest()==row["output"]
              and read(f"start-{idx}")["mono"]<=row["start_ns"]<row["end_ns"]<=read(f"valid-{idx}")["mono"]
              and body==encode(output),"primary output")
        register113.reader.validate(output,CASES[j],inputs)
        tokens+=output["count"]
    printed=(HERE/"interruption.txt").read_text()
    slices=raw113.slices(printed,inputs["w23"])
    fail=[]
    for p,r in zip(slices,inputs["w23"],strict=True):
        try:
            register113.reader.visible_page(p["raw"],r["points"])
        except RuntimeError as e:
            fail.append(dict(page=p["source_page"],reason=str(e)))
    check(fail==[dict(page=67,reason="malformed token")] and tokens==7437 and
          printed.count("<FORK>Order 432 ")==2 and "[56,, 475, 616, 507]<FORK>Order 433" in printed,
          "preserve interruption")
    return dict(arm="stock",complete_passes=0,pages=66,windows=22,tokens=tokens,failed_window=23,
                printed_failures=fail,printed_sha256=sha256(printed.encode()).hexdigest(),
                qualified_words=admission["words"],peak_owned_mib=read("return")["peak_owned_mib"],
                elapsed_ns=read("terminal")["mono"]-read("opening")["mono"])


def collect():
    global E
    E=HERE/"evidence"
    primary=interrupted()
    E=HERE/"raw-evidence"
    custody()
    routes,cases,_=measure_routes()
    diag=diagnostics()
    check(all(v["passed"] is True for v in diag.values()),"diagnostics")
    report=audit(cases)
    inputs=register113.validate(json.loads((C/"rasters.json").read_bytes()))
    tokens=lengths(read("trial-85")["document"])
    docs,passes=zip(*(document(d,arm,inputs,tokens) for d,arm in enumerate(ORDER)),strict=True)
    clocks=clocks113.verify(list(docs))
    total=sum(tokens.values())
    check(all(d["tokens"]==total and d["expert_calls"]==(11*total if d["arm"]=="all" else 0)
              and d["router_calls"]==(12*total if d["arm"]=="all" else 0)
              and d["outside_windows_ns"]>=0 for d in passes),"decode population")
    check({x.name for x in E.glob("output-*.json")}==
          {f"output-{d}-{j}.json" for d in range(4) for j in range(64)}
          and {x.name for x in E.glob("document-*.json")}==
          {f"document-{d}.json" for d in range(4)},"unexpected record count")
    decoded,rejected=raw113.strict_doc(read("document-0"),inputs)
    score=quality113.accuracy(decoded,json.loads(register113.TRUTH.read_bytes()))
    check(score["expected_ids"]==444 and score["page_count"]==192,"population")
    ret=read("return")
    primary["matching_windows_except_parse"]=[j+1 for j in range(22) if
        {k:v for k,v in read(f"output-0-{j}").items() if k!="parsed"} ==
        {k:v for k,v in json.loads((HERE/f"evidence/output-0-{j}.json").read_bytes()).items() if k!="parsed"}]
    primary["printed_match_excluding_final_newlines"]=(
        (HERE/"interruption.txt").read_text().rstrip("\r\n")==read("output-0-22")["raw"].rstrip("\r\n"))
    return dict(primary=primary,routes=routes,diagnostics=diag,qualification=report,passes=list(passes),clocks=clocks,
                matched_windows=192,reference_windows=64,matched_documents=3,reference_documents=1,
                quality=score,rejected=rejected,joined=docs[0]["joined"],worker_peak_mib=ret["peak_owned_mib"],
                elapsed_ns=read("terminal")["mono"]-read("opening")["mono"])


if __name__=="__main__":
    print(json.dumps(collect(),sort_keys=True,indent=2))
