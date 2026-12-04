"""Comprehensive SAFE CPU control & adversarial verification suite for WP-0050.

Owner: eld-rd-reviewer (non-author and held-out custodian).
Strictly CPU-only (zero GPU/torch/model access, zero reads of sealed WP-0050 or
WP-0049 held-out data). Uses ONLY clearly invented toy strings, toy geometries,
and constructed `wp49-raw/2` rows.

Covers:
1. All 7 preregistered negative controls:
   - NC1: same value elsewhere (no local-reading credit + wrong-owner lucky literal)
   - NC2: both readings exist at true cells, but wrong owner selected
   - NC3: missing / nonnumeric / out-of-range / degenerate native boxes
   - NC4: repeated emitted boxes, equal-score spatial ties, duplicate labels & collisions
   - NC5: multiple text items merged (label+value text merge & HTML table container union)
   - NC6: capped output with visible prefix (authoritative Fl kept separate from diagnostic)
   - NC7: clean native stop with omitted visible printed content
2. Independent raster-grounded oracle verifier adversarial tests on real in-memory PNGs:
   - Clean toy page passes intrinsic & full differential-mask/proof checks (0 undeclared ink)
   - Wrong owner mutations (target role, non-target owner, field-link mismatch)
   - Swapped marks mutations (swapped boxes, swapped label/value IDs)
   - Registration shifts (4-px shift intrinsic+proof fail; 1-px shift differential fail)
   - Undeclared extra painted text & forbidden PNG tEXt chunk detection
3. Exact Baidu-to-source-pixel conversion (`modeling_unlimitedocr.py:161-165`, S=999),
   strict `corrected_misread_same_location` gating, multi-label co-occurrence,
   three-way parity (`stock == observe == duplicate`), seven-role partitioning
   (`train` rejected), 48-row primary scoring, immutable 4-tier recheck priority
   (`P1 > P2 > P3 > P4` & frozen-order tie-break), 8-arm recheck comparison, and
   automated zero-leak public redaction verification.
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import oracle_verifier  # noqa: E402
import wp50_scorer as scorer  # noqa: E402

FONT_DIR = Path(r"C:\Windows\Fonts")
TOY_W, TOY_H = 1000, 1000  # Makes 0..999 Baidu coords nearly 1:1 with pixels for clean toy math


def _norm(box: list[int], w: int = TOY_W, h: int = TOY_H) -> tuple[int, int, int, int]:
    """Convert pixel box to integer Baidu 0..999 coordinates matching S=999."""
    return (
        int(round(box[0] * 999 / w)),
        int(round(box[1] * 999 / h)),
        int(round(box[2] * 999 / w)),
        int(round(box[3] * 999 / h)),
    )


def _blk(box_px: list[int], text: str, kind: str = "text", w: int = TOY_W, h: int = TOY_H) -> str:
    u0, v0, u1, v1 = _norm(box_px, w, h)
    return f"<BLOCK>{kind}[{u0}, {v0}, {u1}, {v1}]<FORK>{text}"


def _toy_page_truth(
    page_id: str = "toy_p1",
    *,
    stratum: str = "readable_recognition_controls",
    family: str = "TOY_F1",
    ref_val: str = "0417",
    amt_val: str = "$88.50",
    dist_code: str = "7731",
    dist_amt: str = "$19.25",
) -> dict[str, Any]:
    """Construct a clean 1000x1000 toy page truth with 8 well-separated items."""
    items = [
        {"id": "it_head", "role": "content", "owner": None, "text": "TOY LEDGER VOUCHER", "box": [100, 60, 520, 105]},
        {"id": "it_ref_lbl", "role": "label", "owner": "Reference", "text": "Reference:", "box": [100, 200, 270, 240]},
        {"id": "it_ref_val", "role": "value", "owner": "Reference", "text": ref_val, "box": [340, 200, 440, 240]},
        {"id": "it_amt_lbl", "role": "label", "owner": "Amount", "text": "Amount:", "box": [100, 300, 250, 340]},
        {"id": "it_amt_val", "role": "value", "owner": "Amount", "text": amt_val, "box": [340, 300, 480, 340]},
        {"id": "it_dist1_lbl", "role": "distractor", "owner": None, "text": "Batch:", "box": [560, 200, 680, 240]},
        {"id": "it_dist1_val", "role": "distractor", "owner": None, "text": dist_code, "box": [720, 200, 820, 240]},
        {"id": "it_dist2_lbl", "role": "distractor", "owner": None, "text": "Fee:", "box": [560, 300, 660, 340]},
        {"id": "it_dist2_val", "role": "distractor", "owner": None, "text": dist_amt, "box": [720, 300, 850, 340]},
        {"id": "it_foot", "role": "content", "owner": None, "text": "Toy test footer note.", "box": [100, 500, 460, 540]},
    ]
    return {
        "width": TOY_W,
        "height": TOY_H,
        "stratum": stratum,
        "family": family,
        "items": items,
        "fields": {
            "Reference": {"label_id": "it_ref_lbl", "value_id": "it_ref_val"},
            "Amount": {"label_id": "it_amt_lbl", "value_id": "it_amt_val"},
        },
    }


def _perfect_raw_for_truth(pt: dict[str, Any], overrides: dict[str, str] | None = None, omit_ids: set[str] | None = None) -> str:
    overrides = overrides or {}
    omit_ids = omit_ids or set()
    parts = []
    for it in pt["items"]:
        if it["id"] in omit_ids:
            continue
        txt = overrides.get(it["id"], it["text"])
        parts.append(_blk(it["box"], txt, w=pt["width"], h=pt["height"]))
    return "<PAGE>" + "\n".join(parts)


def _make_raw2_row(
    page_id: str,
    raw_text: str | None,
    *,
    checkpoint: str = "theta0-stock",
    checkpoint_sha256: str | None = None,
    arm: str = "stock",
    phase: str = "predict",
    label: str = "H",
    warm: bool = True,
    status: str = "ok",
    finish_reason: str | None = "stop",
    image_sha256: str = "a" * 64,
    token_ids: list[int] | None = None,
    n_selected: int = 8,
    wall_s: float = 12.5,
    rollbacks: int = 0,
    branch_equal_all: bool = True,
    raw_winner_equal_all: bool = True,
    one_entry_per_position: bool = True,
    alias_restored_all: bool = True,
    calls_identity: bool = True,
    tamper_committed_k0: bool = False,
    call_delta_override: int = 0,
) -> dict[str, Any]:
    if token_ids is None and raw_text is not None:
        # Deterministic content-sensitive toy token IDs
        h = hashlib.sha256(raw_text.encode("utf-8")).digest()
        token_ids = [100 + b for b in h[:24]]
    n_tok = len(token_ids) if token_ids is not None else None
    fwd_calls = (1 + n_tok) if n_tok is not None else None
    extra_calls = (n_selected if arm in ("duplicate", "repeat") else 0) + call_delta_override
    final_calls = (fwd_calls + extra_calls) if fwd_calls is not None else None
    raw_sha = scorer.sha256_bytes(raw_text.encode("utf-8")) if isinstance(raw_text, str) else None
    tok_sha = (
        scorer.sha256_bytes(json.dumps(token_ids, separators=(",", ":")).encode("utf-8"))
        if isinstance(token_ids, list)
        else None
    )
    row: dict[str, Any] = {
        "schema": "wp49-raw/2",
        "phase": phase,
        "label": label,
        "page_id": page_id,
        "image": f"{page_id}.png",
        "image_sha256": image_sha256,
        "image_size": [TOY_W, TOY_H],
        "arm": arm,
        "checkpoint": checkpoint,
        "checkpoint_sha256": checkpoint_sha256,
        "selector": None if arm == "stock" else "field-v1",
        "call_index": 1,
        "warm": warm,
        "status": status,
        "error": None if status in ("ok", "length") else f"MockError({status})",
        "finish_reason": finish_reason,
        "raw_text": raw_text,
        "raw_text_sha256": raw_sha,
        "token_ids": token_ids,
        "token_ids_sha256": tok_sha,
        "n_tokens": n_tok,
        "prompt_tokens": 300,
        "model_forward_calls": fwd_calls,
        "final_block_calls": final_calls,
        "final_block_basis": "derived from native loop source" if arm == "stock" else "counted by controller",
        "wall_s": wall_s,
        "native_time_s": wall_s - 0.2,
        "native_prefill_s": 0.3,
        "peak_allocated_bytes": 6_500_000_000,
        "peak_reserved_bytes": 7_000_000_000,
    }
    if arm != "stock":
        sel_list = []
        for idx in range(n_selected):
            k_dig = f"k_{page_id}_{checkpoint}_{idx}"
            if tamper_committed_k0 and idx == 0:
                k_dig += "_TAMPERED"
            entry = {"len": 301 + idx, "k": k_dig, "v": f"v_{idx}", "idx": f"i_{idx}", "rope": [idx, 0]}
            item: dict[str, Any] = {"k": idx + 1, "token_in": 50 + idx, "pos": 301 + idx, "committed": entry}
            if arm != "observe":
                item["branch0"] = entry
                item["branch_equal"] = branch_equal_all
                item["raw0"] = {"win": 77, "margin": 1.5, "finite": True}
                item["raw1"] = {"win": 77 if raw_winner_equal_all else 78, "margin": 1.5, "finite": True}
            sel_list.append(item)
        trace = [[s["k"], s["token_in"], s["pos"], s["committed"]] for s in sel_list]
        c_sha = scorer.sha256_bytes(json.dumps(trace, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        d_obj: dict[str, Any] = {
            "arm": arm,
            "selector": "field-v1",
            "final_block_calls": final_calls,
            "decode_calls": n_tok or 0,
            "prefills": 1,
            "n_selected": n_selected,
            "capped": 0,
            "rollbacks": rollbacks,
            "committed_state_sha256": c_sha,
            "bookkeeping_s": 0.15,
            "selected": sel_list,
            "calls_identity": calls_identity,
        }
        if arm == "duplicate":
            d_obj["branch_equal_all"] = n_selected > 0 and branch_equal_all
            d_obj["raw_winner_equal_all"] = n_selected > 0 and raw_winner_equal_all
        if arm != "observe":
            d_obj["one_entry_per_position"] = one_entry_per_position
            d_obj["alias_restored_all"] = alias_restored_all
        row["depth"] = d_obj
    return row


def _build_toy_rendered_png_fixture(tmpdir: Path) -> tuple[Path, Path, Path, Path]:
    """Render one real toy RGB PNG + bg PNG + truth.json + item-proofs.json in tmpdir."""
    w, h = 1400, 1100
    bg = Image.new("RGB", (w, h), (255, 255, 255))
    bdraw = ImageDraw.Draw(bg)
    bdraw.rectangle([60, 60, w - 60, h - 60], outline=(80, 90, 105), width=3)
    bg_arr = np.asarray(bg, dtype=np.uint8)
    final = bg.copy()
    fdraw = ImageDraw.Draw(final)

    f_bold = ImageFont.truetype(str(FONT_DIR / "georgia.ttf"), 44)
    f_reg = ImageFont.truetype(str(FONT_DIR / "georgia.ttf"), 40)

    specs = [
        ("t_hdr", "content", None, "TOY VERIFIER FIXTURE", (120, 110), f_bold),
        ("t_ref_l", "label", "Reference", "Reference:", (120, 260), f_bold),
        ("t_ref_v", "value", "Reference", "0389", (460, 260), f_bold),
        ("t_amt_l", "label", "Amount", "Amount:", (120, 390), f_bold),
        ("t_amt_v", "value", "Amount", "$1,240.50", (460, 390), f_bold),
        ("t_dst_l", "distractor", None, "Batch:", (120, 520), f_reg),
        ("t_dst_v", "distractor", None, "9012", (460, 520), f_reg),
        ("t_foot", "content", None, "Toy fixture footer line.", (120, 700), f_reg),
    ]
    ink = (18, 20, 24)
    items = []
    proofs: dict[str, dict[str, Any]] = {}
    for iid, role, owner, text, xy, font in specs:
        iso = bg.copy()
        ImageDraw.Draw(iso).text(xy, text, font=font, fill=ink)
        iso_arr = np.asarray(iso, dtype=np.uint8)
        mask = np.any(iso_arr != bg_arr, axis=2)
        ys, xs = np.nonzero(mask)
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        fdraw.text(xy, text, font=font, fill=ink)
        crop = iso_arr[y0:y1, x0:x1]
        sub_mask = mask[y0:y1, x0:x1].astype(np.uint8)
        items.append({"id": iid, "role": role, "owner": owner, "text": text, "box": [x0, y0, x1, y1]})
        proofs[iid] = {
            "unclipped_w": x1 - x0,
            "unclipped_h": y1 - y0,
            "unclipped_ink_count": int(mask.sum()),
            "crop_rgb_sha256": oracle_verifier.sha256_bytes(crop.tobytes()),
            "ink_mask_sha256": oracle_verifier.sha256_bytes(sub_mask.tobytes()),
        }

    in_dir = tmpdir / "input"
    bg_dir = tmpdir / "bg"
    in_dir.mkdir(parents=True, exist_ok=True)
    bg_dir.mkdir(parents=True, exist_ok=True)

    pid = "toy_r01"
    png_path = in_dir / f"{pid}.png"
    buf = io.BytesIO()
    final.save(buf, format="PNG", pnginfo=None)
    png_bytes = buf.getvalue()
    png_path.write_bytes(png_bytes)

    bg_path = bg_dir / f"{pid}_bg.png"
    bg.save(bg_path, format="PNG", pnginfo=None)

    (in_dir / "pages.json").write_text(
        json.dumps({"pages": [{"id": pid, "image": f"{pid}.png", "sha256": oracle_verifier.sha256_bytes(png_bytes)}]}, indent=2),
        encoding="utf-8",
    )
    truth_path = tmpdir / "truth.json"
    truth_doc = {
        "pages": {
            pid: {
                "width": w,
                "height": h,
                "stratum": "readable_recognition_controls",
                "family": "TOY_RENDER_1",
                "items": items,
                "fields": {
                    "Reference": {"label_id": "t_ref_l", "value_id": "t_ref_v"},
                    "Amount": {"label_id": "t_amt_l", "value_id": "t_amt_v"},
                },
            }
        }
    }
    truth_path.write_text(json.dumps(truth_doc, indent=2), encoding="utf-8")
    proofs_path = tmpdir / "proofs.json"
    proofs_path.write_text(json.dumps({"pages": {pid: proofs}}, indent=2), encoding="utf-8")
    return in_dir, truth_path, bg_dir, proofs_path


# ---------------------------------------------------------------------------
# Test Suite 1: Preregistered Negative Controls (NC1 - NC7)
# ---------------------------------------------------------------------------

class TestPreregisteredNegativeControls(unittest.TestCase):
    def test_nc1_same_value_elsewhere_earns_zero_local_or_wrong_owner_credit(self) -> None:
        pt = _toy_page_truth(ref_val="0417", amt_val="$88.50", dist_code="0417")
        # Case A: Target Reference value cell omitted, while distractor prints exact "0417" elsewhere
        raw_omit = _perfect_raw_for_truth(pt, omit_ids={"it_ref_val"})
        ev_omit = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_omit), pt)
        ref_f = ev_omit["fields"]["Reference"]
        self.assertEqual(ref_f["located_value_status"], "omitted_or_unlocated")
        self.assertFalse(ref_f["located_value_exact"])
        self.assertTrue(ref_f["located_value_elsewhere_diagnostic"])

        # Case B: Reference value omitted at its true box, and distractor sits right next to Reference label
        # carrying the same literal "0417" -> selector binds distractor box (wrong owner lucky literal!)
        raw_wrong_owner_same_val = "<PAGE>" + "\n".join(
            [
                _blk([100, 60, 520, 105], "TOY LEDGER VOUCHER"),
                _blk([560, 200, 680, 240], "Reference:"),  # label misplaced at distractor label spot
                _blk([720, 200, 820, 240], "0417"),        # distractor box holds same literal "0417"
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.50"),
            ]
        )
        ev_lucky = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_wrong_owner_same_val), pt)
        rf = ev_lucky["fields"]["Reference"]
        self.assertEqual(rf["wp49_outcome"], "C")  # Value-only selector sees exact literal
        self.assertEqual(rf["provenance"]["provenance_class"], "wrong_owner_distractor")
        self.assertTrue(rf["is_wrong_owner_selected_bind"])
        self.assertEqual(rf["end_to_end_located_outcome"], "X_WRONG_OWNER_SAME_LITERAL")
        self.assertTrue(rf["is_located_wrong"])
        self.assertEqual(rf["located_value_status"], "omitted_or_unlocated")

    def test_nc2_both_readings_exist_at_true_boxes_but_wrong_owner_selected(self) -> None:
        pt = _toy_page_truth(ref_val="0417", amt_val="$88.50", dist_code="7731", dist_amt="$19.25")
        # Both true value cells emit exact literals, but Reference label's box sits directly left of
        # distractor Batch's value box so frozen selector binds Reference -> distractor 7731!
        raw = "<PAGE>" + "\n".join(
            [
                _blk([100, 60, 520, 105], "TOY LEDGER VOUCHER"),
                _blk([100, 200, 270, 240], "Batch:"),        # swapped label text at Reference label box
                _blk([340, 200, 440, 240], "0417"),          # true Reference value box reads EXACT 0417!
                _blk([560, 200, 680, 240], "Reference:"),    # Reference label emitted at Batch label box
                _blk([720, 200, 820, 240], "7731"),          # distractor Batch value box reads 7731
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.50"),
                _blk([560, 300, 660, 340], "Fee:"),
                _blk([720, 300, 850, 340], "$19.25"),
                _blk([100, 500, 460, 540], "Toy test footer note."),
            ]
        )
        ev = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw), pt)
        self.assertEqual(ev["fields"]["Reference"]["located_value_status"], "L_EXACT")
        self.assertEqual(ev["fields"]["Amount"]["located_value_status"], "L_EXACT")
        self.assertEqual(ev["fields"]["Reference"]["wp49_outcome"], "X")
        self.assertEqual(ev["fields"]["Reference"]["provenance"]["provenance_class"], "wrong_owner_distractor")
        self.assertEqual(ev["fields"]["Reference"]["end_to_end_located_outcome"], "X_WRONG_OWNER")
        self.assertTrue(ev["fields"]["Reference"]["is_wrong_owner_selected_bind"])

    def test_nc3_missing_nonnumeric_degenerate_out_of_range_boxes(self) -> None:
        pt = _toy_page_truth()
        # Unboxed plain text: selector posts exact values, but provenance MUST stay unknown (never inferred!)
        raw_plain = "Reference: 0417\nAmount: $88.50"
        ev_plain = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_plain), pt)
        self.assertEqual(ev_plain["fields"]["Reference"]["located_value_status"], "unlocated_no_valid_box")
        self.assertEqual(ev_plain["fields"]["Reference"]["wp49_outcome"], "C")
        self.assertEqual(ev_plain["fields"]["Reference"]["provenance"]["provenance_class"], "unknown_unboxed_or_invalid_box")
        self.assertEqual(ev_plain["fields"]["Reference"]["end_to_end_located_outcome"], "C_UNPROVENANCED")

        # Nonnumeric, degenerate, and out-of-range native boxes
        raw_bad = (
            "<PAGE>"
            "<BLOCK>text[abc, 200, 440, 240]<FORK>0417\n"
            "<BLOCK>text[340, 300, 340, 340]<FORK>$88.50\n"
            "<BLOCK>text[-10, 60, 520, 105]<FORK>TOY LEDGER VOUCHER\n"
            "<BLOCK>text[100, 500, 1050, 540]<FORK>Toy test footer note."
        )
        parsed = scorer.parse_emitted_blocks(raw_bad, pt["width"], pt["height"])
        self.assertEqual(parsed["counts"]["valid_box_blocks"], 0)
        self.assertEqual(parsed["counts"]["invalid_box_blocks"], 4)
        ev_bad = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_bad), pt)
        self.assertEqual(ev_bad["fields"]["Reference"]["located_value_status"], "unlocated_no_valid_box")
        self.assertEqual(ev_bad["fields"]["Amount"]["located_value_status"], "unlocated_no_valid_box")

    def test_nc4_repeated_boxes_spatial_ties_and_duplicate_labels(self) -> None:
        pt = _toy_page_truth()
        # Case A: Two equal-score overlapping blocks on Reference value -> ambiguous_spatial_tie
        # Case B: Two unequal-score blocks on Amount value -> duplicate_emitted_box
        raw = "<PAGE>" + "\n".join(
            [
                _blk([100, 200, 270, 240], "Reference:"),
                _blk([340, 200, 440, 240], "0417"),
                _blk([341, 200, 441, 240], "0418"),  # IoU delta <= 0.05 -> spatial tie!
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.50"),  # IoU ~1.0
                _blk([320, 285, 510, 355], "$88.50"),  # IoU ~0.42 (delta > 0.05) -> duplicate_emitted_box!
            ]
        )
        ev = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw), pt)
        self.assertEqual(ev["fields"]["Reference"]["located_value_status"], "ambiguous_spatial_tie")
        self.assertFalse(ev["fields"]["Reference"]["located_value_exact"])
        self.assertEqual(ev["fields"]["Amount"]["located_value_status"], "duplicate_emitted_box")
        self.assertFalse(ev["fields"]["Amount"]["located_value_exact"])

        # Case C: Duplicate target labels -> selector abstains A ('duplicate_label')
        raw_dup_lbl = (
            "<PAGE>"
            + _blk([100, 200, 270, 240], "Reference:") + "\n"
            + _blk([340, 200, 440, 240], "0417") + "\n"
            + _blk([560, 200, 680, 240], "Reference:") + "\n"
            + _blk([720, 200, 820, 240], "0417")
        )
        ev_dl = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_dup_lbl), pt)
        self.assertEqual(ev_dl["fields"]["Reference"]["wp49_outcome"], "A")
        self.assertEqual(ev_dl["fields"]["Reference"]["selector_reason"], "duplicate_label")

    def test_nc5_multiple_text_items_merged_and_table_union_distinguished_from_single_cell(self) -> None:
        pt = _toy_page_truth()
        # Case A: Label+Value merged into ONE text block -> merged_multi_item & C_UNION (NOT L_EXACT, NOT C_CELL!)
        raw_merged = "<PAGE>" + "\n".join(
            [
                _blk([100, 200, 440, 240], "Reference: 0417"),
                _blk([100, 300, 480, 340], "Amount: $88.50"),
            ]
        )
        ev_m = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_merged), pt)
        self.assertEqual(ev_m["fields"]["Reference"]["located_value_status"], "merged_multi_item")
        self.assertEqual(ev_m["fields"]["Reference"]["located_value_subkind"], "merged_text_block")
        self.assertFalse(ev_m["fields"]["Reference"]["located_value_exact"])
        self.assertEqual(ev_m["fields"]["Reference"]["wp49_outcome"], "C")
        self.assertEqual(ev_m["fields"]["Reference"]["provenance"]["provenance_class"], "union_same_field_label_and_value")
        self.assertFalse(ev_m["fields"]["Reference"]["provenance"]["is_single_marked_cell"])
        self.assertTrue(ev_m["fields"]["Reference"]["provenance"]["is_union_or_table"])
        self.assertEqual(ev_m["fields"]["Reference"]["end_to_end_located_outcome"], "C_UNION")

        # Case B: HTML table container box covering all 4 target items -> merged_table_container & C_UNION!
        raw_tbl = (
            "<PAGE>"
            + _blk(
                [95, 195, 490, 345],
                "<table><tr><td>Reference</td><td>0417</td></tr><tr><td>Amount</td><td>$88.50</td></tr></table>",
                kind="table",
            )
        )
        ev_t = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_tbl), pt)
        self.assertEqual(ev_t["fields"]["Reference"]["located_value_status"], "merged_multi_item")
        self.assertEqual(ev_t["fields"]["Reference"]["located_value_subkind"], "merged_table_container")
        self.assertEqual(ev_t["fields"]["Reference"]["provenance"]["provenance_class"], "union_table_container_includes_target")
        self.assertEqual(ev_t["fields"]["Reference"]["end_to_end_located_outcome"], "C_UNION")

        # Case C: Table container box sitting strictly over distractors (excludes target value!) -> wrong_owner_union_excludes_target
        raw_bad_tbl = (
            "<PAGE>"
            + _blk(
                [555, 195, 860, 345],
                "<table><tr><td>Reference</td><td>7731</td></tr></table>",
                kind="table",
            )
        )
        ev_bt = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_bad_tbl), pt)
        self.assertEqual(ev_bt["fields"]["Reference"]["provenance"]["provenance_class"], "wrong_owner_union_excludes_target")
        self.assertTrue(ev_bt["fields"]["Reference"]["is_wrong_owner_selected_bind"])
        self.assertEqual(ev_bt["fields"]["Reference"]["end_to_end_located_outcome"], "X_WRONG_OWNER")

    def test_nc6_capped_length_with_visible_prefix_kept_separate_from_authoritative_fl(self) -> None:
        pt = _toy_page_truth()
        # Truncated prefix already has Reference exact (0417) and Amount wrong ($88.00)
        raw_prefix = "<PAGE>" + "\n".join(
            [
                _blk([100, 60, 520, 105], "TOY LEDGER VOUCHER"),
                _blk([100, 200, 270, 240], "Reference:"),
                _blk([340, 200, 440, 240], "0417"),
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.00"),
            ]
        )
        row_cap = _make_raw2_row("toy_p1", raw_prefix, status="length", finish_reason="length")
        ev_cap = scorer.evaluate_page_arm(row_cap, pt)

        # Authoritative MUST remain Fl / unobservable_capped_length
        self.assertFalse(ev_cap["authoritative_stopped"])
        self.assertEqual(ev_cap["termination"], "capped_length")
        for fld in ("Reference", "Amount"):
            self.assertEqual(ev_cap["fields"][fld]["wp49_outcome"], "Fl")
            self.assertEqual(ev_cap["fields"][fld]["end_to_end_located_outcome"], "Fl")
            self.assertEqual(ev_cap["fields"][fld]["located_value_status"], "unobservable_capped_length")
            self.assertFalse(ev_cap["fields"][fld]["located_value_exact"])

        # Diagnostic separately preserves what was visible before the cap
        cd = ev_cap["capped_prefix_diagnostic"]
        self.assertIsNotNone(cd)
        self.assertEqual(cd["fields"]["Reference"]["located_value_status"], "L_EXACT")
        self.assertEqual(cd["fields"]["Amount"]["located_value_status"], "L_WRONG")

        # Transition from capped -> clean stop is NEVER counted as 'corrected_misread_same_location'!
        ev_stop = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", _perfect_raw_for_truth(pt)), pt)
        tr_ref = scorer.classify_field_transition(ev_cap, ev_stop, "Reference")
        tr_amt = scorer.classify_field_transition(ev_cap, ev_stop, "Amount")
        self.assertTrue(tr_ref["events"]["recovered_from_truncation_cap"])
        self.assertFalse(tr_ref["events"]["corrected_misread_same_location"])
        self.assertEqual(tr_ref["capped_recovery_prefix_class"], "capped_prefix_already_had_target_exact")
        self.assertTrue(tr_amt["events"]["recovered_from_truncation_cap"])
        self.assertFalse(tr_amt["events"]["corrected_misread_same_location"])
        self.assertEqual(tr_amt["capped_recovery_prefix_class"], "capped_prefix_had_target_wrong")

    def test_nc7_clean_native_stop_with_omitted_visible_content_flagged(self) -> None:
        pt = _toy_page_truth()
        # Clean native stop omits footer and one distractor pair (3 of 10 items omitted)
        raw = _perfect_raw_for_truth(pt, omit_ids={"it_foot", "it_dist2_lbl", "it_dist2_val"})
        ev = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw), pt)
        self.assertEqual(ev["termination"], "clean_native_stop")
        self.assertTrue(ev["clean_stop_with_omitted_visible_content"])
        self.assertEqual(ev["content_all"]["total_items"], 10)
        self.assertEqual(ev["content_all"]["single_cell_exact_count"], 7)
        self.assertEqual(ev["content_all"]["omitted_or_unlocated_count"], 3)
        self.assertAlmostEqual(ev["content_all"]["fraction_omitted_or_unlocated"], 0.3)
        self.assertEqual(ev["fields"]["Reference"]["end_to_end_located_outcome"], "C_CELL")
        self.assertEqual(ev["fields"]["Amount"]["end_to_end_located_outcome"], "C_CELL")


# ---------------------------------------------------------------------------
# Test Suite 2: Adversarial Oracle Verifier Tests (Wrong Owner, Swapped Marks, Shifts)
# ---------------------------------------------------------------------------

class TestOracleVerifierAdversarial(unittest.TestCase):
    def test_clean_fixture_passes_and_adversarial_mutations_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            in_dir, truth_path, bg_dir, proofs_path = _build_toy_rendered_png_fixture(root)

            # 1. Clean baseline passes both intrinsic-only and full proof verification
            res_intr = oracle_verifier.verify_cohort(in_dir, truth_path, expected_pages=1)
            self.assertTrue(res_intr["passed"], res_intr["errors"])
            res_full = oracle_verifier.verify_cohort(in_dir, truth_path, bg_dir=bg_dir, proofs_path=proofs_path, expected_pages=1)
            self.assertTrue(res_full["passed"], res_full["errors"])
            self.assertEqual(res_full["total_undeclared_ink_pixels"], 0)
            self.assertTrue(res_full["all_proof_items_verified"])

            orig_truth = json.loads(truth_path.read_text(encoding="utf-8"))

            # 2. Wrong owner mutation A: fields["Reference"]["value_id"] points to Amount's value item
            t_wo = json.loads(json.dumps(orig_truth))
            t_wo["pages"]["toy_r01"]["fields"]["Reference"]["value_id"] = "t_amt_v"
            p_wo = root / "truth_wo.json"
            p_wo.write_text(json.dumps(t_wo), encoding="utf-8")
            r_wo = oracle_verifier.verify_cohort(in_dir, p_wo, expected_pages=1)
            self.assertFalse(r_wo["passed"])
            self.assertTrue(any("WRONG_OWNER_OR_ROLE_FOR_FIELD_VALUE" in e for e in r_wo["errors"]))

            # 3. Wrong owner mutation B: distractor claims owner="Reference"
            t_wo2 = json.loads(json.dumps(orig_truth))
            for it in t_wo2["pages"]["toy_r01"]["items"]:
                if it["id"] == "t_dst_v":
                    it["owner"] = "Reference"
            p_wo2 = root / "truth_wo2.json"
            p_wo2.write_text(json.dumps(t_wo2), encoding="utf-8")
            r_wo2 = oracle_verifier.verify_cohort(in_dir, p_wo2, expected_pages=1)
            self.assertFalse(r_wo2["passed"])
            self.assertTrue(any("WRONG_OWNER_NON_TARGET_HAS_OWNER" in e for e in r_wo2["errors"]))

            # 4. Swapped marks mutation: swap box coords of Reference value & Amount value
            t_sw = json.loads(json.dumps(orig_truth))
            its = {it["id"]: it for it in t_sw["pages"]["toy_r01"]["items"]}
            its["t_ref_v"]["box"], its["t_amt_v"]["box"] = its["t_amt_v"]["box"], its["t_ref_v"]["box"]
            p_sw = root / "truth_sw.json"
            p_sw.write_text(json.dumps(t_sw), encoding="utf-8")
            r_sw = oracle_verifier.verify_cohort(in_dir, p_sw, bg_dir=bg_dir, proofs_path=proofs_path, expected_pages=1)
            self.assertFalse(r_sw["passed"])
            self.assertTrue(any("SWAPPED_MARK_CROP_HASH_MISMATCH" in e or "SWAPPED_OR_CLIPPED_DIM_MISMATCH" in e for e in r_sw["errors"]))

            # 5. Registration shift mutation A (+4 px): fails BOTH intrinsic AND full proof!
            t_sh4 = json.loads(json.dumps(orig_truth))
            for it in t_sh4["pages"]["toy_r01"]["items"]:
                if it["id"] == "t_ref_v":
                    x0, y0, x1, y1 = it["box"]
                    it["box"] = [x0 + 4, y0, x1 + 4, y1]
            p_sh4 = root / "truth_sh4.json"
            p_sh4.write_text(json.dumps(t_sh4), encoding="utf-8")
            r_sh4_intr = oracle_verifier.verify_cohort(in_dir, p_sh4, expected_pages=1)
            self.assertFalse(r_sh4_intr["passed"])
            self.assertTrue(any("REGISTRATION_SHIFT_OR_UNTIGHT_BOX" in e or "INTRINSIC_CLIPPED_INK_BLEED" in e for e in r_sh4_intr["errors"]))
            r_sh4_full = oracle_verifier.verify_cohort(in_dir, p_sh4, bg_dir=bg_dir, proofs_path=proofs_path, expected_pages=1)
            self.assertFalse(r_sh4_full["passed"])
            self.assertTrue(any("UNDECLARED_INK_PIXELS" in e for e in r_sh4_full["errors"]))

            # 6. Registration shift mutation B (+1 px): fails full differential mask!
            t_sh1 = json.loads(json.dumps(orig_truth))
            for it in t_sh1["pages"]["toy_r01"]["items"]:
                if it["id"] == "t_ref_v":
                    x0, y0, x1, y1 = it["box"]
                    it["box"] = [x0 + 1, y0, x1 + 1, y1]
            p_sh1 = root / "truth_sh1.json"
            p_sh1.write_text(json.dumps(t_sh1), encoding="utf-8")
            r_sh1 = oracle_verifier.verify_cohort(in_dir, p_sh1, bg_dir=bg_dir, proofs_path=proofs_path, expected_pages=1)
            self.assertFalse(r_sh1["passed"])
            self.assertTrue(any("CLIPPED_INK_BLEED_OUTSIDE_BOX" in e for e in r_sh1["errors"]))

            # 7. Undeclared extra text painted on PNG -> fails UNDECLARED_INK_PIXELS
            in_extra = root / "input_extra"
            in_extra.mkdir()
            im_mod = Image.open(in_dir / "toy_r01.png").convert("RGB")
            ImageDraw.Draw(im_mod).text((900, 900), "HIDDEN NOTE", fill=(10, 10, 10))
            buf = io.BytesIO()
            im_mod.save(buf, format="PNG", pnginfo=None)
            mb = buf.getvalue()
            (in_extra / "toy_r01.png").write_bytes(mb)
            (in_extra / "pages.json").write_text(
                json.dumps({"pages": [{"id": "toy_r01", "image": "toy_r01.png", "sha256": oracle_verifier.sha256_bytes(mb)}]}),
                encoding="utf-8",
            )
            r_extra = oracle_verifier.verify_cohort(in_extra, truth_path, bg_dir=bg_dir, proofs_path=proofs_path, expected_pages=1)
            self.assertFalse(r_extra["passed"])
            self.assertTrue(any("UNDECLARED_INK_PIXELS" in e for e in r_extra["errors"]))

            # 8. Forbidden PNG tEXt chunk -> fails FORBIDDEN_PNG_TEXT_CHUNKS
            in_txt = root / "input_textchunk"
            in_txt.mkdir()
            pnginfo = PngImagePlugin.PngInfo()
            pnginfo.add_text("Secret", "ShouldFail")
            buf2 = io.BytesIO()
            Image.open(in_dir / "toy_r01.png").save(buf2, format="PNG", pnginfo=pnginfo)
            tb = buf2.getvalue()
            (in_txt / "toy_r01.png").write_bytes(tb)
            (in_txt / "pages.json").write_text(
                json.dumps({"pages": [{"id": "toy_r01", "image": "toy_r01.png", "sha256": oracle_verifier.sha256_bytes(tb)}]}),
                encoding="utf-8",
            )
            r_tc = oracle_verifier.verify_cohort(in_txt, truth_path, expected_pages=1)
            self.assertFalse(r_tc["passed"])
            self.assertTrue(any("FORBIDDEN_PNG_TEXT_CHUNKS" in e for e in r_tc["errors"]))


# ---------------------------------------------------------------------------
# Test Suite 3: Transitions, 48-Row Scoring, Parity, Recheck Priority & Leak Audit
# ---------------------------------------------------------------------------

class TestScoringParityRecheckAndRedaction(unittest.TestCase):
    def test_baidu_coord_conversion_and_true_corrected_misread_gating(self) -> None:
        self.assertEqual(scorer.convert_baidu_box_to_pixels((0, 0, 999, 999), 2400, 3000), [0.0, 0.0, 2400.0, 3000.0])
        self.assertEqual(scorer.convert_baidu_box_to_pixels((0, 0, 1000, 1000), 2400, 3000), [0.0, 0.0, 2400.0, 3000.0])

        pt = _toy_page_truth(ref_val="0417", amt_val="$88.50")
        ev_wrong = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", _perfect_raw_for_truth(pt, overrides={"it_ref_val": "0418"})), pt)
        ev_exact = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", _perfect_raw_for_truth(pt)), pt)
        ev_omit = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", _perfect_raw_for_truth(pt, omit_ids={"it_ref_val"})), pt)

        # True wrong-to-exact at same cell (both stopped) -> corrected_misread_same_location = True!
        tr_corr = scorer.classify_field_transition(ev_wrong, ev_exact, "Reference")
        self.assertTrue(tr_corr["events"]["corrected_misread_same_location"])
        self.assertFalse(tr_corr["events"]["newly_present_after_clean_stop"])

        # Omitted -> exact (both stopped) -> newly_present_exact_after_clean_stop = True, corrected_misread = False!
        tr_new = scorer.classify_field_transition(ev_omit, ev_exact, "Reference")
        self.assertFalse(tr_new["events"]["corrected_misread_same_location"])
        self.assertTrue(tr_new["events"]["newly_present_exact_after_clean_stop"])

        # Regressed exact -> wrong at same cell -> regressed_misread_same_location = True!
        tr_reg = scorer.classify_field_transition(ev_exact, ev_wrong, "Reference")
        self.assertTrue(tr_reg["events"]["regressed_misread_same_location"])
        self.assertTrue(tr_reg["events"]["end_to_end_new_wrong_wp49"])

    def test_full_48_row_primary_scoring_parity_recheck_priority_and_leak_audit(self) -> None:
        # Build 6 toy pages (2 per stratum) and 48 primary rows + 2 warmups + 1 smoke + 8 recheck rows
        strata = [
            ("long_termination_stress", "TOY_L1"),
            ("long_termination_stress", "TOY_L2"),
            ("spatial_ownership_distractors", "TOY_D1"),
            ("spatial_ownership_distractors", "TOY_D2"),
            ("readable_recognition_controls", "TOY_R1"),
            ("readable_recognition_controls", "TOY_R2"),
        ]
        page_ids = [f"tp_{i}" for i in range(1, 7)]
        truth_pages: dict[str, Any] = {}
        pages_list = []
        for idx, (pid, (st, fam)) in enumerate(zip(page_ids, strata)):
            truth_pages[pid] = _toy_page_truth(
                pid,
                stratum=st,
                family=fam,
                ref_val=f"0{idx+1}2{idx+3}",
                amt_val=f"${(idx+1)*100 + 25}.{idx+1}0",
                dist_code=f"9{idx}8{idx}",
                dist_amt=f"${15+idx}.45",
            )
            pages_list.append({"id": pid, "image": f"{pid}.png", "sha256": f"{idx+1:064x}"})

        truth_doc = {"pages": truth_pages}
        pages_doc = {"pages": pages_list}
        fit_sha = "f" * 64

        rows: list[dict[str, Any]] = [
            # Excluded warmup & smoke roles
            _make_raw2_row("tp_1", _perfect_raw_for_truth(truth_pages["tp_1"]), warm=False, label="warmup", image_sha256=f"{1:064x}"),
            _make_raw2_row("tp_1", _perfect_raw_for_truth(truth_pages["tp_1"]), phase="smoke", label="smoke", image_sha256=f"{1:064x}"),
        ]

        # Scenario:
        # - theta0-stock: all 4 arms perfect on all 6 pages
        # - fitted:
        #   - tp_1 (ord 1): capped_length on stock/obs/dup -> clean stop on repeat (P3 trigger!)
        #   - tp_2 (ord 2): clean exact on stock/obs/dup -> wrong-owner distractor bind on repeat (P2 trigger!)
        #   - tp_4 (ord 4): clean wrong literal ("9999") at Reference on stock/obs/dup -> exact on repeat (P1 trigger!)
        #   - tp_3, tp_5, tp_6: exact on all 4 arms
        # Under immutable priority P1 > P2 > P3 > P4, tp_4 MUST be selected for recheck!
        for idx, pid in enumerate(page_ids):
            pt = truth_pages[pid]
            img_sha = f"{idx+1:064x}"
            raw_perf = _perfect_raw_for_truth(pt)

            for arm in scorer.ALL_ARMS:
                rows.append(_make_raw2_row(pid, raw_perf, checkpoint="theta0-stock", arm=arm, image_sha256=img_sha))

            # Fitted arms
            if pid == "tp_1":
                raw_short_cap = "<PAGE>" + _blk(pt["items"][0]["box"], pt["items"][0]["text"])
                for arm in ("stock", "observe", "duplicate"):
                    rows.append(_make_raw2_row(pid, raw_short_cap, checkpoint="fitted", checkpoint_sha256=fit_sha, arm=arm, status="length", finish_reason="length", image_sha256=img_sha))
                rows.append(_make_raw2_row(pid, raw_perf, checkpoint="fitted", checkpoint_sha256=fit_sha, arm="repeat", image_sha256=img_sha))
            elif pid == "tp_2":
                for arm in ("stock", "observe", "duplicate"):
                    rows.append(_make_raw2_row(pid, raw_perf, checkpoint="fitted", checkpoint_sha256=fit_sha, arm=arm, image_sha256=img_sha))
                # repeat binds Reference to distractor box (wrong owner!)
                raw_wo = "<PAGE>" + "\n".join(
                    [
                        _blk([100, 60, 520, 105], "TOY LEDGER VOUCHER"),
                        _blk([100, 200, 270, 240], "Batch:"),
                        _blk([340, 200, 440, 240], pt["items"][2]["text"]),
                        _blk([560, 200, 680, 240], "Reference:"),
                        _blk([720, 200, 820, 240], pt["items"][6]["text"]),
                        _blk([100, 300, 250, 340], "Amount:"),
                        _blk([340, 300, 480, 340], pt["items"][4]["text"]),
                        _blk([560, 300, 660, 340], "Fee:"),
                        _blk([720, 300, 850, 340], pt["items"][8]["text"]),
                        _blk([100, 500, 460, 540], "Toy test footer note."),
                    ]
                )
                rows.append(_make_raw2_row(pid, raw_wo, checkpoint="fitted", checkpoint_sha256=fit_sha, arm="repeat", image_sha256=img_sha))
            elif pid == "tp_4":
                raw_mis = _perfect_raw_for_truth(pt, overrides={"it_ref_val": "0000"})
                for arm in ("stock", "observe", "duplicate"):
                    rows.append(_make_raw2_row(pid, raw_mis, checkpoint="fitted", checkpoint_sha256=fit_sha, arm=arm, image_sha256=img_sha))
                rows.append(_make_raw2_row(pid, raw_perf, checkpoint="fitted", checkpoint_sha256=fit_sha, arm="repeat", image_sha256=img_sha))
            else:
                for arm in scorer.ALL_ARMS:
                    rows.append(_make_raw2_row(pid, raw_perf, checkpoint="fitted", checkpoint_sha256=fit_sha, arm=arm, image_sha256=img_sha))

        # Add 8 separate recheck rows on tp_4 (exact reproduction of primary tp_4)
        pt4 = truth_pages["tp_4"]
        raw4_perf = _perfect_raw_for_truth(pt4)
        raw4_mis = _perfect_raw_for_truth(pt4, overrides={"it_ref_val": "0000"})
        for arm in scorer.ALL_ARMS:
            rows.append(_make_raw2_row("tp_4", raw4_perf, checkpoint="theta0-stock", arm=arm, phase="recheck", label="RC", image_sha256=f"{4:064x}"))
            rtxt = raw4_perf if arm == "repeat" else raw4_mis
            rows.append(_make_raw2_row("tp_4", rtxt, checkpoint="fitted", checkpoint_sha256=fit_sha, arm=arm, phase="recheck", label="RC", image_sha256=f"{4:064x}"))

        full = scorer.score_wp50_cohort(truth_doc, pages_doc, rows, expected_fitted_sha256=fit_sha, primary_freeze_sha256="c" * 64)
        self.assertTrue(full["valid_without_schema_errors"], full["schema_errors"])
        self.assertEqual(full["primary_page_arms_recorded"], 48)
        self.assertEqual(full["preserved_warmups_count"], 1)
        self.assertEqual(full["record_role_counts"]["smoke"], 1)
        self.assertEqual(full["record_role_counts"]["recheck"], 8)

        # Observe excluded from efficacy arms
        self.assertFalse(full["arms"]["theta0-stock::observe"]["is_efficacy_arm"])
        self.assertFalse(full["arms"]["fitted::observe"]["is_efficacy_arm"])
        self.assertTrue(full["arms"]["theta0-stock::stock"]["is_efficacy_arm"])

        # Three-way parity passes on both checkpoints
        self.assertTrue(full["parity"]["theta0-stock"]["repeat_efficacy_admissible"])
        self.assertTrue(full["parity"]["fitted"]["repeat_efficacy_admissible"])

        # Fitted duplicate -> repeat contrast captures all 3 distinct mechanisms cleanly!
        c_fit_rep = full["contrasts"]["fitted_duplicate_vs_repeat"]
        self.assertEqual(c_fit_rep["denominators"], {"pages": 6, "fields": 12})
        self.assertEqual(c_fit_rep["multi_label_event_counts"]["corrected_misread_same_location"], 1)
        self.assertEqual(c_fit_rep["multi_label_event_counts"]["newly_wrong_owner_selected_bind"], 1)
        self.assertEqual(c_fit_rep["multi_label_event_counts"]["recovered_from_truncation_cap"], 2)  # 2 fields on tp_1
        self.assertEqual(c_fit_rep["capped_recovery_prefix_breakdown"]["addition_after_truncation_missing_in_prefix"], 2)

        # Recheck priority selects tp_4 under P1 (beats P2 on tp_2 and P3 on tp_1!)
        rc_sel = full["recheck_selection"]
        self.assertEqual(rc_sel["selected_page_id"], "tp_4")
        self.assertEqual(rc_sel["priority_rank"], 1)
        self.assertEqual(rc_sel["priority_code"], "P1_same_location_wrong_to_correct")
        self.assertFalse(rc_sel["replaces_primary"])

        # 8-arm recheck comparison matches 100% and never replaces primary
        rc_cmp = full["recheck_comparison"]
        self.assertIsNotNone(rc_cmp)
        self.assertEqual(rc_cmp["arms_checked"], 8)
        self.assertTrue(rc_cmp["all_8_token_sequences_equal"])
        self.assertTrue(rc_cmp["all_8_codes_and_provenance_equal"])
        self.assertTrue(rc_cmp["all_depth_selected_state_traces_equal"])
        self.assertFalse(rc_cmp["replaces_primary"])

        # Safe redaction audit passes with 0 leaks & detects injected secret leaks!
        safe = scorer.build_public_safe_report(full, truth_doc)
        self.assertTrue(safe["redaction_audit"]["passed"])
        self.assertEqual(safe["redaction_audit"]["leaks_found"], 0)

        leaked = json.loads(json.dumps(safe))
        leaked["oops"] = truth_pages["tp_1"]["items"][2]["text"]  # inject toy Reference literal
        self.assertFalse(scorer.audit_no_secret_leaks(leaked, truth_doc)["passed"])

    def test_recheck_priority_tiers_p2_p3_p4_and_frozen_order_tiebreak(self) -> None:
        pt1 = _toy_page_truth("p1")
        pt2 = _toy_page_truth("p2")
        order = ["p1", "p2"]
        ev_perf1 = scorer.evaluate_page_arm(_make_raw2_row("p1", _perfect_raw_for_truth(pt1)), pt1)
        ev_perf2 = scorer.evaluate_page_arm(_make_raw2_row("p2", _perfect_raw_for_truth(pt2)), pt2)
        ev_cap2 = scorer.evaluate_page_arm(_make_raw2_row("p2", "<PAGE>", status="length", finish_reason="length"), pt2)

        # P4 fallback when nothing triggers -> chooses first family p1
        base = {
            ("theta0-stock", "duplicate"): {"p1": ev_perf1, "p2": ev_perf2},
            ("theta0-stock", "repeat"): {"p1": ev_perf1, "p2": ev_perf2},
            ("fitted", "duplicate"): {"p1": ev_perf1, "p2": ev_perf2},
            ("fitted", "repeat"): {"p1": ev_perf1, "p2": ev_perf2},
        }
        r4 = scorer.select_recheck_page(base, order)
        self.assertEqual((r4["selected_page_id"], r4["priority_rank"]), ("p1", 4))

        # P3 capped-to-stopped on p2 -> chooses p2
        base_p3 = dict(base)
        base_p3[("fitted", "duplicate")] = {"p1": ev_perf1, "p2": ev_cap2}
        r3 = scorer.select_recheck_page(base_p3, order)
        self.assertEqual((r3["selected_page_id"], r3["priority_rank"]), ("p2", 3))

        # P2 newly wrong-owner on p2 beats P3 on p1 -> chooses p2
        raw_wo2 = "<PAGE>" + "\n".join(
            [
                _blk([560, 200, 680, 240], "Reference:"),
                _blk([720, 200, 820, 240], "7731"),
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.50"),
            ]
        )
        ev_wo2 = scorer.evaluate_page_arm(_make_raw2_row("p2", raw_wo2), pt2)
        ev_cap1 = scorer.evaluate_page_arm(_make_raw2_row("p1", "<PAGE>", status="length", finish_reason="length"), pt1)
        base_p2 = dict(base)
        base_p2[("fitted", "duplicate")] = {"p1": ev_cap1, "p2": ev_perf2}
        base_p2[("fitted", "repeat")] = {"p1": ev_perf1, "p2": ev_wo2}
        r2 = scorer.select_recheck_page(base_p2, order)
        self.assertEqual((r2["selected_page_id"], r2["priority_rank"]), ("p2", 2))

        # Within P3 tie (both p1 and p2 qualify), chooses first family p1 in frozen order
        base_tie = dict(base)
        base_tie[("fitted", "duplicate")] = {"p1": ev_cap1, "p2": ev_cap2}
        rtie = scorer.select_recheck_page(base_tie, order)
        self.assertEqual((rtie["selected_page_id"], rtie["priority_rank"]), ("p1", 3))

    def test_parity_defect_detection_and_train_role_rejection(self) -> None:
        pt = _toy_page_truth("p1")
        raw = _perfect_raw_for_truth(pt)
        s = _make_raw2_row("p1", raw, arm="stock")
        o = _make_raw2_row("p1", raw, arm="observe")
        d_ok = _make_raw2_row("p1", raw, arm="duplicate")
        d_tamper = _make_raw2_row("p1", raw, arm="duplicate", tamper_committed_k0=True)
        d_vacuous = _make_raw2_row("p1", raw, arm="duplicate", n_selected=0)
        o_vacuous = _make_raw2_row("p1", raw, arm="observe", n_selected=0)
        d_bad_calls = _make_raw2_row("p1", raw, arm="duplicate", call_delta_override=1)

        self.assertTrue(scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": s}, {"p1": o}, {"p1": d_ok}, ["p1"])["repeat_efficacy_admissible"])
        p_tamp = scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": s}, {"p1": o}, {"p1": d_tamper}, ["p1"])
        self.assertFalse(p_tamp["passed"])
        self.assertFalse(p_tamp["repeat_efficacy_admissible"])
        p_vac = scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": s}, {"p1": o_vacuous}, {"p1": d_vacuous}, ["p1"])
        self.assertFalse(p_vac["non_vacuous"])
        self.assertFalse(p_vac["repeat_efficacy_admissible"])
        p_calls = scorer.verify_checkpoint_three_way_parity("theta0-stock", {"p1": s}, {"p1": o}, {"p1": d_bad_calls}, ["p1"])
        self.assertFalse(p_calls["passed"])

        # Train/fit record rejected fail-closed ('train absent')
        for bad_phase, bad_label in (("fit", "train"), ("train", "T"), ("predict", "train"), ("fit", "V")):
            with self.assertRaises(ValueError):
                scorer.classify_record_role(_make_raw2_row("p1", raw, phase=bad_phase, label=bad_label))

        # All 7 allowed non-train roles classified distinctly
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, warm=False, label="warmup")), "warmup")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="smoke", label="smoke")), "smoke")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="qualify-stock", label="S1")), "qual_stock")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="qualify-depth", label="D")), "qual_depth")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="predict", label="H")), "primary")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="recheck", label="RC")), "recheck")
        self.assertEqual(scorer.classify_record_role(_make_raw2_row("p1", raw, phase="recovery", label="recovery")), "recovery")

    def test_multilabel_cooccurrence_and_provenance_value_blindness(self) -> None:
        pt = _toy_page_truth(ref_val="0417", amt_val="$88.50", dist_code="7731")
        # Multi-label co-occurrence: capped_length -> clean_native_stop with newly wrong-owner bind!
        ev_cap = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", "<PAGE>", status="length", finish_reason="length"), pt)
        raw_wo = "<PAGE>" + "\n".join(
            [
                _blk([560, 200, 680, 240], "Reference:"),
                _blk([720, 200, 820, 240], "7731"),
                _blk([100, 300, 250, 340], "Amount:"),
                _blk([340, 300, 480, 340], "$88.50"),
            ]
        )
        ev_wo = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_wo), pt)
        tr = scorer.classify_field_transition(ev_cap, ev_wo, "Reference")
        for expected_evt in (
            "recovered_from_truncation_cap",
            "newly_wrong_owner_selected_bind",
            "end_to_end_new_wrong_wp49",
            "end_to_end_new_wrong_located",
        ):
            self.assertTrue(tr["events"][expected_evt], f"Expected co-occurring event {expected_evt}")
        self.assertFalse(tr["events"]["corrected_misread_same_location"])

        # Value-blind provenance invariance: changing truth text without changing boxes leaves provenance identical
        pt_swapped_text = json.loads(json.dumps(pt))
        for it in pt_swapped_text["items"]:
            if it["id"] == "it_dist1_val":
                it["text"] = "0417"
            elif it["id"] == "it_ref_val":
                it["text"] = "9999"
        ev_wo_alt = scorer.evaluate_page_arm(_make_raw2_row("toy_p1", raw_wo), pt_swapped_text)
        self.assertEqual(ev_wo["fields"]["Reference"]["provenance"], ev_wo_alt["fields"]["Reference"]["provenance"])

    def test_reverse_item_spatial_tie_and_recheck_divergence_and_cli(self) -> None:
        # Reverse item tie: one emitted block overlaps two adjacent truth items symmetrically (equal IoU)
        pt = {
            "width": 1000,
            "height": 1000,
            "stratum": "spatial_ownership_distractors",
            "family": "TOY_TIE",
            "items": [
                {"id": "l_ref", "role": "label", "owner": "Reference", "text": "Reference:", "box": [100, 200, 250, 240]},
                {"id": "v_ref", "role": "value", "owner": "Reference", "text": "0417", "box": [300, 200, 400, 240]},
                {"id": "d_adj", "role": "distractor", "owner": None, "text": "7731", "box": [410, 200, 510, 240]},
                {"id": "l_amt", "role": "label", "owner": "Amount", "text": "Amount:", "box": [100, 320, 250, 360]},
                {"id": "v_amt", "role": "value", "owner": "Amount", "text": "$88.50", "box": [300, 320, 440, 360]},
            ],
            "fields": {
                "Reference": {"label_id": "l_ref", "value_id": "v_ref"},
                "Amount": {"label_id": "l_amt", "value_id": "v_amt"},
            },
        }
        # Emitted box [375, 200, 435, 240] overlaps v_ref by 25 px (cov=0.25, iou=25/135=0.185) and d_adj by 25 px (iou=0.185)
        # Neither hits tau_merge_cov=0.35 or tau_merge_iou=0.20, YET |iou1 - iou2| = 0 <= 0.05 with iou >= 0.10 -> spatial tie!
        raw_tie = "<PAGE>" + "\n".join(
            [
                _blk([100, 200, 250, 240], "Reference:"),
                _blk([375, 200, 435, 240], "0417"),
                _blk([100, 320, 250, 360], "Amount:"),
                _blk([300, 320, 440, 360], "$88.50"),
            ]
        )
        ev_tie = scorer.evaluate_page_arm(_make_raw2_row("p_tie", raw_tie), pt)
        self.assertEqual(ev_tie["fields"]["Reference"]["located_value_status"], "ambiguous_spatial_tie")
        self.assertEqual(ev_tie["fields"]["Reference"]["provenance"]["provenance_class"], "ambiguous_spatial_tie")
        self.assertEqual(ev_tie["fields"]["Reference"]["end_to_end_located_outcome"], "C_UNPROVENANCED")

        # Recheck divergence detection (mutated token & trace on fitted::repeat)
        pt1 = _toy_page_truth("p1")
        raw1 = _perfect_raw_for_truth(pt1)
        fit_sha = "f" * 64
        prim = {}
        rc = {}
        for ckpt in scorer.CHECKPOINTS:
            csha = None if ckpt == "theta0-stock" else fit_sha
            for arm in scorer.ALL_ARMS:
                r_p = _make_raw2_row("p1", raw1, checkpoint=ckpt, checkpoint_sha256=csha, arm=arm)
                prim[(ckpt, arm)] = r_p
                if ckpt == "fitted" and arm == "repeat":
                    toks_mod = list(r_p["token_ids"])
                    toks_mod[5] += 1
                    rc[(ckpt, arm)] = _make_raw2_row(
                        "p1", raw1, checkpoint=ckpt, checkpoint_sha256=csha, arm=arm,
                        token_ids=toks_mod, tamper_committed_k0=True,
                    )
                else:
                    rc[(ckpt, arm)] = dict(r_p)
        cmp_res = scorer.compare_recheck_8arms("p1", pt1, prim, rc)
        self.assertFalse(cmp_res["replaces_primary"])
        self.assertFalse(cmp_res["all_8_token_sequences_equal"])
        self.assertFalse(cmp_res["all_depth_selected_state_traces_equal"])
        fit_rep_entry = next(a for a in cmp_res["arms"] if a["checkpoint"] == "fitted" and a["arm"] == "repeat")
        self.assertEqual(fit_rep_entry["first_differing_token_index"], 5)
        self.assertFalse(fit_rep_entry["selected_state_trace_equal"])

        # End-to-end CLI score check on a minimal temp directory
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            in_dir = root / "in"
            in_dir.mkdir()
            (in_dir / "pages.json").write_text(
                json.dumps({"pages": [{"id": "p1", "image": "p1.png", "sha256": "a" * 64}]}),
                encoding="utf-8",
            )
            truth_p = root / "truth.json"
            truth_p.write_text(json.dumps({"pages": {"p1": pt1}}), encoding="utf-8")
            raw_p = root / "raw.jsonl"
            raw_p.write_text("\n".join(json.dumps(r) for r in prim.values()) + "\n", encoding="utf-8")
            import contextlib
            safe_out = root / "safe.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc_code = scorer.main(
                    [
                        "score",
                        "--input-dir", str(in_dir),
                        "--truth", str(truth_p),
                        "--raw", str(raw_p),
                        "--expected-fitted-sha256", fit_sha,
                        "--safe-out", str(safe_out),
                    ]
                )
            self.assertEqual(rc_code, 0)
            loaded = json.loads(safe_out.read_text(encoding="utf-8"))
            self.assertTrue(loaded["redaction_audit"]["passed"])
            self.assertEqual(loaded["primary_page_arms_recorded"], 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
