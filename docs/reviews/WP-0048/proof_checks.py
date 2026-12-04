"""Independent Round-3 (proof-return) finite verification checks for WP-0048.

Pure Python standard-library checks executed with ``python -I -S -B``.
Reads no external files and performs no OCR, model, GPU, or network operations.
Each check tests a targeted mathematical obligation revised in the WP-0048
proof-return edition (commit 421e3b9316cb7865c14921aaaa599a81f09835ae).
"""

from __future__ import annotations

import math
from fractions import Fraction


ASSERTIONS = 0


def check(cond: bool, msg: str) -> None:
    global ASSERTIONS
    if not cond:
        raise AssertionError(f"FAILED: {msg}")
    ASSERTIONS += 1


# ---------------------------------------------------------------------------
# 1. Paper I (P1-R1 & P1-R3): Byte-stream carry, first-hit closing delimiter,
#    right-hand residual, zero-length encoding, UTF-8 validity, and rollback.
# ---------------------------------------------------------------------------

def first_hit(carry: bytes, tokens: tuple[bytes, ...], delim: bytes) -> tuple[int | None, bytes, bytes]:
    """Return (tau_e, u_bytes, r_tail) per Paper I Definition 17."""
    check(len(delim) > 0, "delimiter must be nonempty")
    buf = carry
    idx = buf.find(delim)
    if idx != -1:
        return 0, buf[:idx], buf[idx + len(delim):]
    for k, tok in enumerate(tokens, start=1):
        check(len(tok) > 0, "ordinary token byte string must be nonempty")
        buf += tok
        idx = buf.find(delim)
        if idx != -1:
            return k, buf[:idx], buf[idx + len(delim):]
    return None, b"", b""


def in_gold_set(
    carry: bytes,
    tokens: tuple[bytes, ...],
    delim: bytes,
    target: str,
    normalise=lambda s: s.strip(),
) -> bool:
    tau, u_bytes, _ = first_hit(carry, tokens, delim)
    if tau != len(tokens):
        return False
    try:
        u_str = u_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return normalise(u_str) == target


