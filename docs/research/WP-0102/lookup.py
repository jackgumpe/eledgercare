"""Replay only existing CPU lookup on committed prefixes. No generation, device or new policy."""
import json
from pathlib import Path
import sys
from statistics import median
from time import get_clock_info, perf_counter_ns, thread_time_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import trial
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "WP-0101"))
from proposal import propose


def sweep(record):
    emitted = record["retained"]["streamed"]
    feeds = []
    wall = cpu = 0
    for expected in record["rounds"]:
        t = expected[0]
        if t - len(feeds) not in (1, 2):
            raise ValueError("unexpected step")
        feeds.extend(emitted[len(feeds):t])
        start_cpu = thread_time_ns()
        start = perf_counter_ns()
        result = propose(feeds, 1)
        wall += perf_counter_ns() - start
        cpu += thread_time_ns() - start_cpu
        if result != expected:
            raise ValueError(("proposal mismatch", t))
        del result
    return {"wall_ns": wall, "thread_ns": cpu}


def main():
    inputs = [trial(2), trial(6)]
    names = ["w09", "w02"]
    for obj, name in zip(inputs, names, strict=True):
        if obj["design"] != [name, 1, 0]:
            raise ValueError("input")
    rounds = [len(obj["rounds"]) for obj in inputs]
    warm = [sweep(obj) for obj in inputs]
    rows = {k: [] for k in names}
    for seq in range(6):
        for i in (0, 1) if seq % 2 == 0 else (1, 0):
            rows[names[i]].append(sweep(inputs[i]))
    print(json.dumps(dict(
        python=sys.version.split()[0], clock=get_clock_info("perf_counter").implementation,
        windows=names, lookups=rounds, warm=warm, measured=rows,
        median_wall_ns={k: median(r["wall_ns"] for r in rows[k]) for k in names},
        median_thread_ns={k: median(r["thread_ns"] for r in rows[k]) for k in names}), indent=2))


if __name__ == "__main__":
    main()
