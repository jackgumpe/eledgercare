#!/usr/bin/env python3
"""Exact finite checks for the two manuscripts.

Paper I  -- "Supervised Post-Training and Output-Fed Final-Block Depth as
             Separately Identified Factors in Autoregressive Field Reading"
Paper II -- "Costed Evidence Acquisition for Printed Ledger Fields"

Every number that a manuscript quotes from a constructed example is recomputed
here.  Rational quantities use fractions.Fraction and are compared exactly;
quantities that involve logarithms or square roots are floats and are compared
to the printed decimal rounding.  The script uses only the Python standard
library and reads no files.  Nothing here is a measurement of any OCR system,
model, GPU or document; all inputs are constructed constants.

Usage:  python -I -S -B finite-checks.py [--json OUT.json]
Exit status 0 means every assertion passed.
"""

import itertools
import json
import math
import sys
from fractions import Fraction as F

RESULTS = {}
CHECKS = [0]


def check(cond, label):
    CHECKS[0] += 1
    if not cond:
        raise AssertionError("check failed: " + label)


def fr(x):
    """Render a Fraction (or tuple of Fractions) as a string."""
    if isinstance(x, (tuple, list)):
        return "(" + ", ".join(fr(v) for v in x) + ")"
    if isinstance(x, F):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return str(x)


def r4(x):
    return float(f"{x:.4f}")


# ---------------------------------------------------------------------------
# Paper I.  A two-dimensional toy decoder whose final block can be repeated.
# ---------------------------------------------------------------------------
TOK = ["1", "7", "|"]           # vocabulary indices 0, 1, 2; tie order 0 < 1 < 2
W = ((F(1), F(0)), (F(0), F(1)), (F(-1), F(-1)))       # head rows w_1, w_7, w_|
U = ((F(-1, 2), F(1)), (F(1, 2), F(1, 2)))             # block mixing matrix
EMB = {0: (F(0), F(2)), 1: (F(3), F(1))}                # e("1"), e("7")
C0 = (F(1), F(3))                                       # prompt cache entry
DOCS = {
    "A": {"gold": "17", "p": [(F(2), F(-2)), (F(2), F(-1)), (F(-4), F(-4))]},
    "B": {"gold": "71", "p": [(F(0), F(3)), (F(0), F(-2)), (F(-4), F(-4))]},
    "C": {"gold": "17", "p": [(F(3), F(1)), (F(2), F(-3)), (F(-4), F(-4))]},
}
TAU = F(1)       # posting gate: post iff every field-step margin >= TAU
CAP = 4          # at most four decoding steps per field


def vadd(*vs):
    return (sum((v[0] for v in vs), F(0)), sum((v[1] for v in vs), F(0)))


def vscale(c, v):
    return (c * v[0], c * v[1])


def matvec(M, x):
    return (M[0][0] * x[0] + M[0][1] * x[1], M[1][0] * x[0] + M[1][1] * x[1])


def block(x, cache):
    """B(x; C) = x + U x + (sum(C) + x) / (|C| + 1)."""
    mean = vscale(F(1, len(cache) + 1), vadd(*(list(cache) + [x])))
    return vadd(x, matvec(U, x), mean)


def head(h):
    return [W[k][0] * h[0] + W[k][1] * h[1] for k in range(3)]


def winner(s, allowed):
    """First index (in tie order) among the maximisers on the allowed set."""
    best = None
    for k in allowed:          # allowed is listed in tie order
        if best is None or s[k] > s[best]:
            best = k
    margin = min(s[best] - s[k] for k in allowed if k != best)
    return best, margin


def run_field(doc, arm, P=frozenset({1}), forced=None, trace=False):
    """Decode one field.  arm in {stock, dup, k1, bugdup}.

    stock : one final-block call per step, commit kappa = input a_t.
    dup   : two private calls on the same input; commit the first branch.
    k1    : at t in P, h0 = B(a_t; C), h1 = B(h0; C); read h1, commit kappa = h0.
    bugdup: like dup but both branches append to one shared cache (a defect).
    forced: optional token list; if given, the committed token at step t is
            forced[t-1] (teacher forcing along the arm's own linked state).
    Returns (string, terminated, margins, steps, cache_lengths, winners).
    """
    p = DOCS[doc]["p"] if isinstance(doc, str) else doc
    cache = [C0]
    prev = None
    out, margins, steps, lens, wins = [], [], [], [], []
    calls = 0
    for t in range(1, CAP + 1):
        pt = p[min(t, len(p)) - 1]
        a = vadd(pt, EMB[prev]) if prev is not None else pt
        allowed = [0, 1] if t == 1 else [0, 1, 2]
        h0 = block(a, cache)
        calls += 1
        if arm == "k1" and t in P:
            h = block(h0, cache)
            calls += 1
            kappa = [h0]
        elif arm in ("dup", "bugdup") and t in P:
            h_dup = block(a, list(cache))
            calls += 1
            check(h_dup == h0, "duplicate branch equals stock branch")
            h = h0
            kappa = [a] if arm == "dup" else [a, a]
        else:
            h = h0
            kappa = [a]
        s = head(h)
        y, m = winner(s, allowed)
        wins.append(y)
        margins.append(m)
        if trace:
            steps.append({"t": t, "a": fr(a), "h0": fr(h0), "h": fr(h), "scores": fr(tuple(s)),
                          "winner": TOK[y], "margin": fr(m), "committed_kappa": [fr(k) for k in kappa]})
        if forced is not None and t <= len(forced):
            y = forced[t - 1]
        cache = cache + kappa
        lens.append(len(cache))
        if y == 2:
            return "".join(out), True, margins, steps, lens, wins, calls
        out.append(TOK[y])
        prev = y
    return "".join(out), False, margins, steps, lens, wins, calls


