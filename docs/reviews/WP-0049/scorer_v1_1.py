"""Independent truth-blind scorer v1.1 and native wp49-raw/1 schema adapter for WP-0049.

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); no model, torch, or network dependencies.

Design lineage & immutability:
- Preserves frozen pre-exposure v1.0 (`docs/reviews/WP-0049/scorer.py`, commit aa61ce8ab40c617306d8bf9fedb9813118218362)
  untouched by importing its unchanged normalization, HTML table, Markdown table, inline segment,
  and statistical functions directly.
- Authored strictly from general structural geometry, public development targets (`fixtures.py`
  T1-T4 / V1-V2 where v1.0 posted 31/44), and independently constructed synthetic controls BEFORE
  any held-out prediction exists. Zero held-out data inspected or tuned on.

Key v1.1 changes over v1.0:
1. Native `<BLOCK>...<FORK>` / `<|ref|><|det|>` spatial binding (`extract_fields_v1_1`):
   - Height-scaled vertical neighbor window `min(65, max(28, round(3.2 * lh)))` and column-spanning
     guard so distant footers/banners (e.g. T3-p0 footer 6.2*lh below) do not create false vertical
     ambiguity against same-row values.
   - Tightened horizontal right-neighbor window (`<= 280` plus column-jump guard) so a blank value
     slot in a 2-column page does not jump across the gutter to steal the right-hand column's label.
   - Structural column-role disambiguation (Rules S1-S5) when both right and below candidates exist:
     distinguishes multi-row colon-less horizontal KV tables (e.g. T2/T4) from 2-row header strips
     and stacked cards without truth lookup or target-format regexes; detects multi-row vertical
     table columns (`ambiguous_multi_row_column`) and retains explicit `ambiguous_spatial_pair`
     abstention on genuinely symmetric grids.
   - Preserves strict duplicate-label abstention (including repeated identical values), cross-field
     shared-value collision abstention, zero fuzzy editing, and exact literal matching.
2. Native `wp49-raw/1` lossless schema adapter (`adapt_record`, `load_records`):
   - Accepts both `wp49-raw/1` (author native `raw.jsonl` + optional `worker.json` cold_load_s) and
     `wp49-page-prediction/1` seamlessly.
   - Preserves warm-up tagging (`warm=false` -> `phase="warmup"`), truncation (`length` -> `Fl`),
     runtime errors (`error` -> `Fl`), and raw text/token SHA-256 verification.
   - Tightens `check_duplicate_parity_v1_1` for native `wp49-raw/1`: enforces exact `raw_text_sha256`,
     `token_ids_sha256`, `status`, `finish_reason`, `output_token_count`, `final_block_calls`,
     `branch_equal_all`, `branch0 == committed` digests, `one_entry_per_position`,
     `alias_restored_all`, `calls_identity`, `rollbacks == 0`, AND requires `total_selected > 0`
     (no vacuous parity pass when zero positions were selected).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

# Import immutable v1.0 primitives directly so HTML/MD/inline/statistics remain provably identical.
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import scorer as v1_0  # noqa: E402

SCORER_VERSION = "1.1"
SCORE_SCHEMA_V1_1 = "wp49-independent-score/1.1"

TARGET_FIELDS = v1_0.TARGET_FIELDS
OUTCOMES = v1_0.OUTCOMES
NativeBlock = v1_0.NativeBlock
Sighting = v1_0.Sighting


# ---------------------------------------------------------------------------
# 1. Revised truth-blind <BLOCK> spatial binding (v1.1)
# ---------------------------------------------------------------------------

def _same_row(a: NativeBlock, b: NativeBlock) -> bool:
    _, ay1, _, ay2 = a.bbox
    _, by1, _, by2 = b.bbox
    ah = max(1, ay2 - ay1)
    bh = max(1, by2 - by1)
    acy = 0.5 * (ay1 + ay2)
    bcy = 0.5 * (by1 + by2)
    v_overlap = max(0, min(ay2, by2) - max(ay1, by1))
    return (v_overlap >= 0.45 * min(ah, bh)) or (abs(bcy - acy) <= 0.7 * max(ah, bh))


def _valid_val_blk(b: NativeBlock | None) -> bool:
    if b is None or b.kind == "table":
        return False
    t = v1_0.normalize_literal(b.content)
    if not t or v1_0.is_contaminated_value(t) or v1_0.ANY_KV_COLON_RE.match(t) or v1_0.BANNER_LINE_RE.match(t):
        return False
    if len([ln for ln in b.content.splitlines() if ln.strip()]) > 1:
        return False
    return True


def _nearest_right_any(blk: NativeBlock, all_blocks: list[NativeBlock], max_gap: int = 280) -> NativeBlock | None:
    """Nearest same-row block strictly to the right of `blk` within `max_gap` (0..999 coords)."""
    _, ly1, lx2, ly2 = blk.bbox
    lcy = 0.5 * (ly1 + ly2)
    cands: list[tuple[float, NativeBlock]] = []
    for b in all_blocks:
        if b.index == blk.index:
            continue
        bx1, by1, _, by2 = b.bbox
        if not _same_row(blk, b):
            continue
        h_gap = bx1 - lx2
        if -15 <= h_gap <= max_gap:
            bcy = 0.5 * (by1 + by2)
            cands.append((max(0, h_gap) + 0.25 * abs(bcy - lcy), b))
    cands.sort(key=lambda t: t[0])
    return cands[0][1] if cands else None


def _nearest_below_any(
    blk: NativeBlock,
    all_blocks: list[NativeBlock],
    *,
    max_v_gap: int | None = None,
    right_bound_x: int | None = None,
) -> NativeBlock | None:
    """Nearest column-aligned block below `blk` within height-scaled `max_v_gap`."""
    lx1, ly1, lx2, ly2 = blk.bbox
    lh = max(1, ly2 - ly1)
    lcx = 0.5 * (lx1 + lx2)
    v_lim = max_v_gap if max_v_gap is not None else min(65, max(28, int(round(3.2 * lh))))
    cands: list[tuple[float, NativeBlock]] = []
    for b in all_blocks:
        if b.index == blk.index:
            continue
        bx1, by1, bx2, _ = b.bbox
        bcx = 0.5 * (bx1 + bx2)
        h_overlap = max(0, min(lx2, bx2) - max(lx1, bx1))
        col_aligned = (h_overlap > 0) or (abs(bx1 - lx1) <= 45) or (abs(bcx - lcx) <= 45)
        v_gap = by1 - ly2
        if not (col_aligned and -10 <= v_gap <= v_lim):
            continue
        # Reject wide banners/footers that span into the right-adjacent column
        if right_bound_x is not None and bx2 > right_bound_x + 15:
            continue
        cands.append((max(0, v_gap) + 0.2 * min(abs(bx1 - lx1), abs(bcx - lcx)), b))
    cands.sort(key=lambda t: t[0])
    return cands[0][1] if cands else None


def _is_column_jump(lbl_blk: NativeBlock, cand_r: NativeBlock, all_blocks: list[NativeBlock]) -> bool:
    """Detect jumping across a missing value slot into the start of a separate right-hand KV column."""
    r_gap = max(0, cand_r.bbox[0] - lbl_blk.bbox[2])
    if r_gap <= 180:
        return False
    r2 = _nearest_right_any(cand_r, all_blocks, max_gap=240)
    if r2 is None:
        return False
    r2_gap = max(0, r2.bbox[0] - cand_r.bbox[2])
    if r2_gap >= 0.75 * r_gap:
        return False
    # Confirm `cand_r` sits in an aligned column of keys (at least one other block aligned at cand_r.x1 with its own right neighbor)
    aligned_peers = 0
    for b in all_blocks:
        if b.index in (lbl_blk.index, cand_r.index) or b.kind == "table":
            continue
        if abs(b.bbox[0] - cand_r.bbox[0]) <= 30:
            br = _nearest_right_any(b, all_blocks, max_gap=240)
            if br is not None and abs(br.bbox[0] - r2.bbox[0]) <= 45:
                aligned_peers += 1
    return aligned_peers >= 1


def _has_uniform_multi_row_below(
    lbl_blk: NativeBlock,
    vb: NativeBlock,
    all_blocks: list[NativeBlock],
) -> bool:
    """True if `vb` is the first data row of a multi-row vertical column (2+ aligned data rows at uniform pitch)."""
    b_gap = max(0, vb.bbox[1] - lbl_blk.bbox[3])
    vb_h = max(1, vb.bbox[3] - vb.bbox[1])
    pitch_lim = max(18, int(round(1.5 * max(b_gap, vb_h))))
    vb2 = _nearest_below_any(vb, all_blocks, max_v_gap=pitch_lim)
    if vb2 is None or not _valid_val_blk(vb2):
        return False
    v2_gap = max(0, vb2.bbox[1] - vb.bbox[3])
    if v2_gap > pitch_lim:
        return False
    # Both data cells have digits OR both share aligned right-column table siblings
    vb_txt = v1_0.normalize_literal(vb.content)
    vb2_txt = v1_0.normalize_literal(vb2.content)
    if v1_0._has_digit(vb_txt) and v1_0._has_digit(vb2_txt):
        return True
    r1 = _nearest_right_any(vb, all_blocks, max_gap=280)
    r2 = _nearest_right_any(vb2, all_blocks, max_gap=280)
    if r1 is not None and r2 is not None and abs(r1.bbox[0] - r2.bbox[0]) <= 45:
        lbl_r = _nearest_right_any(lbl_blk, all_blocks, max_gap=280)
        if lbl_r is not None and abs(lbl_r.bbox[0] - r1.bbox[0]) <= 45:
            return True
    return False


def _paired_kv_column_rows(
    lbl_blk: NativeBlock,
    vr: NativeBlock,
    all_blocks: list[NativeBlock],
) -> list[tuple[NativeBlock, NativeBlock]]:
    """Collect vertically contiguous rows aligned with (lbl_blk.x1, vr.x1)."""
    lx1 = lbl_blk.bbox[0]
    rx1 = vr.bbox[0]
    lh = max(1, lbl_blk.bbox[3] - lbl_blk.bbox[1])
    pairs: list[tuple[NativeBlock, NativeBlock]] = []
    for b in all_blocks:
        if b.kind == "table":
            continue
        if abs(b.bbox[0] - lx1) > 40:
            continue
        br = _nearest_right_any(b, all_blocks, max_gap=280)
        if br is not None and abs(br.bbox[0] - rx1) <= 50:
            pairs.append((b, br))
    pairs.sort(key=lambda pair: pair[0].bbox[1])

    # Keep only the contiguous vertical cluster containing lbl_blk (break on gaps > max(45, 4.5*lh))
    max_row_gap = max(45, int(round(4.5 * lh)))
    idx = next((i for i, (a, _) in enumerate(pairs) if a.index == lbl_blk.index), None)
    if idx is None:
        return []
    lo = idx
    while lo > 0 and (pairs[lo][0].bbox[1] - pairs[lo - 1][0].bbox[3]) <= max_row_gap:
        lo -= 1
    hi = idx
    while hi + 1 < len(pairs) and (pairs[hi + 1][0].bbox[1] - pairs[hi][0].bbox[3]) <= max_row_gap:
        hi += 1
    return pairs[lo : hi + 1]


def _resolve_block_spatial_v1_1(
    fld: str,
    lbl_blk: NativeBlock,
    remaining_blocks: list[NativeBlock],
) -> Sighting:
    """Truth-blind structural resolution of bare native target-label block `lbl_blk`."""
    best_r = _nearest_right_any(lbl_blk, remaining_blocks, max_gap=280)
    if best_r is not None and _is_column_jump(lbl_blk, best_r, remaining_blocks):
        best_r = None
    vr = best_r if _valid_val_blk(best_r) else None

    right_bound_x = vr.bbox[0] if vr is not None else None
    best_b = _nearest_below_any(lbl_blk, remaining_blocks, right_bound_x=right_bound_x)
    vb = best_b if _valid_val_blk(best_b) else None

    # Case 1: Only right candidate is valid
    if vr is not None and vb is None:
        return Sighting(
            fld,
            v1_0.normalize_literal(vr.content),
            "bound",
            "block_spatial_right",
            f"blk:{vr.index}",
        )

    # Case 2: Only below candidate is valid (guard multi-row table columns)
    if vb is not None and vr is None:
        if _has_uniform_multi_row_below(lbl_blk, vb, remaining_blocks):
            return Sighting(fld, None, "ambiguous_multi_row_column", "block_spatial_below")
        return Sighting(
            fld,
            v1_0.normalize_literal(vb.content),
            "bound",
            "block_spatial_below",
            f"blk:{vb.index}",
        )

    # Case 3: Neither is valid
    if vr is None and vb is None:
        return Sighting(fld, None, "label_without_value", "block_spatial")

    # Case 4: Both vr and vb are valid — purely structural disambiguation (Rules S1-S5)
    assert vr is not None and vb is not None
    lh = max(1, lbl_blk.bbox[3] - lbl_blk.bbox[1])
    r_gap = max(0, vr.bbox[0] - lbl_blk.bbox[2])
    b_gap = max(0, vb.bbox[1] - lbl_blk.bbox[3])
    x_align = min(
        abs(vb.bbox[0] - lbl_blk.bbox[0]),
        abs((vb.bbox[0] + vb.bbox[2]) - (lbl_blk.bbox[0] + lbl_blk.bbox[2])) / 2.0,
    )

    lbl_norm = v1_0.normalize_literal(lbl_blk.content)
    lbl_has_colon = lbl_norm.endswith(":") or lbl_norm.endswith("：")
    vr_txt = v1_0.normalize_literal(vr.content)
    vb_txt = v1_0.normalize_literal(vb.content)
    vr_has_digit = v1_0._has_digit(vr_txt)
    vb_has_digit = v1_0._has_digit(vb_txt)

    vb_r = _nearest_right_any(vb, remaining_blocks, max_gap=280)
    vb_has_aligned_right = vb_r is not None and abs(vb_r.bbox[0] - vr.bbox[0]) <= 50

    paired_rows = _paired_kv_column_rows(lbl_blk, vr, remaining_blocks)
    n_paired = len(paired_rows)
    left_col_all_nondigit = n_paired > 0 and all(
        not v1_0._has_digit(v1_0.normalize_literal(a.content)) for a, _ in paired_rows
    )
    right_col_has_digit = any(v1_0._has_digit(v1_0.normalize_literal(b.content)) for _, b in paired_rows)
    is_kv_stack = n_paired >= 3 and left_col_all_nondigit and right_col_has_digit

    # Rule S1: Horizontal KV table proof -> bind right
    if vb_has_aligned_right and (not vb_has_digit) and (is_kv_stack or vr_has_digit):
        return Sighting(fld, vr_txt, "bound", "block_spatial_right", f"blk:{vr.index}")

    # Rule S2: Vertical header / stacked card proof -> bind below (unless multi-row column)
    if (not vr_has_digit) and vb_has_digit and (not is_kv_stack):
        if _has_uniform_multi_row_below(lbl_blk, vb, remaining_blocks):
            return Sighting(fld, None, "ambiguous_multi_row_column", "block_spatial_below")
        return Sighting(fld, vb_txt, "bound", "block_spatial_below", f"blk:{vb.index}")

    # Rule S3: Explicit colon label with clear horizontal value and non-tight vertical gap
    if lbl_has_colon and r_gap <= 220 and b_gap > 1.2 * lh:
        return Sighting(fld, vr_txt, "bound", "block_spatial_right", f"blk:{vr.index}")

    # Rule S4: Tightly stacked card with distant unpaired right block
    if b_gap <= max(14, int(round(1.3 * lh))) and x_align <= 30 and r_gap >= 160 and (not vb_has_aligned_right):
        if _has_uniform_multi_row_below(lbl_blk, vb, remaining_blocks):
            return Sighting(fld, None, "ambiguous_multi_row_column", "block_spatial_below")
        return Sighting(fld, vb_txt, "bound", "block_spatial_below", f"blk:{vb.index}")

    # Rule S5: Unresolved structural ambiguity -> explicit abstain
    return Sighting(fld, None, "ambiguous_spatial_pair", "block_spatial")


def extract_fields_v1_1(raw_text: str) -> dict[str, dict[str, Any]]:
    """Truth-blind v1.1 extraction of 'Reference' and 'Amount' from raw native OCR output."""
    sightings: list[Sighting] = []
    blocks, orphan_prefix = v1_0.split_native_blocks(raw_text)

    if blocks:
        if orphan_prefix:
            s_h, rem = v1_0.parse_html_tables(orphan_prefix, "orphan")
            sightings.extend(s_h)
            s_m, rem = v1_0.parse_markdown_tables(rem, "orphan")
            sightings.extend(s_m)
            sightings.extend(v1_0.extract_from_inline_segments(rem, "orphan_text", "orphan"))

        remaining_blocks: list[NativeBlock] = []
        for blk in blocks:
            s_h, rem = v1_0.parse_html_tables(blk.content, f"blk{blk.index}")
            sightings.extend(s_h)
            s_m, rem = v1_0.parse_markdown_tables(rem, f"blk{blk.index}")
            sightings.extend(s_m)
            rem_clean = rem.strip()
            if rem_clean:
                remaining_blocks.append(NativeBlock(blk.index, blk.kind, blk.bbox, rem_clean))

        bare_label_blocks: list[tuple[str, NativeBlock]] = []
        for blk in remaining_blocks:
            lines = [ln.strip() for ln in blk.content.splitlines() if ln.strip()]
            bare = v1_0.match_exact_target_label(blk.content) if len(lines) == 1 else None
            if bare is not None:
                bare_label_blocks.append((bare, blk))
            else:
                inl = v1_0.extract_from_inline_segments(blk.content, "block_inline", f"blk{blk.index}")
                sightings.extend(inl)

        for fld, lbl_blk in bare_label_blocks:
            sightings.append(_resolve_block_spatial_v1_1(fld, lbl_blk, remaining_blocks))
    else:
        s_h, rem = v1_0.parse_html_tables(raw_text, "doc")
        sightings.extend(s_h)
        s_m, rem = v1_0.parse_markdown_tables(rem, "doc")
        sightings.extend(s_m)
        sightings.extend(v1_0.extract_from_inline_segments(rem, "plain_text", "doc"))

    # Cross-field shared-value collision check (identical to v1.0)
    key_to_fields: dict[str, set[str]] = {}
    for s in sightings:
        if s.value is not None and s.target_key is not None:
            key_to_fields.setdefault(s.target_key, set()).add(s.field)
    colliding_keys = {k for k, fset in key_to_fields.items() if len(fset) > 1}
    if colliding_keys:
        for s in sightings:
            if s.target_key in colliding_keys:
                s.value = None
                s.reason = "shared_value_collision"

    # Strict uniqueness aggregation (identical to v1.0: >= 2 sightings ALWAYS abstains)
    results: dict[str, dict[str, Any]] = {}
    for fld in TARGET_FIELDS:
        fs = [s for s in sightings if s.field == fld]
        if len(fs) == 0:
            results[fld] = {
                "decision": "abstain",
                "extracted": None,
                "reason": "missing_label",
                "sighting_count": 0,
                "mechanisms": [],
            }
        elif len(fs) > 1:
            results[fld] = {
                "decision": "abstain",
                "extracted": None,
                "reason": "duplicate_label",
                "sighting_count": len(fs),
                "mechanisms": [s.mechanism for s in fs],
            }
        else:
            only = fs[0]
            if only.value is None:
                results[fld] = {
                    "decision": "abstain",
                    "extracted": None,
                    "reason": only.reason,
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                }
            else:
                results[fld] = {
                    "decision": "post",
                    "extracted": only.value,
                    "reason": "unique_structural_bind",
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                }
    return results


# ---------------------------------------------------------------------------
# 2. Lossless native wp49-raw/1 -> canonical prediction schema adapter
# ---------------------------------------------------------------------------

def _canon_hash(obj: Any) -> str:
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    return v1_0.sha256_bytes(data)


def _map_native_phase(raw_phase: str, warm: bool, label: str) -> str:
    if not warm:
        return "warmup"
    if raw_phase == "predict":
        return "heldout"
    if raw_phase == "fit" and label == "V":
        return "val"
    if raw_phase in ("smoke", "qualify-stock", "qualify-depth", "qualify-fitted-depth"):
        return "dev_parity"
    if raw_phase in v1_0.ALLOWED_PHASES:
        return raw_phase
    return "dev_parity"


def _map_native_status_and_finish(raw_status: Any, raw_finish: Any) -> tuple[str, str]:
    if raw_status == "ok" and raw_finish == "stop":
        return "ok", "stop"
    if raw_status == "length" or raw_finish == "length":
        return "ok", "length"
    if raw_status == "error" or raw_finish is None:
        return "runtime_error", "error"
    st = raw_status if raw_status in v1_0.ALLOWED_STATUSES else "runtime_error"
    fr = raw_finish if raw_finish in v1_0.ALLOWED_FINISH_REASONS else "error"
    return st, fr


def adapt_native_raw_record(
    rec: dict[str, Any],
    line_no: int,
    *,
    cold_load_s: float | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Convert one native `wp49-raw/1` row deterministically into canonical `wp49-page-prediction/1`."""
    errs: list[str] = []
    if rec.get("schema") != "wp49-raw/1":
        errs.append(f"line {line_no}: expected schema 'wp49-raw/1', got {rec.get('schema')!r}")
        return {}, errs

    for req_key in ("page_id", "checkpoint", "arm", "phase", "status"):
        if not isinstance(rec.get(req_key), str) or not rec[req_key]:
            errs.append(f"line {line_no}: wp49-raw/1 missing/invalid {req_key!r}")

    arm = rec.get("arm")
    if arm not in ("stock", "duplicate", "repeat", "observe"):
        errs.append(f"line {line_no}: invalid wp49-raw/1 arm {arm!r}")

    raw_text = rec.get("raw_text")
    if raw_text is not None and not isinstance(raw_text, str):
        errs.append(f"line {line_no}: raw_text must be str or null")
    raw_text_sha = v1_0.sha256_bytes(raw_text.encode("utf-8")) if isinstance(raw_text, str) else None
    if rec.get("raw_text_sha256") is not None and raw_text_sha is not None and rec["raw_text_sha256"] != raw_text_sha:
        errs.append(f"line {line_no}: raw_text_sha256 mismatch")

    token_ids = rec.get("token_ids")
    if token_ids is not None and not isinstance(token_ids, list):
        errs.append(f"line {line_no}: token_ids must be list or null")
    token_ids_sha = _canon_hash(token_ids) if isinstance(token_ids, list) else None
    if rec.get("token_ids_sha256") is not None and token_ids_sha is not None and rec["token_ids_sha256"] != token_ids_sha:
        errs.append(f"line {line_no}: token_ids_sha256 mismatch")

    warm = bool(rec.get("warm", True))
    phase = _map_native_phase(str(rec.get("phase", "")), warm, str(rec.get("label", "")))
    status, finish_reason = _map_native_status_and_finish(rec.get("status"), rec.get("finish_reason"))

    d = rec.get("depth") if isinstance(rec.get("depth"), dict) else None
    selected_list = d.get("selected") if (d and isinstance(d.get("selected"), list)) else []
    committed_hash = (
        _canon_hash([[s.get("k"), s.get("committed")] for s in selected_list])
        if d is not None
        else None
    )
    branch0_hash = (
        _canon_hash([[s.get("k"), s.get("branch0")] for s in selected_list])
        if (d is not None and arm == "duplicate")
        else None
    )

    adapted: dict[str, Any] = {
        "schema": "wp49-page-prediction/1",
        "source_schema": "wp49-raw/1",
        "source_phase": rec.get("phase"),
        "source_label": rec.get("label"),
        "page_id": rec.get("page_id"),
        "image": rec.get("image"),
        "image_sha256": rec.get("image_sha256"),
        "checkpoint": rec.get("checkpoint"),
        "checkpoint_receipt_sha256": rec.get("checkpoint_sha256"),
        "arm": arm,
        "phase": phase,
        "selector": rec.get("selector"),
        "status": status,
        "finish_reason": finish_reason,
        "error": rec.get("error"),
        "raw_text": raw_text,
        "raw_text_sha256": raw_text_sha,
        "token_ids_sha256": token_ids_sha,
        "output_token_count": rec.get("n_tokens"),
        "prompt_token_count": rec.get("prompt_tokens"),
        "prompt_sha256": rec.get("prompt_sha256"),
        "timing": {
            "is_warmup": not warm,
            "total_wall_s": rec.get("wall_s"),
            "native_time_s": rec.get("native_time_s"),
            "native_prefill_s": rec.get("native_prefill_s"),
            "cold_load_s": cold_load_s,
        },
        "depth_checks": {
            "total_block_evals": rec.get("model_forward_calls"),
            "physical_final_block_calls": rec.get("final_block_calls"),
            "final_block_basis": rec.get("final_block_basis"),
            "selected_positions_count": d.get("n_selected", 0) if d is not None else 0,
            "committed_state_hash_at_selected": committed_hash,
            "branch0_state_hash_at_selected": branch0_hash,
            "branch_equal_all": d.get("branch_equal_all") if d is not None else None,
            "one_entry_per_position": d.get("one_entry_per_position") if d is not None else None,
            "alias_restored_all": d.get("alias_restored_all") if d is not None else None,
            "calls_identity": d.get("calls_identity") if d is not None else None,
            "rollbacks": d.get("rollbacks", 0) if d is not None else 0,
        },
        "resource_checks": {
            "peak_allocated_bytes": rec.get("peak_allocated_bytes"),
            "peak_reserved_bytes": rec.get("peak_reserved_bytes"),
            "device_free_after": rec.get("device_free_after"),
        },
    }
    return adapted, errs


