"""Compact report of matched prefixes, later choices and paired placement."""
import json
from pathlib import Path

C = Path(__file__).resolve().parent
R = C.parents[1]/"research"
D = R/"WP-0118"
E = D/"evidence"
def read(path):
    return json.loads(path.read_bytes())


def common(x,y):
    return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))


def compare():
    data = read(C/"details.json")
    earlier = read(R/"WP-0116/evidence/output-w62.json")
    old = read(R/"WP-0116/evidence/scores-w62.json")["observations"]
    for i,r in enumerate(data["results"]):
        out = read(E/f"output-{i}.json")
        events = read(E/f"scores-{i}.json")["events"]
        arm = r["arm"]
        print(i,r["case"],arm,"ids",out["count"],"pass",r["passed"],"changes",r["changes"],
              "line/order counts",r["totals"]["lines"]["matched"],r["totals"]["ids"]["matched"])
        if "same_output" in r:
            print(" match stock",r["same_output"],"common IDs",r["common_ids"],
                  "first difference explained",r["first_difference_explained"])
        if i<3:
            n = common(out["token_ids"],earlier["token_ids"])
            equal = [e["position"] for e in events if any(o["target"]["position"]==e["position"] and
                o["target"]["prefix"]==e["prefix"] and o["vectors"]["before"]["sha256"]==e["raw"]["sha256"]
                for o in old)]
            print(" vs WP-0116 common IDs",n,"matched prefix and raw vector sites",equal)
        for e in events:
            d = e["decision"]
            print(" ",e["position"],"free/native/out",d["free"],d["native"],d["choice"],d["reason"],
                  "follow",e["follow"],"displaced",e["displaced"],"barred",d["blocked"])
        for k,page in enumerate(r["pages"]):
            print(" ",page["page"],"text",page["ok"],"error",page["failure"],
                  "registration",page["geometry"]["ok"],"title",page["title"],
                  "overlap",page["vertical_overlap_after"])
            if i>=3 and k==1:
                block = page["geometry"]["rows"][2]
                print("   703",page["geometry"]["following_band"],block["observed"],"delta",block["delta_pt"])
            if "versus_stock" in r:
                delta = r["versus_stock"][k]["edge_deltas_pt"]
                if delta:
                    print("   boxes shifted",sum(any(q) for q in delta),
                          "largest absolute change", [max(map(abs,col)) for col in zip(*delta)])
    a,b = [read(E/f"output-{n}.json")["token_ids"] for n in (1,2)]
    print("A/B ID differences",sum(x!=y for x,y in zip(a,b,strict=True)))
    for arm,h in (("A",a),("B",b)):
        left, right = 1909,1995
        different = [(left-i,right-i,h[left-i],h[right-i]) for i in range(34,0,-1)
                     if h[left-i]!=h[right-i]]
        print(arm,"matched",34-len(different),"of 34, differences",different,
              "at 1995",h[1995],"at 1996",h[1996])
        assert h[1907] in (3661,3351) and h[1993]==3661
    print("References in points are synthetic tolerances. Count each schedule separately.")


if __name__=="__main__":
    compare()
