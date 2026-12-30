"""Offline paired evidence and adversarial tapes. No native decoder or cache."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claims124 import BLOCK, CO, E, read, same_first


def select(default, observe):
    """A branch can be observed once. Retain its state for a double alarm."""
    if not observe(default):
        return default
    other = "b" if default == "f" else "f"
    return default if observe(other) else other


def test_pair(alarms, j=196):
    # First decision and alternative are already certified. No page truth here.
    results = []
    for default in "fb":
        visited = []

        def observe(token):
            assert token not in visited
            visited.append(token)
            return alarms[token]

        winner = select(default, observe)
        second = int(alarms[default])
        double = int(all(alarms.values()))
        assert len(visited) == 1 + second and winner in visited
        length = j + 2
        fresh = length * (1 + second + double)
        isolated = length - 1 + len(visited)
        results.append((winner, fresh, isolated))
    return results


def archive():
    summary = read(CO / "results.json")["summary"]
    assert len(summary) == 18
    for t, case in enumerate(("near", "far", "inset_near", "inset_far", "offset", "prior")):
        n = 3*t
        g, i, a = summary[n:n+3]
        assert [(r["case"], r["arm"]) for r in (g, i, a)] == [(case, k) for k in "GIA"]
        assert g["pages"] == i["pages"] == [True]*3
        assert a["pages"] == [True, t not in (0, 2), True]
        gt, it, go, io = (read(E / f"{key}-{slot}.json")
                          for key in ("scores", "output") for slot in (n, n+1))
        paired, fork = same_first(gt, it, go, io)
        assert paired and go["raw"] == io["raw"] and go["token_ids"] == io["token_ids"]
        assert i["extra"] == i["prefills"] == 0
        if case == "offset":
            assert fork is None and not gt["discarded"] and g["extra"] == g["prefills"] == 0
            print(case, "no fork")
            continue
        assert fork["j"] == 196 and fork["available"] and fork["alarm"]
        assert (fork["first"], fork["next"], fork["alternative"]) == (201, BLOCK, 262)
        discard, = gt["discarded"]
        assert discard["calls"] == 198 and len(discard["ids"]) == g["extra"] == 197
        assert g["prefills"] == 1 and gt["alert"] is None
        follow = gt["events"][-1]
        assert follow == it["events"][-1] and follow["position"] == 197
        assert follow["decision"]["choice"] == io["token_ids"][197] != BLOCK
        trials = test_pair(dict(f=fork["alarm"], b=False), fork["j"])
        assert trials == [("b", 396, 199), ("b", 198, 198)]
        print(case, "LF -> block, horizontal ->", io["token_ids"][197], "G discarded 1 + 197")


def adversary():
    # Far Maple. Other edges and all text correct by construction.
    good, wrong, block = (410, 440), (410, 499), (BLOCK, None)

    def valid(tape):
        if tape[0] == BLOCK:
            return False
        top, bottom = (round(1224*q/999, 3) for q in tape)
        return abs(top-502.4) <= 8 and abs(bottom-539.4) <= 8 and 2*(bottom-top) >= 37

    assert good[0] == wrong[0] and valid(good) and not valid(wrong)
    # Expected successes in order I, isolated f-first, horizontal-first.
    for f, b, expected in ((good, block, "011"), (block, good, "111"),
                           (wrong, good, "101"), (good, wrong, "010"),
                           (block, block, "000")):
        tapes = dict(f=f, b=b)
        choices = test_pair({k: v[0] == BLOCK for k, v in tapes.items()})
        result = "".join(str(int(valid(tapes[k]))) for k in ("b", choices[0][0], choices[1][0]))
        assert result == expected
        if f == b == block:
            assert choices == [("f", 594, 199), ("b", 594, 199)]
        print(f, b, "passes", result, "winner/fresh/isolated", choices)


if __name__ == "__main__":
    archive()
    adversary()
