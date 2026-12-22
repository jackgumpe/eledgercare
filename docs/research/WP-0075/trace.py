"""Where did kernels launched inside two WP-0069 host regions finish? No GPU."""
from bisect import bisect_right
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct

FOLDER = Path(__file__).resolve().parents[1] / "WP-0069/evidence"


def check(ok):
    if not ok:
        raise ValueError("stock trace mismatch")


def main():
    raw = (FOLDER / "trace-6.json").read_bytes()
    check(sha256(raw).hexdigest() == "09e1b9f697fce170058d7ec690977b1df228827ec5a94c5a433562cb1b8f81d4")
    trace = json.loads(raw)
    packed = (FOLDER / "activity.u64.gz").read_bytes()
    check(sha256(packed).hexdigest() == trace["activity"]["sha256"])
    data = gzip.decompress(packed)
    check(sha256(data).hexdigest() == trace["activity"]["uncompressed_sha256"])
    # Same span, launch callback ID and correlation join as WP-0069/launches.py.
    times, labels = [], []
    for p in range(477, 485):
        times.append(trace["decisions"][p-279][0])
        labels.append("between")
        for t, _, label, *_ in trace["sites"][str(p)]:
            times.append(t)
            labels.append(label)
    times.append(trace["decisions"][485-279][0])
    check(all(a < b for a, b in zip(times, times[1:])))
    counts = [t for t, tag in zip(times, labels) if tag == "count_read"]
    check(len(counts) == 8*11)
    calls, kernels = {}, {}
    for kind, start, end, lane, detail, key, aux in struct.iter_unpack("<7Q", data):
        if end <= times[0] or start >= times[-1]:
            continue
        if kind == 1 or (kind == 4 and detail == 211):
            dest = kernels if kind == 1 else calls
            check(times[0] <= start <= end <= times[-1] and key > 0 and key not in dest
                  and aux == 0 and (kind == 1 or lane == trace["tid"]))
            dest[key] = (start, end)
    check(len(calls) == 26816 and calls.keys() == kernels.keys())
    check(all(calls[k][0] <= kernels[k][0] for k in calls))
    print("stock 477..484 matched", len(calls))
    for name, successor in (("selection", "attention_mask"), ("index_projection", "index_append")):
        sites = {i for i, label in enumerate(labels) if label == name}
        check(len(sites) == 96 and all(labels[i+1] == successor for i in sites))
        launched = Counter()
        late, at_count = set(), set()
        crossed = pending = 0
        for key, (issued, _) in calls.items():
            i = bisect_right(times, issued) - 1
            if i not in sites:
                continue
            launched[i] += 1
            end = kernels[key][1]
            if end > times[i+1]:
                late.add(i)
                crossed += 1
            # This is the next host entry to the expert count read, not its exit.
            next_count = counts[bisect_right(counts, issued)]
            check(next_count >= times[i+1])
            if end > next_count:
                at_count.add(i)
                pending += 1
        check(set(launched) == sites)
        print(name, "launches", launched.total(), "per visit", sorted(set(launched.values())),
              "past region", crossed, "visits", len(late),
              "past next count entry", pending, "visits", len(at_count))


if __name__ == "__main__":
    main()
