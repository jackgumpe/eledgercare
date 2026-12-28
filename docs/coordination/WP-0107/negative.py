"""Mutations in memory only, checking that evidence failures change the disposition."""
from pathlib import Path
import sys
import copy
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0107"))
import recount107 as r

original = r.read
def challenge(label, doc, change, method, reason):
    altered = copy.deepcopy(original(doc))
    change(altered)
    r.read = lambda k: altered if k==doc else original(k)
    try:
        method()
    except RuntimeError as e:
        assert str(e)==reason,(e,reason)
        print(label, "detected",reason)
    else:
        raise AssertionError("missed "+label)
    finally:
        r.read = original


if __name__=="__main__":
    r.custody()
    _,cases,_ = r.measure_routes()
    _,failed = r.resources()
    def audit():
        return r.audit(cases,failed.copy())
    live = audit()["eligible"]
    challenge("resource return","return",lambda a:a.update(service_inactive=False),r.custody,"retirement")
    challenge("missing receipt","terminal",lambda a:a["valid"].pop(),r.custody,"slots")
    challenge("address label","trial-6",lambda a:a["checks"][0]["checksum"].update(oracle=0),
              r.addresses,"integer address checksum")
    challenge("arithmetic mismatch","trial-7",lambda a:a["widths"]["1280"]["summary"]["word_mismatches"].pop(),
              r.arithmetic,"BF16 evidence")
    challenge("binary tree","trial-8",lambda a:a["trees"]["896"]["native"].update(count=-1),
              r.trees,"tree reconstruction")
    challenge("retained bank","trial-9",lambda a:a["runs"]["direct"].update(bank_bytes=r.BANK),
              r.resources,"resource identity")
    challenge("cross comparison","trial-10",lambda a:a["cases"]["forced-one"]["cross"].__setitem__(0,-1),
              audit,"diagonal reduction")
    challenge("missing split","trial-10",lambda a:a["cases"]["forced-apart"]["variants"].pop("direct-split"),
              audit,"missing replay")
    challenge("missing route rejection","trial-10",lambda a:a["rejected"].pop(),audit,"rejections")
    challenge("wrong eligibility","trial-10",lambda a:a.update(eligible=["grid"]),audit,"eligibility")
    if "gather" in live and len(live)>=2:
        challenge("unbalanced timing","trial-11",lambda a:a["blocks"]["w09-1"]["times"].pop(),
                  lambda:r.timing(cases,live),"timing population")
        challenge("clock order","trial-11",lambda a:a["blocks"]["w02-2"]["times"][3].reverse(),
                  lambda:r.timing(cases,live),"timing order")
