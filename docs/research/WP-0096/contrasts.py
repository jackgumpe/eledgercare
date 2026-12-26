"""Post-opening family audit. Never used by a candidate or a decision rule."""
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from challenge import oracle
import judge


def examine():
    evidence = HERE / "evidence"
    challenge = HERE / "challenge"
    header, *raw = map(json.loads, (evidence / "predictions.jsonl").read_bytes().splitlines())
    plans = {row["mode"]: json.loads(row["stdout"]) for row in raw}
    graphs = json.loads((challenge / "cases.json").read_bytes())
    tests = json.loads((evidence / "scores.json").read_bytes())
    judge.require(tests == judge.score(challenge, evidence / "predictions.jsonl")
                  and tests["numeric_gate"], "scores")
    index = {g["id"][:4]: i for i, g in enumerate(graphs)}
    judge.require(len(index) == len(graphs) == 19, "case identity")

    def witness(key, mode="joint"):
        return plans[mode][index[key]]

    def optimum(case):
        plan = oracle.solve(case)
        return oracle.validate(case, plan) if plan is not None else None

    def graph(key):
        return deepcopy(graphs[index[key]])

    def pair(keys, field, values):
        # Remove exactly one differing number. All other model inputs must match.
        common = None
        for key, expected in zip(keys, values, strict=True):
            g = graph(key)
            del g["id"]
            target = g
            for k in field[:-1]:
                target = target[k]
            judge.require(target.pop(field[-1]) == expected, "single change")
            if common is not None:
                judge.require(common == g, "other factor changed")
            common = g

    for i, g in enumerate(graphs):
        for mode in judge.MODES:
            plan = plans[mode][i]
            if plan is not None:
                judge.require(oracle.validate(g, plan) == judge.finish(g, plan), "validators disagree")
        minimum = tests["rows"][i]["oracle"]
        if minimum is not None:
            shorter = dict(g, limit=minimum - 1)
            judge.require(optimum(shorter) is None, "better schedule")

    order = ("d80e", "c774", "20b7", "9ca2")
    pair(order, ("tasks", "m", "run", "G"), (5, 8, 9, 12))
    for key, expected in zip(order, ((18, 16), (18, 18), (18, 19), (18, 22)), strict=True):
        scores = []
        for earlier, later in ("wf", "fw"):
            g = graph(key)
            g["tasks"][later]["deps"].append(earlier)
            scores.append(optimum(g))
        p = witness(key)
        chosen = int(p["f"][1] < p["w"][1])
        judge.require(tuple(scores) == expected and scores[chosen] == min(scores), "issuer order")
        print(key, "forced w-first, f-first", scores, "chosen", "fw"[1-chosen])
    judge.require(witness("20b7", "rank")["f"][1] == 0 and
                  tests["strict_rank_separators"] == [graph("20b7")["id"]], "rank loss")

    pair(("c5cb", "93c2"), ("tasks", "a", "lag", "J"), (2, 6))
    for key, expected in [("c5cb", [12, 9]), ("93c2", [12, 13])]:
        scores = []
        for worker in "HJ":
            g = graph(key)
            a = g["tasks"]["a"]
            a["run"] = {worker: a["run"][worker]}
            if worker == "H":
                a.pop("lag")
            scores.append(optimum(g))
        selected = witness(key)["a"][0]
        judge.require(scores == expected and scores["HJ".index(selected)] == min(scores), "placement")
        print(key, "forced H, J", scores, "chosen", selected)

    pair(("41fd", "a7d6"), ("limit",), (18, 17))
    for key in ("13ad", "41fd"):
        p = witness(key)
        judge.require(p["m"][1] >= 9 and p["k"][1] >= p["m"][1] + 3, "stream order")
    judge.require(witness("13ad")["q"][1] == 0 and witness("13ad")["d"][1] == 2, "fixed issues")
    pair(("0a76", "108f"), ("caps", "host"), (10, 11))
    pair(("6723", "5289"), ("caps", "device"), (6, 7))
    pair(("59bb", "cd03"), ("caps", "host"), (5, 8))
    for key in ("0a76", "6723", "75e5", "a7d6"):
        judge.require(witness(key) is None and optimum(graph(key)) is None, "incorrect rejection")
    judge.require(witness("0861")["k"][1] == 8 and witness("15fa")["f"][1] >= 7
                  and witness("5b2d")["u"][1] < witness("5b2d")["i"][1]
                  and witness("59bb")["r"][0] == "J" and witness("cd03")["r"][0] == "H",
                  "retention, dependency or joint placement")
    print("PASS deadline, stream, both pools, impossible orders and deliberate delay")


if __name__ == "__main__":
    examine()
