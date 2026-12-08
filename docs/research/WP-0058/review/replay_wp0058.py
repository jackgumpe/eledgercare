"""Independent offline stdlib CPU replay for WP-0058 frozen evidence.

Recomputes clock joins, activity islands, gap classifications/partitions,
sensitivity curves, WPR scheduler/stack overlaps, rotary caller/shape
breakdowns, and WP-0015 archive parity directly from sanitized saved artifacts.
Zero GPU, WPR, model, or third-party imports.
"""
from __future__ import annotations

import bisect
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
WP58 = ROOT / "docs/research/WP-0058"
COORD = ROOT / "docs/coordination/WP-0058"
REF_DIR = ROOT / "docs/research/WP-0015/carbon-evidence/carbon-dense-ab/segment-01-native/02-dense-native"
VRAM_LIMIT_BYTES = 8 * (1024**3)
CALL_LIMIT_NS = 120 * 1_000_000_000


def read_json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def union_ns(spans: list[tuple[int, int]]) -> int:
    total, cur_end = 0, -10**30
    for s, e in sorted(spans):
        if e > cur_end:
            total += e - max(s, cur_end)
            cur_end = e
    return total


def merge_islands(gpu_sorted: list[dict[str, Any]]) -> list[dict[str, Any]]:
    islands: list[dict[str, Any]] = []
    for g in gpu_sorted:
        if not islands or g["start"] > islands[-1]["end"]:
            islands.append(
                {"start": g["start"], "end": g["end"], "first_ops": [g], "ops": [g]}
            )
        else:
            islands[-1]["end"] = max(islands[-1]["end"], g["end"])
            islands[-1]["ops"].append(g)
            if g["start"] == islands[-1]["start"]:
                islands[-1]["first_ops"].append(g)
    return islands


