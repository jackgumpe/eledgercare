"""Filter the worker timeline. Use integer nanoseconds, absolute on each named clock."""
import argparse
import collections
import decimal
import gzip
import hashlib
import json
from pathlib import Path
from symbols import resolver


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main(src, dest):
    dest.mkdir(parents=True, exist_ok=True)
    path = src/"control.json"
    if not path.exists():
        path = src/"rows/page.observer/window-trace.json"
    trace = json.loads(path.read_bytes(),parse_float=decimal.Decimal)
    known = load(src/"known.json")
    markers = load(src/"markers.json")
    decoded = load(src/"decoded.private.json")
    assert (known["pid"],known["tid"]) == (decoded["pid"],decoded["tid"])
    ns = lambda s: int(round(s*1000))
    gpu, api, scopes, operators = [], [], [], []
    counts = collections.Counter()
    for e in trace["traceEvents"]:
        cat = e.get("cat","")
        counts[cat] += 1
        if e.get("ph") != "X":
            continue
        a = e.get("args",{})
        row = dict(name=e["name"],start=ns(e["ts"]),end=ns(e["ts"]+e["dur"]))
        if cat in ("kernel","gpu_memcpy","gpu_memset"):
            gpu.append(dict(**row,cat=cat,stream=a.get("stream"),context=a.get("context"),device=a.get("device"),
                            corr=a.get("correlation"),queued=a.get("queued"),submitted=a.get("submitted")))
        elif cat in ("cuda_runtime","cuda_driver"):
            api.append(dict(**row,cat=cat,pid=e["pid"],tid=e["tid"],corr=a.get("correlation")))
        elif cat=="cpu_op" and e["name"] in ("aten::cos","aten::sin","aten::cat","aten::_to_copy"):
            operators.append(dict(**row,tid=e["tid"],dims=a.get("Input Dims"),types=a.get("Input type")))
        elif cat=="user_annotation" and (e["name"].startswith("wp55/") or e["name"].startswith("wp58/")):
            scopes.append(dict(**row,tid=e["tid"],pid=e["pid"]))
    resolve = resolver(decoded["modules"])
    symbols, cache, events = {}, {}, []
    freq = decoded["freq"]
    load_end = load(src/"window-ended.json")["qpc_ns"]
    for e in decoded["events"]:
        t = (e["qpc"]*10**9)//freq
        if not known["request_ns"] <= t <= load_end:
            continue
        if e["kind"] == "sample":
            ids = []
            for key,rva in e["frames"]:
                lookup = (key,rva)
                if lookup not in cache:
                    cache[lookup] = resolve(key,rva)
                label = cache[lookup]
                if label not in symbols:
                    symbols[label] = len(symbols)
                ids.append(symbols[label])
            events.append([t,"sample",ids])
        elif e["kind"] == "switch":
            events.append([t,"switch",e["incoming"],e["state"],e["reason"]])
        else:
            events.append([t,"ready"])
    out=dict(pid=known["pid"],tid=known["tid"],trace_categories=dict(counts),qpc_freq=freq,
             sample_interval_ms=decoded["interval_ms"],etl_lost=decoded["lost"],markers=markers,
             kernel_clock_base_ns=trace.get("baseTimeNanoseconds"),gpu=gpu,api=api,scopes=scopes,
             symbols=list(symbols),events=events,operators=operators,source_hashes={p.name:digest(p) for p in
                (src/"known.etl",src/"markers.json",src/"known.json",src/"decoded.private.json",path)})
    payload=json.dumps(out,ensure_ascii=True,separators=(",",":")).encode()
    (dest/"timeline.json.gz").write_bytes(gzip.compress(payload,mtime=0))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("dest",type=Path)
    args=parser.parse_args()
    main(args.source,args.dest)
