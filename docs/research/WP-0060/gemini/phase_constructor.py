"""Stdlib CPU scheduler phase constructor with exact QPC tick and offset-bracket math.

Implements Method I-II (Equations 2-3 and Proposition 1) of the WP-0060 handoff
and the supplied raw-transition schema using exact integer ticks and rational ms.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
import zlib

STATES: Tuple[str, ...] = ("running", "ready", "blocked", "unknown")
VALID_KINDS = frozenset({"in", "wait", "ready", "other", "out_ready"})
KIND_TO_STATE: Dict[str, str] = {
    "in": "running",
    "wait": "blocked",
    "ready": "ready",
    "out_ready": "ready",
    "other": "unknown",
}
OUTGOING_FROM_RUNNING = frozenset({"wait", "out_ready", "other"})
VALID_NEXT_FROM_READY = frozenset({"in", "ready"})

CANONICAL_PHASES: Tuple[str, ...] = (
    "compute1",
    "sleep1",
    "compute2",
    "sleep2",
    "full",
)

CRC_BLOCK_CALLS: int = 256
CRC_FULL_CALLS: int = 2 * CRC_BLOCK_CALLS
CRC_BUFFER_BYTES: int = 1 << 22  # 4 MiB = 2^22 bytes
CRC_FILL_BYTE: int = 0x46
CRC_SEED: int = 0
DEFAULT_QUAL_MIN_SLEEP_BLOCKED_MS: Fraction = Fraction(350, 1)
DEFAULT_LONG_WAIT_MS: Fraction = Fraction(10, 1)


def _require_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an exact integer, got {type(value).__name__}: {value!r}")
    return value


def ticks_to_ms_fraction(ticks: int, freq: int) -> Fraction:
    """Convert integer QPC ticks to exact rational milliseconds: E = 1000 * ticks / freq."""
    _require_int(ticks, "ticks")
    _require_int(freq, "freq")
    if freq <= 0:
        raise ValueError(f"freq must be positive, got {freq}")
    return Fraction(ticks * 1000, freq)


def format_fraction_exact(value: Fraction) -> str:
    """Format a Fraction as an exact reduced rational string 'num/den'."""
    return f"{value.numerator}/{value.denominator}"


def format_fraction_decimal(value: Fraction, places: int = 9) -> str:
    """Format a Fraction to fixed decimal places with half-to-even rounding for display."""
    scale = 10**places
    scaled = value * scale
    # Exact round-half-to-even using Fraction.__round__
    rounded = round(scaled)
    sign = "-" if rounded < 0 else ""
    mag = abs(rounded)
    whole, frac = divmod(mag, scale)
    return f"{sign}{whole}.{frac:0{places}d}"


def serialize_ms(value: Fraction) -> Dict[str, Any]:
    """Return exact rational string and readable decimal/float forms for ms output."""
    return {
        "exact": format_fraction_exact(value),
        "decimal": format_fraction_decimal(value, places=6),
        "approx": float(value),
    }


@lru_cache(maxsize=16)
def compute_crc_reference(
    block_calls: int = CRC_BLOCK_CALLS,
    buffer_bytes: int = CRC_BUFFER_BYTES,
    fill_byte: int = CRC_FILL_BYTE,
    seed: int = CRC_SEED,
) -> Dict[str, Any]:
    """Compute independent IEEE CRC-32 reference values for the fixed work contract."""
    _require_int(block_calls, "block_calls")
    _require_int(buffer_bytes, "buffer_bytes")
    _require_int(fill_byte, "fill_byte")
    _require_int(seed, "seed")
    if block_calls < 0 or buffer_bytes < 0 or not (0 <= fill_byte <= 0xFF):
        raise ValueError("Invalid CRC reference parameters")
    buf = bytes([fill_byte]) * buffer_bytes
    single_crc = zlib.crc32(buf, seed) & 0xFFFFFFFF
    block_sum = (block_calls * single_crc) & 0xFFFFFFFF
    full_calls = 2 * block_calls
    full_sum = (full_calls * single_crc) & 0xFFFFFFFF
    return {
        "buffer_bytes": buffer_bytes,
        "fill_byte": fill_byte,
        "seed": seed,
        "single_crc": single_crc,
        "single_crc_hex": f"0x{single_crc:08x}",
        "block_calls": block_calls,
        "block_sum": block_sum,
        "block_sum_hex": f"0x{block_sum:08x}",
        "full_calls": full_calls,
        "full_sum": full_sum,
        "full_sum_hex": f"0x{full_sum:08x}",
    }


def normalize_windows(
    windows: Sequence[Sequence[int]],
) -> Tuple[List[Tuple[int, int]], bool, int]:
    """Validate and merge half-open integer windows [lo, hi) into sorted disjoint spans."""
    parsed: List[Tuple[int, int]] = []
    for idx, win in enumerate(windows):
        if len(win) != 2:
            raise ValueError(f"window[{idx}] must have length 2, got {win!r}")
        lo = _require_int(win[0], f"window[{idx}][0]")
        hi = _require_int(win[1], f"window[{idx}][1]")
        if lo > hi:
            raise ValueError(f"window[{idx}] has start > end: [{lo}, {hi})")
        parsed.append((lo, hi))

    if not parsed:
        return [], False, 0

    parsed.sort()
    overlapped = False
    merged: List[Tuple[int, int]] = []
    for lo, hi in parsed:
        if lo == hi:
            continue
        if not merged:
            merged.append((lo, hi))
        else:
            prev_lo, prev_hi = merged[-1]
            if lo < prev_hi:
                overlapped = True
                merged[-1] = (prev_lo, max(prev_hi, hi))
            elif lo == prev_hi:
                merged[-1] = (prev_lo, hi)
            else:
                merged.append((lo, hi))

    total_ticks = sum(hi - lo for lo, hi in merged)
    return merged, overlapped, total_ticks


def clip_windows_to_lifetime(
    windows: Sequence[Tuple[int, int]],
    t0: Optional[int],
    t1: Optional[int],
) -> Tuple[List[Tuple[int, int]], int]:
    """Intersect disjoint windows with half-open lifetime [t0, t1) and return uncovered ticks."""
    if t0 is not None:
        _require_int(t0, "t0")
    if t1 is not None:
        _require_int(t1, "t1")
    if t0 is not None and t1 is not None and t0 > t1:
        raise ValueError(f"Invalid lifetime: t0 ({t0}) > t1 ({t1})")

    clipped: List[Tuple[int, int]] = []
    total_before = 0
    total_after = 0
    for lo, hi in windows:
        total_before += hi - lo
        c_lo = lo if t0 is None else max(lo, t0)
        c_hi = hi if t1 is None else min(hi, t1)
        if c_lo < c_hi:
            clipped.append((c_lo, c_hi))
            total_after += c_hi - c_lo
    return clipped, total_before - total_after


def parse_raw_events(events: Sequence[Sequence[Any]]) -> List[Tuple[int, str]]:
    """Validate raw [tick, kind] event pairs without depending on input order."""
    parsed: List[Tuple[int, str]] = []
    for idx, item in enumerate(events):
        if len(item) != 2:
            raise ValueError(f"events[{idx}] must be [tick, kind], got {item!r}")
        tick = _require_int(item[0], f"events[{idx}][0]")
        kind = item[1]
        if not isinstance(kind, str):
            raise ValueError(f"events[{idx}][1] must be str, got {type(kind).__name__}")
        parsed.append((tick, kind))
    return parsed


def build_trace_segments(
    events: Sequence[Tuple[int, str]],
) -> Dict[str, Any]:
    """Construct exact trace-clock state segments from raw transition events.

    Rules (Method II, Proposition 1, and supplied schema):
    - Group all events sharing an identical tick so input ordering never breaks ties.
    - Equal-time conflict: if distinct implied states occur at the same tick (|S_r| > 1),
      post-state leaving that tick is 'unknown' and any preceding 'wait' becomes 'unknown'.
    - Initial state before the first transition is 'unknown'.
    - Unqualified transitions ('other' or unknown kind string) produce 'unknown'.
    - Missing ready: a 'wait' segment [t_r, t_{r+1}) stays 'blocked' iff the next event
      tick is an unambiguous 'ready' (K_{r+1} == {'ready'}) or EOF; if followed by 'in',
      'wait', 'out_ready', 'other', unqualified, or equal-time conflict, it becomes 'unknown'.
    - Witnessed missing transitions:
      * 'running' ('in') stays 'running' iff K_{r+1} contains an outgoing transition
        ('wait', 'out_ready', or 'other') or EOF; 'in -> in' or 'in -> ready' becomes 'unknown'.
      * 'ready' ('ready'/'out_ready') stays 'ready' iff K_{r+1} contains 'in' or 'ready'
        or EOF; 'ready -> wait/out_ready/other' becomes 'unknown'.
    """
    by_tick: Dict[int, List[str]] = defaultdict(list)
    unqualified_events: List[Dict[str, Any]] = []

    for tick, kind in events:
        by_tick[tick].append(kind)
        if kind not in VALID_KINDS:
            unqualified_events.append({"tick": tick, "kind": kind})

    sorted_ticks = sorted(by_tick.keys())
    if not sorted_ticks:
        return {
            "bounds": [],
            "states": ["unknown"],
            "raw_segments": [(None, None, "unknown")],
            "blocked_segments": [],
            "unknown_segments": [(None, None)],
            "diagnostics": {
                "event_count": 0,
                "unique_tick_count": 0,
                "equal_time_conflicts": [],
                "duplicate_same_state_ticks": [],
                "unqualified_events": [],
                "missing_ready_segments": [],
                "witnessed_missing_transitions": [],
            },
        }

    tick_kinds: List[frozenset[str]] = []
    tick_post_states: List[str] = []
    equal_time_conflicts: List[Dict[str, Any]] = []
    duplicate_same_state_ticks: List[Dict[str, Any]] = []

    for tick in sorted_ticks:
        raw_list = by_tick[tick]
        kset = frozenset(raw_list)
        sset = frozenset(KIND_TO_STATE.get(k, "unknown") for k in kset)
        tick_kinds.append(kset)

        if len(sset) == 1:
            post_state = next(iter(sset))
            if len(raw_list) > 1:
                duplicate_same_state_ticks.append(
                    {
                        "tick": tick,
                        "count": len(raw_list),
                        "kinds": sorted(kset),
                        "state": post_state,
                    }
                )
        else:
            post_state = "unknown"
            equal_time_conflicts.append(
                {
                    "tick": tick,
                    "kinds": sorted(kset),
                    "states": sorted(sset),
                    "count": len(raw_list),
                }
            )
        tick_post_states.append(post_state)

    raw_segments: List[Tuple[Optional[int], Optional[int], str]] = [
        (None, sorted_ticks[0], "unknown")
    ]
    blocked_segments: List[Tuple[int, Optional[int]]] = []
    unknown_segments: List[Tuple[Optional[int], Optional[int]]] = [
        (None, sorted_ticks[0])
    ]
    missing_ready_segments: List[Dict[str, Any]] = []
    witnessed_missing_transitions: List[Dict[str, Any]] = []

    m = len(sorted_ticks)
    for r in range(m):
        t_start = sorted_ticks[r]
        t_end: Optional[int] = sorted_ticks[r + 1] if r + 1 < m else None
        k_cur = tick_kinds[r]
        post_state = tick_post_states[r]
        seg_state = post_state

        if r + 1 < m:
            k_next = tick_kinds[r + 1]
            if post_state == "blocked":
                if k_next != frozenset({"ready"}):
                    seg_state = "unknown"
                    missing_ready_segments.append(
                        {
                            "start_tick": t_start,
                            "end_tick": t_end,
                            "duration_ticks": t_end - t_start,
                            "next_kinds": sorted(k_next),
                            "direct_switch_in": k_next == frozenset({"in"}),
                        }
                    )
            elif post_state == "running":
                if not (k_next & OUTGOING_FROM_RUNNING):
                    seg_state = "unknown"
                    witnessed_missing_transitions.append(
                        {
                            "start_tick": t_start,
                            "end_tick": t_end,
                            "duration_ticks": t_end - t_start,
                            "from_state": "running",
                            "from_kinds": sorted(k_cur),
                            "next_kinds": sorted(k_next),
                        }
                    )
            elif post_state == "ready":
                if not (k_next & VALID_NEXT_FROM_READY):
                    seg_state = "unknown"
                    witnessed_missing_transitions.append(
                        {
                            "start_tick": t_start,
                            "end_tick": t_end,
                            "duration_ticks": t_end - t_start,
                            "from_state": "ready",
                            "from_kinds": sorted(k_cur),
                            "next_kinds": sorted(k_next),
                        }
                    )

        raw_segments.append((t_start, t_end, seg_state))
        if seg_state == "blocked":
            blocked_segments.append((t_start, t_end))
        elif seg_state == "unknown":
            unknown_segments.append((t_start, t_end))

    # Coalesce adjacent same-state segments into canonical (bounds, states)
    bounds: List[int] = []
    states: List[str] = [raw_segments[0][2]]
    for seg_start, _seg_end, seg_state in raw_segments[1:]:
        assert seg_start is not None
        if seg_state != states[-1]:
            bounds.append(seg_start)
            states.append(seg_state)

    return {
        "bounds": bounds,
        "states": states,
        "raw_segments": raw_segments,
        "blocked_segments": blocked_segments,
        "unknown_segments": unknown_segments,
        "diagnostics": {
            "event_count": len(events),
            "unique_tick_count": m,
            "equal_time_conflicts": equal_time_conflicts,
            "duplicate_same_state_ticks": duplicate_same_state_ticks,
            "unqualified_events": unqualified_events,
            "missing_ready_segments": missing_ready_segments,
            "witnessed_missing_transitions": witnessed_missing_transitions,
        },
    }


def mask_segments_to_trace_lifetime(
    bounds: Sequence[int],
    states: Sequence[str],
    t0: Optional[int],
    t1: Optional[int],
) -> Tuple[List[int], List[str]]:
    """Set trace-clock state outside [t0, t1) to 'unknown' and re-coalesce."""
    if t0 is None and t1 is None:
        return list(bounds), list(states)

    split_pts = set(bounds)
    if t0 is not None:
        split_pts.add(t0)
    if t1 is not None:
        split_pts.add(t1)
    ordered = sorted(split_pts)

    # Intervals: (-inf, ordered[0]), [ordered[0], ordered[1]), ..., [ordered[-1], +inf)
    new_bounds: List[int] = []
    new_states: List[str] = []

    def state_on_interval(lo: Optional[int], hi: Optional[int]) -> str:
        if t0 is not None and hi is not None and hi <= t0:
            return "unknown"
        if t1 is not None and lo is not None and lo >= t1:
            return "unknown"
        if lo is None:
            idx = 0
        else:
            idx = bisect_right(bounds, lo)
        return states[idx]

    intervals: List[Tuple[Optional[int], Optional[int]]] = []
    if not ordered:
        intervals.append((None, None))
    else:
        intervals.append((None, ordered[0]))
        for i in range(len(ordered) - 1):
            intervals.append((ordered[i], ordered[i + 1]))
        intervals.append((ordered[-1], None))

    for lo, hi in intervals:
        st = state_on_interval(lo, hi)
        if not new_states:
            new_states.append(st)
        elif st != new_states[-1]:
            assert lo is not None
            new_bounds.append(lo)
            new_states.append(st)

    return new_bounds, new_states


def evaluate_segments_at_offset(
    bounds: Sequence[int],
    states: Sequence[str],
    windows: Sequence[Tuple[int, int]],
    delta: int,
) -> Dict[str, int]:
    """Exact tick partition (running, ready, blocked, unknown) at fixed integer offset delta."""
    counts = {s: 0 for s in STATES}
    n_bounds = len(bounds)
    total_expected = 0

    for u, v in windows:
        if u >= v:
            continue
        total_expected += v - u
        cur = u - delta
        end = v - delta
        idx = bisect_right(bounds, cur)
        while cur < end:
            seg_end = bounds[idx] if idx < n_bounds else end
            nxt = seg_end if seg_end < end else end
            counts[states[idx]] += nxt - cur
            cur = nxt
            idx += 1

    if sum(counts.values()) != total_expected:
        raise AssertionError(
            f"Accounting closure failed at delta={delta}: {counts} vs {total_expected}"
        )
    return counts


def sweep_segments_over_offset(
    bounds: Sequence[int],
    states: Sequence[str],
    windows: Sequence[Tuple[int, int]],
    d_lo: int,
    d_hi: int,
) -> Dict[str, Any]:
    """Exact piecewise-linear extrema of (R, Q, B, U) and B+U over delta in [d_lo, d_hi].

    Because worker_tick = trace_tick + delta, shifting the trace by +delta is identical
    to shifting each worker window [u, v) to [u - delta, v - delta) in trace ticks.
    Every state duration f_s(delta) and f_blocked(delta) + f_unknown(delta) is continuous
    and piecewise-linear in delta with integer breakpoints where a window endpoint crosses
    a segment boundary. Therefore exact global minima and maxima occur at the breakpoints.
    """
    if d_lo > d_hi:
        raise ValueError(f"Invalid offset range: [{d_lo}, {d_hi}]")

    total_ticks = sum(v - u for u, v in windows)
    counts = evaluate_segments_at_offset(bounds, states, windows, d_lo)

    min_counts = dict(counts)
    max_counts = dict(counts)
    argmin_delta = {s: d_lo for s in STATES}
    argmax_delta = {s: d_lo for s in STATES}
    max_bu = counts["blocked"] + counts["unknown"]
    argmax_bu_delta = d_lo

    if d_lo == d_hi or not windows:
        return {
            "min_counts": min_counts,
            "max_counts": max_counts,
            "argmin_delta": argmin_delta,
            "argmax_delta": argmax_delta,
            "max_bu": max_bu,
            "argmax_bu_delta": argmax_bu_delta,
            "breakpoint_count": 1,
        }

    # Collect interior breakpoints d_lo < delta < d_hi where u - e = delta or v - e = delta
    interior: set[int] = set()
    for u, v in windows:
        for edge in (u, v):
            # d_lo < edge - e < d_hi  <=>  edge - d_hi < e < edge - d_lo
            lo_idx = bisect_right(bounds, edge - d_hi)
            hi_idx = bisect_left(bounds, edge - d_lo)
            for idx in range(lo_idx, hi_idx):
                interior.add(edge - bounds[idx])

    pts = [d_lo]
    if interior:
        pts.extend(sorted(interior))
    pts.append(d_hi)

    cur_counts = dict(counts)
    for i in range(len(pts) - 1):
        d0 = pts[i]
        d1 = pts[i + 1]
        step = d1 - d0
        slope = {s: 0 for s in STATES}
        for u, v in windows:
            # As delta increases from d0 to d1, (u - delta) moves left from (u - d0)
            # into the segment strictly left of (u - d0): index bisect_left(bounds, u - d0).
            s_enter = states[bisect_left(bounds, u - d0)]
            s_leave = states[bisect_left(bounds, v - d0)]
            slope[s_enter] += 1
            slope[s_leave] -= 1

        for s in STATES:
            cur_counts[s] += slope[s] * step
            if cur_counts[s] < 0:
                raise AssertionError(f"Negative count during sweep at delta={d1}: {cur_counts}")
            if cur_counts[s] < min_counts[s]:
                min_counts[s] = cur_counts[s]
                argmin_delta[s] = d1
            if cur_counts[s] > max_counts[s]:
                max_counts[s] = cur_counts[s]
                argmax_delta[s] = d1

        if sum(cur_counts.values()) != total_ticks:
            raise AssertionError(
                f"Closure violated during sweep at delta={d1}: {cur_counts} vs {total_ticks}"
            )
        bu = cur_counts["blocked"] + cur_counts["unknown"]
        if bu > max_bu:
            max_bu = bu
            argmax_bu_delta = d1

    # Built-in exact verification at right endpoint d_hi
    end_check = evaluate_segments_at_offset(bounds, states, windows, d_hi)
    if cur_counts != end_check:
        raise AssertionError(
            f"Sweep endpoint mismatch at delta={d_hi}: sweep={cur_counts}, direct={end_check}"
        )

    return {
        "min_counts": min_counts,
        "max_counts": max_counts,
        "argmin_delta": argmin_delta,
        "argmax_delta": argmax_delta,
        "max_bu": max_bu,
        "argmax_bu_delta": argmax_bu_delta,
        "breakpoint_count": len(pts),
    }


def _partition_offset_by_worker_lifetime(
    events: Sequence[Tuple[int, str]],
    d_lo: int,
    d_hi: int,
    t0: Optional[int],
    t1: Optional[int],
) -> List[Tuple[int, int]]:
    """Partition integer range [d_lo, d_hi] into sub-ranges with constant lifetime membership."""
    if t0 is None and t1 is None:
        return [(d_lo, d_hi)]

    crossings: set[int] = set()
    for tick, _kind in events:
        if t0 is not None:
            c0 = t0 - tick
            if d_lo <= c0 <= d_hi:
                crossings.add(c0)
        if t1 is not None:
            c1 = t1 - tick
            if d_lo <= c1 <= d_hi:
                crossings.add(c1)

    if not crossings:
        return [(d_lo, d_hi)]

    ordered = sorted(crossings)
    ranges: List[Tuple[int, int]] = []
    cur = d_lo
    for c in ordered:
        if cur < c:
            ranges.append((cur, c - 1))
        ranges.append((c, c))
        cur = c + 1
    if cur <= d_hi:
        ranges.append((cur, d_hi))
    return ranges


def _extract_descriptive_waits(
    blocked_segments: Sequence[Tuple[int, Optional[int]]],
    unknown_segments: Sequence[Tuple[Optional[int], Optional[int]]],
    windows: Sequence[Tuple[int, int]],
    delta: int,
    freq: int,
    threshold_ms: Fraction = DEFAULT_LONG_WAIT_MS,
) -> Dict[str, Any]:
    """Extract descriptive waits >= threshold_ms at a given offset, marking boundary censoring."""
    def collect(
        segs: Sequence[Tuple[Optional[int], Optional[int]]],
    ) -> Tuple[List[Dict[str, Any]], int, int]:
        hits: List[Dict[str, Any]] = []
        total_ticks = 0
        censored_count = 0
        for s_lo, s_hi in segs:
            for w_lo, w_hi in windows:
                ws = w_lo - delta
                we = w_hi - delta
                c_lo = ws if s_lo is None else max(s_lo, ws)
                c_hi = we if s_hi is None else min(s_hi, we)
                if c_lo >= c_hi:
                    continue
                dur = c_hi - c_lo
                if ticks_to_ms_fraction(dur, freq) >= threshold_ms:
                    left_censored = s_lo is None or s_lo < ws
                    right_censored = s_hi is None or s_hi > we
                    censored = left_censored or right_censored
                    if censored:
                        censored_count += 1
                    total_ticks += dur
                    hits.append(
                        {
                            "worker_start_tick": c_lo + delta,
                            "worker_end_tick": c_hi + delta,
                            "duration_ticks": dur,
                            "duration_ms": serialize_ms(ticks_to_ms_fraction(dur, freq)),
                            "boundary_censored": censored,
                            "left_censored": left_censored,
                            "right_censored": right_censored,
                        }
                    )
        return hits, total_ticks, censored_count

    b_hits, b_ticks, b_censored = collect(blocked_segments)
    u_hits, u_ticks, u_censored = collect(unknown_segments)
    return {
        "threshold_ms": format_fraction_exact(threshold_ms),
        "reference_offset_ticks": delta,
        "confirmed_blocked_count": len(b_hits),
        "confirmed_blocked_censored_count": b_censored,
        "confirmed_blocked_total_ticks": b_ticks,
        "confirmed_blocked_total_ms": serialize_ms(ticks_to_ms_fraction(b_ticks, freq)),
        "confirmed_blocked_waits": b_hits,
        "unknown_segment_count": len(u_hits),
        "unknown_segment_censored_count": u_censored,
        "unknown_segment_total_ticks": u_ticks,
        "unknown_segment_total_ms": serialize_ms(ticks_to_ms_fraction(u_ticks, freq)),
    }


def construct_phase_window(
    events: Sequence[Sequence[Any]],
    windows: Sequence[Sequence[int]],
    freq: int = 1000,
    map_lo: int = 0,
    map_hi: int = 0,
    t0: Optional[int] = None,
    t1: Optional[int] = None,
    lifetime_clock: str = "worker",
    long_wait_ms: Fraction = DEFAULT_LONG_WAIT_MS,
) -> Dict[str, Any]:
    """Construct exact four-state partition and conservative blocking bounds for window(s).

    Parameters:
    - events: raw [[tick, kind], ...] on trace clock
    - windows: [[lo, hi], ...] half-open windows on worker clock (single or union)
    - freq: positive integer QPC frequency (ticks/second)
    - map_lo, map_hi: integer offset bracket where worker_tick = trace_tick + offset
    - t0, t1: optional half-open target thread lifetime [t0, t1)
    - lifetime_clock: 'worker' (default, common counter with phases) or 'trace'
    """
    _require_int(freq, "freq")
    if freq <= 0:
        raise ValueError(f"freq must be positive, got {freq}")
    _require_int(map_lo, "map_lo")
    _require_int(map_hi, "map_hi")
    if map_lo > map_hi:
        raise ValueError(f"Invalid offset bracket: map_lo ({map_lo}) > map_hi ({map_hi})")
    if lifetime_clock not in ("worker", "trace"):
        raise ValueError(f"lifetime_clock must be 'worker' or 'trace', got {lifetime_clock!r}")
    if t0 is not None:
        _require_int(t0, "t0")
    if t1 is not None:
        _require_int(t1, "t1")
    if t0 is not None and t1 is not None and t0 > t1:
        raise ValueError(f"Invalid lifetime: t0 ({t0}) > t1 ({t1})")

    parsed_events = parse_raw_events(events)
    merged_windows, overlapped, elapsed_ticks = normalize_windows(windows)

    if lifetime_clock == "worker":
        active_windows, uncovered_lifetime_ticks = clip_windows_to_lifetime(
            merged_windows, t0, t1
        )
        sub_ranges = _partition_offset_by_worker_lifetime(
            parsed_events, map_lo, map_hi, t0, t1
        )
    else:
        active_windows = merged_windows
        uncovered_lifetime_ticks = 0
        sub_ranges = [(map_lo, map_hi)]

    global_min: Optional[Dict[str, int]] = None
    global_max: Optional[Dict[str, int]] = None
    global_argmin: Dict[str, int] = {}
    global_argmax: Dict[str, int] = {}
    global_max_bu: Optional[int] = None
    global_argmax_bu: int = map_lo
    total_breakpoints = 0

    first_timeline: Optional[Dict[str, Any]] = None
    last_timeline: Optional[Dict[str, Any]] = None

    for sub_lo, sub_hi in sub_ranges:
        if lifetime_clock == "worker":
            filtered_events = [
                (tick, kind)
                for tick, kind in parsed_events
                if (t0 is None or tick + sub_lo >= t0) and (t1 is None or tick + sub_lo < t1)
            ]
            timeline = build_trace_segments(filtered_events)
            bounds = timeline["bounds"]
            states = timeline["states"]
        else:
            filtered_events = [
                (tick, kind)
                for tick, kind in parsed_events
                if (t0 is None or tick >= t0) and (t1 is None or tick < t1)
            ]
            timeline = build_trace_segments(filtered_events)
            bounds, states = mask_segments_to_trace_lifetime(
                timeline["bounds"], timeline["states"], t0, t1
            )

        if first_timeline is None:
            first_timeline = timeline
        last_timeline = timeline

        sweep = sweep_segments_over_offset(bounds, states, active_windows, sub_lo, sub_hi)
        total_breakpoints += sweep["breakpoint_count"]

        sub_min = dict(sweep["min_counts"])
        sub_max = dict(sweep["max_counts"])
        sub_min["unknown"] += uncovered_lifetime_ticks
        sub_max["unknown"] += uncovered_lifetime_ticks
        sub_max_bu = sweep["max_bu"] + uncovered_lifetime_ticks

        if global_min is None:
            global_min = sub_min
            global_max = sub_max
            global_argmin = dict(sweep["argmin_delta"])
            global_argmax = dict(sweep["argmax_delta"])
            global_max_bu = sub_max_bu
            global_argmax_bu = sweep["argmax_bu_delta"]
        else:
            assert global_max is not None and global_max_bu is not None
            for s in STATES:
                if sub_min[s] < global_min[s]:
                    global_min[s] = sub_min[s]
                    global_argmin[s] = sweep["argmin_delta"][s]
                if sub_max[s] > global_max[s]:
                    global_max[s] = sub_max[s]
                    global_argmax[s] = sweep["argmax_delta"][s]
            if sub_max_bu > global_max_bu:
                global_max_bu = sub_max_bu
                global_argmax_bu = sweep["argmax_bu_delta"]

    assert global_min is not None and global_max is not None and global_max_bu is not None
    assert first_timeline is not None and last_timeline is not None

    r_guar = global_min["running"]
    q_guar = global_min["ready"]
    b_guar = global_min["blocked"]
    u_part = elapsed_ticks - (r_guar + q_guar + b_guar)
    if u_part < 0:
        raise AssertionError(
            f"Guaranteed state sum exceeds elapsed_ticks: {(r_guar, q_guar, b_guar)} > {elapsed_ticks}"
        )
    if r_guar + q_guar + b_guar + u_part != elapsed_ticks:
        raise AssertionError("Proposition 1 accounting closure failed")

    # Proposition 1 interval [B, B + U] and tight offset-coupled interval [min B(delta), max (B+U)(delta)]
    blocked_lo_ticks = b_guar
    blocked_hi_ticks = b_guar + u_part
    blocked_tight_hi_ticks = global_max_bu
    if not (blocked_lo_ticks <= blocked_tight_hi_ticks <= blocked_hi_ticks):
        raise AssertionError(
            f"Blocked interval ordering violated: {blocked_lo_ticks} <= {blocked_tight_hi_ticks} <= {blocked_hi_ticks}"
        )

    elapsed_ms = ticks_to_ms_fraction(elapsed_ticks, freq)
    running_ms = ticks_to_ms_fraction(r_guar, freq)
    ready_ms = ticks_to_ms_fraction(q_guar, freq)
    blocked_ms = ticks_to_ms_fraction(b_guar, freq)
    unknown_ms = ticks_to_ms_fraction(u_part, freq)
    blocked_hi_ms = ticks_to_ms_fraction(blocked_hi_ticks, freq)
    blocked_tight_hi_ms = ticks_to_ms_fraction(blocked_tight_hi_ticks, freq)
    bracket_ticks = map_hi - map_lo
    bracket_ms = ticks_to_ms_fraction(bracket_ticks, freq)

    # Descriptive waits >= 10 ms at map_lo (and at map_hi when bracket is non-zero)
    waits_lo = _extract_descriptive_waits(
        first_timeline["blocked_segments"],
        first_timeline["unknown_segments"],
        active_windows,
        map_lo,
        freq,
        threshold_ms=long_wait_ms,
    )
    waits_desc: Dict[str, Any] = {"at_map_lo": waits_lo}
    if map_hi != map_lo:
        waits_desc["at_map_hi"] = _extract_descriptive_waits(
            last_timeline["blocked_segments"],
            last_timeline["unknown_segments"],
            active_windows,
            map_hi,
            freq,
            threshold_ms=long_wait_ms,
        )

    return {
        "windows": [[u, v] for u, v in merged_windows],
        "windows_overlapped": overlapped,
        "freq_hz": freq,
        "map_lo_ticks": map_lo,
        "map_hi_ticks": map_hi,
        "offset_bracket_ticks": bracket_ticks,
        "offset_bracket_ms": serialize_ms(bracket_ms),
        "lifetime": {"t0": t0, "t1": t1, "clock": lifetime_clock},
        "uncovered_lifetime_ticks": uncovered_lifetime_ticks,
        "ticks": {
            "elapsed": elapsed_ticks,
            "running": r_guar,
            "ready": q_guar,
            "blocked": b_guar,
            "unknown": u_part,
        },
        "closure_ok": (r_guar + q_guar + b_guar + u_part == elapsed_ticks),
        "blocked_interval_ticks": [blocked_lo_ticks, blocked_hi_ticks],
        "blocked_tight_ticks": [blocked_lo_ticks, blocked_tight_hi_ticks],
        "ms": {
            "elapsed": serialize_ms(elapsed_ms),
            "running": serialize_ms(running_ms),
            "ready": serialize_ms(ready_ms),
            "blocked": serialize_ms(blocked_ms),
            "unknown": serialize_ms(unknown_ms),
        },
        "blocked_interval_ms": [serialize_ms(blocked_ms), serialize_ms(blocked_hi_ms)],
        "blocked_tight_ms": [serialize_ms(blocked_ms), serialize_ms(blocked_tight_hi_ms)],
        "offset_extrema_ticks": {
            "min": global_min,
            "max": global_max,
            "argmin_delta": global_argmin,
            "argmax_delta": global_argmax,
            "max_blocked_plus_unknown": global_max_bu,
            "argmax_blocked_plus_unknown_delta": global_argmax_bu,
            "lifetime_subranges": len(sub_ranges),
            "sweep_breakpoints": total_breakpoints,
        },
        "diagnostics": first_timeline["diagnostics"],
        "diagnostics_at_map_hi": (
            last_timeline["diagnostics"]
            if last_timeline["diagnostics"] != first_timeline["diagnostics"]
            else None
        ),
        "waits_ge_10ms": waits_desc,
    }


def _parse_optional_u32(value: Any) -> Optional[int]:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        try:
            if text.lower().startswith("0x"):
                return int(text, 16)
            return int(text, 10)
        except ValueError:
            return None
    return None


def _check_phase_work_contract(
    phase: Dict[str, Any],
    crc_ref: Dict[str, Any],
) -> Dict[str, Any]:
    """Verify calls and CRC-32 checksum modulo 2^32 for a named phase."""
    name = phase["name"]
    calls = phase.get("calls")
    raw_checksum = phase.get("sum")
    checksum = _parse_optional_u32(raw_checksum)
    issues: List[str] = []

    if name in ("compute1", "compute2"):
        expected_calls = crc_ref["block_calls"]
        expected_sum = crc_ref["block_sum"]
        if calls != expected_calls:
            issues.append(f"{name}.calls={calls!r} != expected {expected_calls}")
        if checksum != expected_sum:
            issues.append(f"{name}.sum={raw_checksum!r} != expected {expected_sum}")
    elif name == "full":
        expected_calls = crc_ref["full_calls"]
        expected_sum = crc_ref["full_sum"]
        if calls is not None and calls != expected_calls:
            issues.append(f"full.calls={calls!r} != expected {expected_calls}")
        if raw_checksum is not None and checksum != expected_sum:
            issues.append(f"full.sum={raw_checksum!r} != expected {expected_sum}")
    elif name in ("sleep1", "sleep2"):
        if calls not in (None, 0):
            issues.append(f"{name}.calls={calls!r} expected 0 or None")

    return {
        "ok": len(issues) == 0,
        "calls": calls,
        "sum": checksum if checksum is not None else raw_checksum,
        "issues": issues,
    }


def construct_row(
    row: Dict[str, Any],
    *,
    lifetime_clock: str = "worker",
    block_calls: int = CRC_BLOCK_CALLS,
    verify_work_contract: bool = True,
) -> Dict[str, Any]:
    """Construct all phase partitions and summary endpoints for a capture row.

    Expected row schema:
    {id, phases:[{name,start,end,calls,sum}], t0, t1, events:[[tick,kind],...], freq, map_lo, map_hi}
    """
    row_id = row.get("id")
    if row_id is None:
        raise ValueError("Row missing required 'id'")

    issues: List[str] = []
    freq = row.get("freq")
    map_lo = row.get("map_lo", 0)
    map_hi = row.get("map_hi", 0)
    t0 = row.get("t0")
    t1 = row.get("t1")
    events = row.get("events", [])
    raw_phases = row.get("phases", [])

    try:
        _require_int(freq, "freq")
        if freq <= 0:
            raise ValueError(f"freq must be positive, got {freq}")
        _require_int(map_lo, "map_lo")
        _require_int(map_hi, "map_hi")
        if map_lo > map_hi:
            raise ValueError(f"map_lo ({map_lo}) > map_hi ({map_hi})")
        if t0 is not None:
            _require_int(t0, "t0")
        if t1 is not None:
            _require_int(t1, "t1")
        if t0 is not None and t1 is not None and t0 > t1:
            raise ValueError(f"t0 ({t0}) > t1 ({t1})")
    except ValueError as exc:
        return {
            "id": row_id,
            "valid_structure": False,
            "issues": [str(exc)],
            "phases": {},
        }

    crc_ref = compute_crc_reference(block_calls=block_calls)
    phase_results: Dict[str, Any] = {}
    phase_bounds: Dict[str, Tuple[int, int]] = {}
    work_checks: Dict[str, Any] = {}

    for idx, ph in enumerate(raw_phases):
        name = ph.get("name")
        if not isinstance(name, str) or not name:
            issues.append(f"phases[{idx}] missing valid string 'name'")
            continue
        if name in phase_results:
            issues.append(f"Duplicate phase name {name!r}")
            continue
        try:
            start = _require_int(ph.get("start"), f"{name}.start")
            end = _require_int(ph.get("end"), f"{name}.end")
            if start > end:
                raise ValueError(f"{name} has start ({start}) > end ({end})")
            res = construct_phase_window(
                events=events,
                windows=[[start, end]],
                freq=freq,
                map_lo=map_lo,
                map_hi=map_hi,
                t0=t0,
                t1=t1,
                lifetime_clock=lifetime_clock,
            )
            if res["uncovered_lifetime_ticks"] > 0:
                issues.append(
                    f"Phase {name!r} extends outside target lifetime by {res['uncovered_lifetime_ticks']} ticks"
                )
            wc = _check_phase_work_contract(ph, crc_ref)
            work_checks[name] = wc
            if verify_work_contract and not wc["ok"]:
                issues.extend(wc["issues"])
            res["name"] = name
            res["work_contract"] = wc
            phase_results[name] = res
            phase_bounds[name] = (start, end)
        except ValueError as exc:
            issues.append(f"Phase {name!r} invalid: {exc}")

    # Check canonical phase names and chronological ordering when present
    present_names = set(phase_bounds.keys())
    missing_canonical = [p for p in CANONICAL_PHASES if p not in present_names]
    if missing_canonical:
        issues.append(f"Missing canonical phases: {missing_canonical}")

    if all(p in phase_bounds for p in CANONICAL_PHASES):
        c1 = phase_bounds["compute1"]
        s1 = phase_bounds["sleep1"]
        c2 = phase_bounds["compute2"]
        s2 = phase_bounds["sleep2"]
        full = phase_bounds["full"]
        if not (c1[0] <= c1[1] <= s1[0] <= s1[1] <= c2[0] <= c2[1] <= s2[0] <= s2[1]):
            issues.append(
                f"Phase chronological ordering invalid: c1={c1}, s1={s1}, c2={c2}, s2={s2}"
            )
        if full[0] != c1[0] or full[1] != s2[1]:
            issues.append(
                f"full window {full} does not span [compute1.start={c1[0]}, sleep2.end={s2[1]}]"
            )

    # Construct joint compute union (compute1 U compute2) — primary outcome window
    compute_union: Optional[Dict[str, Any]] = None
    compute_sum_check: Optional[Dict[str, Any]] = None
    if "compute1" in phase_bounds and "compute2" in phase_bounds:
        c1 = phase_bounds["compute1"]
        c2 = phase_bounds["compute2"]
        compute_union = construct_phase_window(
            events=events,
            windows=[[c1[0], c1[1]], [c2[0], c2[1]]],
            freq=freq,
            map_lo=map_lo,
            map_hi=map_hi,
            t0=t0,
            t1=t1,
            lifetime_clock=lifetime_clock,
        )
        # Cross-check sum of individual compute phase intervals against joint union
        r1 = phase_results["compute1"]
        r2 = phase_results["compute2"]
        sum_b_lo = r1["blocked_interval_ticks"][0] + r2["blocked_interval_ticks"][0]
        sum_b_hi = r1["blocked_interval_ticks"][1] + r2["blocked_interval_ticks"][1]
        joint_b_lo, joint_b_hi = compute_union["blocked_interval_ticks"]
        compute_sum_check = {
            "sum_of_parts_blocked_ticks": [sum_b_lo, sum_b_hi],
            "joint_union_blocked_ticks": [joint_b_lo, joint_b_hi],
            "joint_contained_in_sum": (sum_b_lo <= joint_b_lo and joint_b_hi <= sum_b_hi),
        }

    # Primary and secondary endpoint intervals in exact rational ms
    primary_blocked_ms: Optional[List[Fraction]] = None
    secondary_elapsed_ms: Optional[List[Fraction]] = None
    if compute_union is not None:
        b_lo_t, b_hi_t = compute_union["blocked_interval_ticks"]
        primary_blocked_ms = [
            ticks_to_ms_fraction(b_lo_t, freq),
            ticks_to_ms_fraction(b_hi_t, freq),
        ]
    if "full" in phase_results:
        e_ticks = phase_results["full"]["ticks"]["elapsed"]
        e_ms = ticks_to_ms_fraction(e_ticks, freq)
        secondary_elapsed_ms = [e_ms, e_ms]

    # Check optional external validity/loss flags on row
    event_loss = row.get("event_loss")
    if event_loss not in (None, 0, False):
        issues.append(f"Mandatory event loss reported: {event_loss!r}")
    explicit_valid = row.get("valid", True)
    if explicit_valid is False:
        issues.append(f"Row explicitly marked invalid (reason={row.get('failure_reason')!r})")

    return {
        "id": row_id,
        "valid_structure": len(issues) == 0,
        "issues": issues,
        "freq_hz": freq,
        "map_lo_ticks": map_lo,
        "map_hi_ticks": map_hi,
        "offset_bracket_ms": serialize_ms(ticks_to_ms_fraction(map_hi - map_lo, freq)),
        "lifetime": {"t0": t0, "t1": t1, "clock": lifetime_clock},
        "crc_reference": crc_ref,
        "phases": phase_results,
        "compute_union": compute_union,
        "compute_sum_check": compute_sum_check,
        "endpoints_ms": {
            "blocked": (
                [serialize_ms(primary_blocked_ms[0]), serialize_ms(primary_blocked_ms[1])]
                if primary_blocked_ms is not None
                else None
            ),
            "elapsed": (
                [serialize_ms(secondary_elapsed_ms[0]), serialize_ms(secondary_elapsed_ms[1])]
                if secondary_elapsed_ms is not None
                else None
            ),
        },
        "endpoints_exact": {
            "blocked": primary_blocked_ms,
            "elapsed": secondary_elapsed_ms,
        },
    }


def evaluate_qualification(
    qual_rows: Sequence[Dict[str, Any]],
    *,
    min_sleep_blocked_ms: Fraction = DEFAULT_QUAL_MIN_SLEEP_BLOCKED_MS,
    block_calls: int = CRC_BLOCK_CALLS,
    lifetime_clock: str = "worker",
) -> Dict[str, Any]:
    """Evaluate WP-0060 Method I qualification gates separately from scored runs.

    Checks per qualification run (expecting one ON and one OFF):
    - Exact work contract (2N calls and reference CRC-32 sum mod 2^32)
    - All 5 canonical phases present with exact accounting closure R + Q + B + U == E
    - At least min_sleep_blocked_ms (default 350 ms) classified blocking in sleep1 and sleep2
    - Positive running time (R > 0) in compute1 and compute2
    - Zero mandatory event loss (if loss indicator present)
    - Optional stack-attachment witness check when supplied (ON > 0, OFF == 0)
    """
    arms_seen: Dict[str, List[str]] = {"ON": [], "OFF": []}
    run_reports: List[Dict[str, Any]] = []
    overall_issues: List[str] = []

    for row in qual_rows:
        constructed = construct_row(
            row,
            lifetime_clock=lifetime_clock,
            block_calls=block_calls,
            verify_work_contract=True,
        )
        run_id = constructed["id"]
        raw_arm = row.get("arm")
        arm_norm = _normalize_arm_opt(raw_arm)
        gate_failures: List[str] = list(constructed["issues"])

        if arm_norm is None:
            gate_failures.append(f"Invalid or missing arm: {raw_arm!r}")
        else:
            arms_seen[arm_norm].append(str(run_id))

        phases = constructed.get("phases", {})
        freq = constructed.get("freq_hz")

        sleep_summary: Dict[str, Any] = {}
        for s_name in ("sleep1", "sleep2"):
            if s_name in phases and freq:
                ph = phases[s_name]
                b_ms = ticks_to_ms_fraction(ph["ticks"]["blocked"], freq)
                e_ms = ticks_to_ms_fraction(ph["ticks"]["elapsed"], freq)
                passed = b_ms >= min_sleep_blocked_ms
                sleep_summary[s_name] = {
                    "elapsed_ms": serialize_ms(e_ms),
                    "classified_blocked_ms": serialize_ms(b_ms),
                    "min_required_ms": format_fraction_exact(min_sleep_blocked_ms),
                    "passed": passed,
                }
                if not passed:
                    gate_failures.append(
                        f"{s_name} classified blocked {format_fraction_decimal(b_ms, 6)} ms < {min_sleep_blocked_ms} ms"
                    )
                if not ph["closure_ok"]:
                    gate_failures.append(f"{s_name} accounting closure failed")
            else:
                gate_failures.append(f"Missing {s_name} phase for qualification")

        compute_summary: Dict[str, Any] = {}
        for c_name in ("compute1", "compute2"):
            if c_name in phases and freq:
                ph = phases[c_name]
                r_ticks = ph["ticks"]["running"]
                passed = r_ticks > 0
                compute_summary[c_name] = {
                    "running_ticks": r_ticks,
                    "running_ms": serialize_ms(ticks_to_ms_fraction(r_ticks, freq)),
                    "passed": passed,
                }
                if not passed:
                    gate_failures.append(f"{c_name} running time is not positive ({r_ticks} ticks)")
                if not ph["closure_ok"]:
                    gate_failures.append(f"{c_name} accounting closure failed")
            else:
                gate_failures.append(f"Missing {c_name} phase for qualification")

        # Stack-witness checks when supplied in metadata (never fabricate if absent)
        stack_check: Dict[str, Any] = {"status": "not_supplied_in_row"}
        if "requested_attached_stacks" in row or "eligible_base_events" in row:
            stack_issues: List[str] = []
            base_ev = row.get("eligible_base_events")
            att_st = row.get("requested_attached_stacks")
            if base_ev is not None and base_ev <= 0:
                stack_issues.append(f"eligible_base_events={base_ev} <= 0")
            if att_st is not None:
                if arm_norm == "ON" and att_st <= 0:
                    stack_issues.append(f"ON requested_attached_stacks={att_st} <= 0")
                if arm_norm == "OFF" and att_st != 0:
                    stack_issues.append(f"OFF requested_attached_stacks={att_st} != 0")
            stack_check = {
                "status": "checked",
                "eligible_base_events": base_ev,
                "requested_attached_stacks": att_st,
                "passed": len(stack_issues) == 0,
                "issues": stack_issues,
            }
            gate_failures.extend(stack_issues)

        run_passed = len(gate_failures) == 0
        # Strip non-JSON Fraction objects from endpoints_exact before returning
        clean_constructed = {
            k: v for k, v in constructed.items() if k != "endpoints_exact"
        }
        run_reports.append(
            {
                "id": run_id,
                "arm": arm_norm,
                "qualified": run_passed,
                "gate_failures": gate_failures,
                "sleep_checks": sleep_summary,
                "compute_checks": compute_summary,
                "stack_witness_check": stack_check,
                "row_result": clean_constructed,
            }
        )

    if len(arms_seen["ON"]) != 1:
        overall_issues.append(f"Expected 1 ON qualification run, got {len(arms_seen['ON'])}")
    if len(arms_seen["OFF"]) != 1:
        overall_issues.append(f"Expected 1 OFF qualification run, got {len(arms_seen['OFF'])}")
    if any(not r["qualified"] for r in run_reports):
        failed_ids = [r["id"] for r in run_reports if not r["qualified"]]
        overall_issues.append(f"Qualification run(s) failed gates: {failed_ids}")

    return {
        "distinct_from_scored": True,
        "qualified": len(overall_issues) == 0 and len(run_reports) == 2,
        "arms_seen": arms_seen,
        "overall_issues": overall_issues,
        "runs": run_reports,
    }


def _normalize_arm_opt(raw_arm: Any) -> Optional[str]:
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
