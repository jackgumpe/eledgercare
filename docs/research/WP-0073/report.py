"""Reconstruct stored observations without importing Torch or touching a device."""
import json
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiment import HERE, ORDERS, ARMS, DEPTH, REFRESH, expected
from audit import ROOT, read, require, sha
from series import PAIRS, REPLAY, P, N, check_trace

COORD = ROOT / "docs/coordination/WP-0073"
PRIOR = HERE.parent / "WP-0072/evidence"
EVIDENCE = HERE / "evidence"


def prior():
    hashes = read(COORD.parent / "WP-0072/checks.json")["files"]

    def verified(name):
        p = PRIOR / (name+".json")
        require(sha(p.read_bytes()) == hashes[p.name], name)
        return read(p)

    ids = read(HERE.parent / "WP-0067/evidence/output-1.json")["token_ids"]
    page, intervals, thread = {}, {}, {}
    for a, b in PAIRS:
        for slot in (a, b):
            t, r = verified(f"time-{slot}"), verified(f"trace-{slot}")
            check_trace(r, slot, ids)
            page[slot] = t["elapsed_ns"]
            thread[slot] = sum(t["thread_user_system_us"])*1000
            edges = [e[0] for e in r["choices"]]
            intervals[slot] = dict(zip(range(P, P+N), (y-x for x, y in zip(edges, edges[1:])), strict=True))
    pairs = []
    for a, b in PAIRS:
        d = {p: intervals[a][p]-intervals[b][p] for p in intervals[a]}
        update = sum(d[p] for p in REFRESH)
        # Only interior crossings have both neighbors. Do not count tokens as independent runs.
        local = [d[p] - (d[p-1]+d[p+1])/2 for p in REFRESH[1:]]
        pairs.append(dict(slots=[a, b], page_ns=page[a]-page[b], thread_ns=thread[a]-thread[b],
                          updates_ns=update, hits_ns=sum(d.values())-update,
                          local_median_per_crossing_ns=median(local)))
    replay = []
    for j, order in enumerate(REPLAY[1:], 1):
        u = verified(f"updates-{j}")
        left, right = u["results"]
        require(u["order"] == order and left["checked"] < right["begin"], "old order")
        row = {}
        for arm, r in zip(order, u["results"], strict=True):
            require(r == verified(f"pass-{j}-{arm}") and r["calls"] == 156
                    and r["per_layer"] == expected(arm)["per_layer"], "old work")
            row[arm] = r["end"] - r["begin"]
        replay.append(row)
    a_page = median(page[a] for a, _ in PAIRS)
    a_replay = median(r["A"] for r in replay)
    return dict(page_pairs_A_minus_B=pairs, page_A_median_ns=a_page,
                page_median_saving_ns=median(r["page_ns"] for r in pairs),
                replay_A_median_ns=a_replay,
                replay_median_saving_ns=median(r["A"]-r["B"] for r in replay),
                replay_B_wins=sum(r["B"] < r["A"] for r in replay), scale_ratio=a_replay/a_page,
                visits=DEPTH*N, blocks_scored=DEPTH*sum(p//32+1 for p in range(P, P+N)),
                real_rows_A=DEPTH*sum(p+1 for p in REFRESH))


def sequence(r, arm, warm, prev):
    for k, v in expected(arm).items():
        require(r[k] == v, "wrong "+k)
    require(r["arm"] == arm and r["verified_calls"] == (r["calls"] if warm else DEPTH),
            "check coverage")
    require(prev < r["start"] < r["submitted"] <= r["end"] < r["checked"]
            and r["loop_thread_ns"] > 0, "clock order")
    return r["checked"]


def records(folder):
    def get(name):
        return read(folder / (name+".json"))
    release = read(COORD / "release.json")
    t, o, v, ret = (get(n) for n in ("terminal", "opening", "verified", "return"))
    require(o["release_sha256"] == sha((COORD / "release.json").read_bytes())
            and release["schedule"] == v["orders"] == ORDERS
            and release["fixture"] == v["fixture"] == get("cpu")["fixture"]
            and get("platform") == read(PRIOR / "platform.json"), "binding")
    require(t["status"] == ret["status"] == "complete" and t["returncode"] == 0 and t["released"]
            and t["gpu"]["compute"] == o["gpu"]["compute"] == ret["compute_jobs_at_recheck"] == 0
            and o["gpu"]["free_mib"] >= 10240 and ret["file_lock_reacquired_and_returned"]
            and ret["supervisor_and_worker_absent"] and ret["service_inactive"]
            and release["from"] <= o["utc"] < t["utc"] < release["until"]
            and t["mono"]-o["mono"] <= 240*10**9, "lease")
    samples = get("observations")
    require(len(samples) == t["observations"] == ret["samples"] and any(s["owned_mib"] for s in samples)
            and all(s["compute"] in (0, 1) and s["free"] >= 16*2**30 and s["bytes"] <= 512*2**20
                    for s in samples), "samples")
    for result in (ret, t):
        require(result["attempted"] == result["valid"] == list(range(25))
                and not result["not_started"], "partial")
    require(len(list(folder.glob("pass-*.json"))) == 150, "pass count")
    prev = o["mono"]
    rounds = []
    for j, order in enumerate(ORDERS):
        start, valid = get(f"start-{j}"), get(f"valid-{j}")
        require(start["order"] == order and prev < start["mono"] and valid["peak"] <= 2*2**30
                and (j or start["mono"]-prev <= 60*10**9), "round")
        prev = start["mono"]
        row = {}
        for arm in order:
            r = get(f"pass-{j}-{arm}")
            prev = sequence(r, arm, j == 0, prev)
            row[arm] = dict(wall=r["end"]-r["start"], thread=r["loop_thread_ns"],
                            final_wait=r["end"]-r["submitted"])
        require(prev < valid["mono"] <= start["mono"]+45*10**9, "round end")
        prev = valid["mono"]
        if j:
            rounds.append(row)
    require(prev < v["mono"] < t["mono"], "closure")
    return rounds


def contrast(rounds, first, second):
    x = [r[first]["wall"] for r in rounds]
    y = [r[second]["wall"] for r in rounds]
    d = [a-b for a, b in zip(x, y, strict=True)]
    halves = [median(d[:12]), median(d[12:])]
    by_order = [median(s for s, order in zip(d, ORDERS[1:], strict=True)
                       if (order.index(first) < order.index(second)) == forward)
                for forward in (True, False)]
    return dict(median_ns=median(d), mean_ns=mean(d), wins=sum(s > 0 for s in d),
                min_ns=min(d), max_ns=max(d), halves_ns=halves, first_earlier_later_ns=by_order,
                median_fraction=median(s/a for s, a in zip(d, x, strict=True)))


def summarize(rounds):
    require(len(rounds) == 24, "sample size")
    contrasts = {k: contrast(rounds, *k) for k in ("AP", "PC", "CS", "AS", "SB", "BS", "AB", "SG")}
    medians = {a: {k: median(r[a][k] for r in rounds) for k in ("wall", "thread", "final_wait")}
               for a in ARMS}
    def consistent(k):
        c = contrasts[k]
        return c["wins"] >= 20 and min(c["halves_ns"]+c["first_earlier_later_ns"]) > 0
    return dict(medians_ns=medians, savings=contrasts,
                large_group_gain=consistent("SG") and contrasts["SG"]["median_fraction"] > .5,
                small_width_effect=abs(contrasts["CS"]["median_fraction"]) < .1,
                consistent_storage_cost=consistent("BS"),
                consistent_net_gain=consistent("AB"))


if __name__ == "__main__":
    hashes = read(COORD / "checks.json")["files"]
    require({p.name: sha(p.read_bytes()) for p in EVIDENCE.iterdir()} == hashes, "evidence inventory")
    result = dict(prior=prior(), synthetic=summarize(records(EVIDENCE)))
    require(result == read(COORD / "summary.json"), "summary")
    print(json.dumps(result, indent=2))