def replay_timeline(unit: str, path: Path) -> dict[str, Any]:
    tl = json.loads(gzip.decompress((path / "timeline.json.gz").read_bytes()))
    chair_a = read_json(path / "analysis.json")
    chair_s = read_json(path / "stacks.json") if (path / "stacks.json").exists() else None

    pid, tid = tl["pid"], tl["tid"]
    gpu = sorted(tl["gpu"], key=lambda r: (r["start"], r["end"]))
    api_pid = [r for r in tl["api"] if r["pid"] == pid]
    api_by_corr: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in api_pid:
        if r["corr"] is not None:
            api_by_corr[r["corr"]].append(r)

    def unique_issuer(g: dict[str, Any]) -> dict[str, Any] | None:
        c = g.get("corr")
        if c is None:
            return None
        matches = api_by_corr.get(c, [])
        return matches[0] if len(matches) == 1 else None

    # 1. Host-to-QPC calibration brackets
    worker_scopes = [s for s in tl["scopes"] if s["pid"] == pid and s["tid"] == tid]
    brackets: dict[str, list[int]] = {}
    for mkey, (a, b, c, d) in tl["markers"].items():
        matches = [s for s in worker_scopes if s["name"] == "wp58/" + mkey]
        assert len(matches) == 1, (unit, mkey, len(matches))
        s0, s1 = matches[0]["start"], matches[0]["end"]
        brackets[mkey] = [max(a - s0, c - s1), min(b - s0, d - s1)]
    dlo = max(v[0] for v in brackets.values())
    dhi = min(v[1] for v in brackets.values())
    assert dlo <= dhi

    # Check drift between begin* and end* markers
    begin_keys = [k for k in brackets if k.startswith("begin")]
    end_keys = [k for k in brackets if k.startswith("end")]
    begin_interval = [max(brackets[k][0] for k in begin_keys), min(brackets[k][1] for k in begin_keys)]
    end_interval = [max(brackets[k][0] for k in end_keys), min(brackets[k][1] for k in end_keys)]
    begin_end_overlap = max(begin_interval[0], end_interval[0]) <= min(begin_interval[1], end_interval[1])

    # 2. Host-to-Device calibration bounds (cudaDeviceSynchronize exact + stream-sync diagnostic)
    dev_syncs = sorted(
        (r["start"], r["end"])
        for r in api_pid
        if r["name"] == "cudaDeviceSynchronize" and r["tid"] == tid
    )
    all_syncs = sorted(
        (r["start"], r["end"], r["name"])
        for r in api_pid
        if r["name"] in ("cudaDeviceSynchronize", "cudaStreamSynchronize") and r["tid"] == tid
    )
    lows, highs_dev, highs_any_sync, highs_pageable_dtoh = [], [], [], []
    dev_contexts = {(g["device"], g["context"]) for g in gpu}
    for g in gpu:
        a = unique_issuer(g)
        if a is None or a["tid"] != tid:
            continue
        lows.append(a["start"] - g["start"])
        i = bisect.bisect_left(dev_syncs, (a["end"], 0))
        if i < len(dev_syncs):
            highs_dev.append(dev_syncs[i][1] - g["end"])
        j = bisect.bisect_left(all_syncs, (a["end"], 0, ""))
        if j < len(all_syncs):
            highs_any_sync.append(all_syncs[j][1] - g["end"])
        if g["cat"] == "gpu_memcpy" and "Pageable" in g["name"] and "DtoH" in g["name"]:
            highs_pageable_dtoh.append(a["end"] - g["end"])

    lo_raw, hi_raw = max(lows), min(highs_dev)
    lo, hi = lo_raw - 500, hi_raw + 500
    assert lo <= hi

    # 3. Islands, overlaps, and gap classification + sensitivity
    islands = merge_islands(gpu)
    overlap_pairs = sum(1 for a, b in zip(gpu, gpu[1:]) if b["start"] < a["end"])
    same_start_multi = sum(1 for isl in islands if len(isl["first_ops"]) > 1)

    # Precompute suffix earliest issue across all gpu ops
    suffix_earliest: dict[int, tuple[int | None, bool]] = {}
    earliest_seen: int | None = None
    any_missing = False
    for g in reversed(gpu):
        a = unique_issuer(g)
        if a is None:
            any_missing = True
        else:
            earliest_seen = a["start"] if earliest_seen is None else min(earliest_seen, a["start"])
        suffix_earliest[g["start"]] = (earliest_seen, any_missing)

    scope_cache: dict[tuple[int, int], list[str]] = {}

    def scopes_for(a: dict[str, Any]) -> list[str]:
        if a["tid"] != tid:
            return []
        key = (a["start"], a["end"])
        if key not in scope_cache:
            scope_cache[key] = [
                s["name"] for s in worker_scopes if s["start"] <= key[0] and key[1] <= s["end"]
            ]
        return scope_cache[key]

    def classify_gaps(extra_ns: int, bound_lo: int = lo, bound_hi: int = hi) -> dict[str, Any]:
        l_b, u_b = bound_lo - extra_ns, bound_hi + extra_ns
        by_succ: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        rot_succ: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        rot_caller_succ: dict[str, dict[str, list[int]]] = {
            "main": defaultdict(lambda: [0, 0]),
            "indexer": defaultdict(lambda: [0, 0]),
        }
        part = Counter()
        empty_q = Counter()
        ctrl_scope = Counter()
        # Also test midpoint shift (l_b + u_b) // 2 as a check on nominal zero-offset assumption
        mid = (l_b + u_b) // 2
        part_mid = Counter()

        for left, right in zip(islands, islands[1:]):
            e, s = left["end"], right["start"]
            n = s - e
            issuers = [unique_issuer(g) for g in right["first_ops"]]
            label = "ambiguous"
            if len(issuers) == 1 and issuers[0] is not None:
                a = issuers[0]
                names = scopes_for(a)
                if a["end"] < e + l_b:
                    label = "issued"
                elif a["start"] > e + u_b:
                    label = "late"
                if "wp55/rotary2d" in names:
                    rot_succ[label][0] += 1
                    rot_succ[label][1] += n
                    caller = "indexer" if "wp55/indexer_rope" in names else "main"
                    rot_caller_succ[caller][label][0] += 1
                    rot_caller_succ[caller][label][1] += n
                if "wp58/staged" in names:
                    ctrl_scope["staged/" + label] += 1
                elif "wp58/intentional" in names:
                    ctrl_scope["intentional/" + label] += 1

                h0, h1 = a["start"], a["end"]
                clip = lambda x: min(max(x, 0), n)
                part["pre"] += clip(h0 - e)
                part["in"] += clip(h1 - e) - clip(h0 - e)
                part["post"] += n - clip(h1 - e)
                part["pre_lower"] += clip(h0 - e - u_b)
                part["pre_upper"] += clip(h0 - e - l_b)
                part_mid["pre"] += clip(h0 - e - mid)
                part_mid["in"] += clip(h1 - e - mid) - clip(h0 - e - mid)
                part_mid["post"] += n - clip(h1 - e - mid)
            else:
                part["unmatched"] += n
                label = "unmatched"
            by_succ[label][0] += 1
            by_succ[label][1] += n

            earl, miss = suffix_earliest[s]
            if not miss and earl is not None and earl > e + u_b:
                empty_q["gaps_with_no_future_traced_issue_at_boundary"] += 1
                empty_q["full_duration_of_these_gaps_ns"] += n
                empty_q["definitely_before_any_future_issue_ns"] += min(n, earl - e - u_b)
        return {
            "by_successor": dict(by_succ),
            "rotary_successor": dict(rot_succ),
            "rotary_by_caller_successor": {k: dict(v) for k, v in rot_caller_succ.items()},
            "partition_ns": dict(part),
            "partition_midpoint_ns": dict(part_mid),
            "empty_observed_queue": dict(empty_q),
            "control_scope": dict(ctrl_scope),
        }

    nominal = classify_gaps(0)
    sensitivity = {str(us): classify_gaps(us * 1000)["by_successor"] for us in (5, 25, 100)}
    # Diagnostic check: if stream-sync/pageable-DtoH tightened hi on single-stream page
    tight_hi = min(highs_any_sync) + 500 if highs_any_sync else hi
    tight_dtoh_hi = min(highs_pageable_dtoh) + 500 if highs_pageable_dtoh else None
    diag_tight_stream = (
        classify_gaps(0, lo, tight_hi)["by_successor"] if tight_hi < hi and lo <= tight_hi else None
    )
    diag_tight_dtoh = (
        classify_gaps(0, lo, tight_dtoh_hi)["by_successor"]
        if tight_dtoh_hi is not None and tight_dtoh_hi < hi and lo <= tight_dtoh_hi
        else None
    )

    # 4. WPR samples, concrete stacks, and scheduler overlap (with wait reasons & Standby split!)
    qlo, qhi = dlo + lo, dhi + hi
    act_start, act_end = islands[0]["start"], islands[-1]["end"]
    int_q0, int_q1 = act_start + qhi, act_end + qlo
    isl_starts = [isl["start"] for isl in islands]
    rot_scopes_all = sorted(
        (s["start"], s["end"]) for s in worker_scopes if s["name"] == "wp55/rotary2d"
    )
    rot_scopes_main = sorted(
        (s["start"], s["end"])
        for s in worker_scopes
        if s["name"] == "wp55/rotary2d"
        and not any(
            ix["start"] <= s["start"] and s["end"] <= ix["end"]
            for ix in worker_scopes
            if ix["name"] == "wp55/indexer_rope"
        )
    )
    rot_scopes_idx = sorted(
        (s["start"], s["end"])
        for s in worker_scopes
        if s["name"] == "wp55/rotary2d"
        and any(
            ix["start"] <= s["start"] and s["end"] <= ix["end"]
            for ix in worker_scopes
            if ix["name"] == "wp55/indexer_rope"
        )
    )

    sched = Counter()
    sched_detailed = Counter()
    wait_intervals: list[dict[str, Any]] = []
    sample_pos = Counter()
    leaf_res = Counter()
    gap_leaf = Counter()
    gap_incl = Counter()
    all_leaf = Counter()
    all_incl = Counter()
    rot_samples = {"any": 0, "main": 0, "indexer": 0}
    concrete_samples: dict[str, Any] = {}

    cur_state = "unknown"
    cur_detail = "unknown"
    cur_reason = None
    last_q = int_q0

    def charge(u: int, v: int, st: str, det: str, rsn: Any) -> None:
        a_t, b_t = max(u, int_q0), min(v, int_q1)
        if a_t < b_t:
            dt = b_t - a_t
            sched[st] += dt
            sched_detailed[det] += dt
            if st == "waiting":
                wait_intervals.append(
                    {
                        "qpc_start": a_t,
                        "qpc_end": b_t,
                        "dur_ns": dt,
                        "reason": rsn,
                        "host_approx_start": a_t - (dlo + dhi) // 2,
                        "host_approx_end": b_t - (dlo + dhi) // 2,
                    }
                )

    for ev in sorted(tl["events"], key=lambda r: r[0]):
        q, kind = ev[0], ev[1]
        if q > int_q1:
            break
        if kind == "sample":
            if q < int_q0:
                continue
            l_d, r_d = q - qhi, q - qlo
            idx_i = bisect.bisect_right(isl_starts, l_d) - 1
            if idx_i < 0:
                pos = "boundary"
            elif r_d <= islands[idx_i]["end"]:
                pos = "activity"
            elif l_d > islands[idx_i]["end"] and (
                idx_i + 1 == len(islands) or r_d < isl_starts[idx_i + 1]
            ):
                pos = "gap"
            else:
                pos = "boundary"
            sample_pos[pos] += 1
            frames = [tl["symbols"][k] for k in ev[2]]
            mod, sym = frames[0] if frames else ("unknown", None)
            res_kind = "exact" if sym else ("module" if mod != "unknown" else "unresolved")
            leaf_res[f"{pos}/{res_kind}"] += 1
            leaf_lbl = f"{mod}!{sym or '[unresolved]'}"
            all_leaf[leaf_lbl] += 1
            all_incl.update({f"{m}!{v}" for m, v in frames if v})
            if pos == "gap":
                gap_leaf[leaf_lbl] += 1
                gap_incl.update({f"{m}!{v}" for m, v in frames if v})
            in_rot_any = any(b <= q - dhi and q - dlo <= e for b, e in rot_scopes_all)
            in_rot_main = any(b <= q - dhi and q - dlo <= e for b, e in rot_scopes_main)
            in_rot_idx = any(b <= q - dhi and q - dlo <= e for b, e in rot_scopes_idx)
            if in_rot_any:
                rot_samples["any"] += 1
            if in_rot_main:
                rot_samples["main"] += 1
            if in_rot_idx:
                rot_samples["indexer"] += 1
            # Save concrete sample examples (one gap with cuLaunchKernel/Submit, one rotary, one activity)
            frame_strs = [f"{m}!{v or '[unresolved]'}" for m, v in frames]
            if pos == "gap" and "gap_with_submit" not in concrete_samples and any(
                "NtGdiDdDDISubmitCommandToHwQueue" in fs for fs in frame_strs
            ):
                concrete_samples["gap_with_submit"] = {
                    "qpc_ns": q,
                    "dev_interval_ns": [l_d, r_d],
                    "gap_bounds_ns": [islands[idx_i]["end"], isl_starts[idx_i + 1]],
                    "gap_dur_ns": isl_starts[idx_i + 1] - islands[idx_i]["end"],
                    "stack_top12": frame_strs[:12],
                    "stack_depth": len(frame_strs),
                }
            if pos == "gap" and "gap_exact_leaf" not in concrete_samples and sym is not None:
                concrete_samples["gap_exact_leaf"] = {
                    "qpc_ns": q,
                    "leaf": leaf_lbl,
                    "stack_top10": frame_strs[:10],
                }
            if in_rot_any and "rotary_sample" not in concrete_samples:
                concrete_samples["rotary_sample"] = {
                    "qpc_ns": q,
                    "pos": pos,
                    "caller": "indexer" if in_rot_idx else "main",
                    "stack_top12": frame_strs[:12],
                }
            if pos == "activity" and "activity_sample" not in concrete_samples:
                concrete_samples["activity_sample"] = {
                    "qpc_ns": q,
                    "stack_top10": frame_strs[:10],
                }
        else:
            charge(last_q, q, cur_state, cur_detail, cur_reason)
            last_q = q
            if kind == "ready":
                cur_state, cur_detail, cur_reason = "ready", "ready", None
            elif ev[2]:
                cur_state, cur_detail, cur_reason = "running", "running", None
            elif ev[3] in ("Waiting", "Wait"):
                cur_state, cur_detail, cur_reason = "waiting", "waiting", ev[4]
            elif ev[3] == "Ready":
                cur_state, cur_detail, cur_reason = "ready", "ready", ev[4]
            elif ev[3] == "Standby":
                cur_state, cur_detail, cur_reason = "unknown", "standby", ev[4]
            else:
                cur_state, cur_detail, cur_reason = "unknown", f"other:{ev[3]}", ev[4]
    charge(last_q, int_q1, cur_state, cur_detail, cur_reason)

    # Identify what host API/scope overlapped the longest wait intervals
    wait_intervals.sort(key=lambda w: w["dur_ns"], reverse=True)
    for w in wait_intervals[:5]:
        ws0, ws1 = w["host_approx_start"], w["host_approx_end"]
        ovl_api = [
            {"name": r["name"], "dur_ns": r["end"] - r["start"]}
            for r in api_pid
            if r["tid"] == tid and r["end"] >= ws0 and r["start"] <= ws1
        ]
        ovl_sc = sorted(
            {s["name"] for s in worker_scopes if s["end"] >= ws0 and s["start"] <= ws1}
        )
        w["overlapping_api_count"] = len(ovl_api)
        w["overlapping_api_names"] = dict(Counter(x["name"] for x in ovl_api))
        w["overlapping_scopes"] = ovl_sc

    # 5. Rotary caller + operator shape breakdown (from t["operators"]!)
    rot_ops_by_caller: dict[str, Counter] = {"main": Counter(), "indexer": Counter()}
    rot_acts_by_caller: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {
        "main": [],
        "indexer": [],
    }
    for g in gpu:
        a = unique_issuer(g)
        if a is None:
            continue
        sc = scopes_for(a)
        if "wp55/rotary2d" in sc:
            caller = "indexer" if "wp55/indexer_rope" in sc else "main"
            rot_acts_by_caller[caller].append((g, a))

    cat_outside_rotary = Counter()
    for op in tl.get("operators", []):
        if op["tid"] != tid:
            continue
        s0, s1 = op["start"], op["end"]
        encl = [s["name"] for s in worker_scopes if s["start"] <= s0 and s1 <= s["end"]]
        sig = (op["name"], json.dumps(op["dims"]), json.dumps(op["types"]))
        if "wp55/rotary2d" in encl:
            caller = "indexer" if "wp55/indexer_rope" in encl else "main"
            rot_ops_by_caller[caller][sig] += 1
        elif op["name"] == "aten::cat":
            scope_key = (
                "router_qk"
                if "wp55/router_qk" in encl
                else ("dash_decode_direct" if "wp55/dash_decode" in encl else "other")
            )
            cat_outside_rotary[(scope_key, json.dumps(op["dims"]))] += 1

    rope_coords_ranges = [
        (s["start"], s["end"]) for s in worker_scopes if s["name"] == "wp55/rope_coords"
    ]
    rope_coords_acts = [
        (g, unique_issuer(g))
        for g in gpu
        if unique_issuer(g) is not None and "wp55/rope_coords" in scopes_for(unique_issuer(g))  # type: ignore[arg-type]
    ]

    # 6. Compare against chair's analysis.json and stacks.json
    chair_diffs: dict[str, Any] = {}
    checks = {
        "activity": len(gpu) == chair_a["activity"],
        "gaps": len(islands) - 1 == chair_a["gaps"],
        "total_gap_ns": sum(b["start"] - a["end"] for a, b in zip(islands, islands[1:]))
        == chair_a["total_gap_ns"],
        "busy_union_ns": union_ns([(g["start"], g["end"]) for g in gpu]) == chair_a["busy_union_ns"],
        "host_qpc_offset_ns": [dlo, dhi] == chair_a["host_qpc_offset_ns"],
        "host_device_offset_ns": [lo, hi] == chair_a["host_device_offset_ns"],
        "nominal_by_successor": nominal["by_successor"] == chair_a["nominal"]["by_successor"],
        "nominal_partition_ns": nominal["partition_ns"] == chair_a["nominal"]["partition_ns"],
        "nominal_empty_queue": nominal["empty_observed_queue"]
        == chair_a["nominal"]["empty_observed_queue"],
        "nominal_rotary_successor": nominal["rotary_successor"]
        == chair_a["nominal"]["rotary_successor"],
        "sensitivity": sensitivity == chair_a["sensitivity"],
        "rotary_device_union_ns": union_ns(
            [(g["start"], g["end"]) for lst in rot_acts_by_caller.values() for g, _ in lst]
        )
        == chair_a["rotary"]["device_union_ns"],
        "wpr_sample_count": sum(sample_pos.values())
        == chair_a["wpr_inside_activity_span"]["samples"],
    }
    if chair_s is not None:
        checks["stacks_sample_positions"] = dict(sample_pos) == chair_s["sample_positions"]
        checks["stacks_leaf_resolution"] = dict(leaf_res) == chair_s["leaf_resolution"]
        checks["stacks_scheduler_ns"] = dict(sched) == chair_s["scheduler_ns"]
        checks["stacks_rotary_samples"] = (
            rot_samples["any"] == chair_s["inside_rotary_host_scope_samples"]
        )
        checks["scheduler_sum_exact"] = sum(sched.values()) == (int_q1 - int_q0)
    chair_diffs["all_match"] = all(checks.values())
    chair_diffs["checks"] = checks

    return {
        "unit": unit,
        "pid": pid,
        "tid": tid,
        "activity_count": len(gpu),
        "categories": dict(Counter(g["cat"] for g in gpu)),
        "streams": sorted({g["stream"] for g in gpu}),
        "device_contexts": [list(x) for x in sorted(dev_contexts)],
        "overlap_pairs": overlap_pairs,
        "same_start_multi_islands": same_start_multi,
        "matched_unique": sum(unique_issuer(g) is not None for g in gpu),
        "worker_issued": sum(
            bool(unique_issuer(g) and unique_issuer(g)["tid"] == tid) for g in gpu  # type: ignore[index]
        ),
        "nonzero_queued": sum(bool(g["queued"]) for g in gpu),
        "nonzero_submitted": sum(bool(g["submitted"]) for g in gpu),
        "clocks": {
            "host_qpc_offset_ns": [dlo, dhi],
            "host_qpc_width_ns": dhi - dlo,
            "begin_interval_ns": begin_interval,
            "end_interval_ns": end_interval,
            "begin_end_overlap": begin_end_overlap,
            "host_device_raw_ns": [lo_raw, hi_raw],
            "host_device_offset_ns": [lo, hi],
            "host_device_width_ns": hi - lo,
            "diag_any_sync_hi_ns": tight_hi,
            "diag_pageable_dtoh_hi_ns": tight_dtoh_hi,
            "dev_to_qpc_width_ns": qhi - qlo,
        },
        "span_and_gaps": {
            "activities_span_ns": act_end - act_start,
            "busy_union_ns": union_ns([(g["start"], g["end"]) for g in gpu]),
            "gaps": len(islands) - 1,
            "total_gap_ns": sum(b["start"] - a["end"] for a, b in zip(islands, islands[1:])),
            "nominal": nominal,
            "sensitivity": sensitivity,
            "diag_if_pageable_dtoh_tightened": diag_tight_dtoh,
            "diag_if_stream_sync_tightened": diag_tight_stream,
        },
        "wpr_and_scheduler": {
            "etl_lost": tl["etl_lost"],
            "interior_qpc_ns": [int_q0, int_q1],
            "interior_dur_ns": int_q1 - int_q0,
            "sample_positions": dict(sample_pos),
            "leaf_resolution": dict(leaf_res),
            "rotary_host_scope_samples": rot_samples,
            "scheduler_ns": dict(sched),
            "scheduler_detailed_ns": dict(sched_detailed),
            "top_wait_intervals": wait_intervals[:5],
            "concrete_samples": concrete_samples,
        },
        "rotary": {
            "rotary2d_ranges": {
                "total": len(rot_scopes_all),
                "main": len(rot_scopes_main),
                "indexer": len(rot_scopes_idx),
            },
            "rotary2d_by_caller": {
                k: {
                    "activities": len(v),
                    "device_union_ns": union_ns([(g["start"], g["end"]) for g, _ in v]),
                    "host_issue_union_ns": union_ns([(a["start"], a["end"]) for _, a in v]),
                    "host_scope_union_ns": union_ns(
                        rot_scopes_main if k == "main" else rot_scopes_idx
                    ),
                    "operators": {
                        f"{nm} {dm} {tp}": cnt for (nm, dm, tp), cnt in rot_ops_by_caller[k].items()
                    },
                }
                for k, v in rot_acts_by_caller.items()
            },
            "cat_outside_rotary2d": {
                f"{sc} {dm}": cnt for (sc, dm), cnt in cat_outside_rotary.items()
            },
            "rope_coords": {
                "ranges": len(rope_coords_ranges),
                "host_scope_union_ns": union_ns(rope_coords_ranges),
                "activities": len(rope_coords_acts),
                "device_union_ns": union_ns([(g["start"], g["end"]) for g, _ in rope_coords_acts]),
            },
        },
        "chair_comparison": chair_diffs,
    }


