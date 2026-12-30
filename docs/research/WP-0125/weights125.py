"""Retrospective routing over the two fixed outputs. No model, scorer or runtime."""
from decimal import Decimal as D, localcontext
from hashlib import sha256
from math import isclose
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from claims125 import BLOCK, CASES, CO, E, audit, partition, read, vector

NAMES = ("S", "S1.5", "S2", "P", "VL", "VI")


def routes(lead, left, right):
    (a, ql), (b, qi) = left, right
    penalty = (qi / ql).ln()
    soft = ["L" if lead > w * penalty else "I" for w in (1, D("1.5"), 2)]
    p = "I" if a == BLOCK else "L" if b == BLOCK else soft[0]
    vl = "L" if a != BLOCK else "I"
    vi = "L" if a != BLOCK and b == BLOCK else "I"
    if a != BLOCK and b != BLOCK:
        assert min(ql, qi) >= D("0.5") and (lead <= D(2).ln() or p == "L")
    return "".join([*soft, p, vl, vi])


def observed(label, left, right, selection=None):
    (f, l), (b, i) = left["events"], right["events"]
    assert f["raw"] == b["raw"] and f["prefix"] == b["prefix"]
    assert f["position"] == b["position"] == 196 and l["position"] == i["position"] == 197
    assert (f["decision"]["choice"], b["decision"]["choice"]) == (201, 262)
    z = vector(f)
    lead = D(z[201]) - D(z[262])
    x, y = partition(l), partition(i)
    penalty = (y[1]/x[1]).ln()
    assert lead > 0 and penalty > 0 and x[0] == BLOCK and y[0] != BLOCK
    actions = routes(lead, x, y)
    if selection:
        assert (actions[0], actions[3]) == (selection["soft"], selection["pick"])
        assert isclose(float(lead - penalty), selection["gap"], rel_tol=1e-14)
    print(label, f"{lead:.4f} {x[1]:.7f} {y[1]:.7f} {lead-penalty:+.6f} {lead/penalty:.9f}", actions)
    return actions, (lead, x, y)


def archive():
    old = HERE.parent / "WP-0124/evidence"
    pins = {HERE.parents[2] / name: digest for digest, name in
            (line.split("  ", 1) for line in (CO / "offline-inputs.sha256").read_text().splitlines())}
    for j in (0, 3, 6, 9, 15):
        paths = (old / f"abort-{j}-0.json", old / f"scores-{j+1}.json")
        assert all(sha256(p.read_bytes()).hexdigest() == pins[p] for p in paths)
        left, right = map(read, paths)
        assert left["alert"]["candidate"] == right["events"][0]["comparison"]["candidate"]
        _, pair = observed("124 "+CASES[j//3], left, right)
    return pair  # historical control


def current(prior):
    path = CO / "results.json"
    assert sha256(path.read_bytes()).hexdigest() == "d058648b7fec3b007d0edab37801eec3a0c2d7f4baf36f876dbabde33e0aac45"
    data = read(path)
    grades = {(r["case"], r["arm"]): r for r in data["summary"]}
    picks = {}
    for j, case in enumerate(CASES):
        out, tr = ({a: read(E / f"{kind}-{3*j+k}.json") for k, a in enumerate("LI")}
                   for kind in ("output", "scores"))
        sel = read(E / f"trial-{3*j+1}.json")["selection"]
        assert sel == data["selections"][case]
        audit(out, tr, sel)  # independently check the recorded pairing and guard domain
        if sel["reason"] in ("no_fork", "same"):
            assert out["L"]["token_ids"] == out["I"]["token_ids"]
            picks[case] = "I" * len(NAMES)
            print("125", case, sel["reason"], picks[case])
        else:
            picks[case], pair = observed("125 "+case, tr["L"], tr["I"], sel)
            if case == "prior":
                assert pair == prior
        assert grades[case, "I"]["pages"] == [True]*3
    for name, group in (("challenges", CASES[:4]), ("offset", CASES[4:5]), ("prior", CASES[5:])):
        totals = []
        for k in range(len(NAMES)):
            rows = [grades[c, picks[c][k]] for c in group]
            totals.append(f"{sum(r['ids'] for r in rows)}/{sum(sum(r['pages']) for r in rows)}/{sum(r['passed'] for r in rows)}")
        print(name, "orders/pages/windows", *totals)


def controls():
    def branch(block, *others):
        winner = BLOCK if block > max(others) else 19  # first other is the leading digit
        return winner, D(sum(others))/D(block + sum(others))

    # BLOCK wins left despite more total non-block mass. No nonnegative weight repairs S.
    l, i = branch(40, 30, 30), branch(45, 55)
    assert l[1] > i[1] and routes(D(1), l, i) == "LLLIII"
    # Two decimal winners. Above ln 2, P must keep L. Below it either choice is possible.
    l, i = branch(49, 51), branch(1, 99)
    assert routes(D(1), l, i) == "LLILLI"
    assert routes(D("0.3"), l, i) == "IIIILI"
    assert routes(D("0.3"), i, l) == "LLLLLI"
    print("constructed spread, both quiet above bound and both choices below bound passed")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 60
        print("packet case lead qL qI gap crossing", *NAMES)
        current(archive())
        controls()
