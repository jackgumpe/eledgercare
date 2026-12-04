"""Independent synthetic control test suite for WP-0049 blind scorer (docs/reviews/WP-0049/scorer.py).

Uses strictly synthetic constructed test strings (never reads sealed/truth.json or sealed PNGs).
Covers:
- Native Baidu Unlimited-OCR-2 <PAGE>/<BLOCK>...<FORK> HTML tables, spatial pairs, and inline blocks
- HTML tables: horizontal KV, 4-col KV, vertical header, alternating F07-style rows, 3x2 card tables,
  colspan/rowspan, inline cells, 3-col colon separator, HTML entities, multi-row ambiguity, empty cells
- Markdown pipe tables and plain/bold/dotted-leader/wide-space/stacked text forms
- False cross-field bind prevention (adjacent target labels, concatenated fields, shared value collision,
  ambiguous stacked plain lines, compound/prose non-matches)
- Leading-zero preservation and strict zero-fuzzy-editing literal comparison (C vs X)
- Wrong numeric and alphabetic strings uniquely bound -> critical wrong (X)
- Missing, duplicated, and misbound labels -> Abstain (A)
- Runtime/decode/truncation/halt/empty/missing-page failures -> Failure (Fl), retained in denominator N
- Full end-to-end 6-family scoring, 4x4 transition matrix, paired recoveries/regressions/new critical wrongs,
  Hoeffding CIs (Lambda=2 & Lambda=4), Clopper-Pearson upper bounds, exact sign test, and F1 duplicate parity
  (both clean pass and injected-defect failure).
"""

from __future__ import annotations

import math
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import scorer  # noqa: E402


def _make_rec(
    page_id: str,
    raw_text: str | None,
    *,
    checkpoint: str = "theta_0_frozen",
    arm: str = "stock",
    phase: str = "heldout",
    status: str = "ok",
    finish_reason: str = "stop",
    image_sha256: str = "a" * 64,
    token_ids_sha256: str | None = None,
    output_token_count: int = 80,
    selected_positions: int = 0,
    physical_calls: int = 81,
    committed_state_hash: str | None = "c" * 64,
    wall_s: float = 2.5,
    is_warmup: bool = False,
) -> dict:
    raw_sha = scorer.sha256_bytes(raw_text.encode("utf-8")) if isinstance(raw_text, str) else None
    tok_sha = token_ids_sha256 if token_ids_sha256 is not None else (raw_sha or ("0" * 64))
    return {
        "schema": "wp49-page-prediction/1",
        "page_id": page_id,
        "image_sha256": image_sha256,
        "checkpoint": checkpoint,
        "checkpoint_receipt_sha256": "b" * 64,
        "arm": arm,
        "phase": phase,
        "status": status,
        "finish_reason": finish_reason,
        "raw_text": raw_text,
        "raw_text_sha256": raw_sha,
        "token_ids_sha256": tok_sha,
        "prompt_token_count": 300,
        "output_token_count": output_token_count if raw_text is not None else None,
        "num_pages_out": 1 if raw_text else 0,
        "timing": {
            "is_warmup": is_warmup,
            "cold_load_s": None,
            "prefill_s": 0.4,
            "decode_s": wall_s - 0.4,
            "total_wall_s": wall_s,
        },
        "depth_checks": {
            "decoder_layers": 12,
            "selected_positions_count": selected_positions,
            "physical_final_block_calls": physical_calls,
            "total_block_evals": 12 * output_token_count + selected_positions,
            "rollback_count": 0,
            "halt_position": None,
            "committed_state_hash_at_selected": committed_state_hash,
        },
        "resource_checks": {
            "device": "cpu",
            "peak_allocated_bytes": 1024,
            "peak_reserved_bytes": 2048,
            "allocator_limit_bytes": 10 << 30,
            "within_limits": True,
        },
        "error_detail": None if status == "ok" and finish_reason == "stop" else f"{status}:{finish_reason}",
    }


