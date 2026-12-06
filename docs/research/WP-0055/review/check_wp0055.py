#!/usr/bin/env python3
"""WP-0055 independent CPU-only saved-output checker (Python stdlib only).

Role: eld-math-reviewer (independent non-author reviewer).
Frozen prior to seeing the WP-0055 harness or new measurement data.
Strict guarantees:
  - Pure Python stdlib only (no torch, CUDA, NVML, profiling, or network imports).
  - Anchored directly to the real archived WP-0015 dense records (no mock fixtures).
  - Schema-neutral adapter layer with optional dotted-path field-map override;
    frozen parity, clock, resource, and interval-union decision logic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

EIGHT_GIB_BYTES = 8 * (1024 ** 3)  # 8,589,934,592 bytes
WARM_TIMEOUT_S = 120.0
MAX_OUTER_REL_DELTA = 0.05
MAX_AA_REL_SPREAD = 0.05
EXPECTED_SCHEDULE = ["A", "B", "B", "A"]

ARCHIVE_DENSE_DIRS = {
    "ab": pathlib.Path(
        "docs/research/WP-0015/carbon-evidence/carbon-dense-ab/segment-01-native/02-dense-native"
    ),
    "ba": pathlib.Path(
        "docs/research/WP-0015/carbon-evidence/carbon-dense-ba/segment-02-native/02-dense-native"
    ),
    "profile": pathlib.Path(
        "docs/research/WP-0015/carbon-evidence/carbon-moe-01/segment-01-native_profile/02-dense-native_profile"
    ),
}

REQUIRED_GUARD_KWARG_KEYS = (
    "crop_mode",
    "temperature",
    "max_length",
    "max_page_tokens",
    "page_count_guard",
    "no_repeat_ngram_size",
    "ngram_window",
    "ngram_whitelist_token_ids",
    "dash_topm",
    "eval_mode",
    "image_size",
    "base_size",
    "max_crops",
)

REQUIRED_TRACE_LABELS = (
    "rotary",
    "index_concat",
    "index_pad",
    "kv_bf16_concat",
    "kv_fp32_cast",
    "block_reduction",
    "topk_route",
    "main_attention",
    "moe",
    "host_issue_wait",
)


def canonical_sha256(obj: Any) -> str:
    payload = json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _get_dotted(obj: Dict[str, Any], path: str) -> Any:
    cur: Any = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _first_present(obj: Dict[str, Any], candidates: Sequence[str]) -> Any:
    for key in candidates:
        val = _get_dotted(obj, key)
        if val is not None:
            return val
    return None


def load_archive_reference(repo_root: pathlib.Path) -> Dict[str, Any]:
    """Build exact dense reference fingerprint directly from archived WP-0015 files."""
    loaded: Dict[str, Dict[str, Any]] = {}
    for tag, rel in ARCHIVE_DENSE_DIRS.items():
        d = repo_root / rel
        w = json.loads((d / "window-001.json").read_text(encoding="utf-8"))
        pg = json.loads((d / "page-001.json").read_text(encoding="utf-8"))
        tm = json.loads((d / "timing.json").read_text(encoding="utf-8"))
        raw = json.loads((d / "raw-001.json").read_text(encoding="utf-8"))
        cm = w["clock_marks_ns"]
        loaded[tag] = {
            "source_sha256": w["source_sha256"],
            "rgb_sha256": raw["rgb_sha256"],
            "prediction_sha256": tm["prediction_sha256"],
            "window_token_ids": w["window_token_ids"],
            "window_token_ids_sha256": canonical_sha256(w["window_token_ids"]),
            "raw_output": w["raw_output"],
            "raw_output_sha256": text_sha256(w["raw_output"]),
            "page_001": pg,
            "page_001_sha256": canonical_sha256(pg),
            "finish_reason": w["finish_reason"],
            "eos_id": w["eos_id"],
            "eos_is_excluded_from_returned_ids": w["eos_is_excluded_from_returned_ids"],
            "num_pages_out": w["num_pages_out"],
            "expected_pages": w["expected_pages"],
            "prompt": w["prompt"],
            "prompt_len": w["prompt_len"],
            "visual_tokens": w["visual_tokens"],
            "forward_count": w["forward_count"],
            "kernel_path": w["kernel_path"],
            "triton_starts": w["triton_starts"],
            "triton_none_returns": w["triton_none_returns"],
            "dense_starts": w["dense_starts"],
            "native_call_kwargs": w["native_call_kwargs"],
            "vram": w["vram"],
            "clocks_s": {
                "outer_elapsed_s": tm["elapsed_s"],
                "engine_s": (w["engine_end_ns"] - w["engine_begin_ns"]) / 1e9,
                "time_s": w["time_s"],
                "prefill_time_s": w["prefill_time_s"],
                "post_first_gen_end_s": (cm["generate_end"] - cm["first_token"]) / 1e9,
                "post_first_last_tok_s": (cm["last_token"] - cm["first_token"]) / 1e9,
            },
        }

    # Verify strict 3-way archive consistency before freezing reference.
    invariant_keys = (
        "source_sha256",
        "rgb_sha256",
        "prediction_sha256",
        "window_token_ids",
        "raw_output",
        "page_001",
        "finish_reason",
        "eos_id",
        "eos_is_excluded_from_returned_ids",
        "num_pages_out",
        "expected_pages",
        "prompt",
        "prompt_len",
        "visual_tokens",
        "forward_count",
        "kernel_path",
        "triton_starts",
        "triton_none_returns",
        "dense_starts",
        "native_call_kwargs",
    )
    ab = loaded["ab"]
    for tag in ("ba", "profile"):
        for k in invariant_keys:
            if loaded[tag][k] != ab[k]:
                raise ValueError(f"Archive mismatch on {k} between ab and {tag}")

    ab_o = loaded["ab"]["clocks_s"]["outer_elapsed_s"]
    ba_o = loaded["ba"]["clocks_s"]["outer_elapsed_s"]
    pr_o = loaded["profile"]["clocks_s"]["outer_elapsed_s"]
    ab_pf = loaded["ab"]["clocks_s"]["post_first_gen_end_s"]
    ba_pf = loaded["ba"]["clocks_s"]["post_first_gen_end_s"]
    pr_pf = loaded["profile"]["clocks_s"]["post_first_gen_end_s"]

    return {
        "reference": {k: ab[k] for k in invariant_keys},
        "digests": {
            "source_sha256": ab["source_sha256"],
            "rgb_sha256": ab["rgb_sha256"],
            "prediction_sha256": ab["prediction_sha256"],
            "window_token_ids_sha256": ab["window_token_ids_sha256"],
            "raw_output_sha256": ab["raw_output_sha256"],
            "page_001_sha256": ab["page_001_sha256"],
            "token_count": len(ab["window_token_ids"]),
        },
        "archive_vram": ab["vram"],
        "archive_historical_clocks": {
            tag: loaded[tag]["clocks_s"] for tag in ("ab", "ba", "profile")
        },
        "archive_historical_spreads": {
            "outer_aa_rel_spread": abs(ba_o - ab_o) / min(ab_o, ba_o),
            "outer_prof_vs_ab_rel": (pr_o - ab_o) / ab_o,
            "outer_prof_vs_ba_rel": (pr_o - ba_o) / ba_o,
            "post_first_aa_rel_spread": abs(ba_pf - ab_pf) / min(ab_pf, ba_pf),
            "post_first_prof_vs_ab_rel": (pr_pf - ab_pf) / ab_pf,
            "post_first_prof_vs_ba_rel": (pr_pf - ba_pf) / ba_pf,
        },
    }


def normalize_call_record(
    raw: Dict[str, Any], field_map: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """Schema-neutral adapter extracting WP-0055 observables without locking key names."""
    fmap = field_map or {}

    def pick(canon: str, aliases: Sequence[str]) -> Any:
        if canon in fmap:
            v = _get_dotted(raw, fmap[canon])
            if v is not None:
                return v
        return _first_present(raw, aliases)

    cm = pick("clock_marks_ns", ("clock_marks_ns", "window.clock_marks_ns"))
    post_first_s = pick(
        "post_first_s",
        ("post_first_s", "clocks.post_first_s", "post_first_token_wall_s"),
    )
    post_first_def = pick(
        "post_first_definition",
        ("post_first_definition", "clocks.post_first_definition"),
    )
    if post_first_s is None and isinstance(cm, dict):
        if "first_token" in cm and "generate_end" in cm:
            post_first_s = (cm["generate_end"] - cm["first_token"]) / 1e9
            post_first_def = post_first_def or "first_token_to_generate_end"
        elif "first_token" in cm and "last_token" in cm:
            post_first_s = (cm["last_token"] - cm["first_token"]) / 1e9
            post_first_def = post_first_def or "first_token_to_last_token"

    outer_s = pick(
        "outer_s",
        ("outer_s", "outer_wall_s", "clocks.outer_s", "timing.elapsed_s", "elapsed_s"),
    )

    return {
        "arm": pick("arm", ("arm", "mode", "role")),
        "call_index": pick("call_index", ("call_index", "index", "ordinal")),
        "order": pick("order", ("order", "pair_order")),
        "warmup": bool(pick("warmup", ("warmup", "is_warmup")) or False),
        "status": pick("status", ("status", "timing.status")),
        "timed_out": bool(pick("timed_out", ("timed_out", "timeout")) or False),
        "source_sha256": pick(
            "source_sha256", ("source_sha256", "window.source_sha256", "request.sha256")
        ),
        "rgb_sha256": pick(
            "rgb_sha256", ("rgb_sha256", "raw.rgb_sha256", "page.rgb_sha256")
        ),
        "prediction_sha256": pick(
            "prediction_sha256", ("prediction_sha256", "timing.prediction_sha256")
        ),
        "window_token_ids": pick(
            "window_token_ids", ("window_token_ids", "token_ids", "window.window_token_ids")
        ),
        "raw_output": pick("raw_output", ("raw_output", "window.raw_output")),
        "page_001": pick("page_001", ("page_001", "page", "pages.0")),
        "finish_reason": pick("finish_reason", ("finish_reason", "window.finish_reason")),
        "eos_id": pick("eos_id", ("eos_id", "window.eos_id")),
        "eos_is_excluded_from_returned_ids": pick(
            "eos_is_excluded_from_returned_ids",
            (
                "eos_is_excluded_from_returned_ids",
                "window.eos_is_excluded_from_returned_ids",
            ),
        ),
        "num_pages_out": pick("num_pages_out", ("num_pages_out", "window.num_pages_out")),
        "expected_pages": pick("expected_pages", ("expected_pages", "window.expected_pages")),
        "prompt": pick("prompt", ("prompt", "window.prompt")),
        "prompt_len": pick("prompt_len", ("prompt_len", "window.prompt_len")),
        "visual_tokens": pick("visual_tokens", ("visual_tokens", "window.visual_tokens")),
        "forward_count": pick("forward_count", ("forward_count", "window.forward_count")),
        "kernel_path": pick("kernel_path", ("kernel_path", "window.kernel_path")),
        "dash_stage0": pick("dash_stage0", ("dash_stage0", "DASH_STAGE0", "env.DASH_STAGE0")),
        "native_call_kwargs": pick(
            "native_call_kwargs", ("native_call_kwargs", "window.native_call_kwargs")
        ),
        "outer_s": outer_s,
        "post_first_s": post_first_s,
        "post_first_definition": post_first_def,
        "clock_marks_ns": cm,
        "cuda_max_reserved_bytes": pick(
            "cuda_max_reserved_bytes",
            (
                "cuda_max_reserved_bytes",
                "vram.cuda_max_reserved_bytes",
                "window.vram.cuda_max_reserved_bytes",
            ),
        ),
        "cuda_max_allocated_bytes": pick(
            "cuda_max_allocated_bytes",
            (
                "cuda_max_allocated_bytes",
                "vram.cuda_max_allocated_bytes",
                "window.vram.cuda_max_allocated_bytes",
            ),
        ),
        "teardown_verified": pick(
            "teardown_verified",
            ("teardown_verified", "observer_teardown_verified", "observer_clean"),
        ),
        "trace": pick("trace", ("trace", "trace_summary", "attribution")),
    }


def first_token_diff(
    got: Sequence[int], expected: Sequence[int]
) -> Optional[Dict[str, Any]]:
    for idx, (g, e) in enumerate(zip(got, expected)):
        if g != e:
            return {"index": idx, "got": g, "expected": e}
    if len(got) != len(expected):
        return {
            "index": min(len(got), len(expected)),
            "got_len": len(got),
            "expected_len": len(expected),
        }
    return None


def check_call_parity(call: Dict[str, Any], ref_bundle: Dict[str, Any]) -> Dict[str, Any]:
    ref = ref_bundle["reference"]
    failures: List[str] = []
    missing: List[str] = []
    details: Dict[str, Any] = {}

    for key in (
        "source_sha256",
        "rgb_sha256",
        "finish_reason",
        "eos_id",
        "eos_is_excluded_from_returned_ids",
        "num_pages_out",
        "expected_pages",
        "prompt",
        "prompt_len",
        "visual_tokens",
        "forward_count",
        "kernel_path",
    ):
        val = call.get(key)
        if val is None:
            missing.append(key)
        elif val != ref[key]:
            failures.append(f"{key}: got={val!r}, expected={ref[key]!r}")

    # Raw token IDs
    ids = call.get("window_token_ids")
    if ids is None:
        missing.append("window_token_ids")
    else:
        diff = first_token_diff(ids, ref["window_token_ids"])
        if diff is not None:
            failures.append(f"window_token_ids mismatch: {diff}")
            details["first_token_diff"] = diff

    # Raw output string
    raw_out = call.get("raw_output")
    if raw_out is None:
        missing.append("raw_output")
    elif raw_out != ref["raw_output"]:
        failures.append(
            f"raw_output sha256 mismatch: got={text_sha256(raw_out)}, "
            f"expected={ref_bundle['digests']['raw_output_sha256']}"
        )

    # Optional parsed page / prediction parity (checked when present, flagged if absent)
    if call.get("page_001") is None:
        missing.append("page_001")
    elif canonical_sha256(call["page_001"]) != ref_bundle["digests"]["page_001_sha256"]:
        failures.append("page_001 mismatch vs archived dense page-001.json")

    if call.get("prediction_sha256") is None:
        missing.append("prediction_sha256")
    elif call["prediction_sha256"] != ref["prediction_sha256"]:
        failures.append(
            f"prediction_sha256 mismatch: got={call['prediction_sha256']}, expected={ref['prediction_sha256']}"
        )

    # Guard / call kwargs alignment
    kw = call.get("native_call_kwargs")
    if not isinstance(kw, dict):
        missing.append("native_call_kwargs")
    else:
        for k in REQUIRED_GUARD_KWARG_KEYS:
            if k not in kw:
                missing.append(f"native_call_kwargs.{k}")
            elif kw[k] != ref["native_call_kwargs"][k]:
                failures.append(
                    f"native_call_kwargs.{k}: got={kw[k]!r}, expected={ref['native_call_kwargs'][k]!r}"
                )
        details["max_new_tokens"] = kw.get("max_new_tokens")
        if kw.get("max_new_tokens") != ref["native_call_kwargs"]["max_new_tokens"]:
            details["max_new_tokens_differs_from_wp0015_archive"] = True

    if call.get("dash_stage0") is None:
        missing.append("dash_stage0")

    return {
        "passed": (len(failures) == 0 and "window_token_ids" not in missing and "source_sha256" not in missing),
        "strict_complete": (len(failures) == 0 and len(missing) == 0),
        "failures": failures,
        "missing": missing,
        "details": details,
    }


def interval_union_ns(
    intervals: Iterable[Tuple[float, float]], span_ns: Optional[float] = None
) -> Dict[str, Any]:
    """Exact sweep-line measure of union of closed [start_ns, end_ns] intervals.

    Distinct from summed kernel durations (which double-count overlap) and SM occupancy.
    """
    pts: List[Tuple[float, float]] = []
    sum_dur = 0.0
    for s, e in intervals:
        if not (math.isfinite(s) and math.isfinite(e)) or e < s:
            raise ValueError(f"Invalid interval [{s}, {e}]")
        pts.append((float(s), float(e)))
        sum_dur += float(e) - float(s)

    if not pts:
        return {
            "count": 0,
            "union_busy_ns": 0.0,
            "sum_kernel_ns": 0.0,
            "overlap_ns": 0.0,
            "span_ns": span_ns,
            "busy_fraction": (0.0 if span_ns and span_ns > 0 else None),
            "idle_gap_ns": span_ns,
        }

    pts.sort(key=lambda x: (x[0], x[1]))
    cur_s, cur_e = pts[0]
    union_dur = 0.0
    for s, e in pts[1:]:
        if s <= cur_e:
            if e > cur_e:
                cur_e = e
        else:
            union_dur += cur_e - cur_s
            cur_s, cur_e = s, e
    union_dur += cur_e - cur_s

    observed_span = pts[-1][1] - pts[0][0]
    eff_span = float(span_ns) if span_ns is not None else observed_span
    busy_frac = (union_dur / eff_span) if eff_span > 0 else None
    idle_gap = eff_span - union_dur

    return {
        "count": len(pts),
        "union_busy_ns": union_dur,
        "sum_kernel_ns": sum_dur,
        "overlap_ns": max(0.0, sum_dur - union_dur),
        "span_ns": eff_span,
        "busy_fraction": busy_frac,
        "idle_gap_ns": idle_gap,
    }


def check_trace_record(trace: Optional[Dict[str, Any]], total_steps: int = 363) -> Dict[str, Any]:
    """Validate single-axis host/device correlation, sampling coverage, and interval union."""
    if not isinstance(trace, dict):
        return {
            "admissible": False,
            "missing": ["trace"],
            "issues": ["Missing observer trace payload."],
        }

    issues: List[str] = []
    missing: List[str] = []
    out: Dict[str, Any] = {}

    if trace.get("host_device_correlated") is not True:
        issues.append("host_device_correlated is not explicitly true.")

    sampled = trace.get("sampled_steps")
    if sampled is None:
        missing.append("sampled_steps")
    else:
        n_sampled = len(sampled) if isinstance(sampled, list) else int(sampled)
        out["sampled_step_count"] = n_sampled
        out["sampling_coverage"] = n_sampled / float(total_steps)
        if n_sampled <= 0:
            issues.append("Zero sampled decode steps.")
        elif n_sampled < total_steps and not trace.get("sampling_explicitly_scoped"):
            issues.append(
                f"Sampled {n_sampled}/{total_steps} steps without explicit scope declaration (no silent extrapolation)."
            )

    # Interval union recomputation if raw device intervals are supplied
    raw_intervals = trace.get("device_intervals_ns")
    span_ns = trace.get("span_ns")
    if isinstance(raw_intervals, list):
        iu = interval_union_ns([(x[0], x[1]) for x in raw_intervals], span_ns=span_ns)
        out["interval_union"] = iu
        if iu["span_ns"] is not None and iu["union_busy_ns"] > iu["span_ns"] + 1e-6:
            issues.append("Device interval union exceeds declared span_ns.")
    elif isinstance(trace.get("interval_union"), dict):
        out["interval_union"] = trace["interval_union"]
        if trace["interval_union"].get("method") == "sum_only":
            issues.append("Trace reports summed kernel times instead of interval union.")
    else:
        missing.append("device_intervals_ns or interval_union")

    if trace.get("uses_occupancy_as_busy_fraction") is True:
        issues.append("Invalid: SM occupancy substituted for timeline interval union.")

    labels_present = set(trace.get("labels_present") or [])
    missing_labels = [lbl for lbl in REQUIRED_TRACE_LABELS if lbl not in labels_present]
    if missing_labels:
        missing.extend([f"label:{m}" for m in missing_labels])

    if trace.get("block_boundary_mod32_reported") is not True:
        missing.append("block_boundary_mod32_reported")

    out["missing"] = missing
    out["issues"] = issues
    out["admissible"] = (len(issues) == 0 and len(missing) == 0)
    return out


def _pair_metrics(a: float, b: float) -> Dict[str, float]:
    signed = b - a
    return {
        "a_s": a,
        "b_s": b,
        "signed_delta_s": signed,
        "signed_rel": signed / a,
        "abs_rel": abs(signed) / a,
    }


def _arm_spread(x1: float, x2: float) -> Dict[str, float]:
    denom = min(x1, x2)
    return {
        "first_s": x1,
        "second_s": x2,
        "abs_diff_s": abs(x2 - x1),
        "rel_spread_over_min": abs(x2 - x1) / denom,
    }


def evaluate_wp0055_bundle(
    bundle: Dict[str, Any],
    ref_bundle: Dict[str, Any],
    field_map: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Evaluate a complete WP-0055 4-call AB/BA saved-output bundle."""
    raw_calls = bundle.get("calls") or bundle.get("measured_calls") or []
    calls = [normalize_call_record(c, field_map=field_map) for c in raw_calls]
    measured = [c for c in calls if not c["warmup"]]
    warmups = [c for c in calls if c["warmup"]]

    gate_failures: List[str] = []
    unresolved_reasons: List[str] = []
    warnings: List[str] = []

    if len(measured) != 4:
        gate_failures.append(f"Expected 4 measured calls, found {len(measured)}.")
    arms = [c["arm"] for c in measured]
    if arms != EXPECTED_SCHEDULE:
        gate_failures.append(f"Schedule mismatch: got {arms}, expected {EXPECTED_SCHEDULE}.")

    if bundle.get("cold_load_s") is None:
        warnings.append("cold_load_s not recorded separately.")

    # Per-call parity, resource, timeout, and teardown checks
    per_call_reports: List[Dict[str, Any]] = []
    for idx, c in enumerate(measured):
        p = check_call_parity(c, ref_bundle)
        if not p["passed"]:
            gate_failures.append(f"Call {idx} ({c['arm']}) parity failed: {p['failures'] or p['missing']}")
        elif p["missing"]:
            unresolved_reasons.append(f"Call {idx} ({c['arm']}) missing parity/guard witnesses: {p['missing']}")
        if c["timed_out"] or (c["outer_s"] is not None and c["outer_s"] > WARM_TIMEOUT_S):
            gate_failures.append(f"Call {idx} ({c['arm']}) exceeded {WARM_TIMEOUT_S}s timeout.")
        if c["outer_s"] is None:
            gate_failures.append(f"Call {idx} ({c['arm']}) missing outer_s.")
        res_b = c["cuda_max_reserved_bytes"]
        if res_b is None:
            unresolved_reasons.append(f"Call {idx} ({c['arm']}) missing cuda_max_reserved_bytes.")
        elif res_b > EIGHT_GIB_BYTES:
            gate_failures.append(
                f"Call {idx} ({c['arm']}) reserved VRAM {res_b} > 8 GiB ({EIGHT_GIB_BYTES})."
            )
        if c["status"] not in (None, "completed", "ok", "success"):
            gate_failures.append(f"Call {idx} ({c['arm']}) non-completed status={c['status']!r}.")
        per_call_reports.append(
            {
                "index": idx,
                "arm": c["arm"],
                "outer_s": c["outer_s"],
                "post_first_s": c["post_first_s"],
                "post_first_definition": c["post_first_definition"],
                "cuda_max_reserved_bytes": res_b,
                "cuda_max_allocated_bytes": c["cuda_max_allocated_bytes"],
                "teardown_verified": c["teardown_verified"],
                "parity": p,
            }
        )

    # Contemporaneous 4-way raw token equality & teardown before A2
    if len(measured) == 4:
        a1, b1, b2, a2 = measured
        id_sets = [c["window_token_ids"] for c in measured]
        if all(x is not None for x in id_sets) and not (id_sets[0] == id_sets[1] == id_sets[2] == id_sets[3]):
            gate_failures.append("Contemporaneous 4-way window_token_ids mismatch across A1,B1,B2,A2.")
        if a2["teardown_verified"] is not True:
            unresolved_reasons.append("Observer teardown before final A2 call is not verified true.")

    # Clock gates: AB (A1,B1), BA (B2,A2), A/A, B/B
    clocks_report: Dict[str, Any] = {}
    if len(measured) == 4 and all(c["outer_s"] is not None and c["outer_s"] > 0 for c in measured):
        a1, b1, b2, a2 = measured
        ab_outer = _pair_metrics(a1["outer_s"], b1["outer_s"])
        ba_outer = _pair_metrics(a2["outer_s"], b2["outer_s"])
        aa_outer = _arm_spread(a1["outer_s"], a2["outer_s"])
        bb_outer = _arm_spread(b1["outer_s"], b2["outer_s"])
        clocks_report["outer"] = {
            "order1_AB": ab_outer,
            "order2_BA": ba_outer,
            "AA_spread": aa_outer,
            "BB_spread": bb_outer,
        }
        if ab_outer["abs_rel"] > MAX_OUTER_REL_DELTA:
            unresolved_reasons.append(
                f"Order 1 (AB) outer |B-A|/A = {ab_outer['abs_rel']:.4%} > 5%."
            )
        if ba_outer["abs_rel"] > MAX_OUTER_REL_DELTA:
            unresolved_reasons.append(
                f"Order 2 (BA) outer |B-A|/A = {ba_outer['abs_rel']:.4%} > 5%."
            )
        if aa_outer["rel_spread_over_min"] > MAX_AA_REL_SPREAD:
            unresolved_reasons.append(
                f"Outer A/A spread = {aa_outer['rel_spread_over_min']:.4%} > 5%."
            )
        if bb_outer["rel_spread_over_min"] > MAX_AA_REL_SPREAD:
            warnings.append(
                f"Outer B/B spread = {bb_outer['rel_spread_over_min']:.4%} > 5% (reported)."
            )

    if len(measured) == 4 and all(c["post_first_s"] is not None and c["post_first_s"] > 0 for c in measured):
        a1, b1, b2, a2 = measured
        defs = {c["post_first_definition"] for c in measured}
        if len(defs) > 1:
            unresolved_reasons.append(f"Inconsistent post_first_definition across calls: {sorted(map(str, defs))}")
        clocks_report["post_first"] = {
            "definition": next(iter(defs)),
            "order1_AB": _pair_metrics(a1["post_first_s"], b1["post_first_s"]),
            "order2_BA": _pair_metrics(a2["post_first_s"], b2["post_first_s"]),
            "AA_spread": _arm_spread(a1["post_first_s"], a2["post_first_s"]),
            "BB_spread": _arm_spread(b1["post_first_s"], b2["post_first_s"]),
        }
    else:
        unresolved_reasons.append("Missing post_first_s on one or more measured calls.")

    # Trace checks on B1 and B2
    trace_reports: Dict[str, Any] = {}
    if len(measured) == 4:
        for label, call_obj in (("B1", measured[1]), ("B2", measured[2])):
            tr = check_trace_record(call_obj["trace"])
            trace_reports[label] = tr
            if not tr["admissible"]:
                unresolved_reasons.append(
                    f"{label} trace incomplete/invalid: issues={tr['issues']} missing={tr['missing']}"
                )

    if gate_failures:
        verdict = "failed_gate"
    elif unresolved_reasons:
        verdict = "unresolved"
    else:
        verdict = "admissible_diagnostic"

    return {
        "verdict": verdict,
        "diagnostic_only_scope": (
            "Single exposed dense page (P=279, F=363, n=2/arm); cannot establish "
            "candidate speedup, Packet A (P=827) benefit, or population intervals."
        ),
        "measured_call_count": len(measured),
        "excluded_warmup_count": len(warmups),
        "cold_load_s": bundle.get("cold_load_s"),
        "gate_failures": gate_failures,
        "unresolved_reasons": unresolved_reasons,
        "warnings": warnings,
        "clocks": clocks_report,
        "traces": trace_reports,
        "calls": per_call_reports,
    }


