"""Secondary CPU-only check on all 16 natural stock streams. No device writes."""
from pathlib import Path
from statistics import median
import json
import os
import platform
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / "WP-0084"))
from series import reference, digest, run, load, need, K, PINS

PLAN = HERE.parents[1]/"coordination/WP-0086"
ORDERS = ("SI","IS","IS","SI")*2
CASES = [f"w{n:02d}" for n in range(1,17)]


def inputs():
    fn,_ = load()
    streams = {}
    for i,c in enumerate(CASES,1):
        row = json.loads((HERE/f"evidence/output-{i}.json").read_bytes())
        need(row["case"]==c and row["stop"]=="stop" and row["kwargs"]["no_repeat_ngram_size"]==K
             and row["kwargs"]["ngram_window"]==1024 and row["kwargs"]["ngram_whitelist_token_ids"] is None,"stock stream")
        streams[c] = row["token_ids"]
    return fn,streams


def masks(fn,streams):
    expected = {k:reference(fn,v,1024) for k,v in streams.items()}
    gold = {}
    for c,ids in streams.items():
        bans = expected[c]
        need(all(token not in ignored for token,ignored in zip(ids+[1],bans,strict=True)),"selected ban")
        gold[c] = dict(ids=len(ids),starts=sum(min(max(n-K+1,0),1024-K+1) for n in range(len(ids)+1)),
                       nonempty=sum(bool(b) for b in bans),entries=sum(map(len,bans)),seal=digest(bans))
    return expected,gold


def capture():
    need(os.getenv("CUDA_VISIBLE_DEVICES")=="" and sys.version_info[:3]==(3,12,10),"CPU profile")
    fn,streams = inputs()
    expected,control = masks(fn,streams)
    for mode in "SI":
        run(mode,fn,streams["w01"],1024,expected["w01"])
    print(json.dumps(dict(python=platform.python_version(),pins=PINS,units="ns",control=control,
                          switch=sys.getswitchinterval(),warm="SI")),flush=True)
    for pair,order in enumerate(ORDERS):
        for mode in order:
            for c in CASES:
                print(json.dumps(dict(pair=pair,mode=mode,case=c,
                               **run(mode,fn,streams[c],1024,expected[c]))),flush=True)


def replay():
    fn,streams = inputs()
    expected,control = masks(fn,streams)
    for c in CASES:
        for m in "SI":
            need(run(m,fn,streams[c],1024,expected[c])["seal"]==control[c]["seal"],"replay")
    header,*rows = [json.loads(s) for s in (HERE/"guard.jsonl").read_text().splitlines()]
    need(header["pins"]==PINS and header["control"]==control and header["python"]=="3.12.10" and
         header["warm"]=="SI" and header["units"]=="ns","header")
    schedule=[(j,m,c) for j,order in enumerate(ORDERS) for m in order for c in CASES]
    for (j,m,c),row in zip(schedule,rows,strict=True):
        need((row["pair"],row["mode"],row["case"])==(j,m,c) and row["seal"]==control[c]["seal"]
             and all(type(row[k]) is int and row[k]>=0 for k in ("setup","prep","collect","reset","wall","removed"))
             and row["charge"]==sum(row[k] for k in ("setup","prep","collect","reset"))>0
             and row["wall"]>=row["charge"]+row["removed"],"guard timing")
    print("All 256 measurements and mask sequences verified.")
    for name in ("all","w01","w02","w16"):
        for field in ("charge","wall"):
            def dur(pair,mode):
                return sum(row[field] for row in rows if row["mode"]==mode and row["pair"]==pair
                           and name in ("all",row["case"]))
            a,b = ([dur(j,m) for j in range(8)] for m in "SI")
            d = [x-y for x,y in zip(a,b)]
            print(name,field,"S / I / difference in ms",*(round(median(v)/1e6,4) for v in (a,b,d)),
                  "I wins",sum(x>0 for x in d))
    print("nonempty",sum(r["nonempty"] for r in control.values()),"entries",
          sum(r["entries"] for r in control.values()),"starts",sum(r["starts"] for r in control.values()))


if __name__=="__main__":
    if sys.argv[1:]==["--capture"]:
        capture()
    else:
        replay()
