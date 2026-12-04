#!/usr/bin/env python3
"""Independent referee verification suite for the WP-0048 interim revision.

Scope:
  Pure finite synthetic mathematics using the Python standard library only.
  Reads no external files, embeds no machine paths, and executes no OCR engine,
  model, GPU, training or network operation.

Preserves docs/reviews/WP-0048/referee_checks.py untouched; this separate script
independently verifies the new remedies in the interim revision (integration
commit e28142f797690318fef6368e29167254f71c9076) and constructs smallest
distinguishing cases for remaining substantive issues.

Usage:
  python -I -S -B docs/reviews/WP-0048/revision_checks.py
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
        raise AssertionError(f"revision check failed: {label}")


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
# Paper I: Verification of interim remedies and remaining distinguishing cases
# =============================================================================
def check_paper1_interim():
    out = {}

    # 1. P1-R1: Smallest distinguishing case where Proposition 20 ("iff") fails
    #    under a post-delimiter straddling token (e.g. BPE token "|\n").
    e_delim = "|"
    v_gold = "17"
    vocab_o = ("17", "|\n")
    emitted_tokens = ("17", "|\n")
    decoded = "".join(emitted_tokens)  # "17|\n"
    # Parser extracts content before first occurrence of e_delim:
    first_pos = decoded.find(e_delim)
    parsed_content = decoded[:first_pos] if first_pos >= 0 else None
    y_phi = (parsed_content == v_gold)
    # Definition 17 gold encoding set Z(v) requires dec(zeta) == u + e_delim (ending with e_delim):
    in_Z_v = decoded.endswith(e_delim) and (decoded.find(e_delim) == len(decoded) - len(e_delim))
    assert_check(y_phi is True and in_Z_v is False,
                 "P1-R1 post-delimiter straddling token satisfies Y_phi=1 yet violates E^r(v)")
    out["P1_R1_straddling_delimiter"] = {
        "vocab": list(vocab_o),
        "delimiter": e_delim,
        "emitted": list(emitted_tokens),
        "decoded": decoded,
        "parsed_content": parsed_content,
        "Y_phi": y_phi,
        "E_r_v_under_Def17": in_Z_v,
    }

    # 2. Lemma 24 (One pass with importance weights): exact enumeration over all 5! = 120
    #    permutations of 5 documents across 2 unequal families (sizes 1 and 4), equal omega = 1/2.
    #    Also verifies that after 1 SGD update, step 2 is conditionally biased without replacement.
    docs = [
        ("f1", F(10)),                       # family 1 (size 1): loss 10
        ("f2", F(1)), ("f2", F(2)), ("f2", F(3)), ("f2", F(4)),  # family 2 (size 4): mean loss 5/2
    ]
    n_tr = len(docs)
    fam_size = {"f1": 1, "f2": 4}
    omega = {"f1": F(1, 2), "f2": F(1, 2)}
    L_S = omega["f1"] * F(10) + omega["f2"] * (F(1 + 2 + 3 + 4) / 4)
    assert_check(L_S == F(25, 4), "Lemma 24 true family-weighted objective L_S = 25/4")

    perms = list(itertools.permutations(range(n_tr)))
    pos_means = []
    for pos in range(n_tr):
        tot = F(0)
        for perm in perms:
            fam, loss = docs[perm[pos]]
            u_d = F(n_tr) * omega[fam] / fam_size[fam]
            tot += u_d * loss
        mean_pos = tot / len(perms)
        assert_check(mean_pos == L_S, f"Lemma 24 unbiased at fixed theta, pos={pos}")
        pos_means.append(mean_pos)

    # Confirm conditional bias at step 2 after updating parameter theta on step 1 (1D quadratic):
    # ell_D(theta) = (theta - y_D)^2, theta_0 = 0, eta = 1/10.
    # Gradient at step 1: g_1 = u_{D1} * 2*(theta_0 - y_{D1}) = -2 * u_{D1} * y_{D1}; theta_1 = -eta * g_1.
    # Conditional on D1, E[u_{D2} * 2*(theta_1 - y_{D2}) | D1] != grad L_S(theta_1)!
    eta = F(1, 10)
    bias_cases = 0
    for i in range(n_tr):
        fam1, y1 = docs[i]
        u1 = F(n_tr) * omega[fam1] / fam_size[fam1]
        theta1 = eta * 2 * u1 * y1
        true_grad_t1 = sum(
            (omega[f] / fam_size[f]) * 2 * (theta1 - y) for f, y in docs
        )
        # Conditional expectation of step-2 importance-weighted gradient over remaining 4 docs
        cond_grad_t1 = sum(
            (F(n_tr) * omega[f] / fam_size[f]) * 2 * (theta1 - y)
            for j, (f, y) in enumerate(docs) if j != i
        ) / (n_tr - 1)
        if cond_grad_t1 != true_grad_t1:
            bias_cases += 1
    assert_check(bias_cases == n_tr, "Lemma 24 reshuffled SGD step-2 gradient is conditionally biased")
    out["P1_Lemma24_one_pass"] = {
        "L_S": fmt(L_S),
        "fixed_theta_pos_means": fmt(pos_means),
        "step2_conditionally_biased_starts": f"{bias_cases}/{n_tr}",
    }

    # 3. Proposition 25 (Range Lambda contrasts) & Proposition 26 Part 3 (4*n_max valid, 2*n_max tight)
    t_main_400 = math.sqrt(2 * math.log(2 / 0.05) / 400)
    t_int_400 = math.sqrt(8 * math.log(2 / 0.05) / 400)
    assert_check(r4(t_main_400) == 0.1358 and r4(t_int_400) == 0.2716,
                 "Proposition 25 main vs interaction half-widths at m=400")

    # Verify Proposition 26 Part 3 tighter range 2*n_max for fixed Delta_pool in [-1, 1]:
    n_max = F(10)
    for k in range(-10, 11):
        dp = F(k, 10)
        vals = [n * (d - dp) for n in (F(1), n_max) for d in (F(-1), F(1))]
        rng = max(vals) - min(vals)
        assert_check(rng <= 2 * n_max and rng <= 4 * n_max,
                     f"Prop 26(3) exact range <= 2*n_max at Delta_pool={dp}")
    out["P1_Prop25_Prop26"] = {
        "main_hw_m400": r4(t_main_400),
        "interaction_hw_m400": r4(t_int_400),
        "prop26_part3_exact_range_factor": "2 * n_max (printed 4 * n_max is valid, 2x conservative)",
    }

    # 4. Section 11.4 Rare harms (Clopper-Pearson zero-event bound) & Section 14 n_dis=0 bound
    m_cp = math.ceil(math.log(0.05) / math.log(1 - 0.001))
    assert_check(m_cp == 2995, "Clopper-Pearson zero-event m=2995 for pi_new <= 0.001")
    assert_check(1 - 0.05 ** (1 / 2995) <= 0.001 < 1 - 0.05 ** (1 / 2994), "m=2995 exact threshold")
    u_zero_100 = 1 - 0.05 ** (1 / 100)
    assert_check(r4(u_zero_100) == 0.0295, "Section 14 n_dis=0 bound 0.0295 at m=100")

    # 5. Remark 15 coordinatewise Lipschitz bound
    L_P = F(2)
    delta_N = F(3, 10)
    max_w_norm = F(1)
    lip_eps = L_P * max_w_norm * delta_N  # 3/5
    m_half = F(1, 2) / 2                  # 1/4
    assert_check(lip_eps == F(3, 5) and lip_eps >= m_half, "Remark 15 Lipschitz check 3/5 >= 1/4")

    out["P1_rare_harm_and_zero_disc"] = {
        "m_clopper_pearson_0001": m_cp,
        "u_zero_m100": r4(u_zero_100),
        "remark15_L_P_bound": fmt(lip_eps),
    }
    return out


# =============================================================================
# Paper II: Verification of two-policy bound, chain rule, MACs, and P2-R2 case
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
P2_LA, P2_LW, P2_COST = F(1), F(20), F(1, 10)


def p2_kern(h, cell, q, oos_prob=F(0)):
    """Observation kernel; optional oos_prob emits impossible symbol '15' on i1."""
    if cell == "i1" and oos_prob > 0:
        base = p2_kern(h, cell, q, F(0))
        res = {o: p * (1 - oos_prob) for o, p in base.items()}
        res["15"] = oos_prob
        return res
    v = P2_HYP[h][0][cell]
    if q == 1:
        return {v: F(1)}
    if v == "bot":
        return {"other": q, "23": (1 - q) / 2, "25": (1 - q) / 2}
    return {v: q, P2_PARTNER[v]: 1 - q}


def p2_bayes(pi, cell, o, q):
    num = {h: pi[h] * p2_kern(h, cell, q).get(o, F(0)) for h in pi}
    z = sum(num.values(), F(0))
    return z, ({h: num[h] / z for h in pi} if z > 0 else None)


def p2_field_action(pi, cell):
    marg = {}
    for h, p in pi.items():
        v = P2_HYP[h][0][cell]
        marg[v] = marg.get(v, F(0)) + p
    best_v, best_p = None, F(0)
    for v in sorted(marg):
        if v != "bot" and marg[v] > best_p:
            best_v, best_p = v, marg[v]
    post_r = P2_LW * (1 - best_p)
    return (post_r, "post " + best_v) if post_r < P2_LA else (P2_LA, "abstain")


def p2_stop_risk(pi):
    return sum((p2_field_action(pi, c)[0] for c in P2_CELLS), F(0))


def p2_bellman(pi, taken, b, q):
    best_v, best_a = p2_stop_risk(pi), "stop"
    if b == 0:
        return best_v, best_a
    for cell in P2_CELLS:
        if cell in taken:
            continue
        val = P2_COST
        outs = sorted({o for h in P2_HYP for o in p2_kern(h, cell, q)})
        for o in outs:
            z, post = p2_bayes(pi, cell, o, q)
            if z > 0:
                v2, _ = p2_bellman(post, taken | {cell}, b - 1, q)
                val += z * v2
        if val < best_v:
            best_v, best_a = val, cell
    return best_v, best_a


def p2_make_policy(q, b):
    def post_of(hist):
        pi = dict(P2_PRIOR)
        for cell, o in hist:
            z, pi = p2_bayes(pi, cell, o, q)
            if z == 0:
                return None
        return pi

    def choose(hist):
        pi = post_of(hist)
        if pi is None or len(hist) >= b:
            return "stop"
        taken = frozenset(c for c, _ in hist)
        return p2_bellman(pi, taken, b - len(hist), q)[1]

    def term(hist):
        pi = post_of(hist)
        if pi is None:
            return {c: "abstain" for c in P2_CELLS}
        return {c: p2_field_action(pi, c)[1] for c in P2_CELLS}

    return choose, term


def p2_traj_law(policy, q_env, b, oos_prob=F(0)):
    choose, term = policy
    law = {}

    def rec(h, hist, prob):
        a = choose(hist)
        if a == "stop" or len(hist) == b:
            padded = tuple(hist) + (("pad", "pad"),) * (b - len(hist))
            dec = tuple((c, term(hist)[c]) for c in P2_CELLS)
            key = (h, padded, dec)
            law[key] = law.get(key, F(0)) + prob
            return
        for o, kprob in p2_kern(h, a, q_env, oos_prob=oos_prob).items():
            rec(h, hist + [(a, o)], prob * kprob)

    for h, p0 in P2_PRIOR.items():
        rec(h, [], p0)
    return law


def p2_loss_of_key(key):
    h, padded, dec = key
    n_q = sum(1 for a, _ in padded if a != "pad")
    loss = n_q * P2_COST
    for cell, act in dec:
        if act == "abstain":
            loss += P2_LA
        else:
            val = act.split()[1]
            loss += F(0) if val == P2_HYP[h][0][cell] else P2_LW
    return loss


def p2_expected_loss(law):
    return sum((p * p2_loss_of_key(k) for k, p in law.items()), F(0))


def p2_tv(law1, law2):
    keys = set(law1) | set(law2)
    return sum((abs(law1.get(k, F(0)) - law2.get(k, F(0))) for k in keys), F(0)) / 2


def check_paper2_interim():
    out = {}

    # 1. Independent check of the new two-policy sequential bound Eq. (11)
    #    including: (a) underconfident Q (b=1..3), (b) overconfident Q (b=1),
    #    and (c) a disjoint-support / zero-likelihood-under-Q case (KL = inf, TV bound holds!).
    two_pol = {}
    for b in (1, 2, 3):
        C_b = b * P2_COST + len(P2_CELLS) * P2_LW
        uQ = p2_make_policy(F(1, 2), b)
        uP = p2_make_policy(F(1), b)
        lP_uQ = p2_traj_law(uQ, F(1), b)
        lQ_uQ = p2_traj_law(uQ, F(1, 2), b)
        lP_uP = p2_traj_law(uP, F(1), b)
        lQ_uP = p2_traj_law(uP, F(1, 2), b)
        reg = p2_expected_loss(lP_uQ) - p2_expected_loss(lP_uP)
        dQ, dP = p2_tv(lP_uQ, lQ_uQ), p2_tv(lP_uP, lQ_uP)
        bnd = C_b * (dQ + dP)
        assert_check(dQ == 0 and reg <= bnd, f"Eq (11) underconfident b={b}")
        two_pol[f"underconf_b{b}"] = {
            "regret": fmt(reg), "d_uQ": fmt(dQ), "d_uP": fmt(dP), "bound": fmt(bnd),
        }
    assert_check([F(two_pol[f"underconf_b{b}"]["regret"]) for b in (1, 2, 3)] ==
                 [F(9, 5), F(293, 100), F(707, 200)], "underconfident regrets match")

    # Overconfident b=1
    C_1 = P2_COST + len(P2_CELLS) * P2_LW
    uQ_ov = p2_make_policy(F(1), 1)
    uP_ov = p2_make_policy(F(1, 2), 1)
    reg_ov = p2_expected_loss(p2_traj_law(uQ_ov, F(1, 2), 1)) - p2_expected_loss(p2_traj_law(uP_ov, F(1, 2), 1))
    dQ_ov = p2_tv(p2_traj_law(uQ_ov, F(1, 2), 1), p2_traj_law(uQ_ov, F(1), 1))
    dP_ov = p2_tv(p2_traj_law(uP_ov, F(1, 2), 1), p2_traj_law(uP_ov, F(1), 1))
    assert_check(reg_ov == F(68, 5) and reg_ov <= C_1 * (dQ_ov + dP_ov), "Eq (11) overconfident b=1")
    two_pol["overconf_b1"] = {
        "regret": fmt(reg_ov), "d_uQ": fmt(dQ_ov), "d_uP": fmt(dP_ov), "bound": fmt(C_1 * (dQ_ov + dP_ov)),
    }

    # Disjoint-support / zero-likelihood-under-Q case (P emits impossible "15" on i1 with prob 1/5):
    # Under P (q=1 with oos_prob=1/5 on i1), uQ (exact q=1) hits Z_Q=0 on "15" and abstains (loss 4 + 1/10).
    # Compare uQ against the true-P optimal b=1 policy (cropping T instead of i1? Let's test!).
    # Wait: cropping i1 under oos=1/5 gives 1/10 + (1/5)*4 + (4/5)*(21/10) = 2.58; cropping T gives 47/20 = 2.35!
    # So true-P optimal b=1 policy is u_T (crop T, never hits "15"), while uQ crops i1!
    uQ_zl = p2_make_policy(F(1), 1)
    # Build u_T manually (crop T, then exact Bayes terminal action):
    uT_zl = (
        lambda hist: "T" if len(hist) == 0 else "stop",
        lambda hist: p2_make_policy(F(1), 1)[1](hist),
    )
    lP_uQzl = p2_traj_law(uQ_zl, F(1), 1, oos_prob=F(1, 5))
    lQ_uQzl = p2_traj_law(uQ_zl, F(1), 1, oos_prob=F(0))
    lP_uTzl = p2_traj_law(uT_zl, F(1), 1, oos_prob=F(1, 5))
    lQ_uTzl = p2_traj_law(uT_zl, F(1), 1, oos_prob=F(0))
    reg_zl = p2_expected_loss(lP_uQzl) - p2_expected_loss(lP_uTzl)
    dQ_zl, dP_zl = p2_tv(lP_uQzl, lQ_uQzl), p2_tv(lP_uTzl, lQ_uTzl)
    assert_check(reg_zl == F(23, 100) and dQ_zl == F(1, 5) and dP_zl == 0 and reg_zl <= C_1 * (dQ_zl + dP_zl),
                 "Eq (11) holds under zero-likelihood-under-Q (KL=inf) via Prop 6 abstention")
    two_pol["zero_likelihood_b1"] = {
        "regret": fmt(reg_zl), "d_uQ": fmt(dQ_zl), "d_uP": fmt(dP_zl), "bound": fmt(C_1 * (dQ_zl + dP_zl)),
    }
    out["P2_Eq11_two_policy_bound"] = two_pol

    # 2. Independent check of Eq. (10) stopping-time KL chain rule (b=2, q_P=3/5, q_Q=9/10)
    u9_b2 = p2_make_policy(F(9, 10), 2)
    lP = p2_traj_law(u9_b2, F(3, 5), 2)
    lQ = p2_traj_law(u9_b2, F(9, 10), 2)
    kl_direct = sum(float(p) * math.log(float(p) / float(lQ[k])) for k, p in lP.items() if p > 0)
    # Chain rule sum_{t=1}^2 E_P[1[tau >= t] KL(kappa^P_{A_t} || kappa^Q_{A_t})]
    step_weights = {}
    for (h, padded, _), prob in lP.items():
        hist = []
        for a, o in padded:
            if a == "pad":
                break
            key = (h, tuple(hist), a)
            step_weights[key] = step_weights.get(key, F(0)) + prob
            hist.append((a, o))
    kl_chain = 0.0
    for (h, _, a), prob in step_weights.items():
        kp, kq = p2_kern(h, a, F(3, 5)), p2_kern(h, a, F(9, 10))
        kl_chain += float(prob) * sum(float(kp[o]) * math.log(float(kp[o]) / float(kq[o])) for o in kp if kp[o] > 0)
    assert_check(abs(kl_direct - kl_chain) < 1e-12, "Eq (10) stopping-time KL chain rule matches direct KL")
    out["P2_Eq10_chain_rule"] = {"KL_direct": r4(kl_direct), "KL_chain": r4(kl_chain)}

    # 3. Section 9.1 MAC ledger & Section 10 8-field accounting check
    d, n_u, n_s, patch, ch, layers, alpha_sz = 512, 64, 16, 16, 3, 4, 96
    enc = n_u * patch * patch * ch * d + layers * (4 * n_u * d * d + 2 * n_u * n_u * d + 8 * n_u * d * d)
    kv = 2 * n_u * d * d
    phi = 2 * n_s * d * d + 2 * n_s * n_u * d + 8 * n_s * d * d
    head = n_s * d * (alpha_sz + 1)
    mac1, mac4 = enc + kv + phi + head, enc + kv + 4 * phi + head
    assert_check((enc, kv, phi, head) == (847249408, 33554432, 42991616, 794624), "MAC breakdown")
    assert_check((mac1, mac4) == (924590080, 1053564928) and r4(mac4 / mac1) == 1.1395, "MAC totals and ratio")

    # 8-field constructed reporting check on p. 16:
    # Control -> Treatment: 3*(C->C), 1*(C->X), 2*(X->C), 1*(A->C), 1*(A->A)
    pairs8 = [("C", "C")] * 3 + [("C", "X")] + [("X", "C")] * 2 + [("A", "C"), ("A", "A")]
    R8 = sum(1 for c, t in pairs8 if c != "C" and t == "C")
    G8 = sum(1 for c, t in pairs8 if c == "C" and t != "C")
    cov_c = sum(1 for c, _ in pairs8 if c in ("C", "X"))
    cov_t = sum(1 for _, t in pairs8 if t in ("C", "X"))
    crit_c = sum(1 for c, _ in pairs8 if c == "X")
    crit_t = sum(1 for _, t in pairs8 if t == "X")
    new_crit = sum(1 for c, t in pairs8 if c != "X" and t == "X")
    assert_check((R8, G8, F(R8 - G8, 8)) == (3, 1, F(1, 4)), "8-field exact gain = 1/4")
    assert_check((cov_c, cov_t, crit_c, crit_t, new_crit) == (6, 7, 2, 1, 1), "8-field coverage & critical")
    out["P2_MAC_and_8field"] = {"mac_ratio": r4(mac4 / mac1), "eight_field_ok": True}

    # 4. P2-R2: Smallest distinguishing case showing Eq. (17) (range 2) FAILS on
    #    the 4-cell interactions I_train (Eq. 14) and I_policy (Eq. 15) (range 4)!
    #    Take n_f = 1; with probability 1/2 each, outcomes (Y_{a,K}, Y_{a,0}, Y_{s,K}, Y_{s,0})
    #    are (1, 0, 0, 1) -> D_f^I = +2, or (0, 1, 1, 0) -> D_f^I = -2.
    #    True interaction I = E[D_f^I] = 0.
    #    At m = 400, Eq. (17) claims 95% half-width t = sqrt(2*ln(40)/400) = 0.135810.
    #    Let K ~ Bin(400, 1/2) be the count of +2 families; then Dbar^I = (4K - 800)/400 = (K - 200)/100.
    #    |Dbar^I| >= t  <=>  |K - 200| >= ceil(100 * t) = 14 (since 13.581 -> 14)!
    m = 400
    t_eq17 = math.sqrt(2 * math.log(2 / 0.05) / m)
    t_valid_r4 = math.sqrt(8 * math.log(2 / 0.05) / m)
    k_cut_eq17 = math.ceil(100 * t_eq17)   # 14 -> |Dbar| = 0.14 >= 0.13581
    k_cut_r4 = math.ceil(100 * t_valid_r4) # 28 -> |Dbar| = 0.28 >= 0.27162
    exact_miscov_eq17 = 2 * sum(math.comb(m, k) for k in range(200 + k_cut_eq17, m + 1)) / (2**m)
    exact_miscov_r4 = 2 * sum(math.comb(m, k) for k in range(200 + k_cut_r4, m + 1)) / (2**m)
    m_for_005_eq17 = math.ceil(2 * math.log(2 / 0.05) / (0.05**2))
    m_for_005_r4 = math.ceil(8 * math.log(2 / 0.05) / (0.05**2))
    assert_check(exact_miscov_eq17 > 0.16 and exact_miscov_r4 < 0.05,
                 "P2-R2 Eq (17) violates nominal 5% miscoverage (>16%) on range-4 interaction!")
    assert_check(m_for_005_eq17 == 2952 and m_for_005_r4 == 11805,
                 "P2-R2 valid range-4 Hoeffding needs 11,805 families (4x Eq 17's 2,952)")

    # 5. Eq. (18) two-sample calibration band check (J_s=1, m_c=m_t=400)
    t_s_400 = math.sqrt(0.5 * math.log(2 / 0.05) * (1 / 400 + 1 / 400))
    assert_check(r4(t_s_400) == 0.0960, "Eq (18) two-sample band at m_c=m_t=400 is 0.0960")

    out["P2_R2_interaction_range4_violation"] = {
        "m": m,
        "eq17_range2_half_width": r4(t_eq17),
        "valid_range4_half_width": r4(t_valid_r4),
        "exact_miscoverage_of_eq17_at_nominal_005": r4(exact_miscov_eq17),
        "exact_miscoverage_of_range4_at_nominal_005": r4(exact_miscov_r4),
        "m_for_005_eq17_vs_valid_range4": [m_for_005_eq17, m_for_005_r4],
        "eq18_two_sample_400_400": r4(t_s_400),
    }
    return out


def main():
    report = {
        "paper1_interim": check_paper1_interim(),
        "paper2_interim": check_paper2_interim(),
        "total_revision_assertions_passed": CHECKS,
    }
    sys.stdout.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    sys.stderr.write(f"revision_checks: all {CHECKS} assertions passed\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
