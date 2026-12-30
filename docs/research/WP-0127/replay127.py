"""Rebuild observed actions using the frozen WP-0124 verifier and independent row receipts."""
from pathlib import Path
import sys,json
from hashlib import sha256
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import protocol127 as p
from audit import encode
import spacing127 as spacing
from raw113 import source
import register113
sys.path.insert(0,str(HERE.parent/"WP-0115"))
from recovery115 import token_loop


def verify_traces(folder, pieces=None):
    def data(name):
        return (folder/(name+".json")).read_bytes()
    inputs=register113.validate(json.loads((register113.PLAN/"rasters.json").read_bytes()))
    slots=json.loads(data("terminal"))["valid"]
    rows={}
    changes=[]
    total=0
    expected=set()
    dense={}
    for i in slots:
        if i<p.ADMIT:
            continue
        case,arm,_=p.SCHEDULE[i]
        j=p.CASES.index(case)
        label="D" if i<p.FIRST else str((i-p.FIRST)//64)
        tag=f"{label}-{j}"
        expected.add(tag)
        trial=json.loads(data(f"trial-{i}"))
        valid=json.loads(data(f"valid-{i}"))
        p.check(valid["sha256"]==sha256(data(f"trial-{i}")).hexdigest() and
                valid["slot"]==i and trial["design"]==p.SCHEDULE[i],"slot identity")
        name="output-"+tag
        raw=data(name)
        trace=data("scores-"+tag)
        p.check(sha256(raw).hexdigest()==trial["window"]["output"] and
                sha256(trace).hexdigest()==trial["scores"],"trace digest")
        out,tr=json.loads(raw),json.loads(trace)
        p.check(encode(out)==raw and encode(tr)==trace and
                out["count"]==len(out["token_ids"])==trial["window"]["tokens"] and
                out["case"]==trial["window"]["case"]==case and
                out["native_match"] and out["stop"]=="stop" and
                out["raw_sha256"]==sha256(out["raw"].encode()).hexdigest() and
                0<tr["peak"]<=trial["peak"]<=p.LIMIT,"output binding")
        source.validate(out,case,inputs)
        verdict=spacing.verify(case,out,tr,pieces)
        total+=verdict["events"]
        if label=="D":
            p.check(trial["replay"]==verdict,"dense replay")
            dense[case]=raw
        elif case in dense:
            p.check(raw==dense[case],"dense mismatch")
        if label!="D":
            p.check(raw==data(f"output-0-{j}"),"output drift")
        events=[(e["position"],e["decision"]["native"],e["decision"]["choice"],
                 e["decision"]["reason"],e["decision"].get("rank"),e["raw"]["sha256"]) for e in tr["events"]]
        if case in rows:
            p.check(events==rows[case]["events"] and tr["fork"]==rows[case]["fork"],"repeated event drift")
        else:
            rows[case]=dict(fork=tr["fork"],events=events,loop=token_loop(out["token_ids"]))
            for pos,native,choice,reason,rank,_ in events:
                if native!=choice:
                    changes.append(dict(case=case,j=pos,native=native,choice=choice,reason=reason,rank=rank))
    p.check(total<=p.MAX_EVENTS,"events")
    for stem in ("output","scores"):
        p.check({x.name for x in folder.glob(stem+"-*.json")}==
                {f"{stem}-{tag}.json" for tag in expected},"trace inventory")
    return dict(checked=len(expected),events=total,changed=changes,
                loops=[c for c,q in rows.items() if q["loop"]],observed={c:q for c,q in rows.items() if q["events"]})
