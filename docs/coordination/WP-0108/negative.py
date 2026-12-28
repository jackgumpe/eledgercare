"""Alter one in-memory observation per challenge. Do not touch any source record."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0108"))
import recount108 as r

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
        failed.add("gate")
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
           r.diagnostics,"invalid stores108 evidence")
    reject("retained bank","trial-9",lambda a:a["runs"]["direct"].update(bank_bytes=r.BANK),
           r.resources,"resource identity")
    reject("missing split","trial-10",lambda a:a["cases"]["forced-apart"]["variants"].pop("gate-split"),
           audit,"missing replay")
    reject("witness","trial-10",lambda a:a["cases"]["forced-one"]["witness"].update(expert=0),
           audit,"witness binding")
    reject("native reference","trial-10",lambda a:a["cases"]["forced-one"].update(reference="0"*64),
           audit,"native reference")
    reject("intermediate","trial-10",lambda a:a["cases"]["forced-one"]["variants"]["gate"][1].__setitem__(0,-1),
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
