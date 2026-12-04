"""Frozen additive multi-segment audit and scoring wrapper for WP-0049 (NB-1 pre-opening freeze).

Owner: eld-rd-reviewer (independent non-author and held-out custodian).
Standard library only (Python 3.12+); zero GPU/torch/model dependencies; zero writes to empirical inputs.

Design guarantees:
1. Leaves immutable `scorer.py` (v1.0), `scorer_v1_1.py` (v1.1), `score_heldout_path.py`, and
   `score_heldout_path_r4.py` completely untouched; 100% of field extraction, literal classification,
   paired statistics, `wp49-raw/2` digest verification, and `D0-D7` dev depth receipt checks remain
   delegated to the normative frozen r4/v1.1 stack.
2. Consumes the authoritative multi-segment assembled stream (`RESTORED.jsonl`) directly without
   rewriting any empirical file:
   - Enforces strict newline framing, complete freeze-receipt SHA-256 & line-count match, exact
     segment header sequence (`segment = 0..M-1`), exact byte-level SHA-256 & byte-length match
     between each `wp49-segment/1` header and its embedded raw bytes, contiguous schedule slices
     `[0, k0], [k0, k1], ..., [k_{M-1}, N]`, strict phase discipline (`predict` in Segment 0,
     `predict-resume` in Segment `s >= 1`), strict `T2-p0` warmup validation, contiguous segment-local
     `call_index` and `schedule_position`, strict `wp49-event/1` placement, and exact ordered 36-cell
     primary `H` cohort matching `primary-schedule.json["primary_order"]`.
   - Projects ONLY `phase == "predict-resume"` -> `"predict"` in-memory for normative scoring,
     retaining every other native field (`status`, `finish_reason`, `raw_text`, `raw_text_sha256`,
     `token_ids`, `token_ids_sha256`, `n_tokens`, `wall_s`, `depth`, `checkpoint_sha256`,
     `image_sha256`, `error`, etc.), and optionally reconciles field-by-field against coordinator's
     frozen inert transport (`primary_score_input.py`, SHA-256 `bc0b31f4...`).
3. Distinguishes and preserves per-segment provenance and resource boundaries without backfilling:
   - Segment 0 (externally stopped `predict-01`): explicitly preserves `has_inner_terminal_receipts=False`,
     `inner_cold_load_s=None`, and `inner_postflight_verified=None`, while verifying
     `interrupt-worker-identity.json` (pinned interpreter & env) and `pre-continuation-checks.json`
     (18 external Q0 model objects & 3 runtime files unchanged, `includes_outcome_or_truth_checks=False`).
   - Resumed segment(s) (`s >= 1`): verifies finished terminal `worker.json` via `score_heldout_path_r4`
     18-object preflight/postflight provenance, `supervisor.json` clean exit, actual per-segment
     `cold_load_s`, and optional `call-starts.jsonl`. Never stamps Segment 1's `cold_load_s` onto
     Segment 0 rows.
4. Computes both pooled normative 6-page contrasts AND exact process-boundary-stratified normative
   parity & contrasts (including the 6 cross-process `(3 pages x 2 checkpoints)` stock-vs-depth
   comparisons vs the 6 same-process `(3 pages x 2 checkpoints)` comparisons, generalizing cleanly
   to 3+ segments), plus optional strictly isolated 1st-page independent hardware `recheck` (`label="RC"`,
   `counts_in_primary_estimate=False`).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402
import score_heldout_path as prev_wrap  # noqa: E402
import score_heldout_path_r4 as r4_wrap  # noqa: E402

MULTISEG_SCHEMA = "wp49-frozen-scoring-path/1.3-multiseg"
EXPECTED_TRANSPORT_SHA256 = "bc0b31f4ad900d00b205fba5574a8652a3b46ecfc57e8ed02aff0d7984efe4ae"
EXPECTED_BASE_PY_SHA256 = "4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a"
EXPECTED_GPU_UUID = "GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
WARM_PAGE = "T2-p0"
CK_MAP = {"theta0": "theta0-stock", "fitted": "fitted"}
SCHEMA_SEGMENT = "wp49-segment/1"
SCHEMA_EVENT = "wp49-event/1"
SCHEMA_RAW2 = "wp49-raw/2"
SCHEMA_START = "wp49-call-start/1"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _strict_frame(data: bytes, what: str) -> list[tuple[bytes, dict[str, Any]]]:
    """Strict UTF-8 newline-framed JSONL parser (zero blank lines, must end with LF)."""
    if not data:
        return []
    if not data.endswith(b"\n"):
        raise ValueError(f"{what}: stream does not end with a newline")
    out: list[tuple[bytes, dict[str, Any]]] = []
    for idx, raw_line in enumerate(data.split(b"\n")[:-1], start=1):
        if not raw_line:
            raise ValueError(f"{what}: line {idx} is blank")
        try:
            obj = json.loads(raw_line.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ValueError(f"{what}: line {idx} is not valid UTF-8 JSON") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"{what}: line {idx} is not a JSON object")
        out.append((raw_line + b"\n", obj))
    return out


def _verify_raw2_row_digests(row: dict[str, Any], where: str) -> None:
    """Fail-closed check of wp49-raw/2 built-in raw_text_sha256 and token_ids_sha256."""
    raw_text = row.get("raw_text")
    if isinstance(raw_text, str) and row.get("raw_text_sha256") is not None:
        if _sha256_bytes(raw_text.encode("utf-8")) != row["raw_text_sha256"]:
            raise ValueError(f"{where}: raw_text_sha256 integrity mismatch")
    toks = row.get("token_ids")
    if isinstance(toks, list) and row.get("token_ids_sha256") is not None:
        tok_sha = _sha256_bytes(json.dumps(toks, separators=(",", ":")).encode("utf-8"))
        if tok_sha != row["token_ids_sha256"]:
            raise ValueError(f"{where}: token_ids_sha256 integrity mismatch")


def load_schedule(path: Path) -> list[list[str]]:
    """Load ordered primary schedule from primary-schedule.json (`primary_order`) or plan.json (`schedule`)."""
    doc = _read_json(path)
    sched = doc.get("primary_order") if isinstance(doc, dict) and "primary_order" in doc else doc.get("schedule")
    if not isinstance(sched, list) or not sched:
        raise ValueError(f"Schedule file {path} missing non-empty primary_order/schedule")
    for idx, entry in enumerate(sched):
        if not (isinstance(entry, list) and len(entry) == 3 and all(isinstance(x, str) for x in entry)):
            raise ValueError(f"Schedule entry {idx} malformed: {entry!r}")
        if entry[1] not in CK_MAP:
            raise ValueError(f"Schedule entry {idx} has unknown checkpoint key {entry[1]!r}")
    return sched


def parse_and_audit_assembly(
    assembly_bytes: bytes,
    schedule: list[list[str]],
    *,
    freeze_doc: dict[str, Any] | None = None,
    expected_page_sha256s: dict[str, str] | None = None,
    allow_single_segment: bool = False,
) -> dict[str, Any]:
    """Strictly parse and cryptographically audit a multi-segment assembled primary stream.

    Returns projected `wp49-raw/2` primary H records (with ONLY `phase="predict-resume"` projected
    to `"predict"` in-memory), full segment/warmup/event audit records, and exact `(page, ckpt, arm) -> segment` map.
    """
    stream_sha = _sha256_bytes(assembly_bytes)
    framed = _strict_frame(assembly_bytes, "primary_assembly")
    if not framed:
        raise ValueError("primary_assembly: stream is empty")

    if freeze_doc is not None:
        want_sha = freeze_doc.get("stream_sha256")
        if not isinstance(want_sha, str) or want_sha != stream_sha:
            raise ValueError(f"Assembly SHA-256 mismatch against freeze receipt: {stream_sha} != {want_sha}")
        if isinstance(freeze_doc.get("lines"), int) and freeze_doc["lines"] != len(framed):
            raise ValueError(f"Assembly line count mismatch against freeze receipt: {len(framed)} != {freeze_doc['lines']}")

    expected_triples = [(p, CK_MAP[c], a) for p, c, a in schedule]
    if len(set(expected_triples)) != len(expected_triples):
        raise ValueError("Expected schedule contains duplicate (page_id, checkpoint, arm) entries")

    # Group lines into segments: each segment begins with wp49-segment/1, followed by its raw rows,
    # followed optionally by wp49-event/1 charge event(s) for that segment.
    segments_raw: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    for line_no, (line_bytes, obj) in enumerate(framed, start=1):
        schema = obj.get("schema")
        if schema == SCHEMA_SEGMENT:
            cur = {"header_line": line_no, "header": obj, "raw_entries": [], "events": []}
            segments_raw.append(cur)
        elif schema == SCHEMA_RAW2:
            if cur is None:
                raise ValueError(f"line {line_no}: wp49-raw/2 appeared before initial wp49-segment/1 header")
            if cur["events"]:
                raise ValueError(f"line {line_no}: wp49-raw/2 appeared after wp49-event/1 in segment {cur['header'].get('segment')}")
            cur["raw_entries"].append((line_no, line_bytes, obj))
        elif schema == SCHEMA_EVENT:
            if cur is None:
                raise ValueError(f"line {line_no}: wp49-event/1 appeared before any wp49-segment/1 header")
            cur["events"].append((line_no, obj))
        else:
            raise ValueError(f"line {line_no}: unsupported schema in primary assembly: {schema!r}")

    if not segments_raw:
        raise ValueError("primary_assembly: no wp49-segment/1 headers found")
    if not allow_single_segment and len(segments_raw) < 2:
        raise ValueError(f"primary_assembly: expected at least 2 segments, found {len(segments_raw)}")

    segment_audits: list[dict[str, Any]] = []
    excluded_warmups: list[dict[str, Any]] = []
    charge_events: list[dict[str, Any]] = []
    projected_rows: list[dict[str, Any]] = []
    projected_lines: list[bytes] = []
    original_h_rows: list[dict[str, Any]] = []
    cell_to_segment: dict[tuple[str, str, str], int] = {}
    observed_triples: list[tuple[str, str, str]] = []
    phase_alias_count = 0
    prev_hi = 0

    for seg_idx, seg in enumerate(segments_raw):
        hdr = seg["header"]
        if hdr.get("segment") != seg_idx:
            raise ValueError(f"line {seg['header_line']}: expected segment index {seg_idx}, got {hdr.get('segment')!r}")

        expected_phase = "predict" if seg_idx == 0 else "predict-resume"
        if hdr.get("phase") != expected_phase:
            raise ValueError(f"segment {seg_idx}: header phase {hdr.get('phase')!r} != expected {expected_phase!r}")

        cells = hdr.get("cells")
        if not (isinstance(cells, list) and len(cells) == 2 and all(isinstance(x, int) for x in cells)):
            raise ValueError(f"segment {seg_idx}: malformed cells interval {cells!r}")
        lo, hi = cells
        if lo != prev_hi or not (lo <= hi <= len(expected_triples)):
            raise ValueError(f"segment {seg_idx}: non-contiguous or out-of-range cells {cells} (prev_hi={prev_hi})")
        if hdr.get("schedule_position_offset") != lo:
            raise ValueError(f"segment {seg_idx}: schedule_position_offset {hdr.get('schedule_position_offset')!r} != {lo}")
        prev_hi = hi

        raw_entries = seg["raw_entries"]
        raw_blob = b"".join(lb for _, lb, _ in raw_entries)
        raw_blob_sha = _sha256_bytes(raw_blob)
        if hdr.get("raw_sha256") != raw_blob_sha or hdr.get("raw_bytes") != len(raw_blob):
            raise ValueError(
                f"segment {seg_idx}: embedded raw bytes mismatch header "
                f"(sha {raw_blob_sha} vs {hdr.get('raw_sha256')}, bytes {len(raw_blob)} vs {hdr.get('raw_bytes')})"
            )
        if hdr.get("rows") != len(raw_entries):
            raise ValueError(f"segment {seg_idx}: header rows={hdr.get('rows')} != actual {len(raw_entries)}")

        expected_h_count = hi - lo
        seg_warm_wall_s: float | None = None
        seg_h_wall_sum = 0.0

        if len(raw_entries) == 0:
            if expected_h_count != 0 or hdr.get("warmup_rows") != 0:
                raise ValueError(f"segment {seg_idx}: empty segment inconsistent with cells={cells} or warmup_rows={hdr.get('warmup_rows')}")
        else:
            if hdr.get("warmup_rows") != 1:
                raise ValueError(f"segment {seg_idx}: non-empty segment must declare warmup_rows=1, got {hdr.get('warmup_rows')!r}")
            w_line_no, _, w_obj = raw_entries[0]
            if (
                w_obj.get("phase") != expected_phase
                or w_obj.get("label") != "warmup"
                or w_obj.get("warm") is not False
                or w_obj.get("page_id") != WARM_PAGE
                or w_obj.get("checkpoint") != "theta0-stock"
                or w_obj.get("arm") != "stock"
                or w_obj.get("call_index") != 1
                or w_obj.get("schedule_position") is not None
            ):
                raise ValueError(f"segment {seg_idx} line {w_line_no}: first row is not a valid excluded T2-p0 warmup")
            _verify_raw2_row_digests(w_obj, f"segment {seg_idx} warmup line {w_line_no}")
            if isinstance(w_obj.get("wall_s"), (int, float)):
                seg_warm_wall_s = float(w_obj["wall_s"])
            excluded_warmups.append(
                {
                    "segment": seg_idx,
                    "run": hdr.get("run"),
                    "phase": w_obj.get("phase"),
                    "page_id": w_obj.get("page_id"),
                    "checkpoint": w_obj.get("checkpoint"),
                    "arm": w_obj.get("arm"),
                    "call_index": w_obj.get("call_index"),
                    "warm": w_obj.get("warm"),
                    "wall_s": seg_warm_wall_s,
                    "status": w_obj.get("status"),
                }
            )

            h_entries = raw_entries[1:]
            if len(h_entries) != expected_h_count:
                raise ValueError(f"segment {seg_idx}: H row count {len(h_entries)} != cells span {expected_h_count}")

            for local_pos, (line_no, line_bytes, obj) in enumerate(h_entries):
                if obj.get("phase") != expected_phase:
                    raise ValueError(f"segment {seg_idx} line {line_no}: phase {obj.get('phase')!r} != {expected_phase!r}")
                if obj.get("label") != "H" or obj.get("warm") is not True:
                    raise ValueError(
                        f"segment {seg_idx} line {line_no}: expected label='H' and warm=True, "
                        f"got label={obj.get('label')!r} warm={obj.get('warm')!r}"
                    )
                if obj.get("call_index") != local_pos + 2:
                    raise ValueError(
                        f"segment {seg_idx} line {line_no}: call_index {obj.get('call_index')!r} != expected {local_pos + 2}"
                    )
                if obj.get("schedule_position") != local_pos:
                    raise ValueError(
                        f"segment {seg_idx} line {line_no}: schedule_position {obj.get('schedule_position')!r} != expected {local_pos}"
                    )
                _verify_raw2_row_digests(obj, f"segment {seg_idx} line {line_no}")

                triple = (obj.get("page_id"), obj.get("checkpoint"), obj.get("arm"))
                want_triple = expected_triples[lo + local_pos]
                if triple != want_triple:
                    raise ValueError(
                        f"segment {seg_idx} line {line_no}: global pos {lo + local_pos} got {triple!r}, expected {want_triple!r}"
                    )
                if triple in cell_to_segment:
                    raise ValueError(f"segment {seg_idx} line {line_no}: duplicate primary cell {triple!r}")
                if expected_page_sha256s is not None:
                    want_img = expected_page_sha256s.get(triple[0])
                    if want_img is None:
                        raise ValueError(f"segment {seg_idx} line {line_no}: page_id {triple[0]!r} absent from committed pages")
                    if obj.get("image_sha256") is not None and obj["image_sha256"] != want_img:
                        raise ValueError(
                            f"segment {seg_idx} line {line_no}: image_sha256 mismatch for {triple[0]}: "
                            f"{obj.get('image_sha256')} != {want_img}"
                        )

                cell_to_segment[triple] = seg_idx
                observed_triples.append(triple)
                original_h_rows.append(dict(obj))
                if isinstance(obj.get("wall_s"), (int, float)):
                    seg_h_wall_sum += float(obj["wall_s"])

                proj = dict(obj)
                if proj["phase"] == "predict-resume":
                    proj["phase"] = "predict"
                    proj_line = json.dumps(proj, sort_keys=True, ensure_ascii=False).encode("utf-8") + b"\n"
                    phase_alias_count += 1
                else:
                    proj_line = line_bytes
                projected_rows.append(proj)
                projected_lines.append(proj_line)

        seg_events_clean: list[dict[str, Any]] = []
        for ev_line_no, ev in seg["events"]:
            if ev.get("segment") != seg_idx:
                raise ValueError(f"line {ev_line_no}: wp49-event/1 segment {ev.get('segment')!r} != enclosing segment {seg_idx}")
            ev_rec = {
                "segment": seg_idx,
                "call_index": ev.get("call_index"),
                "cell": ev.get("cell"),
                "label": ev.get("label"),
                "event": ev.get("event"),
                "started": ev.get("started"),
            }
            seg_events_clean.append(ev_rec)
            charge_events.append(ev_rec)

        segment_audits.append(
            {
                "segment": seg_idx,
                "run": hdr.get("run"),
                "phase": hdr.get("phase"),
                "plan_sha256": hdr.get("plan_sha256"),
                "raw_sha256": raw_blob_sha,
                "raw_bytes": len(raw_blob),
                "rows": len(raw_entries),
                "warmup_rows": hdr.get("warmup_rows"),
                "h_rows": expected_h_count,
                "cells": [lo, hi],
                "schedule_position_offset": lo,
                "warmup_wall_s": seg_warm_wall_s,
                "h_wall_s_sum": round(seg_h_wall_sum, 6),
                "reserved": hdr.get("reserved"),
                "measured": hdr.get("measured"),
                "maximum": hdr.get("maximum"),
                "charge": hdr.get("charge"),
                "fallback_charge": hdr.get("fallback_charge"),
                "receipts_status_in_header": hdr.get("receipts"),
                "process_boundary": hdr.get("process_boundary"),
                "events": seg_events_clean,
            }
        )

    if prev_hi != len(expected_triples) or observed_triples != expected_triples:
        raise ValueError(
            f"Primary native rows do not cover exact ordered schedule: observed={len(observed_triples)}, expected={len(expected_triples)}"
        )

    projected_bytes = b"".join(projected_lines)
    return {
        "assembly_sha256": stream_sha,
        "assembly_bytes": len(assembly_bytes),
        "assembly_lines": len(framed),
        "freeze_verified": freeze_doc is not None,
        "segment_count": len(segment_audits),
        "event_count": len(charge_events),
        "warmup_count": len(excluded_warmups),
        "primary_h_rows_count": len(projected_rows),
        "phase_alias_only_count": phase_alias_count,
        "projected_stream_sha256": _sha256_bytes(projected_bytes),
        "projected_bytes": projected_bytes,
        "projected_rows": projected_rows,
        "original_h_rows": original_h_rows,
        "cell_to_segment": cell_to_segment,
        "segments": segment_audits,
        "excluded_warmups": excluded_warmups,
        "charge_events": charge_events,
    }


def reconcile_with_coordinator_transport(
    assembly_bytes: bytes,
    schedule: list[list[str]],
    parsed: dict[str, Any],
    transport_script: Path,
    *,
    expected_transport_sha256: str | None = EXPECTED_TRANSPORT_SHA256,
) -> dict[str, Any]:
    """Verify field-by-field equivalence between our parser/projection and coordinator's primary_score_input.py."""
    t_sha = v1_0.sha256_file(transport_script)
    if expected_transport_sha256 is not None and t_sha != expected_transport_sha256:
        raise ValueError(f"Coordinator transport script SHA-256 mismatch: {t_sha} != {expected_transport_sha256}")

    spec = importlib.util.spec_from_file_location("wp49_coord_transport", str(transport_script))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    coord_bytes, coord_counts = mod.prepare(assembly_bytes, schedule)
    coord_rows = [json.loads(ln.decode("utf-8")) for ln in coord_bytes.splitlines()]

    if len(coord_rows) != len(parsed["projected_rows"]) or len(coord_rows) != len(parsed["original_h_rows"]):
        raise ValueError("Row count mismatch during transport reconciliation")

    all_equal_to_coord = True
    all_fields_except_phase_preserved = True
    for idx, (orig, ours, coord) in enumerate(zip(parsed["original_h_rows"], parsed["projected_rows"], coord_rows)):
        if ours != coord:
            all_equal_to_coord = False
            raise ValueError(f"Transport reconciliation mismatch at H row {idx}")
        orig_no_phase = {k: v for k, v in orig.items() if k != "phase"}
        coord_no_phase = {k: v for k, v in coord.items() if k != "phase"}
        if orig_no_phase != coord_no_phase:
            all_fields_except_phase_preserved = False
            raise ValueError(f"Non-phase field mutated during transport at H row {idx}")
        want_phase = "predict"
        if coord.get("phase") != want_phase:
            raise ValueError(f"Projected phase at H row {idx} is {coord.get('phase')!r}, expected 'predict'")

    counts_match = (
        coord_counts["primary_rows"] == parsed["primary_h_rows_count"]
        and coord_counts["phase_alias_only"] == parsed["phase_alias_only_count"]
        and coord_counts["excluded"]["segment"] == parsed["segment_count"]
        and coord_counts["excluded"]["event"] == parsed["event_count"]
        and coord_counts["excluded"]["warmup"] == parsed["warmup_count"]
    )
    if not counts_match:
        raise ValueError(f"Excluded/projected counts mismatch: coord={coord_counts}")

    return {
        "transport_script_sha256": t_sha,
        "expected_transport_sha256_matched": expected_transport_sha256 is None or t_sha == expected_transport_sha256,
        "coord_projected_sha256": _sha256_bytes(coord_bytes),
        "projected_bytes_identical": coord_bytes == parsed["projected_bytes"],
        "all_36_records_field_by_field_equal": all_equal_to_coord,
        "all_native_fields_except_phase_preserved": all_fields_except_phase_preserved,
        "counts_match": counts_match,
        "coord_counts": coord_counts,
        "verified": bool(all_equal_to_coord and all_fields_except_phase_preserved and counts_match),
    }


