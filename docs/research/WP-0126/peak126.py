"""Retrospective peak-token routing on the six frozen WP-0126 pairs."""
from math import exp, fsum, isclose, log
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rescue126 import BLOCK, continuation, need, read, study

RESULTS = "441e96912bff47fef98542b7e8511f260f34d18f7b9dbff47ed821aee150f951"


def peak(values, block=BLOCK):
    # First maximum wins ties. Keep BLOCK in the normalizer.
    token = max((k for k in range(len(values)) if k != block), key=values.__getitem__)
    m = max(values)
    logp = (values[token] - m) - log(fsum(exp(x - m) for x in values))
    return token, logp


def branch(row, arm, logq):
    slot = row["grades"][arm]["slot"]
    ids = read(HERE / f"evidence/output-{slot}.json")["token_ids"]
    events = read(HERE / f"evidence/scores-{slot}.json")["events"]
    n = row["j"] + 1
    event, = [e for e in events if e["position"] == n]
    greedy, values, protected = continuation(event, ids[:n])
    need(not protected and greedy == ids[n], "next token")
    token, logp = peak(values)
    rho = logp - logq
    need(rho <= 1e-12 and (greedy == BLOCK or greedy == token), "peak")
    print(f"  {arm} p {exp(logp):.7f} concentration {exp(rho):.7f}",
          f"peak {token} emitted {ids[n]} match {token == ids[n]}")
    return logp, rho


def replay(row, selection):
    case = row["case"]
    choices = dict(I="I", S=row["soft"], V=row["veto"], P=row["pick"], K="I")
    if row["eligible"]:
        print(case, "fork", row["j"], "lead", row["lead"])
        (l, a), (i, b) = [branch(row, arm, selection["logq_" + arm.lower()]) for arm in "LI"]
        gap = fsum((row["lead"], l, -i))
        need(isclose(gap, fsum((selection["gap"], a, -b)), abs_tol=1e-12, rel_tol=0),
             "concentration identity")
        choices["K"] = "L" if gap > 0 else "I"
        print(f"  S gap {selection['gap']:+.6f} K gap {gap:+.6f} K/S/V/P",
              "".join(choices[c] for c in "KSVP"))
    else:
        print(case, row["reason"], "defer to I")
    return choices


def summarize(label, pairs):
    n = len(pairs)
    print(label, "K differs from", {a: [r["case"] for r, c in pairs if c["K"] != c[a]]
                                      for a in "SVPI"})
    for arm in "ISKVP":
        grades = [r["grades"][c[arm]] for r, c in pairs]
        work = "I" if arm == "I" else "LI"
        decode = sum(r["grades"][b]["count"] for r, _ in pairs for b in work)
        gains, losses = [[(r["case"], p) for r, c in pairs for p in r[key][c[arm]]]
                         for key in ("gains", "losses")]
        print(arm, f"orders {sum(g['ids'] for g in grades)}/{6*n}",
              f"lines {sum(g['lines'] for g in grades)}/{18*n}",
              f"pages {sum(sum(g['pages']) for g in grades)}/{3*n}",
              f"windows {sum(g['passed'] for g in grades)}/{n}",
              "prompts", n*len(work), "forwards", decode, "vs I gained", gains, "lost", losses)


def main():
    # Constructed four-token probabilities, BLOCK at index 0.
    l = list(map(log, (.60, .39, .008, .002)))
    i = list(map(log, (.10, .34, .30, .26)))
    s = .125 + log(.40/.90)
    k = .125 + peak(l, 0)[1] - peak(i, 0)[1]
    need(s < 0 < k and max(l) == l[0] and max(i) != i[0], "counterexample")
    print(f"constructed S {s:+.6f} K {k:+.6f}")
    data = read(HERE.parents[1] / "coordination/WP-0126/results.json", RESULTS)
    records = study("WP-0126")
    need([r["case"] for r in records] == "y404 y424 y444 y464 offset prior".split(), "schedule")
    pairs = [(r, replay(r, data["selections"][r["case"]])) for r in records]
    summarize("challenges", pairs[:4])
    summarize("offset", pairs[4:5])
    summarize("prior", pairs[5:])


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit("usage: peak126.py")
    main()
