"""Readable evidence table. Coordinates in top-down PDF points unless labeled grid."""
from pathlib import Path
import json
import base64
import struct
import zlib
C = Path(__file__).resolve().parent
D = C.parents[1]/"research/WP-0119/evidence"
def get(path):
    return json.loads(path.read_bytes())


def scan():
    facts = get(C/"details.json")
    for case,g in facts["gates"].items():
        print(case,"gate",g)
    for q in facts["results"]:
        i = q["slot"]
        print(i,q["case"],q["arm"],"ids",q["count"],"pass",q["passed"],
              "lines",q["totals"]["lines"],"orders",q["totals"]["ids"],"loop",q["loop"])
        log = get(D/f"scores-{i}.json")
        if q.get("pair"):
            print(" pair",q["pair"])
        for e in log["events"]:
            d = e["decision"]
            scores = struct.unpack("<129280f",zlib.decompress(base64.b64decode(e["raw"]["zlib_b64"])))
            banned = d["blocked"]
            print(" event",e["position"],"earlier",e["earlier"],d["reason"],"rank",d["rank"],
                  "free/native/choice",[(k,scores[k]) for k in (d["free"],d["native"],d["choice"])],
                  "banned",[(k,scores[k]) for k in banned])
        for j,page in enumerate(q["pages"]):
            g = page["geometry"]
            print(" page",page["page"],"text",page["ok"],"registered",g["ok"],"failure",page["failure"],
                  "overlaps",page["vertical_overlap_after"],"title",page["title"])
            if j==1:
                t = g["rows"][2]
                print("  703",g["following_band"],t["observed"],"target",t["reference"],"delta",t["delta_pt"])
            if q.get("versus_stock"):
                diff = q["versus_stock"][j]
                delta = diff["edge_deltas_pt"]
                print("  lost",diff["lost_pass"],"title changed",diff["title_changed"],
                      "boxes shifted",sum(any(v) for v in delta) if delta else None)
    for q in facts["summary"]:
        if q["skipped"]:
            print("skipped",q["slot"],q["case"],q["arm"],q["reason"])


if __name__=="__main__":
    scan()
