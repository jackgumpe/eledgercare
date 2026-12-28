"""Alter one in-memory observation per challenge. Do not touch any source record."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0110"))
import recount110 as r

def reject(name, file, mutate, test, message):
    read = r.read
    rec = read(file)
    mutate(rec)
    r.read = lambda key: rec if key==file else read(key)
    try:
        test()
    except (ValueError,RuntimeError) as exc:
        assert str(exc)==message,(name,str(exc))
        print(name,"detected",message)
        return
    finally:
        r.read = read
    raise AssertionError(name+" escaped")


if __name__=="__main__":
    r.custody()
    _,cases,_ = r.measure_routes()
    _,failed = r.resources()
    diags = r.diagnostics()
    if not all(s["passed"] for s in diags.values()):
        failed.update(("both","down","all"))
    def audit():
        return r.audit(cases,failed.copy())
    eligible = audit()["eligible"]
    reject("resource return","return",lambda a:a.update(service_inactive=False),r.custody,"retirement")
    reject("missing receipt","terminal",lambda a:a["valid"].pop(),r.custody,"slots")
    reject("PTX assertion","trial-6",lambda a:a["result"].update(passed=not a["result"]["passed"]),
           r.diagnostics,"live specialization")
    reject("probe payload","trial-7",lambda a:a["result"].update(words_sha256="1"*64),
           r.diagnostics,"damaged probe payload")
    reject("store count","trial-8",lambda a:a["result"].update(words=-1),
           r.diagnostics,"invalid stores110 evidence")
    reject("retained bank","trial-9",lambda a:a["runs"]["direct"].update(bank_bytes=r.BANK),
           r.resources,"resource identity")
    reject("missing split","trial-10",lambda a:a["cases"]["forced-apart"]["variants"].pop("all-split"),
           audit,"missing replay")
    def paired_digest(a):
        for entry in a["result"]["arms"]:
            entry["compiled"]["cubin"]="0"*64
    reject("matched wrong cubins","trial-6",paired_digest,r.diagnostics,"live specialization")
    def upstream_digest(a):
        for entry in a["result"]["upstream"]["arms"]:
            entry["compiled"]["cubin"]="0"*64
    reject("former binary drift","trial-6",upstream_digest,r.diagnostics,"upstream specialization")
    reject("missing dual split","trial-10",lambda a:a["cases"]["forced-apart"]["variants"].pop("both-split"),
           audit,"missing replay")
    reject("missing down","trial-10",lambda a:a["cases"]["forced-one"]["variants"].pop("down"),
           audit,"missing replay")
    def wrong_expert(a):
        first = a["witnesses"][0]
        first["expert"] = (first["expert"] + 1) % 64
    rec = r.read("trial-10")["witnesses"][0]
    idx = (rec["case"], rec["stage"], rec["arm"])
    reject("changed expert","trial-10",wrong_expert,audit,f"historical witness mismatch {idx}")
    def duplicate(a):
        a["witnesses"][-1]=a["witnesses"][0]
    reject("duplicate in place of missing","trial-10",duplicate,audit,
           f"unexpected or duplicate witness {idx}")
    item = next(row for row in r.read("trial-10")["witnesses"] if row["stage"]=="down")
    def down_column(a):
        row = next(i for i in a["witnesses"] if i["stage"]=="down")
        row["coordinate"][2] = (row["coordinate"][2]+1)%1280
    key = (item["case"],item["stage"],item["arm"])
    reject("down column","trial-10",down_column,audit,f"historical witness mismatch {key}")
    reject("witness summary","trial-10",lambda a:a.update(covered={}),audit,"witness count")
    reject("native reference","trial-10",lambda a:a["cases"]["forced-one"].update(reference="0"*64),
           audit,"native reference")
    reject("intermediate","trial-10",lambda a:a["cases"]["forced-one"]["variants"]["all"][1].__setitem__(4,-1),
           audit,"stage comparison")
    reject("missing route rejection","trial-10",lambda a:a["rejected"].pop(),audit,"rejections")
    reject("eligibility","trial-10",lambda a:a.update(eligible=["unmeasured"]),audit,"eligibility")
    if eligible==list(r.ARMS):
        def timing():
            return r.timing(cases,eligible)
        reject("unbalanced timing","trial-11",lambda a:a["blocks"]["w09-1"]["times"].pop(),
               timing,"timing population")
        reject("clock order","trial-11",lambda a:a["blocks"]["w02-2"]["times"][3].reverse(),
               timing,"timing order")
        reject("clock units","trial-11",lambda a:a["blocks"]["w02-1"]["times"][5][0].__setitem__(1,-1),
               timing,"timing units")
        reject("output binding","trial-11",lambda a:a["blocks"]["w02-2"].update(sha256="0"*64),
               timing,"timing population")
    else:
        reject("unauthorized timing","trial-11",lambda a:a.update(blocks={"w02-2":{}}),
               lambda:r.timing(cases,eligible),"timing withheld")
