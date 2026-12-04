"""Independent CPU test suite for WP-0049 frozen additive multi-segment audit & scoring wrapper (NB-1).

Owner: eld-rd-reviewer (non-author and held-out custodian).
CPU-only (CUDA_VISIBLE_DEVICES=-1, -B -s); zero GPU/torch/model calls; zero access to sealed/
or real held-out predictions; synthetic constructed truths/records only in auto-cleaned review/scratch.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import score_heldout_path_multiseg as ms  # noqa: E402
import score_heldout_path_r4 as r4_wrap  # noqa: E402

SPEED_REVIEW = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review")
INPUTS = SPEED_REVIEW / "inputs"
COORD_TRANSPORT = INPUTS / "primary_score_input.py"
CONT_FREEZE = INPUTS / "continuation-plan-freeze.json"
REAL_SCHED_FILE = INPUTS / "recovery-supervision" / "primary-schedule.json"
SCRATCH_ROOT = SPEED_REVIEW / "scratch"
CHECKS_OUT = HERE / "multiseg-scorer-checks.json"

FITTED_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"
REAL_PAGES = [
    "hp_33b72c98812c",
    "hp_4a960e5b7a45",
    "hp_6f1914d59449",
    "hp_752e3ad81e68",
    "hp_d411b32e79d9",
    "hp_f3d196a16e28",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_ocr_text(ref_val: str, amt_val: str) -> str:
    return (
        "<|ref|>text<|/ref|><|det|>[[100, 100, 260, 130]]<|/det|>\nReference\n"
        f"<|ref|>text<|/ref|><|det|>[[280, 100, 480, 130]]<|/det|>\n{ref_val}\n"
        "<|ref|>text<|/ref|><|det|>[[100, 160, 260, 190]]<|/det|>\nAmount\n"
        f"<|ref|>text<|/ref|><|det|>[[280, 160, 480, 190]]<|/det|>\n{amt_val}\n"
    )


def make_synthetic_truth() -> dict:
    pages = {}
    for idx, pid in enumerate(REAL_PAGES, start=1):
        pages[pid] = {
            "family": f"synth_fam_{idx}",
            "image_sha256": sha256_bytes(f"img:{pid}".encode("utf-8")),
            "fields": {
                "Reference": f"REF-{1000 + idx}",
                "Amount": f"{100 * idx}.00",
            },
        }
    return {"pages": pages}


def make_raw2_row(
    *,
    phase: str,
    label: str,
    page_id: str,
    checkpoint: str,
    arm: str,
    call_index: int,
    schedule_position: int | None,
    warm: bool,
    raw_text: str | None,
    token_ids: list[int] | None = None,
    status: str = "ok",
    finish_reason: str | None = "stop",
    wall_s: float = 12.5,
    image_sha256: str | None = None,
    fitted_sha: str = FITTED_SHA,
    n_selected: int = 4,
    rollbacks: int = 0,
    branch_equal_all: bool = True,
    committed_hash: str | None = None,
    error: str | None = None,
    extra_fields: dict | None = None,
) -> dict:
    if token_ids is None and raw_text is not None:
        token_ids = [101, 202, 303, len(raw_text) % 97, 1]
    ck_sha = None if checkpoint == "theta0-stock" else fitted_sha
    base_calls = 40
    total_calls = base_calls if arm == "stock" else base_calls + n_selected
    ch = committed_hash or sha256_bytes(f"state:{page_id}:{checkpoint}".encode("utf-8"))
    depth_obj = None
    if arm in ("duplicate", "repeat"):
        depth_obj = {
            "n_selected": n_selected,
            "rollbacks": rollbacks,
            "branch_equal_all": branch_equal_all if arm == "duplicate" else None,
            "branch0_state_hash_at_selected": ch,
            "committed_state_hash_at_selected": ch,
            "one_entry_per_position": True,
            "alias_restored_all": True,
            "calls_identity": True,
            "bookkeeping_s": 0.125,
        }
    row = {
        "schema": "wp49-raw/2",
        "phase": phase,
        "label": label,
        "page_id": page_id,
        "checkpoint": checkpoint,
        "checkpoint_sha256": ck_sha,
        "arm": arm,
        "selector": None if arm == "stock" else "field-v1",
        "call_index": call_index,
        "schedule_position": schedule_position,
        "warm": warm,
        "status": status,
        "finish_reason": finish_reason,
        "raw_text": raw_text,
        "raw_text_sha256": sha256_bytes(raw_text.encode("utf-8")) if isinstance(raw_text, str) else None,
        "token_ids": token_ids,
        "token_ids_sha256": sha256_bytes(json.dumps(token_ids, separators=(",", ":")).encode("utf-8"))
        if isinstance(token_ids, list)
        else None,
        "n_tokens": len(token_ids) if isinstance(token_ids, list) else 0,
        "wall_s": wall_s,
        "final_block_calls": total_calls,
        "depth": depth_obj,
        "peak_allocated_bytes": 4 * (1 << 30),
        "peak_reserved_bytes": 5 * (1 << 30),
        "error": error,
    }
    if image_sha256 is not None:
        row["image_sha256"] = image_sha256
    if extra_fields:
        row.update(extra_fields)
    return row


def encode_line(obj: dict) -> bytes:
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def build_assembled_stream(
    schedule: list[list[str]],
    truth_doc: dict,
    splits: list[tuple[int, int]],
    *,
    row_mutator=None,
    fitted_sha: str = FITTED_SHA,
    include_empty_seg_event: bool = False,
) -> tuple[bytes, dict]:
    """Construct a byte-exact multi-segment RESTORED.jsonl following continuation.py:assembled_bytes."""
    ck_map = {"theta0": "theta0-stock", "fitted": "fitted"}
    buf: list[bytes] = []
    meta_out: dict = {"segment_plan_shas": [], "segment_raw_shas": [], "segment_raw_bytes": [], "segment_rows": []}

    for seg_idx, (lo, hi) in enumerate(splits):
        phase = "predict" if seg_idx == 0 else "predict-resume"
        run_name = "predict-01" if seg_idx == 0 else f"predict-resume-{seg_idx:02d}"
        plan_sha = sha256_bytes(f"plan:{run_name}:{lo}:{hi}".encode("utf-8"))
        meta_out["segment_plan_shas"].append(plan_sha)

        seg_raw_lines: list[bytes] = []
        is_empty = (seg_idx > 0 and lo == hi)
        if not is_empty:
            w_row = make_raw2_row(
                phase=phase,
                label="warmup",
                page_id="T2-p0",
                checkpoint="theta0-stock",
                arm="stock",
                call_index=1,
                schedule_position=None,
                warm=False,
                raw_text="warmup_text",
                wall_s=15.25 + seg_idx,
            )
            seg_raw_lines.append(encode_line(w_row))
            for local_pos, gpos in enumerate(range(lo, hi)):
                pid, ck_short, arm = schedule[gpos]
                ck_name = ck_map[ck_short]
                tfields = truth_doc["pages"][pid]["fields"]
                p_idx = REAL_PAGES.index(pid) + 1
                # Make theta0 stock/dup get Reference right and Amount wrong; fitted gets both right;
                # repeat improves Amount on theta0 page 1 to produce non-zero contrasts while keeping stock==dup!
                if ck_name == "fitted":
                    txt = make_ocr_text(tfields["Reference"], tfields["Amount"])
                    toks = [10, 20, p_idx, 99, 1]
                else:
                    if arm == "repeat" and pid == REAL_PAGES[0]:
                        txt = make_ocr_text(tfields["Reference"], tfields["Amount"])
                        toks = [10, 20, p_idx, 77, 1]
                    else:
                        txt = make_ocr_text(tfields["Reference"], "WRONG-AMT")
                        toks = [10, 20, p_idx, 55, 1]
                r = make_raw2_row(
                    phase=phase,
                    label="H",
                    page_id=pid,
                    checkpoint=ck_name,
                    arm=arm,
                    call_index=local_pos + 2,
                    schedule_position=local_pos,
                    warm=True,
                    raw_text=txt,
                    token_ids=toks,
                    wall_s=11.0 + 0.1 * local_pos,
                    image_sha256=truth_doc["pages"][pid]["image_sha256"],
                    fitted_sha=fitted_sha,
                )
                if row_mutator is not None:
                    r = row_mutator(seg_idx, gpos, r)
                seg_raw_lines.append(encode_line(r))

        raw_blob = b"".join(seg_raw_lines)
        raw_sha = sha256_bytes(raw_blob)
        meta_out["segment_raw_shas"].append(raw_sha)
        meta_out["segment_raw_bytes"].append(len(raw_blob))
        meta_out["segment_rows"].append(len(seg_raw_lines))

        is_last = seg_idx == len(splits) - 1
        head = {
            "schema": "wp49-segment/1",
            "segment": seg_idx,
            "run": run_name,
            "phase": phase,
            "plan_sha256": plan_sha,
            "raw_sha256": raw_sha,
            "raw_bytes": len(raw_blob),
            "rows": len(seg_raw_lines),
            "warmup_rows": 0 if is_empty else 1,
            "cells": [lo, hi],
            "schedule_position_offset": lo,
            "reserved": {"passes": 37 if seg_idx == 0 else (1 + len(schedule) - lo), "wall_s": 3600 if seg_idx == 0 else 3390},
            "measured": (
                {"rows_flushed": len(seg_raw_lines), "outer_elapsed_s": 409.078, "inner_elapsed_s": "unknown (no supervisor receipt)"}
                if seg_idx == 0
                else {
                    "rows_flushed": len(seg_raw_lines),
                    "starts_logged": len(seg_raw_lines) + (0 if is_last else (1 if (not is_empty or include_empty_seg_event) else 0)),
                    "inner_elapsed_s": 1420.5 if is_last else "unknown (no supervisor receipt)",
                }
            ),
            "maximum": {"passes": len(seg_raw_lines) + (0 if is_last else 1), "wall_s": 409.078 if seg_idx == 0 else (1420.5 if is_last else 3390)},
            "charge": {"passes": len(seg_raw_lines) + (0 if is_last else 1), "wall_s": 409.078 if seg_idx == 0 else (1420.5 if is_last else 3390)},
            "fallback_charge": {"passes": 37 if seg_idx == 0 else (1 + len(schedule) - lo), "wall_s": 3600 if seg_idx == 0 else 3390},
            "receipts": "absent (outer job stop)" if seg_idx == 0 else ("finished" if is_last else "absent"),
            "process_boundary": "original process" if seg_idx == 0 else "fresh process",
        }
        buf.append(encode_line(head))
        buf.append(raw_blob)
        if not is_last and (not is_empty or include_empty_seg_event):
            ev = {
                "schema": "wp49-event/1",
                "event": "charged call without a row",
                "segment": seg_idx,
                "call_index": len(seg_raw_lines) + 1,
                "cell": None if is_empty else schedule[hi],
                "label": "warmup" if is_empty else "H",
                "started": "unknown" if seg_idx == 0 else "durably logged before the native call",
            }
            buf.append(encode_line(ev))

    data = b"".join(buf)
    meta_out["stream_sha256"] = sha256_bytes(data)
    meta_out["lines"] = data.count(b"\n")
    return data, meta_out


def write_synthetic_provenance_files(root: Path, asm_meta: dict, *, seg1_cold_load_s: float = 14.25, recheck_cold_load_s: float = 13.75):
    """Write realistic synthetic Segment 0 + Resumed Segment + Dev Receipts + Recheck provenance files."""
    # Segment 0 worker-identity.json
    wi = {
        "pid": 15760,
        "create_time": 1796390957.1552734,
        "venv_relation": "launcher-parent",
        "interpreter": {"sha256": ms.EXPECTED_BASE_PY_SHA256, "pyvenv_version": "3.12.10"},
        "env": {
            "CUDA_VISIBLE_DEVICES": ms.EXPECTED_GPU_UUID,
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "CUBLAS_WORKSPACE_CONFIG": ":4096:8",
            "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "PYTHONHASHSEED": "0",
        },
    }
    p_wi = root / "seg0-worker-identity.json"
    p_wi.write_text(json.dumps(wi), encoding="utf-8")

    # Segment 0 pre-continuation-checks.json
    fp = "cfe4c32bfdb6408b7726817208359b8e9335fbad637fbe4e2a48b34f895b29a4"
    pc = {
        "includes_outcome_or_truth_checks": False,
        "raw_bytes": asm_meta["segment_raw_bytes"][0],
        "raw_sha256": asm_meta["segment_raw_shas"][0],
        "lines": asm_meta["segment_rows"][0],
        "all_lines_complete": True,
        "exact_scheduled_primary_prefix": asm_meta["segment_rows"][0] - 1,
        "initial_fingerprint_sha256": fp,
        "pre_continuation_fingerprint_sha256": fp,
        "complete_fingerprint_equal": True,
        "model_objects_matching": 18,
        "runtime_sources_matching": 3,
        "missing_inner_terminal_receipts": ["supervisor.json", "worker.json"],
    }
    p_pc = root / "seg0-pre-continuation-checks.json"
    p_pc.write_text(json.dumps(pc), encoding="utf-8")

    # Segment 0 outer receipt
    orc = {
        "supervisor_token": {"integrity_rid": 8192, "elevated": False, "effective_admin": False},
        "exit": None,
        "elapsed_s": 409.078,
        "end": "2026-12-04T13:36:05.254703+00:00",
        "error": "RuntimeError: other compute client encountered",
    }
    p_orc = root / "seg0-outer-receipt.json"
    p_orc.write_text(json.dumps(orc), encoding="utf-8")

    # Segment 0 interrupted-origin.json
    io_doc = {
        "source": "001e1aa32b1c4f53839359c95a403689a46dbecd",
        "lease": "predict-01-r4",
        "inner_worker_identity_sha256": sha256_bytes(p_wi.read_bytes()),
        "outer_receipt_sha256": sha256_bytes(p_orc.read_bytes()),
    }
    p_io = root / "seg0-interrupted-origin.json"
    p_io.write_text(json.dumps(io_doc), encoding="utf-8")

    # Resumed final segment worker.json + supervisor.json + call-starts.jsonl
    last_idx = len(asm_meta["segment_rows"]) - 1
    last_rows = asm_meta["segment_rows"][last_idx]
    mods = {f"transformers_modules.Unlimited_OCR_2.{k[:-3]}": v for k, v in r4_wrap.PINNED_DYNAMIC_MODULE_SHAS.items()}
    wrk = {
        "status": "finished",
        "passes": last_rows,
        "active_s": 1410.2,
        "identity": {"venv_relation": "launcher-parent"},
        "preflight": {"model_objects": 18, "weights_hashed_before_load": True},
        "postflight": {"model_objects_unchanged": 18},
        "load": {
            "cold_load_s": seg1_cold_load_s,
            "allocated_after_load": 2 * (1 << 30),
            "free_before_load": 14 * (1 << 30),
            "deterministic_algorithms": True,
            "tf32_matmul": False,
            "cudnn_tf32": False,
            "grad_enabled_params": 0,
            "eos_observed": 1,
            "device": {"uuid": ms.EXPECTED_GPU_UUID},
            "lm_head": {"shape": [129280, 1280], "dtype": "torch.bfloat16"},
            "modules": mods,
        },
    }
    p_wrk = root / "resume-worker.json"
    p_wrk.write_text(json.dumps(wrk), encoding="utf-8")

    sup = {
        "phase": "predict-resume",
        "plan_sha256": asm_meta["segment_plan_shas"][last_idx],
        "exit_code": 0,
        "stop_reason": None,
        "elapsed_s": 1420.5,
        "output_bytes": 123456,
        "worker_identity": {"verified": True},
    }
    p_sup = root / "resume-supervisor.json"
    p_sup.write_text(json.dumps(sup), encoding="utf-8")

    starts = b"".join(
        encode_line({"schema": "wp49-call-start/1", "call_index": i}) for i in range(1, last_rows + 1)
    )
    p_starts = root / "resume-call-starts.jsonl"
    p_starts.write_bytes(starts)

    # Stock qual & D0-D7 dev depth receipts
    sq = {
        "lm_head_sha256": r4_wrap.EXPECTED_LM_HEAD_SHA256,
        "gates": {
            "G1_stock_repeatable": True,
            "G2_theta0_sidecar_output_equal": True,
            "G3_tf_replay_exact_observed_eos": True,
            "G4_theta0_logits_identical": True,
        },
    }
    p_sq = root / "qualify-stock.json"
    p_sq.write_text(json.dumps(sq), encoding="utf-8")

    d_gates = {g: True for g in r4_wrap.REQUIRED_DEV_DEPTH_GATES_D0_D7}
    p_dd = root / "qualify-depth.json"
    p_dd.write_text(
        json.dumps({"checkpoint": "theta0-stock", "checkpoint_sha256": None, "error": None, "gates": d_gates, "depth": {"a": {"n_selected": 4}}}),
        encoding="utf-8",
    )
    p_fdd = root / "qualify-fitted-depth.json"
    p_fdd.write_text(
        json.dumps({"checkpoint": "fitted", "checkpoint_sha256": FITTED_SHA, "error": None, "gates": d_gates, "depth": {"a": {"n_selected": 4}}}),
        encoding="utf-8",
    )

    # Recheck worker & supervisor
    rc_wrk = json.loads(json.dumps(wrk))
    rc_wrk["passes"] = 7
    rc_wrk["load"]["cold_load_s"] = recheck_cold_load_s
    p_rc_wrk = root / "recheck-worker.json"
    p_rc_wrk.write_text(json.dumps(rc_wrk), encoding="utf-8")

    rc_sup = {
        "phase": "recheck",
        "plan_sha256": sha256_bytes(b"recheck-plan"),
        "exit_code": 0,
        "stop_reason": None,
        "elapsed_s": 120.0,
        "output_bytes": 12345,
        "worker_identity": {"verified": True},
    }
    p_rc_sup = root / "recheck-supervisor.json"
    p_rc_sup.write_text(json.dumps(rc_sup), encoding="utf-8")

    return {
        "seg0_wi": p_wi,
        "seg0_pc": p_pc,
        "seg0_orc": p_orc,
        "seg0_io": p_io,
        "res_wrk": p_wrk,
        "res_sup": p_sup,
        "res_starts": p_starts,
        "sq": p_sq,
        "dd": p_dd,
        "fdd": p_fdd,
        "rc_wrk": p_rc_wrk,
        "rc_sup": p_rc_sup,
    }


def build_recheck_stream(
    truth_doc: dict,
    page_id: str,
    *,
    scope: str = "all",
    stock_override_text: str | None = None,
    label: str = "RC",
) -> bytes:
    lines = [
        encode_line(
            make_raw2_row(
                phase="recheck",
                label="warmup",
                page_id="T2-p0",
                checkpoint="theta0-stock",
                arm="stock",
                call_index=1,
                schedule_position=None,
                warm=False,
                raw_text="recheck_warmup",
                wall_s=14.0,
            )
        )
    ]
    tfields = truth_doc["pages"][page_id]["fields"]
    p_idx = REAL_PAGES.index(page_id) + 1
    arms = ["stock"] if scope == "stock" else ["stock", "duplicate", "repeat"]
    ci = 2
    pos = 0
    for ck_name in ("theta0-stock", "fitted"):
        for arm in arms:
            if ck_name == "fitted":
                txt = make_ocr_text(tfields["Reference"], tfields["Amount"])
                toks = [10, 20, p_idx, 99, 1]
            else:
                if arm == "stock" and stock_override_text is not None:
                    txt = stock_override_text
                    toks = [10, 20, 999, 1]
                elif arm == "repeat":
                    txt = make_ocr_text(tfields["Reference"], tfields["Amount"])
                    toks = [10, 20, p_idx, 77, 1]
                else:
                    txt = make_ocr_text(tfields["Reference"], "WRONG-AMT")
                    toks = [10, 20, p_idx, 55, 1]
            lines.append(
                encode_line(
                    make_raw2_row(
                        phase="recheck",
                        label=label,
                        page_id=page_id,
                        checkpoint=ck_name,
                        arm=arm,
                        call_index=ci,
                        schedule_position=pos,
                        warm=True,
                        raw_text=txt,
                        token_ids=toks,
                        wall_s=10.5,
                        image_sha256=truth_doc["pages"][page_id]["image_sha256"],
                    )
                )
            )
            ci += 1
            pos += 1
    return b"".join(lines)


class TestMultiSegAuditAndScoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schedule = ms.load_schedule(REAL_SCHED_FILE)
        cls.truth = make_synthetic_truth()
        SCRATCH_ROOT.mkdir(parents=True, exist_ok=True)

    def test_01_coordinator_transport_pins_and_2seg_reconciliation(self):
        self.assertEqual(sha256_bytes(COORD_TRANSPORT.read_bytes()), ms.EXPECTED_TRANSPORT_SHA256)
        freeze_meta = json.loads(CONT_FREEZE.read_text(encoding="utf-8"))
        self.assertEqual(freeze_meta["score_transport_source_sha256"], ms.EXPECTED_TRANSPORT_SHA256)

        # Authentic 2-segment structure: 2 headers, 1 event, 2 warmups, 36 H cells (6 Seg 0 + 30 Seg 1)
        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        orig_sha = sha256_bytes(data)
        self.assertEqual(meta["lines"], 41)

        with tempfile.TemporaryDirectory(prefix="wp49_ms_t01_", dir=SCRATCH_ROOT) as td:
            prov = write_synthetic_provenance_files(Path(td), meta, seg1_cold_load_s=14.25)
            out = ms.score_multisegment_primary(
                self.truth,
                data,
                self.schedule,
                freeze_doc={"stream_sha256": meta["stream_sha256"], "lines": meta["lines"]},
                transport_script=COORD_TRANSPORT,
                expected_fitted_sha256=FITTED_SHA,
                seg0_worker_identity_json=prov["seg0_wi"],
                seg0_pre_continuation_checks_json=prov["seg0_pc"],
                seg0_outer_receipt_json=prov["seg0_orc"],
                seg0_interrupted_origin_json=prov["seg0_io"],
                resumed_segment_specs=[{"worker_json": prov["res_wrk"], "supervisor_json": prov["res_sup"], "call_starts_jsonl": prov["res_starts"]}],
                stock_qual_json=prov["sq"],
                dev_depth_receipt=prov["dd"],
                dev_fitted_depth_receipt=prov["fdd"],
            )

        # Empirical input unchanged; transport reconciled byte-for-byte & field-by-field
        self.assertEqual(sha256_bytes(data), orig_sha)
        self.assertEqual(out["assembly_audit"]["segment_count"], 2)
        self.assertEqual(out["assembly_audit"]["event_count"], 1)
        self.assertEqual(out["assembly_audit"]["warmup_count"], 2)
        self.assertEqual(out["assembly_audit"]["primary_h_rows_count"], 36)
        self.assertEqual(out["assembly_audit"]["phase_alias_only_count"], 30)
        tr = out["coordinator_transport_reconciliation"]
        self.assertTrue(tr["verified"])
        self.assertTrue(tr["projected_bytes_identical"])
        self.assertTrue(tr["all_36_records_field_by_field_equal"])
        self.assertTrue(tr["all_native_fields_except_phase_preserved"])

        # Segment 0 vs Segment 1 provenance & cold_load_s separation (NEVER backfilled!)
        self.assertTrue(out["multisegment_provenance"]["all_segments_verified"])
        s0 = out["multisegment_provenance"]["segment_0_external_and_identity"]
        s1 = out["multisegment_provenance"]["resumed_segments"][0]
        self.assertFalse(s0["has_inner_terminal_receipts"])
        self.assertIsNone(s0["inner_cold_load_s"])
        self.assertIsNone(s0["inner_postflight_verified"])
        self.assertTrue(s0["external_18_object_post_stop_check"]["verified"])
        self.assertTrue(s0["worker_identity"]["verified"])
        self.assertTrue(s1["has_inner_terminal_receipts"])
        self.assertEqual(s1["inner_cold_load_s"], 14.25)
        self.assertTrue(s1["inner_postflight_verified"])
        # Verify pooled r4 rows did NOT receive Segment 1's cold_load_s
        for arm_res in out["primary_pooled_r4"]["resource_receipts"]["per_arm_warm_resources"].values():
            self.assertEqual(arm_res["cold_load_s_values"], [])

        # Verify pooled & stratified F1 parity & D0-D7 receipt admissibility all pass cleanly
        self.assertTrue(out["primary_pooled_r4"]["score"]["parity_checks"]["theta0-stock"]["passed"])
        self.assertTrue(out["primary_pooled_r4"]["score"]["parity_checks"]["fitted"]["passed"])
        self.assertTrue(out["primary_pooled_r4"]["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
        self.assertTrue(out["primary_pooled_r4"]["receipt_supported_parity"]["fitted"]["repeat_efficacy_admissible_with_receipts"])

        # Verify 6 cross-process vs 6 same-process stratification & contrast boundaries
        strat = out["process_boundary_stratification"]
        self.assertEqual(len(strat["cross_process_stock_vs_depth_pairs"]), 6)
        self.assertEqual(len(strat["same_process_all_arms_pairs"]), 6)
        cb = strat["contrast_process_boundaries"]
        self.assertEqual(cb["Delta_train_stock"]["same_process_pages"], 6)
        self.assertEqual(cb["Delta_train_stock"]["cross_process_pages"], 0)
        self.assertEqual(cb["Delta_rep_frozen"]["same_process_pages"], 6)
        self.assertEqual(cb["Delta_rep_fitted"]["same_process_pages"], 6)
        self.assertEqual(cb["Delta_parity_frozen"]["cross_process_pages"], 3)
        self.assertEqual(cb["Delta_parity_frozen"]["same_process_pages"], 3)
        self.assertEqual(cb["Delta_parity_fitted"]["cross_process_pages"], 3)
        self.assertEqual(cb["Delta_stock_to_rep_frozen"]["cross_process_pages"], 3)
        self.assertEqual(cb["Delta_stock_to_rep_fitted"]["cross_process_pages"], 3)

        # Warmups tracked separately and excluded from 36-cell denominator
        self.assertAlmostEqual(out["multisegment_resources"]["excluded_warmup_wall_s_total"], 15.25 + 16.25, places=6)

    def test_02_future_3seg_and_empty_intermediate_segment(self):
        # Case A: 3 segments (6 + 10 + 20) -> 3 headers, 2 events, 3 warmups, 36 H cells
        data3, meta3 = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 16), (16, 36)])
        with tempfile.TemporaryDirectory(prefix="wp49_ms_t02a_", dir=SCRATCH_ROOT) as td:
            prov = write_synthetic_provenance_files(Path(td), meta3, seg1_cold_load_s=13.9)
            out = ms.score_multisegment_primary(
                self.truth,
                data3,
                self.schedule,
                freeze_doc={"stream_sha256": meta3["stream_sha256"], "lines": meta3["lines"]},
                transport_script=COORD_TRANSPORT,
                expected_fitted_sha256=FITTED_SHA,
                seg0_worker_identity_json=prov["seg0_wi"],
                seg0_pre_continuation_checks_json=prov["seg0_pc"],
                resumed_segment_specs=[
                    {"worker_json": None, "supervisor_json": None, "call_starts_jsonl": None},  # interrupted Seg 1
                    {"worker_json": prov["res_wrk"], "supervisor_json": prov["res_sup"], "call_starts_jsonl": prov["res_starts"]},
                ],
            )
        self.assertEqual(out["assembly_audit"]["segment_count"], 3)
        self.assertEqual(out["assembly_audit"]["event_count"], 2)
        self.assertEqual(out["assembly_audit"]["warmup_count"], 3)
        self.assertTrue(out["coordinator_transport_reconciliation"]["verified"])
        # Intermediate interrupted Seg 1 explicitly has None cold_load_s & postflight
        self.assertIsNone(out["multisegment_provenance"]["resumed_segments"][0]["inner_cold_load_s"])
        self.assertFalse(out["multisegment_provenance"]["resumed_segments"][0]["has_inner_terminal_receipts"])
        self.assertEqual(out["multisegment_provenance"]["resumed_segments"][1]["inner_cold_load_s"], 13.9)
        # Note cells 12..15 are page 1's 4 depth arms (all in Seg 1), while pages 2-6 depth are in Seg 2,
        # so page 1 has stock in Seg 0 & depth in Seg 1; pages 4-6 have stock in Seg 1 & depth in Seg 2!
        self.assertEqual(out["assembly_audit"]["primary_h_rows_count"], 36)

        # Case B: 3 segments where intermediate Seg 1 crashed during warmup (0 rows, 0 warmups, 1 warmup event)
        data3e, meta3e = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 6), (6, 36)], include_empty_seg_event=True
        )
        parsed = ms.parse_and_audit_assembly(data3e, self.schedule, freeze_doc={"stream_sha256": meta3e["stream_sha256"], "lines": meta3e["lines"]})
        tr = ms.reconcile_with_coordinator_transport(data3e, self.schedule, parsed, COORD_TRANSPORT)
        self.assertEqual(parsed["segment_count"], 3)
        self.assertEqual(parsed["warmup_count"], 2)
        self.assertEqual(parsed["event_count"], 2)
        self.assertTrue(tr["verified"])

    def test_03_status_retention_failures_and_truncation_preserved(self):
        # Inject halted, error, length truncation, abstention across BOTH Seg 0 (predict) and Seg 1 (predict-resume)
        def mutate(seg_idx, gpos, row):
            if gpos == 0:  # Seg 0 theta0 stock on page 1 -> length truncation (Tr)
                row["finish_reason"] = "length"
            elif gpos == 1:  # Seg 0 fitted stock on page 1 -> halted (Fl)
                row["status"] = "halted"
                row["finish_reason"] = None
                row["error"] = "loop_guard_halted"
            elif gpos == 6:  # Seg 1 theta0 stock on page 4 -> runtime error (Fl)
                row["status"] = "error"
                row["finish_reason"] = None
                row["raw_text"] = None
                row["raw_text_sha256"] = None
                row["token_ids"] = []
                row["token_ids_sha256"] = sha256_bytes(b"[]")
                row["error"] = "cuda_oom_synthetic"
            elif gpos == 7:  # Seg 1 fitted stock on page 4 -> halted (Fl)
                row["status"] = "halted"
                row["finish_reason"] = None
                row["error"] = "repeat_guard_halted"
            elif gpos == 12:  # Seg 1 theta0 duplicate on page 1 -> length truncation (Tr -> Fl)
                row["finish_reason"] = "length"
            elif gpos == 2:  # Seg 0 theta0 stock on page 2 -> abstention (A: no extractable Reference/Amount)
                row["raw_text"] = "<|ref|>text<|/ref|><|det|>[[100, 100, 300, 130]]<|/det|>\nUnrelated Header\n"
                row["raw_text_sha256"] = sha256_bytes(row["raw_text"].encode("utf-8"))
            return row

        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)], row_mutator=mutate)
        out = ms.score_multisegment_primary(
            self.truth,
            data,
            self.schedule,
            freeze_doc={"stream_sha256": meta["stream_sha256"], "lines": meta["lines"]},
            transport_script=COORD_TRANSPORT,
            expected_fitted_sha256=FITTED_SHA,
            require_provenance=False,
        )
        self.assertTrue(out["coordinator_transport_reconciliation"]["verified"])
        self.assertEqual(out["primary_pooled_r4"]["halted_rows_mapped_to_Fl"], 2)
        arms = out["primary_pooled_r4"]["score"]["arms"]
        # Normative OUTCOMES = ("C", "X", "A", "Fl"): length truncation, halted, and error all map to Fl,
        # while finish_reasons preserves "length" vs "error" distinctly!
        self.assertEqual(arms["theta0-stock::stock"]["counts"]["Fl"], 4)  # page 1 length (2) + page 4 error (2)
        self.assertEqual(arms["theta0-stock::stock"]["counts"]["A"], 2)  # page 2 abstention (2)
        self.assertEqual(arms["theta0-stock::stock"]["counts"]["C"], 3)  # pages 3,5,6 Reference (3)
        self.assertEqual(arms["theta0-stock::stock"]["counts"]["X"], 3)  # pages 3,5,6 Amount wrong (3)
        self.assertEqual(arms["theta0-stock::stock"]["finish_reasons"]["length"], 1)
        self.assertEqual(arms["theta0-stock::stock"]["finish_reasons"]["error"], 1)
        self.assertEqual(arms["fitted::stock"]["counts"]["Fl"], 4)  # page 1 halted (2) + page 4 halted (2)
        self.assertEqual(arms["theta0-stock::duplicate"]["counts"]["Fl"], 2)  # page 1 length (2)
        self.assertEqual(arms["theta0-stock::duplicate"]["finish_reasons"]["length"], 1)
        # Verify raw projected fields retained exact native status/finish_reason/error strings
        p_audit = ms.parse_and_audit_assembly(data, self.schedule)
        proj = p_audit["projected_rows"]
        self.assertEqual((proj[0]["status"], proj[0]["finish_reason"]), ("ok", "length"))
        self.assertEqual((proj[1]["status"], proj[1]["error"]), ("halted", "loop_guard_halted"))
        self.assertEqual((proj[6]["status"], proj[6]["error"]), ("error", "cuda_oom_synthetic"))
        self.assertEqual((proj[7]["status"], proj[7]["error"]), ("halted", "repeat_guard_halted"))

    def test_04_cohort_membership_ordering_framing_and_phase_refusals(self):
        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        lines = data.splitlines(keepends=True)

        # Helper to load coordinator transport directly to confirm both reject invalid cohorts
        spec = importlib.util.spec_from_file_location("coord_t", str(COORD_TRANSPORT))
        ct = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ct)

        # 1. Missing cell (drop last H row)
        missing = b"".join(lines[:-1])
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(missing, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(missing, self.schedule)

        # 2. Extra / duplicate cell (append copy of last H row)
        extra = data + lines[-1]
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(extra, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(extra, self.schedule)

        # 3. Prefix reordering inside Segment 0 (swap cells 0 and 1, updating segment header raw sha)
        swapped_sched_0 = list(self.schedule)
        swapped_sched_0[0], swapped_sched_0[1] = swapped_sched_0[1], swapped_sched_0[0]
        bad_prefix, _ = build_assembled_stream(swapped_sched_0, self.truth, [(0, 6), (6, 36)])
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_prefix, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(bad_prefix, self.schedule)

        # 4. Suffix reordering inside Segment 1 (swap cells 6 and 7)
        swapped_sched_1 = list(self.schedule)
        swapped_sched_1[6], swapped_sched_1[7] = swapped_sched_1[7], swapped_sched_1[6]
        bad_suffix, _ = build_assembled_stream(swapped_sched_1, self.truth, [(0, 6), (6, 36)])
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_suffix, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(bad_suffix, self.schedule)

        # 5. Cyclic reordering across segments (rotate schedule by 1)
        cycled_sched = self.schedule[1:] + self.schedule[:1]
        bad_cycle, _ = build_assembled_stream(cycled_sched, self.truth, [(0, 6), (6, 36)])
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_cycle, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(bad_cycle, self.schedule)

        # 6. Changed membership: unknown page_id
        bad_mem_data, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, page_id="hp_000000000000") if g == 10 else r,
        )
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_mem_data, self.schedule)
        with self.assertRaises(ValueError):
            ct.prepare(bad_mem_data, self.schedule)

        # 7. Changed membership: mismatched image_sha256 against committed pages
        bad_img_data, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, image_sha256="0" * 64) if g == 0 else r,
        )
        page_shas = {pid: p["image_sha256"] for pid, p in self.truth["pages"].items()}
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_img_data, self.schedule, expected_page_sha256s=page_shas)

        # 8. Torn trailing newline
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(data[:-1], self.schedule)

        # 9. Freeze receipt SHA-256 mismatch & line-count mismatch
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(data, self.schedule, freeze_doc={"stream_sha256": "0" * 64, "lines": meta["lines"]})
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(data, self.schedule, freeze_doc={"stream_sha256": meta["stream_sha256"], "lines": meta["lines"] + 1})

        # 10. Phase leakage (predict-resume inside Segment 0) & recheck row injected
        bad_phase, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, phase="predict-resume") if g == 2 else r,
        )
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_phase, self.schedule)

        bad_rc_inj, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, phase="recheck", label="RC") if g == 2 else r,
        )
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_rc_inj, self.schedule)

        # 11. Corrupted wp49-raw/2 built-in raw_text_sha256 / token_ids_sha256
        bad_txt_sha, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, raw_text_sha256="f" * 64) if g == 15 else r,
        )
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(bad_txt_sha, self.schedule)

    def test_05_alternate_checkpoint_and_provenance_refusals(self):
        # 1. Alternate fitted sidecar SHA across entire stream
        alt_sha = "1" * 64
        data_alt, meta_alt = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)], fitted_sha=alt_sha)
        with self.assertRaises(ValueError):
            ms.score_multisegment_primary(
                self.truth, data_alt, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False
            )

        # 2. Mixed fitted sidecar SHA between Seg 0 and Seg 1
        data_mix, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, checkpoint_sha256=alt_sha) if (s == 1 and r["checkpoint"] == "fitted") else r,
        )
        with self.assertRaises(ValueError):
            ms.score_multisegment_primary(
                self.truth, data_mix, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False
            )

        # 3. Non-null checkpoint_sha256 on theta0-stock
        data_t0, _ = build_assembled_stream(
            self.schedule, self.truth, [(0, 6), (6, 36)],
            row_mutator=lambda s, g, r: dict(r, checkpoint_sha256=FITTED_SHA) if r["checkpoint"] == "theta0-stock" else r,
        )
        with self.assertRaises(ValueError):
            ms.score_multisegment_primary(
                self.truth, data_t0, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False
            )

        # 4. Segment 0 and Segment 1 provenance gate refusals
        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        with tempfile.TemporaryDirectory(prefix="wp49_ms_t05_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            prov = write_synthetic_provenance_files(root, meta)

            # 4a. Seg 0 pre-continuation-checks with only 17 matching model objects
            bad_pc = root / "bad_pc.json"
            pc_doc = json.loads(prov["seg0_pc"].read_text(encoding="utf-8"))
            pc_doc["model_objects_matching"] = 17
            bad_pc.write_text(json.dumps(pc_doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA,
                    seg0_worker_identity_json=prov["seg0_wi"], seg0_pre_continuation_checks_json=bad_pc,
                    resumed_segment_specs=[{"worker_json": prov["res_wrk"], "supervisor_json": prov["res_sup"]}],
                )

            # 4b. Seg 0 worker-identity with wrong HF_HUB_OFFLINE
            bad_wi = root / "bad_wi.json"
            wi_doc = json.loads(prov["seg0_wi"].read_text(encoding="utf-8"))
            wi_doc["env"]["HF_HUB_OFFLINE"] = "0"
            bad_wi.write_text(json.dumps(wi_doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA,
                    seg0_worker_identity_json=bad_wi, seg0_pre_continuation_checks_json=prov["seg0_pc"],
                    resumed_segment_specs=[{"worker_json": prov["res_wrk"], "supervisor_json": prov["res_sup"]}],
                )

            # 4c. Seg 1 worker.json missing 18th postflight object
            bad_wrk = root / "bad_wrk.json"
            w_doc = json.loads(prov["res_wrk"].read_text(encoding="utf-8"))
            w_doc["postflight"]["model_objects_unchanged"] = 17
            bad_wrk.write_text(json.dumps(w_doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA,
                    seg0_worker_identity_json=prov["seg0_wi"], seg0_pre_continuation_checks_json=prov["seg0_pc"],
                    resumed_segment_specs=[{"worker_json": bad_wrk, "supervisor_json": prov["res_sup"]}],
                )

            # 4d. Seg 1 supervisor.json with non-zero exit code
            bad_sup = root / "bad_sup.json"
            s_doc = json.loads(prov["res_sup"].read_text(encoding="utf-8"))
            s_doc["exit_code"] = 1
            bad_sup.write_text(json.dumps(s_doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA,
                    seg0_worker_identity_json=prov["seg0_wi"], seg0_pre_continuation_checks_json=prov["seg0_pc"],
                    resumed_segment_specs=[{"worker_json": prov["res_wrk"], "supervisor_json": bad_sup}],
                )

    def test_06_warmup_and_event_boundary_refusals(self):
        data, _ = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        lines = [json.loads(x) for x in data.splitlines()]

        def rebuild_with_seg0_raw(raw_objs, event_obj=None, seg0_head_overrides=None):
            seg0_head = dict(lines[0])
            raw_blob = b"".join(encode_line(r) for r in raw_objs)
            seg0_head["raw_sha256"] = sha256_bytes(raw_blob)
            seg0_head["raw_bytes"] = len(raw_blob)
            seg0_head["rows"] = len(raw_objs)
            if seg0_head_overrides:
                seg0_head.update(seg0_head_overrides)
            ev = event_obj if event_obj is not None else lines[8]
            tail = b"".join(encode_line(x) for x in lines[9:])
            return encode_line(seg0_head) + raw_blob + encode_line(ev) + tail

        # 1. Warmup on held-out page instead of T2-p0
        seg0_raw = [dict(x) for x in lines[1:8]]
        seg0_raw[0]["page_id"] = REAL_PAGES[0]
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(rebuild_with_seg0_raw(seg0_raw), self.schedule)

        # 2. Warmup with warm=True
        seg0_raw2 = [dict(x) for x in lines[1:8]]
        seg0_raw2[0]["warm"] = True
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(rebuild_with_seg0_raw(seg0_raw2), self.schedule)

        # 3. Charge event with wrong segment number
        bad_ev = dict(lines[8], segment=1)
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(rebuild_with_seg0_raw(lines[1:8], event_obj=bad_ev), self.schedule)

        # 4. Charge event placed mid-segment before raw rows
        reordered = b"".join(encode_line(x) for x in [lines[0], lines[8], *lines[1:8], *lines[9:]])
        with self.assertRaises(ValueError):
            ms.parse_and_audit_assembly(reordered, self.schedule)

    def test_07_cross_process_parity_drift_isolated_from_same_process_stratum(self):
        # Introduce a token/text difference ONLY on page 1 (hp_33b72c98812c) between Seg 0 stock and Seg 1 duplicate,
        # while same-process pages 4-6 maintain 100% bitwise stock==duplicate parity!
        def drift_page1(seg_idx, gpos, row):
            if seg_idx == 1 and row["page_id"] == REAL_PAGES[0] and row["checkpoint"] == "theta0-stock" and row["arm"] == "duplicate":
                row["raw_text"] = make_ocr_text("DRIFTED-REF", "WRONG-AMT")
                row["raw_text_sha256"] = sha256_bytes(row["raw_text"].encode("utf-8"))
                row["token_ids"] = [999, 888, 777, 1]
                row["token_ids_sha256"] = sha256_bytes(json.dumps(row["token_ids"], separators=(",", ":")).encode("utf-8"))
            return row

        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)], row_mutator=drift_page1)
        out = ms.score_multisegment_primary(
            self.truth, data, self.schedule,
            freeze_doc={"stream_sha256": meta["stream_sha256"], "lines": meta["lines"]},
            expected_fitted_sha256=FITTED_SHA,
            require_provenance=False,
        )
        # Pooled parity fails on theta0-stock (normative!), while Delta_train_stock remains independent
        self.assertFalse(out["primary_pooled_r4"]["score"]["parity_checks"]["theta0-stock"]["passed"])
        self.assertTrue(out["primary_pooled_r4"]["score"]["parity_checks"]["fitted"]["passed"])
        self.assertTrue(out["primary_pooled_r4"]["stock_train_contrast_independent_of_depth"])

        # Cross-process stratum (pages 1-3) fails theta0-stock parity, while same-process stratum (pages 4-6) PASSES!
        strata = out["process_boundary_stratification"]["strata"]
        self.assertFalse(strata["cross_process_stock_vs_depth"]["normative_v1_1_score"]["parity_checks"]["theta0-stock"]["passed"])
        self.assertTrue(strata["same_process_all_arms"]["normative_v1_1_score"]["parity_checks"]["theta0-stock"]["passed"])
        self.assertTrue(strata["same_process_all_arms"]["normative_v1_1_score"]["parity_checks"]["fitted"]["passed"])

        # Pair-level record pinpoints exact cross-process mismatch on hp_33b72c98812c|theta0-stock
        p1_t0 = next(
            r for r in out["process_boundary_stratification"]["page_checkpoint_pairs"]
            if r["page_id"] == REAL_PAGES[0] and r["checkpoint"] == "theta0-stock"
        )
        self.assertTrue(p1_t0["stock_vs_duplicate"]["crosses_process_boundary"])
        self.assertFalse(p1_t0["stock_vs_duplicate"]["raw_text_sha256_equal"])
        self.assertFalse(p1_t0["stock_vs_duplicate"]["token_ids_sha256_equal"])
        self.assertFalse(p1_t0["stock_vs_duplicate"]["field_outcomes_equal"])
        self.assertEqual(p1_t0["stock_vs_duplicate"]["codes_a"], {"Reference": "C", "Amount": "X"})
        self.assertEqual(p1_t0["stock_vs_duplicate"]["codes_b"], {"Reference": "X", "Amount": "X"})

    def test_08_independent_hardware_recheck_all_and_stock_and_refusals(self):
        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        with tempfile.TemporaryDirectory(prefix="wp49_ms_t08_", dir=SCRATCH_ROOT) as td:
            prov = write_synthetic_provenance_files(Path(td), meta, seg1_cold_load_s=14.25, recheck_cold_load_s=13.75)

            # 1. Full scope=all recheck on page 1 matching Seg 0 stock & passing same-process parity inside recheck
            rc_all = build_recheck_stream(self.truth, REAL_PAGES[0], scope="all")
            out_all = ms.score_multisegment_primary(
                self.truth, data, self.schedule,
                freeze_doc={"stream_sha256": meta["stream_sha256"], "lines": meta["lines"]},
                expected_fitted_sha256=FITTED_SHA,
                seg0_worker_identity_json=prov["seg0_wi"],
                seg0_pre_continuation_checks_json=prov["seg0_pc"],
                resumed_segment_specs=[{"worker_json": prov["res_wrk"], "supervisor_json": prov["res_sup"]}],
                stock_qual_json=prov["sq"],
                dev_depth_receipt=prov["dd"],
                dev_fitted_depth_receipt=prov["fdd"],
                recheck_bytes=rc_all,
                recheck_freeze_doc={"stream_sha256": sha256_bytes(rc_all), "lines": rc_all.count(b"\n")},
                recheck_worker_json=prov["rc_wrk"],
                recheck_supervisor_json=prov["rc_sup"],
            )
            rc = out_all["independent_recheck"]
            self.assertFalse(rc["counts_in_primary_estimate"])
            self.assertEqual(rc["page_id"], REAL_PAGES[0])
            self.assertEqual(rc["scope"], "all")
            self.assertTrue(rc["primary_vs_recheck_same_page"]["theta0-stock::stock"]["raw_text_sha256_equal"])
            self.assertTrue(rc["primary_vs_recheck_same_page"]["fitted::stock"]["raw_text_sha256_equal"])
            self.assertTrue(rc["within_recheck_same_process_stock_vs_duplicate"]["theta0-stock"]["raw_text_sha256_equal"])
            self.assertEqual(rc["recheck_r4_score"]["resource_receipts"]["worker"]["cold_load_s"], 13.75)

            # 2. Scope=stock recheck with deliberate Seg-0 vs recheck difference
            rc_stk = build_recheck_stream(
                self.truth, REAL_PAGES[0], scope="stock", stock_override_text=make_ocr_text("DIFF-REF", "WRONG-AMT")
            )
            out_stk = ms.score_multisegment_primary(
                self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False,
                recheck_bytes=rc_stk, recheck_freeze_doc={"stream_sha256": sha256_bytes(rc_stk), "lines": rc_stk.count(b"\n")},
            )
            self.assertEqual(out_stk["independent_recheck"]["scope"], "stock")
            self.assertFalse(out_stk["independent_recheck"]["primary_vs_recheck_same_page"]["theta0-stock::stock"]["raw_text_sha256_equal"])

            # 3. Refusals: wrong page (2nd page), wrong label ('H'), freeze mismatch
            rc_p2 = build_recheck_stream(self.truth, REAL_PAGES[1], scope="stock")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False, recheck_bytes=rc_p2
                )
            rc_bad_lbl = build_recheck_stream(self.truth, REAL_PAGES[0], scope="stock", label="H")
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False, recheck_bytes=rc_bad_lbl
                )
            with self.assertRaises(ValueError):
                ms.score_multisegment_primary(
                    self.truth, data, self.schedule, expected_fitted_sha256=FITTED_SHA, require_provenance=False,
                    recheck_bytes=rc_all, recheck_freeze_doc={"stream_sha256": "0" * 64, "lines": 7},
                )

    def test_09_frozen_cli_end_to_end_and_exclusive_create(self):
        data, meta = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 36)])
        rc_all = build_recheck_stream(self.truth, REAL_PAGES[0], scope="all")
        with tempfile.TemporaryDirectory(prefix="wp49_ms_t09_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            prov = write_synthetic_provenance_files(root, meta)
            p_asm = root / "restored-predict.jsonl"
            p_asm.write_bytes(data)
            p_frz = root / "combined-freeze.json"
            p_frz.write_text(json.dumps({"stream_sha256": meta["stream_sha256"], "lines": meta["lines"]}), encoding="utf-8")
            p_truth = root / "synthetic-truth.json"
            p_truth.write_text(json.dumps(self.truth), encoding="utf-8")
            p_rc = root / "recheck.jsonl"
            p_rc.write_bytes(rc_all)
            p_rc_frz = root / "recheck-freeze.json"
            p_rc_frz.write_text(json.dumps({"stream_sha256": sha256_bytes(rc_all), "lines": rc_all.count(b"\n")}), encoding="utf-8")
            p_out = root / "scored-multiseg.json"

            cmd = [
                sys.executable, "-B", "-s", str(HERE / "score_heldout_path_multiseg.py"),
                "--assembly", str(p_asm),
                "--schedule", str(REAL_SCHED_FILE),
                "--freeze", str(p_frz),
                "--truth", str(p_truth),
                "--transport-script", str(COORD_TRANSPORT),
                "--expected-fitted-sha256", FITTED_SHA,
                "--seg0-worker-identity", str(prov["seg0_wi"]),
                "--seg0-pre-continuation-checks", str(prov["seg0_pc"]),
                "--seg0-outer-receipt", str(prov["seg0_orc"]),
                "--seg0-interrupted-origin", str(prov["seg0_io"]),
                "--resume-worker-json", str(prov["res_wrk"]),
                "--resume-supervisor-json", str(prov["res_sup"]),
                "--resume-call-starts", str(prov["res_starts"]),
                "--stock-qual-json", str(prov["sq"]),
                "--dev-depth-receipt", str(prov["dd"]),
                "--dev-fitted-depth-receipt", str(prov["fdd"]),
                "--recheck-predictions", str(p_rc),
                "--recheck-freeze", str(p_rc_frz),
                "--recheck-worker-json", str(prov["rc_wrk"]),
                "--recheck-supervisor-json", str(prov["rc_sup"]),
                "--out", str(p_out),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            summary = json.loads(res.stdout)
            self.assertEqual(summary["status"], "SCORED_MULTISEG")
            self.assertEqual(summary["primary_h_rows"], 36)
            self.assertEqual(summary["excluded_warmups"], 2)
            self.assertEqual(summary["charge_events"], 1)
            self.assertTrue(summary["all_segments_provenance_verified"])
            self.assertTrue(summary["transport_reconciled"])
            self.assertEqual(summary["cross_process_pairs_count"], 6)
            self.assertEqual(summary["same_process_pairs_count"], 6)
            self.assertTrue(summary["recheck_evaluated"])

            # Exclusive create refuses overwriting existing --out without --overwrite
            res2 = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("FileExistsError", res2.stderr)

    def test_10_real_seg0_control_receipts_and_multiresume_cli(self):
        # Verify audit_segment0_provenance against REAL control-only Segment 0 origin files (zero outcomes/truth!)
        seg0_real_header = {
            "segment": 0,
            "run": "predict-01",
            "phase": "predict",
            "raw_sha256": "f22859693c279ab80a5746a9200b5f590b6f7b7235f0ea5878d1b916bf5d7f69",
            "raw_bytes": 41093,
            "rows": 7,
            "h_rows": 6,
            "measured": {"outer_elapsed_s": 409.0780000000086},
            "receipts_status_in_header": "absent (outer job stop)",
        }
        s0_real = ms.audit_segment0_provenance(
            seg0_real_header,
            worker_identity_json=INPUTS / "interrupt-worker-identity.json",
            pre_continuation_checks_json=INPUTS / "recovery-supervision" / "pre-continuation-checks.json",
            outer_receipt_json=INPUTS / "interrupt-receipt.json",
            interrupted_origin_json=INPUTS / "recovery-supervision" / "interrupted-origin.json",
            require_provenance=True,
        )
        self.assertTrue(s0_real["verified"])
        self.assertFalse(s0_real["has_inner_terminal_receipts"])
        self.assertIsNone(s0_real["inner_cold_load_s"])
        self.assertIsNone(s0_real["inner_postflight_verified"])
        self.assertEqual(s0_real["external_18_object_post_stop_check"]["model_objects_matching"], 18)

        # Verify public sealed-commitments.json page SHA-256 layout matches our schedule page IDs
        cm = json.loads((HERE / "sealed-commitments.json").read_text(encoding="utf-8"))
        c_pages = {p["id"]: p["image_sha256"] for p in cm["commitments"]["pages"]}
        self.assertEqual(sorted(c_pages.keys()), sorted(REAL_PAGES))
        self.assertTrue(all(len(v) == 64 for v in c_pages.values()))

        # Verify repeatable --resume-segment CLI flag for 3-segment multi-resume
        data3, meta3 = build_assembled_stream(self.schedule, self.truth, [(0, 6), (6, 16), (16, 36)])
        with tempfile.TemporaryDirectory(prefix="wp49_ms_t10_", dir=SCRATCH_ROOT) as td:
            root = Path(td)
            prov = write_synthetic_provenance_files(root, meta3)
            p_asm = root / "restored-3seg.jsonl"
            p_asm.write_bytes(data3)
            p_frz = root / "freeze-3seg.json"
            p_frz.write_text(json.dumps({"stream_sha256": meta3["stream_sha256"], "lines": meta3["lines"]}), encoding="utf-8")
            p_truth = root / "truth-3seg.json"
            p_truth.write_text(json.dumps(self.truth), encoding="utf-8")
            p_out = root / "out-3seg.json"
            cmd = [
                sys.executable, "-B", "-s", str(HERE / "score_heldout_path_multiseg.py"),
                "--assembly", str(p_asm),
                "--schedule", str(REAL_SCHED_FILE),
                "--freeze", str(p_frz),
                "--truth", str(p_truth),
                "--transport-script", str(COORD_TRANSPORT),
                "--expected-fitted-sha256", FITTED_SHA,
                "--seg0-worker-identity", str(prov["seg0_wi"]),
                "--seg0-pre-continuation-checks", str(prov["seg0_pc"]),
                "--resume-segment", "absent",
                "--resume-segment", f"worker={prov['res_wrk']};supervisor={prov['res_sup']};call_starts={prov['res_starts']}",
                "--out", str(p_out),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            summary = json.loads(res.stdout)
            self.assertEqual(summary["segments"], 3)
            self.assertTrue(summary["all_segments_provenance_verified"])
            self.assertTrue(summary["transport_reconciled"])


def emit_safe_checks_report() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestMultiSegAuditAndScoring)
    runner = unittest.TextTestRunner(verbosity=2)
    res = runner.run(suite)
    report = {
        "schema": "wp49-multiseg-scorer-checks/1",
        "reviewer": "eld-rd-reviewer",
        "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "python": sys.executable,
        "python_version": list(sys.version_info[:3]),
        "multiseg_wrapper_sha256": sha256_bytes((HERE / "score_heldout_path_multiseg.py").read_bytes()),
        "multiseg_test_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "immutable_normative_sha256s": {
            "scorer.py": sha256_bytes((HERE / "scorer.py").read_bytes()),
            "scorer_v1_1.py": sha256_bytes((HERE / "scorer_v1_1.py").read_bytes()),
            "score_heldout_path.py": sha256_bytes((HERE / "score_heldout_path.py").read_bytes()),
            "score_heldout_path_r4.py": sha256_bytes((HERE / "score_heldout_path_r4.py").read_bytes()),
        },
        "coordinator_transport_reconciled": {
            "commit": "a8ef25aa165811a3dc82b8c3f97ccf02be7b1acf",
            "primary_score_input_sha256": sha256_bytes(COORD_TRANSPORT.read_bytes()),
            "continuation_plan_freeze_sha256": sha256_bytes(CONT_FREEZE.read_bytes()),
        },
        "tests_run": res.testsRun,
        "failures": len(res.failures),
        "errors": len(res.errors),
        "all_passed": res.wasSuccessful(),
        "real_heldout_opened_or_scored": False,
    }
    CHECKS_OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    raise SystemExit(0 if res.wasSuccessful() else 1)


if __name__ == "__main__":
    if "--emit-report" in sys.argv:
        emit_safe_checks_report()
    else:
        unittest.main()
