"""Supplemental WP-0060 independent analytical replay driver (pre-score freeze).

Implements the predeclared local primary estimator (guaranteed pointwise core)
alongside the untouched pre-exposure global-offset sensitivity implementation
(phase_constructor.py) and exact 70-schedule randomization module (randomization.py).

Usage:
    python -I -B docs/research/WP-0060/gemini/replay.py <observations.json> [-o <out.json>]
    python -I -B docs/research/WP-0060/gemini/replay.py --self-test
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from gemini.phase_constructor import (
        DEFAULT_QUAL_MIN_SLEEP_BLOCKED_MS,
        compute_crc_reference,
        construct_phase_window,
        format_fraction_decimal,
        format_fraction_exact,
        serialize_ms,
        ticks_to_ms_fraction,
    )
    from gemini.randomization import (
        DEFAULT_ALPHA,
        DEFAULT_MIN_EFFECT_MS,
        DEFAULT_N_PAIRS,
        evaluate_multiple_endpoints,
    )
else:
    from .phase_constructor import (
        DEFAULT_QUAL_MIN_SLEEP_BLOCKED_MS,
        compute_crc_reference,
        construct_phase_window,
        format_fraction_decimal,
        format_fraction_exact,
        serialize_ms,
        ticks_to_ms_fraction,
    )
    from .randomization import (
        DEFAULT_ALPHA,
        DEFAULT_MIN_EFFECT_MS,
        DEFAULT_N_PAIRS,
        evaluate_multiple_endpoints,
    )

FOUR_PHASES: Tuple[str, ...] = ("compute1", "sleep1", "compute2", "sleep2")
POST_STATE_MAP: Dict[str, str] = {
    "in": "running",
    "wait": "blocked",
    "ready": "ready",
    "out_ready": "ready",
    "other": "unknown",
}


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def recompute_marker_map(
    worker_marks: Any,
    trace_marks: Any,
    supplied_lo: Any = None,
    supplied_hi: Any = None,
) -> Dict[str, Any]:
    """Recompute [map_lo, map_hi] from all four paired worker/trace marker brackets.

    Convention: worker_tick = trace_tick + offset, and worker_lo <= trace_tick + offset <= worker_hi,
    so per-marker bracket is [worker_lo - trace_tick, worker_hi - trace_tick] and the joint
    intersection is [max(lo_k), min(hi_k)].
    """
    issues: List[str] = []
    if not isinstance(worker_marks, list) or not isinstance(trace_marks, list):
        return {
            "ok": False,
            "matched_count": 0,
            "map_lo": None,
            "map_hi": None,
            "matches_supplied": False,
            "per_mark": [],
            "issues": ["missing worker_marks or trace_marks"],
        }

    w_by_idx: Dict[int, Tuple[int, int]] = {}
    for item in worker_marks:
        if not (isinstance(item, list) and len(item) == 3 and all(_is_int(x) for x in item)):
            issues.append(f"malformed worker_mark: {item!r}")
            continue
        idx, w_lo, w_hi = item
        if w_lo > w_hi:
            issues.append(f"worker_mark[{idx}] inverted: {w_lo} > {w_hi}")
            continue
        if idx in w_by_idx:
            issues.append(f"duplicate worker_mark idx {idx}")
            continue
        w_by_idx[idx] = (w_lo, w_hi)

    t_by_idx: Dict[int, int] = {}
    for item in trace_marks:
        if not (isinstance(item, list) and len(item) == 2 and all(_is_int(x) for x in item)):
            issues.append(f"malformed trace_mark: {item!r}")
            continue
        idx, t_q = item
        if idx in t_by_idx:
            issues.append(f"duplicate trace_mark idx {idx}")
            continue
        t_by_idx[idx] = t_q

    matched = sorted(set(w_by_idx.keys()) & set(t_by_idx.keys()))
    if len(matched) != 4:
        issues.append(f"expected 4 matched marker brackets, got {len(matched)} ({matched})")

    per_mark: List[Dict[str, int]] = []
    los: List[int] = []
    his: List[int] = []
    for idx in matched:
        w_lo, w_hi = w_by_idx[idx]
        t_q = t_by_idx[idx]
        lo_k = w_lo - t_q
        hi_k = w_hi - t_q
        los.append(lo_k)
        his.append(hi_k)
        per_mark.append({"idx": idx, "lo": lo_k, "hi": hi_k, "width": hi_k - lo_k})

    map_lo = max(los) if los else None
    map_hi = min(his) if his else None
    if map_lo is None or map_hi is None:
        issues.append("no usable marker brackets")
    elif map_lo > map_hi:
        issues.append(f"empty marker bracket intersection: [{map_lo}, {map_hi}]")

    matches_supplied = (
        map_lo is not None
        and map_hi is not None
        and _is_int(supplied_lo)
        and _is_int(supplied_hi)
        and map_lo == supplied_lo
        and map_hi == supplied_hi
    )
    if supplied_lo is not None and supplied_hi is not None and not matches_supplied:
        issues.append(
            f"recomputed map [{map_lo}, {map_hi}] != supplied [{supplied_lo}, {supplied_hi}]"
        )

    return {
        "ok": len(issues) == 0,
        "matched_count": len(matched),
        "map_lo": map_lo,
        "map_hi": map_hi,
        "width_ticks": (map_hi - map_lo) if (map_lo is not None and map_hi is not None) else None,
        "matches_supplied": matches_supplied,
        "per_mark": per_mark,
        "issues": issues,
    }


def build_pointwise_core_segments(
    events: Sequence[Sequence[Any]],
    map_lo: int,
    map_hi: int,
) -> Dict[str, Any]:
    """Build guaranteed pointwise-core worker segments per predeclared primary spec.

    Rules:
    - Collapse same-tick events sharing the same implied post-state; distinct states -> unknown.
    - State before first transition and after last transition is unknown.
    - wait alone establishes blocked only if next post-state is unambiguously ready
      (ready or out_ready); otherwise unknown.
    - in -> running; ready/out_ready -> ready; other/unrecognized -> unknown.
    - Union adjacent identical segment states before erosion.
    - Erode each non-unknown coalesced trace segment [a, b) to guaranteed worker core
      [a + map_hi, b + map_lo) (kept when a + map_hi < b + map_lo).
    """
    if map_lo > map_hi:
        raise ValueError(f"map_lo ({map_lo}) > map_hi ({map_hi})")

    by_tick: Dict[int, List[str]] = defaultdict(list)
    unqualified_count = 0
    for idx, item in enumerate(events):
        if not (isinstance(item, (list, tuple)) and len(item) == 2 and _is_int(item[0]) and isinstance(item[1], str)):
            raise ValueError(f"malformed event[{idx}]: {item!r}")
        tk, kd = item
        by_tick[tk].append(kd)
        if kd not in POST_STATE_MAP:
            unqualified_count += 1

    ticks = sorted(by_tick.keys())
    if len(ticks) < 2:
        return {
            "cores": [],
            "diagnostics": {
                "event_count": len(events),
                "unique_tick_count": len(ticks),
                "same_tick_conflicts": 0,
                "same_tick_collapses": 0,
                "missing_ready_waits": 0,
                "unqualified_events": unqualified_count,
                "coalesced_segments": 0,
                "eroded_nonempty_cores": 0,
            },
        }

    post_states: List[str] = []
    same_tick_conflicts = 0
    same_tick_collapses = 0
    for tk in ticks:
        raw_kinds = by_tick[tk]
        sset = {POST_STATE_MAP.get(k, "unknown") for k in raw_kinds}
        if len(sset) == 1:
            post_states.append(next(iter(sset)))
            if len(raw_kinds) > 1:
                same_tick_collapses += 1
        else:
            post_states.append("unknown")
            same_tick_conflicts += 1

    # Classify each interior half-open trace segment [ticks[r], ticks[r+1])
    # (before ticks[0] and after ticks[-1] remain unknown by omission from cores)
    raw_segs: List[Tuple[int, int, str]] = []
    missing_ready_waits = 0
    for r in range(len(ticks) - 1):
        a, b = ticks[r], ticks[r + 1]
        st = post_states[r]
        if st == "blocked":
            if post_states[r + 1] == "ready":
                seg_st = "blocked"
            else:
                seg_st = "unknown"
                missing_ready_waits += 1
        else:
            seg_st = st
        raw_segs.append((a, b, seg_st))

    # Union adjacent identical states BEFORE erosion
    coalesced: List[Tuple[int, int, str]] = []
    for a, b, st in raw_segs:
        if coalesced and coalesced[-1][2] == st and coalesced[-1][1] == a:
            coalesced[-1] = (coalesced[-1][0], b, st)
        else:
            coalesced.append((a, b, st))

    # Map each non-unknown [a, b) to guaranteed worker core [a + map_hi, b + map_lo)
    cores: List[Tuple[int, int, str]] = []
    for a, b, st in coalesced:
        if st == "unknown":
            continue
        c_lo = a + map_hi
        c_hi = b + map_lo
        if c_lo < c_hi:
            if cores and c_lo < cores[-1][1]:
                raise AssertionError("Eroded pointwise cores overlapped")
            cores.append((c_lo, c_hi, st))

    return {
        "cores": cores,
        "diagnostics": {
            "event_count": len(events),
            "unique_tick_count": len(ticks),
            "same_tick_conflicts": same_tick_conflicts,
            "same_tick_collapses": same_tick_collapses,
            "missing_ready_waits": missing_ready_waits,
            "unqualified_events": unqualified_count,
            "coalesced_segments": len(coalesced),
            "eroded_nonempty_cores": len(cores),
        },
    }


def clip_cores_to_windows(
    cores: Sequence[Tuple[int, int, str]],
    windows: Sequence[Tuple[int, int]],
    freq: int,
) -> Dict[str, Any]:
    """Clip disjoint guaranteed worker cores to half-open window(s) and return exact R,Q,B,U."""
    ordered_wins = sorted(windows)
    for i, (w_lo, w_hi) in enumerate(ordered_wins):
        if w_lo > w_hi:
            raise ValueError(f"Inverted window [{w_lo}, {w_hi})")
        if i > 0 and w_lo < ordered_wins[i - 1][1]:
            raise ValueError(f"Overlapping windows {ordered_wins[i - 1]} and {(w_lo, w_hi)}")

    elapsed = sum(w_hi - w_lo for w_lo, w_hi in ordered_wins)
    counts = {"running": 0, "ready": 0, "blocked": 0}

    # Linear two-pointer intersection over sorted disjoint cores and windows
    c_idx = 0
    n_cores = len(cores)
    for w_lo, w_hi in ordered_wins:
        if w_lo == w_hi:
            continue
        while c_idx < n_cores and cores[c_idx][1] <= w_lo:
            c_idx += 1
        j = c_idx
        while j < n_cores and cores[j][0] < w_hi:
            ov_lo = max(w_lo, cores[j][0])
            ov_hi = min(w_hi, cores[j][1])
            if ov_lo < ov_hi:
                counts[cores[j][2]] += ov_hi - ov_lo
            j += 1

    r_t = counts["running"]
    q_t = counts["ready"]
    b_t = counts["blocked"]
    u_t = elapsed - (r_t + q_t + b_t)
    if u_t < 0:
        raise AssertionError(f"Core sum exceeds elapsed: {counts} > {elapsed}")

    b_lo_ms = ticks_to_ms_fraction(b_t, freq)
    b_hi_ms = ticks_to_ms_fraction(b_t + u_t, freq)
    e_ms = ticks_to_ms_fraction(elapsed, freq)
    return {
        "ticks": {"E": elapsed, "R": r_t, "Q": q_t, "B": b_t, "U": u_t},
        "closure_ok": (r_t + q_t + b_t + u_t == elapsed),
        "blocked_ticks": [b_t, b_t + u_t],
        "elapsed_ms": serialize_ms(e_ms),
        "blocked_ms": [serialize_ms(b_lo_ms), serialize_ms(b_hi_ms)],
        "_exact": {"elapsed_ms": e_ms, "blocked_ms": (b_lo_ms, b_hi_ms)},
    }


def _strip_internal(phase_obj: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in phase_obj.items() if k != "_exact"}


def _compact_sensitivity(res: Dict[str, Any]) -> Dict[str, Any]:
    t = res["ticks"]
    freq = res["freq_hz"]
    b_lo, b_hi = res["blocked_interval_ticks"]
    bt_lo, bt_hi = res["blocked_tight_ticks"]
    return {
        "ticks": {
            "E": t["elapsed"],
            "R": t["running"],
            "Q": t["ready"],
            "B": t["blocked"],
            "U": t["unknown"],
        },
        "closure_ok": res["closure_ok"],
        "blocked_ticks": [b_lo, b_hi],
        "blocked_tight_ticks": [bt_lo, bt_hi],
        "elapsed_ms": serialize_ms(ticks_to_ms_fraction(t["elapsed"], freq)),
        "blocked_ms": [
            serialize_ms(ticks_to_ms_fraction(b_lo, freq)),
            serialize_ms(ticks_to_ms_fraction(b_hi, freq)),
        ],
        "_exact": {
            "elapsed_ms": ticks_to_ms_fraction(t["elapsed"], freq),
            "blocked_ms": (
                ticks_to_ms_fraction(b_lo, freq),
                ticks_to_ms_fraction(b_hi, freq),
            ),
        },
    }


def replay_row(
    row: Dict[str, Any],
    *,
    crc_ref: Dict[str, Any],
    is_qualification: bool = False,
) -> Dict[str, Any]:
    """Independently replay one source projection row under primary and sensitivity estimators."""
    row_id = row.get("id")
    arm = row.get("arm")
    pair = row.get("pair")
    period = row.get("period")
    freq = row.get("freq")
    issues: List[str] = []

    if row.get("valid") is False:
        issues.append(f"row marked valid=False ({row.get('failure_reason')!r})")
    if not _is_int(freq) or freq <= 0:
        issues.append(f"invalid freq: {freq!r}")

    # Loss checks (row.loss, row.event_loss, raw_headers)
    loss_val = row.get("loss")
    if loss_val not in (None, 0, False):
        issues.append(f"loss={loss_val!r}")
    if row.get("event_loss") not in (None, 0, False):
        issues.append(f"event_loss={row.get('event_loss')!r}")
    raw_headers = row.get("raw_headers")
    if isinstance(raw_headers, list):
        for hi, hdr in enumerate(raw_headers):
            if isinstance(hdr, dict):
                if hdr.get("lost", 0) != 0 or hdr.get("buffers_lost", 0) != 0:
                    issues.append(f"raw_headers[{hi}] reports loss: {hdr!r}")
                if _is_int(freq) and hdr.get("freq") not in (None, freq):
                    issues.append(f"raw_headers[{hi}].freq={hdr.get('freq')} != {freq}")

    # Recompute offset map from all four marker brackets
    map_info = recompute_marker_map(
        row.get("worker_marks"),
        row.get("trace_marks"),
        supplied_lo=row.get("map_lo"),
        supplied_hi=row.get("map_hi"),
    )
    if not map_info["ok"]:
        issues.extend(f"map: {m}" for m in map_info["issues"])

    # Parse four canonical phases + full [t0, t1)
    phase_map: Dict[str, Dict[str, Any]] = {}
    for ph in row.get("phases") or []:
        if isinstance(ph, dict) and isinstance(ph.get("name"), str):
            phase_map[ph["name"]] = ph

    missing_phases = [p for p in FOUR_PHASES if p not in phase_map]
    if missing_phases:
        issues.append(f"missing phases: {missing_phases}")

    phase_windows: Dict[str, Tuple[int, int]] = {}
    crc_checks: Dict[str, Any] = {"ok": True, "issues": []}
    for pname in FOUR_PHASES:
        if pname not in phase_map:
            continue
        ph = phase_map[pname]
        s, e = ph.get("start"), ph.get("end")
        if not (_is_int(s) and _is_int(e) and s <= e):
            issues.append(f"invalid phase bounds for {pname}: [{s!r}, {e!r})")
            continue
        phase_windows[pname] = (s, e)
        calls = ph.get("calls")
        csum = ph.get("sum")
        if pname in ("compute1", "compute2"):
            if calls != crc_ref["block_calls"]:
                crc_checks["issues"].append(f"{pname}.calls={calls!r} != {crc_ref['block_calls']}")
            if csum != crc_ref["block_sum"]:
                crc_checks["issues"].append(f"{pname}.sum={csum!r} != {crc_ref['block_sum']}")
        else:
            if calls not in (None, 0):
                crc_checks["issues"].append(f"{pname}.calls={calls!r} != 0")

    if len(phase_windows) == 4:
        c1, s1, c2, s2 = (phase_windows[k] for k in FOUR_PHASES)
        if not (c1[0] < c1[1] <= s1[0] < s1[1] <= c2[0] < c2[1] <= s2[0] < s2[1]):
            issues.append(f"phase order invalid: c1={c1}, s1={s1}, c2={c2}, s2={s2}")
        total_calls = (phase_map["compute1"].get("calls") or 0) + (phase_map["compute2"].get("calls") or 0)
        total_sum = ((phase_map["compute1"].get("sum") or 0) + (phase_map["compute2"].get("sum") or 0)) & 0xFFFFFFFF
        if total_calls != crc_ref["full_calls"]:
            crc_checks["issues"].append(f"total_calls={total_calls} != {crc_ref['full_calls']}")
        if total_sum != crc_ref["full_sum"]:
            crc_checks["issues"].append(f"total_sum={total_sum} != {crc_ref['full_sum']}")
        crc_checks["total_calls"] = total_calls
        crc_checks["total_sum"] = total_sum

    crc_checks["ok"] = len(crc_checks["issues"]) == 0
    if not crc_checks["ok"]:
        issues.extend(crc_checks["issues"])

    # Full window from [t0, t1) (or explicit 'full' phase if present)
    t0, t1 = row.get("t0"), row.get("t1")
    if "full" in phase_map and _is_int(phase_map["full"].get("start")) and _is_int(phase_map["full"].get("end")):
        full_win: Optional[Tuple[int, int]] = (phase_map["full"]["start"], phase_map["full"]["end"])
    elif _is_int(t0) and _is_int(t1) and t0 <= t1:
        full_win = (t0, t1)
    else:
        full_win = None
        issues.append(f"invalid full window t0={t0!r}, t1={t1!r}")

    if full_win is not None and "compute1" in phase_windows and "sleep2" in phase_windows:
        if full_win != (phase_windows["compute1"][0], phase_windows["sleep2"][1]):
            issues.append(
                f"full {full_win} != [compute1.start={phase_windows['compute1'][0]}, sleep2.end={phase_windows['sleep2'][1]}]"
            )

    # Attachment checks when supplied
    att_check: Dict[str, Any] = {"status": "not_supplied"}
    attachments = row.get("attachments")
    if isinstance(attachments, dict):
        att_issues: List[str] = []
        for ev_name, counts in attachments.items():
            if not isinstance(counts, dict):
                continue
            base_n = counts.get("base", 0)
            att_n = counts.get("attached", 0)
            if base_n <= 0:
                att_issues.append(f"{ev_name}.base={base_n} <= 0")
            if arm == "ON" and att_n <= 0:
                att_issues.append(f"ON {ev_name}.attached={att_n} <= 0")
            if arm == "OFF" and att_n != 0:
                att_issues.append(f"OFF {ev_name}.attached={att_n} != 0")
        att_check = {
            "status": "checked",
            "ok": len(att_issues) == 0,
            "attachments": attachments,
            "issues": att_issues,
        }
        if not att_check["ok"]:
            issues.extend(att_issues)

    # Known full elapsed time even if scheduler events/map failed
    known_elapsed_exact: Optional[Fraction] = None
    if full_win is not None and _is_int(freq) and freq > 0:
        known_elapsed_exact = ticks_to_ms_fraction(full_win[1] - full_win[0], freq)

    primary_phases: Dict[str, Any] = {}
    sens_phases: Dict[str, Any] = {}
    primary_compute: Optional[Dict[str, Any]] = None
    sens_compute: Optional[Dict[str, Any]] = None
    primary_diag: Optional[Dict[str, Any]] = None
    sens_diag: Optional[Dict[str, Any]] = None
    primary_blocked_exact: Optional[Tuple[Fraction, Fraction]] = None
    sens_blocked_exact: Optional[Tuple[Fraction, Fraction]] = None

    events = row.get("events")
    can_construct = (
        map_info["map_lo"] is not None
        and map_info["map_hi"] is not None
        and map_info["map_lo"] <= map_info["map_hi"]
        and _is_int(freq)
        and freq > 0
        and isinstance(events, list)
    )

    if can_construct:
        m_lo = map_info["map_lo"]
        m_hi = map_info["map_hi"]
        assert m_lo is not None and m_hi is not None
        core_model = build_pointwise_core_segments(events, m_lo, m_hi)
        cores = core_model["cores"]
        primary_diag = core_model["diagnostics"]

        named_wins: List[Tuple[str, Tuple[int, int]]] = [
            (k, phase_windows[k]) for k in FOUR_PHASES if k in phase_windows
        ]
        if full_win is not None:
            named_wins.append(("full", full_win))

        for pname, win in named_wins:
            p_res = clip_cores_to_windows(cores, [win], freq)
            primary_phases[pname] = _strip_internal(p_res)
            # Sensitivity: untouched frozen global-offset constructor (no t0/t1 clipping of pre-window events)
            s_raw = construct_phase_window(
                events=events,
                windows=[[win[0], win[1]]],
                freq=freq,
                map_lo=m_lo,
                map_hi=m_hi,
                t0=None,
                t1=None,
            )
            if sens_diag is None:
                sens_diag = s_raw["diagnostics"]
            sens_phases[pname] = _strip_internal(_compact_sensitivity(s_raw))

        if "compute1" in phase_windows and "compute2" in phase_windows:
            c_wins = [phase_windows["compute1"], phase_windows["compute2"]]
            p_comb = clip_cores_to_windows(cores, c_wins, freq)
            primary_blocked_exact = p_comb["_exact"]["blocked_ms"]
            primary_compute = _strip_internal(p_comb)
            # Verify primary additivity across disjoint compute1 and compute2
            for field in ("E", "R", "Q", "B", "U"):
                if (
                    primary_compute["ticks"][field]
                    != primary_phases["compute1"]["ticks"][field]
                    + primary_phases["compute2"]["ticks"][field]
                ):
                    raise AssertionError(f"Primary compute additivity failed on {field}")

            s_comb_raw = construct_phase_window(
                events=events,
                windows=[[c_wins[0][0], c_wins[0][1]], [c_wins[1][0], c_wins[1][1]]],
                freq=freq,
                map_lo=m_lo,
                map_hi=m_hi,
                t0=None,
                t1=None,
            )
            s_comb = _compact_sensitivity(s_comb_raw)
            sens_blocked_exact = s_comb["_exact"]["blocked_ms"]
            sens_compute = _strip_internal(s_comb)
    else:
        issues.append("cannot construct scheduler states (invalid map, freq, or events)")

    # Qualification-specific checks
    qual_checks: Optional[Dict[str, Any]] = None
    if is_qualification:
        q_issues: List[str] = []
        sleep_ok = {}
        compute_ok = {}
        for sname in ("sleep1", "sleep2"):
            if sname in primary_phases and _is_int(freq) and freq > 0:
                b_ms = ticks_to_ms_fraction(primary_phases[sname]["ticks"]["B"], freq)
                e_ms = ticks_to_ms_fraction(primary_phases[sname]["ticks"]["E"], freq)
                ok = b_ms >= DEFAULT_QUAL_MIN_SLEEP_BLOCKED_MS
                sleep_ok[sname] = {
                    "elapsed_ms": serialize_ms(e_ms),
                    "primary_blocked_ms": serialize_ms(b_ms),
                    "sensitivity_blocked_ms": serialize_ms(
                        ticks_to_ms_fraction(sens_phases[sname]["ticks"]["B"], freq)
                    ),
                    "ge_350ms": ok,
                }
                if not ok:
                    q_issues.append(
                        f"{sname} primary blocked {format_fraction_decimal(b_ms, 6)} ms < 350 ms"
                    )
            else:
                q_issues.append(f"missing {sname} for qualification")
        for cname in ("compute1", "compute2"):
            if cname in primary_phases:
                r_t = primary_phases[cname]["ticks"]["R"]
                ok = r_t > 0
                compute_ok[cname] = {"primary_R_ticks": r_t, "positive": ok}
                if not ok:
                    q_issues.append(f"{cname} primary R_ticks={r_t} <= 0")
            else:
                q_issues.append(f"missing {cname} for qualification")
        issues.extend(q_issues)
        qual_checks = {
            "qualified": len(issues) == 0,
            "sleep_checks": sleep_ok,
            "compute_checks": compute_ok,
            "issues": q_issues,
        }

    # Sensitivity vs primary tick delta on compute_combined and full
    delta_summary: Dict[str, Any] = {}
    if primary_compute is not None and sens_compute is not None:
        delta_summary["compute_combined_ticks_sens_minus_primary"] = {
            k: sens_compute["ticks"][k] - primary_compute["ticks"][k]
            for k in ("R", "Q", "B", "U")
        }
    if "full" in primary_phases and "full" in sens_phases:
        delta_summary["full_ticks_sens_minus_primary"] = {
            k: sens_phases["full"]["ticks"][k] - primary_phases["full"]["ticks"][k]
            for k in ("R", "Q", "B", "U")
        }

    row_valid = (
        len(issues) == 0
        and primary_compute is not None
        and known_elapsed_exact is not None
    )

    return {
        "id": row_id,
        "arm": arm,
        "pair": pair,
        "period": period,
        "pid": row.get("pid"),
        "tid": row.get("tid"),
        "freq_hz": freq,
        "valid": row_valid,
        "issues": issues,
        "map_check": map_info,
        "crc_check": crc_checks,
        "attachment_check": att_check,
        "primary_pointwise_core": {
            "phases": primary_phases,
            "compute_combined": primary_compute,
            "diagnostics": primary_diag,
        },
        "sensitivity_global_offset": {
            "phases": sens_phases,
            "compute_combined": sens_compute,
            "diagnostics": (
                {
                    "equal_time_conflicts": len(sens_diag["equal_time_conflicts"]),
                    "missing_ready_segments": len(sens_diag["missing_ready_segments"]),
                    "witnessed_missing_transitions": len(sens_diag["witnessed_missing_transitions"]),
                    "unqualified_events": len(sens_diag["unqualified_events"]),
                }
                if sens_diag is not None
                else None
            ),
        },
        "sensitivity_minus_primary": delta_summary,
        "qualification_checks": qual_checks,
        "_endpoints_exact": {
            "elapsed": (
                [known_elapsed_exact, known_elapsed_exact]
                if known_elapsed_exact is not None
                else None
            ),
            "blocked_primary": (
                [primary_blocked_exact[0], primary_blocked_exact[1]]
                if primary_blocked_exact is not None
                else None
            ),
            "blocked_sensitivity": (
                [sens_blocked_exact[0], sens_blocked_exact[1]]
                if sens_blocked_exact is not None
                else None
            ),
        },
    }


def _concise_inference(inf: Dict[str, Any]) -> Dict[str, Any]:
    """Build concise group inference summary preserving exact numerators, bounds, and failures."""
    ep_out: Dict[str, Any] = {}
    for ep in ("blocked", "elapsed"):
        raw_ep = inf["endpoints"][ep]
        if inf["confirmatory_complete"]:
            ep_out[ep] = {
                "complete": True,
                "call": raw_ep["call"],
                "positive_effect": raw_ep["positive_effect"],
                "tau_low_ms": raw_ep["tau_low_ms"],
                "tau_high_ms": raw_ep["tau_high_ms"],
                "p_upper_num": raw_ep["p_upper"]["numerator"],
                "p_upper_den": raw_ep["p_upper"]["denominator"],
                "p_upper_exact": raw_ep["p_upper"]["exact"],
                "p_lower_num": raw_ep["p_lower"]["numerator"],
                "p_lower_den": raw_ep["p_lower"]["denominator"],
                "p_lower_exact": raw_ep["p_lower"]["exact"],
                "p_upper_ties": raw_ep["p_upper"]["tie_count"],
                "criteria": raw_ep["criteria"],
            }
        else:
            ep_out[ep] = {
                "complete": False,
                "call": "incomplete",
                "positive_effect": False,
                "p_upper_num": None,
                "p_upper_den": raw_ep["omega_size"],
                "reason": raw_ep.get("reason"),
            }
    return {
        "confirmatory_complete": inf["confirmatory_complete"],
        "joint_outcome": inf["joint_outcome"],
        "expected_pairs": inf["expected_pairs"],
        "valid_complete_pairs_count": inf["valid_complete_pairs_count"],
        "schedule_balanced": inf["schedule_balanced"],
        "realized_schedule": inf["realized_schedule"],
        "familywise_error_bound": inf["familywise_error_bound"],
        "endpoints": ep_out,
        "failures": inf["failures"],
        "arm_distributions": inf["arm_distributions"],
        "pairs": inf["pairs"],
        "diagnostics": inf["diagnostics"],
    }


def _split_input_groups(payload: Any) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Separate qualification and scored rows from list or dict payload without mixing."""
    if isinstance(payload, dict):
        if "qualification" in payload or "scored" in payload:
            q_rows = list(payload.get("qualification") or [])
            s_rows = list(payload.get("scored") or [])
            return q_rows, s_rows
        raw_list = payload.get("observations") or payload.get("rows")
        if not isinstance(raw_list, list):
            raise ValueError("Unsupported dict payload: expected qualification/scored or rows/observations")
    elif isinstance(payload, list):
        raw_list = payload
    else:
        raise ValueError(f"Expected JSON list or object, got {type(payload).__name__}")

    q_rows: List[Dict[str, Any]] = []
    s_rows: List[Dict[str, Any]] = []
    for row in raw_list:
        if not isinstance(row, dict):
            raise ValueError(f"Row must be object, got {type(row).__name__}")
        stage = str(row.get("stage") or row.get("group") or row.get("kind") or "").lower()
        has_pair = row.get("pair") is not None or row.get("period") is not None
        if stage in ("qual", "qualification") or (not has_pair and stage != "scored"):
            q_rows.append(row)
        else:
            s_rows.append(row)
    return q_rows, s_rows


