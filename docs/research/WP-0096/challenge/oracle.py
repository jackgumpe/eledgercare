"""WP-0096 finite scheduling reference. Running this file only reads its siblings."""
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def require(test, what):
    if not test:
        raise ValueError(what)


def positive(n):
    return type(n) is int and n > 0


def tick(n):
    return type(n) is int and 0 <= n <= 36


def unique(names, allowed):
    return (type(names) is list and all(type(n) is str and n in allowed for n in names)
            and len(names) == len(set(names)))


def inspect(case):
    """Check the schema and return a dependency-first variable order."""
    require(type(case) is dict and case.keys() == {"id", "limit", "caps", "tasks", "buffers"},
            "case fields")
    cap, tasks, limit = case["caps"], case["tasks"], case["limit"]
    require(type(case["id"]) is str and case["id"] and positive(limit) and limit <= 36,
            "id or deadline")
    require(type(cap) is dict and cap.keys() == {"host", "device"}
            and all(map(positive, cap.values())), "capacities")
    require(type(tasks) is dict and 1 <= len(tasks) <= 7
            and all(type(n) is str and n for n in tasks), "tasks")
    issued = set()
    for v in tasks.values():
        require(type(v) is dict and {"run", "deps"} <= v.keys() <=
                {"run", "deps", "lag", "ready", "issue"}, "task fields")
        run, lag = v["run"], v.get("lag", {})
        require(type(run) is dict and run and run.keys() <= set("IHJG")
                and all(positive(x) and x <= 36 for x in run.values()), "durations")
        require(type(lag) is dict and lag.keys() <= run.keys() and all(map(tick, lag.values()))
                and tick(v.get("ready", 0)) and unique(v["deps"], tasks), "arrival")
        if "G" in run:
            d = v.get("issue")
            require(len(run) == 1 and d in v["deps"] and d not in issued, "dispatch")
            issued.add(d)
        else:
            require("issue" not in v, "CPU issue")
    require(all(tasks[d]["run"].keys() == {"I"} for d in issued), "issuer")
    ancestors = {}
    while len(ancestors) != len(tasks):
        choices = [n for n in tasks.keys() - ancestors.keys()
                   if set(tasks[n]["deps"]) <= ancestors.keys()]
        require(choices, "cycle")
        n = min(choices)
        ds = tasks[n]["deps"]
        ancestors[n] = set(ds).union(*(ancestors[d] for d in ds))
    require(type(case["buffers"]) is list, "buffer list")
    for row in case["buffers"]:
        require(type(row) is list and len(row) == 4, "buffer fields")
        pool, size, src, users = row
        require(type(pool) is str and pool in cap and positive(size)
                and type(src) is str and src in tasks and unique(users, tasks)
                and all(src in ancestors[u] for u in users), "buffer")
    return tuple(ancestors)


def validate(case, witness):
    """Validate a non-null witness directly. Return its makespan in ticks."""
    inspect(case)
    ts = case["tasks"]
    require(type(witness) is dict and witness.keys() == ts.keys(), "coverage")
    start, end, busy = {}, {}, set()
    for n, row in witness.items():
        require(type(row) is list and len(row) == 2, "placement")
        p, s = row
        require(type(p) is str and p in ts[n]["run"] and tick(s), "worker or start")
        start[n], end[n] = s, s + ts[n]["run"][p]
        require(end[n] <= case["limit"], "deadline")
        for t in range(s, end[n]):
            require((p, t) not in busy, "overlap")
            busy.add((p, t))
    device = []
    for n, v in ts.items():
        delay = v.get("lag", {}).get(witness[n][0], 0)
        require(start[n] >= v.get("ready", 0)
                and start[n] >= max((end[d] for d in v["deps"]), default=0) + delay, "arrival")
        if "issue" in v:
            device.append((end[v["issue"]], n))
    previous = 0
    for _, n in sorted(device):
        require(start[n] >= previous, "overtaking")
        previous = end[n]
    for t in range(max(end.values())):
        used = dict.fromkeys(case["caps"], 0)
        for pool, size, src, users in case["buffers"]:
            if start[src] <= t < max(end[n] for n in [src, *users]):
                used[pool] += size
        require(all(used[p] <= cap for p, cap in case["caps"].items()), "capacity")
    return max(end.values())


def solve(case):
    """Branch on every eligible worker and every integer start, including waiting."""
    names = inspect(case)
    ts, limit = case["tasks"], case["limit"]
    # Mandatory time remaining after each finish, ignoring lags and contention.
    tail = dict.fromkeys(names, 0)
    for n in reversed(names):
        for d in ts[n]["deps"]:
            tail[d] = max(tail[d], tail[n] + min(ts[n]["run"].values()))
    plan, finish, occupied = {}, {}, dict.fromkeys("IHJG", 0)
    best, answer = limit + 1, None

    def fits():
        # Partial release dates can only increase as more users are assigned.
        events = {p: {} for p in case["caps"]}
        for pool, size, src, users in case["buffers"]:
            if src in plan:
                a = plan[src][1]
                b = max([finish[src]] + [finish[u] for u in users if u in finish])
                changes = events[pool]
                changes[a] = changes.get(a, 0) + size
                changes[b] = changes.get(b, 0) - size
        for pool, changes in events.items():
            total = 0
            for when in sorted(changes):
                total += changes[when]
                if total > case["caps"][pool]:
                    return False
        return True

    def visit(i, latest):
        nonlocal best, answer
        if latest >= best:
            return
        if i == len(names):
            best, answer = latest, plan.copy()
            return
        n = names[i]
        v = ts[n]
        pred = max((finish[d] for d in v["deps"]), default=0)
        for p, duration in sorted(v["run"].items()):
            lo = max(v.get("ready", 0), pred + v.get("lag", {}).get(p, 0))
            hi = limit
            if p == "G":
                issued_at = finish[v["issue"]]
                for other, (worker, start) in plan.items():
                    if worker == "G":
                        if finish[ts[other]["issue"]] < issued_at:
                            lo = max(lo, finish[other])
                        else:
                            hi = min(hi, start)
            for s in range(lo, hi - duration + 1):
                e = s + duration
                if e + tail[n] >= best or latest >= best:
                    break
                bits = ((1 << duration) - 1) << s
                if bits & occupied[p]:
                    continue
                occupied[p] |= bits
                plan[n], finish[n] = [p, s], e
                if fits():
                    visit(i + 1, max(latest, e))
                occupied[p] ^= bits
                del plan[n], finish[n]

    visit(0, 0)
    if answer is not None:
        require(validate(case, answer) == best, "search and direct check disagree")
    return answer


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def pack(rows):
    return ("[\n" + ",\n".join("  " + encode(row) for row in rows) + "\n]\n").encode()


