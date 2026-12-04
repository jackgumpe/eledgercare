#!/usr/bin/env python3
"""Independent non-author referee verification and counterexample suite for WP-0048.

Scope:
  Pure finite synthetic mathematics using the Python standard library only.
  Reads no external files, runs no OCR engine, model, GPU, training or network call.

Structure:
  Part A (author_reproduction): Independent from-scratch recomputation of the
      constructed numerical claims in Paper I and Paper II, kept separate from
      the author's finite-checks.py.
  Part B (paper1_challenges, paper2_challenges): New referee-constructed
      counterexamples, boundary cases and statistical/decision-theoretic audits
      probing unstated hypotheses, edge cases and quantitative promises in both
      manuscripts.

Usage:
  python -I -S -B docs/reviews/WP-0048/referee_checks.py
"""

from fractions import Fraction as F
import itertools
import json
import math
import sys

CHECKS = 0


def assert_check(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        raise AssertionError(f"referee check failed: {label}")


def fmt(x):
    if isinstance(x, F):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, (list, tuple)):
        return [fmt(v) for v in x]
    if isinstance(x, dict):
        return {k: fmt(v) for k, v in x.items()}
    return x


def r4(x):
    return float(f"{x:.4f}")


# =============================================================================
# Shared exact helpers for Paper I's 2D toy decoder (independent implementation)
# =============================================================================
P1_TOKENS = ("1", "7", "|")
P1_HEAD = ((F(1), F(0)), (F(0), F(1)), (F(-1), F(-1)))
P1_I_PLUS_U = ((F(1, 2), F(1)), (F(1, 2), F(3, 2)))
P1_EMB = {0: (F(0), F(2)), 1: (F(3), F(1)), 2: (F(0), F(0))}
P1_C0 = (F(1), F(3))


def p1_vadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def p1_block(x, cache):
    """B(x; C) = (I + U)x + (sum(C) + x) / (|C| + 1), returning (h, kappa=x)."""
    ux = (
        P1_I_PLUS_U[0][0] * x[0] + P1_I_PLUS_U[0][1] * x[1],
        P1_I_PLUS_U[1][0] * x[0] + P1_I_PLUS_U[1][1] * x[1],
    )
    sx = sum((c[0] for c in cache), x[0])
    sy = sum((c[1] for c in cache), x[1])
    denom = len(cache) + 1
    return (ux[0] + sx / denom, ux[1] + sy / denom), x


def p1_scores(h):
    return tuple(row[0] * h[0] + row[1] * h[1] for row in P1_HEAD)


def p1_win(scores, allowed):
    """Tie-breaking strictly by ascending token index 0 < 1 < 2."""
    best = min(allowed, key=lambda k: (-scores[k], k))
    rivals = [scores[best] - scores[k] for k in allowed if k != best]
    margin = min(rivals) if rivals else None
    return best, margin


def p1_decode_field(evidence, arm, selected_pos=(1,), cap=4, forced=None):
    """Independent implementation faithfully following Definition 7 (dup commits b*=1)."""
    cache = [P1_C0]
    prev = None
    emitted = []
    margins = []
    winners = []
    cache_lens = []
    calls = 0

    for t in range(1, cap + 1):
        pt = evidence[min(t, len(evidence)) - 1]
        a_t = p1_vadd(pt, P1_EMB[prev]) if prev is not None else pt
        allowed = (0, 1) if t == 1 else (0, 1, 2)

        if t not in selected_pos or arm == "stock":
            h, kap = p1_block(a_t, list(cache))
            calls += 1
            to_append = [kap]
        elif arm == "dup":
            # Faithfully follow Definition 7: private copies for BOTH b=0 and b=1; commit b*=1.
            h0, kap0 = p1_block(a_t, list(cache))
            h1, kap1 = p1_block(a_t, list(cache))
            calls += 2
            assert_check(h0 == h1 and kap0 == kap1, "dup private branches match")
            h, to_append = h1, [kap1]
        elif arm == "repeat":
            h0, _ = p1_block(a_t, list(cache))
            h1, kap1 = p1_block(h0, list(cache))
            calls += 2
            h, to_append = h1, [kap1]
        elif arm == "repeat_commit_k0":
            # Variant noted in Paper I Section 4.1: read h^(1), commit stock kappa^(0).
            h0, kap0 = p1_block(a_t, list(cache))
            h1, _ = p1_block(h0, list(cache))
            calls += 2
            h, to_append = h1, [kap0]
        elif arm == "bugdup":
            h0, kap0 = p1_block(a_t, list(cache))
            h1, kap1 = p1_block(a_t, list(cache))
            calls += 2
            h, to_append = h0, [kap0, kap1]
        else:
            raise ValueError(f"unknown arm {arm}")

        s = p1_scores(h)
        y, m = p1_win(s, allowed)
        winners.append(y)
        margins.append(m)
        y_commit = forced[t - 1] if (forced is not None and t <= len(forced)) else y
        cache = cache + to_append
        cache_lens.append(len(cache))
        if y_commit == 2:
            return "".join(emitted), True, margins, winners, cache_lens, calls
        emitted.append(P1_TOKENS[y_commit])
        prev = y_commit
    return "".join(emitted), False, margins, winners, cache_lens, calls


# =============================================================================
# Shared exact helpers for Paper II's 58-total invoice (independent)
# =============================================================================
P2_CELLS = ("i1", "i2", "i3", "T")
P2_PARTNER = {
    "16": "18", "18": "16",
    "23": "25", "25": "23",
    "17": "19", "19": "17",
    "58": "56", "56": "58",
}
P2_HYP = {
    "H1": ({"i1": "18", "i2": "23", "i3": "17", "T": "58"}, F(3, 10)),
    "H2": ({"i1": "16", "i2": "25", "i3": "17", "T": "58"}, F(1, 5)),
    "H3": ({"i1": "16", "i2": "23", "i3": "17", "T": "56"}, F(1, 4)),
    "H4": ({"i1": "16", "i2": "23", "i3": "17", "T": "58"}, F(1, 10)),
    "H5": ({"i1": "16", "i2": "23", "i3": "19", "T": "58"}, F(1, 10)),
    "Hbot": ({"i1": "16", "i2": "bot", "i3": "17", "T": "58"}, F(1, 20)),
}
P2_PRIOR = {h: p for h, (_, p) in P2_HYP.items()}
P2_LA, P2_LW = F(1), F(20)


def p2_kernel_val(h, cell, q):
    v = P2_HYP[h][0][cell]
    if q == 1:
        return {v: F(1)}
    if v == "bot":
        return {"other": q, "23": (1 - q) / 2, "25": (1 - q) / 2}
    return {v: q, P2_PARTNER[v]: 1 - q}


