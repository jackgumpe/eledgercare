"""Did recorded kernels still run at the next count read in the old stock trace? No GPU."""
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
    calls, kernels, transfers = {}, {}, []
    for kind, start, end, lane, detail, key, aux in struct.iter_unpack("<7Q", data):
        if end <= times[0] or start >= times[-1]:
            continue
        if kind==2 and detail==512 and aux==2:
            transfers.append((start,end))
        if kind == 1 or (kind == 4 and detail == 211):
            dest = kernels if kind == 1 else calls
            check(times[0] <= start <= end <= times[-1] and key > 0 and key not in dest
                  and aux == 0 and (kind == 1 or lane == trace["tid"]))
            dest[key] = (start, end)
    check(len(calls) == 26816 and calls.keys() == kernels.keys())
    check(all(calls[k][0] <= kernels[k][0] for k in calls))
    print("stock 477..484 matched", len(calls))
    # The transfer is located by its own device clock, independently of the kernel join.
    markers = [i for i,k in enumerate(labels) if k=="count_read"]
    check(len(markers)==len(transfers)==88)
    for i,(a,b) in zip(markers,sorted(transfers),strict=True):
        check(labels[i+1]=="dispatch" and times[i]<=a<=b<=times[i+1])
    print("512-byte device-to-host transfers nested in count-read intervals",len(transfers))
    for tag in ("main_append","index_append","casts","gate","sort_pack"):
        visits = {i for i,k in enumerate(labels) if k==tag}
        check(len(visits)==(88 if tag in ("gate","sort_pack") else 96))
        by_visit,late,pending = Counter(),Counter(),Counter()
        for key,(start,_) in calls.items():
            i = bisect_right(times,start)-1
            if i not in visits:
                continue
            by_visit[i]+=1
            end = kernels[key][1]
            next_read = counts[bisect_right(counts,start)]
            check(times[i+1]<=next_read)
            if end>times[i+1]:
                late[i]+=1
            if end>next_read:
                pending[i]+=1
        # A site without a matched launch does not prove absence of device activity.
        print(tag, "visits",len(visits), "with launches",len(by_visit),
              "kernels",by_visit.total(), "past host region",late.total(),
              "past next count entry",pending.total(), "in visits",len(pending))


if __name__=="__main__":
    main()
