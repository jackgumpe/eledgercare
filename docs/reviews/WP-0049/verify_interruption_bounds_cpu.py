"""Independent CPU verification of WP-0049 interrupted-primary pass bound & suffix-resume fail-closed rules.

Owner: eld-rd-reviewer (independent non-author & held-out custodian).
Standard library only (Python 3.12+); zero GPU/torch/model imports; zero held-out access;
zero code copied from author; uses own synthetic CPU fixtures only.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from typing import Any

REV_DIR = Path(__file__).resolve().parent
REPO_REVIEW = REV_DIR.parents[2]
META_PATH = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\primary-interruption-metadata.json")
R4_NATIVE = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\r4-author\docs\research\WP-0049\native.py")
COORD_SUP = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\r4-coord\docs\coordination\WP-0049\supervise.py")
WP43_LIMITS = REPO_REVIEW / "docs" / "research" / "WP-0043" / "limits.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def audit_interrupted_prefix_for_k_plus_1(
    raw_bytes: bytes,
    *,
    expected_schedule: list[tuple[str, str, str]],
    warmup_page_id: str,
    outer_end_utc: str,
    freeze_utc: str,
    job_closed: bool,
    source_pinned_001e1aa3: bool,
    worker_identity_present: bool,
) -> dict[str, Any]:
    """Fail-closed verifier for admitting the conservative `K + 1` interrupted pass ceiling.

    Never reads truth or scores outcomes; checks only structural/order/hash/lifecycle invariants.
    """
    errors: list[str] = []
    if not source_pinned_001e1aa3:
        errors.append("unpinned_or_unaudited_source_cannot_bound_unlogged_calls")
    if not job_closed:
        errors.append("windows_job_not_confirmed_closed")
    if freeze_utc < outer_end_utc:
        errors.append("freeze_precedes_outer_job_end")
    if not worker_identity_present:
        errors.append("missing_run1_worker_identity_receipt")

    if not raw_bytes or not raw_bytes.endswith(b"\n"):
        errors.append("partial_or_unterminated_trailing_line")

    lines = raw_bytes.splitlines(keepends=True)
    parsed: list[dict[str, Any]] = []
    for i, ln in enumerate(lines, start=1):
        if not ln.endswith(b"\n"):
            errors.append(f"line_{i}_missing_newline")
            continue
        try:
            obj = json.loads(ln.decode("utf-8"))
        except Exception:
            errors.append(f"line_{i}_unparseable_json")
            continue
        if not isinstance(obj, dict):
            errors.append(f"line_{i}_not_json_object")
            continue
        parsed.append(obj)

    if len(parsed) != len(lines) or len(parsed) < 1:
        errors.append("line_parse_count_mismatch")
        return {"admitted": False, "errors": errors, "k_plus_1_bound": None}

    # Check exact contiguous call_index 1..K and scheduled prefix alignment
    for idx, row in enumerate(parsed, start=1):
        if row.get("schema") != "wp49-raw/2":
            errors.append(f"line_{idx}_unexpected_schema")
        if row.get("call_index") != idx:
            errors.append(f"line_{idx}_call_index_gap_or_mismatch")
        rt = row.get("raw_text")
        if isinstance(rt, str) and row.get("raw_text_sha256") != sha256_bytes(rt.encode("utf-8")):
            errors.append(f"line_{idx}_raw_text_sha256_mismatch")
        tids = row.get("token_ids")
        if isinstance(tids, list):
            exp_tsha = sha256_bytes(json.dumps(tids, separators=(",", ":")).encode("utf-8"))
            if row.get("token_ids_sha256") != exp_tsha:
                errors.append(f"line_{idx}_token_ids_sha256_mismatch")

    # Line 1 must be exact excluded warmup
    w = parsed[0]
    if not (
        w.get("page_id") == warmup_page_id
        and w.get("checkpoint") == "theta0-stock"
        and w.get("arm") == "stock"
        and w.get("warm") is False
        and w.get("label") == "warmup"
        and w.get("schedule_position") is None
    ):
        errors.append("line_1_not_planned_warmup")

    # Lines 2..K must match exact schedule[0 : K-1]
    k_sched = len(parsed) - 1
    if k_sched > len(expected_schedule):
        errors.append("prefix_exceeds_schedule_length")
    for pos in range(min(k_sched, len(expected_schedule))):
        row = parsed[pos + 1]
        exp_pid, exp_ck, exp_arm = expected_schedule[pos]
        if (row.get("page_id"), row.get("checkpoint"), row.get("arm")) != (exp_pid, exp_ck, exp_arm):
            errors.append(f"pos_{pos}_schedule_tuple_mismatch")
        if row.get("schedule_position") != pos or row.get("warm") is not True or row.get("label") != "H":
            errors.append(f"pos_{pos}_metadata_mismatch")

    admitted = len(errors) == 0
    return {
        "admitted": admitted,
        "errors": errors,
        "flushed_rows": len(parsed),
        "completed_scheduled_rows": k_sched,
        "k_plus_1_bound": (len(parsed) + 1) if admitted else None,
        "resume_start_position": k_sched if admitted else None,
        "stream_sha256": sha256_bytes(raw_bytes),
    }


def audit_joint_prefix_suffix_partition(
    prefix_positions: list[int],
    suffix_positions: list[int],
    *,
    total_expected: int,
    run2_preflight_18_ok: bool,
    run2_postflight_18_ok: bool,
) -> dict[str, Any]:
    """Fail-closed verifier for disjoint union & 18-object sandwich provenance across Run 1 + Run 2."""
    errors: list[str] = []
    if len(set(prefix_positions)) != len(prefix_positions):
        errors.append("duplicate_position_in_prefix")
    if len(set(suffix_positions)) != len(suffix_positions):
        errors.append("duplicate_position_in_suffix")
    overlap = sorted(set(prefix_positions) & set(suffix_positions))
    if overlap:
        errors.append(f"repeated_positions_across_prefix_and_suffix:{overlap[:3]}")
    expected_prefix = list(range(len(prefix_positions)))
    expected_suffix = list(range(len(prefix_positions), total_expected))
    if prefix_positions != expected_prefix:
        errors.append("prefix_positions_not_contiguous_from_0")
    if suffix_positions != expected_suffix:
        errors.append("suffix_positions_not_exact_complement")
    if not (run2_preflight_18_ok and run2_postflight_18_ok):
        errors.append("missing_run2_18_object_base_provenance_sandwich")
    return {
        "valid_joint_partition": len(errors) == 0,
        "errors": errors,
        "total_cells": len(set(prefix_positions) | set(suffix_positions)),
    }


def _synth_row(
    call_index: int,
    page_id: str,
    ckpt: str,
    arm: str,
    *,
    warm: bool,
    label: str,
    pos: int | None,
) -> bytes:
    txt = f"synthetic_placeholder_{call_index}"
    tids = [100 + call_index, 200 + call_index]
    obj = {
        "schema": "wp49-raw/2",
        "phase": "predict",
        "call_index": call_index,
        "page_id": page_id,
        "checkpoint": ckpt,
        "arm": arm,
        "warm": warm,
        "label": label,
        "schedule_position": pos,
        "raw_text": txt,
        "raw_text_sha256": sha256_bytes(txt.encode("utf-8")),
        "token_ids": tids,
        "token_ids_sha256": sha256_bytes(json.dumps(tids, separators=(",", ":")).encode("utf-8")),
    }
    return (json.dumps(obj, sort_keys=True) + "\n").encode("utf-8")


class TestInterruptionBoundsAndFailClosed(unittest.TestCase):
    def setUp(self) -> None:
        pages = [f"sp_{i}" for i in range(6)]
        self.sched: list[tuple[str, str, str]] = []
        for p in pages:
            self.sched.append((p, "theta0-stock", "stock"))
            self.sched.append((p, "fitted", "stock"))
        for p in pages:
            for ck in ("theta0-stock", "fitted"):
                self.sched.append((p, ck, "duplicate"))
                self.sched.append((p, ck, "repeat"))
        self.assertEqual(len(self.sched), 36)

        lines = [_synth_row(1, "T2-p0", "theta0-stock", "stock", warm=False, label="warmup", pos=None)]
        for pos in range(6):
            p, ck, arm = self.sched[pos]
            lines.append(_synth_row(pos + 2, p, ck, arm, warm=True, label="H", pos=pos))
        self.valid_prefix = b"".join(lines)

    def test_valid_7_line_prefix_admits_8_pass_ceiling(self) -> None:
        res = audit_interrupted_prefix_for_k_plus_1(
            self.valid_prefix,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertTrue(res["admitted"], res["errors"])
        self.assertEqual(res["flushed_rows"], 7)
        self.assertEqual(res["completed_scheduled_rows"], 6)
        self.assertEqual(res["k_plus_1_bound"], 8)
        self.assertEqual(res["resume_start_position"], 6)

    def test_ce1_partial_trailing_line_fails_closed(self) -> None:
        bad = self.valid_prefix + b'{"schema":"wp49-raw/2","call_index":8'
        res = audit_interrupted_prefix_for_k_plus_1(
            bad,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertFalse(res["admitted"])
        self.assertIn("partial_or_unterminated_trailing_line", res["errors"])

    def test_ce2_call_index_gap_wrong_prefix_and_digest_mismatch_fail_closed(self) -> None:
        # Gap: skip call_index 4 -> 5
        lines = self.valid_prefix.splitlines(keepends=True)
        row4 = json.loads(lines[3].decode("utf-8"))
        row4["call_index"] = 5
        gap_stream = b"".join(lines[:3] + [(json.dumps(row4, sort_keys=True) + "\n").encode("utf-8")] + lines[4:])
        r_gap = audit_interrupted_prefix_for_k_plus_1(
            gap_stream,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertFalse(r_gap["admitted"])
        self.assertTrue(any("call_index" in e for e in r_gap["errors"]))

        # Wrong schedule tuple on pos 2
        row_bad_sched = json.loads(lines[3].decode("utf-8"))
        row_bad_sched["arm"] = "duplicate"
        sched_stream = b"".join(lines[:3] + [(json.dumps(row_bad_sched, sort_keys=True) + "\n").encode("utf-8")] + lines[4:])
        r_sched = audit_interrupted_prefix_for_k_plus_1(
            sched_stream,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertFalse(r_sched["admitted"])
        self.assertTrue(any("schedule_tuple_mismatch" in e for e in r_sched["errors"]))

        # Tampered raw_text_sha256
        row_tamper = json.loads(lines[2].decode("utf-8"))
        row_tamper["raw_text_sha256"] = "0" * 64
        tamper_stream = b"".join(lines[:2] + [(json.dumps(row_tamper, sort_keys=True) + "\n").encode("utf-8")] + lines[3:])
        r_tamp = audit_interrupted_prefix_for_k_plus_1(
            tamper_stream,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertFalse(r_tamp["admitted"])
        self.assertTrue(any("raw_text_sha256_mismatch" in e for e in r_tamp["errors"]))

    def test_ce3_ce5_unaudited_source_and_premature_freeze_fail_closed(self) -> None:
        r_src = audit_interrupted_prefix_for_k_plus_1(
            self.valid_prefix,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:10+00:00",
            job_closed=True,
            source_pinned_001e1aa3=False,
            worker_identity_present=True,
        )
        self.assertFalse(r_src["admitted"])
        r_job = audit_interrupted_prefix_for_k_plus_1(
            self.valid_prefix,
            expected_schedule=self.sched,
            warmup_page_id="T2-p0",
            outer_end_utc="2026-12-04T13:36:05+00:00",
            freeze_utc="2026-12-04T13:36:01+00:00",
            job_closed=False,
            source_pinned_001e1aa3=True,
            worker_identity_present=True,
        )
        self.assertFalse(r_job["admitted"])
        self.assertIn("windows_job_not_confirmed_closed", r_job["errors"])
        self.assertIn("freeze_precedes_outer_job_end", r_job["errors"])

    def test_ce4_ce6_joint_partition_disjointness_and_sandwich_provenance(self) -> None:
        ok = audit_joint_prefix_suffix_partition(
            list(range(0, 6)), list(range(6, 36)), total_expected=36, run2_preflight_18_ok=True, run2_postflight_18_ok=True
        )
        self.assertTrue(ok["valid_joint_partition"])
        self.assertEqual(ok["total_cells"], 36)

        # Repeated position 5 fails closed
        rep = audit_joint_prefix_suffix_partition(
            list(range(0, 6)), list(range(5, 36)), total_expected=36, run2_preflight_18_ok=True, run2_postflight_18_ok=True
        )
        self.assertFalse(rep["valid_joint_partition"])
        self.assertTrue(any("repeated_positions" in e for e in rep["errors"]))

        # Missing Run-2 18-object sandwich fails closed
        nosand = audit_joint_prefix_suffix_partition(
            list(range(0, 6)), list(range(6, 36)), total_expected=36, run2_preflight_18_ok=False, run2_postflight_18_ok=True
        )
        self.assertFalse(nosand["valid_joint_partition"])

    def test_actual_metadata_budget_and_source_invariants(self) -> None:
        meta = json.loads(META_PATH.read_text(encoding="utf-8"))
        self.assertFalse(meta["scoring_opened"])
        self.assertEqual(meta["expected_page_arms"], 36)
        self.assertEqual(meta["completed_page_arms"], 6)
        self.assertEqual(meta["remaining_page_arms"], 30)
        self.assertEqual(len(meta["records"]), 7)
        self.assertEqual([r[3] for r in meta["records"]], [1, 2, 3, 4, 5, 6, 7])
        # Verify completed 6 rows form exact within-run stock pairs for 3 pages
        completed = meta["records"][1:]
        for i in range(0, 6, 2):
            self.assertEqual(completed[i][0], completed[i + 1][0])
            self.assertEqual((completed[i][1], completed[i + 1][1]), ("theta0-stock", "fitted"))
            self.assertEqual((completed[i][2], completed[i + 1][2]), ("stock", "stock"))

        prev = meta["previous_finished_native_passes"]
        self.assertEqual(prev, 73)
        # Old missing-inner-receipt full-cap charge blocks 31-pass suffix resume
        self.assertEqual(prev + 37, 110)
        self.assertGreater(110 + 31, 120)
        # Proven K+1=8 ceiling admits 31-pass suffix resume + 7-pass full recheck!
        self.assertEqual(prev + 8, 81)
        self.assertEqual(prev + 8 + 31, 112)
        self.assertLessEqual(prev + 8 + 31 + 7, 120)
        self.assertEqual(prev + 8 + 31 + 3, 115)

        # Static source proof against r4 native.py, supervise.py, and WP-0043 limits.py
        nat_src = R4_NATIVE.read_text(encoding="utf-8")
        self.assertIn('self.rows.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\\n")', nat_src)
        self.assertIn("self.rows.flush()", nat_src)
        self.assertLess(nat_src.index("self.bump()"), nat_src.index("self.model.infer("))
        self.assertLess(nat_src.index("self.model.infer("), nat_src.index("self.rows.flush()"))
        # Confirm supervise.py raised BEFORE logging reading to telemetry
        sup_src = COORD_SUP.read_text(encoding="utf-8")
        self.assertLess(
            sup_src.index('raise RuntimeError("other compute client encountered")'),
            sup_src.index('telemetry.write(json.dumps(reading)+"\\n")'),
        )
        # Confirm Windows Job Object sets JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE (0x2000)
        lim_src = WP43_LIMITS.read_text(encoding="utf-8")
        self.assertIn("0x00002000", lim_src)
        self.assertIn("AssignProcessToJobObject", lim_src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