def audit_segment0_provenance(
    seg0_header: dict[str, Any],
    *,
    worker_identity_json: Path | None = None,
    pre_continuation_checks_json: Path | None = None,
    outer_receipt_json: Path | None = None,
    interrupted_origin_json: Path | None = None,
    require_provenance: bool = True,
) -> dict[str, Any]:
    """Audit externally interrupted Segment 0 without fabricating missing inner terminal/load fields."""
    checks: dict[str, bool] = {}
    failure_reasons: list[str] = []

    hdr_receipts_absent = "absent" in str(seg0_header.get("receipts_status_in_header") or "").lower()
    checks["segment0_header_declares_absent_inner_receipts"] = hdr_receipts_absent

    outer_elapsed_from_hdr = (seg0_header.get("measured") or {}).get("outer_elapsed_s")
    outer_elapsed_ok = isinstance(outer_elapsed_from_hdr, (int, float)) and outer_elapsed_from_hdr > 0
    checks["segment0_outer_elapsed_recorded"] = outer_elapsed_ok

    wi_summary: dict[str, Any] | None = None
    if worker_identity_json is not None:
        wi = _read_json(worker_identity_json)
        wi_sha = v1_0.sha256_file(worker_identity_json)
        env = wi.get("env") or {}
        interp = wi.get("interpreter") or {}
        wi_ok = (
            interp.get("sha256") == EXPECTED_BASE_PY_SHA256
            and interp.get("pyvenv_version") == "3.12.10"
            and wi.get("venv_relation") in ("launcher-parent", "direct")
            and env.get("CUDA_VISIBLE_DEVICES") == EXPECTED_GPU_UUID
            and env.get("HF_HUB_OFFLINE") == "1"
            and env.get("TRANSFORMERS_OFFLINE") == "1"
            and env.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8"
            and env.get("OMP_NUM_THREADS") == "1"
            and env.get("MKL_NUM_THREADS") == "1"
            and env.get("OPENBLAS_NUM_THREADS") == "1"
            and env.get("PYTHONHASHSEED") == "0"
        )
        checks["segment0_worker_identity_pinned_runtime_and_env"] = wi_ok
        wi_summary = {
            "sha256": wi_sha,
            "pid": wi.get("pid"),
            "create_time": wi.get("create_time"),
            "venv_relation": wi.get("venv_relation"),
            "interpreter_sha256": interp.get("sha256"),
            "pyvenv_version": interp.get("pyvenv_version"),
            "verified": wi_ok,
        }
    else:
        checks["segment0_worker_identity_pinned_runtime_and_env"] = False

    pre_summary: dict[str, Any] | None = None
    if pre_continuation_checks_json is not None:
        pc = _read_json(pre_continuation_checks_json)
        pc_sha = v1_0.sha256_file(pre_continuation_checks_json)
        pc_ok = (
            pc.get("includes_outcome_or_truth_checks") is False
            and pc.get("raw_sha256") == seg0_header["raw_sha256"]
            and pc.get("raw_bytes") == seg0_header["raw_bytes"]
            and pc.get("lines") == seg0_header["rows"]
            and pc.get("all_lines_complete") is True
            and pc.get("exact_scheduled_primary_prefix") == seg0_header["h_rows"]
            and pc.get("complete_fingerprint_equal") is True
            and pc.get("initial_fingerprint_sha256") == pc.get("pre_continuation_fingerprint_sha256")
            and isinstance(pc.get("initial_fingerprint_sha256"), str)
            and pc.get("model_objects_matching") == 18
            and pc.get("runtime_sources_matching") == 3
        )
        checks["segment0_external_18_object_post_stop_hash_equal"] = pc_ok
        pre_summary = {
            "sha256": pc_sha,
            "initial_fingerprint_sha256": pc.get("initial_fingerprint_sha256"),
            "pre_continuation_fingerprint_sha256": pc.get("pre_continuation_fingerprint_sha256"),
            "model_objects_matching": pc.get("model_objects_matching"),
            "runtime_sources_matching": pc.get("runtime_sources_matching"),
            "missing_inner_terminal_receipts": pc.get("missing_inner_terminal_receipts"),
            "verified": pc_ok,
        }
    else:
        checks["segment0_external_18_object_post_stop_hash_equal"] = False

    outer_summary: dict[str, Any] | None = None
    if outer_receipt_json is not None:
        orc = _read_json(outer_receipt_json)
        orc_sha = v1_0.sha256_file(outer_receipt_json)
        orc_ok = (
            orc.get("supervisor_token") == {"integrity_rid": 8192, "elevated": False, "effective_admin": False}
            and orc.get("exit") is None
            and isinstance(orc.get("elapsed_s"), (int, float))
            and (not outer_elapsed_ok or abs(float(orc["elapsed_s"]) - float(outer_elapsed_from_hdr)) < 1e-6)
        )
        checks["segment0_outer_receipt_consistent"] = orc_ok
        outer_summary = {
            "sha256": orc_sha,
            "elapsed_s": orc.get("elapsed_s"),
            "end_utc": orc.get("end"),
            "error": orc.get("error"),
            "verified": orc_ok,
        }

    origin_summary: dict[str, Any] | None = None
    if interrupted_origin_json is not None:
        io_doc = _read_json(interrupted_origin_json)
        io_sha = v1_0.sha256_file(interrupted_origin_json)
        io_ok = (
            io_doc.get("source") == "001e1aa32b1c4f53839359c95a403689a46dbecd"
            and (wi_summary is None or io_doc.get("inner_worker_identity_sha256") == wi_summary["sha256"])
            and (outer_summary is None or io_doc.get("outer_receipt_sha256") == outer_summary["sha256"])
        )
        checks["segment0_interrupted_origin_consistent"] = io_ok
        origin_summary = {"sha256": io_sha, "lease": io_doc.get("lease"), "verified": io_ok}

    failure_reasons = [k for k, ok in checks.items() if not ok]
    verified = all(checks.values())
    if require_provenance and not verified:
        raise ValueError(f"Segment 0 provenance verification failed: {failure_reasons}")

    return {
        "segment": 0,
        "run": seg0_header.get("run"),
        "has_inner_terminal_receipts": False,
        "inner_worker_json": None,
        "inner_supervisor_json": None,
        "inner_cold_load_s": None,
        "inner_cold_load_status": "unknown_terminated_before_worker_receipt",
        "inner_postflight_verified": None,
        "inner_postflight_status": "unknown_terminated_before_worker_receipt",
        "outer_elapsed_s": outer_elapsed_from_hdr,
        "worker_identity": wi_summary,
        "external_18_object_post_stop_check": pre_summary,
        "outer_receipt": outer_summary,
        "interrupted_origin": origin_summary,
        "checks": checks,
        "failure_reasons": failure_reasons,
        "verified": verified,
        "epistemic_note": (
            "Terminated Segment 0 has no inner worker.json/supervisor.json; external post-stop 18-object hashes "
            "verify unchanged Q0 files on disk and do NOT recreate missing per-process postflight or cold_load_s."
        ),
    }


