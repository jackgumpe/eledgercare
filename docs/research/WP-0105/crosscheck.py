"""A second reading of raw route IDs, result digests and wall clocks without worker helpers."""
from pathlib import Path
from statistics import median
import json
import struct

ROOT = Path(__file__).resolve().parent
E = ROOT/"evidence"


def read(name):
    return json.loads((E/(name+".json")).read_bytes())


def routing():
    n = 0
    shared = 0
    apart = 0
    real = {}
    for key,slot in [("w09",2),("w02",5)]:
        audit = read(f"trial-{slot}")
        layers = read(f"routes-{key}")["ids"]
        assert len(layers)==11
        cursor = 0
        for t,_,_,guess in audit["rounds"]:
            width = 1 if guess is None else 2
            real[key+"-"+str(t)] = width
            for ids in layers:
                union = {k for row in ids[cursor:cursor+width] for k in row}
                if width==2:
                    n+=1
                    apart+=int(len(union)==12)
                    shared+=12-len(union)
            cursor+=width
        assert all(len(layer)==cursor for layer in layers)
    print(f"{apart} disjoint of {n} pairs. Common selections {shared}. Ideal repeat share {shared/(12*n):.6%}.")
    return real


def stages(real):
    audit = read("trial-6")
    records = audit["cases"]
    assert {key for key in records if not key.startswith("forced-")}==set(real)
    assert all(all(all(tests) for tests in table.values()) and len(table)==16
               for table in audit["markers"].values())
    assert len(audit["rejected"])==len(set(map(tuple,audit["rejected"])))==12
    assert all(r["routed"]==r["counts"][0] for r in records.values() if r["rows"]==2)
    for group in ("w09","w02","forced"):
        selected = [r for k,r in records.items() if k.startswith(group+"-")]
        words = sum(r["rows"] for r in selected)*(4*6*896+6*1280+2*1280)
        assert all(r["variants"]["gather"][0]==r["reference"] for r in selected)
        for r in selected:
            if r["rows"]==2:
                for arm in ("grid","gather"):
                    assert r["variants"][arm]==r["variants"][arm+"-split"]
        grid = [r["variants"]["grid"] for r in selected]
        changed = sum(digest!=r["reference"] for r,(digest,_) in zip(selected,grid,strict=True))
        last = [v[-1] for _,v in grid]
        print(group,"gather words",words,"grid failures",changed,"of",len(selected),
              "final failures",sum(v>0 for v in last),"final words changed",sum(last))
    first=audit["first"]["grid"]
    convert=lambda i: struct.unpack(">f",struct.pack(">I",i<<16))[0]
    print(first["case"],first["stage"],divmod(first["offset"],896),
          convert(first["expected"]),convert(first["actual"]))


def times():
    data=read("trial-7")
    assert data["repeats"]==16
    for key,runs in sorted(data["blocks"].items()):
        assert len(runs)==8
        series={k:[dict(run)[k]/16000 for run in runs] for k in dict(runs[0])}
        assert "grid" not in series and "grid-split" not in series
        def decide(a,b):
            x,y=series[a],series[b]
            gaps=[p-q for p,q in zip(x,y,strict=True)]
            span=max(max(v)-min(v) for v in (x,y))
            gain=median(gaps)
            if all(v>0 for v in gaps) and gain>span:
                return "faster"
            if all(v<0 for v in gaps) and gain < -span:
                return "slower"
            return "unresolved"
        ratio=median(series["native"])/median(series["gather"])
        print(key,f"{ratio:.6f}",decide("native","gather"),
              decide("native","counts") if "counts" in series else "-",
              decide("gather-split","gather") if "gather-split" in series else "-")


if __name__=="__main__":
    stages(routing())
    times()