def p2_outcomes(cell, q, kernel_fn=p2_kernel_val):
    return sorted({o for h in P2_HYP for o in kernel_fn(h, cell, q)})


def p2_bayes(pi, cell, o, q, kernel_fn=p2_kernel_val):
    num = {h: pi[h] * kernel_fn(h, cell, q).get(o, F(0)) for h in pi}
    z = sum(num.values(), F(0))
    return z, ({h: num[h] / z for h in pi} if z > 0 else None)


def p2_cell_marginal(pi, cell):
    marg = {}
    for h, p in pi.items():
        v = P2_HYP[h][0][cell]
        marg[v] = marg.get(v, F(0)) + p
    return marg


def p2_stop_risk(pi, la=P2_LA, lw=P2_LW):
    tot = F(0)
    for cell in P2_CELLS:
        marg = p2_cell_marginal(pi, cell)
        best_p = max((p for v, p in marg.items() if v != "bot"), default=F(0))
        post_risk = lw * (1 - best_p)
        tot += post_risk if post_risk < la else la
    return tot


def p2_bellman(pi, budget, q, cost, taken=frozenset(), allow_repeat=False):
    best_v = p2_stop_risk(pi)
    best_a = "stop"
    best_tree = None
    if budget == 0:
        return best_v, best_a, best_tree
    for cell in P2_CELLS:
        if (not allow_repeat) and (cell in taken):
            continue
        val = cost
        sub = {}
        for o in p2_outcomes(cell, q):
            z, post = p2_bayes(pi, cell, o, q)
            if z > 0:
                v2, a2, _ = p2_bellman(
                    post, budget - 1, q, cost,
                    taken if allow_repeat else (taken | {cell}),
                    allow_repeat=allow_repeat,
                )
                val += z * v2
                sub[o] = (fmt(z), a2)
        if val < best_v:
            best_v, best_a, best_tree = val, cell, sub
    return best_v, best_a, best_tree


def p2_eval_policy_under_P(policy_fn, pi_P, pi_Q, budget, q_P, q_Q, cost, taken=frozenset(), allow_repeat=False):
    """Evaluate a policy driven by Q-beliefs under true data-generating kernel P."""
    act = policy_fn(pi_Q, budget, taken)
    if act == "stop":
        # Q chooses terminal action per field; evaluate its true loss under pi_P.
        tot = F(0)
        for cell in P2_CELLS:
            mq = p2_cell_marginal(pi_Q, cell)
            mp = p2_cell_marginal(pi_P, cell)
            best_v = max((v for v in mq if v != "bot"), key=lambda v: (mq[v], v))
            if P2_LW * (1 - mq[best_v]) < P2_LA:
                tot += P2_LW * (1 - mp.get(best_v, F(0)))
            else:
                tot += P2_LA
        return tot
    val = cost
    for o in p2_outcomes(act, q_P):
        z_P, post_P = p2_bayes(pi_P, act, o, q_P)
        if z_P > 0:
            z_Q, post_Q = p2_bayes(pi_Q, act, o, q_Q)
            if z_Q == 0:
                # Proposition 6 zero-likelihood fallback: abstain on all four fields.
                val += z_P * (len(P2_CELLS) * P2_LA)
            else:
                val += z_P * p2_eval_policy_under_P(
                    policy_fn, post_P, post_Q, budget - 1, q_P, q_Q, cost,
                    taken if allow_repeat else (taken | {act}),
                    allow_repeat=allow_repeat,
                )
    return val