def check_parity_and_clocks() -> dict[str, Any]:
    ref_win = read_json(REF_DIR / "window-001.json")
    ref_raw = read_json(REF_DIR / "raw-001.json")
    ref_page = read_json(REF_DIR / "page-001.json")

    pg_dir = WP58 / "page"
    win = read_json(pg_dir / "window-001.json")
    raw = read_json(pg_dir / "raw-001.json")
    page = read_json(pg_dir / "page-001.json")
    pclk = read_json(pg_dir / "page-clocks.json")
    psrc = read_json(pg_dir / "source.json")

    raw_keys = (
        "page", "points", "rgb_sha256", "width", "height", "source_sha256",
        "raw_output", "token_ids", "token_classes", "token_count",
    )
    parity = {
        "token_ids_exact": win["window_token_ids"] == ref_win["window_token_ids"],
        "id_count": len(win["window_token_ids"]),
        "raw_output_exact": win["raw_output"] == ref_win["raw_output"] == raw["raw_output"],
        "page_link_exact": page == ref_page,
        "raw_fields_exact": all(raw.get(k) == ref_raw.get(k) for k in raw_keys),
        "finish_reason_stop": win["finish_reason"] == "stop" == ref_win["finish_reason"],
        "eos_excluded": win["eos_id"] == 1 and win["eos_is_excluded_from_returned_ids"] is True,
        "pages_1_of_1": win["num_pages_out"] == 1 and win["expected_pages"] == 1,
        "prompt_len_279": win["prompt_len"] == ref_win["prompt_len"] == 279,
        "visual_tokens_273": win["visual_tokens"] == ref_win["visual_tokens"] == 273,
        "forward_count_364": win["forward_count"] == ref_win["forward_count"] == 364,
        "kernel_path_exact": win["kernel_path"] == ref_win["kernel_path"],
        "kwargs_exact": win["native_call_kwargs"] == ref_win["native_call_kwargs"],
        "guard_calls_exact": win.get("wp55_common_calls")
        == {"ngram_guard": 364, "page_guard": 364, "stream_put": 363},
    }
    parity["all_exact"] = all(v is True for k, v in parity.items() if k != "id_count")

    # Recompute clocks from raw integers
    outer_ns = pclk["outer_end_ns"] - pclk["outer_begin_ns"]
    inner_ns = pclk["inner_end_ns"] - pclk["inner_begin_ns"]
    m = win["clock_marks_ns"]
    post_first_ns = m["generate_end"] - m["first_token"]
    first_tok_ns = m["first_token"] - m["generate_start"]
    engine_ns = win["engine_end_ns"] - win["engine_begin_ns"]
    vram_res = win["vram"]["cuda_max_reserved_bytes"]

    sys.path.insert(0, str(ROOT / "workers/local_ocr"))
    from local_ocr import protocol as ocr_protocol  # noqa: PLC0415

    native_sha_match = {
        fn: sha256_file(pg_dir / fn) == expected
        for fn, expected in pclk["native_sha256"].items()
    }
    local_ocr_worker_sha_match = ocr_protocol.compute_worker_source_sha256() == psrc["worker_source"]
    wp58_worker_sha256 = sha256_file(WP58 / "worker.py")

    # Check page-01-setup.json line reference against wp55.py
    wp55_lines = (ROOT / "docs/research/WP-0055/harness/wp55.py").read_text(encoding="utf-8").splitlines()
    doc_line = next(
        (i + 1 for i, ln in enumerate(wp55_lines) if "astra.document(" in ln), None
    )
    obs_line = next(
        (i + 1 for i, ln in enumerate(wp55_lines) if "WindowObserver(eng.model, args.backend)" in ln),
        None,
    )
    setup_fail = read_json(COORD / "page-01-setup.json")

    return {
        "parity": parity,
        "native_sha256_match": native_sha_match,
        "local_ocr_worker_source_sha256_match": local_ocr_worker_sha_match,
        "wp58_worker_py_sha256": wp58_worker_sha256,
        "clocks_ns": {
            "outer_sync_ns": outer_ns,
            "inner_page_sync_ns": inner_ns,
            "outer_minus_inner_ns": outer_ns - inner_ns,
            "engine_ns": engine_ns,
            "first_token_after_gen_start_ns": first_tok_ns,
            "post_first_ns": post_first_ns,
            "window_wall_ns": pclk["window"]["end_ns"] - pclk["window"]["start_ns"],
            "wpr_handshake_before_window_ns": pclk["window"]["start_ns"] - pclk["wpr_request_ns"],
            "profiler_start_cost_ns": pclk["window"]["profiler_start_cost_ns"],
            "profiler_stop_cost_ns": pclk["window"]["profiler_stop_cost_ns"],
            "max_float_diff_vs_page_clocks_s": max(
                abs(outer_ns / 1e9 - pclk["clocks"]["outer_sync_s"]),
                abs(inner_ns / 1e9 - pclk["clocks"]["inner_page_sync_s"]),
                abs(post_first_ns / 1e9 - pclk["clocks"]["post_first_s"]),
                abs(first_tok_ns / 1e9 - pclk["clocks"]["first_token_after_generate_start_s"]),
                abs(engine_ns / 1e9 - pclk["clocks"]["engine_s"]),
            ),
        },
        "resources": {
            "vram_reserved_bytes": vram_res,
            "vram_ok": vram_res <= VRAM_LIMIT_BYTES,
            "outer_time_ok": outer_ns <= CALL_LIMIT_NS,
            "teardown_ok": pclk["teardown"]["ok"],
            "page_01_setup_failed_line_331_exact": obs_line == 331,
            "page_01_setup_doc_call_actual_line": doc_line,
            "page_01_setup_cited_line": setup_fail["source_document_invocation"],
        },
    }