def verify_archived_dense_records(repo_root: pathlib.Path) -> Dict[str, Any]:
    """Run checker directly against the real archived WP-0015 dense outputs (no mocks)."""
    ref_bundle = load_archive_reference(repo_root)
    checks: Dict[str, Any] = {}
    for tag, rel in ARCHIVE_DENSE_DIRS.items():
        d = repo_root / rel
        w = json.loads((d / "window-001.json").read_text(encoding="utf-8"))
        pg = json.loads((d / "page-001.json").read_text(encoding="utf-8"))
        tm = json.loads((d / "timing.json").read_text(encoding="utf-8"))
        raw = json.loads((d / "raw-001.json").read_text(encoding="utf-8"))
        merged = {
            "arm": "B" if tag == "profile" else "A",
            "status": tm["status"],
            "outer_s": tm["elapsed_s"],
            "prediction_sha256": tm["prediction_sha256"],
            "rgb_sha256": raw["rgb_sha256"],
            "page_001": pg,
            "dash_stage0": "head_cls",
            "window": w,
        }
        norm = normalize_call_record(merged)
        checks[tag] = {
            "outer_s": norm["outer_s"],
            "post_first_s": norm["post_first_s"],
            "post_first_definition": norm["post_first_definition"],
            "cuda_max_reserved_bytes": norm["cuda_max_reserved_bytes"],
            "within_8gib": norm["cuda_max_reserved_bytes"] <= EIGHT_GIB_BYTES,
            "within_120s": norm["outer_s"] <= WARM_TIMEOUT_S,
            "parity": check_call_parity(norm, ref_bundle),
        }
    return {
        "digests": ref_bundle["digests"],
        "archive_vram": ref_bundle["archive_vram"],
        "archive_historical_spreads": ref_bundle["archive_historical_spreads"],
        "archived_record_checks": checks,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="WP-0055 independent CPU-only saved-output checker (stdlib only)."
    )
    parser.add_argument(
        "--repo-root",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Repository root containing docs/research/WP-0015/carbon-evidence.",
    )
    parser.add_argument(
        "--verify-archive",
        action="store_true",
        help="Verify exact 3-way fingerprint on real archived WP-0015 dense records.",
    )
    parser.add_argument(
        "--bundle",
        type=pathlib.Path,
        default=None,
        help="Path to a saved WP-0055 4-call JSON bundle to evaluate.",
    )
    parser.add_argument(
        "--field-map",
        type=pathlib.Path,
        default=None,
        help="Optional JSON mapping canonical checker names to dotted source keys.",
    )
    args = parser.parse_args(argv)

    if args.verify_archive:
        report = verify_archived_dense_records(args.repo_root)
        print(json.dumps(report, indent=2, sort_keys=True))
        ok = all(v["parity"]["strict_complete"] for v in report["archived_record_checks"].values())
        return 0 if ok else 1

    if args.bundle is not None:
        ref_bundle = load_archive_reference(args.repo_root)
        bundle = json.loads(args.bundle.read_text(encoding="utf-8"))
        fmap = (
            json.loads(args.field_map.read_text(encoding="utf-8"))
            if args.field_map is not None
            else None
        )
        result = evaluate_wp0055_bundle(bundle, ref_bundle, field_map=fmap)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["verdict"] == "admissible_diagnostic" else 2

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