def audit_resumed_segment_provenance(
    seg_header: dict[str, Any],
    *,
    is_final_segment: bool,
    worker_json: Path | None = None,
    supervisor_json: Path | None = None,
    call_starts_jsonl: Path | None = None,
    stock_qual_json: Path | None = None,
    fingerprints_json: Path | None = None,
    require_provenance: bool = True,
) -> dict[str, Any]:
    """Audit a resumed segment (segment >= 1): full 18-object terminal provenance when finished, explicit nulls if interrupted."""
    seg_idx = seg_header["segment"]
    has_inner = worker_json is not None or supervisor_json is not None

    if is_final_segment and require_provenance and (worker_json is None or supervisor_json is None):
        raise ValueError(f"Final resumed segment {seg_idx} requires both worker.json and supervisor.json")

    if not has_inner:
        # Intermediate externally interrupted resumed segment: preserve missing terminal receipts honestly!
        starts_audit: dict[str, Any] | None = None
        if call_starts_jsonl is not None:
            starts = [obj for _, obj in _strict_frame(call_starts_jsonl.read_bytes(), f"seg{seg_idx}_call_starts")]
            idx_ok = [s.get("call_index") for s in starts] == list(range(1, len(starts) + 1))
            count_ok = seg_header["rows"] <= len(starts) <= seg_header["rows"] + 1
            if not (idx_ok and count_ok):
                raise ValueError(f"segment {seg_idx}: call-starts.jsonl inconsistent with rows={seg_header['rows']}")
            starts_audit = {"sha256": v1_0.sha256_file(call_starts_jsonl), "starts_logged": len(starts), "verified": True}
        return {
            "segment": seg_idx,
            "run": seg_header.get("run"),
            "is_final_segment": is_final_segment,
            "has_inner_terminal_receipts": False,
            "inner_cold_load_s": None,
            "inner_cold_load_status": "unknown_terminated_before_worker_receipt",
            "inner_postflight_verified": None,
            "inner_postflight_status": "unknown_terminated_before_worker_receipt",
            "base_weight_provenance": None,
            "resource_receipts": None,
            "call_starts": starts_audit,
            "verified": not is_final_segment,
            "failure_reasons": [] if not is_final_segment else ["missing_final_segment_inner_receipts"],
        }

    if worker_json is None or supervisor_json is None:
        raise ValueError(f"segment {seg_idx}: provide both worker.json and supervisor.json together")

    base_prov = r4_wrap.verify_base_weight_provenance(
        worker_json, stock_qual_json=stock_qual_json, fingerprints_json=fingerprints_json
    )
    cold_load_s, res_audit = prev_wrap.parse_resource_receipts(worker_json, supervisor_json)
    wrk_doc = _read_json(worker_json)
    sup_doc = _read_json(supervisor_json)

    extra_checks: dict[str, bool] = {
        "worker_passes_match_segment_rows": wrk_doc.get("passes") == seg_header["rows"],
        "supervisor_exit_code_zero": sup_doc.get("exit_code") == 0,
        "supervisor_stop_reason_null": sup_doc.get("stop_reason") is None,
        "supervisor_plan_sha256_matches_header": sup_doc.get("plan_sha256") == seg_header.get("plan_sha256"),
        "cold_load_s_present": isinstance(cold_load_s, float) and cold_load_s > 0,
    }

    starts_audit = None
    if call_starts_jsonl is not None:
        starts = [obj for _, obj in _strict_frame(call_starts_jsonl.read_bytes(), f"seg{seg_idx}_call_starts")]
        st_ok = (
            all(s.get("schema") == SCHEMA_START for s in starts)
            and [s.get("call_index") for s in starts] == list(range(1, len(starts) + 1))
            and len(starts) == wrk_doc.get("passes")
        )
        extra_checks["call_starts_contiguous_and_matches_worker_passes"] = st_ok
        starts_audit = {"sha256": v1_0.sha256_file(call_starts_jsonl), "starts_logged": len(starts), "verified": st_ok}

    all_failures = list(base_prov["failure_reasons"]) + [k for k, ok in extra_checks.items() if not ok]
    verified = bool(base_prov["verified"] and all(extra_checks.values()))
    if require_provenance and not verified:
        raise ValueError(f"Resumed segment {seg_idx} provenance verification failed: {all_failures}")

    return {
        "segment": seg_idx,
        "run": seg_header.get("run"),
        "is_final_segment": is_final_segment,
        "has_inner_terminal_receipts": True,
        "inner_cold_load_s": cold_load_s,
        "inner_cold_load_status": "measured_from_worker_json",
        "inner_postflight_verified": bool(base_prov["checks"].get("postflight_18_objects_unchanged")),
        "inner_postflight_status": "verified_18_objects_unchanged"
        if base_prov["checks"].get("postflight_18_objects_unchanged")
        else "failed_or_missing",
        "base_weight_provenance": base_prov,
        "resource_receipts": res_audit,
        "call_starts": starts_audit,
        "extra_checks": extra_checks,
        "failure_reasons": all_failures,
        "verified": verified,
    }


