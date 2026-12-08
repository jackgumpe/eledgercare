"""WP-0059 independent offline CPU reconstruction of pre-issue attribution.

Pure Python standard library (run with `python -I -B`).
Inputs: public WP-0058 `timeline.json.gz`, `scalar-fences.json`, and `page-clocks.json`
(plan metadata). Implements the frozen WP-0059 amended protocol from scratch without
consulting any author replay script or expected outputs.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import csv
import gzip
import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any

TARGET_LABELS = ("wp55/mlp", "wp55/router_qk")
HORIZONS_US = (25, 100, 250)
HOST_SHIFT_SENSITIVITY_NS = (0, 100, 500)
D_TO_H_MARGIN_NS = 500


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Half-open integer interval algebra
# ---------------------------------------------------------------------------

def normalize_intervals(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or touching half-open intervals [a, b) with a < b."""
    valid = sorted((a, b) for a, b in spans if a < b)
    if not valid:
        return []
    out: list[tuple[int, int]] = [valid[0]]
    for a, b in valid[1:]:
        pa, pb = out[-1]
        if a <= pb:
            if b > pb:
                out[-1] = (pa, b)
        else:
            out.append((a, b))
    return out


def total_len(spans: list[tuple[int, int]]) -> int:
    return sum(b - a for a, b in spans if a < b)


