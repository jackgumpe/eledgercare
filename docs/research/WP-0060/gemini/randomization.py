"""Exact balanced 70-schedule randomization inference and conservative multiple-endpoint tests.

Implements Method III, Inference (Equations 4-7, Propositions 2-4), and the
four-cell plus incomplete-failure decision rules of the WP-0060 handoff using
exact rational arithmetic (fractions.Fraction) throughout.
"""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .phase_constructor import format_fraction_decimal, format_fraction_exact, serialize_ms

DEFAULT_N_PAIRS: int = 8
DEFAULT_ALPHA: Fraction = Fraction(1, 40)  # 0.025 per endpoint; FWER <= 0.05 by union bound
DEFAULT_MIN_EFFECT_MS: Fraction = Fraction(1, 1)  # 1 ms per workload engineering screen


def parse_exact_rational(value: Any, name: str = "value") -> Fraction:
    """Parse int, Fraction, Decimal, str, or finite float into an exact Fraction."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be numeric, not bool: {value!r}")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"{name} must be finite, got {value!r}")
        return Fraction(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        return Fraction(str(value))
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError(f"{name} is empty string")
        try:
            return Fraction(text)
        except ValueError as exc:
            raise ValueError(f"{name} is not a valid rational: {value!r}") from exc
    raise ValueError(f"{name} has unsupported numeric type {type(value).__name__}: {value!r}")


def _parse_interval(
    raw: Any,
    name: str,
) -> Tuple[Optional[Tuple[Fraction, Fraction]], Optional[str]]:
    if raw is None:
        return None, f"{name} is missing (null)"
    if not isinstance(raw, (list, tuple)) or len(raw) != 2:
        return None, f"{name} must be a [low, high] pair, got {raw!r}"
    try:
        lo = parse_exact_rational(raw[0], f"{name}[0]")
        hi = parse_exact_rational(raw[1], f"{name}[1]")
    except ValueError as exc:
        return None, str(exc)
    if lo > hi:
        return None, f"{name} has low ({lo}) > high ({hi})"
    return (lo, hi), None


def _normalize_arm(raw_arm: Any) -> Optional[str]:
    if isinstance(raw_arm, str):
        up = raw_arm.strip().upper()
        if up in ("ON", "OFF"):
            return up
        return None
    if isinstance(raw_arm, bool):
        return "ON" if raw_arm else "OFF"
    if isinstance(raw_arm, int):
        if raw_arm == 1:
            return "ON"
        if raw_arm == 0:
            return "OFF"
    return None


def generate_balanced_schedules(n_pairs: int = DEFAULT_N_PAIRS) -> List[Tuple[int, ...]]:
    """Enumerate all exact balanced schedules Omega = {s in {-1,+1}^n : sum(s) = 0}.

    For n_pairs = 8, |Omega| = C(8, 4) = 70 schedules (4 ON-second/+1, 4 ON-first/-1).
    """
    if isinstance(n_pairs, bool) or not isinstance(n_pairs, int) or n_pairs <= 0 or n_pairs % 2 != 0:
        raise ValueError(f"n_pairs must be a positive even integer, got {n_pairs!r}")
    half = n_pairs // 2
    schedules: List[Tuple[int, ...]] = []
    for pos_indices in combinations(range(n_pairs), half):
        pos_set = set(pos_indices)
        schedules.append(tuple(1 if i in pos_set else -1 for i in range(n_pairs)))
    return schedules


def _interval_mean(intervals: Sequence[Tuple[Fraction, Fraction]]) -> Optional[Tuple[Fraction, Fraction]]:
    if not intervals:
        return None
    k = len(intervals)
    lo = sum((iv[0] for iv in intervals), Fraction(0, 1)) / k
    hi = sum((iv[1] for iv in intervals), Fraction(0, 1)) / k
    return (lo, hi)


def _exact_median(values: Sequence[Fraction]) -> Fraction:
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def _summarize_intervals(intervals: Sequence[Tuple[Fraction, Fraction]]) -> Dict[str, Any]:
    if not intervals:
        return {"count": 0}
    lows = [iv[0] for iv in intervals]
    highs = [iv[1] for iv in intervals]
    widths = [iv[1] - iv[0] for iv in intervals]
    n = len(intervals)
    mean_lo = sum(lows, Fraction(0, 1)) / n
    mean_hi = sum(highs, Fraction(0, 1)) / n
    mean_w = sum(widths, Fraction(0, 1)) / n
    return {
        "count": n,
        "min_low_ms": serialize_ms(min(lows)),
        "median_low_ms": serialize_ms(_exact_median(lows)),
        "mean_low_ms": serialize_ms(mean_lo),
        "max_low_ms": serialize_ms(max(lows)),
        "min_high_ms": serialize_ms(min(highs)),
        "median_high_ms": serialize_ms(_exact_median(highs)),
        "mean_high_ms": serialize_ms(mean_hi),
        "max_high_ms": serialize_ms(max(highs)),
        "mean_uncertainty_width_ms": serialize_ms(mean_w),
        "max_uncertainty_width_ms": serialize_ms(max(widths)),
    }


def _serialize_interval(iv: Optional[Tuple[Fraction, Fraction]]) -> Optional[List[Dict[str, Any]]]:
    if iv is None:
        return None
    return [serialize_ms(iv[0]), serialize_ms(iv[1])]


def evaluate_single_endpoint(
    schedule: Sequence[int],
    period_intervals: Sequence[Tuple[Tuple[Fraction, Fraction], Tuple[Fraction, Fraction]]],
    *,
    alpha: Fraction = DEFAULT_ALPHA,
    min_effect_ms: Fraction = DEFAULT_MIN_EFFECT_MS,
) -> Dict[str, Any]:
    """Run exact balanced randomization test with conservative interval bounds (Eq. 6-7).

    Parameters:
    - schedule: realized s* in Omega, where s_i = +1 (ON second) or -1 (ON first)
    - period_intervals: sequence of ((l_i1, u_i1), (l_i2, u_i2)) exact Fraction bounds
    - alpha: one-sided significance threshold (default 0.025 = 1/40)
    - min_effect_ms: practical lower mean effect screen (default 1 ms)
    """
    n_pairs = len(schedule)
    if len(period_intervals) != n_pairs:
        raise ValueError(
            f"schedule length ({n_pairs}) != period_intervals length ({len(period_intervals)})"
        )
    s_star = tuple(schedule)
    if any(s not in (-1, 1) for s in s_star):
        raise ValueError(f"schedule entries must be -1 or +1, got {s_star!r}")
    if n_pairs == 0 or n_pairs % 2 != 0 or sum(s_star) != 0:
        raise ValueError(
            f"Realized schedule {s_star!r} is not balanced (requires even n and sum(s*)=0)"
        )

    schedules = generate_balanced_schedules(n_pairs)
    omega_size = len(schedules)
    if s_star not in schedules:
        raise AssertionError("Balanced realized schedule not found in enumerated Omega")

    alpha_q = parse_exact_rational(alpha, "alpha")
    min_eff_q = parse_exact_rational(min_effect_ms, "min_effect_ms")

    a_list: List[Fraction] = []
    b_list: List[Fraction] = []
    d_least: List[Fraction] = []
    d_most: List[Fraction] = []
    signed_contrasts: List[Tuple[Fraction, Fraction]] = []
    pair_details: List[Dict[str, Any]] = []

    for idx, (s_i, ((l1, u1), (l2, u2))) in enumerate(zip(s_star, period_intervals)):
        if l1 > u1 or l2 > u2:
            raise ValueError(f"Inverted period interval at pair index {idx}")
        a_i = l2 - u1
        b_i = u2 - l1
        a_list.append(a_i)
        b_list.append(b_i)

        # Eq. (7): d_i^dagger = a_i if s*_i = +1 else b_i
        if s_i == 1:
            d_dag = a_i
            d_ddag = b_i
            d_signed = (a_i, b_i)
        else:
            d_dag = b_i
            d_ddag = a_i
            d_signed = (-b_i, -a_i)

        d_least.append(d_dag)
        d_most.append(d_ddag)
        signed_contrasts.append(d_signed)

        pair_details.append(
            {
                "pair_index": idx,
                "s_i": s_i,
                "order": "OFF_first" if s_i == 1 else "ON_first",
                "period1_bounds_ms": _serialize_interval((l1, u1)),
                "period2_bounds_ms": _serialize_interval((l2, u2)),
                "chronological_diff_bounds_ms": _serialize_interval((a_i, b_i)),
                "signed_contrast_bounds_ms": _serialize_interval(d_signed),
                "d_least_favorable_ms": serialize_ms(d_dag),
                "d_most_favorable_ms": serialize_ms(d_ddag),
            }
        )

    # Exact numerator comparison without dividing by n (multiply T(s,d) by n):
    # T(s, d) >= T(s*, d)  <=>  sum_i s_i d_i >= sum_i s*_i d_i
    obs_sum_least = sum((s_i * d_i for s_i, d_i in zip(s_star, d_least)), Fraction(0, 1))
    obs_sum_most = sum((s_i * d_i for s_i, d_i in zip(s_star, d_most)), Fraction(0, 1))
    tau_low = obs_sum_least / n_pairs
    tau_high = obs_sum_most / n_pairs

    tail_upper = 0
    ties_upper = 0
    strict_upper = 0
    tail_lower = 0
    ties_lower = 0
    strict_lower = 0

    for s in schedules:
        val_least = sum((si * di for si, di in zip(s, d_least)), Fraction(0, 1))
        if val_least >= obs_sum_least:
            tail_upper += 1
            if val_least == obs_sum_least:
                ties_upper += 1
            else:
                strict_upper += 1

        val_most = sum((si * di for si, di in zip(s, d_most)), Fraction(0, 1))
        if val_most >= obs_sum_most:
            tail_lower += 1
            if val_most == obs_sum_most:
                ties_lower += 1
            else:
                strict_lower += 1

    if not (1 <= tail_lower <= tail_upper <= omega_size):
        raise AssertionError(
            f"Tail count ordering invariant failed: 1 <= {tail_lower} <= {tail_upper} <= {omega_size}"
        )

    p_upper = Fraction(tail_upper, omega_size)
    p_lower = Fraction(tail_lower, omega_size)

    p_passes = p_upper <= alpha_q
    effect_passes = tau_low >= min_eff_q
    positive_effect = p_passes and effect_passes

    # Exact collapse check when all intervals are degenerate (U = 0)
    all_exact = all(a_i == b_i for a_i, b_i in zip(a_list, b_list))
    if all_exact and (tau_low != tau_high or tail_lower != tail_upper):
        raise AssertionError("Degenerate exact intervals failed to collapse bounds")

    return {
        "n_pairs": n_pairs,
        "omega_size": omega_size,
        "realized_schedule": list(s_star),
        "all_intervals_exact": all_exact,
        "tau_low_ms": serialize_ms(tau_low),
        "tau_high_ms": serialize_ms(tau_high),
        "p_upper": {
            "numerator": tail_upper,
            "denominator": omega_size,
            "exact": format_fraction_exact(p_upper),
            "decimal": format_fraction_decimal(p_upper, places=9),
            "approx": float(p_upper),
            "tie_count": ties_upper,
            "strict_exceed_count": strict_upper,
        },
        "p_lower": {
            "numerator": tail_lower,
            "denominator": omega_size,
            "exact": format_fraction_exact(p_lower),
            "decimal": format_fraction_decimal(p_lower, places=9),
            "approx": float(p_lower),
            "tie_count": ties_lower,
            "strict_exceed_count": strict_lower,
        },
        "criteria": {
            "alpha_exact": format_fraction_exact(alpha_q),
            "alpha_decimal": format_fraction_decimal(alpha_q, places=6),
            "min_effect_ms_exact": format_fraction_exact(min_eff_q),
            "p_upper_le_alpha": p_passes,
            "tau_low_ge_min_effect": effect_passes,
        },
        "positive_effect": positive_effect,
        "call": "positive_control_effect" if positive_effect else "no_positive_call",
        "pairs": pair_details,
    }


def _compute_order_and_drift_diagnostics(
    complete_pairs: Sequence[Dict[str, Any]],
    endpoint: str,
) -> Dict[str, Any]:
    """Compute order-split (ON-first vs OFF-first), early/late, and period-drift diagnostics."""
    on_first_contrasts: List[Tuple[Fraction, Fraction]] = []
    off_first_contrasts: List[Tuple[Fraction, Fraction]] = []
    all_contrasts: List[Tuple[Fraction, Fraction]] = []
    chrono_diffs: List[Tuple[Fraction, Fraction]] = []

    for cp in complete_pairs:
        iv_map = cp["endpoints"].get(endpoint)
        if iv_map is None:
            continue
        c_iv = iv_map["signed_contrast"]
        d_iv = iv_map["chrono_diff"]
        all_contrasts.append(c_iv)
        chrono_diffs.append(d_iv)
        if cp["s_i"] == -1:
            on_first_contrasts.append(c_iv)
        else:
            off_first_contrasts.append(c_iv)

    on_first_mean = _interval_mean(on_first_contrasts)
    off_first_mean = _interval_mean(off_first_contrasts)
    order_diff: Optional[Tuple[Fraction, Fraction]] = None
    order_asymmetry_nonzero = False
    if on_first_mean is not None and off_first_mean is not None:
        order_diff = (
            on_first_mean[0] - off_first_mean[1],
            on_first_mean[1] - off_first_mean[0],
        )
        order_asymmetry_nonzero = order_diff[0] > 0 or order_diff[1] < 0

    half = len(all_contrasts) // 2
    early_mean = _interval_mean(all_contrasts[:half]) if half > 0 else None
    late_mean = _interval_mean(all_contrasts[half:]) if half > 0 else None
    late_minus_early: Optional[Tuple[Fraction, Fraction]] = None
    if early_mean is not None and late_mean is not None:
        late_minus_early = (
            late_mean[0] - early_mean[1],
            late_mean[1] - early_mean[0],
        )

    period_drift_mean = _interval_mean(chrono_diffs)

    return {
        "available_pair_count": len(all_contrasts),
        "on_first_count": len(on_first_contrasts),
        "off_first_count": len(off_first_contrasts),
        "on_first_mean_contrast_ms": _serialize_interval(on_first_mean),
        "off_first_mean_contrast_ms": _serialize_interval(off_first_mean),
        "order_difference_on_first_minus_off_first_ms": _serialize_interval(order_diff),
        "order_asymmetry_excludes_zero": order_asymmetry_nonzero,
        "early_half_mean_contrast_ms": _serialize_interval(early_mean),
        "late_half_mean_contrast_ms": _serialize_interval(late_mean),
        "late_minus_early_contrast_ms": _serialize_interval(late_minus_early),
        "period2_minus_period1_mean_ms": _serialize_interval(period_drift_mean),
    }


def _sort_pair_keys(keys: Sequence[Any]) -> List[Any]:
    if all(isinstance(k, int) and not isinstance(k, bool) for k in keys):
        return sorted(keys)
    return sorted(keys, key=lambda x: str(x))


def evaluate_multiple_endpoints(
    rows: Sequence[Dict[str, Any]],
    *,
    expected_pairs: int = DEFAULT_N_PAIRS,
    alpha: Fraction = DEFAULT_ALPHA,
    min_effect_ms: Fraction = DEFAULT_MIN_EFFECT_MS,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Evaluate paired ON/OFF experiment on both endpoints (blocked, elapsed) conservatively.

    Enforces Method III + Inference + Failures rules:
    - Keeps all 2 * expected_pairs (default 16) randomized assignments visible.
    - Any missing run, valid=False, mismatched arm, duplicate slot, inverted interval,
      or unbalanced schedule makes the confirmatory result incomplete (never drops pairs
      for confirmatory rejection) while still reporting known distributions, bounds,
      available pair contrasts, and failure counts by arm.
    - Applies conservative per-endpoint alpha (0.025, FWER <= 0.05) and 1 ms screen.
    """
    alpha_q = parse_exact_rational(alpha, "alpha")
    min_eff_q = parse_exact_rational(min_effect_ms, "min_effect_ms")
    if (
        isinstance(expected_pairs, bool)
        or not isinstance(expected_pairs, int)
        or expected_pairs <= 0
        or expected_pairs % 2 != 0
    ):
        raise ValueError(f"expected_pairs must be a positive even integer, got {expected_pairs!r}")

    expected_rows = 2 * expected_pairs
    completeness_issues: List[str] = []
    failures_by_arm: Dict[str, int] = {"ON": 0, "OFF": 0, "UNKNOWN": 0}
    valid_by_arm: Dict[str, int] = {"ON": 0, "OFF": 0, "UNKNOWN": 0}

    arm_known_all: Dict[str, Dict[str, List[Tuple[Fraction, Fraction]]]] = {
        "ON": {"blocked": [], "elapsed": []},
        "OFF": {"blocked": [], "elapsed": []},
    }
    arm_known_valid: Dict[str, Dict[str, List[Tuple[Fraction, Fraction]]]] = {
        "ON": {"blocked": [], "elapsed": []},
        "OFF": {"blocked": [], "elapsed": []},
    }

    parsed_rows: List[Dict[str, Any]] = []
    by_pair_period: Dict[Tuple[Any, int], Dict[str, Any]] = {}
    pair_keys_seen: set[Any] = set()

    for idx, row in enumerate(rows):
        pair_key = row.get("pair")
        period = row.get("period")
        raw_arm = row.get("arm")
        arm = _normalize_arm(raw_arm)
        arm_bucket = arm if arm is not None else "UNKNOWN"
        raw_valid = row.get("valid")

        row_issues: List[str] = []
        if pair_key is None:
            row_issues.append(f"rows[{idx}] missing pair")
        else:
            pair_keys_seen.add(pair_key)

        if isinstance(period, bool) or period not in (1, 2):
            row_issues.append(f"rows[{idx}] invalid period {period!r} (expected 1 or 2)")

        if arm is None:
            row_issues.append(f"rows[{idx}] invalid arm {raw_arm!r}")

        if not isinstance(raw_valid, bool):
            row_issues.append(f"rows[{idx}] invalid 'valid' flag {raw_valid!r} (expected bool)")
        elif not raw_valid:
            reason = row.get("failure_reason")
            suffix = f": {reason}" if reason else ""
            row_issues.append(f"rows[{idx}] (pair={pair_key}, period={period}, arm={arm_bucket}) marked valid=False{suffix}")

        elapsed_iv, elapsed_err = _parse_interval(row.get("elapsed"), f"rows[{idx}].elapsed")
        blocked_iv, blocked_err = _parse_interval(row.get("blocked"), f"rows[{idx}].blocked")
        if elapsed_err is not None:
            row_issues.append(elapsed_err)
        if blocked_err is not None:
            row_issues.append(blocked_err)

        row_ok = (len(row_issues) == 0)
        if row_ok:
            valid_by_arm[arm_bucket] += 1
        else:
            failures_by_arm[arm_bucket] += 1
            completeness_issues.extend(row_issues)

        if arm in ("ON", "OFF"):
            if elapsed_iv is not None:
                arm_known_all[arm]["elapsed"].append(elapsed_iv)
                if row_ok:
                    arm_known_valid[arm]["elapsed"].append(elapsed_iv)
            if blocked_iv is not None:
                arm_known_all[arm]["blocked"].append(blocked_iv)
                if row_ok:
                    arm_known_valid[arm]["blocked"].append(blocked_iv)

        entry = {
            "row_index": idx,
            "id": row.get("id"),
            "pair": pair_key,
            "period": period,
            "arm": arm,
            "valid_flag": raw_valid,
            "row_valid": row_ok,
            "issues": row_issues,
            "elapsed": elapsed_iv,
            "blocked": blocked_iv,
            "failure_reason": row.get("failure_reason"),
        }
        parsed_rows.append(entry)

        if pair_key is not None and period in (1, 2):
            slot = (pair_key, period)
            if slot in by_pair_period:
                completeness_issues.append(f"Duplicate slot for pair={pair_key}, period={period}")
            else:
                by_pair_period[slot] = entry

    if len(rows) != expected_rows:
        completeness_issues.append(
            f"Expected {expected_rows} rows ({expected_pairs} pairs x 2 periods), got {len(rows)}"
        )

    ordered_pairs = _sort_pair_keys(list(pair_keys_seen))
    if len(ordered_pairs) != expected_pairs:
        completeness_issues.append(
            f"Expected {expected_pairs} distinct pairs, got {len(ordered_pairs)}"
        )

    pair_records: List[Dict[str, Any]] = []
    valid_complete_pairs: List[Dict[str, Any]] = []
    missing_slots: List[Dict[str, Any]] = []

    for pair_key in ordered_pairs:
        r1 = by_pair_period.get((pair_key, 1))
        r2 = by_pair_period.get((pair_key, 2))
        pair_issues: List[str] = []

        if r1 is None:
            missing_slots.append({"pair": pair_key, "period": 1})
            pair_issues.append(f"pair={pair_key} missing period 1")
        if r2 is None:
            missing_slots.append({"pair": pair_key, "period": 2})
            pair_issues.append(f"pair={pair_key} missing period 2")

        s_i: Optional[int] = None
        order_label: Optional[str] = None
        if r1 is not None and r2 is not None:
            a1, a2 = r1["arm"], r2["arm"]
            if {a1, a2} == {"ON", "OFF"}:
                s_i = 1 if a2 == "ON" else -1
                order_label = "OFF_first" if s_i == 1 else "ON_first"
            else:
                pair_issues.append(
                    f"pair={pair_key} mismatched arms: period1={a1!r}, period2={a2!r}"
                )

        if r1 is not None and not r1["row_valid"]:
            pair_issues.append(f"pair={pair_key} period 1 invalid")
        if r2 is not None and not r2["row_valid"]:
            pair_issues.append(f"pair={pair_key} period 2 invalid")

        completeness_issues.extend(pair_issues)

        ep_summary: Dict[str, Any] = {}
        ep_internal: Dict[str, Any] = {}
        for ep in ("blocked", "elapsed"):
            iv1 = r1[ep] if r1 is not None else None
            iv2 = r2[ep] if r2 is not None else None
            chrono_diff = None
            signed_contrast = None
            if iv1 is not None and iv2 is not None:
                a_i = iv2[0] - iv1[1]
                b_i = iv2[1] - iv1[0]
                chrono_diff = (a_i, b_i)
                if s_i == 1:
                    signed_contrast = (a_i, b_i)
                elif s_i == -1:
                    signed_contrast = (-b_i, -a_i)
            ep_summary[ep] = {
                "period1_bounds_ms": _serialize_interval(iv1),
                "period2_bounds_ms": _serialize_interval(iv2),
                "chronological_diff_bounds_ms": _serialize_interval(chrono_diff),
                "signed_contrast_bounds_ms": _serialize_interval(signed_contrast),
            }
            if chrono_diff is not None and signed_contrast is not None:
                ep_internal[ep] = {
                    "period1": iv1,
                    "period2": iv2,
                    "chrono_diff": chrono_diff,
                    "signed_contrast": signed_contrast,
                }

        pair_valid = len(pair_issues) == 0 and s_i is not None
        rec = {
            "pair": pair_key,
            "s_i": s_i,
            "order": order_label,
            "pair_valid": pair_valid,
            "issues": pair_issues,
            "endpoints": ep_summary,
        }
        pair_records.append(rec)

        if pair_valid:
            valid_complete_pairs.append(
                {
                    "pair": pair_key,
                    "s_i": s_i,
                    "endpoints": ep_internal,
                }
            )

    # Check balanced realized schedule across all expected_pairs
    realized_schedule: Optional[List[int]] = None
    schedule_balanced = False
    if len(valid_complete_pairs) == expected_pairs and len(completeness_issues) == 0:
        realized_schedule = [cp["s_i"] for cp in valid_complete_pairs]
        if sum(realized_schedule) == 0:
            schedule_balanced = True
        else:
            on_first_n = sum(1 for s in realized_schedule if s == -1)
            off_first_n = sum(1 for s in realized_schedule if s == 1)
            completeness_issues.append(
                f"Realized schedule is unbalanced: ON_first={on_first_n}, OFF_first={off_first_n} (expected {expected_pairs // 2} each)"
            )

    confirmatory_complete = (
        len(completeness_issues) == 0
        and len(valid_complete_pairs) == expected_pairs
        and schedule_balanced
        and realized_schedule is not None
    )

    endpoint_tests: Dict[str, Any] = {}
    if confirmatory_complete:
        assert realized_schedule is not None
        for ep in ("blocked", "elapsed"):
            p_ivs = [
                (cp["endpoints"][ep]["period1"], cp["endpoints"][ep]["period2"])
                for cp in valid_complete_pairs
            ]
            endpoint_tests[ep] = evaluate_single_endpoint(
                realized_schedule,
                p_ivs,
                alpha=alpha_q,
                min_effect_ms=min_eff_q,
            )

        b_pos = endpoint_tests["blocked"]["positive_effect"]
        e_pos = endpoint_tests["elapsed"]["positive_effect"]
        if b_pos and e_pos:
            joint_outcome = "blocking_and_elapsed_rise"
        elif e_pos and not b_pos:
            joint_outcome = "only_elapsed_rises"
        elif b_pos and not e_pos:
            joint_outcome = "only_blocking_rises"
        else:
            joint_outcome = "neither_clears_rule"
    else:
        joint_outcome = "incomplete_confirmatory"
        for ep in ("blocked", "elapsed"):
            endpoint_tests[ep] = {
                "n_pairs": expected_pairs,
                "omega_size": len(generate_balanced_schedules(expected_pairs)),
                "confirmatory_complete": False,
                "positive_effect": False,
                "call": "incomplete",
                "reason": "Confirmatory test withheld due to incomplete or invalid assignment(s)",
            }

    # Familywise error bound note (union bound for 2 planned endpoints)
    fwer_upper = min(Fraction(1, 1), 2 * alpha_q)

    # Order-split, early/late, and period-drift diagnostics on all valid complete pairs
    diagnostics_by_endpoint = {
        ep: _compute_order_and_drift_diagnostics(valid_complete_pairs, ep)
        for ep in ("blocked", "elapsed")
    }

    # Deduplicate completeness issues preserving order
    unique_issues = list(dict.fromkeys(completeness_issues))

    visibility_note = (
        "Causal inference uses only stack-independent scheduler/clock bounds "
        "(blocked, elapsed). Per Proposition 4 (V = A*z*H), zero observed matching "
        "stacks in OFF (z=0) never establishes absence of a wait mechanism."
    )

    return {
        "confirmatory_complete": confirmatory_complete,
        "joint_outcome": joint_outcome,
        "expected_pairs": expected_pairs,
        "expected_rows": expected_rows,
        "observed_rows": len(rows),
        "valid_complete_pairs_count": len(valid_complete_pairs),
        "schedule_balanced": schedule_balanced,
        "realized_schedule": realized_schedule,
        "familywise_error_bound": {
            "per_endpoint_alpha_exact": format_fraction_exact(alpha_q),
            "union_bound_fwer_exact": format_fraction_exact(fwer_upper),
            "min_effect_ms_exact": format_fraction_exact(min_eff_q),
        },
        "endpoints": endpoint_tests,
        "failures": {
            "total_invalid_rows": sum(failures_by_arm.values()),
            "failures_by_arm": failures_by_arm,
            "valid_by_arm": valid_by_arm,
            "missing_slots": missing_slots,
            "assignment_dependent_loss_gap": abs(failures_by_arm["ON"] - failures_by_arm["OFF"]),
            "completeness_issues": unique_issues,
        },
        "arm_distributions": {
            "all_known_rows": {
                arm: {
                    ep: _summarize_intervals(arm_known_all[arm][ep])
                    for ep in ("blocked", "elapsed")
                }
                for arm in ("ON", "OFF")
            },
            "valid_rows_only": {
                arm: {
                    ep: _summarize_intervals(arm_known_valid[arm][ep])
                    for ep in ("blocked", "elapsed")
                }
                for arm in ("ON", "OFF")
            },
        },
        "pairs": pair_records,
        "diagnostics": diagnostics_by_endpoint,
        "visibility_note": visibility_note,
        "metadata": metadata if metadata is not None else {},
    }