def paper1_toy():
    res = {}
    expected = {
        "A": {"stock": ("11", [F(2), F(1, 2), F(25, 2)]), "k1": ("17", [F(3, 4), F(1, 6), F(87, 8)]),
              "bugdup": ("11", None)},
        "B": {"stock": ("71", [F(4), F(1, 6), F(49, 4)]), "k1": ("77", [F(27, 4), F(1, 6), F(57, 8)]),
              "bugdup": ("77", None)},
        "C": {"stock": ("71", [F(1, 2), F(10, 3), F(21, 2)]), "k1": ("71", [F(15, 4), F(5, 2), F(35, 4)]),
              "bugdup": ("71", None)},
    }
    for d in DOCS:
        res[d] = {"gold": DOCS[d]["gold"]}
        for arm in ("stock", "dup", "k1", "bugdup"):
            s, term, mg, steps, lens, wins, calls = run_field(d, arm, trace=True)
            check(term, f"{d}/{arm} terminates with the delimiter")
            gate = min(mg) >= TAU
            res[d][arm] = {"field": s, "margins": [fr(m) for m in mg], "posted": gate,
                           "exact": s == DOCS[d]["gold"], "cache_lengths": lens,
                           "final_block_calls": calls, "steps": steps}
        for arm in ("stock", "k1"):
            check(res[d][arm]["field"] == expected[d][arm][0], f"{d}/{arm} field")
            check([F(x) for x in res[d][arm]["margins"]] == expected[d][arm][1], f"{d}/{arm} margins")
        check(res[d]["bugdup"]["field"] == expected[d]["bugdup"][0], f"{d}/bugdup field")
        check(res[d]["dup"]["field"] == res[d]["stock"]["field"], f"{d} duplicate equals stock")
        check(res[d]["dup"]["margins"] == res[d]["stock"]["margins"], f"{d} duplicate margins equal stock")
        check(res[d]["stock"]["cache_lengths"] == [2, 3, 4], f"{d} stock cache lengths")
        check(res[d]["bugdup"]["cache_lengths"][0] == 3, f"{d} defective duplicate double-appends")
        check(res[d]["stock"]["final_block_calls"] == 3 and res[d]["dup"]["final_block_calls"] == 4
              and res[d]["k1"]["final_block_calls"] == 4, f"{d} physical final-block calls 3/4/4")
    # Document A, step 1 and step 2 hand arithmetic.
    sA = res["A"]["stock"]["steps"]
    kA = res["A"]["k1"]["steps"]
    check(sA[0]["h0"] == "(1/2, -3/2)" and kA[0]["h"] == "(-1/2, -5/4)", "A step-1 hidden states")
    check(sA[1]["h"] == "(11/3, 19/6)" and kA[1]["h"] == "(19/6, 10/3)", "A step-2 hidden states")
    # Change-of-winner arithmetic at A step 2: relative gain of "7" over "1".
    d7 = F(10, 3) - F(19, 6)
    d1 = F(19, 6) - F(11, 3)
    check(d7 - d1 == F(2, 3), "A step-2 relative movement 2/3")
    check(F(11, 3) - F(19, 6) == F(1, 2), "A step-2 stock lead 1/2")
    res["A_step2_relative_gain"] = fr(d7 - d1)
    # Posting outcomes with gate tau = 1.
    check(res["C"]["stock"]["posted"] is False and res["C"]["k1"]["posted"] is True, "C gate flips")
    check(res["C"]["k1"]["exact"] is False, "C repeat posts a wrong value")
    check(res["A"]["stock"]["posted"] is False and res["A"]["k1"]["posted"] is False, "A not posted at tau=1")
    check(res["B"]["stock"]["posted"] is False, "B stock not posted at tau=1 (margin 1/6)")
    return res


def paper1_forced_characterisation():
    """Exact-field iff the arm's own linked-state winners equal the gold path."""
    vals = [F(k) for k in range(-3, 4)]
    p3 = (F(-4), F(-4))
    n = agree_first_differ_field = equal_first_margin_sign = 0
    mismatch = 0
    rec = reg = 0
    for a1, a2, b1, b2 in itertools.product(vals, repeat=4):
        doc = [(a1, a2), (b1, b2), p3]
        n += 1
        outs = {}
        for arm in ("stock", "k1"):
            s, term, mg, _, _, wins, _ = run_field(doc, arm)
            outs[arm] = (s, term, wins)
            for gold in ("11", "17", "71", "77"):
                path = [TOK.index(c) for c in gold] + [2]
                _, _, _, _, _, fw, _ = run_field(doc, arm, forced=path)
                crit = len(fw) >= len(path) and all(fw[i] == path[i] for i in range(len(path)))
                exact = term and s == gold
                if crit != exact:
                    mismatch += 1
        if outs["stock"][2][0] == outs["k1"][2][0] and outs["stock"][0] != outs["k1"][0]:
            agree_first_differ_field += 1
    check(mismatch == 0, "forced-path characterisation agrees with free running")
    return {"documents": n, "gold_strings_per_document": 4, "arms": 2,
            "characterisation_mismatches": mismatch,
            "first_token_agrees_but_field_differs": agree_first_differ_field}


