"""Offline reconstruction of the two-window study. No model imports, files written or GPU calls."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from statistics import median
from protocol107 import (SCHEDULE, GROUPS, SLOTS, ARMS, STAGES, WIDTH, BLOCKS,
                         REPEATS, legal, screen, index_rounds, check, order, BANK, MATRIX, CROSS,
                         sequences, stages, timing_order)
import base64, struct, zlib, array, itertools
from collections import Counter
from triple107 import reconstruct, Unresolved, paths
import importlib.util
spec=importlib.util.spec_from_file_location("models106", HERE.parent/"WP-0106/check.py")
models=importlib.util.module_from_spec(spec)
spec.loader.exec_module(models)
import fixtures
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import reference
from judgment import judge, counts

E = HERE / "evidence"
C = HERE.parents[1] / "coordination/WP-0107"


def read(name):
    return json.loads((E / (name+".json")).read_bytes())


def custody():
    r = json.loads((C/"release.json").read_bytes())
    review = json.loads((C/"source-review.json").read_bytes())
    check(r["source"] == "4730d3fa9312444ff6875ccd1952cee53861c484" and r["slots"] == len(SCHEDULE) == 12
          and r["groups"] == GROUPS == {"S":list(range(12))} and r["until"]-r["from"] <= 4200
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
    check(ret["release_commit"] == "462b3f1a176d57caf2960f4a9b130ff90700dc40"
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




def checksum(m, n, k, digit, ids):
    # Sum index times word analytically in 128-column blocks.
    words = [struct.unpack(">H",struct.pack(">f",float(i+1))[:2])[0] for i in range(128)]
    stride = n*len(ids)
    total = 0
    first = sum(words)
    weighted = sum(i*w for i,w in enumerate(words))
    for q,e in enumerate(ids):
        scale = 1024*(q if m==2 else q//6)
        for j in range(n):
            pos = q*n+j+1
            if digit=="dense":
                total += pos*(0x3f80+(j%2)*32768)
                continue
            a = ((64*m+e)*n+j)*k
            for c in range(0,k,128):
                indices = 128*(pos+c*stride)+8128*stride
                if digit==0:
                    total += first*(pos+c*stride)+weighted*stride+indices*scale
                else:
                    total += indices*(words[((a+c)>>(7*digit))&127]+scale)
    return total


def addresses():
    d = read("trial-6")
    a,b = [3,63,4,1,0,2],[7,10,6,8,5,9]
    routes = {"one":[a],"apart":[a,b],"reverse":[b[::-1],a[::-1]]}
    check(d["routes"]==routes and len(d["checks"])==45,"address layout")
    stats = Counter()
    each = iter(d["checks"])
    for m,name in enumerate(MATRIX):
        n,k = (1280,896) if m==2 else (896,1280)
        for digit,route in itertools.product([0,1,2,3,"dense"],routes):
            slots = sum(routes[route],[])
            r = next(each)
            columns = 1 if digit=="dense" else k
            size = len(slots)*n*columns
            check([r[x] for x in ("projection","digit","route","columns","words")]==
                  [name,digit,route,columns,size],"sweep")
            check(checksum(m,n,k,digit,slots)==r["checksum"]["oracle"],"integer address checksum")
            stats["words"] += size
            stats["grid_calls"] += columns
            stats["native_calls"] += columns*len(slots)
            stats["pair_bad"] += r["disagree"]
            for key in ("native","grid"):
                rec = r[key]
                count = rec["bad"]
                check(0<=rec["nonfinite"]<=count<=size and (count==0)==(rec["first"] is None),"first")
                if count==0:
                    check(r["checksum"][key]==r["checksum"]["oracle"],"exact checksum")
                stats[key+"_bad"] += count
            g,h = r["grid"]["bad"],r["native"]["bad"]
            check(abs(g-h)<=r["disagree"]<=min(size,g+h),"address counts")
    check(stats["words"]==412968960,"address total")
    return dict(stats)


def unpack_words(rec,n):
    shape = [2,2,22,6,n]
    check(rec["shape"]==shape,"record layout")
    raw = array.array("H")
    raw.frombytes(zlib.decompress(base64.b64decode(rec["words"],validate=True)))
    if sys.byteorder!="little":
        raw.byteswap()
    check(len(raw)==2*2*22*6*n,"encoded length")
    w = 6*n
    return [[[[raw[(i*44+j*22+p)*w+s*n:(i*44+j*22+p)*w+(s+1)*n]
               for s in range(6)] for p in range(22)] for j in range(2)] for i in range(2)]


def arithmetic():
    d = read("trial-7")
    check(d["route"]==[3,63,4,1,0,2] and d["arms"]==["native","grid"] and
          d["groups"]==[12,3,4,1,2] and d["encoding"]=="bf16-le+zlib+base64"
          and d["axes"]==["arm","repeat","probe","slot","output"],"arithmetic layout")
    out = {}
    for key,n in (("1280",896),("896",1280)):
        rec = d["widths"][key]
        x = unpack_words(rec,n)
        cast = [0x3f80,0x3f82,0xbf80,0xbf82]
        lo = [0xbd30]*5+[0]*10+cast+[0xbd30,0x3f80,0xbf80]
        hi = [0xbd31]*5+[0x3f80]*10+cast+[0xbd31,0x3f80,0xbf80]
        pred = models.signatures(int(key))
        dictionary = {tuple((lo if c=="0" else hi)[i] for i,c in enumerate(code)):name
                      for name,code in pred.items()}
        def each(arm,p):
            return (v for rep in arm for slot in rep[p] for v in slot)
        def distance(a,b):
            return sum(i!=j for i,j in zip(a,b,strict=True))
        summary = dict(word_mismatches=[distance(each(x[0],p),each(x[1],p)) for p in range(22)])
        arms = {}
        for name,v in zip(d["arms"],x,strict=True):
            tally = dict.fromkeys([*pred,"unknown","unstable"],0)
            codes = Counter()
            for s,j in itertools.product(range(6),range(n)):
                y,z = (tuple(rep[p][s][j] for p in range(22)) for rep in v)
                tally["unstable" if y[:12]!=z[:12] else dictionary.get(y[:12],"unknown")] += 1
                codes["".join("0" if w==lo[p] else "1" if w==hi[p] else "?" for p,w in enumerate(y[:15]))] += 1
            off,repeat,slots,outputs = [],[],[],[]
            for p in range(22):
                off.append(sum(w not in (lo[p],hi[p]) for w in each(v,p)))
                repeat.append(sum(distance(a,b) for a,b in zip(v[0][p],v[1][p],strict=True)))
                slots.append(sum(len(set(column))>1 for rep in v for column in zip(*rep[p])))
                outputs.append(sum(len(set(slot))>1 for rep in v for slot in rep[p]))
            summary[name] = dict(panel12=tally,off_code=off,repeat_changes=repeat,
                                 slot_variation=slots,output_variation=outputs)
            arms[name] = dict(panel={k:u for k,u in tally.items() if u},first15=codes.most_common(6),
                              off=sum(off),repeat=sum(repeat),slots=sum(slots),outputs=sum(outputs),
                              example=[hex(a[0][0]) for a in v[0][15:]])
        check(summary==rec["summary"],"BF16 evidence")
        out[key] = dict(arms,changed=summary["word_mismatches"])
    return out



def trees():
    data = read("trial-8")["trees"]
    reports = {}
    for k, arm in itertools.product((896,1280),("native","grid")):
        record = data[str(k)][arm]
        answers = iter(record["answers"])
        def probe(batch):
            step = next(answers)
            if isinstance(step,dict):
                idx = step["index"]
                check(0<=idx<len(batch) and step["bad"]>=1,"unclassified")
                vals = [tuple(t) for repeat in step["words"] for t in repeat]
                check(len(set(vals))>1 or sorted(vals[0])!=[0,0,0x3f80],"invalid sample")
                raise Unresolved("unstable or nonbinary triples")
            check(len(step)==len(batch) and set(step)<=set("012"),"triplet response")
            return list(map(int,step))
        calc = reconstruct(k,probe)
        check(calc=={n:v for n,v in record.items() if n!="answers"} and
              next(answers,None) is None,"tree reconstruction")
        row = dict(decision=calc["status"],trained=calc["count"],waves=len(calc["waves"]))
        if "edges" in calc:
            lines = paths(k,calc["edges"])
            check(len(set(lines))==k,"tree paths")
            row.update(missed=calc["misses"],depth=calc["depth"],min_depth=min(map(len,lines)))
            # Ignore sibling orientation and report a few practical order clues.
            buckets = [{i} for i in range(k)]
            offsets = Counter()
            for i,j in calc["edges"]:
                a,b = buckets[i],buckets[j]
                if len(a)==len(b)==1:
                    offsets[abs(min(a)-min(b))]+=1
                buckets.append(a|b)
            row["first_pair_gaps"] = offsets.most_common(10)
            row["root_sizes"] = sorted(len(buckets[i]) for i in calc["edges"][-1])
        reports[str(k)+"-"+arm] = row
    return reports


def resources():
    r = read("trial-9")
    order = ("direct","gather","packed")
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
        summary[name] = dict(base=base,source=row["after_source"]["allocated"]-base,
                             extra_peak=row["live"]["peak_allocated"]-base,
                             reserved_peak=row["live"]["peak_reserved"]-row["start"]["reserved"],
                             end=row["end"]["allocated"]-base,source_ns=row["source_ns"],
                             capture_ns=row["capture_ns"],drop_ns=row["drop_ns"])
    return summary,fail


def audit(cases,failed):
    data = read("trial-10")
    original = json.loads((HERE.parent/"WP-0105/evidence/trial-6.json").read_bytes())["cases"]
    checks = data["cases"]
    check(set(checks)==set(original)==set(cases) and data["cross_fields"]==list(CROSS),"audit coverage")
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
    totals = {name:Counter() for name in ("forced","w09","w02","both")}
    eligible_cases = {}
    for key,rows in cases.items():
        n = len(rows)
        w = key.split("-")[0]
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
        p,d,fresh,prop,fresh1,prop1 = cur["cross"]
        grid = cur["grid"][1]
        check([p,d]==grid[3:5] and (cur["grid"][0]==cur["reference"])==(not any(grid))
              and 0<=p<=5376*n and all(0<=v<=7680*n for v in (d,fresh,prop,fresh1,prop1)),
              "diagonal reduction")
        check(abs(fresh-prop1)<=d<=fresh+prop1 and abs(prop-fresh1)<=d<=prop+fresh1,"cross distances")
        if not p:
            check(d==fresh==fresh1 and prop==prop1==0,"identical products")
        for name,v in zip(MATRIX,(grid[0],grid[1],fresh)):
            if v:
                eligible_cases.setdefault(w+"-"+name,[]).append(key)
        for label in ([w] if w=="forced" else [w,"both"]):
            ctr = totals[label]
            ctr.update(rounds=1,rows=n,old_change=int(cur["grid"]!=gold["variants"]["grid"]),
                       grid_bad=int(any(grid)),fresh=int(bool(fresh)),prop=int(bool(prop)),
                       intersect=int(bool(fresh and prop)),hidden=int(bool((fresh or prop) and not d)),
                       joint_only=int(bool(d and not fresh and not prop)),
                       fresh_alt=int(bool(fresh1)),prop_alt=int(bool(prop1)),diagonal=int(bool(d)),
                       clean=int(not p),fresh_clean=int(not p and d>0),fresh_words=fresh,
                       prop_words=prop,down_words=d)
    survivors = [arm for arm in ARMS if arm not in failed]
    check(set(data["first"])==failed and data["eligible"]==survivors,"eligibility")
    pred = {}
    fitted = read("trial-8")["trees"]
    check(set(data["predictions"])=={a+"-"+b for a in ("forced","w09","w02") for b in MATRIX},"prediction groups")
    for label,group in data["predictions"].items():
        k = 896 if label.endswith("down") else 1280
        active = [key for key in ("native","grid") if fitted[str(k)][key]["status"]=="survived"]
        wanted = eligible_cases.get(label,[])[:64] if active else []
        check([r["case"] for r in group]==wanted,"prediction sample")
        ctr = Counter()
        for row in group:
            r,s,j = row["coordinate"]
            check(0<=r<len(cases[row["case"]]) and 0<=s<6 and 0<=j<(1280 if k==896 else 896)
                  and cases[row["case"]][r][s]==row["expert"] and row["actual"][0]!=row["actual"][1]
                  and sorted(row["predicted"])==sorted(active),"target coordinate")
            for arm,y in row["predicted"].items():
                ctr[arm+"_exact"] += int(y==row["actual"][int(arm=="grid")])
        pred[label] = dict(ctr,attempted=len(group))
    return dict(eligible=survivors, totals=totals, predictions=pred)


def timing(cases,eligible):
    clock = read("trial-11")
    check(clock["arms"]==eligible,"timing arms")
    if len(eligible)<2 or "gather" not in eligible:
        check(clock["blocks"]=={} and clock["reason"]=="no valid comparison","timing withheld")
        return {}
    matrix = sequences({k:len(v) for k,v in cases.items()})
    check(set(clock["blocks"])==set(matrix),"timing labels")
    out = {}
    for label,tags in matrix.items():
        panel = clock["blocks"][label]
        n = len(cases[tags[0]])
        check(panel["tags"]==tags and len(panel["times"])==BLOCKS and len(panel["sha256"])==64,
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
        out[label] = dict(rounds=len(tags),median_us=us,decisions=stat)
    return out


def collect():
    custody()
    _,cases,_ = measure_routes()
    mem, failed = resources()
    status = audit(cases,failed)
    return dict(addresses=addresses(), arithmetic=arithmetic(), trees=trees(),
                memory=mem, audit=status, timings=timing(cases,status["eligible"]))


if __name__=="__main__":
    print(json.dumps(collect(),indent=2,sort_keys=True))