def adapt_or_validate_record(
    rec: dict[str, Any],
    line_no: int,
    *,
    cold_load_s: float | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Accept either `wp49-raw/1` or `wp49-page-prediction/1` cleanly."""
    schema = rec.get("schema")
    if schema == "wp49-raw/1":
        adapted, errs = adapt_native_raw_record(rec, line_no, cold_load_s=cold_load_s)
        if not errs and adapted.get("arm") in v1_0.ALLOWED_ARMS:
            errs.extend(v1_0.validate_prediction_record(adapted, line_no))
        return adapted, errs
    if schema == "wp49-page-prediction/1":
        errs = v1_0.validate_prediction_record(rec, line_no)
        out = dict(rec)
        out.setdefault("source_schema", "wp49-page-prediction/1")
        return out, errs
    return {}, [f"line {line_no}: unsupported schema {schema!r} (expected 'wp49-raw/1' or 'wp49-page-prediction/1')"]


# ---------------------------------------------------------------------------
# 3. Parity checking, arm summaries & full scoring (v1.1)
# ---------------------------------------------------------------------------

def check_duplicate_parity_v1_1(
    stock_recs: dict[str, dict[str, Any]],
    dup_recs: dict[str, dict[str, Any]],
    page_ids: list[str],
    *,
    obs_recs: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Strict Paper I Theorem 2 & Corollary 1 parity gate (non-vacuous, native-raw aware)."""
    mismatches: list[dict[str, Any]] = []
    zero_selected_pages: list[str] = []
    checked = 0
    total_selected = 0
    committed_modes: set[str] = set()

    for pid in page_ids:
        sr = stock_recs.get(pid)
        dr = dup_recs.get(pid)
        if sr is None or dr is None:
            mismatches.append({"page_id": pid, "reason": "missing_stock_or_duplicate_record"})
            continue
        checked += 1
        diffs: list[str] = []
        for k in (
            "image_sha256",
            "checkpoint_receipt_sha256",
            "status",
            "finish_reason",
            "raw_text_sha256",
            "token_ids_sha256",
            "output_token_count",
        ):
            if sr.get(k) != dr.get(k):
                diffs.append(f"{k}_mismatch")

        sd = sr.get("depth_checks", {})
        dd = dr.get("depth_checks", {})
        n_sel = int(dd.get("selected_positions_count", 0) or 0)
        total_selected += n_sel
        if n_sel == 0:
            zero_selected_pages.append(pid)

        s_calls = sd.get("physical_final_block_calls")
        d_calls = dd.get("physical_final_block_calls")
        if isinstance(s_calls, int) and isinstance(d_calls, int) and d_calls != s_calls + n_sel:
            diffs.append(f"physical_call_count_mismatch({d_calls}!={s_calls}+{n_sel})")

        # Committed-state linkage check
        ref_committed = sd.get("committed_state_hash_at_selected")
        if ref_committed is None and obs_recs is not None and pid in obs_recs:
            ref_committed = obs_recs[pid].get("depth_checks", {}).get("committed_state_hash_at_selected")
            committed_modes.add("duplicate_vs_observe_stock")
        elif ref_committed is not None:
            committed_modes.add("duplicate_vs_stock_direct")
        else:
            committed_modes.add("branch0_vs_committed_only_requires_dev_D2")

        dup_committed = dd.get("committed_state_hash_at_selected")
        if ref_committed is not None:
            if ref_committed != dup_committed:
                diffs.append("committed_state_hash_mismatch")

        # Native controller invariants (when present on wp49-raw/1)
        if dr.get("source_schema") == "wp49-raw/1":
            if dd.get("branch_equal_all") is not True:
                diffs.append("branch_equal_all_not_true")
            if dd.get("branch0_state_hash_at_selected") != dup_committed:
                diffs.append("branch0_vs_committed_digest_mismatch")
            if dd.get("one_entry_per_position") is not True:
                diffs.append("one_entry_per_position_not_true")
            if dd.get("alias_restored_all") is not True:
                diffs.append("alias_restored_all_not_true")
            if dd.get("calls_identity") is not True:
                diffs.append("calls_identity_not_true")
            if int(dd.get("rollbacks", 0) or 0) != 0:
                diffs.append(f"duplicate_rollbacks_nonzero({dd.get('rollbacks')})")

        if diffs:
            mismatches.append({"page_id": pid, "diffs": diffs})

    nonzero_selected = total_selected > 0
    passed = checked == len(page_ids) and len(mismatches) == 0
    return {
        "gate": "F1_STOCK_DUPLICATE_PARITY",
        "passed": passed,
        "pages_checked": checked,
        "pages_required": len(page_ids),
        "total_selected_positions_in_duplicate": total_selected,
        "nonzero_selected_positions": nonzero_selected,
        "zero_selected_pages": zero_selected_pages,
        "committed_state_verification_modes": sorted(committed_modes),
        "mismatches": mismatches,
        "repeat_efficacy_admissible": bool(passed and nonzero_selected),
    }


def summarize_arm_v1_1(
    arm_key: tuple[str, str],
    recs_by_page: dict[str, dict[str, Any]],
    truth_pages: dict[str, Any],
    page_ids: list[str],
) -> tuple[dict[str, Any], dict[tuple[str, str], dict[str, Any]]]:
    """Score one (checkpoint, arm) using v1.1 extraction while preserving v1.0 statistics."""
    import statistics

    field_results: dict[tuple[str, str], dict[str, Any]] = {}
    counts = {o: 0 for o in OUTCOMES}
    by_field = {f: {o: 0 for o in OUTCOMES} for f in TARGET_FIELDS}
    family_exact_rates: dict[str, float] = {}

    warm_walls: list[float] = []
    cold_loads: list[float] = []
    token_counts: list[int] = []
    block_evals: list[int] = []
    selected_counts: list[int] = []
    peak_allocs: list[int] = []
    peak_resvs: list[int] = []
    finish_counts: dict[str, int] = {}

    for pid in page_ids:
        rec = recs_by_page.get(pid)
        tpage = truth_pages[pid]
        extracted = None
        if (
            rec is not None
            and rec["status"] == "ok"
            and rec["finish_reason"] == "stop"
            and isinstance(rec.get("raw_text"), str)
            and rec["raw_text"].strip()
        ):
            extracted = extract_fields_v1_1(rec["raw_text"])

        if rec is not None:
            fr = rec["finish_reason"]
            finish_counts[fr] = finish_counts.get(fr, 0) + 1
            tm = rec.get("timing", {})
            if not tm.get("is_warmup", False) and isinstance(tm.get("total_wall_s"), (int, float)):
                warm_walls.append(float(tm["total_wall_s"]))
            if isinstance(tm.get("cold_load_s"), (int, float)):
                cold_loads.append(float(tm["cold_load_s"]))
            if isinstance(rec.get("output_token_count"), int):
                token_counts.append(rec["output_token_count"])
            dc = rec.get("depth_checks", {})
            if isinstance(dc.get("total_block_evals"), int):
                block_evals.append(dc["total_block_evals"])
            if isinstance(dc.get("selected_positions_count"), int):
                selected_counts.append(dc["selected_positions_count"])
            rc = rec.get("resource_checks", {})
            if isinstance(rc.get("peak_allocated_bytes"), int):
                peak_allocs.append(rc["peak_allocated_bytes"])
            if isinstance(rc.get("peak_reserved_bytes"), int):
                peak_resvs.append(rc["peak_reserved_bytes"])

        fam_exacts: list[int] = []
        for fld in TARGET_FIELDS:
            tval = tpage["fields"][fld]
            if isinstance(tval, dict):
                tval = tval.get("value", tval.get("literal"))
            res = v1_0.classify_field_outcome(rec, extracted[fld] if extracted else None, tval)
            field_results[(pid, fld)] = res
            o = res["outcome"]
            counts[o] += 1
            by_field[fld][o] += 1
            fam_exacts.append(res["exact"])
        family_exact_rates[pid] = sum(fam_exacts) / len(fam_exacts)

    N = len(page_ids) * len(TARGET_FIELDS)
    m = len(page_ids)
    equal_family_exact = sum(family_exact_rates.values()) / m if m else 0.0

    def _p95(vals: list[float]) -> float | None:
        if not vals:
            return None
        sv = sorted(vals)
        idx = min(len(sv) - 1, max(0, math.ceil(0.95 * len(sv)) - 1))
        return sv[idx]

    summary = {
        "checkpoint": arm_key[0],
        "arm": arm_key[1],
        "denominator_families": m,
        "denominator_fields": N,
        "counts": counts,
        "by_field": by_field,
        "rates": {
            "exact_pooled": counts["C"] / N if N else 0.0,
            "exact_equal_family": equal_family_exact,
            "coverage": (counts["C"] + counts["X"]) / N if N else 0.0,
            "critical_wrong_rate": counts["X"] / N if N else 0.0,
            "abstention_rate": counts["A"] / N if N else 0.0,
            "failure_rate": counts["Fl"] / N if N else 0.0,
        },
        "finish_reasons": finish_counts,
        "resources": {
            "warm_wall_s_n": len(warm_walls),
            "warm_wall_s_median": statistics.median(warm_walls) if warm_walls else None,
            "warm_wall_s_mean": statistics.mean(warm_walls) if warm_walls else None,
            "warm_wall_s_p95": _p95(warm_walls),
            "warm_wall_s_max": max(warm_walls) if warm_walls else None,
            "cold_load_s_values": sorted(set(cold_loads)),
            "output_tokens_total": sum(token_counts) if token_counts else None,
            "total_block_evals_sum": sum(block_evals) if block_evals else None,
            "selected_positions_sum": sum(selected_counts) if selected_counts else None,
            "peak_allocated_bytes_max": max(peak_allocs) if peak_allocs else None,
            "peak_reserved_bytes_max": max(peak_resvs) if peak_resvs else None,
        },
        "per_page_exact_rate": family_exact_rates,
    }
    return summary, field_results


def score_predictions_v1_1(
    truth_doc: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    phase_filter: str = "heldout",
    frozen_ckpt: str | None = None,
    fitted_ckpt: str | None = None,
    cold_load_s: float | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Run independent v1.1 scoring on either `wp49-raw/1` or `wp49-page-prediction/1` JSONL rows."""
    schema_errors: list[str] = []
    source_schemas: set[str] = set()
    indexed: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    observe_indexed: dict[str, dict[str, dict[str, Any]]] = {}
    duplicate_records: list[str] = []
    skipped_warmups = 0

    for idx, raw_rec in enumerate(records, start=1):
        rec, errs = adapt_or_validate_record(raw_rec, idx, cold_load_s=cold_load_s)
        schema_errors.extend(errs)
        if errs:
            continue
        source_schemas.add(rec.get("source_schema", "unknown"))
        if rec.get("phase") == "warmup":
            skipped_warmups += 1
        if rec.get("phase") != phase_filter:
            continue
        if rec.get("arm") == "observe":
            observe_indexed.setdefault(rec["checkpoint"], {})[rec["page_id"]] = rec
            continue
        key = (rec["checkpoint"], rec["arm"])
        pid = rec["page_id"]
        indexed.setdefault(key, {})
        if pid in indexed[key]:
            duplicate_records.append(f"{key}:{pid}")
        indexed[key][pid] = rec

    if schema_errors or duplicate_records:
        raise ValueError(
            f"Prediction schema/uniqueness violation: {len(schema_errors)} schema errors, "
            f"{len(duplicate_records)} duplicates; first={schema_errors[:3] + duplicate_records[:3]}"
        )

    truth_pages = truth_doc["pages"]
    page_ids = sorted(truth_pages.keys())

    # Verify image_sha256 match against truth_pages for every provided record
    image_hash_mismatches: list[dict[str, str]] = []
    for (ckpt, arm), by_page in indexed.items():
        for pid, rec in by_page.items():
            if pid not in truth_pages:
                image_hash_mismatches.append({"checkpoint": ckpt, "arm": arm, "page_id": pid, "error": "unknown_page_id"})
            elif rec.get("image_sha256") != truth_pages[pid]["image_sha256"]:
                image_hash_mismatches.append({"checkpoint": ckpt, "arm": arm, "page_id": pid, "error": "image_sha256_mismatch"})
    if image_hash_mismatches:
        raise ValueError(f"Input pixel identity check failed: {image_hash_mismatches[:3]}")

    # Auto-resolve canonical checkpoint names when not overridden
    checkpoints = sorted({k[0] for k in indexed.keys()})
    if frozen_ckpt is None:
        if "theta0-stock" in checkpoints:
            frozen_ckpt = "theta0-stock"
        else:
            frozen_ckpt = "theta_0_frozen"
    if fitted_ckpt is None:
        if "fitted" in checkpoints:
            fitted_ckpt = "fitted"
        else:
            fitted_ckpt = "theta_s_fitted"

    arm_summaries: dict[str, Any] = {}
    arm_fields: dict[tuple[str, str], dict[tuple[str, str], dict[str, Any]]] = {}
    for key in sorted(indexed.keys()):
        summ, flds = summarize_arm_v1_1(key, indexed[key], truth_pages, page_ids)
        arm_summaries[f"{key[0]}::{key[1]}"] = summ
        arm_fields[key] = flds

    parity_checks: dict[str, Any] = {}
    for ckpt in checkpoints:
        if (ckpt, "stock") in indexed and (ckpt, "duplicate") in indexed:
            parity_checks[ckpt] = check_duplicate_parity_v1_1(
                indexed[(ckpt, "stock")],
                indexed[(ckpt, "duplicate")],
                page_ids,
                obs_recs=observe_indexed.get(ckpt),
            )

    contrasts: dict[str, Any] = {}
    if (frozen_ckpt, "stock") in arm_fields and (fitted_ckpt, "stock") in arm_fields:
        contrasts["Delta_train_stock"] = v1_0.compare_pair(
            "Delta_train_stock",
            (frozen_ckpt, "stock"),
            (fitted_ckpt, "stock"),
            arm_fields[(frozen_ckpt, "stock")],
            arm_fields[(fitted_ckpt, "stock")],
            page_ids,
            alpha=alpha,
            bonferroni_k=3,
        )
    for ckpt, cname in ((frozen_ckpt, "Delta_rep_frozen"), (fitted_ckpt, "Delta_rep_fitted")):
        if (ckpt, "duplicate") in arm_fields and (ckpt, "repeat") in arm_fields:
            c_res = v1_0.compare_pair(
                cname,
                (ckpt, "duplicate"),
                (ckpt, "repeat"),
                arm_fields[(ckpt, "duplicate")],
                arm_fields[(ckpt, "repeat")],
                page_ids,
                alpha=alpha,
                bonferroni_k=3,
            )
            c_res["parity_admissible"] = bool(parity_checks.get(ckpt, {}).get("repeat_efficacy_admissible", False))
            contrasts[cname] = c_res
        if (ckpt, "stock") in arm_fields and (ckpt, "duplicate") in arm_fields:
            contrasts[f"Delta_dup_{ckpt}"] = v1_0.compare_pair(
                f"Delta_dup_{ckpt}",
                (ckpt, "stock"),
                (ckpt, "duplicate"),
                arm_fields[(ckpt, "stock")],
                arm_fields[(ckpt, "duplicate")],
                page_ids,
                alpha=alpha,
                bonferroni_k=1,
            )

    interactions: dict[str, Any] = {}
    if "Delta_rep_frozen" in contrasts and "Delta_rep_fitted" in contrasts:
        interactions["I_S"] = v1_0.compute_interaction(
            "I_S",
            contrasts["Delta_rep_fitted"],
            contrasts["Delta_rep_frozen"],
            page_ids,
            alpha=alpha,
            bonferroni_k=1,
        )
        interactions["I_S"]["parity_admissible"] = bool(
            parity_checks.get(frozen_ckpt, {}).get("repeat_efficacy_admissible", False)
            and parity_checks.get(fitted_ckpt, {}).get("repeat_efficacy_admissible", False)
        )

    return {
        "schema": SCORE_SCHEMA_V1_1,
        "scorer_version": SCORER_VERSION,
        "source_schemas_ingested": sorted(source_schemas),
        "warmups_excluded": skipped_warmups,
        "phase_scored": phase_filter,
        "frozen_checkpoint_name": frozen_ckpt,
        "fitted_checkpoint_name": fitted_ckpt,
        "denominator_families": len(page_ids),
        "denominator_fields": len(page_ids) * len(TARGET_FIELDS),
        "arms": arm_summaries,
        "parity_checks": parity_checks,
        "contrasts": contrasts,
        "interactions": interactions,
        "uncertainty_caveats": {
            "fixed_vs_random_design": (
                "The 6 held-out families are custodian-authored finite out-of-distribution synthetic designs, "
                "not an i.i.d. sample of production customer documents. Cluster Hoeffding intervals reflect "
                "exchangeable-family sampling variance conditional on a hypothetical synthetic family law only; "
                "fixed-design interpretation reports exact deterministic performance on these 6 families without "
                "generalization claims."
            ),
            "pilot_power_limit": (
                f"At m={len(page_ids)} families, two-sided 95% Hoeffding half-width is "
                f"{v1_0.hoeffding_half_width(len(page_ids), alpha, 2.0):.4f} for pairwise contrasts (Lambda=2) "
                f"and {v1_0.hoeffding_half_width(len(page_ids), alpha, 4.0):.4f} for interactions (Lambda=4), "
                f"and even 0/{len(page_ids)} families with a new critical wrong post yields a 95% Clopper-Pearson "
                f"upper bound of {v1_0.clopper_pearson_upper(0, len(page_ids), alpha):.4f}. No post-hoc gate is applied."
            ),
        },
    }


# ---------------------------------------------------------------------------
# 4. CLI
# ---------------------------------------------------------------------------

def score_cli(args: argparse.Namespace) -> int:
    truth_doc = json.loads(Path(args.truth).read_text(encoding="utf-8"))
    records: list[dict[str, Any]] = []
    with Path(args.predictions).open("r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                records.append(json.loads(s))
    cold_load_s: float | None = None
    if args.worker_json:
        wdoc = json.loads(Path(args.worker_json).read_text(encoding="utf-8"))
        val = (wdoc.get("load") or {}).get("cold_load_s")
        if isinstance(val, (int, float)):
            cold_load_s = float(val)
    result = score_predictions_v1_1(
        truth_doc,
        records,
        phase_filter=args.phase,
        frozen_ckpt=args.frozen_ckpt,
        fitted_ckpt=args.fitted_ckpt,
        cold_load_s=cold_load_s,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "SCORED",
                "scorer_version": SCORER_VERSION,
                "out": str(out_path),
                "out_sha256": v1_0.sha256_file(out_path),
                "source_schemas": result["source_schemas_ingested"],
                "arms": list(result["arms"].keys()),
                "parity_checks": {k: v["repeat_efficacy_admissible"] for k, v in result["parity_checks"].items()},
            },
            indent=2,
        )
    )
    return 0


def extract_cli(args: argparse.Namespace) -> int:
    raw = Path(args.text_file).read_text(encoding="utf-8")
    print(json.dumps(extract_fields_v1_1(raw), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0049 independent blind scorer v1.1 & wp49-raw/1 adapter.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp_score = sub.add_parser("score", help="Score frozen wp49-raw/1 or wp49-page-prediction/1 JSONL against truth.")
    sp_score.add_argument("--truth", required=True)
    sp_score.add_argument("--predictions", required=True)
    sp_score.add_argument("--out", required=True)
    sp_score.add_argument("--worker-json", default=None, help="Optional worker.json to attach load.cold_load_s.")
    sp_score.add_argument("--phase", default="heldout")
    sp_score.add_argument("--frozen-ckpt", default=None)
    sp_score.add_argument("--fitted-ckpt", default=None)
    sp_score.set_defaults(func=score_cli)

    sp_ext = sub.add_parser("extract", help="Run blind v1.1 structural extraction on one raw OCR text file.")
    sp_ext.add_argument("--text-file", required=True)
    sp_ext.set_defaults(func=extract_cli)

    sp_ver = sub.add_parser("verify-commitments", help="Verify sealed files against public commitments.")
    sp_ver.add_argument("--commitments", required=True)
    sp_ver.add_argument("--input-dir", required=True)
    sp_ver.add_argument("--truth", default=None)
    sp_ver.set_defaults(func=v1_0.verify_commitments_cli)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
