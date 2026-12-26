"""Read-only contract checks plus a one-shot predictions writer."""
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import monotonic_ns

HERE = Path(__file__).resolve().parent
MODES = ("joint", "rank", "name")


def require(condition, why):
    if not condition:
        raise ValueError(why)


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode()


def digest(content):
    return sha256(content).hexdigest()


def integer(n, lower=0, upper=36):
    return type(n) is int and lower <= n <= upper


def validate(g):
    require(set(g) == {"id", "limit", "caps", "tasks", "buffers"}, "graph fields")
    require(isinstance(g["id"], str) and g["id"] and integer(g["limit"], 1), "id or limit")
    caps = g["caps"]
    require(set(caps) == {"host", "device"} and
            all(type(x) is int and x > 0 for x in caps.values()), "capacities")
    tasks = g["tasks"]
    require(1 <= len(tasks) <= 7, "size")
    launches = set()
    for n, j in tasks.items():
        require(isinstance(n, str) and n and {"run", "deps"} <= set(j)
                <= {"run", "deps", "lag", "ready", "issue"}, "task")
        w, d, lag = j["run"], j["deps"], j.get("lag", {})
        require(isinstance(d, list) and len(d) == len(set(d)) and set(d) <= tasks.keys(), "deps")
        require(w and all(integer(t, 1) for t in w.values()) and integer(j.get("ready", 0))
                and lag.keys() <= w.keys() and all(integer(t) for t in lag.values()), "times")
        if "issue" in j:
            i = j["issue"]
            require(set(w) == {"G"} and i in d and set(tasks[i]["run"]) == {"I"}
                    and i not in launches, "issue")
            launches.add(i)
        else:
            require(set(w) <= set("IHJ"), "CPU set")

    def ancestors(n, stack=()):
        require(n not in stack, "cycle")
        direct = set(tasks[n]["deps"])
        return direct.union(*(ancestors(i, stack + (n,)) for i in direct))

    parents = {n: ancestors(n) for n in tasks}
    require(type(g["buffers"]) is list, "buffers")
    for p, size, producer, users in g["buffers"]:
        require(p in caps and type(size) is int and size > 0 and producer in tasks
                and type(users) is list and len(set(users)) == len(users)
                and all(producer in parents[u] for u in users), "buffer")


def finish(g, schedule):
    """Reconstruct independently by tick occupancy, then check issue sequence."""
    tasks = g["tasks"]
    require(type(schedule) is dict and schedule.keys() == tasks.keys(), "coverage")
    occupied, start, end, gpu = set(), {}, {}, []
    for n, pair in schedule.items():
        require(type(pair) is list and len(pair) == 2, "entry")
        w, s = pair
        require(w in tasks[n]["run"] and integer(s), "worker or start")
        start[n] = s
        end[n] = s + tasks[n]["run"][w]
        require(end[n] <= g["limit"], "deadline")
        for tick in range(s, end[n]):
            require((w, tick) not in occupied, "collision")
            occupied.add((w, tick))
        if w == "G":
            gpu.append(n)
    for n, task in tasks.items():
        lag = task.get("lag", {}).get(schedule[n][0], 0)
        require(start[n] >= task.get("ready", 0) and start[n] >= lag and
                all(start[n] - end[p] >= lag for p in task["deps"]), "dependencies")
    require(sorted(gpu, key=start.get) ==
            sorted(gpu, key=lambda n: end[tasks[n]["issue"]]), "FIFO")
    remaining = {p: [amount] * g["limit"] for p, amount in g["caps"].items()}
    for p, size, n, users in g["buffers"]:
        for t in range(start[n], max(end[u] for u in [n] + users)):
            remaining[p][t] -= size
            require(remaining[p][t] >= 0, "capacity")
    return max(end.values())


def batch(cases):
    require(12 <= len(cases) <= 20, "population")
    for g in cases:
        validate(g)
    require(len({g["id"] for g in cases}) == len(cases), "duplicate id")
    return encoded([{k: g[k] for k in g if k != "id"} for g in cases])


