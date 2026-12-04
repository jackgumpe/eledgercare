"""Independent synthetic control & dev-comparison test suite for WP-0049 scorer v1.1.

Strictly CPU-only, stdlib-only. Never reads sealed/truth.json, sealed PNGs, or partner scratch
(author/). Preserves immutable v1.0 (`docs/reviews/WP-0049/scorer.py`) and its 35 public controls
unchanged, verifies v1.1 against all 35 original controls plus 20+ new spatial/duplicate/adapter/
parity adversarial controls, and compares v1.0 vs v1.1 vs author's scorer on the 22 public
development/validation target transcripts rendered purely in memory.
"""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402
import test_scorer as orig_tests  # noqa: E402


def _make_native_raw_rec(
    page_id: str,
    raw_text: str | None,
    *,
    phase: str = "predict",
    label: str = "H",
    arm: str = "stock",
    checkpoint: str = "theta0-stock",
    checkpoint_sha256: str | None = None,
    image_sha256: str = "a" * 64,
    status: str = "ok",
    finish_reason: str | None = "stop",
    warm: bool = True,
    token_ids: list[int] | None = None,
    wall_s: float = 2.5,
    n_selected: int = 0,
    branch_equal_all: bool = True,
    one_entry_per_position: bool = True,
    alias_restored_all: bool = True,
    calls_identity: bool = True,
    rollbacks: int = 0,
    tamper_branch0: bool = False,
) -> dict[str, Any]:
    if token_ids is None and raw_text is not None:
        token_ids = [100 + (i % 50) for i in range(max(1, len(raw_text) // 4))]
    n_tok = len(token_ids) if token_ids is not None else None
    fwd_calls = (1 + n_tok) if n_tok is not None else None
    final_calls = fwd_calls if arm == "stock" or fwd_calls is None else fwd_calls + (n_selected if arm != "observe" else 0)
    rec: dict[str, Any] = {
        "schema": "wp49-raw/1",
        "phase": phase,
        "label": label,
        "page_id": page_id,
        "image": f"{page_id}.png",
        "image_sha256": image_sha256,
        "image_size": [2550, 3300],
        "arm": arm,
        "checkpoint": checkpoint,
        "checkpoint_sha256": checkpoint_sha256,
        "selector": None if arm == "stock" else "field-v1",
        "call_index": 1,
        "warm": warm,
        "kwargs": {"temperature": 0.0, "max_new_tokens": 1536},
        "status": status,
        "error": None if status != "error" else "RuntimeError('mock')",
        "finish_reason": finish_reason,
        "raw_text": raw_text,
        "token_ids": token_ids,
        "n_tokens": n_tok,
        "prompt_tokens": 290,
        "prompt_sha256": "p" * 64,
        "expected_pages": 1,
        "num_pages_out": 1 if raw_text else 0,
        "native_time_s": wall_s - 0.1,
        "native_prefill_s": 0.25,
        "wall_s": wall_s,
        "peak_allocated_bytes": 4_000_000_000,
        "peak_reserved_bytes": 5_000_000_000,
        "device_free_after": 10_000_000_000,
        "model_forward_calls": fwd_calls,
        "final_block_calls": final_calls,
        "final_block_basis": "derived from native loop source" if arm == "stock" else "counted by controller",
    }
    if arm != "stock":
        selected = []
        for idx in range(n_selected):
            entry = {"len": 300 + idx, "k": f"k{idx}", "v": f"v{idx}", "idx": f"i{idx}", "rope": [idx, 0]}
            b0 = dict(entry, k="TAMPERED") if (tamper_branch0 and idx == 0) else entry
            item: dict[str, Any] = {"k": idx + 1, "token_in": 42, "pos": 300 + idx, "committed": entry}
            if arm != "observe":
                item["branch0"] = b0
                item["branch_equal"] = (not tamper_branch0) and branch_equal_all
            selected.append(item)
        rec["depth"] = {
            "arm": arm,
            "selector": "field-v1",
            "final_block_calls": final_calls,
            "decode_calls": n_tok or 0,
            "prefills": 1,
            "n_selected": n_selected,
            "rollbacks": rollbacks,
            "selected": selected,
            "calls_identity": calls_identity,
            "branch_equal_all": branch_equal_all,
            "one_entry_per_position": one_entry_per_position,
            "alias_restored_all": alias_restored_all,
        }
    return rec


class TestV1_1PreservesAllOriginal35Controls(unittest.TestCase):
    """Run all 35 original v1.0 control tests cleanly against v1.1 extraction & scoring."""

    def test_all_35_original_tests_pass_under_v1_1_extraction_and_scoring(self) -> None:
        orig_ext = v1_0.extract_fields
        orig_score = v1_0.score_predictions
        v1_0.extract_fields = v1_1.extract_fields_v1_1
        v1_0.score_predictions = v1_1.score_predictions_v1_1
        try:
            suite = unittest.defaultTestLoader.loadTestsFromModule(orig_tests)
            buf = io.StringIO()
            res = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
            self.assertEqual(res.testsRun, 35)
            self.assertEqual(len(res.failures), 0, f"v1.1 regressions on original 35 tests: {res.failures}")
            self.assertEqual(len(res.errors), 0, f"v1.1 errors on original 35 tests: {res.errors}")
        finally:
            v1_0.extract_fields = orig_ext
            v1_0.score_predictions = orig_score


class TestV1_1BlockSpatialGeometry(unittest.TestCase):
    """New adversarial controls for native <BLOCK> spatial right/below/ambiguous/false-row layouts."""

    def test_2col_borderless_colonless_kv_table_binds_right(self) -> None:
        # Mirrors T2/T4 style colon-less 2-col layout where r_gap ~ 140 and b_gap ~ 20
        raw = (
            "<PAGE>"
            "<BLOCK>text[78, 180, 140, 192]<FORK>Date\n"
            "<BLOCK>text[298, 180, 410, 192]<FORK>2026-04-12\n"
            "<BLOCK>text[78, 212, 180, 224]<FORK>Reference\n"
            "<BLOCK>text[298, 212, 355, 224]<FORK>0047\n"
            "<BLOCK>text[78, 244, 145, 256]<FORK>Batch\n"
            "<BLOCK>text[298, 244, 355, 256]<FORK>8812\n"
            "<BLOCK>text[78, 276, 165, 288]<FORK>Amount\n"
            "<BLOCK>text[298, 276, 385, 288]<FORK>$1,250.00\n"
            "<BLOCK>text[78, 308, 150, 320]<FORK>Status\n"
            "<BLOCK>text[298, 308, 370, 320]<FORK>Settled"
        )
        # Preserve v1.0 failure on colon-less 2-col wide-gutter layout
        r_old = v1_0.extract_fields(raw)
        self.assertNotEqual(r_old["Reference"]["extracted"], "0047")
        # v1.1 cleanly resolves horizontal KV stack
        r_new = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r_new["Reference"]["decision"], "post")
        self.assertEqual(r_new["Reference"]["extracted"], "0047")
        self.assertEqual(r_new["Reference"]["mechanisms"], ["block_spatial_right"])
        self.assertEqual(r_new["Amount"]["decision"], "post")
        self.assertEqual(r_new["Amount"]["extracted"], "$1,250.00")
        self.assertEqual(r_new["Amount"]["mechanisms"], ["block_spatial_right"])

    def test_2col_colonless_corrupted_nondigit_value_still_binds_as_wrong_X(self) -> None:
        # Must bind corrupted alphabetic value "N/A" (not hunt for a numeric value!)
        raw = (
            "<PAGE>"
            "<BLOCK>text[78, 180, 140, 192]<FORK>Date\n"
            "<BLOCK>text[298, 180, 410, 192]<FORK>2026-04-12\n"
            "<BLOCK>text[78, 212, 180, 224]<FORK>Reference\n"
            "<BLOCK>text[298, 212, 340, 224]<FORK>N/A\n"
            "<BLOCK>text[78, 244, 145, 256]<FORK>Batch\n"
            "<BLOCK>text[298, 244, 355, 256]<FORK>8812\n"
            "<BLOCK>text[78, 276, 165, 288]<FORK>Amount\n"
            "<BLOCK>text[298, 276, 385, 288]<FORK>PENDING"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "post")
        self.assertEqual(r["Reference"]["extracted"], "N/A")
        self.assertEqual(r["Amount"]["decision"], "post")
        self.assertEqual(r["Amount"]["extracted"], "PENDING")
        # Scored against literal truth -> both Critical Wrong (X)
        rec = orig_tests._make_rec("P", raw)
        o_ref = v1_0.classify_field_outcome(rec, r["Reference"], "0047")
        o_amt = v1_0.classify_field_outcome(rec, r["Amount"], "$12.50")
        self.assertEqual(o_ref["outcome"], "X")
        self.assertEqual(o_amt["outcome"], "X")

    def test_wide_gap_last_row_above_distant_footer_binds_right(self) -> None:
        # Exact T3-p0 geometry: lh=11, r_gap=128, footer b_gap=68 spanning into vr.x1
        raw = (
            "<PAGE>"
            "<BLOCK>text[85, 272, 154, 283]<FORK>Amount:\n"
            "<BLOCK>text[282, 272, 361, 285]<FORK>$842.05\n"
            "<BLOCK>text[78, 351, 330, 360]<FORK>Retain this record for your files.\n"
            "<BLOCK>text[85, 200, 175, 211]<FORK>Reference:\n"
            "<BLOCK>text[282, 200, 340, 211]<FORK>0009"
        )
        r_old = v1_0.extract_fields(raw)
        self.assertEqual(r_old["Amount"]["decision"], "abstain")
        self.assertEqual(r_old["Amount"]["reason"], "ambiguous_spatial_pair")
        r_new = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r_new["Amount"]["decision"], "post")
        self.assertEqual(r_new["Amount"]["extracted"], "$842.05")
        self.assertEqual(r_new["Reference"]["extracted"], "0009")

    def test_2row_header_strip_blocks_bind_below(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 180, 215]<FORK>Reference\n"
            "<BLOCK>text[320, 200, 390, 215]<FORK>Status\n"
            "<BLOCK>text[520, 200, 610, 215]<FORK>Amount\n"
            "<BLOCK>text[80, 226, 150, 241]<FORK>0417\n"
            "<BLOCK>text[320, 226, 400, 241]<FORK>Settled\n"
            "<BLOCK>text[520, 226, 620, 241]<FORK>$75.00"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "post")
        self.assertEqual(r["Reference"]["extracted"], "0417")
        self.assertEqual(r["Reference"]["mechanisms"], ["block_spatial_below"])
        self.assertEqual(r["Amount"]["decision"], "post")
        self.assertEqual(r["Amount"]["extracted"], "$75.00")
        self.assertEqual(r["Amount"]["mechanisms"], ["block_spatial_below"])

    def test_2x2_stacked_card_grid_binds_below(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 180, 215]<FORK>Reference\n"
            "<BLOCK>text[80, 220, 150, 236]<FORK>0123\n"
            "<BLOCK>text[320, 200, 390, 215]<FORK>Date\n"
            "<BLOCK>text[320, 220, 440, 236]<FORK>2026-04-01\n"
            "<BLOCK>text[80, 285, 175, 300]<FORK>Account\n"
            "<BLOCK>text[80, 305, 190, 321]<FORK>ACCT-99102\n"
            "<BLOCK>text[320, 285, 410, 300]<FORK>Amount\n"
            "<BLOCK>text[320, 305, 420, 321]<FORK>$19.25"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "post")
        self.assertEqual(r["Reference"]["extracted"], "0123")
        self.assertEqual(r["Reference"]["mechanisms"], ["block_spatial_below"])
        self.assertEqual(r["Amount"]["decision"], "post")
        self.assertEqual(r["Amount"]["extracted"], "$19.25")
        self.assertEqual(r["Amount"]["mechanisms"], ["block_spatial_below"])

    def test_multirow_vertical_block_table_abstains(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 180, 214]<FORK>Reference\n"
            "<BLOCK>text[300, 200, 390, 214]<FORK>Amount\n"
            "<BLOCK>text[80, 226, 150, 240]<FORK>0417\n"
            "<BLOCK>text[300, 226, 390, 240]<FORK>$10.00\n"
            "<BLOCK>text[80, 252, 150, 266]<FORK>9912\n"
            "<BLOCK>text[300, 252, 390, 266]<FORK>$20.00"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "abstain")
        self.assertEqual(r["Reference"]["reason"], "ambiguous_multi_row_column")
        self.assertEqual(r["Amount"]["decision"], "abstain")
        self.assertEqual(r["Amount"]["reason"], "ambiguous_multi_row_column")

    def test_symmetric_2x2_numeric_and_text_grids_abstain(self) -> None:
        raw_num = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 180, 215]<FORK>Reference\n"
            "<BLOCK>text[260, 200, 320, 215]<FORK>1234\n"
            "<BLOCK>text[80, 226, 140, 241]<FORK>5678\n"
            "<BLOCK>text[260, 226, 320, 241]<FORK>9012"
        )
        rn = v1_1.extract_fields_v1_1(raw_num)
        self.assertEqual(rn["Reference"]["decision"], "abstain")
        self.assertEqual(rn["Reference"]["reason"], "ambiguous_spatial_pair")

        raw_txt = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 180, 215]<FORK>Reference\n"
            "<BLOCK>text[260, 200, 320, 215]<FORK>Alpha\n"
            "<BLOCK>text[80, 226, 140, 241]<FORK>Beta\n"
            "<BLOCK>text[260, 226, 320, 241]<FORK>Gamma"
        )
        rt = v1_1.extract_fields_v1_1(raw_txt)
        self.assertEqual(rt["Reference"]["decision"], "abstain")
        self.assertEqual(rt["Reference"]["reason"], "ambiguous_spatial_pair")

    def test_missing_value_does_not_jump_to_right_column_label(self) -> None:
        # Wide column jump (r_gap = 341 > 280)
        raw_wide = (
            "<PAGE>"
            "<BLOCK>text[78, 212, 180, 224]<FORK>Reference\n"
            "<BLOCK>text[521, 212, 570, 224]<FORK>Date\n"
            "<BLOCK>text[718, 212, 820, 224]<FORK>2026-04-12"
        )
        rw = v1_1.extract_fields_v1_1(raw_wide)
        self.assertEqual(rw["Reference"]["decision"], "abstain")
        self.assertEqual(rw["Reference"]["reason"], "label_without_value")

        # Narrower column jump (r_gap = 210 > 180, while Date -> 2026-04-12 is only 80 and aligned with right column)
        raw_mid = (
            "<PAGE>"
            "<BLOCK>text[78, 180, 150, 192]<FORK>Clerk\n"
            "<BLOCK>text[200, 180, 280, 192]<FORK>A. Smith\n"
            "<BLOCK>text[390, 180, 450, 192]<FORK>Batch\n"
            "<BLOCK>text[530, 180, 590, 192]<FORK>1001\n"
            "<BLOCK>text[78, 212, 180, 224]<FORK>Reference\n"
            "<BLOCK>text[390, 212, 440, 224]<FORK>Date\n"
            "<BLOCK>text[530, 212, 640, 224]<FORK>2026-04-12"
        )
        rm = v1_1.extract_fields_v1_1(raw_mid)
        self.assertEqual(rm["Reference"]["decision"], "abstain")
        self.assertEqual(rm["Reference"]["reason"], "label_without_value")

    def test_value_to_left_of_label_never_binds(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 150, 214]<FORK>0417\n"
            "<BLOCK>text[200, 200, 300, 214]<FORK>Reference"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "abstain")
        self.assertEqual(r["Reference"]["reason"], "label_without_value")

    def test_duplicate_identical_labels_strictly_abstain_in_all_modes(self) -> None:
        for raw in (
            "Reference: 0123\nReference: 0123\nAmount: $45.67",
            "<table><tr><td>Reference</td><td>0123</td></tr><tr><td>Reference</td><td>0123</td></tr><tr><td>Amount</td><td>$45.67</td></tr></table>",
            "<PAGE><BLOCK>text[80, 100, 170, 114]<FORK>Reference:\n<BLOCK>text[240, 100, 300, 114]<FORK>0123\n"
            "<BLOCK>text[80, 200, 170, 214]<FORK>Reference:\n<BLOCK>text[240, 200, 300, 214]<FORK>0123\n"
            "<BLOCK>text[80, 300, 170, 314]<FORK>Amount:\n<BLOCK>text[240, 300, 310, 314]<FORK>$45.67",
        ):
            r = v1_1.extract_fields_v1_1(raw)
            self.assertEqual(r["Reference"]["decision"], "abstain")
            self.assertEqual(r["Reference"]["reason"], "duplicate_label")
            self.assertEqual(r["Amount"]["decision"], "post")
            self.assertEqual(r["Amount"]["extracted"], "$45.67")

    def test_shared_value_cross_field_collision_abstains_both(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[80, 200, 170, 214]<FORK>Reference:\n"
            "<BLOCK>text[220, 175, 310, 189]<FORK>Amount:\n"
            "<BLOCK>text[220, 200, 300, 214]<FORK>0417"
        )
        r = v1_1.extract_fields_v1_1(raw)
        self.assertEqual(r["Reference"]["decision"], "abstain")
        self.assertEqual(r["Reference"]["reason"], "shared_value_collision")
        self.assertEqual(r["Amount"]["decision"], "abstain")
        self.assertEqual(r["Amount"]["reason"], "shared_value_collision")


