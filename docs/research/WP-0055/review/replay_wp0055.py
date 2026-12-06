#!/usr/bin/env python3
"""WP-0055 independent CPU-only saved-results replay and schema adapter (stdlib only).

Role: eld-math-reviewer (independent non-author reviewer).
Imports and runs the frozen checker docs/research/WP-0055/review/check_wp0055.py
(commit 532b87c65b35ed577d8b9b210190f55fae628ede) unchanged against:
  1. All three published WP-0015 dense archives (ab, ba, profile).
  2. The frozen WP-0055 saved evidence at 48f36fa763681f029bc1c3c2f08bb1ede9b558de.

Independently recomputes from raw saved bytes:
  - All outer, inner, page, engine, native_infer, and post-first clocks from raw ns.
  - Complete parity (IDs, raw_output, page-001, raw-001, prediction, stop, pages,
    prompt_len, visual_tokens, forward_count, kernel_path, kwargs, guard/stream counts).
  - Exact AB, BA, A/A, B/B spreads and denominators, VRAM/time/teardown gates.
  - Both compressed Kineto complete-event projections (02-B1 and 03-B2), overall and
    split by sampled decode step d=201 (S=480, aligned) vs d=202 (S=481, padded),
    keeping kernel vs full device unions, overlap, gaps, correlation coverage, host
    durations, runtime sync waits, shapes, outliers, and intervals.json diffs distinct.
  - Supervision/occupancy telemetry from docs/coordination/WP-0055/returns/suite-01.json.

Pure Python stdlib only. Zero torch, CUDA, NVML, or network imports.
"""

from __future__ import annotations

import bisect
from collections import Counter, defaultdict
import datetime as dt
import gzip
import hashlib
import json
import pathlib
import statistics
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

import check_wp0055 as chk  # noqa: E402  (frozen at 532b87c65b35ed577d8b9b210190f55fae628ede)

EVIDENCE_DIR = REPO_ROOT / "docs/research/WP-0055/evidence"
COORD_DIR = REPO_ROOT / "docs/coordination/WP-0055"

DEVICE_CATS = {"kernel", "gpu_memcpy", "gpu_memset"}
HOST_CATS = {"cuda_runtime", "cuda_driver"}
REQUIRED_LABELS_MAP = {
    "rotary": ("rotary2d", "rope_coords", "indexer_rope"),
    "index_concat": ("index concat (source-local direct cat)",),
    "index_pad": ("block_scores",),  # verified via aten::constant_pad_nd in d=202
    "kv_bf16_concat": ("cache_update",),
    "kv_fp32_cast": ("attention conversion/copy (shape recorded in projection)",),
    "block_reduction": ("block_scores",),
    "topk_route": ("route_select", "entmax"),
    "main_attention": ("decode_attend", "dash_decode"),
    "moe": ("moe", "moe_gate", "moe_infer", "mlp"),
    "host_issue_wait": ("cuda_runtime",),
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: pathlib.Path) -> Any:
    return json.loads(path.read_bytes().decode("utf-8"))


def rel_path(path: pathlib.Path) -> str:
    return path.resolve().relative_to(REPO_ROOT).as_posix()


def recompute_clocks_from_raw(asgn: Dict[str, Any], win: Dict[str, Any]) -> Dict[str, Any]:
    cns = asgn["clock_ns"]
    pns = asgn["page_clocks_ns"]
    cm = win["clock_marks_ns"]

    outer_sync_s = (cns["sync_end_ns"] - cns["sync_begin_ns"]) / 1e9
    inner_page_sync_s = (cns["page_end_ns"] - cns["page_begin_ns"]) / 1e9
    page_elapsed_s = (pns["document_committed_ns"] - pns["accepted_ns"]) / 1e9
    engine_s = (win["engine_end_ns"] - win["engine_begin_ns"]) / 1e9
    native_infer_s = win["native_infer_ms"] / 1e3
    post_first_gen_end_s = (cm["generate_end"] - cm["first_token"]) / 1e9
    post_first_last_tok_s = (cm["last_token"] - cm["first_token"]) / 1e9
    time_minus_prefill_s = win["time_s"] - win["prefill_time_s"]
    first_tok_after_gen_start_s = (cm["first_token"] - cm["generate_start"]) / 1e9
    build_inputs_s = (cm["build_inputs_end"] - cm["build_inputs_start"]) / 1e9
    vision_s = (cm["vision_end_end"] - cm["vision_start_start"]) / 1e9
    b_outside_inner_s = outer_sync_s - inner_page_sync_s
    b_arm_pre_page_s = (cns["page_begin_ns"] - cns["sync_begin_ns"]) / 1e9
    b_disarm_export_post_page_s = (cns["sync_end_ns"] - cns["page_end_ns"]) / 1e9

    recomputed = {
        "outer_sync_s": outer_sync_s,
        "inner_page_sync_s": inner_page_sync_s,
        "page_elapsed_s": page_elapsed_s,
        "engine_s": engine_s,
        "native_infer_s": native_infer_s,
        "post_first_gen_end_s": post_first_gen_end_s,
        "post_first_last_tok_s": post_first_last_tok_s,
        "time_minus_prefill_s": time_minus_prefill_s,
        "first_token_after_generate_start_s": first_tok_after_gen_start_s,
        "build_inputs_s": build_inputs_s,
        "vision_s": vision_s,
        "arm_pre_page_s": b_arm_pre_page_s,
        "disarm_export_post_page_s": b_disarm_export_post_page_s,
        "outer_minus_inner_s": b_outside_inner_s,
        "mean_ms_per_token_post_first": (
            post_first_gen_end_s * 1000.0 / len(win["window_token_ids"])
            if win.get("window_token_ids")
            else None
        ),
    }

    # Verify exact agreement with published floats in observations.json
    obs_clks = asgn["clocks"]
    compare_map = {
        "outer_sync_s": "outer_sync_s",
        "inner_page_sync_s": "inner_page_sync_s",
        "page_elapsed_s": "page_elapsed_s",
        "engine_s": "engine_s",
        "native_infer_s": "native_infer_s",
        "post_first_gen_end_s": "post_first_s",
        "first_token_after_generate_start_s": "first_token_after_generate_start_s",
    }
    diffs = {
        k: abs(recomputed[k] - obs_clks[ok])
        for k, ok in compare_map.items()
        if obs_clks.get(ok) is not None
    }
    recomputed["max_abs_diff_vs_observations_s"] = max(diffs.values()) if diffs else 0.0
    recomputed["clock_diffs_vs_observations_s"] = diffs
    return recomputed


