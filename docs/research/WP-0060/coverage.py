"""Recorder and phase diagnostics from the filtered return; all durations are outside or inside the indicated window."""
import gzip
import json
from pathlib import Path

from score import phase

HERE=Path(__file__).resolve().parent
ROOT=HERE/"evidence"


def audit():
    manifest=json.loads((ROOT/"run-manifest.json").read_bytes())
    inputs={r["id"]:r for r in json.loads(gzip.decompress((ROOT/"observations.json.gz").read_bytes()))}
    scored=[r for r in manifest if not r["qualification"]]
    coverage=[]
    previous=None
    for r in scored:
        if "collector" not in r:
            continue
        c=r["collector"]
        d=inputs.get(r["id"])
        row=dict(id=r["id"],arm=r["arm"],order=r["order"],pair=r["pair"],
                 returned=c["returned"],worker_status=c.get("worker_rc"),bytes=r["files"].get("capture.etl",{}).get("bytes"),
                 stop_seconds=c.get("stop_duration_ns",0)/1e9,
                 pause_seconds=(c["start_utc_ns"]-previous)/1e9 if previous else None,
                 external_set_changed=c.get("unrelated_sessions_changed"),
                 background_set=c["other_session_keys"])
        previous=c["end_utc_ns"]
        row["collector_contract"]=sorted([v[k] for k in ["buffer_kb","min_buffers","max_buffers","keywords","mode","flush_s"]]
                                         for v in c.get("start_stats",{}).values())
        if d:
            edges=(d["map_lo"],d["map_hi"])
            row["bracket_us"]=(edges[1]-edges[0])*1e6/d["freq"]
            row["attachment"]=d["attachments"]
            row["preexisting_unknown_ms"]=0
            row["added_by_bracket_ms"]=0
            for p in d["phases"]:
                if not p["calls"]:
                    continue
                zero=phase(d["events"],(p["start"],p["end"]),(0,0))["ticks"]["unknown"]
                full=phase(d["events"],(p["start"],p["end"]),edges)["ticks"]["unknown"]
                row["preexisting_unknown_ms"]+=1000*zero/d["freq"]
                row["added_by_bracket_ms"]+=1000*(full-zero)/d["freq"]
            row["sample_interval"]=d["interval_events"]
        coverage.append(row)
    pairs=[]
    for i in range(1,9):
        pair=[r for r in coverage if r["pair"]==i]
        if len(pair)==2:
            a,b=pair
            pairs.append(dict(pair=i,common_contract=a["collector_contract"]==b["collector_contract"],
                              same_background_at_start=a["background_set"]==b["background_set"]))
    return dict(runs=coverage,pairs=pairs)


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