# =============================================================================
# PART A: Independent reproduction of Paper I and Paper II constructed numbers
# =============================================================================
def reproduce_paper1():
    docs = {
        "A": ("17", [(F(2), F(-2)), (F(2), F(-1)), (F(-4), F(-4))]),
        "B": ("71", [(F(0), F(3)), (F(0), F(-2)), (F(-4), F(-4))]),
        "C": ("17", [(F(3), F(1)), (F(2), F(-3)), (F(-4), F(-4))]),
    }
    expected_table2 = {
        ("A", "stock"): ("11", [F(2), F(1, 2), F(25, 2)], False),
        ("A", "dup"): ("11", [F(2), F(1, 2), F(25, 2)], False),
        ("A", "repeat"): ("17", [F(3, 4), F(1, 6), F(87, 8)], False),
        ("A", "bugdup"): ("11", [F(2), F(5, 4), F(61, 5)], True),
        ("B", "stock"): ("71", [F(4), F(1, 6), F(49, 4)], False),
        ("B", "dup"): ("71", [F(4), F(1, 6), F(49, 4)], False),
        ("B", "repeat"): ("77", [F(27, 4), F(1, 6), F(57, 8)], False),
        ("B", "bugdup"): ("77", [F(4), F(1, 2), F(49, 5)], False),
        ("C", "stock"): ("71", [F(1, 2), F(10, 3), F(21, 2)], False),
        ("C", "dup"): ("71", [F(1, 2), F(10, 3), F(21, 2)], False),
        ("C", "repeat"): ("71", [F(15, 4), F(5, 2), F(35, 4)], True),
        ("C", "bugdup"): ("71", [F(1, 2), F(13, 4), F(48, 5)], False),
    }
    for d, (gold, ev) in docs.items():
        for arm in ("stock", "dup", "repeat", "bugdup"):
            s, term, mgs, _, lens, calls = p1_decode_field(ev, arm)
            exp_s, exp_mgs, exp_post = expected_table2[(d, arm)]
            assert_check(term and s == exp_s and mgs == exp_mgs and (min(mgs) >= 1) == exp_post,
                         f"Paper I Table 2 {d}/{arm}")
            assert_check(calls == (3 if arm == "stock" else 4), f"Paper I calls {d}/{arm}")
            assert_check(lens == ([3, 4, 5] if arm == "bugdup" else [2, 3, 4]), f"Paper I cache lens {d}/{arm}")

    # 15,625-case change-of-winner grid
    grid_s = [F(k, 2) for k in range(5)]
    grid_d = [F(k, 2) for k in range(-2, 3)]
    cases = changes = bnd_changes = 0
    for s in itertools.product(grid_s, repeat=3):
        a, m = p1_win(s, (0, 1, 2))
        for delta in itertools.product(grid_d, repeat=3):
            cases += 1
            s2 = tuple(s[i] + delta[i] for i in range(3))
            j, _ = p1_win(s2, (0, 1, 2))
            eps = max(abs(x) for x in delta)
            if j != a:
                changes += 1
                mj = s[a] - s[j]
                assert_check((delta[j] - delta[a] > mj) if a < j else (delta[j] - delta[a] >= mj),
                             "Theorem 12 part 2")
                assert_check(not (m > 2 * eps), "Theorem 12 part 3 stability")
                if m == 2 * eps and eps > 0:
                    bnd_changes += 1
                    assert_check(j < a and delta[j] == eps and delta[a] == -eps, "Theorem 12 part 3 boundary")
    assert_check((cases, changes, bnd_changes) == (15625, 5415, 65), "Example 13 grid counts")

    # 2,401-document forced linked-state grid
    vals = [F(k) for k in range(-3, 4)]
    p3 = (F(-4), F(-4))
    agree1_diff_field = 0
    mismatches = 0
    for a1, a2, b1, b2 in itertools.product(vals, repeat=4):
        ev = [(a1, a2), (b1, b2), p3]
        st = p1_decode_field(ev, "stock")
        rp = p1_decode_field(ev, "repeat")
        if st[3][0] == rp[3][0] and st[0] != rp[0]:
            agree1_diff_field += 1
        for arm, res in (("stock", st), ("repeat", rp)):
            for gold in ("11", "17", "71", "77"):
                path = [P1_TOKENS.index(c) for c in gold] + [2]
                _, _, _, fw, _, _ = p1_decode_field(ev, arm, forced=path)
                crit = len(fw) >= len(path) and fw[:len(path)] == path
                if crit != (res[1] and res[0] == gold):
                    mismatches += 1
    assert_check(mismatches == 0 and agree1_diff_field == 174, "Section 7.6 2401-doc grid")

    # Proposition 19 example & statistics
    assert_check(r4(-math.log(33 / 100)) == 1.1087 and r4(-math.log(4851 / 10000)) == 0.7234,
                 "Prop 19 NLLs")
    assert_check(r4(math.sqrt(math.log(2 * 10 / 0.05) / (2 * 200))) == 0.1224, "Eq (13) optimism")
    assert_check(r4(math.sqrt(2 * math.log(2 / 0.05) / 60)) == 0.3507, "Hoeffding m=60")
    assert_check(r4(math.sqrt(2 * math.log(2 / 0.05) / 400)) == 0.1358, "Hoeffding m=400")
    assert_check(r4(math.sqrt(2 * math.log(2 / 0.0125) / 400)) == 0.1593, "Hoeffding Bonferroni k=4")
    assert_check(math.ceil(2 * math.log(2 / 0.05) / 0.05**2) == 2952, "m for 0.05")
    assert_check(math.ceil(2 * math.log(2 / 0.0125) / 0.05**2) == 4061, "m for 0.05 Bonf")
    assert_check(math.ceil(2 * math.log(2 / 0.05) / 0.01**2) == 73778, "m for 0.01")

    # Sign test power planning (Section 14)
    def sign_tail(r, d):
        return F(sum(math.comb(d, k) for k in range(r, d + 1)), 2**d)

    def crit_r(d, alpha=F(1, 20)):
        for r in range(d + 2):
            if sign_tail(r, d) <= alpha:
                return r
        return d + 1

    def sign_power(m, dprob, rho):
        tot = 0.0
        for d in range(m + 1):
            pd = math.comb(m, d) * (dprob**d) * ((1 - dprob) ** (m - d))
            r = crit_r(d)
            if r <= d:
                pr = sum(math.comb(d, k) * (rho**k) * ((1 - rho) ** (d - k)) for k in range(r, d + 1))
                tot += pd * pr
        return tot

    assert_check(sign_tail(7, 8) == F(9, 256) and sign_tail(3, 4) == F(5, 16), "Sign tails")
    assert_check(r4(sign_power(100, 0.10, 0.80)) == 0.4833, "Power m=100 rho=0.80")
    assert_check(r4(sign_power(200, 0.10, 0.80)) == 0.8328, "Power m=200 rho=0.80")
    assert_check(r4(sign_power(100, 0.10, 0.50)) == 0.0234, "Null size m=100 rho=0.50")

    return {
        "table2_reproduced": True,
        "cow_grid": {"cases": cases, "changes": changes, "boundary_changes": bnd_changes},
        "forced_grid": {"documents": 2401, "mismatches": mismatches, "agree1_diff_field": agree1_diff_field},
        "sign_power": {
            "m100_rho80": r4(sign_power(100, 0.10, 0.80)),
            "m200_rho80": r4(sign_power(200, 0.10, 0.80)),
            "m100_rho50": r4(sign_power(100, 0.10, 0.50)),
        },
    }