class TestExtractionHTMLTables(unittest.TestCase):
    def test_2col_kv_html_table_with_leading_zero(self) -> None:
        raw = (
            "<PAGE><BLOCK>table[60, 200, 940, 420]<FORK>"
            "<table><tr><td>Posting Batch</td><td>PB-402</td></tr>"
            "<tr><td>Reference</td><td>0047</td></tr>"
            "<tr><td>Amount</td><td>$318.05</td></tr></table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "post")
        self.assertEqual(res["Reference"]["extracted"], "0047")
        self.assertEqual(res["Amount"]["decision"], "post")
        self.assertEqual(res["Amount"]["extracted"], "$318.05")

    def test_4col_vertical_summary_strip_all_td(self) -> None:
        raw = (
            "<PAGE><BLOCK>table[80, 500, 920, 620]<FORK>"
            "<table>"
            "<tr><td>Issue Date</td><td>Reference</td><td>Status</td><td>Amount</td></tr>"
            "<tr><td>2026-10-16</td><td>0719</td><td>SETTLED</td><td>$450.00</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0719")
        self.assertEqual(res["Amount"]["extracted"], "$450.00")

    def test_4col_horizontal_kv_row(self) -> None:
        raw = (
            "<table>"
            "<tr><td>Reference</td><td>0091</td><td>Amount</td><td>$72.40</td></tr>"
            "<tr><td>Issue Date</td><td>2026-08-12</td><td>Status</td><td>CLEARED</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0091")
        self.assertEqual(res["Amount"]["extracted"], "$72.40")

    def test_alternating_card_grid_table_without_colons(self) -> None:
        raw = (
            "<table>"
            "<tr><td>Document ID</td><td>Posting Date</td><td>Reference</td></tr>"
            "<tr><td>DSP-4821</td><td>2026-05-14</td><td>0308</td></tr>"
            "<tr><td>Amount</td><td>Account Tier</td><td>Settlement Mode</td></tr>"
            "<tr><td>$619.90</td><td>TIER-2</td><td>ACH-BATCH</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0308")
        self.assertEqual(res["Amount"]["extracted"], "$619.90")

    def test_alternating_f07_colon_rows(self) -> None:
        raw = (
            "<table>"
            "<tr><td>Voucher No:</td><td>Reference:</td><td>Date:</td></tr>"
            "<tr><td>VCH-9911</td><td>0005</td><td>2026-09-01</td></tr>"
            "<tr><td>Amount:</td><td>Clerk:</td><td>Status:</td></tr>"
            "<tr><td>$88.10</td><td>M. Halvorsen</td><td>POSTED</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0005")
        self.assertEqual(res["Amount"]["extracted"], "$88.10")

    def test_th_horizontal_and_vertical(self) -> None:
        raw_h = "<table><tr><th>Reference</th><td>8421</td></tr><tr><th>Amount</th><td>$19.99</td></tr></table>"
        res_h = scorer.extract_fields(raw_h)
        self.assertEqual(res_h["Reference"]["extracted"], "8421")
        self.assertEqual(res_h["Amount"]["extracted"], "$19.99")

        raw_v = "<table><thead><tr><th>Reference</th><th>Amount</th></tr></thead><tbody><tr><td>0123</td><td>$55.00</td></tr></tbody></table>"
        res_v = scorer.extract_fields(raw_v)
        self.assertEqual(res_v["Reference"]["extracted"], "0123")
        self.assertEqual(res_v["Amount"]["extracted"], "$55.00")

    def test_colspan_inline_cell_and_entities(self) -> None:
        raw = (
            "<table>"
            '<tr><td colspan="4">Reference: 0821 | Amount: &#36;245.60</td></tr>'
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0821")
        self.assertEqual(res["Amount"]["extracted"], "$245.60")

    def test_3col_colon_separator_cell(self) -> None:
        raw = "<table><tr><td>Reference</td><td>:</td><td>0409</td></tr><tr><td>Amount</td><td>:</td><td>$14.05</td></tr></table>"
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0409")
        self.assertEqual(res["Amount"]["extracted"], "$14.05")

    def test_wrong_alphabetic_string_in_2col_kv_is_posted_not_abstained(self) -> None:
        raw = "<table><tr><td>Reference</td><td>ABCD</td></tr><tr><td>Amount</td><td>$99.00</td></tr></table>"
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "post")
        self.assertEqual(res["Reference"]["extracted"], "ABCD")

    def test_multi_row_column_header_is_ambiguous_abstain(self) -> None:
        raw = (
            "<table>"
            "<tr><th>Line</th><th>Reference</th><th>Amount</th></tr>"
            "<tr><td>1</td><td>0417</td><td>$20.00</td></tr>"
            "<tr><td>2</td><td>0418</td><td>$30.00</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "ambiguous_multi_row_column")
        self.assertEqual(res["Amount"]["decision"], "abstain")
        self.assertEqual(res["Amount"]["reason"], "ambiguous_multi_row_column")

    def test_multi_row_table_with_mid_alpha_row_still_ambiguous(self) -> None:
        raw = (
            "<table>"
            "<tr><th>Code</th><th>Reference</th><th>Amount</th></tr>"
            "<tr><td>A1</td><td>0417</td><td>$20.00</td></tr>"
            "<tr><td>Note</td><td>None</td><td>Pending</td></tr>"
            "<tr><td>A2</td><td>9999</td><td>$30.00</td></tr>"
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Amount"]["decision"], "abstain")

    def test_adjacent_target_label_no_false_cross_field_bind(self) -> None:
        raw = "<table><tr><td>Reference</td><td>Amount</td><td>$128.50</td></tr></table>"
        res = scorer.extract_fields(raw)
        # Reference must NEVER bind 'Amount'; Amount in 3-col non-paired row with non-empty col 0 is ambiguous
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertNotEqual(res["Reference"]["extracted"], "Amount")
        self.assertEqual(res["Amount"]["decision"], "abstain")

    def test_empty_adjacent_cell_abstains(self) -> None:
        raw = "<table><tr><td>Reference</td><td></td></tr><tr><td>Amount</td><td>$12.00</td></tr></table>"
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "empty_adjacent_cell")
        self.assertEqual(res["Amount"]["extracted"], "$12.00")


class TestExtractionNativeBlocksAndText(unittest.TestCase):
    def test_native_block_horizontal_adjacent(self) -> None:
        raw = (
            "<PAGE><BLOCK>title<LEVEL1>[75, 45, 486, 78]<FORK>SYNTHETIC VOUCHER\n"
            "<BLOCK>text[72, 141, 160, 153]<FORK>Reference:\n"
            "<BLOCK>text[247, 141, 324, 153]<FORK>0083\n"
            "<BLOCK>text[72, 180, 160, 192]<FORK>Amount:\n"
            "<BLOCK>text[247, 180, 340, 192]<FORK>$512.09\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0083")
        self.assertEqual(res["Amount"]["extracted"], "$512.09")

    def test_native_block_vertical_stacked_cards(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[72, 540, 180, 554]<FORK>Reference\n"
            "<BLOCK>text[72, 560, 175, 576]<FORK>0912\n"
            "<BLOCK>text[360, 540, 480, 554]<FORK>Amount\n"
            "<BLOCK>text[360, 560, 490, 576]<FORK>$704.50\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0912")
        self.assertEqual(res["Amount"]["extracted"], "$704.50")

    def test_native_block_intra_2line_and_inline_colon(self) -> None:
        raw = (
            "<PAGE>"
            "<BLOCK>text[60, 200, 280, 260]<FORK>Reference\n0054\n"
            "<BLOCK>text[400, 400, 720, 430]<FORK>Amount: $64.00\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0054")
        self.assertEqual(res["Amount"]["extracted"], "$64.00")

    def test_native_block_shared_value_collision_abstains_both(self) -> None:
        # Both Reference (left) and Amount (above) point to the exact same value block!
        raw = (
            "<PAGE>"
            "<BLOCK>text[100, 300, 180, 320]<FORK>Reference\n"
            "<BLOCK>text[240, 265, 320, 285]<FORK>Amount\n"
            "<BLOCK>text[240, 300, 340, 320]<FORK>$99.00\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "shared_value_collision")
        self.assertEqual(res["Amount"]["decision"], "abstain")
        self.assertEqual(res["Amount"]["reason"], "shared_value_collision")

    def test_markdown_pipe_table_and_bold_text(self) -> None:
        raw_md = (
            "| Field | Value |\n"
            "| --- | --- |\n"
            "| Reference | 0019 |\n"
            "| Amount | $880.25 |\n"
        )
        res_md = scorer.extract_fields(raw_md)
        self.assertEqual(res_md["Reference"]["extracted"], "0019")
        self.assertEqual(res_md["Amount"]["extracted"], "$880.25")

        raw_txt = (
            "- **Reference:** 0019\n"
            "Approval Code: AUTH-12345\n"
            "**Amount**: **$880.25**\n"
        )
        res_txt = scorer.extract_fields(raw_txt)
        self.assertEqual(res_txt["Reference"]["extracted"], "0019")
        self.assertEqual(res_txt["Amount"]["extracted"], "$880.25")

        raw_txt2 = "**Reference:** **0019**\n**Amount:** **$880.25**\n"
        res_txt2 = scorer.extract_fields(raw_txt2)
        self.assertEqual(res_txt2["Reference"]["extracted"], "0019")
        self.assertEqual(res_txt2["Amount"]["extracted"], "$880.25")

    def test_dotted_leaders_and_multi_pair_single_line(self) -> None:
        raw_lead = "Reference ...... 0471\nAmount ......... $102.30\n"
        res_lead = scorer.extract_fields(raw_lead)
        self.assertEqual(res_lead["Reference"]["extracted"], "0471")
        self.assertEqual(res_lead["Amount"]["extracted"], "$102.30")

        raw_multi = "Reference: 0471   Amount: $102.30"
        res_multi = scorer.extract_fields(raw_multi)
        self.assertEqual(res_multi["Reference"]["extracted"], "0471")
        self.assertEqual(res_multi["Amount"]["extracted"], "$102.30")

    def test_concatenated_fields_without_delimiter_abstain_not_misbind(self) -> None:
        raw = "Reference: 0417Amount: $128.50"
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "label_collision")
        self.assertEqual(res["Amount"]["decision"], "abstain")

    def test_ambiguous_stacked_plain_lines_no_cross_bind(self) -> None:
        raw = "Reference\nAmount\n0417\n$128.50"
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Amount"]["decision"], "abstain")
        self.assertNotEqual(res["Amount"]["extracted"], "0417")

    def test_prose_and_compound_labels_do_not_match(self) -> None:
        raw = (
            "Reference the attached voucher before approval.\n"
            "Reference No: 9999\n"
            "Total Amount: $999.99\n"
            "Amount due upon receipt.\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "missing_label")
        self.assertEqual(res["Amount"]["decision"], "abstain")
        self.assertEqual(res["Amount"]["reason"], "missing_label")

    def test_duplicate_labels_always_abstain(self) -> None:
        raw_conflict = "Reference: 0417\nReference: 0418\nAmount: $50.00\n"
        res_c = scorer.extract_fields(raw_conflict)
        self.assertEqual(res_c["Reference"]["decision"], "abstain")
        self.assertEqual(res_c["Reference"]["reason"], "duplicate_label")
        self.assertEqual(res_c["Amount"]["extracted"], "$50.00")

        # Even identical duplicated labels violate uniqueness
        raw_same = "Reference: 0417\n<table><tr><td>Reference</td><td>0417</td></tr></table>\nAmount: $50.00\n"
        res_s = scorer.extract_fields(raw_same)
        self.assertEqual(res_s["Reference"]["decision"], "abstain")
        self.assertEqual(res_s["Reference"]["reason"], "duplicate_label")


class TestLiteralExactnessZeroFuzzyEditing(unittest.TestCase):
    def test_leading_zero_drop_and_decimal_truncation_are_critical_wrong(self) -> None:
        truth = {
            "pages": {
                "p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0042", "Amount": "$12.50"}},
                "p2": {"image_sha256": "a" * 64, "fields": {"Reference": "0417", "Amount": "$120.00"}},
                "p3": {"image_sha256": "a" * 64, "fields": {"Reference": "1234", "Amount": "$85.05"}},
            }
        }
        recs = [
            # p1: drops leading zeros -> '42' (X) and drops trailing decimal -> '$12.5' (X)
            _make_rec("p1", "Reference: 42\nAmount: $12.5"),
            # p2: letter O instead of 0 -> 'O417' (X) and drops '$' -> '120.00' (X)
            _make_rec("p2", "Reference: O417\nAmount: 120.00"),
            # p3: exact match -> C and extra space '$ 85.05' -> X
            _make_rec("p3", "Reference: 1234\nAmount: $ 85.05"),
        ]
        scored = scorer.score_predictions(truth, recs)
        arm = scored["arms"]["theta_0_frozen::stock"]
        self.assertEqual(arm["counts"], {"C": 1, "X": 5, "A": 0, "Fl": 0})
        self.assertAlmostEqual(arm["rates"]["exact_pooled"], 1 / 6)
        self.assertAlmostEqual(arm["rates"]["critical_wrong_rate"], 5 / 6)
        self.assertAlmostEqual(arm["rates"]["coverage"], 1.0)


class TestFailuresDenominatorsAndStatistics(unittest.TestCase):
    def test_failures_stay_in_denominator_separately_from_abstentions(self) -> None:
        truth = {
            "pages": {
                "p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0011", "Amount": "$10.00"}},
                "p2": {"image_sha256": "a" * 64, "fields": {"Reference": "0222", "Amount": "$20.00"}},
                "p3": {"image_sha256": "a" * 64, "fields": {"Reference": "3333", "Amount": "$30.00"}},
                "p4": {"image_sha256": "a" * 64, "fields": {"Reference": "4444", "Amount": "$40.00"}},
                "p5": {"image_sha256": "a" * 64, "fields": {"Reference": "5555", "Amount": "$50.00"}},
                "p6": {"image_sha256": "a" * 64, "fields": {"Reference": "6666", "Amount": "$60.00"}},
            }
        }
        recs = [
            _make_rec("p1", "Reference: 0011\nAmount: $10.00"),  # C, C
            _make_rec("p2", "Reference: 9999\nAmount: $20.00"),  # X, C
            _make_rec("p3", "Reference: 3333\nUnlabelled text"),  # C, A (missing_label)
            _make_rec("p4", "Reference: 4444\nAmount: $40.00", finish_reason="length"),  # Fl, Fl (truncated!)
            _make_rec("p5", None, status="oom", finish_reason="error"),  # Fl, Fl (runtime failure!)
            # p6 omitted completely from JSONL -> Fl, Fl (missing_prediction!)
        ]
        scored = scorer.score_predictions(truth, recs)
        arm = scored["arms"]["theta_0_frozen::stock"]
        self.assertEqual(arm["denominator_families"], 6)
        self.assertEqual(arm["denominator_fields"], 12)
        self.assertEqual(arm["counts"], {"C": 4, "X": 1, "A": 1, "Fl": 6})
        self.assertAlmostEqual(arm["rates"]["exact_pooled"], 4 / 12)
        self.assertAlmostEqual(arm["rates"]["exact_equal_family"], 4 / 12)
        self.assertAlmostEqual(arm["rates"]["coverage"], 5 / 12)
        self.assertAlmostEqual(arm["rates"]["critical_wrong_rate"], 1 / 12)
        self.assertAlmostEqual(arm["rates"]["abstention_rate"], 1 / 12)
        self.assertAlmostEqual(arm["rates"]["failure_rate"], 6 / 12)

    def test_paired_contrasts_transitions_interactions_and_f1_parity(self) -> None:
        truth = {
            "pages": {
                f"p{i}": {"image_sha256": "a" * 64, "fields": {"Reference": f"000{i}", "Amount": f"${i}0.00"}}
                for i in range(1, 7)
            }
        }
        recs = []
        for i in range(1, 7):
            pid = f"p{i}"
            # Frozen stock: p1..p3 exact (6 C), p4 X/A, p5 A/A, p6 Fl/Fl
            if i <= 3:
                txt_f0 = f"Reference: 000{i}\nAmount: ${i}0.00"
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="stock", selected_positions=0, physical_calls=81, committed_state_hash=f"h{i}"))
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="duplicate", selected_positions=5, physical_calls=86, committed_state_hash=f"h{i}"))
            elif i == 4:
                txt_f0 = "Reference: 9999\nNo amt"
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="stock", selected_positions=0, physical_calls=81, committed_state_hash=f"h{i}"))
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="duplicate", selected_positions=5, physical_calls=86, committed_state_hash=f"h{i}"))
            elif i == 5:
                txt_f0 = "Nothing here"
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="stock", selected_positions=0, physical_calls=81, committed_state_hash=f"h{i}"))
                recs.append(_make_rec(pid, txt_f0, checkpoint="theta_0_frozen", arm="duplicate", selected_positions=5, physical_calls=86, committed_state_hash=f"h{i}"))
            else:
                recs.append(_make_rec(pid, None, checkpoint="theta_0_frozen", arm="stock", status="halted", finish_reason="halted", selected_positions=0, physical_calls=10, committed_state_hash=f"h{i}"))
                recs.append(_make_rec(pid, None, checkpoint="theta_0_frozen", arm="duplicate", status="halted", finish_reason="halted", selected_positions=2, physical_calls=12, committed_state_hash=f"h{i}"))

            # Frozen repeat: recovers p4 Reference (X->C), damages p3 Amount (C->X, new critical wrong!)
            if i == 3:
                txt_rep = "Reference: 0003\nAmount: $99.99"
                recs.append(_make_rec(pid, txt_rep, checkpoint="theta_0_frozen", arm="repeat", selected_positions=5, physical_calls=86, committed_state_hash=f"r{i}"))
            elif i == 4:
                txt_rep = "Reference: 0004\nNo amt"
                recs.append(_make_rec(pid, txt_rep, checkpoint="theta_0_frozen", arm="repeat", selected_positions=5, physical_calls=86, committed_state_hash=f"r{i}"))
            elif i <= 2:
                txt_rep = f"Reference: 000{i}\nAmount: ${i}0.00"
                recs.append(_make_rec(pid, txt_rep, checkpoint="theta_0_frozen", arm="repeat", selected_positions=5, physical_calls=86, committed_state_hash=f"r{i}"))
            elif i == 5:
                recs.append(_make_rec(pid, "Nothing here", checkpoint="theta_0_frozen", arm="repeat", selected_positions=5, physical_calls=86, committed_state_hash=f"r{i}"))
            else:
                recs.append(_make_rec(pid, None, checkpoint="theta_0_frozen", arm="repeat", status="halted", finish_reason="halted", selected_positions=2, physical_calls=12, committed_state_hash=f"r{i}"))

            # Fitted stock: recovers p4 (X->C, A->C), p5 (A->C, A->X new critical!), p6 (Fl->C, Fl->C), keeps p1..p3
            if i == 5:
                txt_fs = "Reference: 0005\nAmount: $99.99"
            else:
                txt_fs = f"Reference: 000{i}\nAmount: ${i}0.00"
            recs.append(_make_rec(pid, txt_fs, checkpoint="theta_s_fitted", arm="stock", selected_positions=0, physical_calls=81, committed_state_hash=f"s{i}"))
            recs.append(_make_rec(pid, txt_fs, checkpoint="theta_s_fitted", arm="duplicate", selected_positions=4, physical_calls=85, committed_state_hash=f"s{i}"))
            # Fitted repeat: identical to fitted stock
            recs.append(_make_rec(pid, txt_fs, checkpoint="theta_s_fitted", arm="repeat", selected_positions=4, physical_calls=85, committed_state_hash=f"sr{i}"))

        scored = scorer.score_predictions(truth, recs)
        # F1 parity passed on both checkpoints
        self.assertTrue(scored["parity_checks"]["theta_0_frozen"]["passed"])
        self.assertTrue(scored["parity_checks"]["theta_s_fitted"]["passed"])

        # Check Delta_train_stock: frozen stock had 6 C -> fitted stock has 11 C (5 recoveries, 0 damaged, 1 new critical wrong on p5!)
        dt = scored["contrasts"]["Delta_train_stock"]
        self.assertEqual(dt["paired_fields"]["both_correct"], 6)
        self.assertEqual(dt["paired_fields"]["recovered"], 5)
        self.assertEqual(dt["paired_fields"]["damaged"], 0)
        self.assertEqual(dt["paired_fields"]["both_incorrect"], 1)
        self.assertEqual(dt["paired_fields"]["new_critical_wrong"], 1)
        self.assertEqual(dt["paired_fields"]["repaired_critical_wrong"], 1)
        self.assertEqual(dt["transition_matrix_4x4"]["A"]["X"], 1)
        self.assertEqual(dt["transition_matrix_4x4"]["Fl"]["C"], 2)
        self.assertAlmostEqual(dt["estimates"]["delta_equal_family"], 5 / 12)
        self.assertEqual(dt["estimates"]["families_with_new_critical_wrong"], 1)

        # Check Delta_rep_frozen: 1 recovered (p4), 1 damaged (p3, C->X) -> net 0, yet 1 new critical wrong!
        dr0 = scored["contrasts"]["Delta_rep_frozen"]
        self.assertTrue(dr0["parity_admissible"])
        self.assertEqual(dr0["paired_fields"]["recovered"], 1)
        self.assertEqual(dr0["paired_fields"]["damaged"], 1)
        self.assertEqual(dr0["paired_fields"]["new_critical_wrong"], 1)
        self.assertAlmostEqual(dr0["estimates"]["delta_equal_family"], 0.0)

        # Check interaction I_S has Lambda=4 Hoeffding half-width (2x pairwise)
        i_s = scored["interactions"]["I_S"]
        self.assertAlmostEqual(i_s["hoeffding_95_half_width"], 2.0 * dr0["estimates"]["hoeffding_95_half_width"])

    def test_f1_parity_detects_injected_committed_state_or_text_defect(self) -> None:
        truth = {"pages": {"p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0001", "Amount": "$10.00"}}}}
        txt = "Reference: 0001\nAmount: $10.00"
        recs = [
            _make_rec("p1", txt, arm="stock", selected_positions=0, physical_calls=81, committed_state_hash="hash_stock"),
            # Same text, DIFFERENT committed state hash (shared-cache / rope-advance defect!)
            _make_rec("p1", txt, arm="duplicate", selected_positions=4, physical_calls=85, committed_state_hash="hash_corrupted"),
            _make_rec("p1", txt, arm="repeat", selected_positions=4, physical_calls=85, committed_state_hash="hash_rep"),
        ]
        scored = scorer.score_predictions(truth, recs)
        self.assertFalse(scored["parity_checks"]["theta_0_frozen"]["passed"])
        self.assertFalse(scored["parity_checks"]["theta_0_frozen"]["repeat_efficacy_admissible"])
        self.assertFalse(scored["contrasts"]["Delta_rep_frozen"]["parity_admissible"])

    def test_paper_i_and_ii_statistical_identities(self) -> None:
        # Paper I §6.3: m=60 -> 0.3507, m=400 -> 0.1358 (Lambda=2); m=400 Lambda=4 -> 0.2716
        self.assertAlmostEqual(scorer.hoeffding_half_width(60, 0.05, 2.0), 0.3507, places=4)
        self.assertAlmostEqual(scorer.hoeffding_half_width(400, 0.05, 2.0), 0.1358, places=4)
        self.assertAlmostEqual(scorer.hoeffding_half_width(400, 0.05, 4.0), 0.2716, places=4)
        # m=6 pilot exact values
        self.assertAlmostEqual(scorer.hoeffding_half_width(6, 0.05, 2.0), math.sqrt(2 * math.log(40.0) / 6.0), places=10)
        # Paper I §6.4: Clopper-Pearson 0/2995 -> <= 0.001, 0/6 -> 1 - 0.05^(1/6) ~= 0.3930
        self.assertLessEqual(scorer.clopper_pearson_upper(0, 2995, 0.05), 0.001001)
        self.assertAlmostEqual(scorer.clopper_pearson_upper(0, 6, 0.05), 1.0 - (0.05 ** (1 / 6)), places=10)
        # Positive count Clopper-Pearson (1/6 at alpha=0.05): verify binomial tail P(Bin(6, p_hi) <= 1) == 0.05
        p_hi = scorer.clopper_pearson_upper(1, 6, 0.05)
        tail = ((1 - p_hi) ** 6) + 6 * p_hi * ((1 - p_hi) ** 5)
        self.assertAlmostEqual(tail, 0.05, places=8)
        # Paper I §6.3 sign test: 7/8 -> 9/256, 3/4 -> 5/16
        self.assertAlmostEqual(scorer.exact_one_sided_sign_test_p(7, 8), 9 / 256, places=12)
        self.assertAlmostEqual(scorer.exact_one_sided_sign_test_p(3, 4), 5 / 16, places=12)