def paper1_change_of_winner():
    """Exhaustive check of Theorem (change of winner) on a 3-token allowed set."""
    grid_s = [F(k, 2) for k in range(0, 5)]
    grid_d = [F(k, 2) for k in range(-2, 3)]
    cases = changed = violations = stab_viol = boundary_changes = 0
    for s in itertools.product(grid_s, repeat=3):
        a, _ = winner(list(s), [0, 1, 2])
        for d in itertools.product(grid_d, repeat=3):
            cases += 1
            s2 = [s[k] + d[k] for k in range(3)]
            j, _ = winner(s2, [0, 1, 2])
            if j != a:
                changed += 1
                mj = s[a] - s[j]
                need = (d[j] - d[a] > mj) if a < j else (d[j] - d[a] >= mj)
                if not need:
                    violations += 1
            eps = max(abs(x) for x in d)
            m = min(s[a] - s[k] for k in range(3) if k != a)
            if m > 2 * eps and j != a:
                stab_viol += 1
            if m == 2 * eps and eps > 0 and j != a:
                boundary_changes += 1
                check(j < a, "a boundary change goes to an earlier-ordered rival")
    check(violations == 0 and stab_viol == 0, "change-of-winner theorem on grid")
    check(boundary_changes > 0, "the m = 2 eps boundary is attained")
    # The named boundary example: s = (1, 2) on {0, 1}, eps = 1/2.
    j, _ = winner([F(1) + F(1, 2), F(2) - F(1, 2)], [0, 1])
    check(j == 0, "tie at the boundary resolves to the earlier index")
    return {"cases": cases, "winner_changes": changed, "necessary_condition_violations": violations,
            "stability_violations": stab_viol, "boundary_changes_at_m_eq_2eps": boundary_changes}


def paper1_teacher_forcing():
    """Teacher-forced likelihood can rise while greedy exactness is lost."""
    before = (F(11, 20), F(3, 5))     # P(z1 | prefix), P(z2 | prefix, z1)
    after = (F(49, 100), F(99, 100))
    pb, pa = before[0] * before[1], after[0] * after[1]
    check(pb == F(33, 100) and pa == F(4851, 10000) and pa > pb, "gold-path probability rises")
    nll_b, nll_a = -math.log(pb), -math.log(pa)
    check(r4(nll_b) == 1.1087 and r4(nll_a) == 0.7234, "teacher-forced NLL values")
    # Greedy exactness requires the gold token to be the arg max at each step.
    exact_b = before[0] > F(1, 2) and before[1] > F(1, 2)
    exact_a = after[0] > F(1, 2) and after[1] > F(1, 2)
    check(exact_b and not exact_a, "greedy exactness lost")
    # Tokenisation ambiguity: gold string "17" with encodings ("17") and ("1","7").
    p_first = {"17": F(2, 5), "1": F(3, 5)}
    p_second_given_1 = {"7": F(9, 10), "1": F(1, 10)}
    greedy = "1" + max(p_second_given_1, key=p_second_given_1.get)
    check(greedy == "17", "non-canonical path is string-exact")
    check(p_first["17"] < p_first["1"], "canonical first token is not the arg max")
    return {"before_gold_path_probability": fr(pb), "after_gold_path_probability": fr(pa),
            "before_nll": r4(nll_b), "after_nll": r4(nll_a),
            "greedy_exact_before": exact_b, "greedy_exact_after": exact_a,
            "tokenisation": {"P('17')": fr(p_first["17"]), "P('1')": fr(p_first["1"]),
                              "P('7'|'1')": fr(p_second_given_1["7"]),
                              "canonical_path_prob": fr(p_first["17"]),
                              "noncanonical_path_prob": fr(p_first["1"] * p_second_given_1["7"]),
                              "greedy_string": greedy}}


def paper1_f07():
    """Recorded stock margins at the five predicted positions of one development field."""
    margins = [F(87, 8), F(243, 16), F(217, 16), F(123, 8), F(111, 8)]   # 10.875 ... 13.875
    check([float(m) for m in margins] == [10.875, 15.1875, 13.5625, 15.375, 13.875], "F07 margins")
    top = [F(28), F(31), F(223, 8), F(40), F(25)]
    nxt = [F(137, 8), F(253, 16), F(229, 16), F(197, 8), F(89, 8)]
    check(all(top[i] - nxt[i] == margins[i] for i in range(5)), "F07 top minus next")
    mmin = min(margins)
    return {"margins": [float(m) for m in margins], "min_margin": float(mmin),
            "half_min_margin": float(mmin / 2), "extra_final_block_calls_if_repeated_at_all_five": 5,
            "eligible_recoveries": 0}


def hoeffding_half_width(m, alpha, value_range=2.0):
    return value_range * math.sqrt(math.log(2 / alpha) / (2 * m))


def families_needed(t, alpha, value_range=2.0):
    return math.ceil(value_range ** 2 * math.log(2 / alpha) / (2 * t * t))


def sign_tail(r, d):
    return F(sum(math.comb(d, k) for k in range(r, d + 1)), 2 ** d)


def critical_r(d, alpha):
    for r in range(0, d + 2):
        if sign_tail(r, d) <= alpha:
            return r
    return d + 1


