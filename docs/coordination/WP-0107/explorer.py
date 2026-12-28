"""Build a local, self-contained explorer from the measured probes and the accepted tree fits."""
import base64
import struct
import zlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RD = HERE.parents[1]/"research/WP-0107"
sys.path.insert(0,str(RD))
from triple107 import paths, classify


def load(name):
    return json.loads((RD/"evidence"/(name+".json")).read_bytes())


def examples(k, rec, branches):
    n = 896 if k==1280 else 1280
    h = k//2
    triples = [(0,128,1),(0,33,32),(95,15,127),(1,0,2),(16,0,17),(63,255,128),
               (32,0,48),(0,256,1),(512,0,768),(h,0,h+1)]
    raw = zlib.decompress(base64.b64decode(rec["words"],validate=True))
    assert len(raw)==2*2*22*6*n*2
    values = []
    for test,(a,c,b) in enumerate(triples,5):
        results = []
        for index,arm in enumerate(("native","grid")):
            words = set()
            for repeat in range(2):
                start = (index*44+repeat*22+test)*6*n*2
                words.update(struct.unpack_from("<%dH"%(6*n),raw,start))
            expected = int(classify(branches[arm],[(a,b,c)])==[2])
            assert words=={expected*0x3f80}
            results.append(expected)
        values.append([a,b,c,*results])
    return sorted(values,key=lambda v:v[3]==v[4])


def data():
    proof = load("trial-8")["trees"]
    inputs = load("trial-7")["widths"]
    summary = json.loads((HERE/"summary.json").read_bytes())
    out = dict(arms={},examples={},times={})
    for k in ("1280","896"):
        group = proof[k]
        assert set(group)=={"grid","native"} and all(v["status"]=="survived" for v in group.values())
        branches = {a:paths(int(k),r["edges"]) for a,r in group.items()}
        out["arms"][k] = branches
        out["examples"][k] = examples(int(k),inputs[k],branches)
    for num,title in (("w09","Short"),("w02","Dense")):
        for count,style in (("1","one row"),("2","two rows")):
            out["times"][title+" · "+style] = summary["timings"][num+"-"+count]
    values = summary["memory"]
    savings = (values["gather"]["extra_peak"]-values["direct"]["extra_peak"])/2**20
    assert savings>0 and "direct" in summary["audit"]["eligible"]
    out["memory"] = f"Direct copy used {savings:,.1f} MiB less peak Torch allocation than gather in the isolated comparison."
    return out


if __name__=="__main__":
    page = (HERE/"explorer.template").read_text()
    assert page.count("DATA107")==1
    (RD/"explorer.html").write_text(page.replace("DATA107",json.dumps(data(),separators=(",",":"))))