class TestAdversarialAndSchemaGuards(unittest.TestCase):
    def test_ref_det_native_block_syntax(self) -> None:
        raw = (
            "<|ref|>text<|/ref|><|det|>[[72, 141, 160, 153]]<|/det|>Reference:\n"
            "<|ref|>text<|/ref|><|det|>[[247, 141, 324, 153]]<|/det|>0061\n"
            "<|ref|>text<|/ref|><|det|>[[72, 180, 160, 192]]<|/det|>Amount:\n"
            "<|ref|>text<|/ref|><|det|>[[247, 180, 340, 192]]<|/det|>$29.00\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0061")
        self.assertEqual(res["Amount"]["extracted"], "$29.00")

    def test_rowspan_and_colspan_table(self) -> None:
        raw = (
            "<table>"
            '<tr><td rowspan="2">Reference</td><td>0312</td></tr>'
            "<tr><td></td></tr>"
            '<tr><td>Amount</td><td colspan="1">$415.70</td></tr>'
            "</table>"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["extracted"], "0312")
        self.assertEqual(res["Amount"]["extracted"], "$415.70")

    def test_ambiguous_spatial_right_vs_below_abstains(self) -> None:
        # Both right neighbor (gap=40) and below neighbor (gap=10) are non-label values -> ambiguous!
        raw = (
            "<PAGE>"
            "<BLOCK>text[100, 200, 180, 220]<FORK>Reference\n"
            "<BLOCK>text[220, 200, 300, 220]<FORK>1111\n"
            "<BLOCK>text[100, 230, 180, 250]<FORK>2222\n"
            "<BLOCK>text[500, 400, 700, 420]<FORK>Amount: $12.34\n"
        )
        res = scorer.extract_fields(raw)
        self.assertEqual(res["Reference"]["decision"], "abstain")
        self.assertEqual(res["Reference"]["reason"], "ambiguous_spatial_pair")
        self.assertEqual(res["Amount"]["extracted"], "$12.34")

    def test_wrong_numeric_strings_across_all_structures_score_critical_wrong(self) -> None:
        truth = {
            "pages": {
                "p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0019", "Amount": "$105.00"}},
                "p2": {"image_sha256": "a" * 64, "fields": {"Reference": "0840", "Amount": "$73.50"}},
            }
        }
        recs = [
            _make_rec("p1", "<table><tr><td>Reference</td><td>0018</td></tr><tr><td>Amount</td><td>$105.01</td></tr></table>"),
            _make_rec(
                "p2",
                "<PAGE><BLOCK>text[60,100,140,120]<FORK>Reference\n"
                "<BLOCK>text[60,130,140,150]<FORK>840\n"
                "<BLOCK>text[400,100,600,120]<FORK>Amount: $73.5\n",
            ),
        ]
        scored = scorer.score_predictions(truth, recs)
        arm = scored["arms"]["theta_0_frozen::stock"]
        self.assertEqual(arm["counts"], {"C": 0, "X": 4, "A": 0, "Fl": 0})
        self.assertAlmostEqual(arm["rates"]["critical_wrong_rate"], 1.0)

    def test_schema_hash_and_duplicate_record_violations_rejected(self) -> None:
        truth = {"pages": {"p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0001", "Amount": "$10.00"}}}}
        bad_raw_sha = _make_rec("p1", "Reference: 0001\nAmount: $10.00")
        bad_raw_sha["raw_text_sha256"] = "f" * 64
        with self.assertRaises(ValueError):
            scorer.score_predictions(truth, [bad_raw_sha])

        bad_img_sha = _make_rec("p1", "Reference: 0001\nAmount: $10.00", image_sha256="e" * 64)
        with self.assertRaises(ValueError):
            scorer.score_predictions(truth, [bad_img_sha])

        dup1 = _make_rec("p1", "Reference: 0001\nAmount: $10.00")
        dup2 = _make_rec("p1", "Reference: 0001\nAmount: $10.00")
        with self.assertRaises(ValueError):
            scorer.score_predictions(truth, [dup1, dup2])

    def test_warmup_records_excluded_from_heldout_denominator_and_timing(self) -> None:
        truth = {"pages": {"p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0001", "Amount": "$10.00"}}}}
        recs = [
            _make_rec("p1", "Reference: 9999\nAmount: $99.99", phase="warmup", is_warmup=True, wall_s=45.0),
            _make_rec("p1", "Reference: 0001\nAmount: $10.00", phase="heldout", is_warmup=False, wall_s=3.2),
        ]
        scored = scorer.score_predictions(truth, recs, phase_filter="heldout")
        arm = scored["arms"]["theta_0_frozen::stock"]
        self.assertEqual(arm["counts"], {"C": 2, "X": 0, "A": 0, "Fl": 0})
        self.assertAlmostEqual(arm["resources"]["warm_wall_s_median"], 3.2)

    def test_cli_score_subcommand_roundtrip(self) -> None:
        import json
        import tempfile

        truth = {"pages": {"p1": {"image_sha256": "a" * 64, "fields": {"Reference": "0042", "Amount": "$28.50"}}}}
        rec = _make_rec("p1", "Reference : 0042\nAmount : $28.50")
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td) / "truth.json"
            pp = Path(td) / "pred.jsonl"
            op = Path(td) / "out.json"
            tp.write_text(json.dumps(truth), encoding="utf-8")
            pp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            rc = scorer.main(["score", "--truth", str(tp), "--predictions", str(pp), "--out", str(op)])
            self.assertEqual(rc, 0)
            out = json.loads(op.read_text(encoding="utf-8"))
            self.assertEqual(out["arms"]["theta_0_frozen::stock"]["counts"], {"C": 2, "X": 0, "A": 0, "Fl": 0})


if __name__ == "__main__":
    unittest.main()