def replay_observations(
    payload: Any,
    *,
    expected_pairs: int = DEFAULT_N_PAIRS,
    alpha: Fraction = DEFAULT_ALPHA,
    min_effect_ms: Fraction = DEFAULT_MIN_EFFECT_MS,
) -> Dict[str, Any]:
    """Run full primary (pointwise core) and sensitivity (global offset) replay."""
    crc_ref = compute_crc_reference()
    qual_in, scored_in = _split_input_groups(payload)

    qual_replayed = [
        replay_row(r, crc_ref=crc_ref, is_qualification=True) for r in qual_in
    ]
    scored_replayed = [
        replay_row(r, crc_ref=crc_ref, is_qualification=False) for r in scored_in
    ]

    qual_ids = {str(r["id"]) for r in qual_replayed}
    scored_ids = {str(r["id"]) for r in scored_replayed}
    id_overlap = sorted(qual_ids & scored_ids)

    # Qualification group summary
    qual_group: Optional[Dict[str, Any]] = None
    if qual_replayed:
        arms_seen: Dict[str, List[str]] = {"ON": [], "OFF": []}
        for r in qual_replayed:
            if r["arm"] in arms_seen:
                arms_seen[r["arm"]].append(str(r["id"]))
        q_issues: List[str] = []
        if len(arms_seen["ON"]) != 1:
            q_issues.append(f"expected 1 ON qualification run, got {len(arms_seen['ON'])}")
        if len(arms_seen["OFF"]) != 1:
            q_issues.append(f"expected 1 OFF qualification run, got {len(arms_seen['OFF'])}")
        for r in qual_replayed:
            if not r["valid"]:
                q_issues.append(f"qualification run {r['id']!r} failed: {r['issues']}")
        qual_group = {
            "qualified": len(q_issues) == 0 and len(qual_replayed) == 2,
            "run_count": len(qual_replayed),
            "arms_seen": arms_seen,
            "issues": q_issues,
            "rows": [{k: v for k, v in r.items() if k != "_endpoints_exact"} for r in qual_replayed],
        }

    # Scored group summary (primary pointwise core + sensitivity global offset)
    scored_group: Optional[Dict[str, Any]] = None
    if scored_replayed:
        primary_pair_rows: List[Dict[str, Any]] = []
        sens_pair_rows: List[Dict[str, Any]] = []
        for r in scored_replayed:
            ep = r["_endpoints_exact"]
            base_entry = {
                "id": r["id"],
                "pair": r["pair"],
                "period": r["period"],
                "arm": r["arm"],
                "valid": r["valid"] and (str(r["id"]) not in id_overlap),
                "failure_reason": "; ".join(r["issues"]) if r["issues"] else None,
                "elapsed": ep["elapsed"],
            }
            primary_pair_rows.append({**base_entry, "blocked": ep["blocked_primary"]})
            sens_pair_rows.append({**base_entry, "blocked": ep["blocked_sensitivity"]})

        inf_primary = evaluate_multiple_endpoints(
            primary_pair_rows,
            expected_pairs=expected_pairs,
            alpha=alpha,
            min_effect_ms=min_effect_ms,
        )
        inf_sens = evaluate_multiple_endpoints(
            sens_pair_rows,
            expected_pairs=expected_pairs,
            alpha=alpha,
            min_effect_ms=min_effect_ms,
        )
        if id_overlap:
            for inf in (inf_primary, inf_sens):
                inf["confirmatory_complete"] = False
                inf["joint_outcome"] = "incomplete_confirmatory"
                inf["failures"]["completeness_issues"].append(
                    f"qualification IDs leaked into scored: {id_overlap}"
                )

        c_primary = _concise_inference(inf_primary)
        c_sens = _concise_inference(inf_sens)
        scored_group = {
            "run_count": len(scored_replayed),
            "qualification_id_overlap": id_overlap,
            "primary_pointwise_core": c_primary,
            "sensitivity_global_offset": c_sens,
            "estimator_agreement": {
                "same_joint_outcome": c_primary["joint_outcome"] == c_sens["joint_outcome"],
                "same_blocked_p_upper_num": (
                    c_primary["endpoints"]["blocked"]["p_upper_num"]
                    == c_sens["endpoints"]["blocked"]["p_upper_num"]
                ),
                "same_elapsed_p_upper_num": (
                    c_primary["endpoints"]["elapsed"]["p_upper_num"]
                    == c_sens["endpoints"]["elapsed"]["p_upper_num"]
                ),
            },
            "rows": [{k: v for k, v in r.items() if k != "_endpoints_exact"} for r in scored_replayed],
        }

    return {
        "schema": "wp-0060-gemini-replay/v1",
        "primary_estimator": "pointwise_core_[a+map_hi,b+map_lo)",
        "sensitivity_estimator": "frozen_global_offset_sweep",
        "crc_reference": crc_ref,
        "qualification_and_scored_distinct": len(id_overlap) == 0,
        "qualification": qual_group,
        "scored": scored_group,
    }