def reproduce_paper2():
    assert_check(sum(P2_PRIOR.values(), F(0)) == 1, "Paper II prior sums to 1")
    assert_check(p2_stop_risk(P2_PRIOR) == 4, "Paper II prior stop risk = 4")
    c = F(1, 10)
    # Exact kernel Bellman (no repeat cell)
    e1 = p2_bellman(P2_PRIOR, 1, F(1), c, allow_repeat=False)
    e2 = p2_bellman(P2_PRIOR, 2, F(1), c, allow_repeat=False)
    e3 = p2_bellman(P2_PRIOR, 3, F(1), c, allow_repeat=False)
    assert_check((e1[0], e1[1]) == (F(11, 5), "i1"), "Paper II exact b=1")
    assert_check((e2[0], e2[1]) == (F(107, 100), "i1"), "Paper II exact b=2")
    assert_check(e3[0] == F(93, 200), "Paper II exact b=3")

    # Noisy q=9/10 Bellman (with author's unstated no-repeat-cell restriction)
    q = F(9, 10)
    n1 = p2_bellman(P2_PRIOR, 1, q, c, allow_repeat=False)
    n2 = p2_bellman(P2_PRIOR, 2, q, c, allow_repeat=False)
    n3 = p2_bellman(P2_PRIOR, 3, q, c, allow_repeat=False)
    assert_check((n1[0], n1[1]) == (F(87, 25), "i3"), "Paper II noisy b=1 (no repeat)")
    assert_check((n2[0], n2[1]) == (F(1609, 500), "i2"), "Paper II noisy b=2 (no repeat)")
    assert_check((n3[0], n3[1]) == (F(57533, 20000), "i2"), "Paper II noisy b=3 (no repeat)")

    # Example 15 misspecification on i2
    prior_i2 = {"23": F(3, 4), "25": F(1, 5), "bot": F(1, 20)}

    def k_i2(acc):
        return {
            "23": {"23": acc, "25": 1 - acc},
            "25": {"25": acc, "23": 1 - acc},
            "bot": {"other": acc, "23": (1 - acc) / 2, "25": (1 - acc) / 2},
        }

    Q, P = k_i2(F(9, 10)), k_i2(F(3, 5))

    def post_i2(K, o):
        num = {v: prior_i2[v] * K[v].get(o, F(0)) for v in prior_i2}
        z = sum(num.values(), F(0))
        return z, {v: num[v] / z for v in prior_i2}

    _, q23 = post_i2(Q, "23")
    _, p23 = post_i2(P, "23")
    assert_check(q23["23"] == F(30, 31) and p23["23"] == F(5, 6), "Example 15 posteriors")
    tv23 = sum(abs(q23[v] - p23[v]) for v in prior_i2) / 2
    assert_check(tv23 == F(25, 186), "Example 15 TV")
    regret23 = P2_LW * (1 - p23["23"]) - P2_LA
    assert_check(regret23 == F(7, 3) and P2_LW * tv23 == F(250, 93), "Example 15 regret and refined bound")

    exp_reg = F(0)
    exp_tv = F(0)
    for o in ("23", "25", "other"):
        zp, pp = post_i2(P, o)
        _, qq = post_i2(Q, o)
        exp_tv += zp * sum(abs(qq[v] - pp[v]) for v in prior_i2) / 2
        q_best = max(("23", "25"), key=lambda v: qq[v])
        p_best = max(("23", "25"), key=lambda v: pp[v])
        r_q = P2_LW * (1 - pp[q_best]) if P2_LW * (1 - qq[q_best]) < P2_LA else P2_LA
        r_p = min(P2_LA, P2_LW * (1 - pp[p_best]))
        exp_reg += zp * (r_q - r_p)
    assert_check(exp_reg == F(63, 50) and exp_tv == F(16167, 63860), "Example 15 expected regret/TV")

    # Example 16 support failure
    p23_no_bot = (F(15, 19) * F(9, 10)) / (F(15, 19) * F(9, 10) + F(4, 19) * F(1, 10))
    assert_check(p23_no_bot == F(135, 139) and p23_no_bot > F(19, 20), "Example 16 support failure")

    # Table 3 same-source smudge model
    for n, exp_c, exp_n in ((1, F(6, 41), F(6, 41)), (2, F(24, 199), F(12, 187)), (3, F(96, 971), F(24, 899))):
        jc = F(1, 2) * F(4, 5) ** n
        jn = F(2, 5) ** n
        pc = (F(3, 10) * jc) / (F(3, 10) * jc + F(7, 10))
        pn = (F(3, 10) * jn) / (F(3, 10) * jn + F(7, 10))
        assert_check(pc == exp_c and pn == exp_n, f"Table 3 same-source n={n}")

    return {
        "exact_bellman_no_repeat": {"b1": fmt(e1[0]), "b2": fmt(e2[0]), "b3": fmt(e3[0])},
        "noisy_bellman_no_repeat": {"b1": fmt(n1[0]), "b2": fmt(n2[0]), "b3": fmt(n3[0])},
        "example15_reproduced": True,
        "table3_reproduced": True,
    }