def replay_trace_projection(
    row_dir: pathlib.Path,
    observer_json: Dict[str, Any],
    saved_intervals: Dict[str, Any],
    tags_json: Dict[str, Any],
) -> Dict[str, Any]:
    """Independent replay of compressed Kineto complete-event projection."""
    gz_path = row_dir / "trace.json.gz"
    gz_bytes = gz_path.read_bytes()
    gz_sha = hashlib.sha256(gz_bytes).hexdigest()
    proj = json.loads(gzip.decompress(gz_bytes).decode("ascii"))
    cols = proj["columns"]
    rows = proj["records"]

    expected_cols = [
        "ts_us",
        "dur_us",
        "category",
        "name",
        "pid",
        "tid",
        "external_id",
        "correlation",
        "stream",
        "input_dims",
    ]
    if cols != expected_cols:
        raise ValueError(f"Unexpected projection columns in {row_dir.name}: {cols}")

    ts, dur, cat, name, pid, tid, ext, corr, stream, shape = range(len(cols))

    cat_counts_all = dict(Counter(r[cat] for r in rows))
    raw_trace_sha_matches = proj["source_sha256"] == observer_json["trace"]["sha256"]

    # Build maps of cpu_ops and host launches
    ops_by_ext: Dict[Any, List[list]] = defaultdict(list)
    launches_by_corr: Dict[Any, List[list]] = defaultdict(list)
    all_tags: List[list] = []
    for r in rows:
        c = r[cat]
        if c == "cpu_op" and r[ext] is not None:
            ops_by_ext[r[ext]].append(r)
        elif c in HOST_CATS and r[corr] is not None:
            launches_by_corr[r[corr]].append(r)
        elif c == "user_annotation" and r[name].startswith("wp55/"):
            all_tags.append(r)

    multi_ext_cpu_ops = sum(1 for v in ops_by_ext.values() if len(v) > 1)
    ops_last = {k: v[-1] for k, v in ops_by_ext.items()}

    # Two lane sort orders: (1) ts only (as in trace_account.py), (2) (ts, -dur) (strict outer-before-inner tie break)
    def build_scope_fn(tag_list: List[list], tie_break_dur: bool):
        lanes: Dict[Tuple[Any, Any], List[list]] = defaultdict(list)
        for t in tag_list:
            lanes[(t[pid], t[tid])].append(t)
        for lane in lanes.values():
            if tie_break_dur:
                lane.sort(key=lambda r: (r[ts], -r[dur]))
            else:
                lane.sort(key=lambda r: r[ts])
        starts = {k: [r[ts] for r in lane] for k, lane in lanes.items()}

        def scope(r: list) -> str:
            k = (r[pid], r[tid])
            last = bisect.bisect_right(starts.get(k, []), r[ts])
            if not last:
                return "outside tags"
            for i in range(last - 1, -1, -1):
                t = lanes[k][i]
                if t[ts] <= r[ts] and r[ts] + r[dur] <= t[ts] + t[dur] + 0.001:
                    return t[name][5:]
            return "outside tags"

        return scope

    scope_tie = build_scope_fn(all_tags, tie_break_dur=True)
    scope_plain = build_scope_fn(all_tags, tie_break_dur=False)

    # Identify exact window boundaries [t0, t1] and per-decode brackets (d=201, d=202)
    t0_all = min(t[ts] for t in all_tags)
    t1_all = max(t[ts] + t[dur] for t in all_tags)

    mf_tags = sorted([t for t in all_tags if t[name] == "wp55/model_forward"], key=lambda r: r[ts])
    sp_tags = sorted([t for t in all_tags if t[name] == "wp55/stream_put"], key=lambda r: r[ts])
    if len(mf_tags) != 2 or len(sp_tags) != 2:
        raise ValueError(f"Expected 2 model_forward and 2 stream_put tags, got {len(mf_tags)}, {len(sp_tags)}")

    # Step 201 runs from mf_tags[0].ts up to mf_tags[1].ts (contiguous partition of [t0_all, t1_all]);
    # Also check strict tag-span [mf_tags[0].ts, sp_tags[0].end] vs [mf_tags[0].ts, mf_tags[1].ts]
    # Note: trace_account/intervals.json splits tags by decode (201 vs 202), let's check BOTH contiguous
    # and strict-tag-span boundaries!
    t_split = mf_tags[1][ts]
    step_windows = {
        "all": (t0_all, t1_all),
        "201": (mf_tags[0][ts], t_split),
        "202": (t_split, t1_all),
        "201_to_stream_put": (mf_tags[0][ts], sp_tags[0][ts] + sp_tags[0][dur]),
        "inter_201_202_gap": (sp_tags[0][ts] + sp_tags[0][dur], mf_tags[1][ts]),
    }

    # Inspect unclipped device events outside [t0_all, t1_all]
    unclipped_device_events = []
    tie_break_diffs = 0
    for r in rows:
        if r[cat] not in DEVICE_CATS:
            continue
        r_end = r[ts] + r[dur]
        assoc = launches_by_corr.get(r[corr], [])
        if len(assoc) == 1:
            if scope_tie(assoc[0]) != scope_plain(assoc[0]):
                tie_break_diffs += 1
        if r_end <= t0_all or r[ts] >= t1_all:
            host = assoc[0] if len(assoc) == 1 else None
            op = ops_last.get(host[ext]) if host is not None else None
            unclipped_device_events.append({
                "category": r[cat],
                "name": r[name],
                "ts_us": r[ts],
                "dur_us": r[dur],
                "rel_to_t1_us": r[ts] - t1_all,
                "rel_to_t0_us": r[ts] - t0_all,
                "correlation": r[corr],
                "host_runtime": host[name] if host else None,
                "host_ts_rel_t1_us": (host[ts] - t1_all) if host else None,
                "cpu_op": op[name] if op else None,
                "input_dims": op[shape] if op else None,
            })

    def analyze_window(win_start: float, win_end: float, tag_subset: Optional[List[list]] = None) -> Dict[str, Any]:
        scope_fn = build_scope_fn(tag_subset, tie_break_dur=True) if tag_subset is not None else scope_tie
        dev_iv: List[Tuple[float, float]] = []
        kern_iv: List[Tuple[float, float]] = []
        memcpy_iv: List[Tuple[float, float]] = []
        memset_iv: List[Tuple[float, float]] = []
        dev_by_cat = Counter()
        coverage = Counter()
        gaps_us: List[float] = []
        streams = Counter()
        groups_dev: Dict[str, List[Tuple[float, float]]] = defaultdict(list)
        groups_kern: Dict[str, List[Tuple[float, float]]] = defaultdict(list)
        groups_memcpy: Dict[str, List[Tuple[float, float]]] = defaultdict(list)
        group_counts = Counter()
        group_ops: Dict[str, Counter] = defaultdict(Counter)
        outside_details: List[Dict[str, Any]] = []
        memcpy_details: Counter = Counter()
        pad_ops: List[Dict[str, Any]] = []
        index_cat_shapes: Counter = Counter()
        cache_cat_shapes: Counter = Counter()
        attn_conv_shapes: Counter = Counter()
        top_kernels: List[Tuple[float, str, str, str, Any]] = []

        for r in rows:
            if r[cat] not in DEVICE_CATS:
                continue
            l = max(win_start, r[ts])
            u = min(win_end, r[ts] + r[dur])
            if l >= u:
                continue
            iv = (l * 1000.0, u * 1000.0)  # ns for check_wp0055.interval_union_ns
            dev_iv.append(iv)
            dev_by_cat[r[cat]] += 1
            streams[r[stream]] += 1
            if r[cat] == "kernel":
                kern_iv.append(iv)
            elif r[cat] == "gpu_memcpy":
                memcpy_iv.append(iv)
            elif r[cat] == "gpu_memset":
                memset_iv.append(iv)

            assoc = launches_by_corr.get(r[corr], [])
            if len(assoc) != 1:
                label = "unmatched or ambiguous correlation"
                coverage[label] += 1
                op_name = ""
                op_shape = None
                host = None
            else:
                host = assoc[0]
                tag = scope_fn(host)
                op = ops_last.get(host[ext])
                op_name = op[name] if op else ""
                op_shape = op[shape] if op else None
                label = tag
                if tag == "dash_decode" and op_name == "aten::cat":
                    label = "index concat (source-local direct cat)"
                    index_cat_shapes[str(op_shape)] += 1
                elif tag == "cache_update" and op_name == "aten::cat":
                    cache_cat_shapes[str(op_shape)] += 1
                elif tag == "decode_attend" and op and op_name in {"aten::_to_copy", "aten::copy_", "aten::to"}:
                    label = "attention conversion/copy (shape recorded in projection)"
                    attn_conv_shapes[str(op_shape)] += 1
                if tag == "block_scores" and "pad" in op_name.lower():
                    pad_ops.append({"op": op_name, "shape": op_shape, "dev_cat": r[cat], "dur_us": u - l})
                if r[cat] == "gpu_memcpy":
                    memcpy_details[(label, r[name], op_name)] += 1
                if label == "outside tags":
                    outside_details.append({
                        "dev_cat": r[cat],
                        "dev_name": r[name],
                        "dur_us": round(u - l, 3),
                        "ts_rel_start_ms": round((l - win_start) / 1000.0, 3),
                        "host_runtime": host[name],
                        "cpu_op": op_name,
                        "input_dims": op_shape,
                        "correlation": r[corr],
                    })
                coverage["unique correlation"] += 1
                gaps_us.append(r[ts] - host[ts])

            groups_dev[label].append(iv)
            if r[cat] == "kernel":
                groups_kern[label].append(iv)
            elif r[cat] == "gpu_memcpy":
                groups_memcpy[label].append(iv)
            group_counts[label] += 1
            group_ops[label][op_name] += 1
            top_kernels.append((u - l, label, r[cat], r[name], op_name))

        span_ns = (win_end - win_start) * 1000.0
        dev_u = chk.interval_union_ns(dev_iv, span_ns=span_ns)
        kern_u = chk.interval_union_ns(kern_iv, span_ns=span_ns)
        memcpy_u = chk.interval_union_ns(memcpy_iv, span_ns=span_ns)
        memset_u = chk.interval_union_ns(memset_iv, span_ns=span_ns)

        # Host runtime / sync analysis inside [win_start, win_end]
        host_runtime_counts = Counter()
        host_runtime_dur_us = defaultdict(float)
        host_sync_by_tag = defaultdict(lambda: {"count": 0, "dur_us": 0.0})
        cpu_op_count_in_win = 0
        cpu_op_top_level_iv: List[Tuple[float, float]] = []
        runtime_all_iv: List[Tuple[float, float]] = []
        for r in rows:
            l = max(win_start, r[ts])
            u = min(win_end, r[ts] + r[dur])
            if l >= u:
                continue
            if r[cat] in HOST_CATS:
                host_runtime_counts[r[name]] += 1
                host_runtime_dur_us[r[name]] += (u - l)
                runtime_all_iv.append((l * 1000.0, u * 1000.0))
                if any(tok in r[name] for tok in ("Synchronize", "Memcpy")):
                    tg = scope_fn(r)
                    host_sync_by_tag[f"{tg}::{r[name]}"]["count"] += 1
                    host_sync_by_tag[f"{tg}::{r[name]}"]["dur_us"] += (u - l)
            elif r[cat] == "cpu_op":
                cpu_op_count_in_win += 1
                cpu_op_top_level_iv.append((l * 1000.0, u * 1000.0))

        runtime_u = chk.interval_union_ns(runtime_all_iv, span_ns=span_ns)
        cpu_op_u = chk.interval_union_ns(cpu_op_top_level_iv, span_ns=span_ns)

        # Per-tag host wall durations from Kineto user_annotation inside [win_start, win_end]
        host_tag_dur_ms: Dict[str, List[float]] = defaultdict(list)
        for t in all_tags:
            if t[ts] >= win_start - 0.001 and t[ts] + t[dur] <= win_end + 0.001:
                host_tag_dur_ms[t[name][5:]].append(t[dur] / 1000.0)

        groups_out = {}
        for g in sorted(groups_dev):
            gd = chk.interval_union_ns(groups_dev[g], span_ns=span_ns)
            gk = chk.interval_union_ns(groups_kern[g], span_ns=span_ns)
            gm = chk.interval_union_ns(groups_memcpy[g], span_ns=span_ns)
            groups_out[g] = {
                "events": group_counts[g],
                "kernel_events": gk["count"],
                "gpu_memcpy_events": gm["count"],
                "clipped_device_union_ms": gd["union_busy_ns"] / 1e6,
                "clipped_device_sum_ms": gd["sum_kernel_ns"] / 1e6,
                "clipped_device_overlap_ms": gd["overlap_ns"] / 1e6,
                "clipped_kernel_union_ms": gk["union_busy_ns"] / 1e6,
                "clipped_memcpy_union_ms": gm["union_busy_ns"] / 1e6,
            }

        top_kernels.sort(key=lambda x: -x[0])
        return {
            "span_ms": (win_end - win_start) / 1000.0,
            "span_ns": span_ns,
            "device_events_clipped_by_cat": dict(dev_by_cat),
            "streams": {str(k): v for k, v in streams.items()},
            "coverage": dict(coverage),
            "device_interval_union_ms": dev_u["union_busy_ns"] / 1e6,
            "device_sum_ms": dev_u["sum_kernel_ns"] / 1e6,
            "device_overlap_ms": dev_u["overlap_ns"] / 1e6,
            "kernel_union_ms": kern_u["union_busy_ns"] / 1e6,
            "kernel_sum_ms": kern_u["sum_kernel_ns"] / 1e6,
            "kernel_overlap_ms": kern_u["overlap_ns"] / 1e6,
            "gpu_memcpy_union_ms": memcpy_u["union_busy_ns"] / 1e6,
            "gpu_memcpy_sum_ms": memcpy_u["sum_kernel_ns"] / 1e6,
            "gpu_memset_union_ms": memset_u["union_busy_ns"] / 1e6,
            "without_traced_device_activity_ms": dev_u["idle_gap_ns"] / 1e6,
            "traced_device_fraction": dev_u["busy_fraction"],
            "traced_kernel_fraction": kern_u["busy_fraction"],
            "launch_to_device_start_us": {
                "min": min(gaps_us) if gaps_us else None,
                "median": statistics.median(gaps_us) if gaps_us else None,
                "p95": sorted(gaps_us)[int(0.95 * (len(gaps_us) - 1))] if gaps_us else None,
                "max": max(gaps_us) if gaps_us else None,
            },
            "host_activity_in_window": {
                "cpu_op_count": cpu_op_count_in_win,
                "cpu_op_union_ms": cpu_op_u["union_busy_ns"] / 1e6,
                "cpu_op_union_fraction": cpu_op_u["busy_fraction"],
                "cuda_runtime_union_ms": runtime_u["union_busy_ns"] / 1e6,
                "cuda_runtime_union_fraction": runtime_u["busy_fraction"],
                "top_cuda_runtime_by_total_ms": [
                    {
                        "name": k,
                        "count": host_runtime_counts[k],
                        "total_ms": round(v / 1000.0, 4),
                    }
                    for k, v in sorted(host_runtime_dur_us.items(), key=lambda x: -x[1])[:10]
                ],
                "sync_and_memcpy_runtime_by_tag": {
                    k: {"count": v["count"], "total_ms": round(v["dur_us"] / 1000.0, 4)}
                    for k, v in sorted(host_sync_by_tag.items(), key=lambda x: -x[1]["dur_us"])[:15]
                },
            },
            "host_tag_wall_ms": {
                k: {
                    "count": len(v),
                    "sum_ms": round(sum(v), 4),
                    "mean_ms": round(sum(v) / len(v), 4),
                }
                for k, v in sorted(host_tag_dur_ms.items())
            },
            "groups": groups_out,
            "outside_tag_device_events": outside_details,
            "gpu_memcpy_breakdown": [
                {"group": k[0], "memcpy": k[1], "cpu_op": k[2], "count": v}
                for k, v in memcpy_details.most_common()
            ],
            "block_scores_pad_device_events": {
                "count": len(pad_ops),
                "total_dur_ms": round(sum(x["dur_us"] for x in pad_ops) / 1000.0, 4),
                "shapes": dict(Counter(str(x["shape"]) for x in pad_ops)),
                "ops": dict(Counter(x["op"] for x in pad_ops)),
            },
            "selected_op_shapes": {
                "index_concat_aten_cat": dict(index_cat_shapes),
                "cache_update_aten_cat": dict(cache_cat_shapes),
                "decode_attend_conversion_copy": dict(attn_conv_shapes),
            },
            "top_10_longest_device_events": [
                {
                    "dur_ms": round(x[0] / 1000.0, 4),
                    "group": x[1],
                    "cat": x[2],
                    "name": x[3][:120],
                    "cpu_op": x[4],
                }
                for x in top_kernels[:10]
            ],
            "device_intervals_ns_count": len(dev_iv),
        }

    # Analyze overall and per-step
    tags_201 = [t for t in all_tags if t[ts] < t_split]
    tags_202 = [t for t in all_tags if t[ts] >= t_split]
    res_all = analyze_window(t0_all, t1_all, all_tags)
    res_201 = analyze_window(mf_tags[0][ts], t_split, tags_201)
    res_202 = analyze_window(t_split, t1_all, tags_202)
    res_201_strict = analyze_window(mf_tags[0][ts], sp_tags[0][ts] + sp_tags[0][dur], tags_201)
    res_inter_gap = analyze_window(sp_tags[0][ts] + sp_tags[0][dur], mf_tags[1][ts], all_tags)

    # Cross-check against saved intervals.json (overall and by_decode 201/202)
    def compare_with_saved(mine: Dict[str, Any], saved: Dict[str, Any]) -> Dict[str, Any]:
        scalar_keys = (
            "span_ms",
            "device_interval_union_ms",
            "kernel_union_ms",
            "without_traced_device_activity_ms",
            "traced_device_fraction",
        )
        sdiffs = {k: abs(mine[k] - saved[k]) for k in scalar_keys}
        cov_match = mine["coverage"] == saved["coverage"]
        group_diffs = {}
        all_g = sorted(set(mine["groups"]) | set(saved["groups"]))
        for g in all_g:
            mg = mine["groups"].get(g)
            sg = saved["groups"].get(g)
            if mg is None or sg is None:
                group_diffs[g] = {"missing_in_one": True}
            else:
                ev_diff = mg["events"] - sg["events"]
                ms_diff = abs(mg["clipped_device_union_ms"] - sg["clipped_device_union_ms"])
                if ev_diff != 0 or ms_diff > 1e-9:
                    group_diffs[g] = {"event_diff": ev_diff, "ms_diff": ms_diff}
        return {
            "max_scalar_diff": max(sdiffs.values()),
            "scalar_diffs": sdiffs,
            "coverage_exact": cov_match,
            "group_mismatches": group_diffs,
            "saved_events_by_category_is_whole_trace": (
                saved.get("events_by_category", {}).get("kernel") == cat_counts_all.get("kernel")
            ),
        }

    # Check host tags.json vs Kineto user_annotation counts
    tags_recs = tags_json["records"]
    tags_by_decode = Counter((r["decode"], r["tag"]) for r in tags_recs)
    tags_host_ms_by_decode: Dict[str, Dict[str, float]] = {"201": defaultdict(float), "202": defaultdict(float)}
    for r in tags_recs:
        dk = str(r["decode"])
        if dk in tags_host_ms_by_decode:
            tags_host_ms_by_decode[dk][r["tag"]] += (r["host_end_ns"] - r["host_start_ns"]) / 1e6

    # Check required trace labels present for check_wp0055.py
    present_groups = set(res_all["groups"].keys())
    present_runtime = {x["name"] for x in res_all["host_activity_in_window"]["top_cuda_runtime_by_total_ms"]}
    labels_present = []
    for req_lbl, srcs in REQUIRED_LABELS_MAP.items():
        if req_lbl == "index_pad":
            if res_202["block_scores_pad_device_events"]["count"] > 0 and res_201["block_scores_pad_device_events"]["count"] == 0:
                labels_present.append(req_lbl)
        elif req_lbl == "host_issue_wait":
            if cat_counts_all.get("cuda_runtime", 0) > 0:
                labels_present.append(req_lbl)
        elif any(s in present_groups for s in srcs):
            labels_present.append(req_lbl)

    # Raw clipped device intervals (ns) for check_wp0055.interval_union_ns
    clipped_dev_intervals_ns = []
    for r in rows:
        if r[cat] not in DEVICE_CATS:
            continue
        l = max(t0_all, r[ts])
        u = min(t1_all, r[ts] + r[dur])
        if l < u:
            clipped_dev_intervals_ns.append([l * 1000.0, u * 1000.0])

    return {
        "projection_file": rel_path(gz_path),
        "projection_sha256": gz_sha,
        "projection_bytes": len(gz_bytes),
        "projection_rows": len(rows),
        "raw_trace_source_sha256": proj["source_sha256"],
        "raw_trace_sha256_matches_observer": raw_trace_sha_matches,
        "events_by_category_whole_projection": cat_counts_all,
        "multi_cpu_op_shared_external_id_count": multi_ext_cpu_ops,
        "scope_tie_break_diffs_vs_ts_only": tie_break_diffs,
        "unclipped_device_events_outside_t0_t1": unclipped_device_events,
        "all_window": res_all,
        "decode_201_S480_aligned": res_201,
        "decode_202_S481_padded": res_202,
        "decode_201_to_stream_put_only": {
            "span_ms": res_201_strict["span_ms"],
            "device_events_clipped": sum(res_201_strict["device_events_clipped_by_cat"].values()),
            "device_interval_union_ms": res_201_strict["device_interval_union_ms"],
        },
        "inter_step_gap_201_to_202": {
            "span_ms": res_inter_gap["span_ms"],
            "device_events_clipped": sum(res_inter_gap["device_events_clipped_by_cat"].values()),
            "device_interval_union_ms": res_inter_gap["device_interval_union_ms"],
            "outside_tag_device_events": res_inter_gap["outside_tag_device_events"],
        },
        "tags_json_summary": {
            "record_count": len(tags_recs),
            "decode_201_tag_sum_ms": {k: round(v, 4) for k, v in sorted(tags_host_ms_by_decode["201"].items())},
            "decode_202_tag_sum_ms": {k: round(v, 4) for k, v in sorted(tags_host_ms_by_decode["202"].items())},
        },
        "comparison_vs_saved_intervals_json": {
            "overall": compare_with_saved(res_all, saved_intervals),
            "decode_201": compare_with_saved(res_201, saved_intervals["by_decode"]["201"]),
            "decode_202": compare_with_saved(res_202, saved_intervals["by_decode"]["202"]),
        },
        "checker_trace_adapter_payload": {
            "host_device_correlated": (
                res_all["coverage"].get("unique correlation", 0) > 0
                and res_all["coverage"].get("unmatched or ambiguous correlation", 0) == 0
            ),
            "sampled_steps": [201, 202],
            "sampling_explicitly_scoped": True,
            "span_ns": res_all["span_ns"],
            "device_intervals_ns": clipped_dev_intervals_ns,
            "uses_occupancy_as_busy_fraction": False,
            "labels_present": labels_present,
            "block_boundary_mod32_reported": True,
        },
    }


