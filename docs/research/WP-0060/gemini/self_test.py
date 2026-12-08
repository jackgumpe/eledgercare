"""Constructed self-test and mathematical verification suite for WP-0060 Gemini scorer.

Run offline in isolated mode:
    python -I docs/research/WP-0060/gemini/self_test.py
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import random
import sys
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from gemini.cli import (
        compare_returns,
        dump_json_deterministic,
        load_json_exact,
        main as cli_main,
        score_capture_payload,
        score_challenge_payload,
    )
    from gemini.phase_constructor import (
        STATES,
        build_trace_segments,
        clip_windows_to_lifetime,
        compute_crc_reference,
        construct_phase_window,
        construct_row,
        evaluate_qualification,
        evaluate_segments_at_offset,
        mask_segments_to_trace_lifetime,
        normalize_windows,
        parse_raw_events,
    )
    from gemini.randomization import (
        evaluate_multiple_endpoints,
        evaluate_single_endpoint,
        generate_balanced_schedules,
    )
else:
    from .cli import (
        compare_returns,
        dump_json_deterministic,
        load_json_exact,
        main as cli_main,
        score_capture_payload,
        score_challenge_payload,
    )
    from .phase_constructor import (
        STATES,
        build_trace_segments,
        clip_windows_to_lifetime,
        compute_crc_reference,
        construct_phase_window,
        construct_row,
        evaluate_qualification,
        evaluate_segments_at_offset,
        mask_segments_to_trace_lifetime,
        normalize_windows,
        parse_raw_events,
    )
    from .randomization import (
        evaluate_multiple_endpoints,
        evaluate_single_endpoint,
        generate_balanced_schedules,
    )


def _ticks(res: Dict[str, Any]) -> Tuple[int, int, int, int]:
    t = res["ticks"]
    return (t["running"], t["ready"], t["blocked"], t["unknown"])


def _brute_force_offset_oracle(
    events: Sequence[Sequence[Any]],
    windows: Sequence[Sequence[int]],
    map_lo: int,
    map_hi: int,
    t0: Optional[int] = None,
    t1: Optional[int] = None,
    lifetime_clock: str = "worker",
) -> Tuple[Tuple[int, int, int, int], List[int], List[int]]:
    """Independent brute-force integer-offset oracle over every delta in [map_lo, map_hi]."""
    parsed = parse_raw_events(events)
    merged, _ov, elapsed = normalize_windows(windows)
    if lifetime_clock == "worker":
        active, uncov = clip_windows_to_lifetime(merged, t0, t1)
    else:
        active, uncov = merged, 0

    min_s = {s: elapsed for s in STATES}
    max_bu = 0
    for delta in range(map_lo, map_hi + 1):
        if lifetime_clock == "worker":
            filt = [
                (tk, kd)
                for tk, kd in parsed
                if (t0 is None or tk + delta >= t0) and (t1 is None or tk + delta < t1)
            ]
            tl = build_trace_segments(filt)
            bounds, states = tl["bounds"], tl["states"]
        else:
            filt = [
                (tk, kd)
                for tk, kd in parsed
                if (t0 is None or tk >= t0) and (t1 is None or tk < t1)
            ]
            tl = build_trace_segments(filt)
            bounds, states = mask_segments_to_trace_lifetime(
                tl["bounds"], tl["states"], t0, t1
            )
        c = evaluate_segments_at_offset(bounds, states, active, delta)
        c["unknown"] += uncov
        assert sum(c.values()) == elapsed
        for s in STATES:
            if c[s] < min_s[s]:
                min_s[s] = c[s]
        bu = c["blocked"] + c["unknown"]
        if bu > max_bu:
            max_bu = bu

    r, q, b = min_s["running"], min_s["ready"], min_s["blocked"]
    u = elapsed - (r + q + b)
    return (r, q, b, u), [b, b + u], [b, max_bu]


def test_crc_reference() -> None:
    ref = compute_crc_reference()
    assert ref["buffer_bytes"] == 4 * 1024 * 1024
    assert ref["fill_byte"] == 0x46
    assert ref["seed"] == 0
    assert ref["single_crc"] == 0x1F97D299
    assert ref["block_calls"] == 256
    assert ref["block_sum"] == 0x97D29900
    assert ref["full_calls"] == 512
    assert ref["full_sum"] == 0x2FA53200


def test_handoff_worked_traces() -> None:
    # Page 3 Worked trace (complete): 10 ms phase, initially running, wait@3, ready@7, in@9
    for init_tick in (-5, 0):
        res = construct_phase_window(
            events=[[init_tick, "in"], [3, "wait"], [7, "ready"], [9, "in"]],
            windows=[[0, 10]],
            freq=1000,
        )
        assert _ticks(res) == (4, 2, 4, 0)
        assert res["closure_ok"] is True
        assert res["blocked_interval_ticks"] == [4, 4]
        assert res["ms"]["elapsed"]["exact"] == "10/1"
        assert res["ms"]["blocked"]["exact"] == "4/1"

    # Page 3 Worked trace (missing ready): no ready timestamp between wait@3 and in@9
    res_mr = construct_phase_window(
        events=[[0, "in"], [3, "wait"], [9, "in"]],
        windows=[[0, 10]],
        freq=1000,
    )
    assert _ticks(res_mr) == (4, 0, 0, 6)
    assert res_mr["closure_ok"] is True
    assert res_mr["blocked_interval_ticks"] == [0, 6]
    assert len(res_mr["diagnostics"]["missing_ready_segments"]) == 1
    assert res_mr["diagnostics"]["missing_ready_segments"][0]["direct_switch_in"] is True


def test_initial_state_and_missing_ready_boundaries() -> None:
    # Empty events -> entire window unknown
    assert _ticks(construct_phase_window([], [[0, 10]])) == (0, 0, 0, 10)

    # No preceding valid transition -> [0, 3) unknown
    res_no_init = construct_phase_window(
        [[3, "wait"], [7, "ready"], [9, "in"]], [[0, 10]]
    )
    assert _ticks(res_no_init) == (1, 2, 4, 3)

    # Preceding 'other' -> unknown until first valid transition
    assert _ticks(
        construct_phase_window([[-5, "other"], [4, "in"]], [[0, 10]])
    ) == (6, 0, 0, 4)

    # Preceding 'wait' closed by 'ready' inside window -> initialized to blocked
    assert _ticks(
        construct_phase_window([[-5, "wait"], [4, "ready"], [6, "in"]], [[0, 10]])
    ) == (4, 2, 4, 0)

    # Missing ready spanning RIGHT boundary: wait@3 -> in@12
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "wait"], [12, "in"]], [[0, 10]])
    ) == (3, 0, 0, 7)

    # Closed wait spanning RIGHT boundary: wait@3 -> ready@12 -> in@14
    assert _ticks(
        construct_phase_window(
            [[0, "in"], [3, "wait"], [12, "ready"], [14, "in"]], [[0, 10]]
        )
    ) == (3, 0, 7, 0)

    # Missing ready spanning LEFT boundary: wait@-5 -> in@6
    assert _ticks(
        construct_phase_window([[-5, "wait"], [6, "in"]], [[0, 10]])
    ) == (4, 0, 0, 6)

    # Missing ready spanning ENTIRE window: wait@-5 -> in@15
    assert _ticks(
        construct_phase_window([[-5, "wait"], [15, "in"]], [[0, 10]])
    ) == (0, 0, 0, 10)

    # Closed wait spanning ENTIRE window: wait@-5 -> ready@15 -> in@16
    assert _ticks(
        construct_phase_window(
            [[-5, "wait"], [15, "ready"], [16, "in"]], [[0, 10]]
        )
    ) == (0, 0, 10, 0)

    # Open-ended wait at EOF (boundary-censored, no contradicting event)
    res_open = construct_phase_window([[0, "in"], [3, "wait"]], [[0, 20]])
    assert _ticks(res_open) == (3, 0, 17, 0)
    w_info = res_open["waits_ge_10ms"]["at_map_lo"]
    assert w_info["confirmed_blocked_count"] == 1
    assert w_info["confirmed_blocked_censored_count"] == 1
    assert w_info["confirmed_blocked_waits"][0]["right_censored"] is True

    # Non-ready closing wait: wait->out_ready, wait->wait, wait->other, wait->unqualified
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "wait"], [7, "out_ready"], [9, "in"]], [[0, 10]])
    ) == (4, 2, 0, 4)
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "wait"], [6, "wait"], [8, "ready"], [9, "in"]], [[0, 10]])
    ) == (4, 1, 2, 3)
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "wait"], [6, "other"], [9, "in"]], [[0, 10]])
    ) == (4, 0, 0, 6)
    res_unq = construct_phase_window(
        [[0, "in"], [3, "wait"], [6, "mystery_opcode"], [9, "in"]], [[0, 10]]
    )
    assert _ticks(res_unq) == (4, 0, 0, 6)
    assert len(res_unq["diagnostics"]["unqualified_events"]) == 1


def test_equal_time_conflicts_and_missing_transitions() -> None:
    # Equal-time conflict {in, wait} at tick 5 is completely independent of input list order
    e_a = [[0, "in"], [5, "wait"], [5, "in"], [9, "in"]]
    e_b = [[9, "in"], [5, "in"], [5, "wait"], [0, "in"]]
    r_a = construct_phase_window(e_a, [[0, 10]])
    r_b = construct_phase_window(e_b, [[0, 10]])
    assert _ticks(r_a) == (6, 0, 0, 4)
    assert r_a == r_b
    assert len(r_a["diagnostics"]["equal_time_conflicts"]) == 1

    # Equal-time conflict {ready, in} at tick 7 after wait@3 -> both [3,7) and [7,9) unknown
    r_ri = construct_phase_window(
        [[0, "in"], [3, "wait"], [7, "ready"], [7, "in"], [9, "in"]], [[0, 10]]
    )
    assert _ticks(r_ri) == (4, 0, 0, 6)
    assert len(r_ri["diagnostics"]["equal_time_conflicts"]) == 1

    # Equal-time conflict {wait, ready} at tick 5
    r_wr = construct_phase_window(
        [[0, "in"], [5, "wait"], [5, "ready"], [8, "in"]], [[0, 10]]
    )
    assert _ticks(r_wr) == (7, 0, 0, 3)

    # Equal-time conflict at left boundary 0
    assert _ticks(
        construct_phase_window([[0, "in"], [0, "wait"], [5, "in"]], [[0, 10]])
    ) == (5, 0, 0, 5)

    # Equal-time conflict at right boundary 10 after wait@3
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "wait"], [10, "ready"], [10, "in"]], [[0, 10]])
    ) == (3, 0, 0, 7)

    # Duplicate same-kind or same-state {out_ready, ready} is NOT a state conflict
    r_dup = construct_phase_window(
        [[0, "in"], [3, "wait"], [7, "ready"], [7, "ready"], [9, "in"]], [[0, 10]]
    )
    assert _ticks(r_dup) == (4, 2, 4, 0)
    assert len(r_dup["diagnostics"]["equal_time_conflicts"]) == 0
    assert len(r_dup["diagnostics"]["duplicate_same_state_ticks"]) == 1

    r_or = construct_phase_window(
        [[0, "in"], [3, "out_ready"], [3, "ready"], [7, "in"]], [[0, 10]]
    )
    assert _ticks(r_or) == (6, 4, 0, 0)
    assert len(r_or["diagnostics"]["equal_time_conflicts"]) == 0

    # Witnessed missing transitions: in->in, in->ready, ready->wait, ready->out_ready, ready->other
    assert _ticks(construct_phase_window([[0, "in"], [5, "in"]], [[0, 10]])) == (5, 0, 0, 5)
    assert _ticks(
        construct_phase_window([[0, "in"], [7, "ready"], [9, "in"]], [[0, 10]])
    ) == (1, 2, 0, 7)
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "out_ready"], [6, "wait"], [8, "ready"], [9, "in"]], [[0, 10]])
    ) == (4, 1, 2, 3)
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "out_ready"], [6, "other"], [9, "in"]], [[0, 10]])
    ) == (4, 0, 0, 6)
    # Valid out_ready -> ready -> in stays ready
    assert _ticks(
        construct_phase_window([[0, "in"], [3, "out_ready"], [5, "ready"], [8, "in"]], [[0, 10]])
    ) == (5, 5, 0, 0)


def test_offset_uncertainty_and_lifetime() -> None:
    # 1. Strictly interior wait unaffected by rigid offset shift
    res_int = construct_phase_window(
        events=[[-10, "in"], [40, "wait"], [45, "ready"], [47, "in"]],
        windows=[[0, 100]],
        freq=1000,
        map_lo=0,
        map_hi=2,
    )
    assert _ticks(res_int) == (93, 2, 5, 0)
    assert res_int["blocked_interval_ticks"] == [5, 5]

    # 2. Wait edge crosses left window boundary q0=10 as delta in [0, 2]
    res_edge = construct_phase_window(
        events=[[0, "in"], [9, "wait"], [15, "ready"], [17, "in"]],
        windows=[[10, 20]],
        freq=1000,
        map_lo=0,
        map_hi=2,
    )
    assert _ticks(res_edge) == (2, 2, 5, 1)
    assert res_edge["blocked_interval_ticks"] == [5, 6]
    assert res_edge["blocked_tight_ticks"] == [5, 6]

    # 3. Opposite-boundary running/ready shift: tight blocked [2, 2] <= Prop 1 [2, 3]
    res_opp = construct_phase_window(
        events=[
            [-10, "in"],
            [0, "out_ready"],
            [2, "in"],
            [4, "wait"],
            [6, "ready"],
            [8, "in"],
            [9, "out_ready"],
            [12, "in"],
        ],
        windows=[[100, 110]],
        freq=1000,
        map_lo=100,
        map_hi=101,
    )
    assert _ticks(res_opp) == (3, 4, 2, 1)
    assert res_opp["blocked_interval_ticks"] == [2, 3]
    assert res_opp["blocked_tight_ticks"] == [2, 2]

    # 4. Large 64-bit QPC ticks (10^14) with 1-second (10^7 tick) bracket -> exact & instant
    base = 10**14
    res_big = construct_phase_window(
        events=[[0, "in"], [30_000_000, "wait"], [40_000_000, "ready"], [45_000_000, "in"]],
        windows=[[base + 20_000_000, base + 80_000_000]],
        freq=10_000_000,
        map_lo=base,
        map_hi=base + 10_000_000,
    )
    assert _ticks(res_big) == (45_000_000, 5_000_000, 10_000_000, 0)
    assert res_big["closure_ok"] is True

    # 5. Worker lifetime [t0, t1): excludes reused-TID event before t0 & charges uncovered span to unknown
    res_life = construct_phase_window(
        events=[[50, "wait"], [100, "in"], [105, "wait"], [108, "ready"], [109, "in"]],
        windows=[[90, 115]],
        freq=1000,
        map_lo=0,
        map_hi=0,
        t0=100,
        t1=110,
        lifetime_clock="worker",
    )
    # [90,100) and [110,115) uncovered (15 ticks unknown); inside [100,110): R=6, Q=1, B=3, U=0
    assert res_life["uncovered_lifetime_ticks"] == 15
    assert _ticks(res_life) == (6, 1, 3, 15)

    # 6. Trace lifetime mode check
    res_tlife = construct_phase_window(
        events=[[0, "in"], [5, "wait"], [8, "ready"], [9, "in"]],
        windows=[[100, 110]],
        freq=1000,
        map_lo=100,
        map_hi=102,
        t0=2,
        t1=10,
        lifetime_clock="trace",
    )
    exp_t, exp_b, exp_bt = _brute_force_offset_oracle(
        [[0, "in"], [5, "wait"], [8, "ready"], [9, "in"]],
        [[100, 110]],
        100,
        102,
        t0=2,
        t1=10,
        lifetime_clock="trace",
    )
    assert _ticks(res_tlife) == exp_t
    assert res_tlife["blocked_interval_ticks"] == exp_b
    assert res_tlife["blocked_tight_ticks"] == exp_bt

    # 7. Exhaustive brute-force verification over 100 randomized adversarial traces
    rng = random.Random(20261208)
    kind_pool = ["in", "wait", "ready", "out_ready", "other", "unqualified_x"]
    for trial in range(100):
        n_ev = rng.randint(0, 22)
        evs = [[rng.randint(-15, 65), rng.choice(kind_pool)] for _ in range(n_ev)]
        n_win = rng.choice([1, 2])
        if n_win == 1:
            a = rng.randint(0, 25)
            b = a + rng.randint(1, 25)
            wins = [[a, b]]
        else:
            a1 = rng.randint(0, 12)
            b1 = a1 + rng.randint(1, 12)
            a2 = b1 + rng.randint(0, 8)
            b2 = a2 + rng.randint(1, 12)
            wins = [[a1, b1], [a2, b2]]
        d_lo = rng.randint(-10, 10)
        d_hi = d_lo + rng.randint(0, 25)
        use_life = (trial % 3 == 0)
        l_clock = "worker" if (trial % 2 == 0) else "trace"
        if use_life:
            t0 = rng.randint(-5, 15)
            t1 = t0 + rng.randint(5, 45)
        else:
            t0 = None
            t1 = None

        fast = construct_phase_window(
            events=evs,
            windows=wins,
            freq=1000,
            map_lo=d_lo,
            map_hi=d_hi,
            t0=t0,
            t1=t1,
            lifetime_clock=l_clock,
        )
        oracle_t, oracle_b, oracle_bt = _brute_force_offset_oracle(
            events=evs,
            windows=wins,
            map_lo=d_lo,
            map_hi=d_hi,
            t0=t0,
            t1=t1,
            lifetime_clock=l_clock,
        )
        assert _ticks(fast) == oracle_t, f"trial {trial}: fast={_ticks(fast)} != oracle={oracle_t}"
        assert fast["blocked_interval_ticks"] == oracle_b, f"trial {trial} blocked mismatch"
        assert fast["blocked_tight_ticks"] == oracle_bt, f"trial {trial} tight mismatch"
        assert fast["closure_ok"] is True


def _make_8pair_rows(
    schedule: Sequence[int],
    on_blocked: Sequence[Tuple[Fraction, Fraction]],
    off_blocked: Sequence[Tuple[Fraction, Fraction]],
    on_elapsed: Sequence[Tuple[Fraction, Fraction]],
    off_elapsed: Sequence[Tuple[Fraction, Fraction]],
    valid_mask: Optional[Sequence[Tuple[bool, bool]]] = None,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for i, s_i in enumerate(schedule):
        pair_num = i + 1
        v1, v2 = valid_mask[i] if valid_mask is not None else (True, True)
        if s_i == 1:
            # OFF first (period 1), ON second (period 2)
            rows.append(
                {
                    "pair": pair_num,
                    "period": 1,
                    "arm": "OFF",
                    "valid": v1,
                    "elapsed": [off_elapsed[i][0], off_elapsed[i][1]],
                    "blocked": [off_blocked[i][0], off_blocked[i][1]],
                }
            )
            rows.append(
                {
                    "pair": pair_num,
                    "period": 2,
                    "arm": "ON",
                    "valid": v2,
                    "elapsed": [on_elapsed[i][0], on_elapsed[i][1]],
                    "blocked": [on_blocked[i][0], on_blocked[i][1]],
                }
            )
        else:
            # ON first (period 1), OFF second (period 2)
            rows.append(
                {
                    "pair": pair_num,
                    "period": 1,
                    "arm": "ON",
                    "valid": v1,
                    "elapsed": [on_elapsed[i][0], on_elapsed[i][1]],
                    "blocked": [on_blocked[i][0], on_blocked[i][1]],
                }
            )
            rows.append(
                {
                    "pair": pair_num,
                    "period": 2,
                    "arm": "OFF",
                    "valid": v2,
                    "elapsed": [off_elapsed[i][0], off_elapsed[i][1]],
                    "blocked": [off_blocked[i][0], off_blocked[i][1]],
                }
            )
    return rows


def test_exact_70_schedules_and_eq7_corners() -> None:
    schedules = generate_balanced_schedules(8)
    assert len(schedules) == 70
    assert len(set(schedules)) == 70
    for s in schedules:
        assert len(s) == 8
        assert sum(s) == 0
        assert s.count(1) == 4 and s.count(-1) == 4

    s_star = [1, -1, 1, -1, 1, -1, 1, -1]

    # 1. Exact 1/70 pass vs 2/70 fail (ties included in upper tail!)
    # 7 pairs with D=+10, 1 pair with D=0 -> still 1/70!
    ivs_1_70 = []
    for idx, si in enumerate(s_star):
        eff = Fraction(0) if idx == 0 else Fraction(10)
        if si == 1:
            ivs_1_70.append(((Fraction(1), Fraction(1)), (Fraction(1) + eff, Fraction(1) + eff)))
        else:
            ivs_1_70.append(((Fraction(1) + eff, Fraction(1) + eff), (Fraction(1), Fraction(1))))
    res_1 = evaluate_single_endpoint(s_star, ivs_1_70)
    assert res_1["p_upper"]["numerator"] == 1
    assert res_1["p_upper"]["denominator"] == 70
    assert res_1["positive_effect"] is True

    # Two zero pairs (one in s_i=+1 at idx=0, one in s_i=-1 at idx=1) -> exact tie -> 2/70 > 0.025!
    ivs_2_70 = []
    for idx, si in enumerate(s_star):
        eff = Fraction(0) if idx in (0, 1) else Fraction(10)
        if si == 1:
            ivs_2_70.append(((Fraction(1), Fraction(1)), (Fraction(1) + eff, Fraction(1) + eff)))
        else:
            ivs_2_70.append(((Fraction(1) + eff, Fraction(1) + eff), (Fraction(1), Fraction(1))))
    res_2 = evaluate_single_endpoint(s_star, ivs_2_70)
    assert res_2["p_upper"]["numerator"] == 2
    assert res_2["p_upper"]["tie_count"] == 2
    assert res_2["criteria"]["p_upper_le_alpha"] is False
    assert res_2["positive_effect"] is False

    # 2. Exact practical 1 ms screen boundary: 999/1000 fails, 1/1 passes
    for eff, expect_pass in [(Fraction(999, 1000), False), (Fraction(1, 1), True)]:
        ivs = [
            ((Fraction(0), Fraction(0)), (eff, eff)) if si == 1 else ((eff, eff), (Fraction(0), Fraction(0)))
            for si in s_star
        ]
        r = evaluate_single_endpoint(s_star, ivs)
        assert r["p_upper"]["numerator"] == 1
        assert r["criteria"]["tau_low_ge_min_effect"] is expect_pass
        assert r["positive_effect"] is expect_pass

    # 3. Single huge outlier (+100 ms) with 7 zeros -> C(7,3) = 35 ties -> p = 35/70 = 1/2
    ivs_out = [
        ((Fraction(0), Fraction(0)), (Fraction(100), Fraction(100)))
        if i == 0
        else ((Fraction(0), Fraction(0)), (Fraction(0), Fraction(0)))
        for i in range(8)
    ]
    r_out = evaluate_single_endpoint(s_star, ivs_out)
    assert r_out["p_upper"]["numerator"] == 35
    assert r_out["p_upper"]["exact"] == "1/2"
    assert r_out["positive_effect"] is False

    # 4. All-zero and negative effects -> p = 70/70 = 1
    ivs_zero = [((Fraction(5), Fraction(5)), (Fraction(5), Fraction(5))) for _ in range(8)]
    assert evaluate_single_endpoint(s_star, ivs_zero)["p_upper"]["numerator"] == 70
    ivs_neg = [
        ((Fraction(10), Fraction(10)), (Fraction(5), Fraction(5)))
        if si == 1
        else ((Fraction(5), Fraction(5)), (Fraction(10), Fraction(10)))
        for si in s_star
    ]
    r_neg = evaluate_single_endpoint(s_star, ivs_neg)
    assert r_neg["p_upper"]["numerator"] == 70
    assert r_neg["tau_low_ms"]["exact"] == "-5/1"

    # 5. Proposition 2: exact period-drift invariance across all 70 schedules
    base_ivs = [
        ((Fraction(2 + i, 2), Fraction(3 + i, 2)), (Fraction(7 + i, 2), Fraction(9 + i, 2)))
        if si == 1
        else ((Fraction(8 + i, 2), Fraction(10 + i, 2)), (Fraction(2 + i, 2), Fraction(4 + i, 2)))
        for i, si in enumerate(s_star)
    ]
    shift = Fraction(137, 3)
    shifted_ivs = [((l1, u1), (l2 + shift, u2 + shift)) for (l1, u1), (l2, u2) in base_ivs]
    r_base = evaluate_single_endpoint(s_star, base_ivs)
    r_shift = evaluate_single_endpoint(s_star, shifted_ivs)
    assert r_base["tau_low_ms"]["exact"] == r_shift["tau_low_ms"]["exact"]
    assert r_base["tau_high_ms"]["exact"] == r_shift["tau_high_ms"]["exact"]
    assert r_base["p_upper"]["numerator"] == r_shift["p_upper"]["numerator"]
    assert r_base["p_lower"]["numerator"] == r_shift["p_lower"]["numerator"]

    # 6. Exhaustive 2^8 = 256 corner proof check of Eq. (7)
    rng = random.Random(600060)
    for _ in range(10):
        sched = list(rng.choice(schedules))
        p_ivs = []
        boxes = []
        for _i in range(8):
            l1 = Fraction(rng.randint(0, 20), 2)
            u1 = l1 + Fraction(rng.randint(0, 8), 2)
            l2 = Fraction(rng.randint(0, 20), 2)
            u2 = l2 + Fraction(rng.randint(0, 8), 2)
            p_ivs.append(((l1, u1), (l2, u2)))
            boxes.append((l2 - u1, u2 - l1))

        res_eq7 = evaluate_single_endpoint(sched, p_ivs)
        max_p_num = -1
        min_p_num = 71
        min_tau = None
        max_tau = None
        for corner in product(*boxes):
            obs = sum(si * di for si, di in zip(sched, corner))
            tau = obs / 8
            tail = sum(1 for s in schedules if sum(si * di for si, di in zip(s, corner)) >= obs)
            max_p_num = max(max_p_num, tail)
            min_p_num = min(min_p_num, tail)
            min_tau = tau if min_tau is None else min(min_tau, tau)
            max_tau = tau if max_tau is None else max(max_tau, tau)

        assert res_eq7["p_upper"]["numerator"] == max_p_num
        assert res_eq7["p_lower"]["numerator"] == min_p_num
        assert res_eq7["tau_low_ms"]["exact"] == f"{min_tau.numerator}/{min_tau.denominator}"
        assert res_eq7["tau_high_ms"]["exact"] == f"{max_tau.numerator}/{max_tau.denominator}"


def test_multiple_endpoints_carryover_visibility_and_failures() -> None:
    sched = [1, -1, 1, -1, 1, -1, 1, -1]

    # Worked Pair from Page 4 (ON elapsed 904, OFF 900; ON blocked [3,4], OFF [1,1.5])
    # Embedded in all 8 pairs -> both endpoints positive ("blocking_and_elapsed_rise")
    rows_both = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(3), Fraction(4))] * 8,
        off_blocked=[(Fraction(1), Fraction(3, 2))] * 8,
        on_elapsed=[(Fraction(904), Fraction(904))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
    )
    res_both = evaluate_multiple_endpoints(rows_both)
    assert res_both["confirmatory_complete"] is True
    assert res_both["joint_outcome"] == "blocking_and_elapsed_rise"
    assert res_both["pairs"][0]["endpoints"]["blocked"]["signed_contrast_bounds_ms"][0]["exact"] == "3/2"
    assert res_both["pairs"][0]["endpoints"]["blocked"]["signed_contrast_bounds_ms"][1]["exact"] == "3/1"
    assert res_both["pairs"][0]["endpoints"]["elapsed"]["signed_contrast_bounds_ms"][0]["exact"] == "4/1"
    assert res_both["endpoints"]["blocked"]["p_upper"]["numerator"] == 1
    assert res_both["endpoints"]["elapsed"]["p_upper"]["numerator"] == 1

    # Only elapsed rises (wide blocking uncertainty makes conservative blocking fail!)
    rows_only_e = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(2), Fraction(6))] * 8,
        off_blocked=[(Fraction(1), Fraction(3))] * 8,  # D_B in [-1, 5] -> tau_low = -1 < 1
        on_elapsed=[(Fraction(905), Fraction(905))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
    )
    res_only_e = evaluate_multiple_endpoints(rows_only_e)
    assert res_only_e["joint_outcome"] == "only_elapsed_rises"
    assert res_only_e["endpoints"]["blocked"]["p_lower"]["numerator"] == 1
    assert res_only_e["endpoints"]["blocked"]["positive_effect"] is False
    assert res_only_e["endpoints"]["elapsed"]["positive_effect"] is True

    # Only blocking rises
    rows_only_b = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(5), Fraction(5))] * 8,
        off_blocked=[(Fraction(1), Fraction(1))] * 8,
        on_elapsed=[(Fraction(900), Fraction(900))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
    )
    assert evaluate_multiple_endpoints(rows_only_b)["joint_outcome"] == "only_blocking_rises"

    # Neither clears rule + Proposition 4 visibility metadata trap
    rows_neither = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(2), Fraction(2))] * 8,
        off_blocked=[(Fraction(2), Fraction(2))] * 8,
        on_elapsed=[(Fraction(900), Fraction(900))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
    )
    res_vis = evaluate_multiple_endpoints(
        rows_neither,
        metadata={"visibility": {"on_matching_stacks": 12, "off_matching_stacks": 0}},
    )
    assert res_vis["joint_outcome"] == "neither_clears_rule"
    assert res_vis["endpoints"]["blocked"]["p_upper"]["numerator"] == 70
    assert res_vis["metadata"]["visibility"]["off_matching_stacks"] == 0

    # Page 4 Carryover Counterexample: ON adds +2 ms, warms cache reducing next OFF by 4 ms
    # ON-first -> D = 6 ms; OFF-first -> D = 2 ms; balanced mean = 4 ms; order diff = +4 ms!
    on_e_carry = []
    off_e_carry = []
    for si in sched:
        if si == -1:  # ON first: ON=902, OFF=896 -> D = +6
            on_e_carry.append((Fraction(902), Fraction(902)))
            off_e_carry.append((Fraction(896), Fraction(896)))
        else:  # OFF first: OFF=900, ON=902 -> D = +2
            on_e_carry.append((Fraction(902), Fraction(902)))
            off_e_carry.append((Fraction(900), Fraction(900)))
    rows_carry = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(1), Fraction(1))] * 8,
        off_blocked=[(Fraction(1), Fraction(1))] * 8,
        on_elapsed=on_e_carry,
        off_elapsed=off_e_carry,
    )
    res_carry = evaluate_multiple_endpoints(rows_carry)
    assert res_carry["endpoints"]["elapsed"]["tau_low_ms"]["exact"] == "4/1"
    diag_e = res_carry["diagnostics"]["elapsed"]
    assert diag_e["on_first_mean_contrast_ms"][0]["exact"] == "6/1"
    assert diag_e["off_first_mean_contrast_ms"][0]["exact"] == "2/1"
    assert diag_e["order_difference_on_first_minus_off_first_ms"][0]["exact"] == "4/1"
    assert diag_e["order_asymmetry_excludes_zero"] is True

    # Failure 1: assignment-dependent loss (3 ON valid=False, 0 OFF invalid)
    vmask = [(True, False), (False, True), (True, False)] + [(True, True)] * 5
    rows_loss = _make_8pair_rows(
        sched,
        on_blocked=[(Fraction(5), Fraction(5))] * 8,
        off_blocked=[(Fraction(1), Fraction(1))] * 8,
        on_elapsed=[(Fraction(905), Fraction(905))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
        valid_mask=vmask,
    )
    res_loss = evaluate_multiple_endpoints(rows_loss)
    assert res_loss["confirmatory_complete"] is False
    assert res_loss["joint_outcome"] == "incomplete_confirmatory"
    assert res_loss["endpoints"]["blocked"]["call"] == "incomplete"
    assert res_loss["failures"]["failures_by_arm"]["ON"] == 3
    assert res_loss["failures"]["failures_by_arm"]["OFF"] == 0
    assert res_loss["failures"]["assignment_dependent_loss_gap"] == 3
    assert res_loss["arm_distributions"]["all_known_rows"]["ON"]["elapsed"]["count"] == 8

    # Failure 2: missing run (15 rows)
    res_miss = evaluate_multiple_endpoints(rows_both[:-1])
    assert res_miss["confirmatory_complete"] is False
    assert res_miss["joint_outcome"] == "incomplete_confirmatory"
    assert len(res_miss["failures"]["missing_slots"]) == 1

    # Failure 3: unbalanced schedule (5 ON-first, 3 OFF-first)
    unbal = [1, 1, 1, -1, -1, -1, -1, -1]
    rows_unbal = _make_8pair_rows(
        unbal,
        on_blocked=[(Fraction(5), Fraction(5))] * 8,
        off_blocked=[(Fraction(1), Fraction(1))] * 8,
        on_elapsed=[(Fraction(905), Fraction(905))] * 8,
        off_elapsed=[(Fraction(900), Fraction(900))] * 8,
    )
    res_unbal = evaluate_multiple_endpoints(rows_unbal)
    assert res_unbal["confirmatory_complete"] is False
    assert res_unbal["schedule_balanced"] is False

    # Failure 4: mismatched arms in pair 1 (both ON)
    rows_mism = [dict(r) for r in rows_both]
    rows_mism[0]["arm"] = "ON"
    res_mism = evaluate_multiple_endpoints(rows_mism)
    assert res_mism["confirmatory_complete"] is False

    # Failure 5: inverted interval low > high
    rows_inv = [dict(r) for r in rows_both]
    rows_inv[0]["blocked"] = [Fraction(5), Fraction(2)]
    res_inv = evaluate_multiple_endpoints(rows_inv)
    assert res_inv["confirmatory_complete"] is False

    # Failure 6: valid=False with null blocked but known elapsed preserved by arm
    rows_null_b = [dict(r) for r in rows_both]
    rows_null_b[1] = dict(rows_null_b[1], valid=False, blocked=None, failure_reason="lost_cswitch")
    res_null_b = evaluate_multiple_endpoints(rows_null_b)
    assert res_null_b["confirmatory_complete"] is False
    assert res_null_b["joint_outcome"] == "incomplete_confirmatory"
    assert res_null_b["failures"]["failures_by_arm"]["ON"] == 1
    assert res_null_b["arm_distributions"]["all_known_rows"]["ON"]["elapsed"]["count"] == 8
    assert res_null_b["arm_distributions"]["all_known_rows"]["ON"]["blocked"]["count"] == 7
    assert res_null_b["arm_distributions"]["valid_rows_only"]["ON"]["elapsed"]["count"] == 7


def test_validation_and_adversarial_edge_cases() -> None:
    # Zero-length and empty windows
    assert _ticks(construct_phase_window([[0, "in"]], [[10, 10]], map_lo=0, map_hi=5)) == (0, 0, 0, 0)
    assert _ticks(construct_phase_window([[0, "in"]], [], map_lo=0, map_hi=5)) == (0, 0, 0, 0)

    # Strict validation rejections
    bad_calls = [
        lambda: construct_phase_window([[0, "in"]], [[0, 10]], freq=0),
        lambda: construct_phase_window([[0, "in"]], [[0, 10]], map_lo=5, map_hi=4),
        lambda: construct_phase_window([[0, "in"]], [[10, 5]]),
        lambda: construct_phase_window([[0, "in"]], [[0, 10]], t0=20, t1=10),
        lambda: construct_phase_window([[1.5, "in"]], [[0, 10]]),  # type: ignore[list-item]
        lambda: construct_phase_window([[True, "in"]], [[0, 10]]),  # type: ignore[list-item]
    ]
    for fn in bad_calls:
        raised = False
        try:
            fn()
        except ValueError:
            raised = True
        assert raised, "Expected ValueError for invalid input"

    # Worker-lifetime boundary crossings at both t0 and t1 across map_lo..map_hi
    evs = [[0, "in"], [5, "wait"], [10, "in"]]
    fast = construct_phase_window(
        events=evs,
        windows=[[100, 110]],
        freq=1000,
        map_lo=98,
        map_hi=102,
        t0=100,
        t1=110,
        lifetime_clock="worker",
    )
    o_t, o_b, o_bt = _brute_force_offset_oracle(
        evs, [[100, 110]], 98, 102, t0=100, t1=110, lifetime_clock="worker"
    )
    assert _ticks(fast) == o_t
    assert fast["blocked_interval_ticks"] == o_b
    assert fast["blocked_tight_ticks"] == o_bt
    assert fast["offset_extrema_ticks"]["lifetime_subranges"] >= 3

    # Hex-string CRC checksum accepted cleanly
    hex_row = _make_capture_row("hex_crc", "ON")
    hex_row["phases"][0]["sum"] = "0x97d29900"
    hex_row["phases"][2]["sum"] = "0x97d29900"
    hex_row["phases"][4]["sum"] = "0x2fa53200"
    c_hex = construct_row(hex_row)
    assert c_hex["valid_structure"] is True

    # Malformed challenge case isolated without crashing sibling cases
    mixed_suite = score_challenge_payload(
        {
            "cases": [
                {"id": "bad_bracket", "kind": "stream", "events": [], "windows": [[0, 10]], "map_lo": 5, "map_hi": 1},
                {"id": "good_stream", "kind": "stream", "events": [[0, "in"]], "windows": [[0, 10]]},
            ]
        }
    )
    assert mixed_suite["case_count"] == 2
    assert mixed_suite["cases"][0]["valid_case"] is False
    assert mixed_suite["cases"][1]["valid_case"] is True
    assert _ticks(mixed_suite["cases"][1]["windows"][0]) == (10, 0, 0, 0)


def _make_capture_row(
    run_id: str,
    arm: str,
    *,
    pair: Optional[int] = None,
    period: Optional[int] = None,
    compute_wait_ms: int = 0,
    sleep_wait_ms: int = 390,
    bad_crc: bool = False,
    freq: int = 10_000_000,
    map_lo: int = 1_000_000,
    map_hi: int = 1_000_000,
) -> Dict[str, Any]:
    """Build a synthetic real-capture row at 10 MHz QPC matching schema.txt."""
    ref = compute_crc_reference()
    ms = freq // 1000  # 10,000 ticks per ms
    base = 50_000 * ms  # worker tick start

    c1_s, c1_e = base, base + (200 + compute_wait_ms) * ms
    s1_s, s1_e = c1_e, c1_e + 400 * ms
    c2_s, c2_e = s1_e, s1_e + (200 + compute_wait_ms) * ms
    s2_s, s2_e = c2_e, c2_e + 400 * ms
    t0 = base - 10 * ms
    t1 = s2_e + 10 * ms

    # Trace ticks = worker_tick - map_lo
    ev: List[List[Any]] = [[t0 - map_lo, "in"]]
    if compute_wait_ms > 0:
        w1 = c1_s + 50 * ms - map_lo
        ev.extend([[w1, "wait"], [w1 + compute_wait_ms * ms, "ready"], [w1 + compute_wait_ms * ms + ms, "in"]])
    ev.extend(
        [
            [s1_s + 2 * ms - map_lo, "wait"],
            [s1_s + (2 + sleep_wait_ms) * ms - map_lo, "ready"],
            [s1_s + (3 + sleep_wait_ms) * ms - map_lo, "in"],
        ]
    )
    if compute_wait_ms > 0:
        w2 = c2_s + 50 * ms - map_lo
        ev.extend([[w2, "wait"], [w2 + compute_wait_ms * ms, "ready"], [w2 + compute_wait_ms * ms + ms, "in"]])
    ev.extend(
        [
            [s2_s + 2 * ms - map_lo, "wait"],
            [s2_s + (2 + sleep_wait_ms) * ms - map_lo, "ready"],
            [s2_s + (3 + sleep_wait_ms) * ms - map_lo, "in"],
        ]
    )

    block_sum = (ref["block_sum"] ^ 1) if bad_crc else ref["block_sum"]
    full_sum = (ref["full_sum"] ^ 1) if bad_crc else ref["full_sum"]
    row: Dict[str, Any] = {
        "id": run_id,
        "arm": arm,
        "t0": t0,
        "t1": t1,
        "freq": freq,
        "map_lo": map_lo,
        "map_hi": map_hi,
        "events": ev,
        "phases": [
            {"name": "compute1", "start": c1_s, "end": c1_e, "calls": 256, "sum": block_sum},
            {"name": "sleep1", "start": s1_s, "end": s1_e, "calls": 0, "sum": 0},
            {"name": "compute2", "start": c2_s, "end": c2_e, "calls": 256, "sum": block_sum},
            {"name": "sleep2", "start": s2_s, "end": s2_e, "calls": 0, "sum": 0},
            {"name": "full", "start": c1_s, "end": s2_e, "calls": 512, "sum": full_sum},
        ],
    }
    if pair is not None:
        row["pair"] = pair
    if period is not None:
        row["period"] = period
    return row


def test_real_capture_qualification_scored_and_cli() -> None:
    # Qualification pass
    q_on = _make_capture_row("qual_on", "ON", compute_wait_ms=2, sleep_wait_ms=390)
    q_off = _make_capture_row("qual_off", "OFF", compute_wait_ms=0, sleep_wait_ms=390)
    q_on["eligible_base_events"] = 100
    q_on["requested_attached_stacks"] = 40
    q_off["eligible_base_events"] = 100
    q_off["requested_attached_stacks"] = 0
    q_res = evaluate_qualification([q_on, q_off])
    assert q_res["qualified"] is True
    assert q_res["distinct_from_scored"] is True

    # Qualification fail: sleep blocked < 350 ms
    q_low_sleep = _make_capture_row("qual_off_low", "OFF", sleep_wait_ms=340)
    assert evaluate_qualification([q_on, q_low_sleep])["qualified"] is False

    # Qualification fail: wrong CRC sum
    q_bad_crc = _make_capture_row("qual_off_crc", "OFF", bad_crc=True)
    assert evaluate_qualification([q_on, q_bad_crc])["qualified"] is False

    # Qualification fail: OFF has requested attached stack
    q_off_leak = _make_capture_row("qual_off_leak", "OFF")
    q_off_leak["eligible_base_events"] = 100
    q_off_leak["requested_attached_stacks"] = 1
    assert evaluate_qualification([q_on, q_off_leak])["qualified"] is False

    # Full 16-run real-capture scored pipeline + distinct qualification
    sched = [1, -1, 1, -1, 1, -1, 1, -1]
    scored_rows = []
    for idx, si in enumerate(sched):
        p = idx + 1
        if si == 1:
            scored_rows.append(_make_capture_row(f"p{p}_r1_off", "OFF", pair=p, period=1, compute_wait_ms=0))
            scored_rows.append(_make_capture_row(f"p{p}_r2_on", "ON", pair=p, period=2, compute_wait_ms=3))
        else:
            scored_rows.append(_make_capture_row(f"p{p}_r1_on", "ON", pair=p, period=1, compute_wait_ms=3))
            scored_rows.append(_make_capture_row(f"p{p}_r2_off", "OFF", pair=p, period=2, compute_wait_ms=0))

    cap_res = score_capture_payload({"qualification": [q_on, q_off], "scored": scored_rows})
    assert cap_res["qualification"]["qualified"] is True
    assert cap_res["qualification_and_scored_distinct"] is True
    inf = cap_res["scored"]["inference"]
    assert inf["confirmatory_complete"] is True
    assert inf["joint_outcome"] == "blocking_and_elapsed_rise"
    assert inf["endpoints"]["blocked"]["tau_low_ms"]["exact"] == "6/1"
    assert inf["endpoints"]["elapsed"]["tau_low_ms"]["exact"] == "6/1"
    assert inf["endpoints"]["blocked"]["p_upper"]["numerator"] == 1

    # Qualification ID leak into scored must fail distinctness and confirmatory completeness
    leaked = list(scored_rows)
    leaked[0] = dict(leaked[0], id="qual_on")
    cap_leak = score_capture_payload({"qualification": [q_on, q_off], "scored": leaked})
    assert cap_leak["qualification_and_scored_distinct"] is False
    assert cap_leak["scored"]["inference"]["confirmatory_complete"] is False

    # End-to-end Fable input-only JSON challenge interface + CLI + minimal-witness compare
    fable_payload = {
        "cases": [
            {
                "id": "stream_missing_ready",
                "kind": "stream",
                "events": [[0, "in"], [3, "wait"], [9, "in"]],
                "windows": [[0, 10]],
                "map_lo": 0,
                "map_hi": 0,
                "notes": "worked missing ready",
            },
            {
                "id": "pairs_exact_decimal",
                "kind": "pairs",
                "rows": [
                    {
                        "pair": i + 1,
                        "period": 1 if si == 1 else 2,
                        "arm": "OFF",
                        "valid": True,
                        "elapsed": [900.0, 900.0],
                        "blocked": [1.0, 1.5],
                    }
                    for i, si in enumerate(sched)
                ]
                + [
                    {
                        "pair": i + 1,
                        "period": 2 if si == 1 else 1,
                        "arm": "ON",
                        "valid": True,
                        "elapsed": [904.0, 904.0],
                        "blocked": [3.0, 4.0],
                    }
                    for i, si in enumerate(sched)
                ],
                "visibility": {"note": "OFF stacks zero by construction"},
            },
        ]
    }
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        in_path = td / "challenges.json"
        out_path = td / "scores.json"
        other_path = td / "other.json"
        diff_path = td / "diff.json"

        in_path.write_text(json.dumps(fable_payload), encoding="utf-8")
        assert cli_main(["score-challenges", str(in_path), "-o", str(out_path)]) == 0
        scored = load_json_exact(out_path)
        assert scored["case_count"] == 2
        assert scored["cases"][0]["windows"][0]["ticks"]["unknown"] == 6
        assert scored["cases"][1]["result"]["joint_outcome"] == "blocking_and_elapsed_rise"
        assert (
            scored["cases"][1]["result"]["endpoints"]["blocked"]["tau_low_ms"]["exact"] == "3/2"
        )

        # Exact compare -> 0 disagreements
        assert compare_returns(scored, scored)["exact_match"] is True

        # Perturb one field -> exactly 1 minimal witness
        perturbed = json.loads(out_path.read_text(encoding="utf-8"))
        perturbed["cases"][0]["windows"][0]["ticks"]["unknown"] = 5
        other_path.write_text(dump_json_deterministic(perturbed), encoding="utf-8")
        assert cli_main(["compare", str(out_path), str(other_path), "-o", str(diff_path)]) == 0
        diff = load_json_exact(diff_path)
        assert diff["exact_match"] is False
        assert diff["disagreement_count"] == 1
        assert diff["witnesses"][0]["path"] == "cases[stream_missing_ready].windows[0].ticks.unknown"
        assert diff["witnesses"][0]["mine"] == 6
        assert diff["witnesses"][0]["other"] == 5


def run_all_tests() -> Dict[str, Any]:
    tests = [
        ("crc_reference", test_crc_reference),
        ("handoff_worked_traces", test_handoff_worked_traces),
        ("initial_state_and_missing_ready_boundaries", test_initial_state_and_missing_ready_boundaries),
        ("equal_time_conflicts_and_missing_transitions", test_equal_time_conflicts_and_missing_transitions),
        ("offset_uncertainty_and_lifetime", test_offset_uncertainty_and_lifetime),
        ("exact_70_schedules_and_eq7_corners", test_exact_70_schedules_and_eq7_corners),
        ("multiple_endpoints_carryover_visibility_and_failures", test_multiple_endpoints_carryover_visibility_and_failures),
        ("validation_and_adversarial_edge_cases", test_validation_and_adversarial_edge_cases),
        ("real_capture_qualification_scored_and_cli", test_real_capture_qualification_scored_and_cli),
    ]
    results = []
    for name, fn in tests:
        fn()
        results.append({"name": name, "status": "PASS"})
    return {
        "suite": "wp-0060-gemini-self-test/v1",
        "passed": len(results),
        "failed": 0,
        "tests": results,
    }


if __name__ == "__main__":
    summary = run_all_tests()
    sys.stdout.write(json.dumps(summary, indent=2) + "\n")