def paper_inference():
    out = {}
    out["hw_m4_a05"] = r4(hoeffding_half_width(4, 0.05))
    out["hw_m60_a05"] = r4(hoeffding_half_width(60, 0.05))
    out["hw_m400_a05"] = r4(hoeffding_half_width(400, 0.05))
    out["hw_m400_a0125"] = r4(hoeffding_half_width(400, 0.0125))
    out["m_for_005_a05"] = families_needed(0.05, 0.05)
    out["m_for_005_a0125"] = families_needed(0.05, 0.0125)
    out["m_for_001_a05"] = families_needed(0.01, 0.05)
    check(out["hw_m4_a05"] == 1.3581, "Hoeffding m=4")
    check(out["hw_m60_a05"] == 0.3507, "Hoeffding m=60")
    check(out["hw_m400_a05"] == 0.1358, "Hoeffding m=400")
    check(out["hw_m400_a0125"] == 0.1593, "Hoeffding m=400 Bonferroni k=4")
    check(out["m_for_005_a05"] == 2952 and out["m_for_005_a0125"] == 4061 and out["m_for_001_a05"] == 73778,
          "families needed")
    # Unequal sizes: effective number of families 1 / sum w_f^2.
    sizes = [1, 2, 3, 6]
    N = sum(sizes)
    w = [F(n, N) for n in sizes]
    s2 = sum(x * x for x in w)
    check(s2 == F(25, 72), "sum of squared size weights")
    out["size_weights"] = [fr(x) for x in w]
    out["sum_w2"] = fr(s2)
    out["m_eff"] = fr(1 / s2)
    # Validation selection optimism with M candidates on n_v families (range 1).
    M, nv, a = 10, 200, 0.05
    t = math.sqrt(math.log(2 * M / a) / (2 * nv))
    out["selection_M10_nv200"] = r4(t)
    check(r4(t) == 0.1224, "selection optimism")
    # Sign test on discordant families.
    check(sign_tail(7, 8) == F(9, 256), "sign tail 7 of 8")
    check(sign_tail(3, 4) == F(5, 16), "sign tail 3 of 4")
    out["sign_tail_7_of_8"] = fr(sign_tail(7, 8))
    out["sign_tail_3_of_4"] = fr(sign_tail(3, 4))
    out["critical_r"] = {d: critical_r(d, F(1, 20)) for d in range(1, 13)}
    check(out["critical_r"][5] == 5 and out["critical_r"][4] == 5 and out["critical_r"][10] == 9,
          "critical values")
    # Planning calculation: m families, discordance d, recovery share rho.
    def power(m, dprob, rho, alpha=F(1, 20)):
        tot = 0.0
        for D in range(0, m + 1):
            pD = math.comb(m, D) * dprob ** D * (1 - dprob) ** (m - D)
            r = critical_r(D, alpha)
            if r > D:
                continue
            pR = sum(math.comb(D, k) * rho ** k * (1 - rho) ** (D - k) for k in range(r, D + 1))
            tot += pD * pR
        return tot
    out["power_m100_d010_rho080"] = r4(power(100, 0.10, 0.80))
    out["power_m200_d010_rho080"] = r4(power(200, 0.10, 0.80))
    out["power_m100_d010_rho050"] = r4(power(100, 0.10, 0.50))
    check(out["power_m100_d010_rho050"] < 0.05, "size under the null is at most alpha")
    return out


def paper_accounting():
    """Constructed 12-field, 4-family paired accounting example (not data)."""
    # outcomes: C = correct post, X = wrong post (critical), A = abstain, Fl = failure
    fam = {
        "f1": [("A", "C")],
        "f2": [("C", "C"), ("X", "C")],
        "f3": [("C", "X"), ("A", "A"), ("Fl", "C")],
        "f4": [("C", "C"), ("C", "C"), ("A", "X"), ("C", "C"), ("C", "Fl"), ("X", "C")],
    }
    N = sum(len(v) for v in fam.values())
    R = sum(1 for v in fam.values() for c, t in v if c != "C" and t == "C")
    G = sum(1 for v in fam.values() for c, t in v if c == "C" and t != "C")
    cov = {arm: sum(1 for v in fam.values() for o in v if o[arm] in ("C", "X")) for arm in (0, 1)}
    crit = {arm: sum(1 for v in fam.values() for o in v if o[arm] == "X") for arm in (0, 1)}
    exact = {arm: sum(1 for v in fam.values() for o in v if o[arm] == "C") for arm in (0, 1)}
    D = {f: F(sum((t == "C") - (c == "C") for c, t in v), len(v)) for f, v in fam.items()}
    eq = sum(D.values()) / len(D)
    pooled = F(R - G, N)
    check((N, R, G) == (12, 4, 2) and pooled == F(1, 6), "accounting pooled")
    check(D == {"f1": F(1), "f2": F(1, 2), "f3": F(0), "f4": F(0)}, "family differences")
    check(eq == F(3, 8), "equal-family mean")
    check(cov == {0: 8, 1: 10} and crit == {0: 2, 1: 2} and exact == {0: 6, 1: 8}, "coverage and critical")
    trans = {}
    for v in fam.values():
        for c, t in v:
            trans[c + ">" + t] = trans.get(c + ">" + t, 0) + 1
    new_crit = sum(1 for v in fam.values() for c, t in v if c != "X" and t == "X")
    check(new_crit == 2, "two new critical wrong posts")
    return {"N": N, "recoveries": R, "regressions": G, "pooled_change": fr(pooled),
            "family_differences": {k: fr(v) for k, v in D.items()}, "equal_family_change": fr(eq),
            "coverage": {"control": f"{cov[0]}/{N}", "treatment": f"{cov[1]}/{N}"},
            "critical_wrong_posts": {"control": crit[0], "treatment": crit[1]},
            "exact": {"control": exact[0], "treatment": exact[1]}, "transitions": trans}


