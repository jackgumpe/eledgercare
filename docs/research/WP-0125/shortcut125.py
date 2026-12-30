"""Account for serial P on frozen valid pairs. Lowercase denotes a prefix only."""
from hashlib import sha256
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claims125 import BLOCK, CASES, CO, E, PAGE, audit, read
from predict125 import N, decide


def protected(event):
    g, d = event["guard"], event["decision"]
    return (g["marker_cum"] > 3 or g["page_len"] >= 20000 or bool(d["blocked"])
            or d["choice"] != d["native"] or d["choice"] in (0, 1, PAGE, 128829))


def schedule(supported, left, right, decide_pair):
    """No output length, suffix, page truth or window identity enters here."""
    if not supported:
        return "I", "I"
    if protected(left) or left["decision"]["choice"] == BLOCK:
        return "I", "lI"
    # Keep complete L privately, then run I through its own guarded follow score.
    if protected(right) or decide_pair() == "I":
        return "I", "LI"
    return "L", "Li"


def cost(plan, j, lengths):
    return len(plan), sum(lengths[s] if s.isupper() else j+1 for s in plan)


def replay():
    data = read(CO / "results.json")
    grades = {(r["case"], r["arm"]): r["pages"] for r in data["results"]}
    totals = {}
    for t, case in enumerate(CASES):
        out, traces, lengths, hashes = {}, {}, {}, {}
        for k, arm in enumerate("LI", 3*t):
            path = E / f"output-{k}.json"
            o, tr = read(path), read(E / f"scores-{k}.json")
            out[arm], traces[arm] = o, tr
            hashes[arm] = sha256(path.read_bytes()).hexdigest()
            lengths[arm] = len(o["token_ids"])
            assert o["case"] == case and tr["arm"] == arm and o["stop"] == "stop"
            assert tr["calls"] == lengths[arm]+1 and not tr["discarded"]
        selection = read(E / f"trial-{3*t+1}.json")["selection"]
        assert selection == data["selections"][case]
        audit(out, traces, selection)  # P independently reconstructed from observed vectors.
        j = selection["j"]
        ids = out["L"]["token_ids"]
        mismatch = [k for k in range(34) if ids[36+k] != ids[162+k]]
        # 34-token suffix of Maple before 196 versus all earlier successors.
        earlier = [k for k in range(34, 196) if ids[k-34:k] == ids[162:196]]
        lefts = [int(p.split("<BLOCK>")[3].split("[")[1].split(",")[0])
                 for p in out["L"]["raw"].split("<PAGE>")[1:3]]
        if j is None:
            assert mismatch == [32] and not earlier and ids[196] == 223
            assert lefts == [41, 214 if case == "offset" else 40]
            assert not traces["L"]["events"] and not traces["I"]["events"]
            chosen, plan = schedule(False, None, None, None)
            why = "no repeat"
        else:
            assert j == 196 and not mismatch and earlier == [70] and ids[70] == 223
            (l, u), (i, v) = (traces[s]["events"] for s in "LI")
            assert l["earlier"] == earlier and l["decision"]["blocked"] == [223]
            assert l["decision"]["free"] == 223 and u["guard"] == v["guard"]
            assert not protected(u) and not protected(v)
            x, y = ids[j], out["I"]["token_ids"][j]
            assert (x, y) in ((262, 262), (201, 262)) and i["parts"]["262"] == "  "
            chosen, plan = schedule(x != y, u, v, lambda: selection["pick"])
            assert chosen == selection["pick"] and hashes[chosen] == selection["selected"]
            why = f"{x}/{y} -> {ids[j+1]}/{out['I']['token_ids'][j+1]}"
        if plan == "I":
            assert out["L"]["raw"] == out["I"]["raw"] and ids == out["I"]["token_ids"]
        assert plan == ("lI" if case in ("inset_far", "prior") else "I")
        assert selection["pick"] == "I" and selection["selected"] == hashes["I"]
        assert all(p["passed"] for p in grades[case, "I"])
        maple = grades[case, "L"][1]
        if plan == "lI":
            assert maple["failure"] == "malformed token" and not maple["geometry"]["ok"]
            assert re.search(r"<BLOCK>text\[(\d+),\n<BLOCK>text\[\1,", out["L"]["raw"])
        else:
            assert maple["passed"]
        work = [cost(p, j, lengths) for p in ("I", "LI", plan)]
        print(case, lefts, why, plan, work)
        group = "challenges" if t < 4 else case
        total = totals.setdefault(group, [0]*6)
        for k, n in enumerate(n for pair in work for n in pair):
            total[k] += n
    assert totals == {"challenges": [4, 1513, 8, 3032, 5, 1710],
                      "offset": [1, 378, 2, 756, 1, 378], "prior": [1, 378, 2, 762, 2, 575]}
    print("I, buffered, serial (prompts, forwards)", totals)


def controls():
    def event(top):
        return dict(guard=dict(marker_cum=2, page_len=70),
                    decision=dict(choice=top, native=top, blocked=[]))

    def unreachable():
        raise AssertionError("unneeded score")

    ok, block, page = map(event, (8778, BLOCK, PAGE))
    assert schedule(False, None, None, unreachable) == ("I", "I")
    assert schedule(True, block, None, unreachable) == ("I", "lI")
    assert schedule(True, page, block, unreachable) == ("I", "lI")
    assert schedule(True, ok, page, unreachable) == ("I", "LI")
    forced, repeat, edit = (event(8778) for _ in range(3))
    forced["guard"]["page_len"] = 20000
    repeat["decision"]["blocked"] = [223]
    edit["decision"]["native"] = 377
    for protected_next in (forced, repeat, edit):
        assert schedule(True, protected_next, ok, unreachable) == ("I", "lI")
        assert schedule(True, ok, protected_next, unreachable) == ("I", "LI")

    # Identical first logits and surviving L vector. I alone decides which side wins.
    values = [-1000.0]*N
    values[1], values[8778], values[BLOCK] = -float("inf"), 0.0, -0.01
    for other, score, expected in ((block, 1.0, ("L", "Li")), (ok, -10.0, ("I", "LI"))):
        w = values.copy()
        w[BLOCK] = score
        decision = decide(0.125, 0, values, w)
        assert (decision["top_l"], decision["top_i"]) == (8778, other["decision"]["choice"])
        assert schedule(True, ok, other, lambda: decision["pick"]) == expected
    print("Protected and adversarial scheduling checks passed")


if __name__ == "__main__":
    replay()
    controls()
