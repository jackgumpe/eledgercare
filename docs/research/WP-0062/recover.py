"""Reopen the two immutable snapshots and bound each recorder's last unseen interval."""
import hashlib
import json
from pathlib import Path
import struct
import sys


def load(path):
    return json.loads(path.read_bytes())


def recover(directory):
    meta = load(directory / "lifecycle.json")
    manifest = directory / "pre-export.json"
    pre = load(manifest)
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == meta["pre_manifest_readback"]
    snaps = []
    for receipt in pre["snapshot_receipts"]:
        path = directory / receipt["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt["sha256"]
        doc = load(path)
        assert doc["instance"] == pre["instance"] and doc["arm"] == pre["arm"] and doc["frequency"] == pre["frequency"]
        obs = doc["observation"]
        assert obs["hi"] < receipt["after_close_and_readback"] < meta["export_before_spawn"]
        snaps.append(obs)
    a,b = snaps
    assert a["hi"] < pre["anchor"] < b["lo"]
    assert pre["started"]["rows"].keys() == a["rows"].keys() == b["rows"].keys() == set(pre["expected"])
    assert not meta["returned"]["rows"]
    sequence = [pre["started"], a, b] + load(directory / "presence.json") + [meta["after_exporter"], meta["before_cleanup"], meta["returned"]]
    sequence.sort(key=lambda row: row["lo"])
    output = []
    for name in sorted({key for obs in sequence for key in obs["rows"]}):
        visits = [(obs, obs["rows"][name]) for obs in sequence if name in obs["rows"]]
        ids = {(v["session_id"],v["guid"]) for _,v in visits}
        if len(ids) != 1:
            raise ValueError("lifetime split required")
        observations = [(o, struct.unpack("<4I", bytes.fromhex(v["dwords_le_hex"]))) for o,v in visits]
        terminal_query = observations[-1][0]
        absent = [obs for obs in sequence if obs["lo"] >= terminal_query["hi"] and name not in obs["rows"]]
        assert absent
        first_absent = min(obs["hi"] for obs in absent)
        assert not any(name not in obs["rows"] and visits[0][0]["hi"] < obs["lo"] and obs["hi"] < terminal_query["lo"] for obs in sequence)
        record = dict(name=name, identity=list(next(iter(ids))), first_absent_by=first_absent,
                      visits=len(visits), last_query=[terminal_query["lo"],terminal_query["hi"]], counters={})
        for pos,key in ((0,"EventsLost"),(2,"LogBuffersLost"),(3,"RealTimeBuffersLost")):
            results = [(o,vs[pos]) for o,vs in observations]
            last = results[-1][1]
            assert all(v <= w or o["hi"] > p["lo"] for (o,v),(p,w) in zip(results,results[1:]))
            cert = None
            if last == 0 or any(o["hi"] <= terminal_query["lo"] and v == last for o,v in results[:-1]):
                cert = terminal_query["lo"]
            item = dict(last=last, through=cert, tail_max_ticks=first_absent-cert if cert is not None else None)
            if name in pre["expected"]:
                pre_values = [struct.unpack("<4I",bytes.fromhex(s["rows"][name]["dwords_le_hex"]))[pos] for s in snaps]
                item.update(pre_values=pre_values, valid_at_anchor=pre_values[0]==pre_values[1],
                            pre_through=b["lo"] if pre_values[0]==pre_values[1] or pre_values[1]==0 else None)
            record["counters"][key] = item
        output.append(record)
    return dict(arm=pre["arm"],frequency=pre["frequency"],anchor=pre["anchor"],wait=meta["wait_outcome"],
                recovered=output)


if __name__ == "__main__":
    print(json.dumps([recover(Path(s)) for s in sys.argv[1:]], indent=2))