def _row_pair_bitwise_compare(
    row_a: dict[str, Any],
    row_b: dict[str, Any],
    codes_a: dict[str, str],
    codes_b: dict[str, str],
    seg_a: int,
    seg_b: int,
) -> dict[str, Any]:
    """Compare two native wp49-raw/2 rows on the same page without exposing raw text literals."""
    sha_a = (
        row_a["raw_text_sha256"]
        if row_a.get("raw_text_sha256") is not None
        else (_sha256_bytes(row_a["raw_text"].encode("utf-8")) if isinstance(row_a.get("raw_text"), str) else None)
    )
    sha_b = (
        row_b["raw_text_sha256"]
        if row_b.get("raw_text_sha256") is not None
        else (_sha256_bytes(row_b["raw_text"].encode("utf-8")) if isinstance(row_b.get("raw_text"), str) else None)
    )
    tok_a = row_a.get("token_ids")
    tok_b = row_b.get("token_ids")
    tsha_a = (
        row_a["token_ids_sha256"]
        if row_a.get("token_ids_sha256") is not None
        else (_sha256_bytes(json.dumps(tok_a, separators=(",", ":")).encode("utf-8")) if isinstance(tok_a, list) else None)
    )
    tsha_b = (
        row_b["token_ids_sha256"]
        if row_b.get("token_ids_sha256") is not None
        else (_sha256_bytes(json.dumps(tok_b, separators=(",", ":")).encode("utf-8")) if isinstance(tok_b, list) else None)
    )
    return {
        "segments": [seg_a, seg_b],
        "crosses_process_boundary": seg_a != seg_b,
        "raw_text_sha256_equal": (sha_a is not None and sha_a == sha_b),
        "raw_text_both_null": (sha_a is None and sha_b is None),
        "token_ids_sha256_equal": (tsha_a is not None and tsha_a == tsha_b),
        "status_equal": row_a.get("status") == row_b.get("status"),
        "finish_reason_equal": row_a.get("finish_reason") == row_b.get("finish_reason"),
        "field_outcomes_equal": codes_a == codes_b,
        "codes_a": codes_a,
        "codes_b": codes_b,
    }


