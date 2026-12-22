"""Standard library checks by default, optional chair-only CPU tensor verification."""
from collections import Counter
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiment import ARMS, ORDERS, DEPTH, expected, fixture, loop, exercise
from audit import require
from report import prior, sequence, summarize
from lease import deadline
import worker


def reject(fn, *args):
    try:
        fn(*args)
    except RuntimeError:
        return
    raise AssertionError("failed to reject invalid fixture")


def offline():
    orders = ORDERS[1:]
    require(len(orders) == 24 and all(sorted(row) == sorted(ARMS) for row in orders), "design")
    for arm in ARMS:
        require(Counter(r.index(arm) for r in orders) == dict.fromkeys(range(6), 4), "positions")
        for other in set(ARMS)-{arm}:
            require(sum(arm+other in r for r in orders) == 4
                    and sum(r.index(arm) < r.index(other) for r in orders) == 12, "balance")
    require([expected(a)["slots"] for a in ARMS] == [2340, 2340, 2184, 240, 240, 240], "volume")
    require([expected(a)["calls"] for a in ARMS] == [156]*5+[12], "calls")
    for a in ARMS:
        r = dict(arm=a, start=1, submitted=5, end=6, checked=7, loop_thread_ns=3,
                 verified_calls=DEPTH, **expected(a))
        sequence(r, a, False, 0)
        for key in ("start", "submitted", "checked", "slots", "calls", "verified_calls"):
            reject(sequence, dict(r, **{key: 0}), a, False, 0)
    reject(deadline, 0, 61*10**9, None)
    reject(deadline, 0, 46*10**9, 0)
    reject(deadline, 0, 241*10**9, 240*10**9)
    rows = [{a: dict(wall=v, thread=1, final_wait=1) for a, v in zip(ARMS, (30, 23, 21, 20, 31, 9))}
            for _ in range(24)]
    result = summarize(rows)
    require(result["consistent_storage_cost"] and result["large_group_gain"]
            and result["small_width_effect"] and not result["consistent_net_gain"], "signs")
    reject(summarize, rows[1:])
    for row in rows[:5]:
        row["G"]["wall"] = 30
    require(not summarize(rows)["large_group_gain"], "consistency")
    prev = prior()
    require(prev["page_median_saving_ns"] == -45419275.5 and prev["replay_B_wins"] == 3
            and prev["replay_median_saving_ns"] == -211642.5, "prior arithmetic")


def cpu():
    require(os.environ["CUDA_VISIBLE_DEVICES"] == "", "CPU only")
    import torch
    from torch.utils._python_dispatch import TorchDispatchMode

    class Counts(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            counts[str(func)] += 1
            return func(*args, **(kwargs or {}))

    torch.set_num_threads(1)
    with torch.no_grad():
        cases, refs, ident = fixture(torch, "cpu")
        hist = {}
        for arm, rows in cases.items():
            for warm in (True, False):
                sequence(exercise(arm, rows, refs, warm, lambda: None), arm, warm, 0)
            counts = Counter()
            with Counts():
                loop(arm, rows, None)
            require(counts["aten.exp.default"] == len(rows), "reduction calls")
            hist[arm] = counts
        require(hist["C"] == hist["S"], "operator counts")
        require(not torch.cuda.is_initialized(), "unexpected CUDA init")
        print(json.dumps(dict(fixture=ident, counts=hist, torch=torch.__version__), sort_keys=True))


if __name__ == "__main__":
    offline()
    if sys.argv[1:] == ["--torch-cpu"]:
        cpu()
    else:
        require(len(sys.argv) == 1, "arguments")
        print("PASS. Prior paired readings, controls, counts, balance, ordering, negatives and deadlines.")