def project_records():
    """Arithmetic on figures quoted from prior project records (not new data)."""
    out = {}
    out["mapping_pooled_B0"] = fr(F(42, 92))
    out["mapping_pooled_v1"] = fr(F(69, 92))
    check(F(69, 92) == F(3, 4), "69/92 = 3/4")
    check(F(69, 92) - F(42, 92) == F(27, 92), "27 field gains over 92")
    out["mapping_gain"] = fr(F(27, 92))
    return out


# ---------------------------------------------------------------------------
# Paper II.  The 58-total invoice and costed acquisition.
# ---------------------------------------------------------------------------
CELLS = ["i1", "i2", "i3", "T"]
PARTNER = {"16": "18", "18": "16", "23": "25", "25": "23", "17": "19", "19": "17", "58": "56", "56": "58"}
HYP = {
    "H1": ({"i1": "18", "i2": "23", "i3": "17", "T": "58"}, F(3, 10)),
    "H2": ({"i1": "16", "i2": "25", "i3": "17", "T": "58"}, F(1, 5)),
    "H3": ({"i1": "16", "i2": "23", "i3": "17", "T": "56"}, F(1, 4)),
    "H4": ({"i1": "16", "i2": "23", "i3": "17", "T": "58"}, F(1, 10)),
    "H5": ({"i1": "16", "i2": "23", "i3": "19", "T": "58"}, F(1, 10)),
    "Ho": ({"i1": "16", "i2": "other", "i3": "17", "T": "58"}, F(1, 20)),
}
READ0 = {"i1": "16", "i2": "23", "i3": "17", "T": "58"}
LA, LW = F(1), F(20)


def kern(h, cell, q):
    v = HYP[h][0][cell]
    if q == 1:
        return {v: F(1)}
    if v == "other":
        return {"other": q, "23": (1 - q) / 2, "25": (1 - q) / 2}
    return {v: q, PARTNER[v]: 1 - q}


def outcomes(cell, q):
    s = set()
    for h in HYP:
        s |= set(kern(h, cell, q))
    return sorted(s)


def bayes(pi, cell, o, q):
    num = {h: pi[h] * kern(h, cell, q).get(o, F(0)) for h in pi}
    z = sum(num.values())
    return z, ({h: num[h] / z for h in pi} if z else None)


def marginal(pi, cell):
    m = {}
    for h, p in pi.items():
        v = HYP[h][0][cell]
        m[v] = m.get(v, F(0)) + p
    return m


def field_risk(pi, cell):
    m = marginal(pi, cell)
    best_v, best_p = None, F(0)
    for v in sorted(m):
        if v != "other" and m[v] > best_p:
            best_v, best_p = v, m[v]
    post = LW * (1 - best_p)
    # Post only when posting is strictly cheaper; a tie goes to the safe default.
    return (post, "post " + best_v) if post < LA else (LA, "abstain")


def stop_risk(pi):
    return sum(field_risk(pi, c)[0] for c in CELLS)


def bellman(pi, taken, b, q, c):
    s = stop_risk(pi)
    best, act, tree = s, "stop", None
    if b == 0:
        return s, act, tree
    for cell in CELLS:
        if cell in taken:
            continue
        val, sub = c, {}
        for o in outcomes(cell, q):
            z, post = bayes(pi, cell, o, q)
            if z:
                v2, a2, _ = bellman(post, taken | {cell}, b - 1, q, c)
                val += z * v2
                sub[o] = (fr(z), a2)
        if val < best:
            best, act, tree = val, cell, sub
    return best, act, tree


def one_step(pi, cell, q, c):
    return c + sum(z * stop_risk(p) for o in outcomes(cell, q) for z, p in [bayes(pi, cell, o, q)] if z)