def execute(mode, payload):
    start = monotonic_ns()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        run = subprocess.run([sys.executable, "-I", "-B", "-S", str(HERE / "policy.py"), mode],
                             input=payload, capture_output=True, timeout=90)
        record = {"exit": run.returncode, "stdout": run.stdout.decode(), "stderr": run.stderr.decode()}
    except subprocess.TimeoutExpired as exc:
        record = {"exit": "timeout", "stdout": (exc.stdout or b"").decode(),
                  "stderr": (exc.stderr or b"").decode()}
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    record.update(wall_ns=monotonic_ns() - start,
                  cpu_us=round((after.ru_utime + after.ru_stime -
                                before.ru_utime - before.ru_stime) * 1e6))
    return record


def predict(case_path, output):
    # For first scoring the coordinator stages only the cases, in a private
    # directory. Open exclusively before attempting any policy, save each return.
    with output.open("xb", buffering=0) as out:
        data = case_path.read_bytes()
        payload = batch(json.loads(data))
        out.write(encoded({"cases": digest(data), "payload": digest(payload),
                           "policy": digest((HERE / "policy.py").read_bytes())}))
        for mode in MODES:
            out.write(encoded({"mode": mode, **execute(mode, payload)}))


def results(graphs, references, predictions):
    require(len(graphs) == len(references), "answer count")
    rows, summary = [], {}
    for i, g in enumerate(graphs):
        ref = references[i]
        best = None if ref is None else finish(g, ref)
        row = {"id": g["id"], "oracle": best}
        for mode in MODES:
            plan = predictions[mode][i]
            if plan is None:
                entry = {"state": ("reject" if best is None else "miss")
                         if mode == "joint" else "abstain"}
            else:
                value = finish(g, plan)
                require(best is not None and value >= best, "reference contradicted")
                entry = {"state": "optimal" if best == value else "slower",
                         "ticks": value, "regret": value - best}
            row[mode] = entry
        rows.append(row)
    for mode in MODES:
        summary[mode] = {s: sum(r[mode]["state"] == s for r in rows)
                         for s in ("optimal", "slower", "reject", "miss", "abstain")}
    separators = [r["id"] for r in rows if r["rank"]["state"] == "slower"
                  and r["joint"]["state"] == "optimal"]
    count = summary["joint"]
    return {"cases": len(rows), "rows": rows, "summary": summary,
            "feasible": sum(r["oracle"] is not None for r in rows),
            "strict_rank_separators": separators,
            "numeric_gate": count["optimal"] + count["reject"] == len(rows) and bool(separators)}


def score(root, recorded, replay=False):
    data = (root / "cases.json").read_bytes()
    graphs = json.loads(data)
    payload = batch(graphs)
    header, *runs = map(json.loads, recorded.read_bytes().splitlines())
    require(header == {"cases": digest(data), "payload": digest(payload),
                       "policy": digest((HERE / "policy.py").read_bytes())}, "commitment")
    outputs = {}
    for mode, row in zip(MODES, runs, strict=True):
        require(row["mode"] == mode and row["exit"] == 0 and not row["stderr"], "run failed")
        if replay:
            check = execute(mode, payload)
            require(check["exit"] == 0 and not check["stderr"] and
                    check["stdout"] == row["stdout"], "replay drift")
        outputs[mode] = json.loads(row["stdout"])
        require(type(outputs[mode]) is list and len(outputs[mode]) == len(graphs), "batch size")
    return results(graphs, json.loads((root / "answers.json").read_bytes()), outputs)


if __name__ == "__main__":
    action, *paths = sys.argv[1:]
    if action == "predict":
        predict(*map(Path, paths))
    elif action == "score":
        sys.stdout.buffer.write(encoded(score(*map(Path, paths))))
    else:
        raise SystemExit("use predict CASES OUT or score CHALLENGE PREDICTIONS")