def intersect_intervals(
    xs: list[tuple[int, int]], ys: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Intersect two sorted lists of disjoint half-open intervals."""
    out: list[tuple[int, int]] = []
    i = j = 0
    nx, ny = len(xs), len(ys)
    while i < nx and j < ny:
        a0, a1 = xs[i]
        b0, b1 = ys[j]
        lo = a0 if a0 > b0 else b0
        hi = a1 if a1 < b1 else b1
        if lo < hi:
            out.append((lo, hi))
        if a1 < b1:
            i += 1
        else:
            j += 1
    return out


def intersect_labeled(
    target: list[tuple[int, int]],
    labeled_spans: list[tuple[int, int, str]],
    labeled_ends: list[int] | None = None,
) -> tuple[dict[str, int], dict[str, list[tuple[int, int]]]]:
    """Intersect sorted disjoint half-open target intervals with sorted disjoint
    labeled half-open spans `(start, end, label)`."""
    totals: dict[str, int] = collections.defaultdict(int)
    pieces: dict[str, list[tuple[int, int]]] = collections.defaultdict(list)
    if not target or not labeled_spans:
        return {}, {}
    nt, nl = len(target), len(labeled_spans)
    i = 0
    if labeled_ends is not None:
        j = bisect.bisect_right(labeled_ends, target[0][0])
    else:
        # Fast binary search directly on labeled_spans[mid][1]
        lo_j, hi_j = 0, nl
        t_first = target[0][0]
        while lo_j < hi_j:
            mid = (lo_j + hi_j) // 2
            if labeled_spans[mid][1] <= t_first:
                lo_j = mid + 1
            else:
                hi_j = mid
        j = lo_j
    t_last = target[-1][1]
    while i < nt and j < nl:
        a0, a1 = target[i]
        b0, b1, lbl = labeled_spans[j]
        if b0 >= t_last:
            break
        lo = a0 if a0 > b0 else b0
        hi = a1 if a1 < b1 else b1
        if lo < hi:
            totals[lbl] += hi - lo
            pieces[lbl].append((lo, hi))
        if a1 < b1:
            i += 1
        else:
            j += 1
    return dict(totals), dict(pieces)


def erode_span(a: int, b: int, v: int, w: int) -> tuple[int, int] | None:
    """Common QPC support of host half-open [a, b) over shift eta in [v, w]."""
    lo = a + w
    hi = b + v
    return (lo, hi) if lo < hi else None


def dilate_span(a: int, b: int, v: int, w: int) -> tuple[int, int] | None:
    """Outer QPC hull of host half-open [a, b) over shift eta in [v, w]."""
    if a >= b:
        return None
    return (a + v, b + w)


def shift_invariant_min_overlap(
    host_spans: list[tuple[int, int]],
    qpc_target: list[tuple[int, int]],
    v: int,
    w: int,
) -> int:
    """Exact minimum over eta in [v, w] of |(host_spans + eta) cap qpc_target|.

    Because the overlap of two finite unions of half-open intervals under shift eta
    is continuous and piecewise linear in eta, its minimum on [v, w] is attained
    at an endpoint {v, w} or a breakpoint q_edge - h_edge lying inside (v, w).
    """
    if not host_spans or not qpc_target:
        return 0
    hs = normalize_intervals(host_spans)
    qs = normalize_intervals(qpc_target)
    if v > w:
        return 0
    cand_etas: set[int] = {v, w}
    # Collect breakpoints q_edge - h_edge in (v, w) using binary search on qs.
    q_ends = [q1 for _, q1 in qs]
    q_starts = [q0 for q0, _ in qs]
    for h0, h1 in hs:
        # Only qpc spans intersecting [h0+v, h1+w] can create breakpoints.
        lo_idx = bisect.bisect_left(q_ends, h0 + v)
        hi_idx = bisect.bisect_right(q_starts, h1 + w)
        for q0, q1 in qs[lo_idx:hi_idx]:
            for qe in (q0, q1):
                for he in (h0, h1):
                    eta = qe - he
                    if v < eta < w:
                        cand_etas.add(eta)
    best: int | None = None
    for eta in sorted(cand_etas):
        shifted = [(a + eta, b + eta) for a, b in hs]
        ov = total_len(intersect_intervals(shifted, qs))
        if best is None or ov < best:
            best = ov
            if best == 0:
                return 0
    return best if best is not None else 0


# ---------------------------------------------------------------------------
# Strict-inclusion innermost host-clock partitioning
# ---------------------------------------------------------------------------

def pick_strict_innermost(
    active: list[tuple[int, int, str, int]],
) -> tuple[str, int | str | None]:
    """Return `(label, occ_id)` for the unique strictly-included innermost span.

    Each item is `(start, end, label, occ_id)`.
    - Empty active set -> `("outside", None)`.
    - Unique minimum under set inclusion `[s*, e*) subseteq [s, e)` for all active:
      - If another active item has identical `[start, end)` with a *different* label,
        return `("ambiguous", "ambiguous")`.
      - If another active item has identical `[start, end)` with the *same* label,
        label is unique (`label`), while occurrence is `"ambiguous_same_label"`.
    - Otherwise (crossing/incomparable partial overlaps) -> `("ambiguous", "ambiguous")`.
    """
    if not active:
        return "outside", None
    if len(active) == 1:
        _, _, lbl, occ = active[0]
        return lbl, occ

    # Candidate minimum must have max start and min end across all active spans.
    max_s = max(x[0] for x in active)
    min_e = min(x[1] for x in active)
    mins = [x for x in active if x[0] == max_s and x[1] == min_e]
    if not mins:
        # No single active interval is contained inside all others (partial overlap).
        return "ambiguous", "ambiguous"
    labels = {x[2] for x in mins}
    if len(labels) > 1:
        return "ambiguous", "ambiguous"
    lbl = next(iter(labels))
    if len(mins) == 1:
        return lbl, mins[0][3]
    return lbl, "ambiguous_same_label"


def build_host_partition(
    spans: list[tuple[int, int, str, int]],
    rec_start: int,
    rec_end: int,
    outside_label: str = "outside",
) -> list[tuple[int, int, str, int | str | None]]:
    """Sweep-line partition of `[rec_start, rec_end)` into elementary half-open
    intervals `(h0, h1, label, occ_id)` using strict set inclusion.

    Zero-duration spans (`start >= end`) are ignored before partitioning.
    """
    assert rec_start < rec_end
    valid = [(a, b, lbl, occ) for a, b, lbl, occ in spans if a < b]
    coords: set[int] = {rec_start, rec_end}
    starts_at: dict[int, list[tuple[int, int, str, int]]] = collections.defaultdict(list)
    ends_at: dict[int, list[tuple[int, int, str, int]]] = collections.defaultdict(list)
    for item in valid:
        a, b, _, _ = item
        if b <= rec_start or a >= rec_end:
            continue
        ca = a if a > rec_start else rec_start
        cb = b if b < rec_end else rec_end
        coords.add(ca)
        coords.add(cb)
        starts_at[ca].append(item)
        ends_at[cb].append(item)

    pts = sorted(coords)
    active: list[tuple[int, int, str, int]] = []
    out: list[tuple[int, int, str, int | str | None]] = []
    for idx in range(len(pts) - 1):
        t0, t1 = pts[idx], pts[idx + 1]
        if t0 in ends_at:
            end_set = {x[3] for x in ends_at[t0]}
            active = [x for x in active if x[3] not in end_set]
        if t0 in starts_at:
            active.extend(starts_at[t0])
        if t0 < t1:
            lbl, occ = pick_strict_innermost(active)
            if lbl == "outside":
                lbl = outside_label
            out.append((t0, t1, lbl, occ))
    return out


def merge_host_partition(
    elem: list[tuple[int, int, str, int | str | None]],
    by_occurrence: bool,
) -> list[tuple[int, int, str]]:
    """Merge adjacent elementary host intervals sharing either identical label
    (`by_occurrence=False`) or identical `(label, occ_id)` (`by_occurrence=True`)."""
    if not elem:
        return []
    merged: list[tuple[int, int, str, int | str | None]] = [elem[0]]
    for a, b, lbl, occ in elem[1:]:
        pa, pb, plbl, pocc = merged[-1]
        same_key = (
            (lbl == plbl and occ == pocc and occ != "ambiguous_same_label")
            if by_occurrence
            else (lbl == plbl)
        )
        if pb == a and same_key:
            merged[-1] = (pa, b, plbl, pocc)
        else:
            merged.append((a, b, lbl, occ))
    return [(a, b, lbl) for a, b, lbl, _ in merged]


def project_host_partition_to_qpc(
    merged_host: list[tuple[int, int, str]],
    rec_start: int,
    rec_end: int,
    v: int,
    w: int,
    uncertain_label: str = "uncertain_edge",
    outside_rec_label: str = "outside_recording",
) -> list[tuple[int, int, str]]:
    """Erode each merged host span `[h0, h1)` to guaranteed QPC `[h0+w, h1+v)` and
    fill gaps inside `[rec_start+w, rec_end+v)` with `uncertain_label`.
    Outside `[rec_start+w, rec_end+v)` is left unlabelled / `outside_rec_label`."""
    q_rec_lo = rec_start + w
    q_rec_hi = rec_end + v
    assert q_rec_lo < q_rec_hi

    eroded: list[tuple[int, int, str]] = []
    for h0, h1, lbl in merged_host:
        e = erode_span(h0, h1, v, w)
        if e is not None:
            lo = max(e[0], q_rec_lo)
            hi = min(e[1], q_rec_hi)
            if lo < hi:
                eroded.append((lo, hi, lbl))

    # Assert eroded spans are strictly disjoint and ordered.
    for x, y in zip(eroded, eroded[1:]):
        assert x[1] <= y[0], f"overlapping eroded spans: {x} vs {y}"

    # Fill gaps within [q_rec_lo, q_rec_hi) with uncertain_label.
    full: list[tuple[int, int, str]] = []
    cur = q_rec_lo
    for lo, hi, lbl in eroded:
        if cur < lo:
            full.append((cur, lo, uncertain_label))
        full.append((lo, hi, lbl))
        cur = hi
    if cur < q_rec_hi:
        full.append((cur, q_rec_hi, uncertain_label))

    # Sentinel outer recording bounds (using huge integer bounds for closure).
    INF = 10**19
    return [(-INF, q_rec_lo, outside_rec_label)] + full + [(q_rec_hi, INF, outside_rec_label)]


# ---------------------------------------------------------------------------
# Scheduler state machine (ETW)
# ---------------------------------------------------------------------------

def build_scheduler_partition(
    events: list[list[Any]],
    coverage_end_ns: int | None = None,
) -> tuple[list[tuple[int, int, str]], list[tuple[int, int, str]], dict[str, Any]]:
    """Build disjoint half-open scheduler state intervals on QPC clock.

    Returns:
      - `coarse`: intervals labeled in `{"running", "ready", "waiting", "unknown"}`
      - `detailed`: intervals with raw outgoing sub-state for `unknown`
      - `diagnostics`: counts of anomalous/conflicting transitions
    """
    sched_by_t: dict[int, list[list[Any]]] = collections.defaultdict(list)
    for row in events:
        if row[1] != "sample":
            sched_by_t[int(row[0])].append(row)

    INF = 10**19
    if not sched_by_t:
        return [(-INF, INF, "unknown")], [(-INF, INF, "unknown:no_events")], {
            "scheduler_timestamps": 0,
            "simultaneous_timestamps": 0,
            "conflicting_simultaneous_transitions": 0,
            "anomalous_running_to_ready": 0,
            "incoming_switches": 0,
            "incoming_foreign_metadata_ignored": 0,
            "outgoing_by_raw_state": {},
        }

    times = sorted(sched_by_t.keys())
    coarse: list[tuple[int, int, str]] = []
    detailed: list[tuple[int, int, str]] = []

    state = "unknown"
    raw_state = "unknown:initial"
    last_t = -INF

    diag: dict[str, Any] = {
        "scheduler_timestamps": len(times),
        "simultaneous_timestamps": 0,
        "conflicting_simultaneous_transitions": 0,
        "anomalous_running_to_ready": 0,
        "anomalous_running_to_ready_timestamps": [],
        "incoming_switches": 0,
        "incoming_foreign_metadata_ignored": 0,
        "outgoing_by_raw_state": collections.Counter(),
        "first_sched_qpc_ns": times[0],
        "last_sched_qpc_ns": times[-1],
    }

    for q in times:
        if last_t < q:
            coarse.append((last_t, q, state))
            detailed.append((last_t, q, raw_state))

        rows = sched_by_t[q]
        if len(rows) > 1:
            diag["simultaneous_timestamps"] += 1

        next_states: list[tuple[str, str]] = []
        for row in rows:
            kind = row[1]
            if kind == "ready":
                if state == "running" and len(rows) == 1:
                    diag["anomalous_running_to_ready"] += 1
                    diag["anomalous_running_to_ready_timestamps"].append(q)
                next_states.append(("ready", "ready:ReadyThread"))
            elif kind == "switch":
                incoming = bool(row[2])
                ostate = str(row[3])
                if incoming:
                    diag["incoming_switches"] += 1
                    # Explicitly ignore OldThreadState/OldThreadWaitReason on incoming switches
                    # (they belong to the switched-out foreign thread).
                    if ostate not in ("Running", ""):
                        diag["incoming_foreign_metadata_ignored"] += 1
                    next_states.append(("running", "running"))
                else:
                    diag["outgoing_by_raw_state"][ostate] += 1
                    if ostate in ("Wait", "Waiting"):
                        next_states.append(("waiting", f"waiting:{ostate}"))
                    elif ostate == "Ready":
                        next_states.append(("ready", "ready:CSwitch"))
                    else:
                        next_states.append(("unknown", f"unknown:{ostate}"))
            else:
                next_states.append(("unknown", f"unknown:kind:{kind}"))

        distinct_coarse = {c for c, _ in next_states}
        if len(distinct_coarse) == 1:
            state = next(iter(distinct_coarse))
            distinct_det = {d for _, d in next_states}
            raw_state = next(iter(distinct_det)) if len(distinct_det) == 1 else f"{state}:multi"
        else:
            diag["conflicting_simultaneous_transitions"] += 1
            state = "unknown"
            raw_state = "unknown:conflicting_tie"
        last_t = q

    end_t = coverage_end_ns if coverage_end_ns is not None and coverage_end_ns >= last_t else INF
    if last_t < end_t:
        coarse.append((last_t, end_t, state))
        detailed.append((last_t, end_t, raw_state))
    if end_t < INF:
        coarse.append((end_t, INF, "unknown"))
        detailed.append((end_t, INF, "unknown:post_coverage"))

    diag["outgoing_by_raw_state"] = dict(diag["outgoing_by_raw_state"])
    return coarse, detailed, diag


# ---------------------------------------------------------------------------
# Samples & leaf quality
# ---------------------------------------------------------------------------

def classify_sample(
    frames_ids: list[int], symbols: list[list[Any]]
) -> dict[str, Any]:
    """Classify a single ETW sample's leaf and inclusive callers."""
    if not frames_ids:
        return {
            "quality": "unresolved",
            "empty_stack": True,
            "leaf": "empty![unresolved]",
            "named_callers": [],
            "unresolved_leaf_with_named_caller": False,
        }
    frames = [symbols[idx] for idx in frames_ids]
    mod, fn = frames[0][0], frames[0][1]
    if fn:
        quality = "exact"
        leaf = f"{mod}!{fn}"
    elif mod != "unknown":
        quality = "module_only"
        leaf = f"{mod}![unresolved]"
    else:
        quality = "unresolved"
        leaf = "unknown![unresolved]"
    callers = sorted({f"{m}!{f}" for m, f in frames if f})
    return {
        "quality": quality,
        "empty_stack": False,
        "leaf": leaf,
        "named_callers": callers,
        "unresolved_leaf_with_named_caller": (quality != "exact" and len(callers) > 0),
    }


def tabulate_samples_in_intervals(
    samples: list[tuple[int, dict[str, Any]]],
    intervals: list[tuple[int, int]],
) -> dict[str, Any]:
    """Half-open membership `a <= q < b` over sorted disjoint intervals."""
    starts = [a for a, _ in intervals]
    ends = [b for _, b in intervals]
    n_int = len(intervals)

    total = 0
    quality_counts: dict[str, int] = {"exact": 0, "module_only": 0, "unresolved": 0}
    empty_stack_count = 0
    unresolved_leaf_named_caller = 0
    leaf_counts: collections.Counter[str] = collections.Counter()
    exact_leaf_counts: collections.Counter[str] = collections.Counter()
    caller_counts: collections.Counter[str] = collections.Counter()
    matched_timestamps: list[int] = []

    if n_int > 0:
        for q, info in samples:
            idx = bisect.bisect_right(starts, q) - 1
            if idx >= 0 and q < ends[idx]:
                total += 1
                matched_timestamps.append(q)
                qlt = info["quality"]
                quality_counts[qlt] += 1
                if info["empty_stack"]:
                    empty_stack_count += 1
                if info["unresolved_leaf_with_named_caller"]:
                    unresolved_leaf_named_caller += 1
                leaf_counts[info["leaf"]] += 1
                if qlt == "exact":
                    exact_leaf_counts[info["leaf"]] += 1
                for c in info["named_callers"]:
                    caller_counts[c] += 1

    assert sum(quality_counts.values()) == total
    return {
        "samples": total,
        "exact": quality_counts["exact"],
        "module_only": quality_counts["module_only"],
        "unresolved": quality_counts["unresolved"],
        "empty_stack": empty_stack_count,
        "unresolved_leaf_with_named_caller": unresolved_leaf_named_caller,
        "exact_leaves": dict(exact_leaf_counts.most_common()),
        "top_leaves": leaf_counts.most_common(15),
        "top_inclusive_callers": caller_counts.most_common(15),
        "sample_qpc_ns": matched_timestamps,
    }


# ---------------------------------------------------------------------------
# Calibration & GPU/Scope/Gap reconstruction
# ---------------------------------------------------------------------------

def calibrate_clocks(
    t: dict[str, Any],
    scalar_fences: list[dict[str, Any]],
) -> dict[str, Any]:
    """Derive H->Q [v, w] and D->H primary/scalar [l, u] independently."""
    pid, tid = int(t["pid"]), int(t["tid"])
    worker_scopes = [s for s in t["scopes"] if s["pid"] == pid and s["tid"] == tid]
    worker_api = [a for a in t["api"] if a["pid"] == pid and a["tid"] == tid]

    # 1. H -> Q from wp58/* markers
    marker_brackets: dict[str, list[int]] = {}
    for key, (a, b, c, d) in t["markers"].items():
        matches = [s for s in worker_scopes if s["name"] == "wp58/" + key]
        if len(matches) != 1:
            raise ValueError(f"Expected unique scope wp58/{key}, found {len(matches)}")
        row = matches[0]
        lo = max(int(a) - int(row["start"]), int(c) - int(row["end"]))
        hi = min(int(b) - int(row["start"]), int(d) - int(row["end"]))
        if lo > hi:
            raise ValueError(f"Contradictory marker bracket wp58/{key}: [{lo}, {hi}]")
        marker_brackets[key] = [lo, hi]
    v = max(b[0] for b in marker_brackets.values())
    w = min(b[1] for b in marker_brackets.values())
    if v > w:
        raise ValueError(f"Contradictory H->Q marker intersection: [{v}, {w}]")

    # 2. D -> H primary (launch causality + subsequent cudaDeviceSynchronize)
    api_by_corr: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for a in worker_api:
        if a["corr"] is not None:
            api_by_corr[int(a["corr"])].append(a)

    syncs = sorted(
        (int(a["start"]), int(a["end"]))
        for a in worker_api
        if a["name"] == "cudaDeviceSynchronize"
    )
    lows: list[int] = []
    highs: list[int] = []
    for g in t["gpu"]:
        c = g["corr"]
        if c is None or len(api_by_corr.get(int(c), [])) != 1:
            continue
        api_row = api_by_corr[int(c)][0]
        lows.append(int(api_row["start"]) - int(g["start"]))
        idx = bisect.bisect_left(syncs, (int(api_row["end"]), 0))
        if idx < len(syncs):
            highs.append(syncs[idx][1] - int(g["end"]))
    if not lows or not highs:
        raise ValueError("Insufficient causal witnesses for primary D->H calibration")
    d_lo = max(lows) - D_TO_H_MARGIN_NS
    d_hi_primary = min(highs) + D_TO_H_MARGIN_NS
    if d_lo > d_hi_primary:
        raise ValueError(f"Contradictory primary D->H bracket: [{d_lo}, {d_hi_primary}]")

    # 3. D -> H secondary conditional scalar fences (verify strictly against timeline)
    gpu_by_corr = {int(g["corr"]): g for g in t["gpu"] if g["corr"] is not None}
    scalar_uppers: list[int] = []
    for w_idx, row in enumerate(scalar_fences):
        g, cp, sy, sc, it = (row["gpu"], row["copy"], row["sync"], row["scalar"], row["item"])
        assert g["bytes"] == 8, f"scalar witness {w_idx} bytes != 8"
        assert g["correlation"] == cp["correlation"]
        assert g["external"] == cp["external"] == sy["external"] == sc["external"]
        for host_ev in (cp, sy, sc, it):
            assert host_ev["pid"] == pid and host_ev["tid"] == tid
        assert (
            it["start_ns"] <= sc["start_ns"] <= cp["start_ns"] < cp["end_ns"]
            <= sy["start_ns"] < sy["end_ns"] <= sc["end_ns"] <= it["end_ns"]
        ), f"scalar witness {w_idx} nesting violation"
        # Match timeline gpu and api bit-exact
        tg = gpu_by_corr[int(g["correlation"])]
        assert (tg["start"], tg["end"], tg["stream"], tg["name"]) == (
            g["start_ns"], g["end_ns"], g["stream"], g["name"]
        )
        t_cp = api_by_corr[int(cp["correlation"])][0]
        t_sy = api_by_corr[int(sy["correlation"])][0]
        assert (t_cp["start"], t_cp["end"], t_cp["name"]) == (
            cp["start_ns"], cp["end_ns"], cp["name"]
        )
        assert (t_sy["start"], t_sy["end"], t_sy["name"]) == (
            sy["start_ns"], sy["end_ns"], sy["name"]
        )
        # Ensure zero other worker-TID API calls overlap inside scalar/item
        inside_item_apis = [
            a["corr"]
            for a in worker_api
            if a["start"] < it["end_ns"] and a["end"] > it["start_ns"]
        ]
        assert set(inside_item_apis) == {cp["correlation"], sy["correlation"]}, (
            f"unexpected APIs inside scalar item: {inside_item_apis}"
        )
        scalar_uppers.append(int(sy["end_ns"]) - int(g["end_ns"]) + D_TO_H_MARGIN_NS)

    d_hi_scalar = min(d_hi_primary, *scalar_uppers)
    if d_lo > d_hi_scalar:
        raise ValueError(f"Contradictory scalar D->H bracket: [{d_lo}, {d_hi_scalar}]")

    return {
        "h_to_q_ns": [v, w],
        "h_to_q_width_ns": w - v,
        "marker_brackets_ns": marker_brackets,
        "d_to_h_primary_ns": [d_lo, d_hi_primary],
        "d_to_h_scalar_ns": [d_lo, d_hi_scalar],
        "scalar_witness_uppers_ns": scalar_uppers,
    }


def classify_api_scope(
    a_start: int,
    a_end: int,
    wp55_scopes: list[dict[str, Any]],
) -> dict[str, Any]:
    """Classify unique smallest enclosing `wp55/*` scope via strict inclusion."""
    if a_start == a_end:
        enc = [s for s in wp55_scopes if s["start"] <= a_start < s["end"]]
    else:
        enc = [s for s in wp55_scopes if s["start"] <= a_start and a_end <= s["end"]]
    if not enc:
        return {
            "label": "outside",
            "occ_id": None,
            "scope_path": "outside",
            "mlp_stratum": "",
            "enclosing_count": 0,
            "ambiguous": False,
        }
    active = [(s["start"], s["end"], s["name"], s["occ_id"]) for s in enc]
    lbl, occ = pick_strict_innermost(active)
    if lbl == "ambiguous":
        return {
            "label": "ambiguous",
            "occ_id": None,
            "scope_path": "ambiguous",
            "mlp_stratum": "",
            "enclosing_count": len(enc),
            "ambiguous": True,
        }
    # Order enclosing scopes outermost -> innermost (by start asc, end desc)
    ordered = sorted(enc, key=lambda s: (s["start"], -s["end"], s["occ_id"]))
    # Verify chain nesting for clean scope_path
    chain_ok = all(
        x["start"] <= y["start"] and y["end"] <= x["end"]
        for x, y in zip(ordered, ordered[1:])
    )
    path = " > ".join(s["name"] for s in ordered) if chain_ok else "ambiguous_chain"
    mlp_stratum = ""
    if lbl == "wp55/mlp":
        parent_name = ordered[-2]["name"] if len(ordered) >= 2 else "<ROOT>"
        if parent_name == "wp55/decoder_layer":
            mlp_stratum = "dense_layer0"
        elif parent_name == "wp55/moe":
            mlp_stratum = "moe_shared"
        elif parent_name == "wp55/moe_infer":
            mlp_stratum = "moe_routed"
        else:
            mlp_stratum = f"other:{parent_name}"
    return {
        "label": lbl,
        "occ_id": occ,
        "scope_path": path,
        "mlp_stratum": mlp_stratum,
        "enclosing_count": len(enc),
        "ambiguous": False,
    }


def build_gaps_and_check_admission(
    t: dict[str, Any],
    first_decode_forward: int = 201,
    strict_disjoint_admission: bool = True,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Verify admission invariants, merge/validate GPU islands, compute suffix mins,
    and build all interior gaps with full correlation/forward/scope/layer metadata."""
    pid, tid = int(t["pid"]), int(t["tid"])
    if int(t.get("etl_lost", 0)) != 0:
        raise ValueError(f"ETW lost events != 0: {t.get('etl_lost')}")

    gpu_raw = list(t["gpu"])
    if not gpu_raw:
        raise ValueError("No GPU activities")
    dcs = {(g["device"], g["context"], g["stream"]) for g in gpu_raw}
    if strict_disjoint_admission and len(dcs) != 1:
        raise ValueError(f"Multiple (device, context, stream): {dcs}")
    for g in gpu_raw:
        if int(g["start"]) >= int(g["end"]):
            raise ValueError(f"Non-positive GPU activity: {g}")

    gpu = sorted(gpu_raw, key=lambda g: (int(g["start"]), int(g["end"]), int(g["corr"] or -1)))

    # Unique worker PID/TID API lookup
    api_by_corr: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for a in t["api"]:
        if a["pid"] == pid and a["tid"] == tid and a["corr"] is not None:
            api_by_corr[int(a["corr"])].append(a)

    def unique_issuer(g: dict[str, Any]) -> dict[str, Any] | None:
        c = g.get("corr")
        if c is None:
            return None
        rows = api_by_corr.get(int(c), [])
        return rows[0] if len(rows) == 1 else None

    # Build GPU islands (merge touching/overlapping; fail admission if strict and any overlap/touch)
    overlaps = 0
    touches = 0
    competing_first_starts = 0
    islands: list[dict[str, Any]] = []
    for g in gpu:
        gs, ge = int(g["start"]), int(g["end"])
        if not islands or gs > islands[-1]["end"]:
            islands.append({
                "index": len(islands),
                "start": gs,
                "end": ge,
                "first_acts": [g],
                "last_acts": [g],
                "acts": [g],
            })
        else:
            if gs == islands[-1]["end"]:
                touches += 1
            else:
                overlaps += 1
            isl = islands[-1]
            isl["acts"].append(g)
            if gs == isl["start"]:
                isl["first_acts"].append(g)
                competing_first_starts += 1
            if ge > isl["end"]:
                isl["end"] = ge
                isl["last_acts"] = [g]
            elif ge == isl["end"]:
                isl["last_acts"].append(g)

    if strict_disjoint_admission:
        if overlaps > 0 or touches > 0 or competing_first_starts > 0:
            raise ValueError(
                f"Admission failed: overlaps={overlaps}, touches={touches}, "
                f"competing_first_starts={competing_first_starts}"
            )

    # Compute suffix minimums over all GPU activities `j` with `d_j.start >= s`
    # Group activities by start timestamp (since multiple activities could share `d_j.start` in general)
    suffix_by_start: dict[int, tuple[int | None, list[int], bool]] = {}
    cur_min_a: int | None = None
    cur_min_corrs: list[int] = []
    missing_any = False

    # Process distinct start timestamps in descending order
    by_start: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for g in gpu:
        by_start[int(g["start"])].append(g)
    for st in sorted(by_start.keys(), reverse=True):
        for g in by_start[st]:
            iss = unique_issuer(g)
            if iss is None:
                missing_any = True
            else:
                a_st = int(iss["start"])
                corr = int(g["corr"])
                if cur_min_a is None or a_st < cur_min_a:
                    cur_min_a = a_st
                    cur_min_corrs = [corr]
                elif a_st == cur_min_a:
                    cur_min_corrs.append(corr)
        suffix_by_start[st] = (
            None if missing_any else cur_min_a,
            [] if missing_any else sorted(cur_min_corrs),
            missing_any,
        )

    if strict_disjoint_admission and missing_any:
        raise ValueError("Admission failed: missing suffix GPU->API correlation")

    # Prepare wp55/* native scopes (explicitly exclude wp58/* markers)
    wp55_scopes: list[dict[str, Any]] = []
    for idx, s in enumerate(
        sorted(
            (s for s in t["scopes"] if s["pid"] == pid and s["tid"] == tid and s["name"].startswith("wp55/")),
            key=lambda r: (int(r["start"]), -int(r["end"]), r["name"]),
        )
    ):
        wp55_scopes.append({
            "occ_id": idx,
            "name": s["name"],
            "start": int(s["start"]),
            "end": int(s["end"]),
        })

    # Bind chronological wp55/model_forward scopes -> 201, 202, ...
    mf_scopes = sorted(
        (s for s in wp55_scopes if s["name"] == "wp55/model_forward"),
        key=lambda s: s["start"],
    )
    forward_ranges = [
        (first_decode_forward + i, s["start"], s["end"])
        for i, s in enumerate(mf_scopes)
    ]

    # Bind chronological wp55/decoder_layer scopes within each forward -> 0..11
    dl_scopes = sorted(
        (s for s in wp55_scopes if s["name"] == "wp55/decoder_layer"),
        key=lambda s: s["start"],
    )
    dl_by_fwd: dict[int, list[tuple[int, int, int]]] = collections.defaultdict(list)
    for dl in dl_scopes:
        for fid, f0, f1 in forward_ranges:
            if f0 <= dl["start"] and dl["end"] <= f1:
                dl_by_fwd[fid].append((len(dl_by_fwd[fid]), dl["start"], dl["end"]))
                break

    def resolve_forward(a0: int, a1: int) -> str | int:
        hits = [fid for fid, f0, f1 in forward_ranges if f0 <= a0 and a1 <= f1]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return "ambiguous"
        # Check partial straddle
        if any(a0 < f1 and a1 > f0 for _, f0, f1 in forward_ranges):
            return "ambiguous"
        if not forward_ranges:
            return "outside"
        if a1 <= forward_ranges[0][1]:
            return f"outside_before_{forward_ranges[0][0]}"
        for (fid, _, f1), (nfid, nf0, _) in zip(forward_ranges, forward_ranges[1:]):
            if f1 <= a0 and a1 <= nf0:
                return f"outside_between_{fid}_{nfid}"
        return f"outside_after_{forward_ranges[-1][0]}"

    def resolve_layer(fid: str | int, a0: int, a1: int) -> int | None:
        if not isinstance(fid, int):
            return None
        for lidx, l0, l1 in dl_by_fwd.get(fid, []):
            if l0 <= a0 and a1 <= l1:
                return lidx
        return None

    gaps: list[dict[str, Any]] = []
    for g_idx, (left, right) in enumerate(zip(islands, islands[1:])):
        e_ns = left["end"]
        s_ns = right["start"]
        gap_dur = s_ns - e_ns
        assert gap_dur > 0

        f_ns, earliest_corrs, suffix_missing = suffix_by_start[s_ns]

        # Resolve unique successor issuer
        succ_first = right["first_acts"]
        succ_issuers = [unique_issuer(g) for g in succ_first]
        if len(succ_first) == 1 and succ_issuers[0] is not None:
            succ_g = succ_first[0]
            succ_api = succ_issuers[0]
            a_ns = int(succ_api["start"])
            b_ns = int(succ_api["end"])
            sc_info = classify_api_scope(a_ns, b_ns, wp55_scopes)
            succ_fwd = resolve_forward(a_ns, b_ns)
            layer_idx = resolve_layer(succ_fwd, a_ns, b_ns)
            succ_resolved = True
            succ_corrs = [int(succ_g["corr"])]
            succ_name = succ_g["name"]
            succ_api_name = succ_api["name"]
        else:
            a_ns = None
            b_ns = None
            sc_info = {
                "label": "unresolved",
                "occ_id": None,
                "scope_path": "unresolved",
                "mlp_stratum": "",
                "enclosing_count": 0,
                "ambiguous": True,
            }
            succ_fwd = "unresolved"
            layer_idx = None
            succ_resolved = False
            succ_corrs = [int(g["corr"]) for g in succ_first if g.get("corr") is not None]
            succ_name = "|".join(g["name"] for g in succ_first)
            succ_api_name = "unresolved"

        # Predecessor metadata
        pred_last = left["last_acts"]
        pred_corrs = [int(g["corr"]) for g in pred_last if g.get("corr") is not None]
        pred_issuers = [unique_issuer(g) for g in pred_last]
        if len(pred_last) == 1 and pred_issuers[0] is not None:
            pred_fwd = resolve_forward(int(pred_issuers[0]["start"]), int(pred_issuers[0]["end"]))
            pred_name = pred_last[0]["name"]
        else:
            pred_fwd = "unresolved"
            pred_name = "|".join(g["name"] for g in pred_last)

        gaps.append({
            "gap_index": g_idx,
            "stream": right["first_acts"][0]["stream"],
            "device": right["first_acts"][0]["device"],
            "context": right["first_acts"][0]["context"],
            "pred_island_index": left["index"],
            "succ_island_index": right["index"],
            "pred_corrs": pred_corrs,
            "succ_corrs": succ_corrs,
            "earliest_future_corrs": earliest_corrs,
            "earliest_future_tie_count": len(earliest_corrs),
            "pred_name": pred_name,
            "succ_name": succ_name,
            "succ_api_name": succ_api_name,
            "e_ns": e_ns,
            "s_ns": s_ns,
            "gap_dur_ns": gap_dur,
            "a_ns": a_ns,
            "b_ns": b_ns,
            "f_ns": f_ns,
            "suffix_missing": suffix_missing,
            "succ_resolved": succ_resolved,
            "is_out_of_order_issue": (
                succ_resolved and (not suffix_missing) and a_ns is not None and f_ns is not None and a_ns > f_ns
            ),
            "scope_label": sc_info["label"],
            "scope_occ_id": sc_info["occ_id"],
            "scope_path": sc_info["scope_path"],
            "mlp_stratum": sc_info["mlp_stratum"],
            "succ_forward": succ_fwd,
            "pred_forward": pred_fwd,
            "decoder_layer_idx": layer_idx,
        })

    admission = {
        "pid": pid,
        "tid": tid,
        "etl_lost": int(t.get("etl_lost", 0)),
        "gpu_activities": len(gpu),
        "islands": len(islands),
        "gaps": len(gaps),
        "overlaps": overlaps,
        "touches": touches,
        "competing_first_starts": competing_first_starts,
        "suffix_missing_any": missing_any,
        "device_context_stream": sorted(list(dcs)),
        "forward_ranges_ns": {str(fid): [f0, f1] for fid, f0, f1 in forward_ranges},
        "total_gap_ns": sum(g["gap_dur_ns"] for g in gaps),
        "out_of_order_issue_gaps": sum(1 for g in gaps if g["is_out_of_order_issue"]),
    }
    return gaps, admission


# ---------------------------------------------------------------------------
# Core evaluation engine for a given (d_lo, d_hi) and (v, w)
# ---------------------------------------------------------------------------

def compute_gap_intervals(
    gap: dict[str, Any],
    d_lo: int,
    d_hi: int,
    v: int,
    w: int,
) -> dict[str, Any]:
    """Compute L_i, C_i, and B_i(tau) for one gap under (d_lo, d_hi, v, w)."""
    e_ns, s_ns = gap["e_ns"], gap["s_ns"]
    a_ns, f_ns = gap["a_ns"], gap["f_ns"]
    if gap["suffix_missing"] or f_ns is None:
        return {
            "L_ns": None,
            "C_start_ns": None,
            "C_end_ns": None,
            "C_len_ns": 0,
            "C_interval": None,
            "B": {h: {"start_ns": None, "end_ns": None, "len_ns": 0, "interval": None} for h in HORIZONS_US},
        }
    L_ns = max(0, min(s_ns - e_ns, f_ns - e_ns - d_hi))
    c_lo = e_ns + d_hi + w
    c_hi = min(s_ns + d_lo, f_ns) + v
    c_len = max(0, c_hi - c_lo)
    c_int = (c_lo, c_hi) if c_len > 0 else None
    assert c_len <= L_ns, f"Mathematical invariant violated: |C|={c_len} > L={L_ns}"

    b_map: dict[int, dict[str, Any]] = {}
    for h_us in HORIZONS_US:
        tau_ns = h_us * 1000
        if not gap["succ_resolved"] or a_ns is None or c_int is None:
            b_map[h_us] = {"start_ns": None, "end_ns": None, "len_ns": 0, "interval": None}
            continue
        t_lo = a_ns - tau_ns + w
        t_hi = a_ns + v
        b_lo = max(c_lo, t_lo)
        b_hi = min(c_hi, t_hi)
        b_len = max(0, b_hi - b_lo)
        b_map[h_us] = {
            "start_ns": b_lo if b_len > 0 else None,
            "end_ns": b_hi if b_len > 0 else None,
            "raw_start_ns": b_lo,
            "raw_end_ns": b_hi,
            "len_ns": b_len,
            "interval": (b_lo, b_hi) if b_len > 0 else None,
        }
    # Assert horizon monotonicity B(25) <= B(100) <= B(250) <= C
    assert b_map[25]["len_ns"] <= b_map[100]["len_ns"] <= b_map[250]["len_ns"] <= c_len
    return {
        "L_ns": L_ns,
        "C_start_ns": c_lo if c_len > 0 else None,
        "C_end_ns": c_hi if c_len > 0 else None,
        "C_raw_start_ns": c_lo,
        "C_raw_end_ns": c_hi,
        "C_len_ns": c_len,
        "C_interval": c_int,
        "B": b_map,
    }


def evaluate_window_set(
    target_label: str,
    window_intervals: list[tuple[int, int]],
    host_core_intervals: list[tuple[int, int]],
    host_outer_intervals: list[tuple[int, int]],
    sched_coarse: list[tuple[int, int, str]],
    sched_detailed: list[tuple[int, int, str]],
    scope_qpc_merged: list[tuple[int, int, str]],
    scope_qpc_indiv: list[tuple[int, int, str]],
    api_qpc_merged: list[tuple[int, int, str]],
    api_qpc_indiv: list[tuple[int, int, str]],
    api_any_qpc: list[tuple[int, int, str]],
    host_scope_target_spans: list[tuple[int, int]],
    host_outside_api_spans: list[tuple[int, int]],
    samples: list[tuple[int, dict[str, Any]]],
    v: int,
    w: int,
    compute_shift_diag: bool = True,
) -> dict[str, Any]:
    """Evaluate scheduler states, API/scope partitions, direct J intersection,
    exact conservation checks, sample/leaf populations, and optional shift-invariant diagnostic."""
    W = normalize_intervals(window_intervals)
    W_ns = total_len(W)
    assert W_ns == sum(b - a for a, b in window_intervals), "Target intervals must be disjoint"

    # 1. Scheduler partition on W
    sched_totals, sched_pieces = intersect_labeled(W, sched_coarse)
    sched_det_totals, _ = intersect_labeled(W, sched_detailed)
    running_ns = sched_totals.get("running", 0)
    ready_ns = sched_totals.get("ready", 0)
    waiting_ns = sched_totals.get("waiting", 0)
    unknown_ns = sched_totals.get("unknown", 0)
    assert running_ns + ready_ns + waiting_ns + unknown_ns == W_ns, "Scheduler closure failed"

    W_running = normalize_intervals(sched_pieces.get("running", []))
    assert total_len(W_running) == running_ns

    # 2. API partition on W_running (merged labels, individual occurrences, and inside_any_api)
    api_m_totals, api_m_pieces = intersect_labeled(W_running, api_qpc_merged)
    api_i_totals, api_i_pieces = intersect_labeled(W_running, api_qpc_indiv)
    api_any_totals, _ = intersect_labeled(W_running, api_any_qpc)
    assert sum(api_m_totals.values()) == running_ns, "API merged partition closure failed"
    assert sum(api_i_totals.values()) == running_ns, "API indiv partition closure failed"
    assert sum(api_any_totals.values()) == running_ns, "API any partition closure failed"
    assert api_m_totals.get("outside_recording", 0) == 0, "Window fell outside recording span!"

    A_outside_m = normalize_intervals(api_m_pieces.get("outside_api", []))
    A_outside_i = normalize_intervals(api_i_pieces.get("outside_api", []))
    assert A_outside_m == A_outside_i, "Outside-API spans should match across merged/indiv API modes"

    # 3. Native scope partition on W_running (merged labels vs individual occurrences)
    sc_m_totals, sc_m_pieces = intersect_labeled(W_running, scope_qpc_merged)
    sc_i_totals, sc_i_pieces = intersect_labeled(W_running, scope_qpc_indiv)
    assert sum(sc_m_totals.values()) == running_ns, "Scope merged partition closure failed"
    assert sum(sc_i_totals.values()) == running_ns, "Scope indiv partition closure failed"
    assert sc_m_totals.get("outside_recording", 0) == 0

    N_k_m = normalize_intervals(sc_m_pieces.get(target_label, []))
    N_k_i = normalize_intervals(sc_i_pieces.get(target_label, []))

    # 4. Direct triple intersection J_k = W cap S_running cap N_k cap A_outside
    J_m = intersect_intervals(N_k_m, A_outside_m)
    J_i = intersect_intervals(N_k_i, A_outside_i)
    J_m_ns = total_len(J_m)
    J_i_ns = total_len(J_i)

    # Proposition 3 overlap sanity check
    out_api_ns = api_m_totals.get("outside_api", 0)
    match_sc_m_ns = sc_m_totals.get(target_label, 0)
    match_sc_i_ns = sc_i_totals.get(target_label, 0)
    assert max(0, match_sc_m_ns + out_api_ns - running_ns) <= J_m_ns <= min(match_sc_m_ns, out_api_ns)
    assert max(0, match_sc_i_ns + out_api_ns - running_ns) <= J_i_ns <= min(match_sc_i_ns, out_api_ns)
    assert J_i_ns <= J_m_ns

    # 5. Samples across all 3 populations: W, W cap Running, J (merged + indiv)
    samp_W = tabulate_samples_in_intervals(samples, W)
    samp_W_run = tabulate_samples_in_intervals(samples, W_running)
    samp_J_m = tabulate_samples_in_intervals(samples, J_m)
    samp_J_i = tabulate_samples_in_intervals(samples, J_i)

    # 6. Optional diagnostic: shift-invariant host-joined duration bound & outer hull
    diag_estimands: dict[str, Any] = {}
    if compute_shift_diag:
        # Host-clock triple intersection M_k^(H) = host_core cap N_k^(H) cap A_outside^(H)
        host_core_norm = normalize_intervals(host_core_intervals)
        M_host = intersect_intervals(
            intersect_intervals(host_core_norm, host_scope_target_spans),
            host_outside_api_spans,
        )
        # Running intervals of the whole trace
        all_running = [(a, b) for a, b, lbl in sched_coarse if lbl == "running"]
        shift_min_ns = shift_invariant_min_overlap(M_host, all_running, v, w)

        # Outer hull J_outer = union_{delta, eta} J_true(delta, eta)
        # Upper-bounded by dilating (host_outer cap N_k^(H) cap A_outside^(H)) into QPC and intersecting S_running
        host_outer_norm = normalize_intervals(host_outer_intervals)
        M_outer_host = intersect_intervals(
            intersect_intervals(host_outer_norm, host_scope_target_spans),
            host_outside_api_spans,
        )
        dilated_outer = normalize_intervals([
            d for a, b in M_outer_host if (d := dilate_span(a, b, v, w)) is not None
        ])
        J_outer_qpc = intersect_intervals(dilated_outer, all_running)
        J_outer_ns = total_len(J_outer_qpc)
        assert J_m_ns <= shift_min_ns <= J_outer_ns, (
            f"Estimand ordering violated: J={J_m_ns}, shift_min={shift_min_ns}, outer={J_outer_ns}"
        )
        diag_estimands = {
            "host_M_core_ns": total_len(M_host),
            "shift_invariant_min_J_ns": shift_min_ns,
            "outer_hull_J_ns": J_outer_ns,
            "erosion_gap_shift_minus_J_ns": shift_min_ns - J_m_ns,
            "clock_uncertainty_hull_minus_J_ns": J_outer_ns - J_m_ns,
        }

    return {
        "W_ns": W_ns,
        "scheduler_ns": {
            "running": running_ns,
            "ready": ready_ns,
            "waiting": waiting_ns,
            "unknown": unknown_ns,
            "unknown_breakdown": {
                k: val for k, val in sorted(sched_det_totals.items()) if k.startswith("unknown:")
            },
        },
        "running_api_merged_ns": {
            "outside_api": out_api_ns,
            "cudaLaunchKernel": api_m_totals.get("cudaLaunchKernel", 0),
            "inside_any_api": api_any_totals.get("inside_any_api", 0),
            "uncertain_edge": api_m_totals.get("uncertain_edge", 0),
            "ambiguous": api_m_totals.get("ambiguous", 0),
            "by_label": dict(sorted(api_m_totals.items())),
        },
        "running_api_indiv_ns": {
            "outside_api": api_i_totals.get("outside_api", 0),
            "cudaLaunchKernel": api_i_totals.get("cudaLaunchKernel", 0),
            "uncertain_edge": api_i_totals.get("uncertain_edge", 0),
            "by_label": dict(sorted(api_i_totals.items())),
        },
        "running_scope_merged_ns": {
            "matching_target": match_sc_m_ns,
            "uncertain_edge": sc_m_totals.get("uncertain_edge", 0),
            "ambiguous": sc_m_totals.get("ambiguous", 0),
            "by_label": dict(sorted(sc_m_totals.items())),
        },
        "running_scope_indiv_ns": {
            "matching_target": match_sc_i_ns,
            "uncertain_edge": sc_i_totals.get("uncertain_edge", 0),
            "ambiguous": sc_i_totals.get("ambiguous", 0),
            "by_label": dict(sorted(sc_i_totals.items())),
        },
        "J_merged_ns": J_m_ns,
        "J_indiv_ns": J_i_ns,
        "J_merged_minus_indiv_ns": J_m_ns - J_i_ns,
        "samples_W": samp_W,
        "samples_W_running": samp_W_run,
        "samples_J_merged": samp_J_m,
        "samples_J_indiv": samp_J_i,
        "diagnostic_estimands": diag_estimands,
    }


def run_trace_analysis(
    t: dict[str, Any],
    scalar_fences: list[dict[str, Any]],
    first_decode_forward: int = 201,
    coverage_end_ns: int | None = None,
    host_shift_extra_ns: int = 0,
    emit_per_gap_rows: bool = True,
    compute_shift_diag: bool = True,
) -> dict[str, Any]:
    """Run complete WP-0059 reconstruction for a fixed host-shift inflation."""
    pid, tid = int(t["pid"]), int(t["tid"])
    cal = calibrate_clocks(t, scalar_fences)
    v_base, w_base = cal["h_to_q_ns"]
    v = v_base - host_shift_extra_ns
    w = w_base + host_shift_extra_ns

    gaps, admission = build_gaps_and_check_admission(
        t, first_decode_forward=first_decode_forward, strict_disjoint_admission=True
    )

    # Build recording window on host clock H (bounds outside_api / outside_scope)
    worker_all_scopes = [s for s in t["scopes"] if s["pid"] == pid and s["tid"] == tid]
    worker_wp55_scopes = [s for s in worker_all_scopes if s["name"].startswith("wp55/")]
    worker_api_all = [a for a in t["api"] if a["pid"] == pid and a["tid"] == tid]
    zero_dur_apis = [a for a in worker_api_all if int(a["start"]) >= int(a["end"])]
    worker_api_pos = [a for a in worker_api_all if int(a["start"]) < int(a["end"])]

    rec_start = min(
        min(int(s["start"]) for s in worker_all_scopes),
        min(int(a["start"]) for a in worker_api_pos),
    )
    rec_end = max(
        max(int(s["end"]) for s in worker_all_scopes),
        max(int(a["end"]) for a in worker_api_pos),
    )

    # Host-clock partitions: wp55/* native scopes (excluding wp58/* markers)
    scope_tuples = [
        (int(s["start"]), int(s["end"]), s["name"], idx)
        for idx, s in enumerate(
            sorted(worker_wp55_scopes, key=lambda r: (int(r["start"]), -int(r["end"]), r["name"]))
        )
    ]
    elem_scope = build_host_partition(scope_tuples, rec_start, rec_end, outside_label="outside")
    merged_scope_lbl = merge_host_partition(elem_scope, by_occurrence=False)
    merged_scope_occ = merge_host_partition(elem_scope, by_occurrence=True)
    scope_qpc_merged = project_host_partition_to_qpc(merged_scope_lbl, rec_start, rec_end, v, w)
    scope_qpc_indiv = project_host_partition_to_qpc(merged_scope_occ, rec_start, rec_end, v, w)

    # Host-clock partitions: recorded CUDA APIs (empty APIs discarded)
    api_tuples = [
        (int(a["start"]), int(a["end"]), a["name"], int(a["corr"]) if a["corr"] is not None else -(idx + 1))
        for idx, a in enumerate(worker_api_pos)
    ]
    elem_api = build_host_partition(api_tuples, rec_start, rec_end, outside_label="outside_api")
    merged_api_lbl = merge_host_partition(elem_api, by_occurrence=False)
    merged_api_occ = merge_host_partition(elem_api, by_occurrence=True)
    api_qpc_merged = project_host_partition_to_qpc(merged_api_lbl, rec_start, rec_end, v, w)
    api_qpc_indiv = project_host_partition_to_qpc(merged_api_occ, rec_start, rec_end, v, w)

    # Also merged "inside_any_api" vs "outside_api" partition
    api_any_tuples = [(a, b, "inside_any_api", occ) for a, b, _, occ in api_tuples]
    elem_api_any = build_host_partition(api_any_tuples, rec_start, rec_end, outside_label="outside_api")
    merged_api_any = merge_host_partition(elem_api_any, by_occurrence=False)
    api_any_qpc = project_host_partition_to_qpc(merged_api_any, rec_start, rec_end, v, w)

    # Precompute host-clock target scope spans and outside-API spans for shift-invariant diagnostics
    host_scope_by_target = {
        lbl: normalize_intervals([(a, b) for a, b, l in merged_scope_lbl if l == lbl])
        for lbl in TARGET_LABELS
    }
    host_outside_api = normalize_intervals(
        [(a, b) for a, b, l in merged_api_lbl if l == "outside_api"]
    )

    # Scheduler state machine
    sched_coarse, sched_detailed, sched_diag = build_scheduler_partition(
        t["events"], coverage_end_ns=coverage_end_ns
    )

    # Pre-classify all samples
    symbols = t["symbols"]
    samples = sorted(
        (int(row[0]), classify_sample(row[2], symbols))
        for row in t["events"]
        if row[1] == "sample"
    )

    calibrations = {
        "primary": cal["d_to_h_primary_ns"],
        "scalar": cal["d_to_h_scalar_ns"],
    }

    global_by_cal: dict[str, Any] = {}
    cells_24: dict[str, Any] = {}
    pooled_by_cal_target_horizon: dict[str, Any] = {}
    full_C_by_cal_target: dict[str, Any] = {}
    mlp_strata_by_cal: dict[str, Any] = {}
    layer_breakdown_by_cal: dict[str, Any] = {}
    target_rows_3624: list[dict[str, Any]] = []
    target_attr_rows: list[dict[str, Any]] = []

    for cal_name, (d_lo, d_hi) in calibrations.items():
        # Compute L, C, B for all 6,973 gaps
        per_gap_calc: list[dict[str, Any]] = []
        scope_L_totals: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0, 0, 0])
        for gap in gaps:
            calc = compute_gap_intervals(gap, d_lo, d_hi, v, w)
            per_gap_calc.append(calc)
            sl = gap["scope_label"]
            rec = scope_L_totals[sl]
            rec[0] += 1  # total gaps
            if calc["L_ns"] and calc["L_ns"] > 0:
                rec[1] += 1  # L > 0 gaps
                rec[2] += calc["L_ns"]
            rec[3] += gap["gap_dur_ns"]

        global_L_sum = sum(c["L_ns"] for c in per_gap_calc if c["L_ns"] is not None)
        global_by_cal[cal_name] = {
            "d_to_h_ns": [d_lo, d_hi],
            "h_to_q_ns": [v, w],
            "total_gaps": len(gaps),
            "sum_L_ns": global_L_sum,
            "by_successor_scope": {
                k: {
                    "gaps_total": val[0],
                    "gaps_L_pos": val[1],
                    "sum_L_ns": val[2],
                    "sum_full_gap_ns": val[3],
                }
                for k, val in sorted(scope_L_totals.items(), key=lambda kv: -kv[1][2])
            },
        }

        # Filter target gaps (wp55/mlp and wp55/router_qk)
        target_pairs = [
            (gap, calc)
            for gap, calc in zip(gaps, per_gap_calc)
            if gap["scope_label"] in TARGET_LABELS
        ]

        # Helper to evaluate any subset of target_pairs on a given window ('C' or horizon in us)
        def eval_subset(
            subset: list[tuple[dict[str, Any], dict[str, Any]]],
            target_lbl: str,
            window_key: str | int,
            do_diag: bool = compute_shift_diag,
        ) -> dict[str, Any]:
            win_ints: list[tuple[int, int]] = []
            host_core_ints: list[tuple[int, int]] = []
            host_outer_ints: list[tuple[int, int]] = []
            for gap, calc in subset:
                e_ns, s_ns, a_ns, f_ns = gap["e_ns"], gap["s_ns"], gap["a_ns"], gap["f_ns"]
                if window_key == "C":
                    iv = calc["C_interval"]
                    hc0, hc1 = e_ns + d_hi, min(s_ns + d_lo, f_ns)
                    ho0, ho1 = e_ns + d_lo, min(s_ns + d_hi, f_ns)
                else:
                    tau_ns = int(window_key) * 1000
                    iv = calc["B"][int(window_key)]["interval"]
                    hc0 = max(e_ns + d_hi, a_ns - tau_ns)
                    hc1 = min(s_ns + d_lo, f_ns, a_ns)
                    ho0 = max(e_ns + d_lo, a_ns - tau_ns)
                    ho1 = min(s_ns + d_hi, f_ns, a_ns)
                if iv is not None:
                    win_ints.append(iv)
                if hc0 < hc1:
                    host_core_ints.append((hc0, hc1))
                if ho0 < ho1:
                    host_outer_ints.append((ho0, ho1))

            res = evaluate_window_set(
                target_label=target_lbl,
                window_intervals=win_ints,
                host_core_intervals=host_core_ints,
                host_outer_intervals=host_outer_ints,
                sched_coarse=sched_coarse,
                sched_detailed=sched_detailed,
                scope_qpc_merged=scope_qpc_merged,
                scope_qpc_indiv=scope_qpc_indiv,
                api_qpc_merged=api_qpc_merged,
                api_qpc_indiv=api_qpc_indiv,
                api_any_qpc=api_any_qpc,
                host_scope_target_spans=host_scope_by_target[target_lbl],
                host_outside_api_spans=host_outside_api,
                samples=samples,
                v=v,
                w=w,
                compute_shift_diag=do_diag,
            )
            res["denominators"] = {
                "gaps_total": len(subset),
                "gaps_L_pos": sum(1 for _, c in subset if c["L_ns"] and c["L_ns"] > 0),
                "gaps_C_nonempty": sum(1 for _, c in subset if c["C_len_ns"] > 0),
                "gaps_W_nonempty": len(win_ints),
                "gaps_W_empty": len(subset) - len(win_ints),
                "sum_full_gap_ns": sum(g["gap_dur_ns"] for g, _ in subset),
                "sum_L_ns": sum(c["L_ns"] for _, c in subset if c["L_ns"] is not None),
            }
            return res

        # 1. All 24 (cal x forward x target x horizon) + pooled + full C
        forwards = sorted({
            g["succ_forward"] for g, _ in target_pairs if isinstance(g["succ_forward"], int)
        })
        for target_lbl in TARGET_LABELS:
            t_all = [(g, c) for g, c in target_pairs if g["scope_label"] == target_lbl]
            # Full C pooled & per-forward
            full_C_by_cal_target[f"{cal_name}|{target_lbl}|pooled"] = eval_subset(t_all, target_lbl, "C")
            for fwd in forwards:
                t_fwd = [(g, c) for g, c in t_all if g["succ_forward"] == fwd]
                full_C_by_cal_target[f"{cal_name}|{target_lbl}|fwd_{fwd}"] = eval_subset(t_fwd, target_lbl, "C")

            # Horizons 25/100/250 us: per-forward (24 cells) + pooled
            for h_us in HORIZONS_US:
                pooled_res = eval_subset(t_all, target_lbl, h_us)
                pooled_by_cal_target_horizon[f"{cal_name}|{target_lbl}|{h_us}us|pooled"] = pooled_res
                fwd_W_sum = 0
                fwd_J_sum = 0
                fwd_run_sum = 0
                fwd_wait_sum = 0
                for fwd in forwards:
                    t_fwd = [(g, c) for g, c in t_all if g["succ_forward"] == fwd]
                    cell_res = eval_subset(t_fwd, target_lbl, h_us)
                    cells_24[f"{cal_name}|{target_lbl}|fwd_{fwd}|{h_us}us"] = cell_res
                    fwd_W_sum += cell_res["W_ns"]
                    fwd_J_sum += cell_res["J_merged_ns"]
                    fwd_run_sum += cell_res["scheduler_ns"]["running"]
                    fwd_wait_sum += cell_res["scheduler_ns"]["waiting"]
                # Verify exact additive closure across forwards 201 + 202 == pooled
                assert fwd_W_sum == pooled_res["W_ns"]
                assert fwd_J_sum == pooled_res["J_merged_ns"]
                assert fwd_run_sum == pooled_res["scheduler_ns"]["running"]
                assert fwd_wait_sum == pooled_res["scheduler_ns"]["waiting"]

        # 2. MLP caller/MoE/expert strata (dense_layer0, moe_shared, moe_routed)
        mlp_all = [(g, c) for g, c in target_pairs if g["scope_label"] == "wp55/mlp"]
        strata_names = sorted({g["mlp_stratum"] for g, _ in mlp_all})
        mlp_strata_by_cal[cal_name] = {}
        for wk in ("C", 25, 100, 250):
            wk_lbl = "C" if wk == "C" else f"{wk}us"
            s_out: dict[str, Any] = {}
            sum_w = sum_j = 0
            for st_name in strata_names:
                sub = [(g, c) for g, c in mlp_all if g["mlp_stratum"] == st_name]
                r = eval_subset(sub, "wp55/mlp", wk, do_diag=False)
                s_out[st_name] = r
                sum_w += r["W_ns"]
                sum_j += r["J_merged_ns"]
            ref_key = (
                f"{cal_name}|wp55/mlp|pooled"
                if wk == "C"
                else f"{cal_name}|wp55/mlp|{wk}us|pooled"
            )
            ref = full_C_by_cal_target[ref_key] if wk == "C" else pooled_by_cal_target_horizon[ref_key]
            assert sum_w == ref["W_ns"] and sum_j == ref["J_merged_ns"]
            mlp_strata_by_cal[cal_name][wk_lbl] = s_out

        # 3. Per-decoder-layer breakdown at 100us and C (for both targets)
        layer_breakdown_by_cal[cal_name] = {}
        for target_lbl in TARGET_LABELS:
            t_all = [(g, c) for g, c in target_pairs if g["scope_label"] == target_lbl]
            by_fl: dict[str, Any] = {}
            for fwd in forwards:
                for lidx in range(12):
                    sub = [
                        (g, c)
                        for g, c in t_all
                        if g["succ_forward"] == fwd and g["decoder_layer_idx"] == lidx
                    ]
                    if sub:
                        r100 = eval_subset(sub, target_lbl, 100, do_diag=False)
                        rC = eval_subset(sub, target_lbl, "C", do_diag=False)
                        by_fl[f"fwd_{fwd}_layer_{lidx:02d}"] = {
                            "gaps_total": len(sub),
                            "sum_L_ns": rC["denominators"]["sum_L_ns"],
                            "C_ns": rC["W_ns"],
                            "C_running_ns": rC["scheduler_ns"]["running"],
                            "C_waiting_ns": rC["scheduler_ns"]["waiting"],
                            "B100_ns": r100["W_ns"],
                            "B100_running_ns": r100["scheduler_ns"]["running"],
                            "B100_J_ns": r100["J_merged_ns"],
                            "B100_samples_W": r100["samples_W"]["samples"],
                            "B100_samples_J": r100["samples_J_merged"]["samples"],
                        }
            layer_breakdown_by_cal[cal_name][target_lbl] = by_fl

        # 4. Per-gap keyed rows (3,624 target rows across primary + scalar, including empties!)
        if emit_per_gap_rows:
            for gap, calc in target_pairs:
                row = {
                    "calibration": cal_name,
                    "gap_index": gap["gap_index"],
                    "target_label": gap["scope_label"],
                    "succ_forward": gap["succ_forward"],
                    "pred_forward": gap["pred_forward"],
                    "decoder_layer_idx": gap["decoder_layer_idx"],
                    "scope_occ_id": gap["scope_occ_id"],
                    "mlp_stratum": gap["mlp_stratum"],
                    "scope_path": gap["scope_path"],
                    "device": gap["device"],
                    "context": gap["context"],
                    "stream": gap["stream"],
                    "pred_island_index": gap["pred_island_index"],
                    "succ_island_index": gap["succ_island_index"],
                    "pred_corr": ";".join(str(x) for x in gap["pred_corrs"]),
                    "succ_corr": ";".join(str(x) for x in gap["succ_corrs"]),
                    "earliest_future_corr": ";".join(str(x) for x in gap["earliest_future_corrs"]),
                    "earliest_future_tie_count": gap["earliest_future_tie_count"],
                    "succ_api_name": gap["succ_api_name"],
                    "e_ns": gap["e_ns"],
                    "s_ns": gap["s_ns"],
                    "gap_dur_ns": gap["gap_dur_ns"],
                    "a_ns": gap["a_ns"],
                    "b_ns": gap["b_ns"],
                    "f_ns": gap["f_ns"],
                    "is_out_of_order_issue": int(gap["is_out_of_order_issue"]),
                    "d_to_h_lo_ns": d_lo,
                    "d_to_h_hi_ns": d_hi,
                    "h_to_q_lo_ns": v,
                    "h_to_q_hi_ns": w,
                    "L_ns": calc["L_ns"],
                    "C_start_ns": "" if calc["C_start_ns"] is None else calc["C_start_ns"],
                    "C_end_ns": "" if calc["C_end_ns"] is None else calc["C_end_ns"],
                    "C_len_ns": calc["C_len_ns"],
                    "C_empty": int(calc["C_len_ns"] == 0),
                }
                for h_us in HORIZONS_US:
                    bm = calc["B"][h_us]
                    row[f"B{h_us}_start_ns"] = "" if bm["start_ns"] is None else bm["start_ns"]
                    row[f"B{h_us}_end_ns"] = "" if bm["end_ns"] is None else bm["end_ns"]
                    row[f"B{h_us}_len_ns"] = bm["len_ns"]
                    row[f"B{h_us}_empty"] = int(bm["len_ns"] == 0)
                target_rows_3624.append(row)

                # Per-gap attribution breakdown for C and B25/B100/B250 (empty rows included!)
                for wk in ("C", 25, 100, 250):
                    wname = "C" if wk == "C" else f"B{wk}"
                    iv = calc["C_interval"] if wk == "C" else calc["B"][int(wk)]["interval"]
                    if iv is None:
                        target_attr_rows.append({
                            "calibration": cal_name,
                            "gap_index": gap["gap_index"],
                            "target_label": gap["scope_label"],
                            "succ_forward": gap["succ_forward"],
                            "window": wname,
                            "W_ns": 0,
                            "running_ns": 0,
                            "ready_ns": 0,
                            "waiting_ns": 0,
                            "unknown_ns": 0,
                            "running_outside_api_ns": 0,
                            "running_cudaLaunchKernel_ns": 0,
                            "running_api_uncertain_ns": 0,
                            "running_matching_scope_ns": 0,
                            "running_scope_uncertain_ns": 0,
                            "J_merged_ns": 0,
                            "J_indiv_ns": 0,
                            "samples_W": 0,
                            "samples_W_exact": 0,
                            "samples_W_running": 0,
                            "samples_W_running_exact": 0,
                            "samples_J": 0,
                            "samples_J_exact": 0,
                        })
                    else:
                        g_res = evaluate_window_set(
                            target_label=gap["scope_label"],
                            window_intervals=[iv],
                            host_core_intervals=[],
                            host_outer_intervals=[],
                            sched_coarse=sched_coarse,
                            sched_detailed=sched_detailed,
                            scope_qpc_merged=scope_qpc_merged,
                            scope_qpc_indiv=scope_qpc_indiv,
                            api_qpc_merged=api_qpc_merged,
                            api_qpc_indiv=api_qpc_indiv,
                            api_any_qpc=api_any_qpc,
                            host_scope_target_spans=[],
                            host_outside_api_spans=[],
                            samples=samples,
                            v=v,
                            w=w,
                            compute_shift_diag=False,
                        )
                        target_attr_rows.append({
                            "calibration": cal_name,
                            "gap_index": gap["gap_index"],
                            "target_label": gap["scope_label"],
                            "succ_forward": gap["succ_forward"],
                            "window": wname,
                            "W_ns": g_res["W_ns"],
                            "running_ns": g_res["scheduler_ns"]["running"],
                            "ready_ns": g_res["scheduler_ns"]["ready"],
                            "waiting_ns": g_res["scheduler_ns"]["waiting"],
                            "unknown_ns": g_res["scheduler_ns"]["unknown"],
                            "running_outside_api_ns": g_res["running_api_merged_ns"]["outside_api"],
                            "running_cudaLaunchKernel_ns": g_res["running_api_merged_ns"]["cudaLaunchKernel"],
                            "running_api_uncertain_ns": g_res["running_api_merged_ns"]["uncertain_edge"],
                            "running_matching_scope_ns": g_res["running_scope_merged_ns"]["matching_target"],
                            "running_scope_uncertain_ns": g_res["running_scope_merged_ns"]["uncertain_edge"],
                            "J_merged_ns": g_res["J_merged_ns"],
                            "J_indiv_ns": g_res["J_indiv_ns"],
                            "samples_W": g_res["samples_W"]["samples"],
                            "samples_W_exact": g_res["samples_W"]["exact"],
                            "samples_W_running": g_res["samples_W_running"]["samples"],
                            "samples_W_running_exact": g_res["samples_W_running"]["exact"],
                            "samples_J": g_res["samples_J_merged"]["samples"],
                            "samples_J_exact": g_res["samples_J_merged"]["exact"],
                        })

    # Verify per-gap attribution rows sum identically to pooled totals for every cal/target/window
    if emit_per_gap_rows:
        for cal_name in ("primary", "scalar"):
            for target_lbl in TARGET_LABELS:
                for wk in ("C", 25, 100, 250):
                    wname = "C" if wk == "C" else f"B{wk}"
                    sub_rows = [
                        r for r in target_attr_rows
                        if r["calibration"] == cal_name
                        and r["target_label"] == target_lbl
                        and r["window"] == wname
                    ]
                    ref = (
                        full_C_by_cal_target[f"{cal_name}|{target_lbl}|pooled"]
                        if wk == "C"
                        else pooled_by_cal_target_horizon[f"{cal_name}|{target_lbl}|{wk}us|pooled"]
                    )
                    assert sum(r["W_ns"] for r in sub_rows) == ref["W_ns"]
                    assert sum(r["running_ns"] for r in sub_rows) == ref["scheduler_ns"]["running"]
                    assert sum(r["waiting_ns"] for r in sub_rows) == ref["scheduler_ns"]["waiting"]
                    assert sum(r["J_merged_ns"] for r in sub_rows) == ref["J_merged_ns"]
                    assert sum(r["J_indiv_ns"] for r in sub_rows) == ref["J_indiv_ns"]
                    assert sum(r["samples_W"] for r in sub_rows) == ref["samples_W"]["samples"]
                    assert sum(r["samples_W_running"] for r in sub_rows) == ref["samples_W_running"]["samples"]
                    assert sum(r["samples_J"] for r in sub_rows) == ref["samples_J_merged"]["samples"]

    return {
        "host_shift_extra_ns": host_shift_extra_ns,
        "effective_h_to_q_ns": [v, w],
        "effective_h_to_q_width_ns": w - v,
        "calibration": cal,
        "admission": admission,
        "recording_window_host_ns": [rec_start, rec_end],
        "zero_dur_apis_discarded": len(zero_dur_apis),
        "scheduler_diagnostics": sched_diag,
        "global_by_cal": global_by_cal,
        "full_C": full_C_by_cal_target,
        "pooled_horizons": pooled_by_cal_target_horizon,
        "cells_24": cells_24,
        "mlp_strata": mlp_strata_by_cal,
        "layer_breakdown": layer_breakdown_by_cal,
        "target_rows_3624": target_rows_3624,
        "target_attr_rows": target_attr_rows,
    }


# ---------------------------------------------------------------------------
# Frozen synthetic controls (all 8 required by protocol.md + finite-grid proof)
# ---------------------------------------------------------------------------

def run_frozen_controls() -> dict[str, Any]:
    """Execute all 8 protocol challenge controls + finite-grid interval check."""
    results: dict[str, Any] = {}

    # 1. Out-of-order issue (f_i < a_i): e=0, s=100_000, f=20_000, a=90_000, d in [-10k, 5k], eta in [0, 4k]
    gap_ooo = {
        "e_ns": 0, "s_ns": 100_000, "a_ns": 90_000, "b_ns": 95_000, "f_ns": 20_000,
        "suffix_missing": False, "succ_resolved": True,
    }
    c_ooo = compute_gap_intervals(gap_ooo, -10_000, 5_000, 0, 4_000)
    assert c_ooo["L_ns"] == 15_000
    assert c_ooo["C_interval"] == (9_000, 20_000) and c_ooo["C_len_ns"] == 11_000
    assert c_ooo["B"][25]["interval"] is None and c_ooo["B"][25]["len_ns"] == 0
    assert c_ooo["B"][100]["interval"] == (9_000, 20_000) and c_ooo["B"][100]["len_ns"] == 11_000
    results["1_out_of_order_issue"] = {
        "passed": True, "L_ns": c_ooo["L_ns"], "C_interval": list(c_ooo["C_interval"]),
        "B25_len_ns": c_ooo["B"][25]["len_ns"], "B100_len_ns": c_ooo["B"][100]["len_ns"],
    }

    # 2. Missing future correlation invalidates preceding gaps, leaves later gap intact
    synth_miss = {
        "pid": 1, "tid": 1, "etl_lost": 0,
        "gpu": [
            {"name": "g0", "start": 0, "end": 1000, "device": 0, "context": 1, "stream": 7, "corr": 1},
            {"name": "g1", "start": 50000, "end": 51000, "device": 0, "context": 1, "stream": 7, "corr": None},
            {"name": "g2", "start": 100000, "end": 101000, "device": 0, "context": 1, "stream": 7, "corr": 3},
        ],
        "api": [
            {"name": "cudaLaunchKernel", "start": 0, "end": 100, "pid": 1, "tid": 1, "corr": 1},
            {"name": "cudaLaunchKernel", "start": 90000, "end": 90100, "pid": 1, "tid": 1, "corr": 3},
        ],
        "scopes": [{"name": "wp55/mlp", "start": 0, "end": 200000, "pid": 1, "tid": 1}],
    }
    mgaps, _ = build_gaps_and_check_admission(synth_miss, strict_disjoint_admission=False)
    mc0 = compute_gap_intervals(mgaps[0], 0, 1000, 0, 0)
    mc1 = compute_gap_intervals(mgaps[1], 0, 1000, 0, 0)
    assert mgaps[0]["suffix_missing"] is True and mc0["L_ns"] is None and mc0["C_interval"] is None
    assert mgaps[1]["suffix_missing"] is False and mc1["L_ns"] == 38000
    # Also confirm strict admission rejects missing suffix
    strict_rejected = False
    try:
        build_gaps_and_check_admission(synth_miss, strict_disjoint_admission=True)
    except ValueError:
        strict_rejected = True
    assert strict_rejected
    results["2_missing_future_correlation"] = {
        "passed": True, "gap0_invalidated": True, "gap1_L_ns": mc1["L_ns"], "strict_rejected": strict_rejected,
    }

    # 3. Ambiguity, nesting, partial overlap, equal-span, overlapping GPU admission fail, zero-dur API
    sc_nested = [
        {"name": "wp55/outer", "start": 0, "end": 100, "occ_id": 0},
        {"name": "wp55/inner", "start": 10, "end": 50, "occ_id": 1},
    ]
    assert classify_api_scope(20, 30, sc_nested)["label"] == "wp55/inner"
    sc_partial = [
        {"name": "wp55/A", "start": 0, "end": 30, "occ_id": 0},
        {"name": "wp55/B", "start": 20, "end": 60, "occ_id": 1},
    ]
    assert classify_api_scope(22, 28, sc_partial)["label"] == "ambiguous"
    sc_equal = [
        {"name": "wp55/A", "start": 10, "end": 50, "occ_id": 0},
        {"name": "wp55/B", "start": 10, "end": 50, "occ_id": 1},
    ]
    assert classify_api_scope(20, 30, sc_equal)["label"] == "ambiguous"
    # Zero-duration API does NOT split A_outside
    elem_z = build_host_partition([(50_000, 50_000, "cudaPeekAtLastError", 1)], 45_000, 55_000, "outside_api")
    m_z = merge_host_partition(elem_z, by_occurrence=False)
    q_z = project_host_partition_to_qpc(m_z, 45_000, 55_000, 0, 4_400)
    out_z_len = sum(b - a for a, b, l in q_z if l == "outside_api")
    assert out_z_len == 5_600
    # Overlapping competing-first-start GPU fails strict admission
    synth_ov = {
        "pid": 1, "tid": 1, "etl_lost": 0,
        "gpu": [
            {"name": "g0", "start": 0, "end": 1000, "device": 0, "context": 1, "stream": 7, "corr": 1},
            {"name": "g1", "start": 5000, "end": 6000, "device": 0, "context": 1, "stream": 7, "corr": 2},
            {"name": "g2", "start": 5000, "end": 6500, "device": 0, "context": 1, "stream": 7, "corr": 3},
        ],
        "api": [
            {"name": "cudaLaunchKernel", "start": 0, "end": 100, "pid": 1, "tid": 1, "corr": 1},
            {"name": "cudaLaunchKernel", "start": 2000, "end": 2100, "pid": 1, "tid": 1, "corr": 2},
            {"name": "cudaLaunchKernel", "start": 2500, "end": 2600, "pid": 1, "tid": 1, "corr": 3},
        ],
        "scopes": [],
    }
    ov_rejected = False
    try:
        build_gaps_and_check_admission(synth_ov, strict_disjoint_admission=True)
    except ValueError:
        ov_rejected = True
    assert ov_rejected
    ov_gaps, _ = build_gaps_and_check_admission(synth_ov, strict_disjoint_admission=False)
    assert ov_gaps[0]["scope_label"] == "unresolved" and ov_gaps[0]["succ_resolved"] is False
    results["3_ambiguity_and_nesting"] = {
        "passed": True, "zero_dur_outside_api_ns": out_z_len, "overlap_strict_rejected": ov_rejected,
    }

    # 4. Repeated identical touching labels: merged_label vs individual_occurrence erosion
    rep_spans = [
        (0, 20_000, "wp55/mlp", 1),
        (20_000, 40_000, "wp55/mlp", 2),
    ]
    el_rep = build_host_partition(rep_spans, 0, 40_000, "outside")
    q_rep_m = project_host_partition_to_qpc(merge_host_partition(el_rep, False), 0, 40_000, 0, 4_400)
    q_rep_i = project_host_partition_to_qpc(merge_host_partition(el_rep, True), 0, 40_000, 0, 4_400)
    len_m = sum(b - a for a, b, l in q_rep_m if l == "wp55/mlp")
    len_i = sum(b - a for a, b, l in q_rep_i if l == "wp55/mlp")
    assert len_m == 35_600 and len_i == 31_200 and (len_m - len_i) == 4_400
    results["4_repeated_labels"] = {
        "passed": True, "merged_label_ns": len_m, "individual_occ_ns": len_i, "diff_ns": len_m - len_i,
    }

    # 5. Half-open point samples: exact left included, exact right excluded
    syms = [["modA", "fnA"]]
    samps = [(q, classify_sample([0], syms)) for q in (9_999, 10_000, 15_000, 20_000, 20_001)]
    ho_res = tabulate_samples_in_intervals(samps, [(10_000, 20_000)])
    assert ho_res["sample_qpc_ns"] == [10_000, 15_000] and ho_res["samples"] == 2
    results["5_half_open_samples"] = {
        "passed": True, "matched_qpc_ns": ho_res["sample_qpc_ns"],
    }

    # 6. Conflicting simultaneous scheduler transitions + foreign incoming metadata + Standby
    sched_ev = [
        [1000, "switch", True, "Wait", "UserRequest"],  # foreign metadata ignored -> running
        [2000, "switch", False, "Wait", "Executive"],   # tie at 2000 with ready -> unknown!
        [2000, "ready"],
        [3000, "switch", True, "Running", "Executive"], # -> running
        [4000, "switch", False, "Standby", "30"],       # -> unknown
        [5000, "switch", True, "Running", "Executive"], # -> running
    ]
    sc_c, _, sc_d = build_scheduler_partition(sched_ev, coverage_end_ns=6000)
    st_tot, _ = intersect_labeled([(1000, 6000)], sc_c)
    assert st_tot == {"running": 3000, "unknown": 2000}
    assert sc_d["conflicting_simultaneous_transitions"] == 1
    assert sc_d["incoming_foreign_metadata_ignored"] == 1
    results["6_conflicting_scheduler_transitions"] = {
        "passed": True, "state_ns": st_tot,
        "conflicting_ties": sc_d["conflicting_simultaneous_transitions"],
        "foreign_ignored": sc_d["incoming_foreign_metadata_ignored"],
    }

    # 7. Named caller with unknown/module-only leaf + empty stack
    syms7 = [["unknown", None], ["torch_cpu", None], ["nvcuda64", "cuLaunchKernel"]]
    s7 = [
        (100, classify_sample([0, 1, 2], syms7)),
        (200, classify_sample([1, 2], syms7)),
        (300, classify_sample([], syms7)),
    ]
    r7 = tabulate_samples_in_intervals(s7, [(0, 1000)])
    assert r7["samples"] == 3 and r7["exact"] == 0 and r7["module_only"] == 1
    assert r7["unresolved"] == 2 and r7["empty_stack"] == 1
    assert r7["unresolved_leaf_with_named_caller"] == 2
    assert r7["top_inclusive_callers"] == [("nvcuda64!cuLaunchKernel", 2)]
    results["7_named_caller_unknown_leaf"] = {
        "passed": True, "exact": r7["exact"], "module_only": r7["module_only"],
        "unresolved": r7["unresolved"], "empty_stack": r7["empty_stack"],
        "inclusive_callers": r7["top_inclusive_callers"],
    }

    # 8. Wait ending shortly before launch (straddling B100 and B25)
    # e=0, s=200_000, a=f=180_000, d in [-10k, 5k], eta in [0, 4k]
    # C = [9_000, 180_000), B100 = [84_000, 180_000) (len 96k), B25 = [159_000, 180_000) (len 21k)
    # Wait on [20_000, 160_000), ready on [160_000, 165_000), running on [165_000, 200_000)
    gap_w = {
        "e_ns": 0, "s_ns": 200_000, "a_ns": 180_000, "b_ns": 185_000, "f_ns": 180_000,
        "suffix_missing": False, "succ_resolved": True,
    }
    cw = compute_gap_intervals(gap_w, -10_000, 5_000, 0, 4_000)
    ev_w = [
        [0, "switch", True, "Running", "Executive"],
        [20_000, "switch", False, "Wait", "Executive"],
        [160_000, "ready"],
        [165_000, "switch", True, "Running", "Executive"],
    ]
    sw_c, _, _ = build_scheduler_partition(ev_w, coverage_end_ns=200_000)
    w_C, _ = intersect_labeled([cw["C_interval"]], sw_c)
    w_100, _ = intersect_labeled([cw["B"][100]["interval"]], sw_c)
    w_25, _ = intersect_labeled([cw["B"][25]["interval"]], sw_c)
    assert w_C == {"running": 26_000, "waiting": 140_000, "ready": 5_000}
    assert w_100 == {"waiting": 76_000, "ready": 5_000, "running": 15_000}
    assert w_25 == {"waiting": 1_000, "ready": 5_000, "running": 15_000}
    results["8_wait_before_launch"] = {
        "passed": True, "C_sched_ns": w_C, "B100_sched_ns": w_100, "B25_sched_ns": w_25,
    }

    # 9. Finite-grid proof verification of Eqs. (3), (4), (5), (7) + shift-invariant bound
    e, s, a, f, l, u, v, w, tau = 0, 100, 90, 85, -10, 5, 0, 4, 25
    # Verify over all integer (d, eta) in [-10..5] x [0..4]
    lengths = []
    common_C = set(range(-200, 200))
    common_B = set(range(-200, 200))
    for d in range(l, u + 1):
        for eta in range(v, w + 1):
            i0, i1 = e + d + eta, min(s + d, f) + eta
            iv_set = set(range(i0, i1)) if i0 < i1 else set()
            lengths.append(len(iv_set))
            common_C &= iv_set
            t0, t1 = a - tau + eta, a + eta
            common_B &= iv_set & (set(range(t0, t1)) if t0 < t1 else set())
    calc_g = compute_gap_intervals(
        {"e_ns": e, "s_ns": s, "a_ns": a, "b_ns": 95, "f_ns": f, "suffix_missing": False, "succ_resolved": True},
        l, u, v, w,
    )
    assert min(lengths) == calc_g["L_ns"] == 80
    assert common_C == set(range(9, 85)) and calc_g["C_interval"] == (9, 85)
    assert common_B == set(range(69, 85))
    # Verify shift-invariant min overlap against brute-force grid
    host_spans = [(20 + 6 * k, 24 + 6 * k) for k in range(9)]  # nine 4-unit spans (total 36)
    qpc_run = [(0, 100)]
    bf_min = min(
        total_len(intersect_intervals([(x + eta, y + eta) for x, y in host_spans], qpc_run))
        for eta in range(0, 6)
    )
    si_min = shift_invariant_min_overlap(host_spans, qpc_run, 0, 5)
    assert bf_min == si_min == 36
    results["9_finite_grid_verification"] = {
        "passed": True, "grid_L": min(lengths), "grid_C": [min(common_C), max(common_C) + 1],
        "grid_B25": [min(common_B), max(common_B) + 1], "shift_invariant_grid_match": si_min,
    }

    assert all(v["passed"] for v in results.values())
    return results


# ---------------------------------------------------------------------------
# CSV writers & CLI entry point
# ---------------------------------------------------------------------------

def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8", newline="")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="WP-0059 independent CPU attribution reconstruction.")
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parents[4],
        help="Repository root (default: inferred from script path).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Output directory for frozen review artifacts.",
    )
    parser.add_argument(
        "--protocol",
        type=Path,
        default=None,
        help="Optional path to frozen protocol.md to record its SHA-256.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    wp58_page = repo / "docs/research/WP-0058/page"
    timeline_path = wp58_page / "timeline.json.gz"
    fences_path = wp58_page / "scalar-fences.json"
    clocks_path = wp58_page / "page-clocks.json"
    wp58_proto_path = repo / "docs/research/WP-0058/protocol.md"

    timeline = json.loads(gzip.decompress(timeline_path.read_bytes()))
    scalar_fences = json.loads(fences_path.read_bytes())
    page_clocks = json.loads(clocks_path.read_bytes())

    # Bind plan metadata from page-clocks.json
    assert int(page_clocks["actual_pid"]) == int(timeline["pid"]) == 9300
    assert int(page_clocks["actual_tid"]) == int(timeline["tid"]) == 20168
    assert int(page_clocks["window"]["start_decode"]) == 201
    assert int(page_clocks["window"]["end_decode"]) == 203
    assert int(page_clocks["n_tags"]["model_forward"]) == 2
    assert page_clocks["profiler_trace_sha256"] == timeline["source_hashes"]["window-trace.json"]
    coverage_end_ns = int(page_clocks["wpr_window_ended_ns"])

    # 1. Run frozen synthetic controls first
    controls = run_frozen_controls()

    # 2. Run nominal (host_shift_extra_ns = 0) reconstruction + per-gap tables
    nominal = run_trace_analysis(
        timeline,
        scalar_fences,
        first_decode_forward=int(page_clocks["window"]["start_decode"]),
        coverage_end_ns=coverage_end_ns,
        host_shift_extra_ns=0,
        emit_per_gap_rows=True,
        compute_shift_diag=True,
    )

    # Assert exact row counts and WP-0058 inherited global L totals
    assert nominal["admission"]["gaps"] == 6973
    assert nominal["global_by_cal"]["primary"]["sum_L_ns"] == 193_479_153
    assert nominal["global_by_cal"]["scalar"]["sum_L_ns"] == 592_897_801
    assert len(nominal["target_rows_3624"]) == 3624
    assert len(nominal["cells_24"]) == 24

    # 3. Run host-shift sensitivity (+-100 ns and +-500 ns on [v, w])
    sensitivity: dict[str, Any] = {}
    for extra_ns in HOST_SHIFT_SENSITIVITY_NS:
        if extra_ns == 0:
            res_s = nominal
        else:
            res_s = run_trace_analysis(
                timeline,
                scalar_fences,
                first_decode_forward=int(page_clocks["window"]["start_decode"]),
                coverage_end_ns=coverage_end_ns,
                host_shift_extra_ns=extra_ns,
                emit_per_gap_rows=False,
                compute_shift_diag=False,
            )
        sensitivity[f"pm_{extra_ns}ns"] = {
            "extra_ns": extra_ns,
            "effective_h_to_q_ns": res_s["effective_h_to_q_ns"],
            "effective_h_to_q_width_ns": res_s["effective_h_to_q_width_ns"],
            "full_C": {
                k: {
                    "W_ns": val["W_ns"],
                    "running_ns": val["scheduler_ns"]["running"],
                    "waiting_ns": val["scheduler_ns"]["waiting"],
                    "J_merged_ns": val["J_merged_ns"],
                    "samples_W": val["samples_W"]["samples"],
                    "samples_W_exact": val["samples_W"]["exact"],
                    "samples_J": val["samples_J_merged"]["samples"],
                    "samples_J_exact": val["samples_J_merged"]["exact"],
                }
                for k, val in res_s["full_C"].items()
            },
            "pooled_horizons": {
                k: {
                    "W_ns": val["W_ns"],
                    "running_ns": val["scheduler_ns"]["running"],
                    "waiting_ns": val["scheduler_ns"]["waiting"],
                    "J_merged_ns": val["J_merged_ns"],
                    "samples_W": val["samples_W"]["samples"],
                    "samples_W_exact": val["samples_W"]["exact"],
                    "samples_W_running": val["samples_W_running"]["samples"],
                    "samples_W_running_exact": val["samples_W_running"]["exact"],
                    "samples_J": val["samples_J_merged"]["samples"],
                    "samples_J_exact": val["samples_J_merged"]["exact"],
                }
                for k, val in res_s["pooled_horizons"].items()
            },
            "cells_24": {
                k: {
                    "W_ns": val["W_ns"],
                    "running_ns": val["scheduler_ns"]["running"],
                    "waiting_ns": val["scheduler_ns"]["waiting"],
                    "J_merged_ns": val["J_merged_ns"],
                    "samples_W": val["samples_W"]["samples"],
                    "samples_W_exact": val["samples_W"]["exact"],
                    "samples_W_running": val["samples_W_running"]["samples"],
                    "samples_W_running_exact": val["samples_W_running"]["exact"],
                    "samples_J": val["samples_J_merged"]["samples"],
                    "samples_J_exact": val["samples_J_merged"]["exact"],
                }
                for k, val in res_s["cells_24"].items()
            },
        }

    # Write CSV deliverables
    rows_csv_path = out_dir / "target_gaps_3624.csv"
    attr_csv_path = out_dir / "target_attribution_rows.csv"
    write_csv(rows_csv_path, nominal["target_rows_3624"])
    write_csv(attr_csv_path, nominal["target_attr_rows"])

    # Remove bulky row arrays from JSON summary
    nominal_summary = {
        k: val for k, val in nominal.items() if k not in ("target_rows_3624", "target_attr_rows")
    }

    input_pins = {
        "timeline.json.gz": {"path": str(timeline_path.relative_to(repo).as_posix()), "sha256": sha256_file(timeline_path)},
        "scalar-fences.json": {"path": str(fences_path.relative_to(repo).as_posix()), "sha256": sha256_file(fences_path)},
        "page-clocks.json": {"path": str(clocks_path.relative_to(repo).as_posix()), "sha256": sha256_file(clocks_path)},
        "wp58_protocol.md": {"path": str(wp58_proto_path.relative_to(repo).as_posix()), "sha256": sha256_file(wp58_proto_path)},
        "timeline_source_hashes": timeline["source_hashes"],
    }
    if args.protocol is not None and args.protocol.is_file():
        input_pins["wp59_frozen_protocol.md"] = {
            "path": args.protocol.name,
            "sha256": sha256_file(args.protocol),
        }

    payload = {
        "schema_version": "wp0059-independent-review-v1",
        "runtime": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "script": Path(__file__).name,
            "script_sha256": sha256_file(Path(__file__).resolve()),
        },
        "inputs": input_pins,
        "controls": controls,
        "nominal": nominal_summary,
        "host_shift_sensitivity": sensitivity,
        "csv_outputs": {
            "target_gaps_3624.csv": {
                "rows": len(nominal["target_rows_3624"]),
                "sha256": sha256_file(rows_csv_path),
            },
            "target_attribution_rows.csv": {
                "rows": len(nominal["target_attr_rows"]),
                "sha256": sha256_file(attr_csv_path),
            },
        },
    }

    summary_path = out_dir / "independent_results.json"
    summary_path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    # Compact console digest
    print("CONTROLS_ALL_PASSED:", all(c["passed"] for c in controls.values()))
    print("GAPS:", nominal["admission"]["gaps"], "TARGET_ROWS:", len(nominal["target_rows_3624"]))
    print("PRIMARY_L_NS:", nominal["global_by_cal"]["primary"]["sum_L_ns"])
    print("SCALAR_L_NS:", nominal["global_by_cal"]["scalar"]["sum_L_ns"])
    print("CAL_H_TO_Q:", nominal["calibration"]["h_to_q_ns"], "width:", nominal["calibration"]["h_to_q_width_ns"])
    print("CAL_D_TO_H_PRIMARY:", nominal["calibration"]["d_to_h_primary_ns"])
    print("CAL_D_TO_H_SCALAR:", nominal["calibration"]["d_to_h_scalar_ns"])
    print("SUMMARY_SHA256:", sha256_file(summary_path))


if __name__ == "__main__":
    main()