def test_p1_r1_carry_first_hit_and_utf8() -> None:
    # Author boundary controls + referee edge cases
    # (a) Empty carry, right-hand residual in final token
    tau, u, rtail = first_hit(b"", (b"1", b"7|x"), b"|")
    check((tau, u, rtail) == (2, b"17", b"x"), "empty carry with right residual")
    check(in_gold_set(b"", (b"1", b"7|x"), b"|", "17"), "gold membership with right residual")
    check(not in_gold_set(b"", (b"1", b"7|x", b"9"), b"|", "17"), "proper extension excluded by first-hit")

    # (b) Opening carry + single remaining token with right residual
    tau, u, rtail = first_hit(b"1", (b"7|x",), b"|")
    check((tau, u, rtail) == (1, b"17", b"x"), "opening carry + residual")
    check(in_gold_set(b"1", (b"7|x",), b"|", "17"), "gold membership with opening carry")

    # (c) Zero-length encoding (carry already closes field), including T_rem = 0
    tau, u, rtail = first_hit(b"17|x", (), b"|")
    check((tau, u, rtail) == (0, b"17", b"x"), "zero-length exact hit")
    check(in_gold_set(b"17|x", (), b"|", "17"), "empty tuple in Z_c(17)")
    check(not in_gold_set(b"17|x", (b"|",), b"|", "17"), "nonempty tuple excluded when carry closes")
    # Zero-length carry with WRONG value makes Z_c(v) empty
    check(not in_gold_set(b"19|x", (), b"|", "17"), "wrong zero-length carry excluded")
    check(not in_gold_set(b"19|x", (b"17|",), b"|", "17"), "wrong zero-length carry cannot be rescued later")

    # (d) Empty value string u = b"" with right residual
    tau, u, rtail = first_hit(b"", (b"|rest",), b"|")
    check((tau, u, rtail) == (1, b"", b"rest"), "empty value string with residual")
    check(in_gold_set(b"", (b"|rest",), b"|", ""), "empty value accepted when target is empty")

    # (e) Overlapping delimiter "aa" with carry "a"
    tau, u, rtail = first_hit(b"a", (b"ab",), b"aa")
    check((tau, u, rtail) == (1, b"", b"b"), "overlapping delimiter first-hit governs")
    check(in_gold_set(b"a", (b"ab",), b"aa", ""), "overlapping first-hit empty value")
    check(not in_gold_set(b"a", (b"ab",), b"aa", "a"), "later non-first overlap cannot override first hit")

    # (f) Multi-byte UTF-8 split across carry and token vs invalid UTF-8 bytes
    # UTF-8 for pound sign U+00A3 is 0xC2 0xA3
    check(in_gold_set(b"\xc2", (b"\xa317|x",), b"|", "\u00a317"), "valid split UTF-8 across carry and token")
    check(not in_gold_set(b"\xc2", (b"|x",), b"|", "\u00a3"), "invalid truncated UTF-8 rejected per Def. 17")

    # (g) Exhaustive prefix-free check of Lemma 18 (including empty prefix)
    vocab = (b"1", b"7", b"|", b"7|x", b"17|")
    for carry in (b"", b"1", b"17|x", b"19|x"):
        gold: list[tuple[bytes, ...]] = []
        # Length 0..3 exhaustive
        queue: list[tuple[bytes, ...]] = [()]
        for length in range(4):
            nxt: list[tuple[bytes, ...]] = []
            for seq in queue:
                if in_gold_set(carry, seq, b"|", "17"):
                    gold.append(seq)
                if length < 3:
                    for tok in vocab:
                        nxt.append(seq + (tok,))
            queue = nxt
        for s1 in gold:
            for s2 in gold:
                if len(s1) < len(s2):
                    check(s2[:len(s1)] != s1, f"Lemma 18 prefix-free violated: {s1} vs {s2}")

    # (h) Rollback vs double-invalid halt semantics (Def. 17 + Thm. 9 + Thm. 19)
    # Deterministic 2-step field from carry b"" targeting "17" with delim b"|"
    # Step 1: selected branch invalid (NaN), stock branch valid -> winner b"1", stock cache c0
    # Step 2: selected branch valid -> winner b"7|x", cache c1
    def run_arm(step1_stock_valid: bool, step1_branch_valid: bool) -> tuple[bool, list[str]]:
        state = "init"
        emitted: list[bytes] = []
        trace: list[str] = []
        for step in (1, 2):
            if step == 1:
                if step1_branch_valid:
                    tok, cache_tag = b"1", "k1"
                elif step1_stock_valid:
                    tok, cache_tag = b"1", "k0"  # valid rollback uses stock winner + stock cache
                else:
                    return False, trace + ["halt"]  # both invalid -> omega = bot, halt
            else:
                tok, cache_tag = (b"7|x", "k1") if state == "init:k0" else (b"9|x", "k1")
            emitted.append(tok)
            state = f"{state}:{cache_tag}"
            trace.append(cache_tag)
            tau, _, _ = first_hit(b"", tuple(emitted), b"|")
            if tau is not None:
                return in_gold_set(b"", tuple(emitted), b"|", "17"), trace
        return False, trace

    ok_rollback, tr_rollback = run_arm(step1_stock_valid=True, step1_branch_valid=False)
    check(ok_rollback and tr_rollback == ["k0", "k1"], "valid rollback uses stock winner/cache and can achieve E^r(v)")
    ok_halt, tr_halt = run_arm(step1_stock_valid=False, step1_branch_valid=False)
    check((not ok_halt) and tr_halt == ["halt"], "double-invalid step halts with omega=bot and fails E^r(v)")


# ---------------------------------------------------------------------------
# 2. Paper I (P1-R3): Sharpened Proposition 26 Part 3 (2*n_max width)
# ---------------------------------------------------------------------------