# =============================================================================
# PART B1: Referee independent counterexamples & challenges for Paper I
# =============================================================================
def paper1_challenges():
    out = {}

    # -------------------------------------------------------------------------
    # P1-C1: Nonlinear identical score processor breaks Corollary 14 (p. 8)
    # -------------------------------------------------------------------------
    # Standard multiplicative repetition penalty rho = 2 on repeated token a:
    # P_rep(z) = z / rho if z > 0 else z * rho.
    rho = F(2)
    wa, wj = (F(1), F(0)), (F(0), F(1))  # ||w_j - w_a||_2 = sqrt(2)
    nh = (F(-1), F(-5, 2))
    nh_prime = (F(-13, 10), F(-5, 2))
    s_raw = (wa[0] * nh[0] + wa[1] * nh[1], wj[0] * nh[0] + wj[1] * nh[1])
    s_raw_p = (wa[0] * nh_prime[0] + wa[1] * nh_prime[1], wj[0] * nh_prime[0] + wj[1] * nh_prime[1])

    def rep_pen(score, penalized):
        if not penalized:
            return score
        return score / rho if score > 0 else score * rho

    s_proc = (rep_pen(s_raw[0], True), rep_pen(s_raw[1], False))
    s_proc_p = (rep_pen(s_raw_p[0], True), rep_pen(s_raw_p[1], False))
    # Before perturbation: s_proc = (-2, -5/2) => winner a (index 0), m_proc = 1/2
    # After perturbation:  s_proc' = (-13/5, -5/2) => winner j (index 1)!
    w_before, m_proc = p1_win(s_proc, (0, 1))
    w_after, _ = p1_win(s_proc_p, (0, 1))
    m_raw = s_raw[0] - s_raw[1]
    dh_norm = float(abs(nh_prime[0] - nh[0]))  # 0.3 exact
    wdiff_norm = math.sqrt(2.0)
    bound_proc = float(m_proc) / wdiff_norm
    bound_raw = float(m_raw) / wdiff_norm
    assert_check(w_before == 0 and w_after == 1, "P1-C1 winner flips under identical repetition penalty")
    assert_check(dh_norm < bound_proc and dh_norm < bound_raw,
                 "P1-C1 ||N(h')-N(h)||_2 strictly below BOTH processed and raw Corollary 14 bounds")

    # Also verify Corollary 14 reversed strictness at a < j: equality holds yet winner stays a!
    # w_0=(1,0), w_1=(0,1), N(h)=(1,0) => s=(1,0), a=0 < j=1, m=1.
    # Take N(h')=(1/2, 1/2) => ||N(h')-N(h)||_2 = 1/sqrt(2) == m / ||w_1 - w_0||_2, s'=(1/2, 1/2) => winner STILL 0!
    s_eq_p = (F(1, 2), F(1, 2))
    w_eq, _ = p1_win(s_eq_p, (0, 1))
    assert_check(w_eq == 0, "P1-C1 at a < j equality ||dh||_2 = m/||w_j-w_a||_2 keeps winner a")

    out["P1_C1_corollary14_rep_penalty"] = {
        "s_raw": fmt(s_raw),
        "s_raw_prime": fmt(s_raw_p),
        "s_proc": fmt(s_proc),
        "s_proc_prime": fmt(s_proc_p),
        "winner_before": w_before,
        "winner_after": w_after,
        "norm_delta_N": dh_norm,
        "cor14_bound_processed": r4(bound_proc),
        "cor14_bound_raw": r4(bound_raw),
        "equality_keeps_a_when_a_lt_j": (w_eq == 0),
    }

    # -------------------------------------------------------------------------
    # P1-C2: Counterexamples to Proposition 19 (Parts 1 & 2) and Theorem 17
    # -------------------------------------------------------------------------
    # (a) Guard exclusion: gold z* = ("1", "1", "|"), raw probs (9/10, 9/10, 9/10)
    ell_tf_guard = -3.0 * math.log(0.9)
    assert_check(ell_tf_guard < math.log(2.0), "P1-C2a ell_TF < ln 2")
    # At step 2, 1-gram no-repeat guard sets A_2 = {1 ("7"), 2 ("|")}, excluding 0 ("1") => Y_phi = 0.
    scores_step2 = (math.log(0.9), math.log(0.06), math.log(0.04))
    w2_guarded, _ = p1_win(scores_step2, (1, 2))
    assert_check(w2_guarded != 0, "P1-C2a guard excludes gold token despite ell_TF < ln 2")

    # (b) Raw-vs-processed softmax mismatch: raw logits (3, 2.2, -10) at step 1, p2=0.999
    z_step1 = math.exp(3.0) + math.exp(2.2) + math.exp(-10.0)
    p1_raw = math.exp(3.0) / z_step1
    ell_tf_proc = -math.log(p1_raw) - math.log(0.999)
    assert_check(p1_raw > 0.5 and ell_tf_proc < math.log(2.0), "P1-C2b raw ell_TF < ln 2")
    # Repetition penalty 1.5 on token 0 => processed logit 3.0/1.5 = 2.0 < 2.2 => rival wins!
    assert_check(3.0 / 1.5 < 2.2, "P1-C2b repetition penalty flips greedy winner")

    # (c) Post-delimiter structural corruption in Paper I's own toy decoder (Theorem 17 gap)
    ev_post = [(F(2), F(-2)), (F(1), F(0)), (F(-4), F(-4)), (F(1), F(1))]
    post_res = {}
    for arm in ("stock", "repeat"):
        cache = [P1_C0]
        prev = None
        toks = []
        mgs = []
        for t in range(1, 5):
            a_t = p1_vadd(ev_post[t - 1], P1_EMB[prev]) if prev is not None else ev_post[t - 1]
            allowed = (0, 1) if t == 1 else (0, 1, 2)
            h0, kap0 = p1_block(a_t, list(cache))
            if arm == "repeat" and t == 1:
                h, kap = p1_block(h0, list(cache))
            else:
                h, kap = h0, kap0
            y, m = p1_win(p1_scores(h), allowed)
            toks.append(P1_TOKENS[y])
            mgs.append(m)
            cache = cache + [kap]
            prev = y
        post_res[arm] = {"tokens": toks, "margins": fmt(mgs)}
    assert_check(post_res["stock"]["tokens"][:3] == ["1", "7", "|"] == post_res["repeat"]["tokens"][:3],
                 "P1-C2d both arms emit exact field 17|")
    assert_check(post_res["stock"]["tokens"][3] == "1" and post_res["repeat"]["tokens"][3] == "7",
                 "P1-C2d step 4 diverges post-delimiter solely from step-1 cache entry")

    out["P1_C2_prop19_thm17_counterexamples"] = {
        "guard_exclusion_ell_TF": r4(ell_tf_guard),
        "ln2": r4(math.log(2.0)),
        "rep_penalty_raw_p1": r4(p1_raw),
        "rep_penalty_ell_TF": r4(ell_tf_proc),
        "post_delimiter_toy": post_res,
    }

    # -------------------------------------------------------------------------
    # P1-C3: Two-field downstream spillover (E[D | not S] < 0) & kappa^(0)-commit
    # -------------------------------------------------------------------------
    # Field 1 (steps 1-3, in S, P={1}): BOTH arms emit exact "17|" with strict positive margins.
    # Field 2 (steps 4-6, outside S, no repeat!): printed label = "17".
    # Stock emits "17|"; repeat flips step 4 from "1" to "7", emitting "71|" (regression outside S!).
    ev_2f = [(F(2), F(-2)), (F(1), F(0)), (F(-4), F(-4)), (F(1), F(1)), (F(1), F(0)), (F(-4), F(-4))]
    spill = {}
    for arm in ("stock", "repeat"):
        cache = [P1_C0]
        prev = None
        fields = []
        cur = []
        mgs = []
        for t in range(1, 7):
            a_t = p1_vadd(ev_2f[t - 1], P1_EMB[prev]) if prev is not None else ev_2f[t - 1]
            allowed = (0, 1) if t in (1, 4) else (0, 1, 2)
            h0, kap0 = p1_block(a_t, list(cache))
            if arm == "repeat" and t == 1:
                h, kap = p1_block(h0, list(cache))
            else:
                h, kap = h0, kap0
            y, m = p1_win(p1_scores(h), allowed)
            assert_check(m > 0, f"P1-C3 strict positive margin at t={t} arm={arm}")
            mgs.append(m)
            cache = cache + [kap]
            if y == 2:
                fields.append("".join(cur))
                cur = []
            else:
                cur.append(P1_TOKENS[y])
            prev = y
        spill[arm] = {"fields": fields, "margins": fmt(mgs)}
    assert_check(spill["stock"]["fields"][0] == "17" and spill["repeat"]["fields"][0] == "17",
                 "P1-C3 Field 1 identical in both arms")
    assert_check(spill["stock"]["fields"][1] != spill["repeat"]["fields"][1],
                 "P1-C3 Field 2 outside S diverges purely from Field 1 cache entry")

    # kappa^(0)-commit variant on Documents A, B, C and 2,401 grid
    docs = {
        "A": ("17", [(F(2), F(-2)), (F(2), F(-1)), (F(-4), F(-4))]),
        "B": ("71", [(F(0), F(3)), (F(0), F(-2)), (F(-4), F(-4))]),
        "C": ("17", [(F(3), F(1)), (F(2), F(-3)), (F(-4), F(-4))]),
    }
    k0_docs = {}
    for d, (gold, ev) in docs.items():
        s, term, mgs, _, _, _ = p1_decode_field(ev, "repeat_commit_k0")
        k0_docs[d] = {"field": s, "exact": s == gold, "margins": fmt(mgs), "posted": min(mgs) >= 1}
    assert_check(k0_docs["A"]["field"] == "11" and not k0_docs["A"]["exact"], "k0-commit loses A recovery")
    assert_check(k0_docs["B"]["field"] == "71" and k0_docs["B"]["exact"], "k0-commit avoids B regression")
    assert_check(k0_docs["C"]["field"] == "71" and k0_docs["C"]["posted"], "k0-commit still posts C wrong")

    vals = [F(k) for k in range(-3, 4)]
    p3 = (F(-4), F(-4))
    diff_st_k1 = diff_st_k0 = diff_k1_k0 = 0
    for a1, a2, b1, b2 in itertools.product(vals, repeat=4):
        ev = [(a1, a2), (b1, b2), p3]
        fs = p1_decode_field(ev, "stock")[0]
        fk1 = p1_decode_field(ev, "repeat")[0]
        fk0 = p1_decode_field(ev, "repeat_commit_k0")[0]
        diff_st_k1 += (fs != fk1)
        diff_st_k0 += (fs != fk0)
        diff_k1_k0 += (fk1 != fk0)
    assert_check((diff_st_k1, diff_st_k0, diff_k1_k0) == (517, 343, 212), "k0-commit 2401 grid counts")

    out["P1_C3_spillover_and_k0_commit"] = {
        "two_field_spillover": spill,
        "k0_commit_ABC": k0_docs,
        "k0_commit_grid_diffs": {
            "stock_vs_repeat_k1": diff_st_k1,
            "stock_vs_repeat_k0": diff_st_k0,
            "repeat_k1_vs_repeat_k0": diff_k1_k0,
        },
    }

    # -------------------------------------------------------------------------
    # P1-C4: Decision policy sample size, sign-test reversal, false falsification
    # -------------------------------------------------------------------------
    # (a) Exact Hoeffding m for (D2) kappa_max = 0.001 (even if observed Delta_crit = 0)
    m_d2_one_sided = math.ceil(2.0 * math.log(1.0 / 0.05) / (0.001**2))
    m_d2_two_sided = math.ceil(2.0 * math.log(2.0 / 0.05) / (0.001**2))
    m_d1_hw002_two = math.ceil(2.0 * math.log(2.0 / 0.05) / (0.02**2))
    assert_check(m_d2_one_sided == 5991465 and m_d2_two_sided == 7377759,
                 "P1-C4 (D2) requires ~6-7.4 million families, not tens of thousands")

    # (b) Sign test vs equal-family mean reversal when n_f = 10:
    # 3/4 of discordant families have D_f = +1/10, 1/4 have D_f = -4/5 => E[D_f | disc] = -1/8 < 0
    mean_disc = F(3, 4) * F(1, 10) + F(1, 4) * F(-4, 5)
    assert_check(mean_disc == F(-1, 8) and mean_disc < 0, "P1-C4 true equal-family mean is strictly negative")
    # At D = 20 discordant families, one-sided sign test critical value (alpha = 0.05) is r = 15:
    p_tail_15 = F(sum(math.comb(20, k) for k in range(15, 21)), 2**20)
    p_tail_14 = F(sum(math.comb(20, k) for k in range(14, 21)), 2**20)
    assert_check(p_tail_15 <= F(1, 20) < p_tail_14, "P1-C4 D=20 critical r=15")
    # Rejection probability under P(D_f > 0 | disc) = 3/4:
    rej_prob_neg_mean = sum(math.comb(20, k) * (0.75**k) * (0.25 ** (20 - k)) for k in range(15, 21))
    assert_check(rej_prob_neg_mean > 0.61, "P1-C4 sign test falsely proclaims gain with prob > 0.61 despite negative mean")

    # (c) False-falsification probability P(R <= G) under Section 14's 'R <= G falsifies' rule
    def prob_R_le_G(m, dprob, rho):
        tot = 0.0
        for d in range(m + 1):
            pd = math.comb(m, d) * (dprob**d) * ((1 - dprob) ** (m - d))
            pr = sum(math.comb(d, k) * (rho**k) * ((1 - rho) ** (d - k)) for k in range(0, d // 2 + 1))
            tot += pd * pr
        return tot

    ff_probs = {f"rho_{int(r*100)}": r4(prob_R_le_G(100, 0.10, r)) for r in (0.55, 0.60, 0.65, 0.70, 0.80)}
    assert_check(ff_probs["rho_60"] == 0.3173 and ff_probs["rho_65"] == 0.2122 and ff_probs["rho_80"] == 0.0331,
                 "P1-C4 exact false-falsification rates for R <= G on helpful treatments")

    # (d) Range-2 post-selection optimism vs range-1 Eq (13)
    t_range1 = math.sqrt(math.log(2 * 10 / 0.05) / (2 * 200))
    t_range2 = math.sqrt(2 * math.log(2 * 10 / 0.05) / 200)
    assert_check(r4(t_range2) == 0.2448 and abs(t_range2 - 2 * t_range1) < 1e-12,
                 "P1-C4 range-2 post-selection optimism is 2x Eq (13)")

    out["P1_C4_statistical_audits"] = {
        "D2_m_one_sided_0001": m_d2_one_sided,
        "D2_m_two_sided_0001": m_d2_two_sided,
        "D1_m_two_sided_002": m_d1_hw002_two,
        "sign_vs_mean_reversal": {
            "true_mean_given_discordant": fmt(mean_disc),
            "D": 20,
            "critical_r": 15,
            "false_positive_direction_prob": r4(rej_prob_neg_mean),
        },
        "false_falsification_P_R_le_G_m100_d010": ff_probs,
        "post_selection_M10_nv200_range1_vs_range2": [r4(t_range1), r4(t_range2)],
    }

    # -------------------------------------------------------------------------
    # P1-C5: Eq (17) E[D_f | f] collapse vs size-conditional vs ratio estimand
    # -------------------------------------------------------------------------
    # Two family strata in F (prob 1/2 each):
    #   small families (n=1): half have D=+1, half have D=0  => E[D | n=1] = 1/2
    #   large families (n=9): half have D=0,  half have D=-1 => E[D | n=9] = -1/2
    # Equal-family mean: Delta_eq = 0.
    # Population ratio estimand: E[n*D]/E[n] = (0.5*1*0.5 + 0.5*9*(-0.5)) / (0.5*1 + 0.5*9) = -2 / 5 = -0.4.
    # Size-conditional target Delta_w(n_1, n_2) for m=2 varies randomly across draws of (n_1, n_2):
    #   (1,1) -> +1/2; (1,9) or (9,1) -> (1/10)(1/2) + (9/10)(-1/2) = -2/5; (9,9) -> -1/2!
    delta_eq = F(1, 2) * F(1, 2) + F(1, 2) * F(-1, 2)
    delta_pool = (F(1, 2) * 1 * F(1, 2) + F(1, 2) * 9 * F(-1, 2)) / (F(1, 2) * 1 + F(1, 2) * 9)
    dw_11 = F(1, 2)
    dw_19 = F(1, 10) * F(1, 2) + F(9, 10) * F(-1, 2)
    dw_99 = F(-1, 2)
    e_dw = F(1, 4) * dw_11 + F(1, 2) * dw_19 + F(1, 4) * dw_99
    assert_check(delta_eq == 0 and delta_pool == F(-2, 5), "P1-C5 Delta_eq != Delta_pool")
    assert_check(e_dw == F(-1, 5) and e_dw != delta_pool,
                 "P1-C5 expectation of size-conditional estimand != population ratio estimand")

    out["P1_C5_eq17_estimands"] = {
        "Delta_eq": fmt(delta_eq),
        "Delta_pool_ratio": fmt(delta_pool),
        "Delta_w_by_sizes_m2": {"(1,1)": fmt(dw_11), "(1,9)": fmt(dw_19), "(9,9)": fmt(dw_99)},
        "E_of_random_Delta_w_m2": fmt(e_dw),
    }
    return out


# =============================================================================
# PART B2: Referee independent counterexamples & challenges for Paper II
# =============================================================================
def paper2_challenges():
    out = {}
    c = F(1, 10)
    q9 = F(9, 10)

    # -------------------------------------------------------------------------
    # P2-C1: Hidden no-repeat-cell constraint in Theorem 8 & Example 13
    # -------------------------------------------------------------------------
    r1 = p2_bellman(P2_PRIOR, 1, q9, c, allow_repeat=True)
    r2 = p2_bellman(P2_PRIOR, 2, q9, c, allow_repeat=True)
    r3 = p2_bellman(P2_PRIOR, 3, q9, c, allow_repeat=True)
    n2 = p2_bellman(P2_PRIOR, 2, q9, c, allow_repeat=False)
    n3 = p2_bellman(P2_PRIOR, 3, q9, c, allow_repeat=False)
    assert_check(r1[0] == F(87, 25) and r1[1] == "i3", "P2-C1 b=1 unchanged")
    assert_check(r2[0] == F(59, 20) and r2[1] == "i1" and r2[0] < n2[0],
                 "P2-C1 allowing repeat flips b=2 first crop i2->i1 and lowers value 1609/500 -> 59/20")
    assert_check(r3[0] == F(387131, 160000) and r3[0] < n3[0],
                 "P2-C1 allowing repeat lowers b=3 value 57533/20000 -> 387131/160000")

    # Verify sequential history-dependent kappa(16 | 18, eta) reproduces Table 3 exactly
    pi18 = F(3, 10)
    seq_posts = []
    for step in range(1, 4):
        lik18 = F(2, 5) if step == 1 else F(4, 5)  # P(O_step=16 | H=18, O_{<step}=16^{step-1})
        pi18 = (pi18 * lik18) / (pi18 * lik18 + (1 - pi18) * F(1))
        seq_posts.append(pi18)
    assert_check(seq_posts == [F(6, 41), F(24, 199), F(96, 971)],
                 "P2-C1 sequential history-dependent kernel reproduces Table 3")

    out["P2_C1_hidden_no_repeat_constraint"] = {
        "no_repeat_b2": {"first": n2[1], "value": fmt(n2[0]), "float": r4(float(n2[0]))},
        "allow_repeat_b2": {"first": r2[1], "value": fmt(r2[0]), "float": r4(float(r2[0])), "tree": r2[2]},
        "no_repeat_b3": {"first": n3[1], "value": fmt(n3[0]), "float": r4(float(n3[0]))},
        "allow_repeat_b3": {"first": r3[1], "value": fmt(r3[0]), "float": r4(float(r3[0])), "tree": r3[2]},
        "sequential_history_kernel_table3": fmt(seq_posts),
    }

    # -------------------------------------------------------------------------
    # P2-C2: Theorem 14 fails to bound sequential Bellman regret (0 KL, huge regret)
    # -------------------------------------------------------------------------
    # True P: exact crops (q_P = 1). Misspecified Q: uninformative crops (q_Q = 1/2).
    q_uninf = F(1, 2)
    seq_regrets = {}
    for b in (1, 2, 3):
        vq, aq, _ = p2_bellman(P2_PRIOR, b, q_uninf, c, allow_repeat=False)
        vp, ap, _ = p2_bellman(P2_PRIOR, b, F(1), c, allow_repeat=False)
        assert_check(aq == "stop" and vq == 4, f"P2-C2 Q-Bellman stops immediately at b={b}")
        # Under Q-Bellman policy (tau=0, empty history G=emptyset), KL(P_{H,G} || Q_{H,G}) = 0!
        # True sequential loss of Q-Bellman policy is 4; optimal P-Bellman loss is vp.
        regret_seq = F(4) - vp
        assert_check(regret_seq > 0, f"P2-C2 positive sequential regret at b={b} despite 0 KL")
        seq_regrets[f"b{b}"] = {
            "Q_policy_first": aq,
            "KL_along_Q_policy": 0,
            "thm14_bound": 0,
            "true_V_P_of_piQ": fmt(F(4)),
            "true_V_P_of_piP": fmt(vp),
            "true_sequential_regret": fmt(regret_seq),
            "true_sequential_regret_float": r4(float(regret_seq)),
        }

    # Converse: overconfident Q (thinks q_Q = 1 exact) when true P is uninformative (q_P = 1/2)
    # At b=1, Q crops i1 (cost 1/10) and trusts the coin flip as exact (posts all 4 fields on "18", posts i1 on "16")!
    def q_exact_policy(pi_q, rem_b, taken):
        _, act, _ = p2_bellman(pi_q, rem_b, F(1), c, taken=taken, allow_repeat=False)
        return act

    v_overconf_b1 = p2_eval_policy_under_P(q_exact_policy, P2_PRIOR, P2_PRIOR, 1, q_uninf, F(1), c)
    # True P-Bellman at q_P = 1/2 stops immediately with risk 4!
    v_opt_uninf_b1, a_opt_uninf_b1, _ = p2_bellman(P2_PRIOR, 1, q_uninf, c, allow_repeat=False)
    assert_check(a_opt_uninf_b1 == "stop" and v_opt_uninf_b1 == 4, "P2-C2 true optimum at q=1/2 is stop")
    reg_overconf_b1 = v_overconf_b1 - v_opt_uninf_b1
    assert_check(reg_overconf_b1 > 10, "P2-C2 severe sequential regret under overconfident Q")

    # Sharpness of Theorem 14 Part 2 (2 * R * TV attained in limit / at tie)
    # P_g = (1, 0), Q_g = (1/2, 1/2), l(a1)=(0, 20), l(a2)=(20, 0) => TV=1/2, regret=20 == 2*20*(1/2)
    assert_check(F(20) == 2 * F(20) * F(1, 2), "P2-C2 Theorem 14 Part 2 constant 2R is tight")

    out["P2_C2_sequential_bellman_regret"] = {
        "underconfident_Q_zero_KL": seq_regrets,
        "overconfident_Q_b1": {
            "true_loss_of_piQ": fmt(v_overconf_b1),
            "true_opt_loss": fmt(v_opt_uninf_b1),
            "true_sequential_regret": fmt(reg_overconf_b1),
            "true_sequential_regret_float": r4(float(reg_overconf_b1)),
        },
        "thm14_part2_constant_2R_tight": True,
    }

    # -------------------------------------------------------------------------
    # P2-C3: Row-misbinding box-anchor trap on H5 (Section 6 ignores mechanism!)
    # -------------------------------------------------------------------------
    # Under H5 (row-3 misbinding: 17 is quantity, amount is 19), if crop box Gamma_{i3}
    # re-crops the misbound quantity box, true kernel P reads "17" with prob 9/10 (not "19"!).
    def k_misbound_P(h, cell, q):
        if cell == "i3" and h == "H5":
            return {"17": q, "19": 1 - q}  # misbound box still shows quantity "17"!
        return p2_kernel_val(h, cell, q)

    z_p17, post_p17 = p2_bayes(P2_PRIOR, "i3", "17", q9, kernel_fn=k_misbound_P)
    z_q17, post_q17 = p2_bayes(P2_PRIOR, "i3", "17", q9, kernel_fn=p2_kernel_val)
    p_true_i3_17 = p2_cell_marginal(post_p17, "i3")["17"]
    p_model_i3_17 = p2_cell_marginal(post_q17, "i3")["17"]
    assert_check(p_model_i3_17 == F(81, 82) and p_model_i3_17 > F(19, 20),
                 "P2-C3 model Q posts i3=17 with 81/82 confidence")
    assert_check(p_true_i3_17 == F(9, 10) and p_true_i3_17 < F(19, 20),
                 "P2-C3 true posterior P(i3=17 | O=17) = 9/10 < 19/20 (abstain is Bayes optimal)")
    true_risk_post17 = P2_LW * (1 - p_true_i3_17)  # 20 * 1/10 = 2
    regret_misbound_17 = true_risk_post17 - P2_LA   # 1 review unit
    pop_crit_wrong_i3 = P2_PRIOR["H5"] * q9          # (1/10)*(9/10) = 9/100
    assert_check(true_risk_post17 == 2 and regret_misbound_17 == 1 and pop_crit_wrong_i3 == F(9, 100),
                 "P2-C3 misbinding regret and critical wrong-posting rate")

    out["P2_C3_row_misbinding_box_trap"] = {
        "P_O_is_17_under_P": fmt(z_p17),
        "model_Q_post_i3_17": fmt(p_model_i3_17),
        "true_P_post_i3_17": fmt(p_true_i3_17),
        "model_action": "post 17",
        "true_optimal_action": "abstain",
        "true_risk_of_model_action": fmt(true_risk_post17),
        "regret_on_O17": fmt(regret_misbound_17),
        "critical_wrong_post_rate_given_H5": fmt(q9),
        "population_critical_wrong_post_rate_i3": fmt(pop_crit_wrong_i3),
    }

    # -------------------------------------------------------------------------
    # P2-C4: Marginal calibration check (F1) blind spot & two-sample factor
    # -------------------------------------------------------------------------
    # Mixture: 3/4 crops on i3 with true q_P = 1, 1/4 crops on i2 with true q_P = 3/5.
    agg_q = F(3, 4) * F(1) + F(1, 4) * F(3, 5)
    assert_check(agg_q == F(9, 10), "P2-C4 aggregate accuracy equals calibrated 9/10 exactly")
    # Two-sample vs one-sample Hoeffding ratio at m_cal = m_test:
    ratio_2samp = math.sqrt(2.0)
    out["P2_C4_calibration_F1_blindspot"] = {
        "stratum_i3_weight_and_q": ["3/4", "1"],
        "stratum_i2_weight_and_q": ["1/4", "3/5"],
        "aggregate_true_accuracy": fmt(agg_q),
        "calibrated_kernel_q": "9/10",
        "expected_F1_discrepancy": "0",
        "i2_expected_regret_unflagged": "63/50",
        "two_sample_hoeffding_width_multiplier_equal_m": r4(ratio_2samp),
    }

    # -------------------------------------------------------------------------
    # P2-C5: Prop 7 non-unique argmax, Table 5 redundancy, Eq (9) control cell
    # -------------------------------------------------------------------------
    # (a) Prop 7: L_A = 12 < 20 = L_W satisfies eq (4), yet pi = (1/2, 1/2) gives post risk 10 < 12 with tied argmax!
    la_high, lw_high = F(12), F(20)
    post_tie = lw_high * (1 - F(1, 2))
    assert_check(0 < la_high < lw_high and post_tie < la_high,
                 "P2-C5 Prop 7 non-unique argmax when L_A >= L_W/2")
    # (b) Table 5 algebraic redundancy: Delta_sel(r_A) - Delta_sel(r_S) == mu(pi_fix, r_A) - mu(pi_fix, r_S)
    # Verify symbolically on arbitrary numerical placeholders:
    mu_empty, mu_fix_S, mu_fix_A = F(60, 100), F(75, 100), F(82, 100)
    reader_contrast = mu_fix_A - mu_fix_S
    interaction_row3 = (mu_fix_A - mu_empty) - (mu_fix_S - mu_empty)
    assert_check(reader_contrast == interaction_row3,
                 "P2-C5 Table 5 Row 3 (Interaction) is identically equal to Row 1 (Reader)")
    # (c) Eq (9) with control cell on untriggered documents:
    # P(trigger)=1/5, E[D|trigger]=3/10, P(no trigger)=4/5, E[D|no trigger]=1/40 (from control-cell crop)
    delta_with_ctrl = F(1, 5) * F(3, 10) + F(4, 5) * F(1, 40)
    assert_check(delta_with_ctrl == F(2, 25) and delta_with_ctrl != F(3, 50),
                 "P2-C5 Eq (9) second term is nonzero when pi_fix crops a control cell on untriggered docs")

    out["P2_C5_structural_checks"] = {
        "prop7_tie_example": {"L_A": 12, "L_W": 20, "pi": ["1/2", "1/2"], "post_risk": fmt(post_tie)},
        "table5_row3_equals_row1": True,
        "eq9_control_cell_nonzero_second_term": fmt(delta_with_ctrl),
    }
    return out


def main():
    report = {
        "part_A_author_reproduction": {
            "paper1": reproduce_paper1(),
            "paper2": reproduce_paper2(),
        },
        "part_B_referee_challenges": {
            "paper1": paper1_challenges(),
            "paper2": paper2_challenges(),
        },
        "total_referee_assertions_passed": CHECKS,
    }
    sys.stdout.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    sys.stderr.write(f"referee_checks: all {CHECKS} assertions passed\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
