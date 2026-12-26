"""Finite Linux OCR scheduling study. Input contains public graph data only."""
from fractions import Fraction
from functools import lru_cache
import json
import sys


def workers(job):
    return sorted(job["run"])


def release(job, cpu, end):
    parents = max((end[x] for x in job["deps"]), default=0)
    return max(job.get("ready", 0), parents + job.get("lag", {}).get(cpu, 0))


def issuers(tasks):
    return {job["issue"]: name for name, job in tasks.items() if "issue" in job}


def ready(tasks, device, end):
    for name in sorted(tasks):
        job = tasks[name]
        if name in end or not all(x in end for x in job["deps"]):
            continue
        # A later kernel cannot use a gap before an earlier one on this stream.
        if "issue" in job and any(d in end and end[d] < end[job["issue"]] and k not in end
                                  for d, k in device.items()):
            continue
        yield name


def joint(graph):
    """Enumerate start orders and placements. Advance to the first legal event."""
    tasks, buffers, caps = graph["tasks"], graph["buffers"], graph["caps"]
    device = issuers(tasks)
    best = graph["limit"] + 1
    winner = None
    end, plan, free = {}, {}, dict.fromkeys("IHJG", 0)

    def fit(name, earliest):
        # All preceding starts are <= earliest. From there the old load can
        # only fall. Buffers awaiting an unscheduled reader cannot be freed.
        load = dict.fromkeys(caps, 0)
        events = []
        for pool, size, producer, users in buffers:
            if producer == name:
                load[pool] += size
            elif producer in end:
                if not all(u in end for u in users):
                    load[pool] += size
                else:
                    stop = max([end[producer]] + [end[u] for u in users])
                    if stop > earliest:
                        load[pool] += size
                        events.append((stop, pool, size))
        if all(load[k] <= caps[k] for k in caps):
            return earliest
        for stop, pool, size in sorted(events):
            load[pool] -= size
            if all(load[k] <= caps[k] for k in caps):
                return stop
        return None

    def visit(last):
        nonlocal winner, best
        makespan = max(free.values())
        if makespan >= best:
            return
        if len(plan) == len(tasks):
            best = makespan
            winner = plan.copy()
            return
        for name in ready(tasks, device, end):
            job = tasks[name]
            for worker in workers(job):
                left = max(last, free[worker], release(job, worker, end))
                start = fit(name, left)
                if start is None or start + job["run"][worker] >= best:
                    continue
                previous = free[worker]
                end[name] = free[worker] = start + job["run"][worker]
                plan[name] = [worker, start]
                visit(start)
                del end[name], plan[name]
                free[worker] = previous

    visit(0)
    return winner


def ranks(tasks):
    """Mean eligible time plus the largest outgoing lag and downstream rank."""
    def mean_lag(v):
        return Fraction(sum(tasks[v].get("lag", {}).get(w, 0)
                            for w in workers(tasks[v])), len(tasks[v]["run"]))

    @lru_cache(None)
    def rank(v):
        costs = tasks[v]["run"]
        return Fraction(sum(costs.values()), len(costs)) + max(
            (mean_lag(x) + rank(x) for x, job in tasks.items() if v in job["deps"]),
            default=0)

    return {v: rank(v) for v in tasks}


def known_load_fits(graph, plan, end):
    # For a partial list schedule, count only currently determined lifetimes.
    # Future users may extend them. Recheck the entire partial placement.
    for tick in {s for _, s in plan.values()}:
        used = dict.fromkeys(graph["caps"], 0)
        for pool, size, producer, users in graph["buffers"]:
            if producer in plan and plan[producer][1] <= tick:
                if end[producer] > tick or any(end.get(u, 0) > tick for u in users):
                    used[pool] += size
        if any(used[k] > graph["caps"][k] for k in used):
            return False
    return True


def greedy(graph, ranked):
    tasks = graph["tasks"]
    device = issuers(tasks)
    score = ranks(tasks) if ranked else dict.fromkeys(tasks, 0)
    plan, end = {}, {}
    while len(end) < len(tasks):
        pending = sorted(ready(tasks, device, end), key=lambda n: (-score[n], n))
        for name in pending:
            job = tasks[name]
            options = []
            for w in workers(job):
                first = release(job, w, end)
                busy = [(s, end[n]) for n, (r, s) in plan.items() if r == w]
                if name in device or w == "G":
                    first = max([first] + [t for _, t in busy])
                for start in range(first, graph["limit"] - job["run"][w] + 1):
                    stop = start + job["run"][w]
                    if any(s < stop and start < t for s, t in busy):
                        continue
                    if known_load_fits(graph, {**plan, name: [w, start]}, {**end, name: stop}):
                        options.append((stop, start, w))
                        break
            if options:
                end[name], start, worker = min(options)
                plan[name] = [worker, start]
                break
        else:
            return None  # The heuristic is stuck. This is not a proof.
    return plan


def solve(graph, mode):
    if mode == "joint":
        return joint(graph)
    if mode in ("rank", "name"):
        return greedy(graph, mode == "rank")
    raise ValueError(mode)


if __name__ == "__main__":
    # The driver supplies a whole batch via stdin, without identifiers or answers.
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    json.dump([solve(g, sys.argv[1]) for g in json.load(sys.stdin)], sys.stdout,
              sort_keys=True, separators=(",", ":"), allow_nan=False)
