"""Audit all attempted and skipped slots offline, without a model or device."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe126 as r
from probe126 import need, digest
sys.path.insert(0,str(r.PRIOR))
from raw113 import source
import register113
import grade126 as grade
from audit import encode

E=HERE/"evidence"
C=HERE.parents[1]/"coordination/WP-0126"
GIB=2**30


def read(name):
    return json.loads((E/f"{name}.json").read_bytes())


def custody():
    release=json.loads((C/"release.json").read_bytes())
    receipt=json.loads((C/"source-review.json").read_bytes())
    opening, terminal, ret = (read(k) for k in ("opening","terminal","return"))
    need(release["source"]==receipt["start_revision"] and
         release["review"]==receipt["publication"] and
         receipt["report"].startswith("docs/agent-reports/eld-owner-probe/WP-0126/") and
         receipt["owner"]=="eld-owner-probe" and receipt["exit"]==0 and receipt["worktree_clean"]
         and receipt["metered_models"]==["claude-opus-5-6"] and receipt["effort_requested"]=="xhigh"
         and receipt["disposition"]=="accepted" and receipt["status"]=="success"
         and digest((HERE.parents[2]/receipt["report"]).read_bytes())==receipt["return_sha256"],"source review")
    need(release["schedule"]==r.SCHEDULE and release["slots"]==r.SLOTS and release["groups"]==r.GROUPS
         and release["references"]==r.references() and release["register"]==register113.identity()
         and release["rasters"]==digest((r.PLAN/"rasters.json").read_bytes())
         and len(ret["release_commit"])==40
         and opening["release_sha256"]==digest((C/"release.json").read_bytes()),"input bindings")
    need(release["from"]<=opening["utc"]<terminal["utc"]<=release["until"]<=release["from"]+1800
         and 0<terminal["mono"]-opening["mono"]<=r.SUITE*10**9,"lease duration")
    decision=read("decision")
    slots=decision["slots"]
    need(decision==r.completion(),"schedule gate")
    need(terminal["released"] and terminal["status"]==ret["status"]=="complete"
         and terminal["attempted"]==terminal["valid"]==ret["attempted"]==ret["valid"]==slots
         and terminal["not_started"]==ret["not_started"]==decision["skipped"]
         and not (E/"failure.json").exists(),"complete coverage")
    need(ret["supervisor_and_worker_absent"] and ret["service_inactive"] and ret["file_lock_reacquired_and_returned"]
         and ret["compute_jobs_at_recheck"]==terminal["gpu"]["compute"]==opening["gpu"]["compute"]==0,
         "independent return")
    samples=read("observations")
    need(len(samples)==ret["samples"]==terminal["observations"] and
         all(x["compute"] in (0,1) for x in samples) and
         max(x["owned_mib"] for x in samples)==ret["peak_owned_mib"]>0 and
         min(x["free"] for x in samples)==ret["min_free_disk_bytes"]>=10*GIB and
         max(x["bytes"] for x in samples)==ret["peak_directory_sample_bytes"]<=64*2**20
         and ret["log_size"]<=16*2**20 and opening["gpu"]["free_mib"]>=10240
         and opening["disk"]["free"]>=10*GIB+256*2**20,"resource bounds")
    platform=read("platform-S")
    need(platform["device_uuid"]==release["gpu"]["uuid_sha256"] and platform["device_count"]==1
         and platform["bf16"] and platform["python"]=="3.12.10" and platform["torch"]=="2.13.0+cu130"
         and platform["os"]=="Linux","platform")
    begin,loaded,check,done=(read(k+"-S") for k in ("begin","loaded","verified","exit"))
    need(begin["pid"]==done["pid"] and ret["workers"]==[done["pid"]]
         and terminal["returncode"]==done["returncode"]==0 and done["gpu"]["compute"]==0
         and loaded["weights"]==check["weights"] and loaded["modules"]==check["modules"],"worker")
    warm=read("warm-verified")
    prior=HERE.parent/"WP-0098/evidence"
    need(digest((E/"warm-output.json").read_bytes())==warm["sha256"]==release["warm_sha256"]
         and (E/"warm-output.json").read_bytes()==(prior/"output-0.json").read_bytes()
         and all(warm[k]==json.loads((prior/f"{k}-S.json").read_bytes()) for k in ("cutoff","fixtures"))
         and 0<warm["peak"]<=12*GIB,"warm-up")
    need(opening["mono"]<=begin["mono"]<=loaded["ready_ns"]<=read("warm-start")["mono"]<=warm["mono"]
         <=read("start-0")["mono"]<=begin["mono"]+600*10**9 and
         warm["mono"]-read("warm-start")["mono"]<=420*10**9,"startup")
    last=warm["mono"]
    for i in slots:
        start, valid = read(f"start-{i}"),read(f"valid-{i}")
        need(start["slot"]==valid["slot"]==i and last<=start["mono"]<valid["mono"]<=start["mono"]+420*10**9
             and digest((E/f"trial-{i}.json").read_bytes())==valid["sha256"],"slot receipt")
        last=valid["mono"]
    need(last<=check["mono"]<=done["mono"]<=terminal["mono"] and
         terminal["mono"]-start["mono"]<=420*10**9,"retirement")
    expected={f"{k}-{i}.json" for k in ("trial","start","valid") for i in slots}
    expected.update(f"{k}-{i}.json" for k in ("scores","output") for i in slots)
    expected.update(k+".json" for k in ("begin-S","exit-S","loaded-S","verified-S","platform-S",
        "opening","terminal","observations","return","warm-output","warm-start","warm-verified","decision"))
    need(expected=={f.name for f in E.iterdir()},"record inventory")
    return ret


def compare(out,old):
    return dict(raw=out["raw"]==old["raw"],ids=out["token_ids"]==old["token_ids"])


def common(event):
    return tuple(event[k] for k in ("position","prefix","raw","repeat","page","earlier","guard"))


def pairing(reference,trial):
    x,y=reference["token_ids"],trial["token_ids"]
    j=next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
    left,right=reference["events"],trial["events"]
    before=[common(e) for e in left if e["position"]<=j]
    after=[common(e) for e in right if e["position"]<=j]
    same=x==y
    # A first difference must be witnessed at its own position in both histories.
    link=before==after and (same or (j<min(len(x),len(y)) and bool(before) and before[-1][0]==j))
    return dict(prefix=j,paired=link,ids=same,raw=reference["raw"]==trial["raw"],
                first_different=None if same else j)


def collect(out,trace):
    return dict(token_ids=out["token_ids"],raw=out["raw"],events=trace["events"])


def observations(out,trace,q):
    records=[]
    for turn,t in enumerate(trace["discarded"]+[trace]):
        stopped=turn<len(trace["discarded"])
        ids=t["ids"] if stopped else out["token_ids"]
        for e in t["events"]:
            d=e["decision"]
            j=e["position"]
            if not e["displaced"]:
                continue
            after=next((x["decision"]["choice"] for x in t["events"] if x["position"]==j+1),None)
            page=ids[:j].count(r.PAGE)-1
            decision=d["choice"]
            records.append(dict(stage=turn,canceled=stopped,j=j,page=page+1,choice=decision,
                    reason=d["reason"],rank=d["rank"],native=d["native"],edited=decision!=d["native"],
                    follow=after,alarm=t["alert"] is not None and t["alert"]["at"]==j+1,
                    fragment=e["parts"].get(str(decision)),spellings={k:None if v is None else
                        r.exact_bytes(v).hex() for k,v in e["spellings"].items()},
                    page_passed=None if stopped else q["pages"][page]["passed"]))
    return records


def reconstruct():
    ret = custody()
    inputs = r.inputs()
    result, outputs, selections = {}, {}, {}
    left=None
    events=0
    for i in ret["valid"]:
        row=r.SCHEDULE[i]
        case,arm=row
        trial=read(f"trial-{i}")
        out,trace=read(f"output-{i}"),read(f"scores-{i}")
        need(trial["target"]==row and 0<trial["peak"]<=12*GIB and
             digest(encode(trace))==trial["scores"] and digest(encode(out))==trial["output"]
             and encode(trace)==(E/f"scores-{i}.json").read_bytes()
             and encode(out)==(E/f"output-{i}.json").read_bytes(),"record binding")
        verdict = r.verify(row,out,trace)
        need(verdict==trial["verdict"] and
             max(x["peak"] for x in trace["discarded"]+[trace])==trial["peak"],"replay")
        if arm in ("L","I"):
            j=trace["fork"]
            obs=None if j is None else r.view(out["token_ids"],trace["events"],j)
            if arm=="L":
                left=obs
                left_sha=trial["output"]
            else:
                s=r.bind(r.route(left,obs),left_sha,trial["output"])
                need(s==trial["selection"],"unreproducible decision")
                if s["reason"] in ("no_fork","same"):
                    need(left_sha==trial["output"],"different unedited outcomes")
                selections[case]=s
                left=None
        need(("selection" in trial)==(arm=="I"),"prediction slot")
        events+=verdict["events"]
        q=grade.score(row,out,trace,inputs)
        q.update(slot=i,work=verdict,conflicts=observations(out,trace,q))
        if case=="prior":
            # Retain an explicit comparison with the passing historical A output.
            old=r.read(r.LAST.parent/"WP-0122/evidence/output-4.json")
            need(old["case"]=="prior" and old["rasters"]==out["rasters"],"prior reference")
            q["archive"]=dict(against="A",**compare(old,out))
        result[case,arm]=q
        outputs[case,arm]=collect(out,trace)
    need(events<=r.MAX_EVENTS and len(result)==r.SLOTS,"observations")
    pairs={}
    for c,arms in r.ARMS.items():
        keys=[a+b for i,a in enumerate(arms) for b in arms[i+1:]]
        pairs[c]={k:pairing(outputs[c,k[0]],outputs[c,k[1]]) for k in keys}
    rows=[]
    for (c,a),q in result.items():
        t=q["totals"]
        w=q["work"]
        passed=[x["passed"] for x in q["pages"]]
        need(t["lines"]["expected"]==18 and t["ids"]["expected"]==6,"population")
        rows.append(dict(case=c,arm=a,slot=q["slot"],passed=q["passed"],pages=passed,
            ids=sum(len(x["ids"]["expected"]) for x in q["pages"] if x["passed"]),
            lines=sum(len(x["lines"]["expected"]) for x in q["pages"] if x["passed"]),
            conflicts=q["conflicts"],count=q["count"],extra=w["extra_decode"],prefills=w["extra_prefills"],
            loop=q["loop"],archive=q.get("archive")))
    for c,choice in selections.items():
        need(pairs[c]["LI"]["paired"],"unpaired L and I")
        for name,key in (("P","pick"),("S","soft")):
            kept,= [q for q in rows if q["case"]==c and q["arm"]==choice[key]]
            other,=[q for q in rows if q["case"]==c and q["arm"] in ("L","I") and q["arm"]!=choice[key]]
            rows.append(dict(kept,arm=name,source=choice[key],extra=other["count"],prefills=1))
    need(len(selections)==6 and len(rows)==30,"routed outcomes")
    totals={}
    for target in ("challenge","offset","prior"):
        totals[target]={}
        for arm in "LIASP":
            group=[x for x in rows if (x["case"] in r.CASES[:4] if target=="challenge" else x["case"]==target) and x["arm"]==arm]
            need(len(group)==(4 if target=="challenge" else 1),"stratum")
            totals[target][arm]=dict(windows=len(group),complete=sum(x["passed"] for x in group),
                pages=sum(sum(x["pages"]) for x in group),
                **{k:sum(x[k] for x in group) for k in ("ids","lines","count","extra","prefills")})
    return dict(slots=len(result),events=events,pairs=pairs,selections=selections,totals=totals,summary=rows,
                results=list(result.values()),release=ret["release_commit"])


if __name__=="__main__":
    facts=reconstruct()
    if sys.argv[1:]==["details"]:
        print(json.dumps(facts,indent=2))
    else:
        assert not sys.argv[1:]
        for q in facts["summary"]:
            history=[(e["j"],e["choice"],e["rank"],e["follow"],e["alarm"]) for e in q["conflicts"]]
            print(q["slot"],q["case"],q["arm"],"pages","".join("Y" if x else "-" for x in q["pages"]),
                  "orders",q["ids"],"lines",q["lines"],"redo",q["extra"],history)
        print("events",facts["events"])
        for c,s in facts["selections"].items():
            print(c,s["reason"],"gap",s.get("gap"),"soft",s["soft"],"primary",s["pick"])
        print("Historical matches",[(x["arm"],x["archive"]) for x in facts["summary"] if x["archive"]])
        print("Separate strata",json.dumps(facts["totals"],sort_keys=True))
        for case,links in facts["pairs"].items():
            print(case,"paired",all(q["paired"] for q in links.values()),"identical IDs and text",
                  [key for key,q in links.items() if q["ids"] and q["raw"]])