def _compute_normative_field_codes(
    truth_doc: dict[str, Any],
    raw2_rows: list[dict[str, Any]],
) -> dict[tuple[str, str, str], dict[str, str]]:
    """Compute exact per-(page_id, checkpoint, arm) normative outcome codes via immutable v1.1 + v1.0."""
    out: dict[tuple[str, str, str], dict[str, str]] = {}
    tpages = truth_doc["pages"]
    for idx, raw_rec in enumerate(raw2_rows, start=1):
        pid = raw_rec.get("page_id")
        if pid not in tpages:
            continue
        bridged, _ = r4_wrap.normalize_raw_record_for_v1_1(raw_rec, idx)
        rec, errs = v1_1.adapt_or_validate_record(bridged, idx, cold_load_s=None)
        if errs:
            raise ValueError(f"Normative v1.1 adaptation failed for {pid}: {errs}")
        extracted = None
        if (
            rec["status"] == "ok"
            and rec["finish_reason"] == "stop"
            and isinstance(rec.get("raw_text"), str)
            and rec["raw_text"].strip()
        ):
            extracted = v1_1.extract_fields_v1_1(rec["raw_text"])
        codes: dict[str, str] = {}
        for fld in v1_0.TARGET_FIELDS:
            tval = tpages[pid]["fields"][fld]
            if isinstance(tval, dict):
                tval = tval.get("value", tval.get("literal"))
            res = v1_0.classify_field_outcome(rec, extracted[fld] if extracted else None, tval)
            codes[fld] = str(res["outcome"])
        out[(pid, raw_rec["checkpoint"], raw_rec["arm"])] = codes
    return out


def build_process_stratified_analysis(
    truth_doc: dict[str, Any],
    projected_rows: list[dict[str, Any]],
    cell_to_segment: dict[tuple[str, str, str], int],
    pooled_base: dict[str, Any],
    *,
    frozen_ckpt: str,
    fitted_ckpt: str,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Derive exact per-pair process-boundary classifications, contrast boundary counts, and stratified normative scores."""
    row_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in projected_rows}
    codes_by_key = _compute_normative_field_codes(truth_doc, projected_rows)
    page_ids = sorted(truth_doc["pages"].keys())
    checkpoints = [frozen_ckpt, fitted_ckpt]

    pair_records: list[dict[str, Any]] = []
    cross_stock_depth_pages: set[str] = set()
    same_process_pages: set[str] = set()
    multi_boundary_pages: set[str] = set()

    for pid in page_ids:
        page_strata: set[str] = set()
        for ck in checkpoints:
            s_seg = cell_to_segment.get((pid, ck, "stock"))
            d_seg = cell_to_segment.get((pid, ck, "duplicate"))
            r_seg = cell_to_segment.get((pid, ck, "repeat"))
            present_segs = [x for x in (s_seg, d_seg, r_seg) if x is not None]
            if len(set(present_segs)) <= 1:
                stratum = "same_process_all_arms"
            elif d_seg is not None and r_seg is not None and d_seg != r_seg:
                stratum = "multi_boundary_cross_process"
            else:
                stratum = "cross_process_stock_vs_depth"
            page_strata.add(stratum)

            rec_entry: dict[str, Any] = {
                "page_id": pid,
                "checkpoint": ck,
                "stock_segment": s_seg,
                "duplicate_segment": d_seg,
                "repeat_segment": r_seg,
                "stratum": stratum,
                "stock_vs_duplicate": None,
                "duplicate_vs_repeat": None,
                "stock_vs_repeat": None,
            }
            if (pid, ck, "stock") in row_by_key and (pid, ck, "duplicate") in row_by_key:
                ra, rb = row_by_key[(pid, ck, "stock")], row_by_key[(pid, ck, "duplicate")]
                cmp = _row_pair_bitwise_compare(
                    ra, rb, codes_by_key.get((pid, ck, "stock"), {}), codes_by_key.get((pid, ck, "duplicate"), {}), s_seg, d_seg
                )
                d_info = rb.get("depth") if isinstance(rb.get("depth"), dict) else {}
                cmp["duplicate_n_selected"] = d_info.get("n_selected")
                cmp["duplicate_rollbacks"] = d_info.get("rollbacks")
                rec_entry["stock_vs_duplicate"] = cmp
            if (pid, ck, "duplicate") in row_by_key and (pid, ck, "repeat") in row_by_key:
                ra, rb = row_by_key[(pid, ck, "duplicate")], row_by_key[(pid, ck, "repeat")]
                cmp = _row_pair_bitwise_compare(
                    ra, rb, codes_by_key.get((pid, ck, "duplicate"), {}), codes_by_key.get((pid, ck, "repeat"), {}), d_seg, r_seg
                )
                r_info = rb.get("depth") if isinstance(rb.get("depth"), dict) else {}
                cmp["repeat_n_selected"] = r_info.get("n_selected")
                cmp["repeat_rollbacks"] = r_info.get("rollbacks")
                rec_entry["duplicate_vs_repeat"] = cmp
            if (pid, ck, "stock") in row_by_key and (pid, ck, "repeat") in row_by_key:
                ra, rb = row_by_key[(pid, ck, "stock")], row_by_key[(pid, ck, "repeat")]
                rec_entry["stock_vs_repeat"] = _row_pair_bitwise_compare(
                    ra, rb, codes_by_key.get((pid, ck, "stock"), {}), codes_by_key.get((pid, ck, "repeat"), {}), s_seg, r_seg
                )
            pair_records.append(rec_entry)

        if "multi_boundary_cross_process" in page_strata:
            multi_boundary_pages.add(pid)
        elif "cross_process_stock_vs_depth" in page_strata:
            cross_stock_depth_pages.add(pid)
        else:
            same_process_pages.add(pid)

    # Exact contrast-level process-boundary counts across all 6 pages
    contrast_arm_pairs = {
        "Delta_train_stock": ((frozen_ckpt, "stock"), (fitted_ckpt, "stock")),
        "Delta_parity_frozen": ((frozen_ckpt, "stock"), (frozen_ckpt, "duplicate")),
        "Delta_parity_fitted": ((fitted_ckpt, "stock"), (fitted_ckpt, "duplicate")),
        "Delta_rep_frozen": ((frozen_ckpt, "duplicate"), (frozen_ckpt, "repeat")),
        "Delta_rep_fitted": ((fitted_ckpt, "duplicate"), (fitted_ckpt, "repeat")),
        "Delta_stock_to_rep_frozen": ((frozen_ckpt, "stock"), (frozen_ckpt, "repeat")),
        "Delta_stock_to_rep_fitted": ((fitted_ckpt, "stock"), (fitted_ckpt, "repeat")),
    }
    contrast_boundary_summary: dict[str, Any] = {}
    for cname, ((ck_a, arm_a), (ck_b, arm_b)) in contrast_arm_pairs.items():
        same_ct = 0
        cross_ct = 0
        seg_pairs: dict[str, int] = {}
        for pid in page_ids:
            sa = cell_to_segment.get((pid, ck_a, arm_a))
            sb = cell_to_segment.get((pid, ck_b, arm_b))
            if sa is None or sb is None:
                continue
            if sa == sb:
                same_ct += 1
            else:
                cross_ct += 1
            key = f"seg{sa}_vs_seg{sb}"
            seg_pairs[key] = seg_pairs.get(key, 0) + 1
        contrast_boundary_summary[cname] = {
            "same_process_pages": same_ct,
            "cross_process_pages": cross_ct,
            "segment_pair_counts": seg_pairs,
        }

    # Normative stratified scores delegated directly to immutable scorer_v1_1 via r4 normalization
    bridged_all = [r4_wrap.normalize_raw_record_for_v1_1(r, idx)[0] for idx, r in enumerate(projected_rows, start=1)]

    def _score_page_subset(subset_ids: list[str]) -> dict[str, Any] | None:
        if not subset_ids:
            return None
        sub_truth = {"pages": {pid: truth_doc["pages"][pid] for pid in subset_ids}}
        sub_rows = [r for r in bridged_all if r.get("page_id") in sub_truth["pages"]]
        return v1_1.score_predictions_v1_1(
            sub_truth,
            sub_rows,
            phase_filter="heldout",
            frozen_ckpt=frozen_ckpt,
            fitted_ckpt=fitted_ckpt,
            cold_load_s=None,
            alpha=alpha,
        )

    cross_ids = sorted(cross_stock_depth_pages)
    same_ids = sorted(same_process_pages)
    multi_ids = sorted(multi_boundary_pages)

    strata: dict[str, Any] = {
        "cross_process_stock_vs_depth": {
            "page_ids": cross_ids,
            "page_checkpoint_pairs_count": sum(1 for r in pair_records if r["stratum"] == "cross_process_stock_vs_depth"),
            "normative_v1_1_score": _score_page_subset(cross_ids),
        },
        "same_process_all_arms": {
            "page_ids": same_ids,
            "page_checkpoint_pairs_count": sum(1 for r in pair_records if r["stratum"] == "same_process_all_arms"),
            "normative_v1_1_score": _score_page_subset(same_ids),
        },
    }
    if multi_ids:
        strata["multi_boundary_cross_process"] = {
            "page_ids": multi_ids,
            "page_checkpoint_pairs_count": sum(1 for r in pair_records if r["stratum"] == "multi_boundary_cross_process"),
            "normative_v1_1_score": _score_page_subset(multi_ids),
        }

    return {
        "page_checkpoint_pairs": pair_records,
        "cross_process_stock_vs_depth_pairs": sorted(
            f"{r['page_id']}|{r['checkpoint']}" for r in pair_records if r["stratum"] == "cross_process_stock_vs_depth"
        ),
        "same_process_all_arms_pairs": sorted(
            f"{r['page_id']}|{r['checkpoint']}" for r in pair_records if r["stratum"] == "same_process_all_arms"
        ),
        "contrast_process_boundaries": contrast_boundary_summary,
        "strata": strata,
    }


def evaluate_independent_recheck(
    truth_doc: dict[str, Any],
    primary_projected_rows: list[dict[str, Any]],
    primary_cell_to_segment: dict[tuple[str, str, str], int],
    primary_codes_by_key: dict[tuple[str, str, str], dict[str, str]],
    first_page_id: str,
    recheck_bytes: bytes,
    *,
    expected_page_sha256s: dict[str, str] | None = None,
    recheck_freeze_doc: dict[str, Any] | None = None,
    recheck_worker_json: Path | None = None,
    recheck_supervisor_json: Path | None = None,
    stock_qual_json: Path | None = None,
    fingerprints_json: Path | None = None,
    frozen_ckpt: str,
    fitted_ckpt: str,
    expected_fitted_sha256: str | None = None,
    dev_depth_receipt: Path | None = None,
    dev_fitted_depth_receipt: Path | None = None,
    require_provenance: bool = True,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Strictly isolated 1st-page independent hardware recheck evaluation (label='RC', excluded from primary)."""
    rc_sha = _sha256_bytes(recheck_bytes)
    framed = _strict_frame(recheck_bytes, "recheck_stream")
    if not framed:
        raise ValueError("recheck_stream: empty")
    if recheck_freeze_doc is not None:
        if recheck_freeze_doc.get("stream_sha256") != rc_sha:
            raise ValueError(f"recheck stream SHA-256 mismatch: {rc_sha} != {recheck_freeze_doc.get('stream_sha256')}")
        if isinstance(recheck_freeze_doc.get("lines"), int) and recheck_freeze_doc["lines"] != len(framed):
            raise ValueError(f"recheck line count mismatch: {len(framed)} != {recheck_freeze_doc['lines']}")

    rc_records: list[dict[str, Any]] = []
    rc_measured_rows: list[dict[str, Any]] = []
    for line_no, (_, obj) in enumerate(framed, start=1):
        if obj.get("schema") != SCHEMA_RAW2 or obj.get("phase") != "recheck":
            raise ValueError(f"recheck line {line_no}: expected schema='wp49-raw/2' and phase='recheck'")
        _verify_raw2_row_digests(obj, f"recheck line {line_no}")
        if obj.get("label") == "warmup" and obj.get("warm") is False:
            if obj.get("page_id") != WARM_PAGE:
                raise ValueError(f"recheck line {line_no}: warmup must use {WARM_PAGE}")
            rc_records.append(obj)
            continue
        if obj.get("label") != "RC" or obj.get("warm") is not True:
            raise ValueError(f"recheck line {line_no}: expected label='RC' and warm=True")
        if obj.get("page_id") != first_page_id:
            raise ValueError(
                f"recheck line {line_no}: page_id {obj.get('page_id')!r} != first committed primary page {first_page_id!r}"
            )
        if expected_page_sha256s is not None and obj.get("image_sha256") is not None:
            want_img = expected_page_sha256s.get(first_page_id)
            if want_img is None or obj["image_sha256"] != want_img:
                raise ValueError(
                    f"recheck line {line_no}: image_sha256 mismatch for {first_page_id}: {obj.get('image_sha256')} != {want_img}"
                )
        rc_records.append(obj)
        rc_measured_rows.append(obj)

    if not rc_measured_rows:
        raise ValueError("recheck_stream: no label='RC' measured rows found")

    arms_present = sorted({(r["checkpoint"], r["arm"]) for r in rc_measured_rows})
    scope = "all" if any(arm in ("duplicate", "repeat") for _, arm in arms_present) else "stock"

    # Score strictly on the 1-page truth subset via frozen r4 wrapper
    sub_truth = {"pages": {first_page_id: truth_doc["pages"][first_page_id]}}
    rc_scored = r4_wrap.score_frozen_path_r4(
        sub_truth,
        rc_records,
        phase_filter="recheck",
        label_filter="RC",
        frozen_ckpt=frozen_ckpt,
        fitted_ckpt=fitted_ckpt,
        expected_fitted_sha256=expected_fitted_sha256,
        worker_json=recheck_worker_json,
        supervisor_json=recheck_supervisor_json,
        stock_qual_json=stock_qual_json,
        fingerprints_json=fingerprints_json,
        require_base_provenance=require_provenance,
        dev_depth_receipt=dev_depth_receipt,
        dev_fitted_depth_receipt=dev_fitted_depth_receipt,
        alpha=alpha,
    )

    rc_codes = _compute_normative_field_codes(sub_truth, rc_measured_rows)
    prim_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in primary_projected_rows}
    rc_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in rc_measured_rows}

    vs_primary: dict[str, Any] = {}
    within_recheck_parity: dict[str, Any] = {}
    for ck, arm in arms_present:
        key = (first_page_id, ck, arm)
        if key in prim_by_key:
            p_seg = primary_cell_to_segment[key]
            vs_primary[f"{ck}::{arm}"] = _row_pair_bitwise_compare(
                prim_by_key[key],
                rc_by_key[key],
                primary_codes_by_key.get(key, {}),
                rc_codes.get(key, {}),
                p_seg,
                -1,  # -1 denotes separate recheck process
            )
            vs_primary[f"{ck}::{arm}"]["segments"] = [f"primary_seg{p_seg}", "recheck_process"]

    for ck in (frozen_ckpt, fitted_ckpt):
        sk = (first_page_id, ck, "stock")
        dk = (first_page_id, ck, "duplicate")
        if sk in rc_by_key and dk in rc_by_key:
            cmp = _row_pair_bitwise_compare(
                rc_by_key[sk], rc_by_key[dk], rc_codes.get(sk, {}), rc_codes.get(dk, {}), -1, -1
            )
            cmp["segments"] = ["recheck_process", "recheck_process"]
            cmp["crosses_process_boundary"] = False
            within_recheck_parity[ck] = cmp

    return {
        "counts_in_primary_estimate": False,
        "page_id": first_page_id,
        "scope": scope,
        "recheck_stream_sha256": rc_sha,
        "recheck_freeze_verified": recheck_freeze_doc is not None,
        "arms_present": [f"{ck}::{arm}" for ck, arm in arms_present],
        "primary_vs_recheck_same_page": vs_primary,
        "within_recheck_same_process_stock_vs_duplicate": within_recheck_parity,
        "recheck_r4_score": rc_scored,
        "epistemic_scope": (
            "Independent hardware recheck (label='RC') never counts in the primary estimate and verifies ONLY "
            "what it reproduces on the single rechecked first page; it does not prove bitwise counterfactual "
            "equivalence for un-rechecked pages."
        ),
    }


