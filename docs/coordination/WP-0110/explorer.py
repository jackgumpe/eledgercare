"""Produce one offline viewer from the reviewed, synthetic measurements."""
from pathlib import Path
import json

here = Path(__file__).resolve().parent
study = here.parents[1]/"research/WP-0110"

def render():
    get = lambda path: json.loads(path.read_bytes())
    trial = lambda i: get(study/f"evidence/trial-{i}.json")
    summary = get(here/"summary.json")
    samples = {}
    for row in trial(10)["witnesses"]:
        key = row["stage"]+" / "+row["case"]
        rec = samples.setdefault(key,{k:row[k] for k in
                     ("stage","case","coordinate","expert","native","previous_grid")})
        assert all(rec[k]==row[k] for k in ("stage","case","coordinate","expert","native","previous_grid"))
        assert row["arm"] not in rec
        rec[row["arm"]]=row["candidate"]
    assert len(samples)==416 and all("all" in r and ("down" if r["stage"]=="down" else "both") in r for r in samples.values())
    clocks = trial(11)["blocks"]
    assert clocks.keys()==summary["timings"].keys()
    model = dict(witnesses=list(samples.values()), audit=summary["audit"], memory=summary["memory"],
                 clocks={k:dict(stats=s,times=clocks[k]["times"]) for k,s in summary["timings"].items()})
    payload=json.dumps(model,separators=(",",":"),allow_nan=False).replace("<","\\u003c")
    template=(here/"explorer.template").read_text()
    assert template.count("PAYLOAD110")==1
    (study/"explorer.html").write_text(template.replace("PAYLOAD110",payload))


if __name__=="__main__":
    render()
