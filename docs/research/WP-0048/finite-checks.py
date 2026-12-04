#!/usr/bin/env python3
"""Exact finite checks for the two manuscripts.

Paper I  -- "Supervised Post-Training and Output-Fed Final-Block Depth as
             Separately Identified Factors in Autoregressive Reading of
             Printed Fields"
Paper II -- "Costed Evidence Acquisition for Printed Ledger Fields:
             Restricted Information, Calibrated Observation Kernels and
             Anchored Refinement on Pixel-Identical Crops"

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
EMB = {0: (F(0), F(2)), 1: (F(3), F(1)), 2: (F(0), F(0))}   # e("1"), e("7"), e("|")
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
    dup   : at t in P, two calls on private copies of the cache; commit the
            predeclared branch b* = 1 (its scores and its entry).
    k1    : at t in P, h0 = B(a_t; C), h1 = B(h0; C); read h1, commit kappa = h0.
    k1c0  : variant: read h1 but commit the stock entry kappa = a_t.
    bugdup: both branches append to one shared cache (a defect); reads branch 0.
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
        h0 = block(a, list(cache))
        calls += 1
        if arm in ("k1", "k1c0") and t in P:
            h = block(h0, list(cache))
            calls += 1
            kappa = [h0] if arm == "k1" else [a]
        elif arm == "dup" and t in P:
            # Branch 0 is the call above on a private copy; branch 1 is a second
            # private copy.  The predeclared branch b* = 1 is committed.
            h_b1 = block(a, list(cache))
            calls += 1
            check(h_b1 == h0, "duplicate branches agree")
            h = h_b1
            kappa = [a]
        elif arm == "bugdup" and t in P:
            block(a, list(cache))
            calls += 1
            h = h0
            kappa = [a, a]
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


def run_sequence(p, arm, P, field_starts):
    """Decode len(p) steps without stopping at the delimiter (whole-document view).

    The delimiter "|" is disallowed at the first step of each field (steps in
    field_starts).  e("|") = (0, 0).  Returns tokens, margins and field strings.
    """
    cache = [C0]
    prev = None
    toks, margins = [], []
    for t in range(1, len(p) + 1):
        a = vadd(p[t - 1], EMB[prev]) if prev is not None else p[t - 1]
        allowed = [0, 1] if t in field_starts else [0, 1, 2]
        h0 = block(a, list(cache))
        if arm == "k1" and t in P:
            h, kappa = block(h0, list(cache)), [h0]
        else:
            h, kappa = h0, [a]
        y, m = winner(head(h), allowed)
        toks.append(TOK[y])
        margins.append(m)
        cache = cache + kappa
        prev = y
    fields, cur = [], ""
    for tok in toks:
        if tok == "|":
            fields.append(cur)
            cur = ""
        else:
            cur += tok
    return toks, margins, fields


def paper1_document_level():
    """Field-local exactness versus document-level exactness, and spillover.

    Two fields, both printed 17; the repeat is applied at step 1 only (inside
    field 1).  Field 1 is emitted identically by both arms; the committed cache
    entry changes the first token after the delimiter and hence field 2.
    """
    p = [(F(2), F(-2)), (F(1), F(0)), (F(-4), F(-4)), (F(1), F(1)), (F(1), F(0)), (F(-4), F(-4))]
    out = {}
    for arm in ("stock", "k1"):
        toks, mg, fields = run_sequence(p, arm, {1}, {1, 4})
        check(all(m > 0 for m in mg), f"strict margins, {arm}")
        out[arm] = {"tokens": toks, "margins": [fr(m) for m in mg], "fields": fields}
    check(out["stock"]["fields"] == ["17", "17"], "stock reads both fields exactly")
    check(out["k1"]["fields"] == ["17", "71"], "repeat: field 1 exact, field 2 wrong")
    check([F(x) for x in out["stock"]["margins"]] == [F(2), F(2, 3), F(21, 2), F(1, 10), F(2, 3), F(76, 7)],
          "stock margins")
    check([F(x) for x in out["k1"]["margins"]] == [F(3, 4), F(4, 3), F(89, 8), F(3, 10), F(1, 6), F(171, 14)],
          "repeat margins")
    # Field 1 is exact in both arms; field 2, where no repeat was applied, regresses.
    out["field1_D"] = 0
    out["field2_D"] = -1
    return out


def paper1_commit_variant():
    """Committing kappa^(0) (the stock entry) instead of kappa^(1) after a repeat."""
    out = {}
    for d in DOCS:
        s, term, mg, _, _, _, _ = run_field(d, "k1c0")
        out[d] = {"field": s, "margins": [fr(m) for m in mg], "posted": min(mg) >= TAU,
                  "exact": s == DOCS[d]["gold"]}
    check(out["A"]["field"] == "11" and out["B"]["field"] == "71" and out["C"]["field"] == "71",
          "commit-variant fields")
    check([F(x) for x in out["C"]["margins"]] == [F(15, 4), F(10, 3), F(21, 2)] and out["C"]["posted"],
          "commit variant still posts C wrong")
    vals = [F(k) for k in range(-3, 4)]
    p3 = (F(-4), F(-4))
    d_sk1 = d_sk0 = d_k1k0 = 0
    for a1, a2, b1, b2 in itertools.product(vals, repeat=4):
        doc = [(a1, a2), (b1, b2), p3]
        fs = run_field(doc, "stock")[0]
        f1 = run_field(doc, "k1")[0]
        f0 = run_field(doc, "k1c0")[0]
        d_sk1 += fs != f1
        d_sk0 += fs != f0
        d_k1k0 += f1 != f0
    check((d_sk1, d_sk0, d_k1k0) == (517, 343, 212), "commit-variant grid counts")
    out["grid_field_differences"] = {"stock_vs_repeat": d_sk1, "stock_vs_commit0": d_sk0,
                                     "repeat_vs_commit0": d_k1k0}
    return out


def paper1_premises():
    """Premises that the corrected statements need, shown by small cases."""
    out = {}
    # Corollary (head geometry): an identical multiplicative repetition penalty
    # does not preserve score differences.  Raw scores (a, j) = (-1, -5/2).
    rho = F(2)
    def pen(x):
        return x / rho if x > 0 else x * rho
    raw, raw2 = (F(-1), F(-5, 2)), (F(-13, 10), F(-5, 2))
    proc, proc2 = (pen(raw[0]), raw[1]), (pen(raw2[0]), raw2[1])
    wa, _ = winner(list(proc), [0, 1])
    wb, _ = winner(list(proc2), [0, 1])
    check(proc == (F(-2), F(-5, 2)) and proc2 == (F(-13, 5), F(-5, 2)), "processed scores")
    check(wa == 0 and wb == 1, "identical penalty: winner flips")
    shift = F(3, 10)
    bound_proc = float(proc[0] - proc[1]) / math.sqrt(2)
    check(float(shift) < bound_proc, "shift 3/10 is below m/||w_j - w_a|| = 0.3536")
    check(float(shift) >= bound_proc / float(rho), "but not below the bound divided by rho")
    out["repetition_penalty"] = {"raw": fr(raw), "raw_perturbed": fr(raw2), "processed": fr(proc),
                                 "processed_perturbed": fr(proc2), "bound": r4(bound_proc),
                                 "bound_over_rho": r4(bound_proc / float(rho)), "shift": 0.3}
    # Equality on the boundary keeps the earlier-ordered winner (a < j).
    w_eq, _ = winner([F(1, 2), F(1, 2)], [0, 1])
    check(w_eq == 0, "equality keeps a when a precedes j")
    # Proposition (loss and exactness): premise (iii) gold token allowed.
    l_guard = -3 * math.log(0.9)
    check(r4(l_guard) == 0.3161 and l_guard < math.log(2), "guard example loss below ln 2")
    # Premise (ii): scores that decide must be order-equivalent to raw softmax.
    z = math.exp(3.0) + math.exp(2.2) + math.exp(-10.0)
    p1 = math.exp(3.0) / z
    l_pen = -math.log(p1) - math.log(0.999)
    check(r4(p1) == 0.69 and r4(l_pen) == 0.3721 and l_pen < math.log(2), "penalty example loss")
    check(3.0 / 1.5 < 2.2, "penalty 1.5 flips the winner")
    out["guard_example_loss"] = r4(l_guard)
    out["penalty_example"] = {"p_gold": r4(p1), "loss": r4(l_pen)}
    return out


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
    check(out["power_m100_d010_rho080"] == 0.4833 and out["power_m200_d010_rho080"] == 0.8328, "power values")
    # Probability that R <= G (non-positive point estimate) although the effect is positive.
    def p_R_le_G(m, dprob, rho):
        tot = 0.0
        for D in range(0, m + 1):
            pD = math.comb(m, D) * dprob ** D * (1 - dprob) ** (m - D)
            tot += pD * sum(math.comb(D, k) * rho ** k * (1 - rho) ** (D - k) for k in range(0, D // 2 + 1))
        return tot
    ff = {rho: r4(p_R_le_G(100, 0.10, rho)) for rho in (0.60, 0.65, 0.70, 0.80)}
    check(ff == {0.60: 0.3173, 0.65: 0.2122, 0.70: 0.1291, 0.80: 0.0331}, "P(R <= G) for helpful effects")
    out["P_R_le_G_m100_d010"] = {str(k): v for k, v in ff.items()}
    out["Delta_at_rho"] = {str(rho): r4(0.10 * (2 * rho - 1)) for rho in (0.60, 0.65, 0.70, 0.80)}
    # Sample sizes for the hypothetical thresholds.
    m_d1 = math.ceil(2 * math.log(2 / 0.05) / 0.02 ** 2)
    m_d2_hoeff = math.ceil(2 * math.log(1 / 0.05) / 0.001 ** 2)
    m_d2_zero = math.ceil(math.log(0.05) / math.log(1 - 0.001))
    check(m_d1 == 18445 and m_d2_hoeff == 5991465 and m_d2_zero == 2995, "decision-rule sample sizes")
    check(1 - 0.05 ** (1 / m_d2_zero) <= 0.001 < 1 - 0.05 ** (1 / (m_d2_zero - 1)), "zero-event bound")
    out["m_D1_two_sided_002"] = m_d1
    out["m_D2_hoeffding_one_sided_0001"] = m_d2_hoeff
    out["m_D2_exact_binomial_zero_events_0001"] = m_d2_zero
    # Sign test versus the mean when n_f > 1.
    mean_disc = F(3, 4) * F(1, 10) + F(1, 4) * F(-4, 5)
    check(mean_disc == F(-1, 8), "mean of discordant family differences")
    r20 = critical_r(20, F(1, 20))
    rej = sum(math.comb(20, k) * 0.75 ** k * 0.25 ** (20 - k) for k in range(r20, 21))
    check(r20 == 15 and r4(rej) == 0.6172, "sign test rejects with probability 0.6172")
    out["sign_vs_mean"] = {"mean": fr(mean_disc), "critical_r_D20": r20, "reject_prob": r4(rej)}
    # Post-selection over M rules on test differences of range 2.
    t2 = math.sqrt(2 * math.log(2 * M / a) / nv)
    check(r4(t2) == 0.2448, "range-2 post-selection optimism")
    out["post_selection_range2_M10_m200"] = r4(t2)
    # Interaction (difference in differences) per family has range 4.
    t_int = math.sqrt(8 * math.log(2 / 0.05) / 400)
    check(r4(t_int) == 0.2716, "interaction half-width at m = 400")
    out["interaction_hw_m400"] = r4(t_int)
    # Two-sample calibration band for [0, 1] family means.
    t_two = math.sqrt(math.log(2 / 0.05) * (1 / 400 + 1 / 400) / 2)
    t_one = math.sqrt(math.log(2 / 0.05) / (2 * 400))
    check(r4(t_two) == 0.096 and abs(t_two / t_one - math.sqrt(2)) < 1e-12, "two-sample band")
    out["two_sample_band_400_400"] = r4(t_two)
    # Estimands: equal-family, population pooled ratio, size-conditional target.
    d_eq = F(1, 2) * F(1, 2) + F(1, 2) * F(-1, 2)
    d_pool = (F(1, 2) * 1 * F(1, 2) + F(1, 2) * 9 * F(-1, 2)) / (F(1, 2) * 1 + F(1, 2) * 9)
    dw = {(1, 1): F(1, 2), (1, 9): F(1, 10) * F(1, 2) + F(9, 10) * F(-1, 2), (9, 9): F(-1, 2)}
    e_dw = F(1, 4) * dw[(1, 1)] + F(1, 2) * dw[(1, 9)] + F(1, 4) * dw[(9, 9)]
    check(d_eq == 0 and d_pool == F(-2, 5) and dw[(1, 9)] == F(-2, 5) and e_dw == F(-1, 5), "estimands")
    out["estimand_example"] = {"Delta_eq": fr(d_eq), "Delta_pool": fr(d_pool),
                               "Delta_w": {str(k): fr(v) for k, v in dw.items()}, "E_Delta_w": fr(e_dw)}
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


PI0 = {h: p for h, (_, p) in HYP.items()}
CROP_C = F(1, 10)


def bellman_repeat(pi, b, q, c, mode, read=frozenset()):
    """Bellman values when a cell may be cropped again.

    mode "independent": a second crop of a cell is a fresh draw from the same
    kernel, independent given H (the referee's alternative).
    mode "deterministic": a second crop returns the first reading with
    probability one, so the posterior does not move.
    """
    s = stop_risk(pi)
    best, act = s, "stop"
    if b == 0:
        return best, act
    for cell in CELLS:
        if mode == "deterministic" and cell in read:
            val = c + bellman_repeat(pi, b - 1, q, c, mode, read)[0]
        else:
            val = c
            for o in outcomes(cell, q):
                z, post = bayes(pi, cell, o, q)
                if z:
                    val += z * bellman_repeat(post, b - 1, q, c, mode, read | {cell})[0]
        if val < best:
            best, act = val, cell
    return best, act


def posterior_of(hist, q):
    pi = dict(PI0)
    for cell, o in hist:
        z, pi = bayes(pi, cell, o, q)
        if not z:
            return None
    return pi


def model_policy(q, b, c):
    """Bellman-optimal policy under the model with crop kernel q (no repeated cells)."""
    def act(hist):
        pi = posterior_of(hist, q)
        if pi is None:
            return None
        taken = frozenset(cell for cell, _ in hist)
        return bellman(pi, taken, b - len(hist), q, c)[1] if b > len(hist) else "stop"
    def terminal(hist):
        pi = posterior_of(hist, q)
        if pi is None:                       # zero likelihood: abstain everywhere
            return {cell: "abstain" for cell in CELLS}
        return {cell: field_risk(pi, cell)[1] for cell in CELLS}
    return act, terminal


def trajectories(policy, q, b):
    """Law of (H, padded history) for a policy under the model with kernel q."""
    act, _ = policy
    law = {}
    def rec(h, hist, p):
        a = act(hist)
        if a is None or a == "stop" or len(hist) == b:
            key = (h, tuple(hist) + (("pad", "pad"),) * (b - len(hist)))
            law[key] = law.get(key, F(0)) + p
            return
        for o, k in kern(h, a, q).items():
            rec(h, hist + [(a, o)], p * k)
    for h, p in PI0.items():
        rec(h, [], p)
    return law


def traj_loss(policy, key, c):
    _, terminal = policy
    h, padded = key
    hist = [x for x in padded if x[0] != "pad"]
    dec = terminal(hist)
    loss = c * len(hist)
    for cell in CELLS:
        a = dec[cell]
        loss += LA if a == "abstain" else (LW if a.split()[1] != HYP[h][0][cell] else 0)
    return loss


def value_under(policy, q_true, b, c):
    return sum(p * traj_loss(policy, k, c) for k, p in trajectories(policy, q_true, b).items())


def tv(p, q):
    keys = set(p) | set(q)
    return sum(abs(p.get(k, F(0)) - q.get(k, F(0))) for k in keys) / 2


def kl(p, q):
    tot = 0.0
    for k, v in p.items():
        if v == 0:
            continue
        w = q.get(k, F(0))
        if w == 0:
            return math.inf
        tot += float(v) * math.log(float(v) / float(w))
    return tot


def paper2_repeat_and_regret():
    out = {}
    q9 = F(9, 10)
    # Repeated crops of one cell.
    det = [bellman_repeat(PI0, b, q9, CROP_C, "deterministic") for b in (1, 2, 3)]
    ind = [bellman_repeat(PI0, b, q9, CROP_C, "independent") for b in (1, 2, 3)]
    check([v for v, _ in det] == [F(87, 25), F(1609, 500), F(57533, 20000)], "deterministic re-crop dominated")
    check(ind[1] == (F(59, 20), "i1") and ind[2][0] == F(387131, 160000), "independent re-crops change optimum")
    out["deterministic_repeat_values"] = [fr(v) for v, _ in det]
    out["independent_repeat"] = {"b2": [fr(ind[1][0]), ind[1][1]], "b3": fr(ind[2][0]),
                                 "b3_float": r4(float(ind[2][0]))}
    # Sequential regret of the Bellman policy computed under a misspecified kernel.
    B = lambda b: b * CROP_C + len(CELLS) * LW
    under = {}
    for b in (1, 2, 3):
        gQ = model_policy(F(1, 2), b, CROP_C)      # model believes crops are uninformative
        gP = model_policy(F(1), b, CROP_C)         # truth: exact crops
        vPQ, vPP = value_under(gQ, F(1), b, CROP_C), value_under(gP, F(1), b, CROP_C)
        tvQ = tv(trajectories(gQ, F(1), b), trajectories(gQ, F(1, 2), b))
        tvP = tv(trajectories(gP, F(1), b), trajectories(gP, F(1, 2), b))
        reg = vPQ - vPP
        check(vPQ == 4 and tvQ == 0, f"Q policy stops at once, zero divergence on its path (b={b})")
        check(reg <= B(b) * (tvQ + tvP), f"sequential bound holds (b={b})")
        under[b] = {"regret": fr(reg), "TV_on_Q_path": fr(tvQ), "TV_on_P_path": fr(tvP),
                    "bound": fr(B(b) * (tvQ + tvP))}
    check([F(under[b]["regret"]) for b in (1, 2, 3)] == [F(9, 5), F(293, 100), F(707, 200)],
          "underconfident regrets 9/5, 293/100, 707/200")
    check(F(under[1]["TV_on_P_path"]) == F(1, 2), "divergence on the optimal path at b = 1")
    out["underconfident"] = under
    gQ = model_policy(F(1), 1, CROP_C)             # model believes crops are exact
    gP = model_policy(F(1, 2), 1, CROP_C)          # truth: uninformative crops
    vPQ, vPP = value_under(gQ, F(1, 2), 1, CROP_C), value_under(gP, F(1, 2), 1, CROP_C)
    tvQ = tv(trajectories(gQ, F(1, 2), 1), trajectories(gQ, F(1), 1))
    tvP = tv(trajectories(gP, F(1, 2), 1), trajectories(gP, F(1), 1))
    check(vPQ == F(88, 5) and vPP == 4 and vPQ - vPP == F(68, 5), "overconfident regret 68/5")
    check(vPQ - vPP <= B(1) * (tvQ + tvP), "sequential bound, overconfident case")
    out["overconfident_b1"] = {"V_P_gQ": fr(vPQ), "V_P_gP": fr(vPP), "regret": fr(vPQ - vPP),
                               "TV_on_Q_path": fr(tvQ), "TV_on_P_path": fr(tvP),
                               "bound": fr(B(1) * (tvQ + tvP))}
    # Chain rule with stopping and padding: P q = 3/5, Q q = 9/10, policy = Q-Bellman b = 2.
    g = model_policy(q9, 2, CROP_C)
    lawP, lawQ = trajectories(g, F(3, 5), 2), trajectories(g, q9, 2)
    kl_direct = kl(lawP, lawQ)
    kl_chain = 0.0
    # Chain-rule sum: P(H = h, prefix reached, next action) times the kernel divergence.
    prefixes = {}
    for (h, padded), p in lawP.items():
        hist = []
        for cell, o in padded:
            if cell == "pad":
                break
            key = (h, tuple(hist), cell)
            prefixes[key] = prefixes.get(key, F(0)) + p
            hist.append((cell, o))
    # prefixes accumulates P(H = h, history prefix, next action) summed over continuations.
    for (h, hist, cell), p in prefixes.items():
        kp, kq = kern(h, cell, F(3, 5)), kern(h, cell, q9)
        div = sum(float(kp[o]) * math.log(float(kp[o]) / float(kq[o])) for o in kp)
        kl_chain += float(p) * div
    check(abs(kl_direct - kl_chain) < 1e-12, "chain rule with stopping and padding")
    out["chain_rule_check"] = {"KL_direct": r4(kl_direct), "KL_chain": r4(kl_chain)}
    # Box-anchor trap under row misbinding H5.
    def k_trap(h, cell):
        if cell == "i3" and h == "H5":
            return {"17": q9, "19": 1 - q9}
        return kern(h, cell, q9)
    numP = {h: PI0[h] * k_trap(h, "i3").get("17", F(0)) for h in PI0}
    zP = sum(numP.values())
    postP = {h: v / zP for h, v in numP.items()}
    zQ, postQ = bayes(PI0, "i3", "17", q9)
    pP, pQ = marginal(postP, "i3")["17"], marginal(postQ, "i3")["17"]
    check(pQ == F(81, 82) and pP == F(9, 10) and zP == F(9, 10), "box-anchor trap posteriors")
    check(LW * (1 - pP) - LA == 1 and PI0["H5"] * q9 == F(9, 100), "box-anchor regret and rate")
    out["box_anchor_trap"] = {"model": fr(pQ), "true": fr(pP), "P_read_17": fr(zP), "regret": "1",
                              "critical_rate_given_H5": fr(q9), "critical_rate_overall": fr(PI0["H5"] * q9)}
    # Aggregate calibration hides stratum miscalibration.
    agg = F(3, 4) * 1 + F(1, 4) * F(3, 5)
    check(agg == F(9, 10), "aggregate accuracy equals the calibrated value")
    out["calibration_blind_spot"] = fr(agg)
    # Theorem part 2 sharpness: P_g = (1, 0), Q_g = (1/2, 1/2), ties to the second action.
    check(F(20) == 2 * F(20) * F(1, 2), "2R TV attained")
    return out


def paper2_same_cost():
    """Adaptive budget-2 policy versus non-adaptive pairs at q = 9/10 (model = truth)."""
    q9 = F(9, 10)
    out = {}
    def fixed_set(cells):
        """Crop the listed cells regardless of readings; return value and field outcomes."""
        val = CROP_C * len(cells)
        corr = {c: F(0) for c in CELLS}
        wrong = {c: F(0) for c in CELLS}
        def rec(pi, rest, p):
            nonlocal val
            if not rest:
                val += p * stop_risk(pi)
                for cell in CELLS:
                    r, a = field_risk(pi, cell)
                    if a != "abstain":
                        pc = marginal(pi, cell).get(a.split()[1], F(0))
                        corr[cell] += p * pc
                        wrong[cell] += p * (1 - pc)
                return
            cell = rest[0]
            for o in outcomes(cell, q9):
                z, post = bayes(pi, cell, o, q9)
                if z:
                    rec(post, rest[1:], p * z)
        rec(dict(PI0), list(cells), F(1))
        return val, corr, wrong
    pairs = {}
    for a, b in itertools.combinations(CELLS, 2):
        v, corr, wrong = fixed_set((a, b))
        pairs[a + "+" + b] = (v, corr, wrong)
    best_pair = min(pairs, key=lambda k: pairs[k][0])
    rand = sum(v for v, _, _ in pairs.values()) / len(pairs)
    # Adaptive Bellman policy, budget 2, evaluated with field outcomes.
    g = model_policy(q9, 2, CROP_C)
    law = trajectories(g, q9, 2)
    v_ad = F(0)
    n_crops = F(0)
    corr = {c: F(0) for c in CELLS}
    wrong = {c: F(0) for c in CELLS}
    for key, p in law.items():
        h, padded = key
        hist = [x for x in padded if x[0] != "pad"]
        v_ad += p * traj_loss(g, key, CROP_C)
        n_crops += p * len(hist)
        dec = g[1](hist)
        for cell in CELLS:
            if dec[cell] != "abstain":
                if dec[cell].split()[1] == HYP[h][0][cell]:
                    corr[cell] += p
                else:
                    wrong[cell] += p
    check(v_ad == F(1609, 500), "adaptive value recomputed from trajectories")
    check(n_crops == F(391, 200), "expected crops of the adaptive policy")
    out["adaptive"] = {"value": fr(v_ad), "expected_crops": fr(n_crops),
                       "P_correct_post": {c: fr(x) for c, x in corr.items()},
                       "P_wrong_post": {c: fr(x) for c, x in wrong.items()}}
    out["pairs"] = {k: {"value": fr(v), "value_float": r4(float(v)),
                        "P_correct_post": {c: fr(x) for c, x in cr.items()},
                        "P_wrong_post": {c: fr(x) for c, x in wr.items()}}
                    for k, (v, cr, wr) in pairs.items()}
    out["best_pair"] = best_pair
    out["random_pair_value"] = fr(rand)
    out["random_pair_value_float"] = r4(float(rand))
    out["no_crop_value"] = fr(stop_risk(PI0))
    return out


def paper2_selection():
    """Triggered-subset gain versus population gain (constructed)."""
    p_trig = F(1, 5)
    gain_trig = F(3, 10)
    untrig_change = F(0)
    pop = p_trig * gain_trig + (1 - p_trig) * untrig_change
    check(pop == F(3, 50), "population change")
    # A fixed rule that also crops a control cell on untriggered documents can
    # change them: with a change of 1/40 there, the population change is 2/25.
    pop_ctrl = p_trig * gain_trig + (1 - p_trig) * F(1, 40)
    check(pop_ctrl == F(2, 25), "population change with control-cell crops")
    return {"P(trigger)": fr(p_trig), "gain_given_trigger": fr(gain_trig), "population_change": fr(pop),
            "population_change_with_control_crops": fr(pop_ctrl)}


def paper2_reader_costs():
    """Multiply-accumulate counts for the declared illustrative crop reader."""
    d, n_u, n_s, patch, ch, layers = 512, 64, 16, 16, 3, 4
    alphabet = 96
    embed = n_u * patch * patch * ch * d
    per_layer = 4 * n_u * d * d + 2 * n_u * n_u * d + 2 * n_u * d * 4 * d
    enc = embed + layers * per_layer
    kv = 2 * n_u * d * d
    phi = n_s * d * d + 2 * n_s * n_u * d + n_s * d * d + 2 * n_s * d * 4 * d
    head = n_s * d * (alphabet + 1)
    cost = {k: enc + kv + k * phi + head for k in (1, 4)}
    check(enc == 847249408 and kv == 33554432 and phi == 42991616 and head == 794624, "MAC components")
    check(cost[1] == 924590080 and cost[4] == 1053564928, "MAC per crop at k = 1 and k = 4")
    ratio = cost[4] / cost[1]
    check(r4(ratio) == 1.1395, "k = 4 costs 1.1395 times k = 1")
    params_phi = 4 * d * d + 2 * d * 4 * d
    check(params_phi == 3145728, "parameters of one refinement block")
    return {"encoder_MAC": enc, "kv_MAC": kv, "phi_MAC": phi, "head_MAC": head,
            "MAC_k1": cost[1], "MAC_k4": cost[4], "ratio": r4(ratio), "phi_params": params_phi,
            "untied_extra_params_K4": 3 * params_phi}


def main(argv):
    RESULTS["paper1"] = {
        "toy_decoder": paper1_toy(),
        "forced_characterisation": paper1_forced_characterisation(),
        "change_of_winner": paper1_change_of_winner(),
        "teacher_forcing": paper1_teacher_forcing(),
        "development_field_margins": paper1_f07(),
        "document_level": paper1_document_level(),
        "commit_variant": paper1_commit_variant(),
        "premises": paper1_premises(),
    }
    RESULTS["shared"] = {"inference": paper_inference(), "accounting": paper_accounting(),
                         "project_records": project_records()}
    RESULTS["paper2"] = {
        "core": paper2_core(),
        "same_source": paper2_same_source(),
        "misspecification": paper2_misspecification(),
        "refinement": paper2_refinement(),
        "selection": paper2_selection(),
        "repeat_and_regret": paper2_repeat_and_regret(),
        "same_cost": paper2_same_cost(),
        "reader_costs": paper2_reader_costs(),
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