def analyze_supervision_telemetry(suite_return: Dict[str, Any], observations: Dict[str, Any]) -> Dict[str, Any]:
    """Map suite-01 telemetry samples onto cold load, warmup, A1, B1, B2, A2 phases."""
    samples = suite_return["samples"]
    progress = observations["progress"]

    def parse_iso(s: str) -> float:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

    # Use precise progress ns anchored to suite start UTC? Progress has 1s UTC strings;
    # better: anchor ns -> UTC epoch using the median offset across all 15 progress marks.
    offsets = [parse_iso(p["utc"]) - p["ns"] / 1e9 for p in progress]
    epoch_offset = statistics.median(offsets)

    phases = {}
    by_step = defaultdict(dict)
    for p in progress:
        by_step[p["step"]][p["phase"]] = p["ns"] / 1e9 + epoch_offset

    phase_stats = {}
    for step in ("load", "00-warmup", "01-A1", "02-B1", "03-B2", "04-A2"):
        if "start" not in by_step[step] or "end" not in by_step[step]:
            continue
        t0, t1 = by_step[step]["start"], by_step[step]["end"]
        pts = [s for s in samples if t0 <= parse_iso(s["utc"]) <= t1]
        if pts:
            used = [p["used_MiB"] for p in pts]
            free = [p["free_MiB"] for p in pts]
            util = [p["utilization_pct"] for p in pts]
            phase_stats[step] = {
                "sample_count": len(pts),
                "used_MiB_min_max": [min(used), max(used)],
                "free_MiB_min_max": [min(free), max(free)],
                "util_pct_min_median_max": [min(util), statistics.median(util), max(util)],
            }
        else:
            phase_stats[step] = {"sample_count": 0}

    return {
        "unit": suite_return["unit"],
        "child_return": suite_return["child_return"],
        "launcher_return": suite_return["launcher_return"],
        "error": suite_return["error"],
        "supervisor_token": suite_return["supervisor_token"],
        "exclusive_research_job_with_desktop_contexts": suite_return["exclusive_research_job_with_desktop_contexts"],
        "desktop_context_count": len(suite_return["return_census"]["observed_contexts"]),
        "observed_start_free_MiB": suite_return["observed_start_free_MiB"],
        "observed_final_free_MiB": suite_return["observed_final_free_MiB"],
        "peak_device_used_MiB": suite_return["peak_device_used_MiB"],
        "device_util_pct_range": suite_return["device_util_pct_range"],
        "telemetry_samples": suite_return["telemetry_samples"],
        "elapsed_supervised_s": suite_return["elapsed_supervised_s"],
        "by_phase": phase_stats,
    }


