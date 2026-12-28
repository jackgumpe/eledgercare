"""Bind one measured sample per unit placement and all selected gate regressions to the local viewer."""
import base64
import json
import struct
import sys
from pathlib import Path
import zlib

HERE = Path(__file__).resolve().parent
study = HERE.parents[1]/"research/WP-0108"
sys.path[:0] = [str(study), str(study.parent/"WP-0107")]
import probes108 as probes


def load(i):
    return json.loads((study/f"evidence/trial-{i}.json").read_bytes())


def sample():
    panel = load(7)["result"]
    probes.verify(panel)
    tape = zlib.decompress(base64.b64decode(panel["words"]))
    rows,_ = probes._fixtures()
    triples = []
    for i in range(4096):
        first = 22+3*i
        cols = sorted(rows[first])
        words = []
        for k in range(3):
            row = rows[first+k]
            assert [row[cols[(k+j)%3]] for j in range(3)] == [1,2**26,-(2**26)]
            t,n = divmod(i*3+k,896)
            # First repeat, one input row, slot zero. No tile shift.
            start = ((22+t)*2*6)*896+n
            pair = [struct.unpack_from("<H",tape,2*(start+arm*6*896))[0] for arm in (0,1)]
            words += [pair[0],pair[1],probes._predict(row,True)]
        triples.append(cols+words)
    return triples


def render():
    data = json.loads((HERE/"summary.json").read_bytes())
    clocks = {k:dict(stats=s,times=load(11)["blocks"][k]["times"])
              for k,s in data["timings"].items() if "repeated" not in k}
    saved = load(10)["cases"]
    targets = [[tag,row["witness"]] for tag,row in saved.items() if "witness" in row]
    targets.sort(key=lambda p:(p[0]!="forced-one",p[0].split("-")[0],p[0] if p[0].startswith("forced") else int(p[0].split("-")[1])))
    assert len(targets)==139
    model = dict(triples=sample(),witnesses=targets,clocks=clocks,audit=data["audit"],
                 probes=data["diagnostics"]["probes"]["counts"])
    template=(HERE/"explorer.template").read_text()
    payload=json.dumps(model,separators=(",",":"),allow_nan=False).replace("<","\\u003c")
    assert template.count("PAYLOAD108")==1
    (study/"explorer.html").write_text(template.replace("PAYLOAD108",payload))


if __name__=="__main__":
    render()