class TestV1_1NativeRawAdapterAndParity(unittest.TestCase):
    """Test native wp49-raw/1 ingestion, warm-up filtering, worker.json cold load, and strict non-vacuous parity."""

    def _truth_2pages(self) -> dict[str, Any]:
        return {
            "pages": {
                "P1": {"image_sha256": "1" * 64, "fields": {"Reference": "0047", "Amount": "$12.50"}},
                "P2": {"image_sha256": "2" * 64, "fields": {"Reference": "9102", "Amount": "$1,234.00"}},
            }
        }

    def test_end_to_end_native_raw_scoring_and_nonvacuous_parity(self) -> None:
        truth = self._truth_2pages()
        ok1 = "<PAGE><BLOCK>text[78,200,175,212]<FORK>Reference:\n<BLOCK>text[280,200,340,212]<FORK>0047\n<BLOCK>text[78,230,155,242]<FORK>Amount:\n<BLOCK>text[280,230,360,242]<FORK>$12.50"
        ok2 = "<PAGE><BLOCK>text[78,200,175,212]<FORK>Reference:\n<BLOCK>text[280,200,340,212]<FORK>9102\n<BLOCK>text[78,230,155,242]<FORK>Amount:\n<BLOCK>text[280,230,375,242]<FORK>$1,234.00"
        wrong2 = "<PAGE><BLOCK>text[78,200,175,212]<FORK>Reference:\n<BLOCK>text[280,200,340,212]<FORK>9103\n<BLOCK>text[78,230,155,242]<FORK>Amount:\n<BLOCK>text[280,230,375,242]<FORK>$1,234.00"

        recs = [
            # Excluded warmup on T2-p0
            _make_native_raw_rec("T2-p0", ok1, warm=False, label="warmup", image_sha256="9" * 64),
            # theta0-stock: P1 ok, P2 wrong Ref -> X
            _make_native_raw_rec("P1", ok1, arm="stock", checkpoint="theta0-stock", image_sha256="1" * 64),
            _make_native_raw_rec("P2", wrong2, arm="stock", checkpoint="theta0-stock", image_sha256="2" * 64),
            _make_native_raw_rec("P1", ok1, arm="duplicate", checkpoint="theta0-stock", image_sha256="1" * 64, n_selected=3),
            _make_native_raw_rec("P2", wrong2, arm="duplicate", checkpoint="theta0-stock", image_sha256="2" * 64, n_selected=2),
            _make_native_raw_rec("P1", ok1, arm="repeat", checkpoint="theta0-stock", image_sha256="1" * 64, n_selected=3),
            _make_native_raw_rec("P2", ok2, arm="repeat", checkpoint="theta0-stock", image_sha256="2" * 64, n_selected=2),
            # fitted: P1 ok, P2 length truncation -> Fl
            _make_native_raw_rec("P1", ok1, arm="stock", checkpoint="fitted", checkpoint_sha256="f" * 64, image_sha256="1" * 64),
            _make_native_raw_rec("P2", ok2, arm="stock", checkpoint="fitted", checkpoint_sha256="f" * 64, image_sha256="2" * 64, status="length", finish_reason="length"),
        ]
        res = v1_1.score_predictions_v1_1(truth, recs, phase_filter="heldout", cold_load_s=14.2)
        self.assertEqual(res["schema"], "wp49-independent-score/1.1")
        self.assertEqual(res["warmups_excluded"], 1)
        self.assertEqual(res["frozen_checkpoint_name"], "theta0-stock")
        self.assertEqual(res["fitted_checkpoint_name"], "fitted")
        self.assertEqual(res["arms"]["theta0-stock::stock"]["counts"], {"C": 3, "X": 1, "A": 0, "Fl": 0})
        self.assertEqual(res["arms"]["theta0-stock::stock"]["resources"]["cold_load_s_values"], [14.2])
        self.assertEqual(res["arms"]["fitted::stock"]["counts"], {"C": 2, "X": 0, "A": 0, "Fl": 2})
        # Parity passed and non-vacuous
        par = res["parity_checks"]["theta0-stock"]
        self.assertTrue(par["passed"])
        self.assertTrue(par["nonzero_selected_positions"])
        self.assertTrue(par["repeat_efficacy_admissible"])
        self.assertTrue(res["contrasts"]["Delta_rep_frozen"]["parity_admissible"])
        self.assertEqual(res["contrasts"]["Delta_rep_frozen"]["paired_fields"]["recovered"], 1)

    def test_vacuous_zero_selected_blocks_repeat_admissibility(self) -> None:
        truth = self._truth_2pages()
        ok1 = "Reference: 0047\nAmount: $12.50"
        ok2 = "Reference: 9102\nAmount: $1,234.00"
        recs = [
            _make_native_raw_rec("P1", ok1, arm="stock", image_sha256="1" * 64),
            _make_native_raw_rec("P2", ok2, arm="stock", image_sha256="2" * 64),
            _make_native_raw_rec("P1", ok1, arm="duplicate", image_sha256="1" * 64, n_selected=0),
            _make_native_raw_rec("P2", ok2, arm="duplicate", image_sha256="2" * 64, n_selected=0),
            _make_native_raw_rec("P1", ok1, arm="repeat", image_sha256="1" * 64, n_selected=0),
            _make_native_raw_rec("P2", ok2, arm="repeat", image_sha256="2" * 64, n_selected=0),
        ]
        res = v1_1.score_predictions_v1_1(truth, recs, phase_filter="heldout")
        par = res["parity_checks"]["theta0-stock"]
        self.assertFalse(par["nonzero_selected_positions"])
        self.assertFalse(par["repeat_efficacy_admissible"])
        self.assertFalse(res["contrasts"]["Delta_rep_frozen"]["parity_admissible"])

    def test_controller_invariant_defects_fail_parity(self) -> None:
        truth = {"pages": {"P1": {"image_sha256": "1" * 64, "fields": {"Reference": "0047", "Amount": "$12.50"}}}}
        ok1 = "Reference: 0047\nAmount: $12.50"
        for defect_kw in (
            {"branch_equal_all": False},
            {"one_entry_per_position": False},
            {"alias_restored_all": False},
            {"calls_identity": False},
            {"rollbacks": 1},
            {"tamper_branch0": True},
        ):
            recs = [
                _make_native_raw_rec("P1", ok1, arm="stock", image_sha256="1" * 64),
                _make_native_raw_rec("P1", ok1, arm="duplicate", image_sha256="1" * 64, n_selected=2, **defect_kw),
            ]
            res = v1_1.score_predictions_v1_1(truth, recs, phase_filter="heldout")
            self.assertFalse(res["parity_checks"]["theta0-stock"]["passed"], f"Defect {defect_kw} must fail parity")
            self.assertFalse(res["parity_checks"]["theta0-stock"]["repeat_efficacy_admissible"])

    def test_cli_score_with_worker_json(self) -> None:
        truth = {"pages": {"P1": {"image_sha256": "1" * 64, "fields": {"Reference": "0047", "Amount": "$12.50"}}}}
        rec = _make_native_raw_rec("P1", "Reference: 0047\nAmount: $12.50", arm="stock", image_sha256="1" * 64)
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            tp = tdp / "truth.json"
            pp = tdp / "raw.jsonl"
            wp = tdp / "worker.json"
            op = tdp / "out.json"
            tp.write_text(json.dumps(truth), encoding="utf-8")
            pp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            wp.write_text(json.dumps({"load": {"cold_load_s": 11.75}}), encoding="utf-8")
            rc = v1_1.main(["score", "--truth", str(tp), "--predictions", str(pp), "--worker-json", str(wp), "--out", str(op)])
            self.assertEqual(rc, 0)
            out = json.loads(op.read_text(encoding="utf-8"))
            self.assertEqual(out["arms"]["theta0-stock::stock"]["counts"]["C"], 2)
            self.assertEqual(out["arms"]["theta0-stock::stock"]["resources"]["cold_load_s_values"], [11.75])

    def test_native_error_and_empty_text_retained_as_Fl_in_denominator(self) -> None:
        truth = self._truth_2pages()
        recs = [
            _make_native_raw_rec("P1", None, arm="stock", image_sha256="1" * 64, status="error", finish_reason=None, token_ids=None),
            _make_native_raw_rec("P2", "   ", arm="stock", image_sha256="2" * 64, status="ok", finish_reason="stop", token_ids=[]),
        ]
        res = v1_1.score_predictions_v1_1(truth, recs, phase_filter="heldout")
        arm = res["arms"]["theta0-stock::stock"]
        self.assertEqual(arm["denominator_fields"], 4)
        self.assertEqual(arm["counts"], {"C": 0, "X": 0, "A": 0, "Fl": 4})

    def test_dev_observe_stock_committed_state_parity_pass_and_tamper_fail(self) -> None:
        truth = {"pages": {"P1": {"image_sha256": "1" * 64, "fields": {"Reference": "0047", "Amount": "$12.50"}}}}
        ok1 = "Reference: 0047\nAmount: $12.50"
        recs_pass = [
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="P", arm="stock", image_sha256="1" * 64),
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="O", arm="observe", image_sha256="1" * 64, n_selected=2),
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="D", arm="duplicate", image_sha256="1" * 64, n_selected=2),
        ]
        res_pass = v1_1.score_predictions_v1_1(truth, recs_pass, phase_filter="dev_parity")
        par_p = res_pass["parity_checks"]["theta0-stock"]
        self.assertTrue(par_p["passed"])
        self.assertEqual(par_p["committed_state_verification_modes"], ["duplicate_vs_observe_stock"])

        # Tamper observe committed state -> must fail D2 committed_state_hash_mismatch
        recs_fail = [
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="P", arm="stock", image_sha256="1" * 64),
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="O", arm="observe", image_sha256="1" * 64, n_selected=2),
            _make_native_raw_rec("P1", ok1, phase="qualify-depth", label="D", arm="duplicate", image_sha256="1" * 64, n_selected=2),
        ]
        recs_fail[1]["depth"]["selected"][0]["committed"]["k"] = "DRIFTED"
        res_fail = v1_1.score_predictions_v1_1(truth, recs_fail, phase_filter="dev_parity")
        self.assertFalse(res_fail["parity_checks"]["theta0-stock"]["passed"])

    def test_refdet_markup_2col_colonless_and_single_col_stacked(self) -> None:
        raw_refdet = (
            "<|ref|>text<|/ref|><|det|>[[78, 180, 140, 192]]<|/det|>Date\n"
            "<|ref|>text<|/ref|><|det|>[[298, 180, 410, 192]]<|/det|>2026-04-12\n"
            "<|ref|>text<|/ref|><|det|>[[78, 212, 180, 224]]<|/det|>Reference\n"
            "<|ref|>text<|/ref|><|det|>[[298, 212, 355, 224]]<|/det|>0000\n"
            "<|ref|>text<|/ref|><|det|>[[78, 244, 155, 256]]<|/det|>Amount\n"
            "<|ref|>text<|/ref|><|det|>[[298, 244, 385, 256]]<|/det|>$0.05"
        )
        r = v1_1.extract_fields_v1_1(raw_refdet)
        self.assertEqual(r["Reference"]["extracted"], "0000")
        self.assertEqual(r["Amount"]["extracted"], "$0.05")

        raw_single_col = (
            "<PAGE>"
            "<BLOCK>text[100, 100, 200, 114]<FORK>Reference\n"
            "<BLOCK>text[100, 120, 170, 134]<FORK>0088\n"
            "<BLOCK>text[100, 190, 190, 204]<FORK>Amount\n"
            "<BLOCK>text[100, 210, 200, 224]<FORK>$4.00"
        )
        rs = v1_1.extract_fields_v1_1(raw_single_col)
        self.assertEqual(rs["Reference"]["extracted"], "0088")
        self.assertEqual(rs["Reference"]["mechanisms"], ["block_spatial_below"])
        self.assertEqual(rs["Amount"]["extracted"], "$4.00")
        self.assertEqual(rs["Amount"]["mechanisms"], ["block_spatial_below"])