def main() -> int:
    # 1. Run frozen checker against archived WP-0015 references
    archive_check = chk.verify_archived_dense_records(REPO_ROOT)
    ref_bundle = chk.load_archive_reference(REPO_ROOT)

    # 2. Load WP-0055 frozen evidence & coordination receipts
    observations = load_json(EVIDENCE_DIR / "observations.json")
    suite_return = load_json(COORD_DIR / "returns/suite-01.json")
    suite_lease = load_json(COORD_DIR / "leases/suite-01.json")
    qual_json = load_json(COORD_DIR / "qualification.json")
    freeze_json = load_json(COORD_DIR / "evidence-freeze.json")
    admission_json = load_json(COORD_DIR / "admission.json")

    orig_hashes = observations["original_file_hashes"]
    file_hash_checks: Dict[str, Any] = {}
    recomputed_rows: Dict[str, Any] = {}
    trace_replays: Dict[str, Any] = {}
    adapted_calls: List[Dict[str, Any]] = []

    teardown_ok = bool(observations["teardown"].get("ok"))

    for idx, asgn in enumerate(observations["assignments"]):
        row_name = asgn["row"]
        arm = asgn["arm"]
        row_dir = EVIDENCE_DIR / row_name

        win = load_json(row_dir / "window-001.json")
        raw = load_json(row_dir / "raw-001.json")
        page = load_json(row_dir / "page-001.json")
        pred_bytes = (row_dir / "prediction.json").read_bytes()
        pred_sha = hashlib.sha256(pred_bytes).hexdigest()

        # Verify published files match original_file_hashes recorded from the private run
        for fname in ("window-001.json", "raw-001.json", "page-001.json", "prediction.json"):
            key = f"rows/{row_name}/{fname}"
            got = sha256_file(row_dir / fname)
            exp = orig_hashes.get(key)
            file_hash_checks[key] = {"sha256": got, "matches_original_hash": (got == exp)}

        clks = recompute_clocks_from_raw(asgn, win)
        ids = win["window_token_ids"]
        n_ids = len(ids)
        calls_map = win.get("wp55_common_calls") or {}
        guard_ok = (
            calls_map.get("ngram_guard") == n_ids + 1
            and calls_map.get("page_guard") == n_ids + 1
            and calls_map.get("stream_put") == n_ids
        )
        ids_sha = chk.canonical_sha256(ids)
        raw_out_sha = chk.text_sha256(win["raw_output"])
        page_sha = chk.canonical_sha256(page)

        row_summary: Dict[str, Any] = {
            "row": row_name,
            "arm": arm,
            "status": asgn["status"],
            "clocks_recomputed": clks,
            "vram_window": win["vram"],
            "vram_gate_reserved_bytes": asgn["gates"]["vram_reserved_bytes"],
            "vram_within_8gib": asgn["gates"]["vram_reserved_bytes"] <= chk.EIGHT_GIB_BYTES,
            "outer_within_120s": clks["outer_sync_s"] <= chk.WARM_TIMEOUT_S,
            "tokens": n_ids,
            "ids_canonical_sha256": ids_sha,
            "raw_output_sha256": raw_out_sha,
            "page_001_sha256": page_sha,
            "prediction_sha256": pred_sha,
            "rgb_sha256": raw["rgb_sha256"],
            "source_sha256": win["source_sha256"],
            "finish_reason": win["finish_reason"],
            "forward_count": win["forward_count"],
            "prompt_len": win["prompt_len"],
            "visual_tokens": win["visual_tokens"],
            "kernel_path": win["kernel_path"],
            "triton_starts": win["triton_starts"],
            "triton_none_returns": win["triton_none_returns"],
            "dense_starts": win["dense_starts"],
            "guard_calls": calls_map,
            "guard_counts_exact": guard_ok,
            "tool_state": asgn["tool_state"],
        }

        trace_adapter_payload = None
        if arm == "B":
            obs_file = load_json(row_dir / "observer.json")
            tags_file = load_json(row_dir / "tags.json")
            iv_file = load_json(row_dir / "intervals.json")
            for fname in ("observer.json", "tags.json"):
                key = f"rows/{row_name}.observer/{fname}"
                got = sha256_file(row_dir / fname)
                exp = orig_hashes.get(key)
                file_hash_checks[key] = {"sha256": got, "matches_original_hash": (got == exp)}
            rep = replay_trace_projection(row_dir, obs_file, iv_file, tags_file)
            trace_adapter_payload = rep.pop("checker_trace_adapter_payload")
            trace_replays[row_name] = rep
            row_summary["observer_quality"] = {
                "reached": obs_file["reached"],
                "close_reason": obs_file["window"]["close_reason"],
                "start_decode": obs_file["window"]["start_decode"],
                "end_decode": obs_file["window"]["end_decode"],
                "missing_tags": obs_file["missing_tags"],
                "errors": obs_file["errors"],
                "anomalies": obs_file["anomalies"],
                "profiler_start_cost_ms": obs_file["window"]["profiler_start_cost_ns"] / 1e6,
                "profiler_stop_cost_ms": obs_file["window"]["profiler_stop_cost_ns"] / 1e6,
                "export_ms": obs_file["trace"]["export_ns"] / 1e6,
                "device_window_ms": obs_file["device_window_ms"],
                "host_window_ms": (obs_file["window"]["end_ns"] - obs_file["window"]["start_ns"]) / 1e6,
            }

        recomputed_rows[row_name] = row_summary

        # Build schema-neutral call record for frozen check_wp0055.evaluate_wp0055_bundle()
        # Note: DASH_STAGE0 is confirmed null (absent) in preflight env audit, so checkpoint
        # config.json's "head_cls" governs inference; explicitly record "head_cls (checkpoint; env DASH_STAGE0=None)".
        env_dash = observations["preflight"]["checks"]["environment_audit"]["detail"]["DASH_STAGE0"]
        dash_stage0_val = "head_cls" if env_dash is None else str(env_dash)

        adapted_calls.append({
            "arm": "A" if arm == "warmup" else arm,
            "call_index": idx,
            "warmup": (arm == "warmup"),
            "status": asgn["status"],
            "timed_out": clks["outer_sync_s"] > chk.WARM_TIMEOUT_S,
            "outer_s": clks["outer_sync_s"],
            "post_first_s": clks["post_first_gen_end_s"],
            "post_first_definition": "first_token_to_generate_end",
            "prediction_sha256": pred_sha,
            "rgb_sha256": raw["rgb_sha256"],
            "page_001": page,
            "dash_stage0": dash_stage0_val,
            "cuda_max_reserved_bytes": asgn["gates"]["vram_reserved_bytes"],
            "cuda_max_allocated_bytes": win["vram"]["cuda_max_allocated_bytes"],
            "teardown_verified": teardown_ok if row_name == "04-A2" else (asgn["tool_state"]["tool3_after"] is None),
            "trace": trace_adapter_payload,
            "window": win,
        })

    # 3. Execute frozen check_wp0055.evaluate_wp0055_bundle() unchanged!
    adapted_bundle = {
        "cold_load_s": observations["load"]["elapsed_s"],
        "calls": adapted_calls,
    }
    frozen_checker_result = chk.evaluate_wp0055_bundle(adapted_bundle, ref_bundle)

    # 4. Compute full independent AB/BA/AA/BB table across ALL clock definitions
    clock_keys = (
        "outer_sync_s",
        "inner_page_sync_s",
        "page_elapsed_s",
        "engine_s",
        "native_infer_s",
        "post_first_gen_end_s",
        "post_first_last_tok_s",
        "time_minus_prefill_s",
    )
    all_clock_spreads: Dict[str, Any] = {}
    for ck in clock_keys:
        a1 = recomputed_rows["01-A1"]["clocks_recomputed"][ck]
        b1 = recomputed_rows["02-B1"]["clocks_recomputed"][ck]
        b2 = recomputed_rows["03-B2"]["clocks_recomputed"][ck]
        a2 = recomputed_rows["04-A2"]["clocks_recomputed"][ck]
        all_clock_spreads[ck] = {
            "A1": a1,
            "B1": b1,
            "B2": b2,
            "A2": a2,
            "order1_AB": chk._pair_metrics(a1, b1),
            "order2_BA": chk._pair_metrics(a2, b2),
            "AA_spread": chk._arm_spread(a1, a2),
            "BB_spread": chk._arm_spread(b1, b2),
        }

    # 5. Supervision & occupancy telemetry summary
    supervision = analyze_supervision_telemetry(suite_return, observations)

    # 6. Check all file hashes and pre-suite setup evidence
    all_hashes_ok = all(v["matches_original_hash"] for v in file_hash_checks.values())
    all_guards_ok = all(
        recomputed_rows[r]["guard_counts_exact"] for r in ("00-warmup", "01-A1", "02-B1", "03-B2", "04-A2")
    )
    output = {
        "reviewer_role": "eld-math-reviewer",
        "checker_commit": "532b87c65b35ed577d8b9b210190f55fae628ede",
        "evidence_commit": "48f36fa763681f029bc1c3c2f08bb1ede9b558de",
        "executed_source_commit": "d6e80a9bb6b10d7e3c28ae65c96117d491c3357d",
        "lease_commit": freeze_json["lease_commit"],
        "return_commit": freeze_json["return_commit"],
        "suite_lease_worktree_commit": suite_lease["worktree_commit"],
        "preflight_all_ok": all(v["ok"] for v in observations["preflight"]["checks"].values()),
        "pre_suite_qualification_all_ok": bool(qual_json["inert_two_window_result"]["all_ok"]),
        "admission_approved": bool(admission_json["approved"]),
        "all_published_file_hashes_match_originals": all_hashes_ok,
        "all_five_rows_guard_counts_exact": all_guards_ok,
        "teardown_before_A2": observations["teardown"],
        "cold_load": observations["load"],
        "archive_3way_verification": {
            "all_strict_complete": all(
                v["parity"]["strict_complete"] for v in archive_check["archived_record_checks"].values()
            ),
            "digests": archive_check["digests"],
            "historical_spreads": archive_check["archive_historical_spreads"],
        },
        "frozen_checker_verdict": frozen_checker_result["verdict"],
        "frozen_checker_gate_failures": frozen_checker_result["gate_failures"],
        "frozen_checker_unresolved_reasons": frozen_checker_result["unresolved_reasons"],
        "frozen_checker_warnings": frozen_checker_result["warnings"],
        "frozen_checker_traces": {
            k: {
                "admissible": v["admissible"],
                "sampled_step_count": v["sampled_step_count"],
                "sampling_coverage": v["sampling_coverage"],
                "interval_union": v["interval_union"],
                "issues": v["issues"],
                "missing": v["missing"],
            }
            for k, v in frozen_checker_result["traces"].items()
        },
        "frozen_checker_calls_parity": [
            {
                "index": c["index"],
                "arm": c["arm"],
                "passed": c["parity"]["passed"],
                "strict_complete": c["parity"]["strict_complete"],
                "failures": c["parity"]["failures"],
                "missing": c["parity"]["missing"],
            }
            for c in frozen_checker_result["calls"]
        ],
        "independent_clock_spreads": all_clock_spreads,
        "rows": recomputed_rows,
        "trace_replays": trace_replays,
        "supervision_and_occupancy": supervision,
        "file_hash_checks": file_hash_checks,
    }

    out_path = HERE / "replay_results.json"
    out_path.write_text(json.dumps(output, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    # Compact console summary (never printing whole traces!)
    print(f"WROTE: {rel_path(out_path)} ({out_path.stat().st_size} bytes)")
    print(f"ARCHIVE_3WAY_STRICT_COMPLETE: {output['archive_3way_verification']['all_strict_complete']}")
    print(f"ALL_FILE_HASHES_MATCH: {all_hashes_ok}")
    print(f"ALL_GUARDS_EXACT: {all_guards_ok}")
    print(f"FROZEN_CHECKER_VERDICT: {output['frozen_checker_verdict']}")
    print(f"GATE_FAILURES: {output['frozen_checker_gate_failures']}")
    print(f"UNRESOLVED_REASONS: {output['frozen_checker_unresolved_reasons']}")
    print(f"WARNINGS: {output['frozen_checker_warnings']}")
    for ck in ("outer_sync_s", "inner_page_sync_s", "post_first_gen_end_s"):
        s = all_clock_spreads[ck]
        print(
            f"CLOCK {ck}: A1={s['A1']:.6f} B1={s['B1']:.6f} B2={s['B2']:.6f} A2={s['A2']:.6f} | "
            f"AB={s['order1_AB']['signed_rel']:+.4%} BA={s['order2_BA']['signed_rel']:+.4%} "
            f"AA={s['AA_spread']['rel_spread_over_min']:.4%} BB={s['BB_spread']['rel_spread_over_min']:.4%}"
        )
    for rname in ("02-B1", "03-B2"):
        tr = trace_replays[rname]
        print(f"\n=== TRACE REPLAY {rname} ===")
        print(
            f"rows={tr['projection_rows']} raw_sha_match={tr['raw_trace_sha256_matches_observer']} "
            f"cats={tr['events_by_category_whole_projection']} "
            f"tie_diffs={tr['scope_tie_break_diffs_vs_ts_only']} "
            f"multi_ext={tr['multi_cpu_op_shared_external_id_count']} "
            f"unclipped={len(tr['unclipped_device_events_outside_t0_t1'])}"
        )
        print("unclipped details:", json.dumps(tr["unclipped_device_events_outside_t0_t1"]))
        for wk in ("all_window", "decode_201_S480_aligned", "decode_202_S481_padded"):
            w = tr[wk]
            print(
                f"  {wk}: span={w['span_ms']:.3f}ms dev_u={w['device_interval_union_ms']:.3f}ms "
                f"(sum={w['device_sum_ms']:.3f} ovlp={w['device_overlap_ms']:.3f} frac={w['traced_device_fraction']:.4%}) "
                f"kern_u={w['kernel_union_ms']:.3f}ms memcpy_u={w['gpu_memcpy_union_ms']:.3f}ms "
                f"gap={w['without_traced_device_activity_ms']:.3f}ms cov={w['coverage']}"
            )
            print(
                f"    host: cpu_op_u={w['host_activity_in_window']['cpu_op_union_ms']:.3f}ms "
                f"({w['host_activity_in_window']['cpu_op_union_fraction']:.2%}) "
                f"rt_u={w['host_activity_in_window']['cuda_runtime_union_ms']:.3f}ms "
                f"({w['host_activity_in_window']['cuda_runtime_union_fraction']:.2%}) "
                f"pad_ev={w['block_scores_pad_device_events']}"
            )
        print("  vs intervals.json:", json.dumps(tr["comparison_vs_saved_intervals_json"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