def paper2_core():
    out = {}
    pi0 = {h: p for h, (_, p) in HYP.items()}
    check(sum(pi0.values()) == 1, "prior sums to one")
    # Arithmetic consistency of each hypothesis.
    cons = {}
    for h, (v, _) in HYP.items():
        if v["i2"] == "other":
            cons[h] = "undetermined"
            continue
        s = int(v["i1"]) + int(v["i2"]) + int(v["i3"])
        cons[h] = "consistent" if s == int(v["T"]) else f"printed mistake ({s} vs {v['T']})"
    check(cons["H4"] == "printed mistake (56 vs 58)" and cons["H1"] == "consistent", "arithmetic status")
    out["arithmetic"] = cons
    out["prior_marginals"] = {c: {v: fr(p) for v, p in sorted(marginal(pi0, c).items())} for c in CELLS}
    check(marginal(pi0, "i1")["16"] == F(7, 10) and marginal(pi0, "T")["58"] == F(3, 4), "prior marginals")
    check(stop_risk(pi0) == 4, "all four fields abstain at the prior")
    # Arithmetic-implied correction posts are wrong on the authentic-mistake hypothesis.
    out["silent_correction_wrong_prob"] = fr(HYP["H4"][1])
    # Bucket structure and values of single crops.
    buckets = {}
    for cell in ["i1", "i3"]:
        b = {}
        for h, (v, _) in HYP.items():
            b.setdefault(v[cell], []).append(h)
        buckets[cell] = {k: sorted(x) for k, x in b.items()}
    check(sorted(len(x) for x in buckets["i1"].values()) == [1, 5] ==
          sorted(len(x) for x in buckets["i3"].values()), "equal bucket counts")
    out["buckets"] = buckets
    for q, tag in ((F(1), "exact"), (F(9, 10), "q9")):
        rows = {}
        for c_ in [F(1, 10)]:
            for cell in CELLS:
                rows[cell] = fr(one_step(pi0, cell, q, c_))
        out["one_step_" + tag] = rows
    check(one_step(pi0, "i1", F(9, 10), F(1, 10)) == F(39, 10), "one-step i1")
    check(one_step(pi0, "i3", F(9, 10), F(1, 10)) == F(87, 25), "one-step i3")
    check(one_step(pi0, "i2", F(9, 10), F(1, 10)) == F(183, 50), "one-step i2")
    check(one_step(pi0, "T", F(9, 10), F(1, 10)) == F(19, 5), "one-step T")
    # Posteriors after the i3 read of 17 under q = 9/10.
    z, post = bayes(pi0, "i3", "17", F(9, 10))
    check(z == F(41, 50) and marginal(post, "i3")["17"] == F(81, 82), "i3 read 17")
    out["i3_read17"] = {"prob": fr(z), "P(i3=17)": fr(marginal(post, "i3")["17"])}
    z, post = bayes(pi0, "i1", "16", F(9, 10))
    check(z == F(33, 50) and marginal(post, "i1")["16"] == F(21, 22), "i1 read 16")
    out["i1_read16"] = {"prob": fr(z), "P(i1=16)": fr(marginal(post, "i1")["16"])}
    # Deterministic re-read of already-conditioned pixels: identical kernel => no change.
    out["reread_value"] = fr(stop_risk(pi0) + F(1, 10))
    # Bellman values.
    vals = {}
    for q, tag in ((F(1), "exact"), (F(9, 10), "q9")):
        for b in (1, 2, 3):
            v, a, tree = bellman(pi0, frozenset(), b, q, F(1, 10))
            vals[f"{tag}_b{b}"] = {"value": fr(v), "first": a, "tree": tree}
    check(vals["q9_b1"]["first"] == "i3" and F(vals["q9_b1"]["value"]) == F(87, 25), "myopic choice")
    check(vals["q9_b2"]["first"] == "i2" and F(vals["q9_b2"]["value"]) == F(1609, 500), "budget-2 optimum")
    check(F(vals["q9_b3"]["value"]) == F(57533, 20000), "budget-3 value " + vals["q9_b3"]["value"])
    # Greedy (repeated myopic) policy with budget 2 for comparison.
    def greedy(pi, taken, b, q, c):
        s = stop_risk(pi)
        if b == 0:
            return s
        cand = [(one_step(pi, cell, q, c), cell) for cell in CELLS if cell not in taken]
        if not cand:
            return s
        v, cell = min(cand)
        if v >= s:
            return s
        tot = c
        for o in outcomes(cell, q):
            z, post = bayes(pi, cell, o, q)
            if z:
                tot += z * greedy(post, taken | {cell}, b - 1, q, c)
        return tot
    g2 = greedy(pi0, frozenset(), 2, F(9, 10), F(1, 10))
    out["greedy_b2"] = fr(g2)
    check(g2 > F(1609, 500), "greedy is strictly worse than Bellman at budget 2")
    out["bellman"] = {k: {"value": v["value"], "value_float": r4(float(F(v["value"]))), "first": v["first"],
                          "tree": v["tree"]} for k, v in vals.items()}
    # Zero likelihood: an exact read of "15" on i1.
    z, post = bayes(pi0, "i1", "15", F(1))
    check(z == 0 and post is None, "zero-likelihood event")
    # Authentic printed mistake: exact reads of i1 and T both confirm the page.
    z1, p1 = bayes(pi0, "i1", "16", F(1))
    z2, p2 = bayes(p1, "T", "58", F(1))
    z3, p3 = bayes(p2, "i2", "23", F(1))
    z4, p4 = bayes(p3, "i3", "17", F(1))
    check(p4["H4"] == 1, "four exact reads isolate the authentic printed mistake")
    out["authentic_mistake_chain"] = {"after_i1": {h: fr(p) for h, p in p1.items()},
                                      "after_T": {h: fr(p) for h, p in p2.items()},
                                      "after_i2": {h: fr(p) for h, p in p3.items()},
                                      "joint_prob": fr(z1 * z2 * z3 * z4)}
    check(z1 * z2 * z3 * z4 == F(1, 10), "probability of the confirming chain equals prior of H4")
    return out