def score_multisegment_primary(
    truth_doc: dict[str, Any],
    assembly_bytes: bytes,
    schedule: list[list[str]],
    *,
    freeze_doc: dict[str, Any] | None = None,
    expected_page_sha256s: dict[str, str] | None = None,
    transport_script: Path | None = None,
    expected_transport_sha256: str | None = EXPECTED_TRANSPORT_SHA256,
    frozen_ckpt: str = "theta0-stock",
    fitted_ckpt: str = "fitted",
    expected_fitted_sha256: str | None = None,
    seg0_worker_identity_json: Path | None = None,
    seg0_pre_continuation_checks_json: Path | None = None,
    seg0_outer_receipt_json: Path | None = None,
    seg0_interrupted_origin_json: Path | None = None,
    resumed_segment_specs: list[dict[str, Path | None]] | None = None,
    stock_qual_json: Path | None = None,
    fingerprints_json: Path | None = None,
    dev_depth_receipt: Path | None = None,
    dev_fitted_depth_receipt: Path | None = None,
    require_provenance: bool = True,
    recheck_bytes: bytes | None = None,
    recheck_freeze_doc: dict[str, Any] | None = None,
    recheck_worker_json: Path | None = None,
    recheck_supervisor_json: Path | None = None,
    allow_single_segment: bool = False,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Full pre-frozen multi-segment primary audit + normative scoring (+ optional isolated 1st-page recheck)."""
    parsed = parse_and_audit_assembly(
        assembly_bytes,
        schedule,
        freeze_doc=freeze_doc,
        expected_page_sha256s=expected_page_sha256s,
        allow_single_segment=allow_single_segment,
    )

    transport_reconcil: dict[str, Any] | None = None
    if transport_script is not None:
        transport_reconcil = reconcile_with_coordinator_transport(
            assembly_bytes,
            schedule,
            parsed,
            transport_script,
            expected_transport_sha256=expected_transport_sha256,
        )

    # Per-segment provenance (Segment 0 external/identity vs Resumed segment(s) terminal 18-object provenance)
    seg0_prov = audit_segment0_provenance(
        parsed["segments"][0],
        worker_identity_json=seg0_worker_identity_json,
        pre_continuation_checks_json=seg0_pre_continuation_checks_json,
        outer_receipt_json=seg0_outer_receipt_json,
        interrupted_origin_json=seg0_interrupted_origin_json,
        require_provenance=require_provenance,
    )

    resumed_segs = parsed["segments"][1:]
    specs = resumed_segment_specs or []
    if resumed_segs and specs and len(specs) != len(resumed_segs):
        raise ValueError(
            f"resumed_segment_specs count ({len(specs)}) must equal resumed segment count ({len(resumed_segs)})"
        )
    if not specs and resumed_segs:
        specs = [{"worker_json": None, "supervisor_json": None, "call_starts_jsonl": None} for _ in resumed_segs]

    resumed_provs: list[dict[str, Any]] = []
    for idx, (sh, sp) in enumerate(zip(resumed_segs, specs)):
        is_final = idx == len(resumed_segs) - 1
        resumed_provs.append(
            audit_resumed_segment_provenance(
                sh,
                is_final_segment=is_final,
                worker_json=sp.get("worker_json"),
                supervisor_json=sp.get("supervisor_json"),
                call_starts_jsonl=sp.get("call_starts_jsonl"),
                stock_qual_json=stock_qual_json,
                fingerprints_json=fingerprints_json,
                require_provenance=require_provenance,
            )
        )

    # Normative pooled scoring delegated 100% to immutable r4 wrapper -> scorer_v1_1 -> scorer.py
    # Note: worker_json=None & supervisor_json=None here intentionally prevents Segment 1's cold_load_s
    # from being falsely stamped onto Segment 0 rows; per-segment provenance was verified fail-closed above!
    pooled_r4 = r4_wrap.score_frozen_path_r4(
        truth_doc,
        parsed["projected_rows"],
        phase_filter="heldout",
        label_filter="H",
        frozen_ckpt=frozen_ckpt,
        fitted_ckpt=fitted_ckpt,
        expected_fitted_sha256=expected_fitted_sha256,
        worker_json=None,
        supervisor_json=None,
        stock_qual_json=stock_qual_json,
        fingerprints_json=fingerprints_json,
        require_base_provenance=False,
        dev_depth_receipt=dev_depth_receipt,
        dev_fitted_depth_receipt=dev_fitted_depth_receipt,
        alpha=alpha,
    )

    resolved_frozen = pooled_r4["score"]["frozen_checkpoint_name"]
    resolved_fitted = pooled_r4["score"]["fitted_checkpoint_name"]
    stratified = build_process_stratified_analysis(
        truth_doc,
        parsed["projected_rows"],
        parsed["cell_to_segment"],
        pooled_r4["score"],
        frozen_ckpt=resolved_frozen,
        fitted_ckpt=resolved_fitted,
        alpha=alpha,
    )

    # Per-segment resource timeline preserving Segment 0 unknowns vs resumed segment measurements
    segment_timings: list[dict[str, Any]] = []
    all_seg_provs = [seg0_prov, *resumed_provs]
    for sh, sp in zip(parsed["segments"], all_seg_provs):
        res_rec = sp.get("resource_receipts") or {}
        sup_rec = res_rec.get("supervisor") or {}
        wrk_rec = res_rec.get("worker") or {}
        segment_timings.append(
            {
                "segment": sh["segment"],
                "run": sh["run"],
                "phase": sh["phase"],
                "cells": sh["cells"],
                "rows": sh["rows"],
                "warmup_rows": sh["warmup_rows"],
                "warmup_wall_s": sh["warmup_wall_s"],
                "h_wall_s_sum": sh["h_wall_s_sum"],
                "has_inner_terminal_receipts": sp["has_inner_terminal_receipts"],
                "outer_elapsed_s": sp.get("outer_elapsed_s") if sh["segment"] == 0 else None,
                "inner_elapsed_s": sup_rec.get("elapsed_s") if sp["has_inner_terminal_receipts"] else None,
                "inner_active_s": wrk_rec.get("active_s") if sp["has_inner_terminal_receipts"] else None,
                "cold_load_s": sp["inner_cold_load_s"],
                "cold_load_status": sp["inner_cold_load_status"],
                "postflight_verified": sp["inner_postflight_verified"],
                "postflight_status": sp["inner_postflight_status"],
                "charge": sh["charge"],
                "fallback_charge": sh["fallback_charge"],
            }
        )

    recheck_out: dict[str, Any] | None = None
    if recheck_bytes is not None:
        primary_codes = _compute_normative_field_codes(truth_doc, parsed["projected_rows"])
        recheck_out = evaluate_independent_recheck(
            truth_doc,
            parsed["projected_rows"],
            parsed["cell_to_segment"],
            primary_codes,
            schedule[0][0],
            recheck_bytes,
            expected_page_sha256s=expected_page_sha256s,
            recheck_freeze_doc=recheck_freeze_doc,
            recheck_worker_json=recheck_worker_json,
            recheck_supervisor_json=recheck_supervisor_json,
            stock_qual_json=stock_qual_json,
            fingerprints_json=fingerprints_json,
            frozen_ckpt=resolved_frozen,
            fitted_ckpt=resolved_fitted,
            expected_fitted_sha256=expected_fitted_sha256,
            dev_depth_receipt=dev_depth_receipt,
            dev_fitted_depth_receipt=dev_fitted_depth_receipt,
            require_provenance=require_provenance,
            alpha=alpha,
        )

    all_prov_verified = seg0_prov["verified"] and all(p["verified"] for p in resumed_provs)

    return {
        "schema": MULTISEG_SCHEMA,
        "normative_engine": {
            "v1_0_file": "scorer.py",
            "v1_0_sha256": v1_0.sha256_file(HERE / "scorer.py"),
            "v1_1_file": "scorer_v1_1.py",
            "v1_1_sha256": v1_0.sha256_file(HERE / "scorer_v1_1.py"),
            "prior_wrapper_file": "score_heldout_path.py",
            "prior_wrapper_sha256": v1_0.sha256_file(HERE / "score_heldout_path.py"),
            "r4_wrapper_file": "score_heldout_path_r4.py",
            "r4_wrapper_sha256": v1_0.sha256_file(HERE / "score_heldout_path_r4.py"),
            "multiseg_wrapper_file": Path(__file__).name,
            "multiseg_wrapper_sha256": v1_0.sha256_file(Path(__file__).resolve()),
        },
        "assembly_audit": {
            "assembly_sha256": parsed["assembly_sha256"],
            "assembly_bytes": parsed["assembly_bytes"],
            "assembly_lines": parsed["assembly_lines"],
            "freeze_verified": parsed["freeze_verified"],
            "segment_count": parsed["segment_count"],
            "event_count": parsed["event_count"],
            "warmup_count": parsed["warmup_count"],
            "primary_h_rows_count": parsed["primary_h_rows_count"],
            "phase_alias_only_count": parsed["phase_alias_only_count"],
            "projected_stream_sha256": parsed["projected_stream_sha256"],
            "excluded_warmups": parsed["excluded_warmups"],
            "charge_events": parsed["charge_events"],
            "empirical_input_unmodified": True,
        },
        "coordinator_transport_reconciliation": transport_reconcil,
        "multisegment_provenance": {
            "all_segments_verified": all_prov_verified,
            "single_process_r4_base_provenance_omitted_intentionally": (
                "primary_pooled_r4 omits worker_json/supervisor_json so Segment 1 cold_load_s is never backfilled "
                "onto Segment 0; authoritative per-segment provenance is enforced fail-closed here."
            ),
            "segment_0_external_and_identity": seg0_prov,
            "resumed_segments": resumed_provs,
            "sidecar_adapter_provenance": {
                "observed_sidecar_adapter_sha256_by_checkpoint": pooled_r4["checkpoint_provenance"][
                    "observed_sidecar_adapter_sha256_by_checkpoint"
                ],
                "expected_fitted_sidecar_sha256": expected_fitted_sha256,
                "sidecar_sha_verified": pooled_r4["checkpoint_provenance"]["sidecar_sha_verified"],
            },
        },
        "multisegment_resources": {
            "cold_load_backfill_policy": "prohibited_missing_segment0_cold_load_preserved_as_null",
            "excluded_warmup_wall_s_total": round(
                sum(w["wall_s"] for w in parsed["excluded_warmups"] if isinstance(w.get("wall_s"), (int, float))), 6
            ),
            "segments": segment_timings,
        },
        "primary_pooled_r4": pooled_r4,
        "process_boundary_stratification": stratified,
        "independent_recheck": recheck_out,
        "scientific_limitations": [
            "Segment 0 (predict-01) was externally terminated; its inner worker.json, supervisor.json, per-process postflight, and cold_load_s are unknown and preserved as null.",
            "External post-stop 18-object hashes verify unchanged Q0 files on disk after Segment 0 stopped; they do not recreate missing per-process terminal telemetry.",
            "Resumed segment(s) execute in separate fresh process(es) with separate cold loads and excluded T2-p0 warm-ups.",
            "For pages whose stock arm ran in Segment 0 and whose duplicate/repeat arms ran in Segment 1 (6 page|checkpoint pairs across pages 1-3 in a 2-segment run), stock-vs-depth parity is cross-process; open cold-smoke mismatch (239/242) precludes claiming bitwise counterfactual equivalence across all pages.",
            "Independent hardware recheck (label='RC') is excluded from the primary estimate and verifies only what it reproduces on the single rechecked first page.",
        ],
    }


def _parse_resumed_segment_arg(items: list[str] | None, resume_worker: str | None, resume_supervisor: str | None, resume_call_starts: str | None) -> list[dict[str, Path | None]]:
    """Parse repeatable --resume-segment worker=...;supervisor=...[;call_starts=...] specs or single-resume convenience flags."""
    if items:
        specs: list[dict[str, Path | None]] = []
        for raw in items:
            entry: dict[str, Path | None] = {"worker_json": None, "supervisor_json": None, "call_starts_jsonl": None}
            if raw.strip().lower() == "absent":
                specs.append(entry)
                continue
            for part in raw.split(";"):
                if not part.strip():
                    continue
                if "=" not in part:
                    raise ValueError(f"Malformed --resume-segment token (expected key=path): {part!r}")
                k, v = part.split("=", 1)
                k = k.strip().lower()
                p = None if v.strip().lower() in ("", "none", "absent") else Path(v.strip())
                if k in ("worker", "worker_json"):
                    entry["worker_json"] = p
                elif k in ("supervisor", "supervisor_json"):
                    entry["supervisor_json"] = p
                elif k in ("call_starts", "call_starts_jsonl"):
                    entry["call_starts_jsonl"] = p
                else:
                    raise ValueError(f"Unknown --resume-segment key {k!r}")
            specs.append(entry)
        return specs
    if resume_worker or resume_supervisor or resume_call_starts:
        return [
            {
                "worker_json": Path(resume_worker) if resume_worker else None,
                "supervisor_json": Path(resume_supervisor) if resume_supervisor else None,
                "call_starts_jsonl": Path(resume_call_starts) if resume_call_starts else None,
            }
        ]
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0049 frozen additive multi-segment primary audit and scoring wrapper (NB-1).")
    ap.add_argument("--assembly", required=True, help="Authoritative assembled multi-segment RESTORED.jsonl (read-only).")
    ap.add_argument("--schedule", required=True, help="primary-schedule.json (primary_order) or predict-01/plan.json (schedule).")
    ap.add_argument("--freeze", required=True, help="Coordinator complete combined freeze receipt (stream_sha256, lines).")
    ap.add_argument("--out", required=True, help="Output scored JSON path (exclusive or overwrite? writes via atomic/explicit create).")
    ap.add_argument("--truth", default=None, help="Held-out truth JSON file.")
    ap.add_argument("--truth-dir", default=None, help="Held-out truth directory.")
    ap.add_argument("--commitments", default=None, help="Optional commitments/fixtures.json for image/truth verification.")
    ap.add_argument("--input-dir", default=None, help="Optional blind input directory (required with --commitments).")
    ap.add_argument("--transport-script", default=None, help="Optional coordinator primary_score_input.py to reconcile field-by-field.")
    ap.add_argument("--frozen-ckpt", default="theta0-stock")
    ap.add_argument("--fitted-ckpt", default="fitted")
    ap.add_argument("--expected-fitted-sha256", required=True)
    ap.add_argument("--seg0-worker-identity", default=None, help="Segment 0 interrupt-worker-identity.json.")
    ap.add_argument("--seg0-pre-continuation-checks", default=None, help="Segment 0 pre-continuation-checks.json (18 objects).")
    ap.add_argument("--seg0-outer-receipt", default=None, help="Optional Segment 0 interrupt-receipt.json.")
    ap.add_argument("--seg0-interrupted-origin", default=None, help="Optional Segment 0 interrupted-origin.json (73433c71).")
    ap.add_argument("--resume-worker-json", default=None, help="Resumed segment 1 worker.json (single-resume shorthand).")
    ap.add_argument("--resume-supervisor-json", default=None, help="Resumed segment 1 supervisor.json (single-resume shorthand).")
    ap.add_argument("--resume-call-starts", default=None, help="Optional resumed segment 1 call-starts.jsonl.")
    ap.add_argument(
        "--resume-segment",
        action="append",
        default=None,
        help="Repeatable per-resumed-segment receipts for multi-resume: 'worker=<p>;supervisor=<p>[;call_starts=<p>]' or 'absent'.",
    )
    ap.add_argument("--stock-qual-json", default=None)
    ap.add_argument("--fingerprints-json", default=None)
    ap.add_argument("--dev-depth-receipt", default=None)
    ap.add_argument("--dev-fitted-depth-receipt", default=None)
    ap.add_argument("--recheck-predictions", default=None, help="Optional 1st-page independent hardware recheck raw.jsonl (label=RC).")
    ap.add_argument("--recheck-freeze", default=None, help="Optional freeze receipt for recheck raw.jsonl.")
    ap.add_argument("--recheck-worker-json", default=None)
    ap.add_argument("--recheck-supervisor-json", default=None)
    ap.add_argument("--allow-unverified-provenance", action="store_true", help="Synthetic CPU unit tests only.")
    ap.add_argument("--overwrite", action="store_true", help="Allow overwriting an existing --out file (default: exclusive create).")
    args = ap.parse_args(argv)

    expected_page_shas: dict[str, str] | None = None
    if args.commitments:
        if not args.input_dir:
            raise SystemExit("--input-dir is required with --commitments")
        rc = v1_0.verify_commitments_cli(
            argparse.Namespace(commitments=args.commitments, input_dir=args.input_dir, truth=args.truth)
        )
        if rc != 0:
            return rc
        cm = _read_json(Path(args.commitments))
        c_pages = (cm.get("commitments") or {}).get("pages") if isinstance(cm.get("commitments"), dict) else None
        if isinstance(c_pages, list):
            expected_page_shas = {
                p["id"]: p["image_sha256"] for p in c_pages if "id" in p and "image_sha256" in p
            }
        elif isinstance(cm.get("pages"), list):
            expected_page_shas = {
                p["id"]: p.get("image_sha256") or p.get("sha256")
                for p in cm["pages"]
                if "id" in p and (p.get("image_sha256") or p.get("sha256"))
            }
        elif isinstance(cm.get("heldout_pages"), list):
            expected_page_shas = {
                p["page_id"]: p["image_sha256"]
                for p in cm["heldout_pages"]
                if "page_id" in p and "image_sha256" in p
            }

    truth_doc = prev_wrap.load_truth(Path(args.truth) if args.truth else None, Path(args.truth_dir) if args.truth_dir else None)
    if expected_page_shas is None:
        imgs = {pid: p["image_sha256"] for pid, p in truth_doc["pages"].items() if isinstance(p.get("image_sha256"), str)}
        if imgs:
            expected_page_shas = imgs

    schedule = load_schedule(Path(args.schedule))
    assembly_bytes = Path(args.assembly).read_bytes()
    freeze_doc = _read_json(Path(args.freeze))
    resumed_specs = _parse_resumed_segment_arg(
        args.resume_segment, args.resume_worker_json, args.resume_supervisor_json, args.resume_call_starts
    )

    out_doc = score_multisegment_primary(
        truth_doc,
        assembly_bytes,
        schedule,
        freeze_doc=freeze_doc,
        expected_page_sha256s=expected_page_shas,
        transport_script=Path(args.transport_script) if args.transport_script else None,
        frozen_ckpt=args.frozen_ckpt,
        fitted_ckpt=args.fitted_ckpt,
        expected_fitted_sha256=args.expected_fitted_sha256,
        seg0_worker_identity_json=Path(args.seg0_worker_identity) if args.seg0_worker_identity else None,
        seg0_pre_continuation_checks_json=Path(args.seg0_pre_continuation_checks) if args.seg0_pre_continuation_checks else None,
        seg0_outer_receipt_json=Path(args.seg0_outer_receipt) if args.seg0_outer_receipt else None,
        seg0_interrupted_origin_json=Path(args.seg0_interrupted_origin) if args.seg0_interrupted_origin else None,
        resumed_segment_specs=resumed_specs,
        stock_qual_json=Path(args.stock_qual_json) if args.stock_qual_json else None,
        fingerprints_json=Path(args.fingerprints_json) if args.fingerprints_json else None,
        dev_depth_receipt=Path(args.dev_depth_receipt) if args.dev_depth_receipt else None,
        dev_fitted_depth_receipt=Path(args.dev_fitted_depth_receipt) if args.dev_fitted_depth_receipt else None,
        require_provenance=not args.allow_unverified_provenance,
        recheck_bytes=Path(args.recheck_predictions).read_bytes() if args.recheck_predictions else None,
        recheck_freeze_doc=_read_json(Path(args.recheck_freeze)) if args.recheck_freeze else None,
        recheck_worker_json=Path(args.recheck_worker_json) if args.recheck_worker_json else None,
        recheck_supervisor_json=Path(args.recheck_supervisor_json) if args.recheck_supervisor_json else None,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if args.overwrite else "x"
    with out_path.open(mode, encoding="utf-8") as fh:
        fh.write(json.dumps(out_doc, indent=2, sort_keys=False) + "\n")
    print(
        json.dumps(
            {
                "status": "SCORED_MULTISEG",
                "schema": MULTISEG_SCHEMA,
                "out": str(out_path),
                "out_sha256": v1_0.sha256_file(out_path),
                "assembly_sha256": out_doc["assembly_audit"]["assembly_sha256"],
                "segments": out_doc["assembly_audit"]["segment_count"],
                "primary_h_rows": out_doc["assembly_audit"]["primary_h_rows_count"],
                "excluded_warmups": out_doc["assembly_audit"]["warmup_count"],
                "charge_events": out_doc["assembly_audit"]["event_count"],
                "all_segments_provenance_verified": out_doc["multisegment_provenance"]["all_segments_verified"],
                "transport_reconciled": bool(
                    out_doc["coordinator_transport_reconciliation"]
                    and out_doc["coordinator_transport_reconciliation"]["verified"]
                ),
                "cross_process_pairs_count": len(
                    out_doc["process_boundary_stratification"]["cross_process_stock_vs_depth_pairs"]
                ),
                "same_process_pairs_count": len(
                    out_doc["process_boundary_stratification"]["same_process_all_arms_pairs"]
                ),
                "recheck_evaluated": out_doc["independent_recheck"] is not None,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