def test_p1_r3_sharpened_ratio_width() -> None:
    for n_max in (1, 2, 5, 10):
        for p_num in range(-10, 11):
            delta_pool = Fraction(p_num, 10)
            lo_bound = -n_max * (1 + delta_pool)
            hi_bound = n_max * (1 - delta_pool)
            check(hi_bound - lo_bound == 2 * n_max, "exact width 2*n_max independent of delta_pool")
            for n_f in range(1, n_max + 1):
                for d_num in (-10, -5, 0, 5, 10):
                    d_f = Fraction(d_num, 10)
                    z = n_f * (d_f - delta_pool)
                    check(lo_bound <= z <= hi_bound, f"summand within sharpened interval for n={n_f}")
            # Endpoints attained at n_f = n_max, D_f in {-1, +1}
            check(n_max * (-1 - delta_pool) == lo_bound, "lower endpoint tight")
            check(n_max * (1 - delta_pool) == hi_bound, "upper endpoint tight")

    # At n_max = 1 (so n_bar = 1), Part 3 recovers Part 1's exact half-width sqrt(2*ln(2/a)/m)
    m, alpha = 400, 0.05
    part1 = math.sqrt(2.0 * math.log(2.0 / alpha) / m)
    part3_nmax1 = (2.0 * 1.0 / 1.0) * math.sqrt(math.log(2.0 / alpha) / (2.0 * m))
    check(abs(part1 - part3_nmax1) < 1e-15, "Prop. 26(3) recovers Part 1 identically at n_max=1")


# ---------------------------------------------------------------------------
# 3. Paper II (P2-R2): Range-Lambda Hoeffding, exact binomial miscoverage,
#    Clopper-Pearson rare-harm sample size, and paired cost ceilings.
# ---------------------------------------------------------------------------

def test_p2_r2_contrasts_harms_and_costs() -> None:
    alpha = 0.05
    w2_60 = 2.0 * math.sqrt(math.log(2.0 / alpha) / (2.0 * 60))
    w2_400 = 2.0 * math.sqrt(math.log(2.0 / alpha) / (2.0 * 400))
    w4_400 = 4.0 * math.sqrt(math.log(2.0 / alpha) / (2.0 * 400))
    check(round(w2_60, 4) == 0.3507, "Lambda=2 m=60 half-width")
    check(round(w2_400, 4) == 0.1358, "Lambda=2 m=400 half-width")
    check(round(w4_400, 4) == 0.2716, "Lambda=4 m=400 half-width")

    m_for_005_l2 = math.ceil((2.0 ** 2) * math.log(2.0 / alpha) / (2.0 * 0.05 ** 2))
    m_for_005_l4 = math.ceil((4.0 ** 2) * math.log(2.0 / alpha) / (2.0 * 0.05 ** 2))
    check(m_for_005_l2 == 2952, "Lambda=2 sample size for 0.05")
    check(m_for_005_l4 == 11805, "Lambda=4 sample size for 0.05")

    # Exact binomial miscoverage for D_f in {-2, +2} equally likely at m=400
    m = 400
    denom = 2 ** m
    miss_narrow = Fraction(
        sum(math.comb(m, j) for j in range(m + 1) if abs(Fraction(4 * j, m) - 2) > w2_400),
        denom,
    )
    miss_valid = Fraction(
        sum(math.comb(m, j) for j in range(m + 1) if abs(Fraction(4 * j, m) - 2) > w4_400),
        denom,
    )
    check(abs(float(miss_narrow) - 0.17694194) < 1e-8, "exact narrow miscoverage 0.17694194")
    check(abs(float(miss_valid) - 0.00589105) < 1e-8, "exact valid miscoverage 0.00589105")
    check(float(miss_narrow) > 3.5 * alpha and float(miss_valid) <= alpha, "miscoverage contrast")

    # Exact Clopper-Pearson zero-event sample size for p <= 0.001 at one-sided alpha = 0.05
    m_cp = math.ceil(math.log(alpha) / math.log(1.0 - 0.001))
    check(m_cp == 2995, "Clopper-Pearson zero-event m=2995")
    check((1.0 - 0.001) ** 2994 > alpha and (1.0 - 0.001) ** 2995 <= alpha, "2995 is exact threshold")

    # Cost ceilings: single arm [0, C_a] vs equal-cap paired [-C_a, C_a] vs unequal-cap [-C2, C1]
    c_a1, c_a2 = Fraction(3, 10), Fraction(5, 10)
    # Single arm & zero-baseline increment
    check(c_a1 - 0 == c_a1, "single-arm cost width C_a")
    # Paired equal-cap paid arms
    check(c_a1 - (-c_a1) == 2 * c_a1, "equal-cap paired cost width 2*C_a")
    # Paired unequal-cap paid arms
    check(c_a1 - (-c_a2) == c_a1 + c_a2, "unequal-cap paired cost width C_a1 + C_a2")