def paper2_same_source():
    """Repeated reads of the same pixels versus independent sources (field i1)."""
    p1 = F(3, 10)                      # P(i1 printed 18) = P(H1)
    smudge = F(1, 2)                   # P(smudged | printed 18)
    r16_smudged = F(4, 5)              # P(read 16 | smudged 18), fresh per call
    # printed 16: always read 16 (clean glyph)
    single = smudge * r16_smudged
    check(single == F(2, 5), "single-read likelihood")
    out = {"single_read_P(16|18)": fr(single)}
    for n in (1, 2, 3):
        joint = smudge * r16_smudged ** n           # correct same-source model
        naive = single ** n                         # assumes conditional independence
        post_c = p1 * joint / (p1 * joint + (1 - p1))
        post_n = p1 * naive / (p1 * naive + (1 - p1))
        out[f"n{n}"] = {"joint": fr(joint), "naive": fr(naive), "P18_correct": fr(post_c),
                        "P18_naive": fr(post_n), "post_correct": post_c <= F(1, 20),
                        "post_naive": post_n <= F(1, 20)}
    check(F(out["n3"]["joint"]) == F(32, 125) and F(out["n3"]["naive"]) == F(8, 125), "three-read likelihoods")
    check(F(out["n3"]["P18_correct"]) == F(96, 971) and F(out["n3"]["P18_naive"]) == F(24, 899),
          "three-read posteriors")
    check(out["n3"]["post_naive"] and not out["n3"]["post_correct"], "naive posts, correct abstains")
    out["naive_wrong_post_rate_given_18"] = fr(F(32, 125))
    out["naive_wrong_post_rate_population"] = fr(p1 * F(32, 125))
    check(p1 * F(32, 125) == F(48, 625), "population critical rate")
    # Expected loss per document for the field under three reads, both policies.
    # Any read of 18 proves printed 18 under this model (printed 16 always reads 16),
    # so both policies post 18 correctly then.  After three reads of 16 the
    # naive policy posts 16 and the correct one abstains.
    p_all16 = p1 * F(32, 125) + (1 - p1)
    loss_naive = p1 * F(32, 125) * LW
    loss_correct = p_all16 * LA
    check(loss_naive == F(192, 125) and loss_correct == F(971, 1250), "expected field losses")
    out["loss_naive"] = fr(loss_naive)
    out["loss_correct"] = fr(loss_correct)
    return out


def paper2_misspecification():
    """Posterior risk bound 2 * range * TV and conditional Pinsker on the i2 crop."""
    prior = {"23": F(3, 4), "25": F(1, 5), "other": F(1, 20)}
    def kq(acc):
        return {"23": {"23": acc, "25": 1 - acc},
                "25": {"25": acc, "23": 1 - acc},
                "other": {"other": acc, "23": (1 - acc) / 2, "25": (1 - acc) / 2}}
    Q, P = kq(F(9, 10)), kq(F(3, 5))
    def post(K, o):
        num = {v: prior[v] * K[v].get(o, F(0)) for v in prior}
        z = sum(num.values())
        return z, {v: num[v] / z for v in prior}
    def decide(pp):
        best = max(("23", "25"), key=lambda v: pp[v])
        return ("post " + best, LW * (1 - pp[best])) if LW * (1 - pp[best]) < LA else ("abstain", LA)
    def risk(pp, act):
        if act == "abstain":
            return LA
        return LW * (1 - pp[act.split()[1]])
    out = {}
    zq, q23 = post(Q, "23")
    zp, p23 = post(P, "23")
    check(q23["23"] == F(270, 279) and p23["23"] == F(5, 6), "posteriors after reading 23")
    aq, _ = decide(q23)
    ap, _ = decide(p23)
    check(aq == "post 23" and ap == "abstain", "decisions differ")
    regret = risk(p23, aq) - risk(p23, ap)
    tv = sum(abs(q23[v] - p23[v]) for v in prior) / 2
    check(regret == F(7, 3), "regret 7/3")
    check(regret <= 2 * LW * tv, "risk bound holds at this history")
    # Refined bound (R_{a_Q} + R_{a_P}) TV: posting has loss range 20, abstaining 0.
    refined = (LW + 0) * tv
    check(refined == F(250, 93) and regret <= refined, "refined bound 250/93")
    kl = sum(float(p23[v]) * math.log(float(p23[v]) / float(q23[v])) for v in prior)
    check(float(tv) <= math.sqrt(kl / 2) + 1e-15, "Pinsker at this history")
    out["history_23"] = {"Q_post": {v: fr(x) for v, x in q23.items()}, "P_post": {v: fr(x) for v, x in p23.items()},
                         "Q_action": aq, "P_action": ap, "regret": fr(regret), "TV": fr(tv),
                         "refined_bound": fr(refined), "refined_bound_float": r4(float(refined)),
                         "TV_float": r4(float(tv)), "bound_2_range_TV": r4(float(2 * LW * tv)),
                         "KL_post": r4(kl), "sqrt_KL_over_2": r4(math.sqrt(kl / 2))}
    # Expected regret over readings under the true model P, and the joint-KL bound.
    exp_regret = F(0)
    exp_tv = F(0)
    for o in ("23", "25", "other"):
        zp_o, pp = post(P, o)
        _, qq = post(Q, o)
        aq_o, _ = decide(qq)
        ap_o, _ = decide(pp)
        exp_regret += zp_o * (risk(pp, aq_o) - risk(pp, ap_o))
        exp_tv += zp_o * sum(abs(qq[v] - pp[v]) for v in prior) / 2
    kl_joint = sum(float(prior[v]) * sum(float(P[v][o]) * math.log(float(P[v][o]) / float(Q[v][o]))
                                         for o in P[v] if P[v][o] > 0) for v in prior)
    bound = 2 * float(LW) * math.sqrt(kl_joint / 2)
    check(float(exp_regret) <= bound and float(exp_tv) <= math.sqrt(kl_joint / 2), "expected bound")
    check(exp_regret == F(63, 50), "expected regret 63/50")
    check(exp_tv == F(16167, 63860) and r4(2 * float(LW) * float(exp_tv)) == 10.1265, "expected TV bound")
    out["expected"] = {"regret": fr(exp_regret), "regret_float": r4(float(exp_regret)),
                       "E_TV": r4(float(exp_tv)), "two_range_E_TV": r4(2 * float(LW) * float(exp_tv)),
                       "KL_joint": r4(kl_joint),
                       "sqrt_KLjoint_over_2": r4(math.sqrt(kl_joint / 2)), "bound": r4(bound)}
    check(r4(kl_joint) == 0.3112, "joint KL")
    # Out-of-support: model lacks 'other'; truth 'other' gives infinite KL.
    # A constrained reader (alphabet {23, 25}) reads a printed 28 as 23.
    pr = {"23": F(3, 4) / F(19, 20), "25": F(1, 5) / F(19, 20)}
    check(pr == {"23": F(15, 19), "25": F(4, 19)}, "renormalised prior without the catch-all")
    p23 = pr["23"] * F(9, 10) / (pr["23"] * F(9, 10) + pr["25"] * F(1, 10))
    check(p23 == F(135, 139) and p23 > F(19, 20), "support failure posts 23 with no alarm")
    # With the catch-all and an unconstrained reader returning 'other'.
    num = {v: prior[v] * Q[v].get("other", F(0)) for v in prior}
    z = sum(num.values())
    check(num["other"] / z == 1, "catch-all absorbs the 'other' reading")
    out["out_of_support"] = {"KL": "infinite (P puts mass where Q puts none)", "TV_bound_still": "<= 2*range",
                             "constrained_reader_posterior_23": fr(p23), "catch_all_posterior": "1"}
    return out