def _run_self_test() -> Dict[str, Any]:
    """Deterministic unit checks for pointwise core rules, marker recomputation, and replay."""
    # 1. Marker bracket recomputation (intersection of 4 brackets)
    wm = [[0, 100, 110], [1, 200, 212], [2, 300, 315], [3, 405, 409]]
    tm = [[0, 105], [1, 206], [2, 308], [3, 407]]
    # per-mark: [-5,5], [-6,6], [-8,7], [-2,2] -> intersection [-2, 2]
    m = recompute_marker_map(wm, tm, supplied_lo=-2, supplied_hi=2)
    assert m["ok"] is True and m["map_lo"] == -2 and m["map_hi"] == 2

    # 2. Pointwise core erosion + union-before-erosion + before-first/after-last unknown
    # Trace: [0,3) running, [3,7) blocked, [7,9) ready, [9,12) running; map=[-1, 1] (erodes 1 on each end)
    # Eroded cores: [1,2) R (len 1), [4,6) B (len 2), [8,8) Q (empty!), [10,11) R (len 1); after 12 unknown!
    cm = build_pointwise_core_segments(
        [[0, "in"], [3, "wait"], [7, "ready"], [9, "in"], [12, "other"]],
        map_lo=-1,
        map_hi=1,
    )
    res = clip_cores_to_windows(cm["cores"], [(0, 12)], freq=1000)
    assert res["ticks"] == {"E": 12, "R": 2, "Q": 0, "B": 2, "U": 8}

    # Union adjacent identical post-state BEFORE erosion:
    # [0,5) ready (out_ready) + [5,10) ready (ready) -> union [0,10) -> eroded [1,9) len 8 (not 3+3=6!)
    cm_u = build_pointwise_core_segments(
        [[0, "out_ready"], [5, "ready"], [10, "in"]],
        map_lo=-1,
        map_hi=1,
    )
    res_u = clip_cores_to_windows(cm_u["cores"], [(0, 10)], freq=1000)
    assert res_u["ticks"] == {"E": 10, "R": 0, "Q": 8, "B": 0, "U": 2}

    # State after last transition is unknown (even if last transition is 'in')
    cm_tail = build_pointwise_core_segments([[0, "in"], [4, "wait"], [6, "ready"], [8, "in"]], 0, 0)
    res_tail = clip_cores_to_windows(cm_tail["cores"], [(0, 10)], freq=1000)
    assert res_tail["ticks"] == {"E": 10, "R": 4, "Q": 2, "B": 2, "U": 2}

    # Same-tick collapse ({ready, out_ready} -> ready) vs distinct-state conflict ({ready, in} -> unknown)
    cm_col = build_pointwise_core_segments(
        [[0, "in"], [3, "wait"], [7, "ready"], [7, "out_ready"], [9, "in"], [10, "other"]],
        0,
        0,
    )
    assert clip_cores_to_windows(cm_col["cores"], [(0, 10)], 1000)["ticks"] == {
        "E": 10, "R": 4, "Q": 2, "B": 4, "U": 0
    }
    cm_conf = build_pointwise_core_segments(
        [[0, "in"], [3, "wait"], [7, "ready"], [7, "in"], [9, "in"], [10, "other"]],
        0,
        0,
    )
    assert clip_cores_to_windows(cm_conf["cores"], [(0, 10)], 1000)["ticks"] == {
        "E": 10, "R": 4, "Q": 0, "B": 0, "U": 6
    }

    # wait -> out_ready IS unambiguous ready in primary, whereas wait -> in is unknown
    cm_wor = build_pointwise_core_segments(
        [[0, "in"], [3, "wait"], [7, "out_ready"], [9, "in"], [10, "other"]],
        0,
        0,
    )
    assert clip_cores_to_windows(cm_wor["cores"], [(0, 10)], 1000)["ticks"] == {
        "E": 10, "R": 4, "Q": 2, "B": 4, "U": 0
    }
    cm_win = build_pointwise_core_segments(
        [[0, "in"], [3, "wait"], [9, "in"], [10, "other"]],
        0,
        0,
    )
    assert clip_cores_to_windows(cm_win["cores"], [(0, 10)], 1000)["ticks"] == {
        "E": 10, "R": 4, "Q": 0, "B": 0, "U": 6
    }

    # 3. Synthetic 8-pair complete replay + incomplete replay (explicit incomplete endpoint)
    crc = compute_crc_reference()
    sched = [1, -1, 1, -1, 1, -1, 1, -1]
    rows: List[Dict[str, Any]] = []
    for idx, si in enumerate(sched):
        pair_n = idx + 1
        for period, arm in ((1, "OFF" if si == 1 else "ON"), (2, "ON" if si == 1 else "OFF")):
            extra = 30 if arm == "ON" else 0  # 3 ms in 10 kHz ticks (10 ticks/ms) -> 6 ms total across 2 compute phases
            c1s, c1e = 1000, 2000 + extra
            s1s, s1e = c1e, c1e + 4000
            c2s, c2e = s1e, s1e + 1000 + extra
            s2s, s2e = c2e, c2e + 4000
            evs = [[900, "in"]]
            if extra:
                evs += [[1200, "wait"], [1200 + extra, "ready"], [1205 + extra, "in"]]
            evs += [[s1s + 10, "wait"], [s1e - 10, "ready"], [s1e - 5, "in"]]
            if extra:
                evs += [[c2s + 200, "wait"], [c2s + 200 + extra, "ready"], [c2s + 205 + extra, "in"]]
            evs += [[s2s + 10, "wait"], [s2e - 10, "ready"], [s2e - 5, "in"], [s2e + 50, "other"]]
            rows.append(
                {
                    "id": f"p{pair_n}-{period}-{arm.lower()}",
                    "pair": pair_n,
                    "period": period,
                    "arm": arm,
                    "freq": 10_000,
                    "t0": c1s,
                    "t1": s2e,
                    "map_lo": -1,
                    "map_hi": 1,
                    "worker_marks": [[0, 950, 952], [1, 960, 962], [2, s2e + 10, s2e + 12], [3, s2e + 20, s2e + 22]],
                    "trace_marks": [[0, 951], [1, 961], [2, s2e + 11], [3, s2e + 21]],
                    "loss": 0,
                    "events": evs,
                    "phases": [
                        {"name": "compute1", "start": c1s, "end": c1e, "calls": 256, "sum": crc["block_sum"]},
                        {"name": "sleep1", "start": s1s, "end": s1e, "calls": 0, "sum": 0},
                        {"name": "compute2", "start": c2s, "end": c2e, "calls": 256, "sum": crc["block_sum"]},
                        {"name": "sleep2", "start": s2s, "end": s2e, "calls": 0, "sum": 0},
                    ],
                }
            )

    rep_ok = replay_observations(rows)
    sc = rep_ok["scored"]
    assert sc is not None
    assert sc["primary_pointwise_core"]["joint_outcome"] == "blocking_and_elapsed_rise"
    assert sc["primary_pointwise_core"]["endpoints"]["blocked"]["p_upper_num"] == 1
    assert sc["primary_pointwise_core"]["endpoints"]["elapsed"]["p_upper_num"] == 1
    assert sc["sensitivity_global_offset"]["joint_outcome"] == "blocking_and_elapsed_rise"
    assert sc["estimator_agreement"]["same_joint_outcome"] is True

    # Mark 1 row lost -> incomplete endpoint must be explicit
    rows_inc = [dict(r) for r in rows]
    rows_inc[0] = dict(rows_inc[0], loss=1)
    rep_inc = replay_observations(rows_inc)
    assert rep_inc["scored"]["primary_pointwise_core"]["confirmatory_complete"] is False
    assert rep_inc["scored"]["primary_pointwise_core"]["joint_outcome"] == "incomplete_confirmatory"
    assert rep_inc["scored"]["primary_pointwise_core"]["endpoints"]["blocked"]["complete"] is False
    assert rep_inc["scored"]["primary_pointwise_core"]["endpoints"]["blocked"]["call"] == "incomplete"

    return {"suite": "wp-0060-gemini-replay-self-test/v1", "status": "PASS", "checks": 8}


def _json_default(obj: Any) -> Any:
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="wp0060-replay",
        description="WP-0060 independent primary (pointwise core) and sensitivity replay driver.",
    )
    parser.add_argument("input_json", nargs="?", help="Path to observations.json or qual-only.json.")
    parser.add_argument("-o", "--output", help="Optional output JSON path (stdout if omitted).")
    parser.add_argument("--self-test", action="store_true", help="Run built-in deterministic self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        out = _run_self_test()
    elif args.input_json:
        payload = json.loads(Path(args.input_json).read_text(encoding="utf-8"), parse_float=Fraction)
        out = replay_observations(payload)
    else:
        parser.error("Specify input_json or --self-test")
        return 2

    text = json.dumps(out, indent=2, sort_keys=True, default=_json_default) + "\n"
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
