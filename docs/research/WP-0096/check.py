"""Public checks. Run from the repository root with python3 -I -B."""
from itertools import product
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import history
import judge
import policy

if not __debug__:
    raise RuntimeError("enable assertions")


def graph(tasks, limit=36, buffers=None):
    return {"id": "public", "limit": limit, "tasks": tasks,
            "buffers": buffers or [], "caps": {"host": 10, "device": 10}}


def task(run, deps="", **fields):
    return dict(run=run, deps=list(deps), **fields)


def bad(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("accepted invalid input")


def branch(ticks):
    return graph({"a": task({"I": 4}), "b": task({"I": 6}),
                  "c": task({"G": ticks}, "a", issue="a"), "d": task({"H": 8}, "b"),
                  "z": task({"I": 2}, "cd")})


def public():
    for ticks, best, rank in [(4, 16, 16), (8, 20, 20), (9, 20, 21), (12, 20, 20)]:
        g = branch(ticks)
        judge.validate(g)
        assert judge.finish(g, policy.joint(g)) == best
        assert judge.finish(g, policy.greedy(g, True)) == rank
    f = graph({"a": task({"I": 2}), "b": task({"I": 2}, "a"),
               "c": task({"G": 2}, "a", issue="a", ready=20),
               "d": task({"G": 6}, "b", issue="b")})
    judge.validate(f)
    for mode in judge.MODES:
        assert judge.finish(f, policy.solve(f, mode)) == 28
    p = policy.joint(f)
    bad(judge.finish, f, {**p, "d": ["G", 4]})
    bad(judge.finish, f, {**p, "c": ["G", 19]})
    bad(judge.finish, f, {**p, "a": ["H", 0]})
    bad(judge.finish, f, {**p, "a": ["I", False]})
    bad(judge.finish, f, {**p, "b": ["I", 1]})
    bad(judge.finish, f, {})
    f["limit"] = 27
    assert policy.joint(f) is None
    m = graph({"a": task({"H": 2}), "b": task({"J": 2}), "c": task({"I": 2}, "a"),
               "z": task({"I": 2}, "bc")}, buffers=[["host", 6, "a", ["c"]],
                                                      ["host", 6, "b", ["z"]]])
    assert judge.finish(m, policy.joint(m)) == 8
    bad(judge.finish, m, dict(a=["H", 0], b=["J", 2], c=["I", 2], z=["I", 4]))
    m["buffers"][0][-1] = ["z"]
    assert policy.joint(m) is None
    m["caps"]["host"] = 12
    assert judge.finish(m, policy.joint(m)) == 6
    m["buffers"][0][0] = "device"
    m["caps"]["host"] = 6
    assert judge.finish(m, policy.joint(m)) == 6
    for lag, worker in [(2, "J"), (6, "H")]:
        g = graph({"u": task({"H": 8, "J": 4}, lag={"J": lag})})
        assert policy.joint(g)["u"][0] == worker
    m["tasks"]["a"]["deps"] = ["z"]
    bad(judge.validate, m)
    bad(judge.validate, graph({"a": task({"G": 1})}))
    h = history.History()
    h.accept(0, 0, None)
    bad(h.accept, 0, 2, 4)
    bad(h.accept, 0, 1, 1)
    bad(h.accept, 0, 0, None)
    bad(history.receive, 1, 2, [0, 2, []])
    bad(history.receive, 1, 2, [1, 1, []])


def enumerate_grid(g):
    # Public test only. Exhaust all integer placements for three-task graphs.
    jobs = g["tasks"]
    choices = [[[w, s] for w, d in j["run"].items() for s in range(g["limit"] - d + 1)]
               for j in jobs.values()]
    best = None
    for plan in product(*choices):
        try:
            cost = judge.finish(g, dict(zip(jobs, plan, strict=True)))
        except ValueError:
            continue
        best = cost if best is None else min(cost, best)
    return best


def crosscheck():
    seed = random.Random(96)
    feasible = 0
    for i in range(128):
        def duration():
            return seed.randint(1, 3)
        a = task({"I": duration()})
        b = task({"I": duration(), "H": duration()}, ready=seed.randrange(3),
                 lag={"H": seed.randrange(3)})
        c = (task({"G": duration()}, "a", issue="a", ready=seed.randrange(4))
             if i % 2 else task({"J": duration()}, "ab"))
        g = graph(dict(a=a, b=b, c=c), limit=seed.randint(3, 6),
                  buffers=[["host", 6, "a", ["c"]], ["host", seed.randint(3, 6), "b", []]])
        judge.validate(g)
        best = enumerate_grid(g)
        witness = policy.joint(g)
        assert (None if witness is None else judge.finish(g, witness)) == best
        for mode in ("rank", "name"):
            p = policy.solve(g, mode)
            if p is not None:
                assert judge.finish(g, p) >= best
        feasible += best is not None
    assert 0 < feasible < 128
    print(f"Public search matched 128 grids ({feasible} feasible).")


if __name__ == "__main__":
    public()
    crosscheck()
    recorded = history.replay()
    print("Saved decisions", recorded["total"], "constructed", recorded["controls"])
    assert recorded["total"]["steps"] == 6121 and recorded["controls"]["masked_steps"] > 0
    print("PASS public checks and host-only replay")