def paper2_refinement():
    """Affine anchored refinement s_{k+1} = alpha s_k + (1 - alpha) t, gate gamma."""
    def traj(s0, t, alpha, K):
        s = [s0]
        for _ in range(K):
            s.append(alpha * s[-1] + (1 - alpha) * t)
        return s
    def dec(s, g):
        return "+" if s >= g else ("-" if s <= -g else "abstain")
    g = F(1, 2)
    out = {}
    pos = traj(F(-1, 2), F(1), F(1, 2), 4)
    neg = traj(F(3, 4), F(-1), F(1, 2), 4)
    bnd = traj(F(0), F(1, 2), F(1, 2), 6)
    osc = traj(F(1, 2), F(0), F(-1), 4)          # alpha = -1 is not a contraction
    check(pos == [F(-1, 2), F(1, 4), F(5, 8), F(13, 16), F(29, 32)], "positive trajectory")
    check(neg == [F(3, 4), F(-1, 8), F(-9, 16), F(-25, 32), F(-57, 64)], "negative trajectory")
    check(all(x < g for x in bnd) and bnd[-1] == F(63, 128), "boundary never strictly crosses")
    check(osc == [F(1, 2), F(-1, 2), F(1, 2), F(-1, 2), F(1, 2)], "oscillation")
    out["positive"] = {"s": [fr(x) for x in pos], "decisions": [dec(x, g) for x in pos]}
    out["negative"] = {"s": [fr(x) for x in neg], "decisions": [dec(x, g) for x in neg]}
    out["boundary"] = {"s": [fr(x) for x in bnd], "decisions": [dec(x, g) for x in bnd]}
    out["oscillating"] = {"s": [fr(x) for x in osc], "decisions": [dec(x, g) for x in osc]}
    # k0 = smallest k with alpha^k |s0 - t| < |t| - gamma.
    def k0(s0, t, alpha):
        k = 0
        while abs(alpha) ** k * abs(s0 - t) >= abs(t) - g:
            k += 1
        return k
    check(k0(F(-1, 2), F(1), F(1, 2)) == 2 and k0(F(3, 4), F(-1), F(1, 2)) == 2, "k0")
    out["k0_positive"] = 2
    out["k0_negative"] = 2
    return out


def paper2_selection():
    """Triggered-subset gain versus population gain (constructed)."""
    p_trig = F(1, 5)
    gain_trig = F(3, 10)
    untrig_change = F(0)
    pop = p_trig * gain_trig + (1 - p_trig) * untrig_change
    check(pop == F(3, 50), "population change")
    # Missed compensating errors: fraction of wrong fields with no arithmetic conflict.
    return {"P(trigger)": fr(p_trig), "gain_given_trigger": fr(gain_trig), "population_change": fr(pop)}


def main(argv):
    RESULTS["paper1"] = {
        "toy_decoder": paper1_toy(),
        "forced_characterisation": paper1_forced_characterisation(),
        "change_of_winner": paper1_change_of_winner(),
        "teacher_forcing": paper1_teacher_forcing(),
        "development_field_margins": paper1_f07(),
    }
    RESULTS["shared"] = {"inference": paper_inference(), "accounting": paper_accounting(),
                         "project_records": project_records()}
    RESULTS["paper2"] = {
        "core": paper2_core(),
        "same_source": paper2_same_source(),
        "misspecification": paper2_misspecification(),
        "refinement": paper2_refinement(),
        "selection": paper2_selection(),
    }
    RESULTS["checks_passed"] = CHECKS[0]
    text = json.dumps(RESULTS, indent=1, sort_keys=True, default=str)
    if len(argv) >= 3 and argv[1] == "--json":
        with open(argv[2], "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    else:
        sys.stdout.write(text + "\n")
    sys.stderr.write(f"all {CHECKS[0]} checks passed\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