def examples():
    """Construct independent instances. Only the anonymous graph goes to a policy."""
    rows = []

    def add(deadline, tasks, buffers=(), host=9, device=6):
        g = dict(limit=deadline, tasks=tasks, caps=dict(host=host, device=device),
                 buffers=list(buffers))
        g["id"] = sha256(encode(g).encode()).hexdigest()[:12]
        rows.append(g)

    def op(run, *deps, **extra):
        return dict(run=run, deps=list(deps), **extra)

    for duration, blocked in [(5, False), (8, False), (9, False), (12, False), (5, True)]:
        add(24, dict(w=op(dict(I=2)), f=op(dict(I=5), *(["m"] if blocked else [])),
                     m=op(dict(G=duration), "w", issue="w"), r=op(dict(J=8), "f"),
                     s=op(dict(H=2), "m", "r"), t=op(dict(I=1), "s")))

    for lag in (2, 6):
        add(13, dict(c=op(dict(I=3)), d=op(dict(G=3), "c", issue="c"),
                     a=op(dict(H=6, J=2), "c", ready=4, lag=dict(J=lag)),
                     v=op(dict(I=2), "a", "d")))

    for tail, deadline in [(14, 18), (2, 18), (2, 17)]:
        add(deadline, dict(q=op(dict(I=2)), d=op(dict(I=2), "q"),
                           m=op(dict(G=3), "q", issue="q", ready=9),
                           k=op(dict(G=4), "d", issue="d"), n=op(dict(I=tail), "d"),
                           j=op(dict(H=2), "m", "k")))

    for cap in (10, 11):
        add(10, dict(h=op(dict(H=2)), j=op(dict(J=3), ready=1),
                     i=op(dict(I=2), "h"), x=op(dict(G=2), "i", issue="i"),
                     y=op(dict(H=2), "x", "j")),
            [["host", 4, "h", ["i", "y"]], ["host", 7, "j", ["y"]],
             ["device", 5, "x", ["y"]]], host=cap, device=5)

    add(12, dict(n=op(dict(H=2), ready=2), b=op(dict(I=1), "n"),
                 t=op(dict(G=3), "b", issue="b"), k=op(dict(J=3)),
                 z=op(dict(I=1), "t", "k")),
        [["host", 4, "n", ["t"]], ["host", 4, "k", ["z"]]], host=6)

    for cap in (5, 8):
        add(15, dict(b=op(dict(I=2)), f=op(dict(I=5)), m=op(dict(G=2), "b", issue="b"),
                     r=op(dict(H=6, J=3), "f", lag=dict(J=4)), e=op(dict(J=2), "r", "m"),
                     z=op(dict(I=1), "e")),
            [["host", 4, "b", ["m"]], ["host", 4, "r", ["e"]]], host=cap)

    for forced in (False, True):
        add(7, dict(i=op(dict(I=1)), u=op(dict(I=1), *(["i"] if forced else [])),
                    a=op(dict(G=2), "i", "b", issue="i"), b=op(dict(G=3), "u", issue="u"),
                    l=op(dict(I=2, H=6, J=4), lag=dict(I=1, J=3)),
                    v=op(dict(H=1), "a", "l")))

    for cap in (6, 7):
        add(9, dict(p=op(dict(I=1)), a=op(dict(G=2), "p", issue="p"),
                    q=op(dict(I=3)), b=op(dict(G=2), "q", issue="q"),
                    c=op(dict(H=3), "a"), r=op(dict(J=1), "b"),
                    s=op(dict(I=1), "c", "r")),
            [["device", 4, "a", ["c"]], ["device", 3, "b", ["r"]]], device=cap)

    require(12 <= len(rows) <= 20 and len({r["id"] for r in rows}) == len(rows), "ids")
    return sorted(rows, key=lambda r: r["id"])


def verify():
    raw = (HERE / "cases.json").read_bytes()
    cases = json.loads(raw)
    require(raw == pack(examples()), "unexpected cases or order")
    raw = (HERE / "answers.json").read_bytes()
    answers = json.loads(raw)
    require(raw == pack(answers), "answer encoding")
    for case, submitted in zip(cases, answers, strict=True):
        if submitted is not None:
            validate(case, submitted)
        exact = solve(case)
        require(submitted == exact, f"reference mismatch {case['id']}")
        print(case["id"], "infeasible" if exact is None else validate(case, exact))


if __name__ == "__main__":
    verify()