# ---------------------------------------------------------------------------
# 4. Paper II (P2-R3): Finite-grid selection optimism and 2x ranking regret
# ---------------------------------------------------------------------------

def test_p2_r3_selection_ranking_regret() -> None:
    t = Fraction(1, 10)
    eps = Fraction(1, 1000)
    # Two candidates with true scores A = (1/2 + t - eps, 1/2 - t + eps)
    # and empirical estimates within +/- t: A_hat = (1/2 - eps, 1/2 + eps)
    a_true = (Fraction(1, 2) + t - eps, Fraction(1, 2) - t + eps)
    a_hat = (a_true[0] - t, a_true[1] + t)
    check(max(abs(a_hat[i] - a_true[i]) for i in (0, 1)) == t, "simultaneous deviation equals t")
    j_star = 0 if a_true[0] >= a_true[1] else 1
    j_hat = 0 if a_hat[0] >= a_hat[1] else 1
    check(j_star == 0 and j_hat == 1, "suboptimal candidate selected within +/- t")
    regret = a_true[j_star] - a_true[j_hat]
    check(regret == 2 * t - 2 * eps and regret < 2 * t, "ranking regret approaches 2*t")
    # General bound check across arbitrary deviations in [-t, t]
    for d0 in (-t, Fraction(0), t):
        for d1 in (-t, Fraction(0), t):
            for true_gap in (Fraction(0), Fraction(1, 20), Fraction(1, 5), Fraction(1, 2)):
                tr = (Fraction(1, 2) + true_gap / 2, Fraction(1, 2) - true_gap / 2)
                ha = (tr[0] + d0, tr[1] + d1)
                chosen = 0 if ha[0] >= ha[1] else 1
                check(tr[0] - tr[chosen] <= 2 * t, "ranking regret never exceeds 2*t")


# ---------------------------------------------------------------------------
# 5. Paper II (P2-R4): MAC ledger from Sec. 9.1 dimensions & conditional
#    width-1 vs unconditional width-2 learned-score residuals (Sec. 10).
# ---------------------------------------------------------------------------

