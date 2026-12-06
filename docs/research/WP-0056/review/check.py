"""WP-0056 independent stdlib CPU replay checker for six ordinary warm stock reads.

Usage:
    python -I -B check.py <results_dir> <reference_dir> [--out REPORT.json]
    python -I -B check.py --self-test <reference_dir>

Checks rows/01-A1 through rows/06-A6 (and sibling rows/<row>.call.json files)
against the frozen WP-0015 dense AB reference directory without importing torch,
CUDA, NVML, model code, or touching any hardware/network resources.

Exit codes:
    0  Verdict is PASS (or --self-test passed)
    1  Verdict is FAIL_SPREAD or FAIL (complete JSON report is still emitted)
    2  Invalid arguments or unreadable reference directory
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from typing import Any

MEASURED_ROWS: tuple[str, ...] = (
    "01-A1",
    "02-A2",
    "03-A3",
    "04-A4",
    "05-A5",
    "06-A6",
)
WARMUP_ROW = "00-warmup"

EXPECTED_SOURCE_SHA256 = (
    "a2fd2c3d5d3c4800fd8e47d2326ebcc4a98c95e395b6b2212358131a2e159d64"
)
EXPECTED_RGB_SHA256 = (
    "01ea630bb7ae73deb5d6a305327d741692cf5508b3dd657f9bb56494fb2ce98c"
)
EXPECTED_REF_IDS = 363
EXPECTED_WARMUP_IDS = 57
EXPECTED_PROMPT_LEN = 279
EXPECTED_VISUAL_TOKENS = 273
EXPECTED_FORWARDS = 364
EXPECTED_KERNEL_PATH = "triton_import_failed_dense_fallback"

VRAM_LIMIT_BYTES = 8 * (1024**3)       # 8 GiB = 8,589,934,592 bytes
CALL_LIMIT_NS = 120 * 1_000_000_000    # 120 s = 120,000,000,000 ns
SPREAD_DENOMINATOR = 20                # <= 0.05  <=>  20 * (max - min) <= min

RAW_PARITY_KEYS: tuple[str, ...] = (
    "page",
    "points",
    "rgb_sha256",
    "width",
    "height",
    "source_sha256",
    "raw_output",
    "token_ids",
    "token_classes",
    "token_count",
)


def is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_canonical(obj: Any) -> str:
    raw = json.dumps(
        obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")
    return sha256_bytes(raw)


def load_json_file(path: Path) -> tuple[Any | None, str | None, int | None, str | None]:
    if not path.is_file():
        return None, None, None, f"missing file: {path.name}"
    try:
        raw = path.read_bytes()
        obj = json.loads(raw.decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, None, None, f"failed to read/parse {path.name}: {exc!r}"
    return obj, sha256_bytes(raw), len(raw), None


def first_list_divergence(actual: list[Any], expected: list[Any]) -> int | None:
    for idx, (a, b) in enumerate(zip(actual, expected)):
        if a != b:
            return idx
    if len(actual) != len(expected):
        return min(len(actual), len(expected))
    return None


def compute_spread_int(
    values_by_row: dict[str, int | None],
    *,
    denom: int = SPREAD_DENOMINATOR,
) -> dict[str, Any]:
    """Exact integer spread gate: (max - min) / min <= 1 / denom  <=>  denom * (max - min) <= min."""
    present = {k: v for k, v in values_by_row.items() if is_strict_int(v)}
    missing = [k for k, v in values_by_row.items() if not is_strict_int(v)]
    if len(present) != len(values_by_row) or not present:
        return {
            "complete": False,
            "missing_rows": missing,
            "values_ns": values_by_row,
            "passes_le_5pct_int": False,
        }
    min_row = min(present, key=lambda k: present[k])  # type: ignore[arg-type]
    max_row = max(present, key=lambda k: present[k])  # type: ignore[arg-type]
    min_ns = int(present[min_row])  # type: ignore[arg-type]
    max_ns = int(present[max_row])  # type: ignore[arg-type]
    span_ns = max_ns - min_ns
    positive_min = min_ns > 0
    lhs = denom * span_ns
    passes = positive_min and (lhs <= min_ns)
    margin_ns = (min_ns - lhs) if positive_min else None
    frac = Fraction(span_ns, min_ns) if positive_min else None
    return {
        "complete": True,
        "missing_rows": [],
        "values_ns": present,
        "values_s": {k: round(v / 1e9, 9) for k, v in present.items()},
        "min_row": min_row,
        "min_ns": min_ns,
        "min_s": min_ns / 1e9,
        "max_row": max_row,
        "max_ns": max_ns,
        "max_s": max_ns / 1e9,
        "span_ns": span_ns,
        "span_s": span_ns / 1e9,
        "threshold_formula": f"{denom} * (max_ns - min_ns) <= min_ns",
        "lhs_scaled_span_ns": lhs,
        "rhs_min_ns": min_ns,
        "margin_ns": margin_ns,
        "exact_fraction": f"{frac.numerator}/{frac.denominator}" if frac is not None else None,
        "spread_ratio": (span_ns / min_ns) if positive_min else None,
        "spread_pct": (100.0 * span_ns / min_ns) if positive_min else None,
        "passes_le_5pct_int": passes,
    }


def load_reference(ref_dir: Path) -> dict[str, Any]:
    win, win_sha, win_bytes, win_err = load_json_file(ref_dir / "window-001.json")
    raw, raw_sha, raw_bytes, raw_err = load_json_file(ref_dir / "raw-001.json")
    page, page_sha, page_bytes, page_err = load_json_file(ref_dir / "page-001.json")
    pred, pred_sha, pred_bytes, _ = load_json_file(ref_dir / "prediction.json")

    errors = [e for e in (win_err, raw_err, page_err) if e is not None]
    if errors:
        raise ValueError("Reference directory unreadable: " + "; ".join(errors))
    assert isinstance(win, dict) and isinstance(raw, dict) and isinstance(page, dict)

    ref_ids = win.get("window_token_ids")
    checks = {
        "source_sha256_expected": win.get("source_sha256") == EXPECTED_SOURCE_SHA256,
        "rgb_sha256_expected": raw.get("rgb_sha256") == EXPECTED_RGB_SHA256,
        "id_count_363": isinstance(ref_ids, list) and len(ref_ids) == EXPECTED_REF_IDS
        and all(is_strict_int(x) for x in ref_ids),
        "raw_ids_match_window": raw.get("token_ids") == ref_ids and raw.get("token_count") == EXPECTED_REF_IDS,
        "raw_output_match": raw.get("raw_output") == win.get("raw_output"),
        "finish_reason_stop": win.get("finish_reason") == "stop",
        "pages_1_of_1": win.get("num_pages_out") == 1 and win.get("expected_pages") == 1,
        "page_complete_linked": page.get("source_sha256") == EXPECTED_SOURCE_SHA256
        and page.get("page") == 1 and page.get("state") == "complete",
        "prompt_len_279": win.get("prompt_len") == EXPECTED_PROMPT_LEN,
        "visual_tokens_273": win.get("visual_tokens") == EXPECTED_VISUAL_TOKENS,
        "forward_count_364": win.get("forward_count") == EXPECTED_FORWARDS,
        "kernel_path_dense_fallback": win.get("kernel_path") == EXPECTED_KERNEL_PATH,
        "eos_excluded": win.get("eos_id") == 1 and win.get("eos_is_excluded_from_returned_ids") is True,
        "prediction_matches_page": (
            pred is None or (isinstance(pred, dict) and pred.get("pages") == [page])
        ),
    }
    if not all(checks.values()):
        failed = [k for k, ok in checks.items() if not ok]
        raise ValueError(f"Reference archive failed self-consistency checks: {failed}")

    return {
        "window": win,
        "raw": raw,
        "page": page,
        "prediction": pred,
        "checks": checks,
        "digests": {
            "window-001.json": {"sha256": win_sha, "bytes": win_bytes},
            "raw-001.json": {"sha256": raw_sha, "bytes": raw_bytes},
            "page-001.json": {"sha256": page_sha, "bytes": page_bytes},
            "prediction.json": (
                {"sha256": pred_sha, "bytes": pred_bytes} if pred is not None else None
            ),
            "window_token_ids_canonical_sha256": sha256_canonical(ref_ids),
            "raw_output_utf8_sha256": sha256_bytes(win["raw_output"].encode("utf-8")),
            "page_canonical_sha256": sha256_canonical(page),
        },
    }


def evaluate_measured_row(row_name: str, rows_dir: Path, ref: dict[str, Any]) -> dict[str, Any]:
    row_dir = rows_dir / row_name
    call_path = rows_dir / f"{row_name}.call.json"

    call, call_sha, call_bytes, call_err = load_json_file(call_path)
    win, win_sha, win_bytes, win_err = load_json_file(row_dir / "window-001.json")
    raw, raw_sha, raw_bytes, raw_err = load_json_file(row_dir / "raw-001.json")
    page, page_sha, page_bytes, page_err = load_json_file(row_dir / "page-001.json")
    pred, pred_sha, pred_bytes, _ = load_json_file(row_dir / "prediction.json")

    failure_files = sorted(
        p.name
        for p in (
            row_dir / "failure.json",
            rows_dir / f"{row_name}.failure.json",
        )
        if p.exists()
    )
    observer_artifacts = sorted(
        p.name
        for p in (
            rows_dir / f"{row_name}.observer",
            row_dir / "observer.json",
            row_dir / "tags.json",
            row_dir / "trace.json.gz",
        )
        if p.exists()
    )

    missing_errors = [e for e in (call_err, win_err, raw_err, page_err) if e is not None]
    files_complete = (
        row_dir.is_dir()
        and not missing_errors
        and isinstance(call, dict)
        and isinstance(win, dict)
        and isinstance(raw, dict)
        and isinstance(page, dict)
        and not failure_files
    )

    result: dict[str, Any] = {
        "row": row_name,
        "files_complete": files_complete,
        "missing_or_parse_errors": missing_errors,
        "failure_files": failure_files,
        "unexpected_observer_artifacts": observer_artifacts,
        "file_digests": {
            f"{row_name}.call.json": (
                {"sha256": call_sha, "bytes": call_bytes} if call_sha else None
            ),
            "window-001.json": {"sha256": win_sha, "bytes": win_bytes} if win_sha else None,
            "raw-001.json": {"sha256": raw_sha, "bytes": raw_bytes} if raw_sha else None,
            "page-001.json": {"sha256": page_sha, "bytes": page_bytes} if page_sha else None,
            "prediction.json": {"sha256": pred_sha, "bytes": pred_bytes} if pred_sha else None,
        },
    }
    if not files_complete:
        result.update(
            call_complete=False,
            parity={"exact": False},
            clocks={"valid_monotonic_ns": False},
            resources={"vram_ok": False, "time_ok": False},
        )
        return result

    assert isinstance(call, dict) and isinstance(win, dict)
    assert isinstance(raw, dict) and isinstance(page, dict)

    ref_win: dict[str, Any] = ref["window"]
    ref_raw: dict[str, Any] = ref["raw"]
    ref_page: dict[str, Any] = ref["page"]
    ref_pred: dict[str, Any] | None = ref["prediction"]

    # 1. Call-level completeness and uninstrumented stock A invariants
    row_id = call.get("row", call.get("name"))
    call_checks = {
        "row_matches": row_id is None or row_id == row_name,
        "status_completed": call.get("status") == "completed",
        "error_none": call.get("error") is None,
        "not_observed": call.get("observed") is not True,
        "arm_not_observed_or_warmup": call.get("arm") in ("A", "stock", None),
        "no_observer_artifacts": not observer_artifacts,
        "tools_clear_before_after": (
            call.get("tool3_before") is None
            and call.get("tool4_before") is None
            and call.get("tool3_after") is None
            and call.get("tool4_after") is None
        ),
        "dash_infer_off_after": (
            "dash_infer_on_after" not in call or call.get("dash_infer_on_after") is False
        ),
    }
    call_complete = all(call_checks.values())

    # 2. Exact archive parity (IDs, text, link, stop, runtime fields, guard counts)
    actual_ids = win.get("window_token_ids")
    ref_ids = ref_win["window_token_ids"]
    ids_is_list = isinstance(actual_ids, list) and all(is_strict_int(x) for x in actual_ids)
    ids_match = ids_is_list and actual_ids == ref_ids
    first_div = first_list_divergence(actual_ids, ref_ids) if isinstance(actual_ids, list) else 0

    raw_field_matches = {k: (raw.get(k) == ref_raw.get(k)) for k in RAW_PARITY_KEYS}
    guard_calls = win.get("wp55_common_calls")
    guard_present = isinstance(guard_calls, dict)
    guard_expected_ok = (
        not guard_present
        or (
            guard_calls.get("ngram_guard") == EXPECTED_FORWARDS
            and guard_calls.get("page_guard") == EXPECTED_FORWARDS
            and guard_calls.get("stream_put") == EXPECTED_REF_IDS
        )
    )

    pred_ok = (
        True
        if pred is None
        else (
            (ref_pred is None or pred == ref_pred)
            and isinstance(pred, dict)
            and pred.get("pages") == [page]
        )
    )

    parity_checks = {
        "window_token_ids_exact": ids_match,
        "raw_token_ids_exact": raw.get("token_ids") == ref_ids and raw.get("token_count") == EXPECTED_REF_IDS,
        "window_raw_output_exact": win.get("raw_output") == ref_win["raw_output"],
        "raw_raw_output_exact": raw.get("raw_output") == ref_raw["raw_output"],
        "page_text_exact": page.get("text") == ref_page["text"],
        "page_link_exact": page == ref_page,
        "raw_metadata_and_classes_exact": all(raw_field_matches.values()),
        "source_sha256_exact": win.get("source_sha256") == ref_win["source_sha256"],
        "finish_reason_stop": win.get("finish_reason") == "stop" == ref_win["finish_reason"],
        "eos_excluded_exact": (
            win.get("eos_id") == ref_win.get("eos_id")
            and win.get("eos_is_excluded_from_returned_ids")
            == ref_win.get("eos_is_excluded_from_returned_ids")
        ),
        "pages_exact": (
            win.get("num_pages_out") == ref_win["num_pages_out"] == 1
            and win.get("expected_pages") == ref_win["expected_pages"] == 1
        ),
        "prompt_len_exact": win.get("prompt_len") == ref_win["prompt_len"],
        "visual_tokens_exact": win.get("visual_tokens") == ref_win["visual_tokens"],
        "forward_count_exact": win.get("forward_count") == ref_win["forward_count"],
        "kernel_path_exact": (
            win.get("kernel_path") == ref_win["kernel_path"]
            and win.get("triton_starts") == ref_win.get("triton_starts")
            and win.get("triton_none_returns") == ref_win.get("triton_none_returns")
            and win.get("dense_starts") == ref_win.get("dense_starts")
        ),
        "native_call_kwargs_exact": (
            win.get("native_call_kwargs") == ref_win["native_call_kwargs"]
            and win.get("prompt") == ref_win.get("prompt")
        ),
        "guard_calls_exact_if_present": guard_expected_ok,
        "prediction_exact_if_present": pred_ok,
    }
    parity_exact = all(parity_checks.values())

    # 3. Exact nanosecond clocks: outer sync, inner page sync, and first callback -> generation return
    sync_begin_ns = call.get("sync_begin_ns")
    page_begin_ns = call.get("page_begin_ns")
    page_end_ns = call.get("page_end_ns")
    sync_end_ns = call.get("sync_end_ns")
    engine_begin_ns = win.get("engine_begin_ns")
    engine_end_ns = win.get("engine_end_ns")

    marks = win.get("clock_marks_ns") if isinstance(win.get("clock_marks_ns"), dict) else {}
    gen_start_ns = marks.get("generate_start")
    first_tok_ns = marks.get("first_token")
    last_tok_ns = marks.get("last_token")
    gen_end_ns = marks.get("generate_end")

    required_ts = {
        "sync_begin_ns": sync_begin_ns,
        "engine_begin_ns": engine_begin_ns,
        "generate_start": gen_start_ns,
        "first_token": first_tok_ns,
        "last_token": last_tok_ns,
        "generate_end": gen_end_ns,
        "engine_end_ns": engine_end_ns,
        "sync_end_ns": sync_end_ns,
    }
    optional_page_ts_ok = (
        (page_begin_ns is None or is_strict_int(page_begin_ns))
        and (page_end_ns is None or is_strict_int(page_end_ns))
        and ((page_begin_ns is None) == (page_end_ns is None))
    )
    all_ts_int = all(is_strict_int(v) for v in required_ts.values()) and optional_page_ts_ok
    ordered_chain = [
        ("sync_begin_ns", sync_begin_ns),
        *( [("page_begin_ns", page_begin_ns)] if page_begin_ns is not None else [] ),
        ("engine_begin_ns", engine_begin_ns),
        ("generate_start", gen_start_ns),
        ("first_token", first_tok_ns),
        ("last_token", last_tok_ns),
        ("generate_end", gen_end_ns),
        ("engine_end_ns", engine_end_ns),
        *( [("page_end_ns", page_end_ns)] if page_end_ns is not None else [] ),
        ("sync_end_ns", sync_end_ns),
    ]
    recorded_ts = dict(required_ts)
    if page_begin_ns is not None:
        recorded_ts["page_begin_ns"] = page_begin_ns
    if page_end_ns is not None:
        recorded_ts["page_end_ns"] = page_end_ns
    order_violations: list[str] = []
    if all_ts_int:
        for (n0, v0), (n1, v1) in zip(ordered_chain, ordered_chain[1:]):
            if v0 > v1:  # type: ignore[operator]
                order_violations.append(f"{n0} ({v0}) > {n1} ({v1})")

    outer_sync_ns = (
        int(sync_end_ns - sync_begin_ns)
        if is_strict_int(sync_begin_ns) and is_strict_int(sync_end_ns)
        else None
    )
    inner_page_sync_ns = (
        int(page_end_ns - page_begin_ns)
        if is_strict_int(page_begin_ns) and is_strict_int(page_end_ns)
        else None
    )
    outer_minus_inner_ns = (
        int(outer_sync_ns - inner_page_sync_ns)
        if is_strict_int(outer_sync_ns) and is_strict_int(inner_page_sync_ns)
        else None
    )
    first_cb_to_gen_return_ns = (
        int(gen_end_ns - first_tok_ns)
        if is_strict_int(first_tok_ns) and is_strict_int(gen_end_ns)
        else None
    )
    first_to_last_tok_ns = (
        int(last_tok_ns - first_tok_ns)
        if is_strict_int(first_tok_ns) and is_strict_int(last_tok_ns)
        else None
    )
    gen_start_to_first_cb_ns = (
        int(first_tok_ns - gen_start_ns)
        if is_strict_int(gen_start_ns) and is_strict_int(first_tok_ns)
        else None
    )
    engine_ns = (
        int(engine_end_ns - engine_begin_ns)
        if is_strict_int(engine_begin_ns) and is_strict_int(engine_end_ns)
        else None
    )

    recorded_clocks = call.get("clocks") if isinstance(call.get("clocks"), dict) else {}
    outer_rec_diff_s = (
        abs((outer_sync_ns / 1e9) - recorded_clocks["outer_sync_s"])
        if is_strict_int(outer_sync_ns)
        and isinstance(recorded_clocks.get("outer_sync_s"), (int, float))
        else None
    )
    post_first_rec_diff_s = (
        abs((first_cb_to_gen_return_ns / 1e9) - recorded_clocks["post_first_s"])
        if is_strict_int(first_cb_to_gen_return_ns)
        and isinstance(recorded_clocks.get("post_first_s"), (int, float))
        else None
    )

    valid_monotonic_ns = (
        all_ts_int
        and not order_violations
        and is_strict_int(outer_sync_ns)
        and outer_sync_ns > 0  # type: ignore[operator]
        and is_strict_int(first_cb_to_gen_return_ns)
        and first_cb_to_gen_return_ns > 0  # type: ignore[operator]
    )

    # 4. Memory and per-call wall-time gates (exact integer comparisons)
    vram_obj = win.get("vram") if isinstance(win.get("vram"), dict) else {}
    win_reserved = vram_obj.get("cuda_max_reserved_bytes")
    win_allocated = vram_obj.get("cuda_max_allocated_bytes")
    before_reserved = call.get("reserved_before_native_bytes")
    after_reserved = call.get("reserved_after_native_bytes")
    reserved_candidates = [
        v for v in (win_reserved, before_reserved, after_reserved) if is_strict_int(v)
    ]
    peak_reserved_bytes = max(reserved_candidates) if is_strict_int(win_reserved) else None
    vram_ok = (
        is_strict_int(peak_reserved_bytes)
        and 0 < peak_reserved_bytes <= VRAM_LIMIT_BYTES  # type: ignore[operator]
    )
    time_ok = (
        is_strict_int(outer_sync_ns)
        and 0 < outer_sync_ns <= CALL_LIMIT_NS  # type: ignore[operator]
    )

    result.update(
        call_complete=call_complete,
        call_checks=call_checks,
        parity={
            "exact": parity_exact,
            "id_count": len(actual_ids) if isinstance(actual_ids, list) else None,
            "first_divergence": first_div,
            "guard_calls_present": guard_present,
            "guard_calls": guard_calls if guard_present else None,
            "checks": parity_checks,
            "raw_field_matches": raw_field_matches,
        },
        clocks={
            "valid_monotonic_ns": valid_monotonic_ns,
            "all_timestamps_int": all_ts_int,
            "order_violations": order_violations,
            "raw_ns": recorded_ts,
            "outer_sync_ns": outer_sync_ns,
            "outer_sync_s": (outer_sync_ns / 1e9) if is_strict_int(outer_sync_ns) else None,
            "inner_page_sync_ns": inner_page_sync_ns,
            "inner_page_sync_s": (
                inner_page_sync_ns / 1e9 if is_strict_int(inner_page_sync_ns) else None
            ),
            "outer_minus_inner_ns": outer_minus_inner_ns,
            "first_callback_to_gen_return_ns": first_cb_to_gen_return_ns,
            "first_callback_to_gen_return_s": (
                first_cb_to_gen_return_ns / 1e9
                if is_strict_int(first_cb_to_gen_return_ns)
                else None
            ),
            "first_to_last_token_ns": first_to_last_tok_ns,
            "generate_start_to_first_callback_ns": gen_start_to_first_cb_ns,
            "engine_ns": engine_ns,
            "recorded_outer_diff_s": outer_rec_diff_s,
            "recorded_post_first_diff_s": post_first_rec_diff_s,
        },
        resources={
            "window_cuda_max_reserved_bytes": win_reserved,
            "window_cuda_max_allocated_bytes": win_allocated,
            "reserved_before_native_bytes": before_reserved,
            "reserved_after_native_bytes": after_reserved,
            "peak_reserved_bytes": peak_reserved_bytes,
            "peak_reserved_gib": (
                peak_reserved_bytes / (1024**3)
                if is_strict_int(peak_reserved_bytes)
                else None
            ),
            "vram_limit_bytes": VRAM_LIMIT_BYTES,
            "vram_ok": vram_ok,
            "outer_sync_ns": outer_sync_ns,
            "call_limit_ns": CALL_LIMIT_NS,
            "time_ok": time_ok,
        },
    )
    return result


def inspect_optional_warmup(rows_dir: Path) -> dict[str, Any]:
    warm_dir = rows_dir / WARMUP_ROW
    call_path = rows_dir / f"{WARMUP_ROW}.call.json"
    if not warm_dir.exists() and not call_path.exists():
        return {"present": False}

    call, _, _, call_err = load_json_file(call_path)
    win, _, _, win_err = load_json_file(warm_dir / "window-001.json")
    if call_err or win_err or not isinstance(call, dict) or not isinstance(win, dict):
        return {
            "present": True,
            "ok": False,
            "errors": [e for e in (call_err, win_err) if e is not None],
        }

    ids = win.get("window_token_ids")
    sync_begin_ns = call.get("sync_begin_ns")
    sync_end_ns = call.get("sync_end_ns")
    outer_ns = (
        int(sync_end_ns - sync_begin_ns)
        if is_strict_int(sync_begin_ns) and is_strict_int(sync_end_ns)
        else None
    )
    vram_obj = win.get("vram") if isinstance(win.get("vram"), dict) else {}
    res_candidates = [
        v
        for v in (
            vram_obj.get("cuda_max_reserved_bytes"),
            call.get("reserved_before_native_bytes"),
            call.get("reserved_after_native_bytes"),
        )
        if is_strict_int(v)
    ]
    peak_res = max(res_candidates) if res_candidates else None
    checks = {
        "status_completed": call.get("status") == "completed",
        "error_none": call.get("error") is None,
        "not_observed": call.get("observed") is not True,
        "id_count_57": isinstance(ids, list) and len(ids) == EXPECTED_WARMUP_IDS,
        "finish_reason_stop": win.get("finish_reason") == "stop",
        "vram_le_8gib": is_strict_int(peak_res) and 0 < peak_res <= VRAM_LIMIT_BYTES,  # type: ignore[operator]
        "outer_le_120s": is_strict_int(outer_ns) and 0 < outer_ns <= CALL_LIMIT_NS,  # type: ignore[operator]
    }
    return {
        "present": True,
        "ok": all(checks.values()),
        "checks": checks,
        "id_count": len(ids) if isinstance(ids, list) else None,
        "outer_sync_ns": outer_ns,
        "outer_sync_s": (outer_ns / 1e9) if is_strict_int(outer_ns) else None,
        "sync_end_ns": sync_end_ns if is_strict_int(sync_end_ns) else None,
        "peak_reserved_bytes": peak_res,
    }


def evaluate_results(results_dir: Path, ref_dir: Path) -> dict[str, Any]:
    ref = load_reference(ref_dir)
    rows_dir = results_dir / "rows" if (results_dir / "rows").is_dir() else results_dir
    used_rows_subdir = rows_dir != results_dir

    expected_entries = set(MEASURED_ROWS) | {f"{r}.call.json" for r in MEASURED_ROWS}
    optional_entries = {WARMUP_ROW, f"{WARMUP_ROW}.call.json"}
    actual_entries = (
        sorted(p.name for p in rows_dir.iterdir()) if rows_dir.is_dir() else []
    )
    unexpected_entries = sorted(
        name for name in actual_entries if name not in (expected_entries | optional_entries)
    )

    row_reports = {
        name: evaluate_measured_row(name, rows_dir, ref) for name in MEASURED_ROWS
    }
    warmup_report = inspect_optional_warmup(rows_dir)

    # Cross-row monotonic schedule ordering
    inter_row_gaps_ns: dict[str, int | None] = {}
    inter_row_violations: list[str] = []
    if warmup_report.get("present") and is_strict_int(warmup_report.get("sync_end_ns")):
        a1_begin = (row_reports["01-A1"].get("clocks") or {}).get("raw_ns", {}).get("sync_begin_ns")
        if is_strict_int(a1_begin):
            gap = int(a1_begin - warmup_report["sync_end_ns"])
            inter_row_gaps_ns["00-warmup->01-A1"] = gap
            if gap < 0:
                inter_row_violations.append(f"00-warmup.sync_end_ns > 01-A1.sync_begin_ns ({gap})")

    for prev_name, curr_name in zip(MEASURED_ROWS, MEASURED_ROWS[1:]):
        prev_end = (row_reports[prev_name].get("clocks") or {}).get("raw_ns", {}).get("sync_end_ns")
        curr_begin = (row_reports[curr_name].get("clocks") or {}).get("raw_ns", {}).get("sync_begin_ns")
        if is_strict_int(prev_end) and is_strict_int(curr_begin):
            gap = int(curr_begin - prev_end)
            inter_row_gaps_ns[f"{prev_name}->{curr_name}"] = gap
            if gap < 0:
                inter_row_violations.append(
                    f"{prev_name}.sync_end_ns ({prev_end}) > {curr_name}.sync_begin_ns ({curr_begin})"
                )
        else:
            inter_row_gaps_ns[f"{prev_name}->{curr_name}"] = None

    outer_spread = compute_spread_int(
        {
            r: (row_reports[r].get("clocks") or {}).get("outer_sync_ns")
            for r in MEASURED_ROWS
        }
    )
    inner_spread = compute_spread_int(
        {
            r: (row_reports[r].get("clocks") or {}).get("inner_page_sync_ns")
            for r in MEASURED_ROWS
        }
    )
    first_cb_spread = compute_spread_int(
        {
            r: (row_reports[r].get("clocks") or {}).get("first_callback_to_gen_return_ns")
            for r in MEASURED_ROWS
        }
    )

    # Optional suite-level metadata (load.json, suite-preflight.json, failure sentinels)
    suite_aux: dict[str, Any] = {}
    if used_rows_subdir:
        for fname in ("load.json", "suite-preflight.json"):
            obj, fsha, fbytes, err = load_json_file(results_dir / fname)
            if obj is not None and isinstance(obj, dict):
                suite_aux[fname] = {
                    "sha256": fsha,
                    "bytes": fbytes,
                    "pid": obj.get("pid"),
                    "creation_filetime": obj.get("creation_filetime"),
                    "elapsed_s": obj.get("elapsed_s"),
                }
        suite_aux["failure_sentinels"] = sorted(
            fname
            for fname in ("load-failed.json", "suite-preflight-failed.json")
            if (results_dir / fname).exists()
        )

    gates = {
        "six_of_six_files_complete": all(
            row_reports[r]["files_complete"] for r in MEASURED_ROWS
        ),
        "six_of_six_calls_complete": all(
            row_reports[r]["call_complete"] for r in MEASURED_ROWS
        ),
        "no_unexpected_row_entries": len(unexpected_entries) == 0,
        "no_suite_failure_sentinels": len(suite_aux.get("failure_sentinels") or []) == 0,
        "exact_archive_parity_all_6": all(
            row_reports[r]["parity"]["exact"] for r in MEASURED_ROWS
        ),
        "monotonic_ns_clocks_all_6": (
            all(row_reports[r]["clocks"]["valid_monotonic_ns"] for r in MEASURED_ROWS)
            and len(inter_row_violations) == 0
        ),
        "vram_le_8gib_all_6": all(
            row_reports[r]["resources"]["vram_ok"] for r in MEASURED_ROWS
        ),
        "outer_time_le_120s_all_6": all(
            row_reports[r]["resources"]["time_ok"] for r in MEASURED_ROWS
        ),
        "outer_spread_le_5pct_int": bool(outer_spread["passes_le_5pct_int"]),
    }

    non_spread_ok = all(v for k, v in gates.items() if k != "outer_spread_le_5pct_int")
    if non_spread_ok and gates["outer_spread_le_5pct_int"]:
        verdict = "PASS"
    elif non_spread_ok and not gates["outer_spread_le_5pct_int"]:
        verdict = "FAIL_SPREAD"
    else:
        verdict = "FAIL"

    return {
        "checker": "WP-0056 independent stdlib CPU replay checker",
        "verdict": verdict,
        "gates": gates,
        "thresholds": {
            "vram_limit_bytes": VRAM_LIMIT_BYTES,
            "call_limit_ns": CALL_LIMIT_NS,
            "spread_integer_rule": f"{SPREAD_DENOMINATOR} * (max_ns - min_ns) <= min_ns",
        },
        "reference": {
            "digests": ref["digests"],
            "checks": ref["checks"],
        },
        "completeness": {
            "used_rows_subdir": used_rows_subdir,
            "expected_measured_rows": list(MEASURED_ROWS),
            "unexpected_row_entries": unexpected_entries,
            "inter_row_gaps_ns": inter_row_gaps_ns,
            "inter_row_violations": inter_row_violations,
            "warmup": warmup_report,
            "suite_aux": suite_aux,
        },
        "spread": {
            "outer_sync_ns": outer_spread,
            "inner_page_sync_ns": inner_spread,
            "first_callback_to_gen_return_ns": first_cb_spread,
        },
        "rows": row_reports,
    }


def _make_synthetic_bundle(
    tmp: Path,
    ref: dict[str, Any],
    outer_durations_ns: tuple[int, ...],
    *,
    mutate_token: bool = False,
) -> Path:
    rows_dir = tmp / "rows"
    rows_dir.mkdir(parents=True, exist_ok=True)
    t_cursor = 1_000_000_000_000
    for row_name, dur_ns in zip(MEASURED_ROWS, outer_durations_ns):
        rdir = rows_dir / row_name
        rdir.mkdir()
        win = json.loads(json.dumps(ref["window"]))
        raw = json.loads(json.dumps(ref["raw"]))
        page = json.loads(json.dumps(ref["page"]))
        if mutate_token and row_name == "06-A6":
            win["window_token_ids"][-1] += 1

        sync_begin = t_cursor
        page_begin = sync_begin + 10_000
        engine_begin = page_begin + 100_000
        gen_start = engine_begin + 50_000_000
        first_tok = gen_start + 350_000_000
        gen_end = sync_begin + dur_ns - 200_000
        last_tok = gen_end - 90_000_000
        engine_end = gen_end + 50_000
        page_end = sync_begin + dur_ns - 20_000
        sync_end = sync_begin + dur_ns

        win["engine_begin_ns"] = engine_begin
        win["engine_end_ns"] = engine_end
        win["clock_marks_ns"] = {
            "generate_start": gen_start,
            "first_token": first_tok,
            "last_token": last_tok,
            "generate_end": gen_end,
        }
        win["wp55_common_calls"] = {
            "ngram_guard": EXPECTED_FORWARDS,
            "page_guard": EXPECTED_FORWARDS,
            "stream_put": EXPECTED_REF_IDS,
        }
        call = {
            "row": row_name,
            "arm": "A",
            "observed": False,
            "status": "completed",
            "error": None,
            "tool3_before": None,
            "tool4_before": None,
            "tool3_after": None,
            "tool4_after": None,
            "dash_infer_on_after": False,
            "sync_begin_ns": sync_begin,
            "page_begin_ns": page_begin,
            "page_end_ns": page_end,
            "sync_end_ns": sync_end,
            "reserved_before_native_bytes": 7_480_541_184,
            "reserved_after_native_bytes": 7_480_541_184,
            "clocks": {
                "outer_sync_s": dur_ns / 1e9,
                "post_first_s": (gen_end - first_tok) / 1e9,
            },
        }
        (rdir / "window-001.json").write_text(json.dumps(win), encoding="utf-8")
        (rdir / "raw-001.json").write_text(json.dumps(raw), encoding="utf-8")
        (rdir / "page-001.json").write_text(json.dumps(page), encoding="utf-8")
        (rows_dir / f"{row_name}.call.json").write_text(json.dumps(call), encoding="utf-8")
        t_cursor = sync_end + 5_000_000
    return tmp


def run_self_test(ref_dir: Path) -> int:
    ref = load_reference(ref_dir)
    base = 40_000_000_000  # 40.0 s exact
    exact_5pct = 42_000_000_000  # (42 - 40) / 40 = 0.05 exact -> PASS
    over_5pct_1ns = 42_000_000_001  # +1 ns over 5% -> FAIL_SPREAD

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        rep_pass = evaluate_results(
            _make_synthetic_bundle(root / "pass", ref, (base, base + 1, base, base, base, exact_5pct)),
            ref_dir,
        )
        rep_spread = evaluate_results(
            _make_synthetic_bundle(root / "spread", ref, (base, base, base, base, base, over_5pct_1ns)),
            ref_dir,
        )
        rep_parity = evaluate_results(
            _make_synthetic_bundle(root / "parity", ref, (base,) * 6, mutate_token=True),
            ref_dir,
        )

    assert rep_pass["verdict"] == "PASS", rep_pass["gates"]
    assert rep_pass["spread"]["outer_sync_ns"]["margin_ns"] == 0
    assert rep_spread["verdict"] == "FAIL_SPREAD", rep_spread["gates"]
    assert rep_spread["spread"]["outer_sync_ns"]["margin_ns"] == -20
    assert rep_parity["verdict"] == "FAIL", rep_parity["gates"]
    assert rep_parity["rows"]["06-A6"]["parity"]["first_divergence"] == EXPECTED_REF_IDS - 1

    print(
        json.dumps(
            {
                "self_test": "PASS",
                "reference_verified": True,
                "boundary_5pct_exact_margin_ns": rep_pass["spread"]["outer_sync_ns"]["margin_ns"],
                "boundary_5pct_plus_1ns_margin_ns": rep_spread["spread"]["outer_sync_ns"]["margin_ns"],
                "parity_mutation_caught_at_index": rep_parity["rows"]["06-A6"]["parity"]["first_divergence"],
            },
            indent=2,
        )
    )
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="WP-0056 independent stdlib CPU replay checker for rows/01-A1..06-A6."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="<results_dir> <reference_dir>, or with --self-test: <reference_dir>",
    )
    parser.add_argument(
        "--out",
        "-o",
        type=Path,
        default=None,
        help="Optional output path for the JSON replay report.",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run pure-CPU synthetic boundary self-tests against <reference_dir>.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.self_test:
        if len(args.paths) != 1:
            print("error: --self-test expects exactly one path: <reference_dir>", file=sys.stderr)
            return 2
        return run_self_test(Path(args.paths[0]))

    if len(args.paths) != 2:
        print("error: expected <results_dir> <reference_dir>", file=sys.stderr)
        return 2

    results_dir, ref_dir = Path(args.paths[0]), Path(args.paths[1])
    try:
        report = evaluate_results(results_dir, ref_dir)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(payload.encode("utf-8"))
    sys.stdout.write(payload)
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