def main() -> int:
    out_dir = WP58 / "review"
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {
        "control": replay_timeline("control", WP58 / "control"),
        "page": replay_timeline("page", WP58 / "page"),
        "page_parity_and_clocks": check_parity_and_clocks(),
    }
    payload = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    (out_dir / "replay_results.json").write_bytes(payload.encode("utf-8"))
    # Print concise highlights
    for u in ("control", "page"):
        d = result[u]
        print(f"=== {u.upper()} | chair_all_match={d['chair_comparison']['all_match']} ===")
        print("  checks:", d["chair_comparison"]["checks"])
        print("  clocks:", d["clocks"])
        print("  by_succ:", d["span_and_gaps"]["nominal"]["by_successor"])
        print("  part_ns:", d["span_and_gaps"]["nominal"]["partition_ns"])
        print("  part_mid:", d["span_and_gaps"]["nominal"]["partition_midpoint_ns"])
        print("  empty_q:", d["span_and_gaps"]["nominal"]["empty_observed_queue"])
        print("  diag_stream_tight:", d["span_and_gaps"]["diag_if_stream_sync_tightened"])
        print("  sched:", d["wpr_and_scheduler"]["scheduler_detailed_ns"])
        print("  top_waits:", d["wpr_and_scheduler"]["top_wait_intervals"][:3])
        if u == "page":
            print("  rotary_caller:", {k: {kk: vv for kk, vv in v.items() if kk != "operators"} for k, v in d["rotary"]["rotary2d_by_caller"].items()})
            print("  rotary_ops_main:", d["rotary"]["rotary2d_by_caller"]["main"]["operators"])
            print("  rotary_ops_idx :", d["rotary"]["rotary2d_by_caller"]["indexer"]["operators"])
            print("  cat_outside    :", d["rotary"]["cat_outside_rotary2d"])
            print("  rope_coords    :", d["rotary"]["rope_coords"])
            print("  rot_succ_caller:", d["span_and_gaps"]["nominal"]["rotary_by_caller_successor"])
            print("  rot_samples    :", d["wpr_and_scheduler"]["rotary_host_scope_samples"])
            print("  concrete       :", d["wpr_and_scheduler"]["concrete_samples"])
    print("\n=== PARITY & CLOCKS ===")
    print(json.dumps(result["page_parity_and_clocks"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
