"""Prepare the frozen r4 scorer's input from the author's byte-preserving segment assembly.

The private assembly remains authoritative. This transport skips segment metadata and
excluded warm-ups. It maps the continuation's phase to the r4 name for held-out
prediction. All other native row properties, including failures, are retained.
"""
import argparse
import hashlib
import json
from pathlib import Path


def prepare(data, schedule):
    expected = [(p, {"theta0": "theta0-stock", "fitted": "fitted"}[c], a)
                for p, c, a in schedule]
    rows, observed = [], []
    skipped = {"segment": 0, "event": 0, "warmup": 0}
    mapped = 0
    for line in data.splitlines():
        row = json.loads(line)
        schema = row.get("schema")
        if schema in ("wp49-segment/1", "wp49-event/1"):
            skipped["segment" if schema == "wp49-segment/1" else "event"] += 1
            continue
        if schema != "wp49-raw/2" or row.get("phase") not in ("predict", "predict-resume"):
            raise ValueError("Unknown record or phase in primary assembly")
        if row.get("label") == "warmup" and row.get("warm") is False:
            skipped["warmup"] += 1
            continue
        if row.get("label") != "H" or row.get("warm") is not True:
            raise ValueError("Unexpected non-primary row")
        observed.append((row["page_id"], row["checkpoint"], row["arm"]))
        if row["phase"] == "predict-resume":
            row["phase"] = "predict"
            line = json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")
            mapped += 1
        rows.append(line + b"\n")
    if observed != expected or len(set(observed)) != len(observed):
        raise ValueError("Primary native rows differ from the original ordered schedule")
    return b"".join(rows), {"primary_rows": len(observed), "phase_alias_only": mapped, "excluded": skipped}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assembly", type=Path)
    parser.add_argument("freeze", type=Path)
    parser.add_argument("schedule", type=Path)
    parser.add_argument("new_private_input", type=Path)
    args = parser.parse_args()
    data = args.assembly.read_bytes()
    if hashlib.sha256(data).hexdigest() != json.loads(args.freeze.read_bytes())["stream_sha256"]:
        raise ValueError("Assembly differs from its complete freeze")
    output, counts = prepare(data, json.loads(args.schedule.read_bytes())["primary_order"])
    with args.new_private_input.open("xb") as handle:
        handle.write(output)
    print(json.dumps({**counts, "sha256": hashlib.sha256(output).hexdigest()}))