def run_dev_target_comparison() -> dict[str, Any]:
    """Compare frozen v1.0 vs v1.1 vs author scorer on the 22 public dev/val targets (in-memory only)."""
    cand_dir = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs" / "operational-r3" / "docs" / "research" / "WP-0049"
    sys.path.insert(0, str(cand_dir))
    import fixtures as afx

    spec = importlib.util.spec_from_file_location("author_scorer_cmp", str(cand_dir / "scorer.py"))
    assert spec is not None and spec.loader is not None
    ascorer = importlib.util.module_from_spec(spec)
    sys.modules["author_scorer_cmp"] = ascorer
    spec.loader.exec_module(ascorer)

    def _empty_counts() -> dict[str, int]:
        return {"C": 0, "X": 0, "A": 0, "Fl": 0}

    by_scorer: dict[str, dict[str, Any]] = {
        name: {"total": _empty_counts(), "train": _empty_counts(), "val": _empty_counts(), "by_family": {}, "misses": []}
        for name in ("v1_0_frozen", "v1_1_revised", "author_scorer")
    }

    for pid, fam, split in afx.page_ids():
        sp = afx.page_spec(pid, fam)
        _img, blocks = afx.render(sp)
        txt, _boxes, _vals = afx.transcript(blocks)
        truth_fields = {f: sp["truth"][f] for f in ("Reference", "Amount")}
        dummy_rec = orig_tests._make_rec(pid, txt)

        ext_v1_0 = v1_0.extract_fields(txt)
        ext_v1_1 = v1_1.extract_fields_v1_1(txt)
        auth_oc = ascorer.field_outcomes({"status": "ok", "finish_reason": "stop", "raw_text": txt}, truth_fields)

        for fld, tval in truth_fields.items():
            c0 = v1_0.classify_field_outcome(dummy_rec, ext_v1_0[fld], tval)
            c1 = v1_0.classify_field_outcome(dummy_rec, ext_v1_1[fld], tval)
            ca_code = "Fl" if auth_oc[fld]["code"] == "F" else auth_oc[fld]["code"]

            for name, code, reason, mechs in (
                ("v1_0_frozen", c0["outcome"], c0["reason"], c0.get("mechanisms", [])),
                ("v1_1_revised", c1["outcome"], c1["reason"], c1.get("mechanisms", [])),
                ("author_scorer", ca_code, auth_oc[fld]["why"], [auth_oc[fld]["why"]]),
            ):
                b = by_scorer[name]
                b["total"][code] += 1
                b[split][code] += 1
                bf = b["by_family"].setdefault(fam, _empty_counts())
                bf[code] += 1
                if code != "C":
                    b["misses"].append({"page_id": pid, "family": fam, "split": split, "field": fld, "outcome": code, "reason": reason, "mechanisms": mechs})

    # Explicit preserved disagreement: duplicate identical label
    dup_raw = "Reference: 0123\nReference: 0123\nAmount: $45.67"
    disagreement = {
        "duplicate_identical_label_case": "Reference: 0123\\nReference: 0123\\nAmount: $45.67",
        "v1_0_frozen_Reference": v1_0.extract_fields(dup_raw)["Reference"]["decision"],
        "v1_1_revised_Reference": v1_1.extract_fields_v1_1(dup_raw)["Reference"]["decision"],
        "author_scorer_Reference": ascorer.bind(dup_raw)["Reference"]["status"],
    }

    return {"dev_targets_44_fields": by_scorer, "preserved_disagreements": disagreement}


if __name__ == "__main__":
    if "--emit-checks" in sys.argv:
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
        buf = io.StringIO()
        res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
        cmp_data = run_dev_target_comparison()
        out = {
            "schema": "wp49-scorer-v1_1-checks/1",
            "scorer_v1_0_sha256": v1_0.sha256_file(HERE / "scorer.py"),
            "scorer_v1_1_sha256": v1_0.sha256_file(HERE / "scorer_v1_1.py"),
            "tests_run": res.testsRun,
            "tests_passed": res.testsRun - len(res.failures) - len(res.errors),
            "failures": len(res.failures),
            "errors": len(res.errors),
            "original_35_controls_passed_under_v1_1": res.wasSuccessful(),
            **cmp_data,
        }
        (HERE / "scorer-v1_1-checks.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(0 if res.wasSuccessful() else 1)
    unittest.main()