def test_p2_r4_mac_ledger_and_learned_residuals() -> None:
    # Exact architectural parameters stated in Paper II Sec. 9.1
    patches = 64
    patch_dim = 16 * 16 * 3  # 768
    d = 512
    layers = 4
    d_ff = 2048
    readout_pos = 16
    vocab = 96 + 1  # 97

    mac_patch_embed = patches * patch_dim * d
    mac_enc_layer = 4 * patches * d * d + 2 * patches * patches * d + 2 * patches * d * d_ff
    mac_encoding = mac_patch_embed + layers * mac_enc_layer
    mac_cached_kv = 2 * patches * d * d
    mac_tied_pass = readout_pos * (2 * d * d + 2 * patches * d + 2 * d * d_ff)
    mac_readout = readout_pos * d * vocab

    check(mac_encoding == 847_249_408, "encoding MACs exact")
    check(mac_cached_kv == 33_554_432, "cached K/V MACs exact")
    check(mac_tied_pass == 42_991_616, "tied visual pass MACs exact")
    check(mac_readout == 794_624, "readout MACs exact")

    tot_k0 = mac_encoding + mac_cached_kv + 1 * mac_tied_pass + mac_readout
    tot_k3 = mac_encoding + mac_cached_kv + 4 * mac_tied_pass + mac_readout
    check(tot_k0 == 924_590_080, "k=0 total MACs exact")
    check(tot_k3 == 1_053_564_928, "k=3 total MACs exact")
    check(round(tot_k3 / tot_k0, 4) == 1.1395, "k=3 / k=0 MAC ratio 1.1395")

    # Conditional width-1 vs unconditional width-2 learned-score residuals
    m, alpha = 400, 0.05
    w1 = math.sqrt(math.log(2.0 / alpha) / (2.0 * m))
    w2 = 2.0 * w1
    denom = 2 ** m
    # Conditional: fixed p_j = 1/2, Y_j ~ Bern(1/2) => Y_j - p_j in {-1/2, +1/2} (width 1)
    cond_miss_w1 = Fraction(
        sum(math.comb(m, j) for j in range(m + 1) if abs(Fraction(j, m) - Fraction(1, 2)) > w1),
        denom,
    )
    check(abs(float(cond_miss_w1) - 0.00589105) < 1e-8 and float(cond_miss_w1) <= alpha,
          "conditional fixed-p width-1 bound valid")

    # Unconditional: half population has (p=1, Y=0) => residual -1; half has (p=0, Y=1) => residual +1
    # Population mean residual E[Y - p] = 0, but range is [-1, 1] (width 2)
    uncond_miss_w1 = Fraction(
        sum(math.comb(m, j) for j in range(m + 1) if abs(Fraction(2 * j, m) - 1) > w1),
        denom,
    )
    uncond_miss_w2 = Fraction(
        sum(math.comb(m, j) for j in range(m + 1) if abs(Fraction(2 * j, m) - 1) > w2),
        denom,
    )
    check(abs(float(uncond_miss_w1) - 0.17694194) < 1e-8 and float(uncond_miss_w1) > 3.5 * alpha,
          "width-1 fails unconditionally on varying predictions")
    check(abs(float(uncond_miss_w2) - 0.00589105) < 1e-8 and float(uncond_miss_w2) <= alpha,
          "width-2 restores unconditional validity")


# ---------------------------------------------------------------------------
# 6. Paper II Eq. (11): Two-policy regret bound and sharpness verification
# ---------------------------------------------------------------------------

def test_p2_two_policy_bound_sharpness() -> None:
    # Trajectory loss f in {0, C}; verify J_P(u_Q) - J_P(u_P) <= C*(d(u_Q) + d(u_P))
    # and exact attainment for all eps in [0, 1/2].
    cap_c = Fraction(80 + 3, 10)  # e.g. b*c_max + |J|*L_W = 8.3
    for eps in (Fraction(0), Fraction(1, 10), Fraction(1, 4), Fraction(1, 2)):
        # Under Q, both u_P and u_Q incur loss C with prob 1/2 (tie -> u_Q optimal under Q)
        q_p = (Fraction(1, 2), Fraction(1, 2))
        q_q = (Fraction(1, 2), Fraction(1, 2))
        # Under P, u_P incurs C with prob 1/2 - eps; u_Q incurs C with prob 1/2 + eps
        p_p = (Fraction(1, 2) + eps, Fraction(1, 2) - eps)  # (prob 0, prob C)
        p_q = (Fraction(1, 2) - eps, Fraction(1, 2) + eps)

        j_q_up = cap_c * q_p[1]
        j_q_uq = cap_c * q_q[1]
        j_p_up = cap_c * p_p[1]
        j_p_uq = cap_c * p_q[1]
        check(j_q_uq <= j_q_up, "u_Q minimizes J_Q")

        tv_up = sum(abs(a - b) for a, b in zip(p_p, q_p)) / 2
        tv_uq = sum(abs(a - b) for a, b in zip(p_q, q_q)) / 2
        check(tv_up == eps and tv_uq == eps, "path-law TV equals eps")

        regret = j_p_uq - j_p_up
        bound = cap_c * (tv_uq + tv_up)
        check(regret == bound, f"Eq. (11) two-policy bound achieved with exact equality at eps={eps}")


def main() -> None:
    test_p1_r1_carry_first_hit_and_utf8()
    test_p1_r3_sharpened_ratio_width()
    test_p2_r2_contrasts_harms_and_costs()
    test_p2_r3_selection_ranking_regret()
    test_p2_r4_mac_ledger_and_learned_residuals()
    test_p2_two_policy_bound_sharpness()
    print(f"All {ASSERTIONS} independent Round-3 proof-return assertions passed.")


if __name__ == "__main__":
    main()
