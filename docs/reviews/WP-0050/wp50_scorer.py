"""Independent WP-0050 located-field, termination, provenance & parity scorer.

Owner: eld-rd-reviewer (non-author and held-out custodian).
CPU-only (Python 3.12+ stdlib + direct imports of immutable WP-0049 scorer
authority and WP-0050 oracle_verifier). Zero torch, model, or GPU imports.

Core design invariants:
1. Direct reuse of prior frozen WP-0049 end-to-end selection authority:
   - Imports `docs/reviews/WP-0049/scorer.py` (`v1.0`) and `scorer_v1_1.py`
     (`v1.1`) directly (no copy of predecessor implementation).
   - Thin provenance wrapper `extract_fields_v1_1_with_provenance` preserves
     the exact chosen `Sighting.target_key` / native block index and asserts
     100% identity with `wp49_v1_1.extract_fields_v1_1(raw_text)` on every call.
   - Provenance is derived STRICTLY from the chosen native evidence region's
     bounding box (or explicitly recorded as unknown when absent/invalid) —
     NEVER inferred by value equality.
2. Precommitted Baidu-to-source-pixel geometry & 1-to-1 cell alignment:
   - Coordinate conversion pinned to upstream `modeling_unlimitedocr.py:161-165`
     (`S = 999.0`: `[u0/999*W, v0/999*H, u1/999*W, v1/999*H]` clamped to `[0,W]x[0,H]`).
   - Strict safeguards for nonnumeric/absent/degenerate boxes, multi-item
     merges and table containers (union != single marked cell), duplicate
     emitted boxes, and equal-score spatial ties (`eps_tie_iou = 0.05`).
   - A literal string elsewhere on the page earns ZERO local-reading credit
     for a target box.
3. Strict separation of mechanisms, capped prefixes & multi-label co-occurrence:
   - 'corrected_misread_same_location' requires BOTH decodes cleanly stopped
     natively AND unique single-cell alignment at the same target box going
     from a wrong non-empty actual literal to exact.
   - Capped outputs (`finish_reason == 'length'`) remain authoritative `Fl`
     in primary denominators; observed prefix items/bindings are preserved
     strictly inside `capped_prefix_diagnostic`.
   - Clean native stops that omit declared visible items are flagged explicitly.
4. Seven record role buckets (`train`/`fit` strictly rejected):
   - `warmup`, `smoke`, `qual_stock`, `qual_depth`, `primary`, `recheck`, `recovery`.
   - `observe` is verified as a 1-pass state/parity control and excluded as an
     efficacy arm; ordinary uninstrumented `stock` is measured separately.
5. Immutable 4-tier recheck priority & leak-free safe aggregate redaction:
   - Selects opaque family ID strictly after primary freeze; never replaces primary.
   - `audit_no_secret_leaks` verifies zero truth literals / family names / coords
     appear in any public safe output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
WP49_REVIEW_DIR = REPO_ROOT / "docs" / "reviews" / "WP-0049"
for _p in (str(HERE), str(WP49_REVIEW_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import oracle_verifier  # noqa: E402
import scorer as wp49_v1_0  # noqa: E402
import scorer_v1_1 as wp49_v1_1  # noqa: E402

SCORER_SCHEMA = "wp50-located-scorer/1"
RECHECK_SELECT_SCHEMA = "wp50-recheck-selection/1"
RECHECK_COMPARE_SCHEMA = "wp50-recheck-comparison/1"
TARGET_FIELDS: tuple[str, str] = ("Reference", "Amount")
CHECKPOINTS: tuple[str, str] = ("theta0-stock", "fitted")
ALL_ARMS: tuple[str, str, str, str] = ("stock", "observe", "duplicate", "repeat")
EFFICACY_ARMS: tuple[str, str, str] = ("stock", "duplicate", "repeat")
RECORD_ROLES: tuple[str, ...] = (
    "warmup",
    "smoke",
    "qual_stock",
    "qual_depth",
    "primary",
    "recheck",
    "recovery",
)
FORBIDDEN_TRAIN_PHASES = frozenset({"fit", "train"})
FORBIDDEN_TRAIN_LABELS = frozenset({"train", "T", "fit"})

# Precommitted frozen geometry constants (never tuned post-hoc)
GEO_PARAMS: dict[str, float] = {
    "coord_scale": 999.0,       # pinned to modeling_unlimitedocr.py:161-165 (rev 04809669)
    "coord_max_raw": 1000.0,    # integer grid 0..999 (accept 1000 clamped to W/H)
    "tau_iou": 0.30,            # primary IoU gate for single-cell eligibility
    "tau_cov": 0.60,            # high truth-ink coverage gate (for tiny/short cells)
    "tau_prec": 0.25,           # minimum emitted-box precision paired with tau_cov
    "tau_merge_cov": 0.35,      # truth coverage threshold for multi-item merge detection
    "tau_merge_iou": 0.20,      # IoU threshold for multi-item merge detection
    "eps_tie_iou": 0.05,        # equal-score / spatial-tie margin in IoU
    "min_tie_check_iou": 0.10,  # minimum secondary IoU to trigger item-side spatial tie
}

# Generalized block header regexes capturing malformed/nonnumeric brackets explicitly
ANY_BLOCK_HEADER_RE = re.compile(
    r"<BLOCK>(?P<kind>[A-Za-z0-9_-]+)(?:<LEVEL\d+>)?(?:\[(?P<raw_box>[^\]]*)\])?<FORK>"
)
ANY_REFDET_HEADER_RE = re.compile(
    r"<\|ref\|>(?P<kind>.*?)<\|/ref\|><\|det\|>\s*(?P<raw_box>.*?)\s*<\|/det\|>",
    re.S,
)
FOUR_INT_RE = re.compile(r"^\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*$")
REFDET_FOUR_INT_RE = re.compile(r"^\s*\[\s*\[\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\]\s*\]\s*$")

WRONG_OWNER_PROVENANCE_CLASSES: frozenset[str] = frozenset(
    {
        "wrong_owner_own_label_cell",
        "wrong_owner_other_target_field",
        "wrong_owner_distractor",
        "wrong_owner_content",
        "wrong_owner_union_excludes_target",
    }
)
UNION_PROVENANCE_CLASSES: frozenset[str] = frozenset(
    {
        "union_same_field_label_and_value",
        "union_table_container_includes_target",
        "union_multi_item_includes_target",
    }
)
UNKNOWN_OR_TIE_PROVENANCE_CLASSES: frozenset[str] = frozenset(
    {
        "unknown_unboxed_or_invalid_box",
        "ambiguous_spatial_tie",
        "unknown_unmatched_region",
    }
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canon_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def canon_hash(obj: Any) -> str:
    return sha256_bytes(canon_json_bytes(obj))


# ---------------------------------------------------------------------------
# 1. Native block parsing & Baidu-to-source-pixel unit conversion
# ---------------------------------------------------------------------------

def convert_baidu_box_to_pixels(
    norm_box: tuple[int, int, int, int],
    width: int,
    height: int,
    *,
    scale: float = GEO_PARAMS["coord_scale"],
) -> list[float]:
    """Convert valid Baidu integer box [u0, v0, u1, v1] to half-open source pixels [x0, y0, x1, y1].

    Pinned to upstream Unlimited-OCR-2 (`modeling_unlimitedocr.py:161-165`, rev 04809669):
    `x = u / 999 * width`, `y = v / 999 * height`, clamped to `[0, width] x [0, height]`.
    """
    u0, v0, u1, v1 = norm_box
    x0 = min(float(width), max(0.0, (float(u0) / scale) * float(width)))
    y0 = min(float(height), max(0.0, (float(v0) / scale) * float(height)))
    x1 = min(float(width), max(0.0, (float(u1) / scale) * float(width)))
    y1 = min(float(height), max(0.0, (float(v1) / scale) * float(height)))
    return [x0, y0, x1, y1]


def _parse_raw_box_spec(raw_box: str | None, is_refdet: bool) -> tuple[str, tuple[int, int, int, int] | None]:
    if raw_box is None or not raw_box.strip():
        return "absent", None
    pat = REFDET_FOUR_INT_RE if is_refdet else FOUR_INT_RE
    m = pat.match(raw_box)
    if not m:
        return "nonnumeric_or_malformed", None
    u0, v0, u1, v1 = (int(m.group(i)) for i in (1, 2, 3, 4))
    lim = int(GEO_PARAMS["coord_max_raw"])
    if not (0 <= u0 <= lim and 0 <= v0 <= lim and 0 <= u1 <= lim and 0 <= v1 <= lim):
        return "out_of_range", None
    if u1 <= u0 or v1 <= v0:
        return "degenerate", None
    return "valid", (u0, v0, u1, v1)


def parse_emitted_blocks(raw_text: str, width: int, height: int) -> dict[str, Any]:
    """Parse native Baidu output into emitted blocks with explicit box validity & pixel boxes."""
    cleaned = raw_text.replace("<PAGE>", "\n")
    matches = list(ANY_BLOCK_HEADER_RE.finditer(cleaned))
    is_refdet = False
    if not matches:
        matches = list(ANY_REFDET_HEADER_RE.finditer(cleaned))
        is_refdet = bool(matches)

    blocks: list[dict[str, Any]] = []
    valid_index_counter = 0

    if not matches:
        # Unboxed plain/HTML/Markdown text: emit each non-empty line or table as absent-box unit
        for ln in [s.strip() for s in cleaned.splitlines() if s.strip()]:
            blocks.append(
                {
                    "emitted_index": len(blocks),
                    "valid_native_index": None,
                    "kind": "unboxed",
                    "box_status": "absent",
                    "box_norm": None,
                    "box_px": None,
                    "content": ln,
                    "normalized_text": wp49_v1_0.normalize_literal(ln),
                    "contains_html_table": bool(wp49_v1_0.TABLE_RE.search(ln)),
                }
            )
    else:
        orphan = cleaned[: matches[0].start()].strip()
        if orphan:
            blocks.append(
                {
                    "emitted_index": len(blocks),
                    "valid_native_index": None,
                    "kind": "orphan",
                    "box_status": "absent",
                    "box_norm": None,
                    "box_px": None,
                    "content": orphan,
                    "normalized_text": wp49_v1_0.normalize_literal(orphan),
                    "contains_html_table": bool(wp49_v1_0.TABLE_RE.search(orphan)),
                }
            )
        for idx, m in enumerate(matches):
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
            content = cleaned[start:end].strip()
            raw_box = m.group("raw_box")
            status, norm_box = _parse_raw_box_spec(raw_box, is_refdet=is_refdet)
            # Match wp49_v1_0.split_native_blocks indexing (which matches 4-int boxes)
            v_idx: int | None = None
            raw_four_int = (REFDET_FOUR_INT_RE if is_refdet else FOUR_INT_RE).match(raw_box or "")
            if raw_four_int is not None:
                v_idx = valid_index_counter
                valid_index_counter += 1
            box_px = convert_baidu_box_to_pixels(norm_box, width, height) if (status == "valid" and norm_box) else None
            blocks.append(
                {
                    "emitted_index": len(blocks),
                    "valid_native_index": v_idx,
                    "kind": m.group("kind").strip().lower(),
                    "box_status": status,
                    "box_norm": list(norm_box) if norm_box is not None else None,
                    "box_px": box_px,
                    "content": content,
                    "normalized_text": wp49_v1_0.normalize_literal(content),
                    "contains_html_table": bool(wp49_v1_0.TABLE_RE.search(content)),
                }
            )

    counts = {
        "total_emitted_units": len(blocks),
        "valid_box_blocks": sum(1 for b in blocks if b["box_status"] == "valid"),
        "absent_box_blocks": sum(1 for b in blocks if b["box_status"] == "absent"),
        "invalid_box_blocks": sum(
            1 for b in blocks if b["box_status"] in ("nonnumeric_or_malformed", "out_of_range", "degenerate")
        ),
        "html_table_blocks": sum(1 for b in blocks if b["contains_html_table"]),
    }
    return {"blocks": blocks, "counts": counts}


# ---------------------------------------------------------------------------
# 2. Truth-blind geometric alignment, merge & spatial-tie safeguards
# ---------------------------------------------------------------------------

def box_metrics(a: list[float] | list[int], b: list[float] | list[int]) -> dict[str, float]:
    """Compute IoU, truth coverage (A_cap/A_a), emitted precision (A_cap/A_b), and center distance."""
    ax0, ay0, ax1, ay1 = float(a[0]), float(a[1]), float(a[2]), float(a[3])
    bx0, by0, bx1, by1 = float(b[0]), float(b[1]), float(b[2]), float(b[3])
    aw, ah = max(0.0, ax1 - ax0), max(0.0, ay1 - ay0)
    bw, bh = max(0.0, bx1 - bx0), max(0.0, by1 - by0)
    area_a = aw * ah
    area_b = bw * bh
    iw = max(0.0, min(ax1, bx1) - max(ax0, bx0))
    ih = max(0.0, min(ay1, by1) - max(ay0, by0))
    inter = iw * ih
    union = area_a + area_b - inter
    iou = inter / union if union > 0.0 else 0.0
    cov_t = inter / area_a if area_a > 0.0 else 0.0
    prec_e = inter / area_b if area_b > 0.0 else 0.0
    cx_a, cy_a = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
    cx_b, cy_b = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    dx = (cx_a - cx_b) / max(aw, bw, 1.0)
    dy = (cy_a - cy_b) / max(ah, bh, 1.0)
    return {
        "iou": iou,
        "cov_t": cov_t,
        "prec_e": prec_e,
        "center_dist": math.hypot(dx, dy),
    }


def _passes_overlap_gate(m: dict[str, float]) -> bool:
    return (m["iou"] >= GEO_PARAMS["tau_iou"]) or (
        m["cov_t"] >= GEO_PARAMS["tau_cov"] and m["prec_e"] >= GEO_PARAMS["tau_prec"]
    )


def _passes_merge_hit(m: dict[str, float]) -> bool:
    return (m["cov_t"] >= GEO_PARAMS["tau_merge_cov"]) or (m["iou"] >= GEO_PARAMS["tau_merge_iou"])


def align_truth_items_to_blocks(
    truth_items: list[dict[str, Any]],
    parsed: dict[str, Any],
) -> dict[str, Any]:
    """Truth-blind 1-to-1 geometric alignment of declared truth items against emitted native blocks.

    Uses ONLY bounding boxes (`t["box"]`, `e["box_px"]`) to select or reject matches.
    Literal text comparison occurs ONLY AFTER a unique single-cell match is established.
    """
    blocks: list[dict[str, Any]] = parsed["blocks"]
    valid_blocks = [b for b in blocks if b["box_status"] == "valid" and b["box_px"] is not None]

    # Pairwise geometry matrix indexed by (item_id, emitted_index)
    pair_metrics: dict[tuple[str, int], dict[str, float]] = {}
    block_hit_items: dict[int, list[str]] = {}
    block_is_merge: dict[int, bool] = {}
    block_is_item_tie: dict[int, bool] = {}

    for b in valid_blocks:
        eidx = b["emitted_index"]
        hits: list[str] = []
        ious_all: list[tuple[float, str]] = []
        for it in truth_items:
            m = box_metrics(it["box"], b["box_px"])
            pair_metrics[(it["id"], eidx)] = m
            if _passes_merge_hit(m):
                hits.append(it["id"])
            if m["iou"] > 0.0:
                ious_all.append((m["iou"], it["id"]))
        ious_all.sort(key=lambda x: x[0], reverse=True)
        is_merge = len(hits) >= 2
        is_item_tie = False
        if (not is_merge) and len(ious_all) >= 2:
            if ious_all[0][0] >= GEO_PARAMS["min_tie_check_iou"] and (
                ious_all[0][0] - ious_all[1][0] <= GEO_PARAMS["eps_tie_iou"]
            ):
                is_item_tie = True
        block_hit_items[eidx] = hits
        block_is_merge[eidx] = is_merge
        block_is_item_tie[eidx] = is_item_tie

    # Collect normalized text strings emitted across all blocks (and table cells) strictly for
    # the non-credit diagnostic `literal_emitted_elsewhere_on_page`
    emitted_norm_texts_by_block: dict[int, set[str]] = {}
    for b in blocks:
        s: set[str] = set()
        if b["normalized_text"]:
            s.add(b["normalized_text"])
        if b["contains_html_table"]:
            for m_tbl in wp49_v1_0.TABLE_RE.finditer(b["content"]):
                p = wp49_v1_0._HTMLTableGridParser()
                p.feed(m_tbl.group(0))
                p.close()
                for r in p.rows:
                    for c in r:
                        if c.get("text"):
                            s.add(c["text"])
        emitted_norm_texts_by_block[b["emitted_index"]] = s

    per_item: dict[str, dict[str, Any]] = {}
    matched_block_indices: set[int] = set()

    for it in truth_items:
        iid = it["id"]
        truth_norm = wp49_v1_0.normalize_literal(it["text"])
        elig_single: list[tuple[float, dict[str, Any], dict[str, float]]] = []
        merged_hits: list[dict[str, Any]] = []
        tie_hits: list[dict[str, Any]] = []

        for b in valid_blocks:
            eidx = b["emitted_index"]
            m = pair_metrics[(iid, eidx)]
            if block_is_merge[eidx]:
                if iid in block_hit_items[eidx]:
                    merged_hits.append(b)
                    matched_block_indices.add(eidx)
            elif block_is_item_tie[eidx]:
                if iid in block_hit_items[eidx] or m["iou"] >= GEO_PARAMS["min_tie_check_iou"]:
                    tie_hits.append(b)
                    matched_block_indices.add(eidx)
            elif _passes_overlap_gate(m):
                elig_single.append((m["iou"], b, m))
                matched_block_indices.add(eidx)

        elig_single.sort(key=lambda x: x[0], reverse=True)

        chosen_eidx: int | None = None
        chosen_metrics: dict[str, float] | None = None
        emitted_literal: str | None = None
        subkind: str | None = None

        if len(elig_single) == 1 and not merged_hits and not tie_hits:
            _, b_star, m_star = elig_single[0]
            chosen_eidx = b_star["emitted_index"]
            chosen_metrics = m_star
            emitted_literal = b_star["normalized_text"]
            if not emitted_literal:
                status = "L_EMPTY"
            elif emitted_literal == truth_norm:
                status = "L_EXACT"
            else:
                status = "L_WRONG"
        elif len(elig_single) >= 2:
            if elig_single[0][0] - elig_single[1][0] <= GEO_PARAMS["eps_tie_iou"]:
                status = "ambiguous_spatial_tie"
                subkind = "equal_score_duplicate_blocks"
            else:
                status = "duplicate_emitted_box"
                subkind = "multiple_single_blocks_same_item"
        elif len(elig_single) == 1 and (merged_hits or tie_hits):
            status = "duplicate_with_merged_overlap"
        elif tie_hits:
            status = "ambiguous_spatial_tie"
            subkind = "block_tied_across_items"
        elif merged_hits:
            status = "merged_multi_item"
            subkind = (
                "merged_table_container"
                if any(b["contains_html_table"] for b in merged_hits)
                else "merged_text_block"
            )
        else:
            status = "unlocated_no_valid_box" if len(valid_blocks) == 0 else "omitted_or_unlocated"

        # Diagnostic only: did exact literal appear in a DIFFERENT block elsewhere on page?
        elsewhere = any(
            truth_norm in emitted_norm_texts_by_block[b["emitted_index"]]
            for b in blocks
            if b["emitted_index"] != chosen_eidx
        )

        per_item[iid] = {
            "item_id": iid,
            "role": it["role"],
            "owner": it["owner"],
            "located_status": status,
            "subkind": subkind,
            "matched_emitted_index": chosen_eidx,
            "geometry": (
                {
                    "iou": round(chosen_metrics["iou"], 6),
                    "cov_t": round(chosen_metrics["cov_t"], 6),
                    "prec_e": round(chosen_metrics["prec_e"], 6),
                    "center_dist": round(chosen_metrics["center_dist"], 6),
                }
                if chosen_metrics is not None
                else None
            ),
            "n_elig_single": len(elig_single),
            "n_merged_hits": len(merged_hits),
            "n_tie_hits": len(tie_hits),
            "merged_hit_item_counts": [len(block_hit_items[b["emitted_index"]]) for b in merged_hits],
            "literal_exact": status == "L_EXACT",
            "literal_emitted_elsewhere_diagnostic": elsewhere,
            # Private field (stripped before any public safe export!)
            "_private_emitted_literal": emitted_literal,
        }

    # Aggregate content-completeness fractions across all declared items and by role
    def _summarize_subset(subset_ids: list[str]) -> dict[str, Any]:
        n = len(subset_ids)
        counts: dict[str, int] = {}
        for sid in subset_ids:
            st = per_item[sid]["located_status"]
            counts[st] = counts.get(st, 0) + 1
        n_single_geo = sum(counts.get(k, 0) for k in ("L_EXACT", "L_WRONG", "L_EMPTY"))
        n_exact = counts.get("L_EXACT", 0)
        n_wrong = counts.get("L_WRONG", 0)
        n_merged = counts.get("merged_multi_item", 0)
        n_omit = counts.get("omitted_or_unlocated", 0) + counts.get("unlocated_no_valid_box", 0)
        n_amb = (
            counts.get("ambiguous_spatial_tie", 0)
            + counts.get("duplicate_emitted_box", 0)
            + counts.get("duplicate_with_merged_overlap", 0)
        )
        return {
            "total_items": n,
            "status_counts": counts,
            "single_cell_located_count": n_single_geo,
            "single_cell_exact_count": n_exact,
            "single_cell_wrong_count": n_wrong,
            "merged_multi_item_count": n_merged,
            "omitted_or_unlocated_count": n_omit,
            "ambiguous_or_duplicate_count": n_amb,
            "fraction_single_cell_geo": (n_single_geo / n) if n else None,
            "fraction_merged_geo": (n_merged / n) if n else None,
            "fraction_any_geo": ((n_single_geo + n_merged) / n) if n else None,
            "fraction_single_cell_literal_exact": (n_exact / n) if n else None,
            "fraction_omitted_or_unlocated": (n_omit / n) if n else None,
        }

    all_ids = [it["id"] for it in truth_items]
    by_role = {
        role: _summarize_subset([it["id"] for it in truth_items if it["role"] == role])
        for role in ("label", "value", "distractor", "content")
    }
    spurious_valid_blocks = sum(
        1 for b in valid_blocks if b["emitted_index"] not in matched_block_indices and not block_hit_items[b["emitted_index"]]
    )

    return {
        "per_item": per_item,
        "block_hit_items": block_hit_items,
        "block_is_merge": block_is_merge,
        "block_is_item_tie": block_is_item_tie,
        "content_summary_all": _summarize_subset(all_ids),
        "content_summary_by_role": by_role,
        "spurious_unmatched_valid_blocks": spurious_valid_blocks,
        "emitted_block_counts": parsed["counts"],
    }


# ---------------------------------------------------------------------------
# 3. Prior frozen selector (WP-0049 scorer_v1_1) + direct provenance tracing
# ---------------------------------------------------------------------------

def _parse_block_index_from_target_key(target_key: str | None) -> int | None:
    """Extract the exact NativeBlock index recorded in a frozen scorer_v1_1 Sighting.target_key."""
    if not target_key:
        return None
    m1 = re.match(r"^blk:(\d+)$", target_key)
    if m1:
        return int(m1.group(1))
    m2 = re.match(r"^blk(\d+):", target_key)
    if m2:
        return int(m2.group(1))
    return None


def extract_fields_v1_1_with_provenance(raw_text: str) -> dict[str, dict[str, Any]]:
    """Run exact frozen WP-0049 scorer_v1_1 extraction while retaining the chosen native block index.

    Directly invokes immutable `wp49_v1_0` and `wp49_v1_1` primitives and asserts 100%
    output identity against `wp49_v1_1.extract_fields_v1_1(raw_text)` on every call.
    """
    sightings: list[tuple[wp49_v1_0.Sighting, int | None]] = []
    blocks, orphan_prefix = wp49_v1_0.split_native_blocks(raw_text)

    if blocks:
        if orphan_prefix:
            s_h, rem = wp49_v1_0.parse_html_tables(orphan_prefix, "orphan")
            sightings.extend((s, None) for s in s_h)
            s_m, rem = wp49_v1_0.parse_markdown_tables(rem, "orphan")
            sightings.extend((s, None) for s in s_m)
            sightings.extend((s, None) for s in wp49_v1_0.extract_from_inline_segments(rem, "orphan_text", "orphan"))

        remaining_blocks: list[wp49_v1_0.NativeBlock] = []
        for blk in blocks:
            s_h, rem = wp49_v1_0.parse_html_tables(blk.content, f"blk{blk.index}")
            sightings.extend((s, blk.index) for s in s_h)
            s_m, rem = wp49_v1_0.parse_markdown_tables(rem, f"blk{blk.index}")
            sightings.extend((s, blk.index) for s in s_m)
            rem_clean = rem.strip()
            if rem_clean:
                remaining_blocks.append(wp49_v1_0.NativeBlock(blk.index, blk.kind, blk.bbox, rem_clean))

        bare_label_blocks: list[tuple[str, wp49_v1_0.NativeBlock]] = []
        for blk in remaining_blocks:
            lines = [ln.strip() for ln in blk.content.splitlines() if ln.strip()]
            bare = wp49_v1_0.match_exact_target_label(blk.content) if len(lines) == 1 else None
            if bare is not None:
                bare_label_blocks.append((bare, blk))
            else:
                inl = wp49_v1_0.extract_from_inline_segments(blk.content, "block_inline", f"blk{blk.index}")
                sightings.extend((s, blk.index) for s in inl)

        for fld, lbl_blk in bare_label_blocks:
            s = wp49_v1_1._resolve_block_spatial_v1_1(fld, lbl_blk, remaining_blocks)
            sightings.append((s, lbl_blk.index))
    else:
        s_h, rem = wp49_v1_0.parse_html_tables(raw_text, "doc")
        sightings.extend((s, None) for s in s_h)
        s_m, rem = wp49_v1_0.parse_markdown_tables(rem, "doc")
        sightings.extend((s, None) for s in s_m)
        sightings.extend((s, None) for s in wp49_v1_0.extract_from_inline_segments(rem, "plain_text", "doc"))

    # Cross-field shared-value collision check (identical to v1.1)
    key_to_fields: dict[str, set[str]] = {}
    for s, _ in sightings:
        if s.value is not None and s.target_key is not None:
            key_to_fields.setdefault(s.target_key, set()).add(s.field)
    colliding_keys = {k for k, fset in key_to_fields.items() if len(fset) > 1}
    if colliding_keys:
        for s, _ in sightings:
            if s.target_key in colliding_keys:
                s.value = None
                s.reason = "shared_value_collision"

    # Reference verification against unmodified frozen wp49_v1_1.extract_fields_v1_1
    ref_v1_1 = wp49_v1_1.extract_fields_v1_1(raw_text)
    native_by_index = {b.index: b for b in blocks}

    out: dict[str, dict[str, Any]] = {}
    for fld in TARGET_FIELDS:
        fs = [(s, lidx) for s, lidx in sightings if s.field == fld]
        if len(fs) == 0:
            rec: dict[str, Any] = {
                "decision": "abstain",
                "extracted": None,
                "reason": "missing_label",
                "sighting_count": 0,
                "mechanisms": [],
                "selected_target_key": None,
                "selected_native_block_index": None,
                "selected_native_block_kind": None,
                "selected_native_box_norm": None,
                "label_native_block_index": None,
            }
        elif len(fs) > 1:
            rec = {
                "decision": "abstain",
                "extracted": None,
                "reason": "duplicate_label",
                "sighting_count": len(fs),
                "mechanisms": [s.mechanism for s, _ in fs],
                "selected_target_key": None,
                "selected_native_block_index": None,
                "selected_native_block_kind": None,
                "selected_native_box_norm": None,
                "label_native_block_index": None,
            }
        else:
            only, lidx = fs[0]
            if only.value is None:
                rec = {
                    "decision": "abstain",
                    "extracted": None,
                    "reason": only.reason,
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                    "selected_target_key": only.target_key,
                    "selected_native_block_index": None,
                    "selected_native_block_kind": None,
                    "selected_native_box_norm": None,
                    "label_native_block_index": lidx,
                }
            else:
                sel_idx = _parse_block_index_from_target_key(only.target_key)
                sel_blk = native_by_index.get(sel_idx) if sel_idx is not None else None
                rec = {
                    "decision": "post",
                    "extracted": only.value,
                    "reason": "unique_structural_bind",
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                    "selected_target_key": only.target_key,
                    "selected_native_block_index": sel_idx,
                    "selected_native_block_kind": sel_blk.kind if sel_blk is not None else None,
                    "selected_native_box_norm": list(sel_blk.bbox) if sel_blk is not None else None,
                    "label_native_block_index": lidx,
                }
        # Fail-closed runtime identity assertion against immutable WP-0049 v1.1 authority
        for k in ("decision", "extracted", "reason", "sighting_count", "mechanisms"):
            if rec[k] != ref_v1_1[fld][k]:
                raise AssertionError(f"Provenance wrapper diverged from frozen wp49_v1_1 on {fld}.{k}")
        out[fld] = rec
    return out


def classify_selected_provenance(
    fld: str,
    sel_rec: dict[str, Any],
    page_truth: dict[str, Any],
    parsed: dict[str, Any],
    alignment: dict[str, Any],
) -> dict[str, Any]:
    """Bind the frozen selector's actual chosen native block to truth items strictly by geometry.

    Never uses literal value equality to infer provenance. Distinguishes a single marked
    cell from multi-item unions, table containers, spatial ties, wrong owners, and unknowns.
    """
    if sel_rec["decision"] != "post":
        return {
            "provenance_class": "none_not_posted",
            "is_single_marked_cell": False,
            "is_union_or_table": False,
            "is_wrong_owner": False,
            "is_unknown_or_tie": False,
            "matched_item_ids": [],
            "matched_item_roles": [],
            "matched_item_owners": [],
        }

    sel_vidx = sel_rec.get("selected_native_block_index")
    blocks: list[dict[str, Any]] = parsed["blocks"]
    eblk = next((b for b in blocks if b["valid_native_index"] == sel_vidx), None) if sel_vidx is not None else None
    if eblk is None or eblk["box_status"] != "valid" or eblk["box_px"] is None:
        return {
            "provenance_class": "unknown_unboxed_or_invalid_box",
            "is_single_marked_cell": False,
            "is_union_or_table": False,
            "is_wrong_owner": False,
            "is_unknown_or_tie": True,
            "matched_item_ids": [],
            "matched_item_roles": [],
            "matched_item_owners": [],
        }

    eidx = eblk["emitted_index"]
    items_by_id = {it["id"]: it for it in page_truth["items"]}
    t_lbl_id = page_truth["fields"][fld]["label_id"]
    t_val_id = page_truth["fields"][fld]["value_id"]

    hit_ids: list[str] = list(alignment["block_hit_items"].get(eidx, []))
    is_merge: bool = bool(alignment["block_is_merge"].get(eidx, False))
    is_tie: bool = bool(alignment["block_is_item_tie"].get(eidx, False))
    mech = (sel_rec.get("mechanisms") or [""])[0]
    is_table_mech = mech.startswith("html_table") or mech.startswith("md_table") or eblk["contains_html_table"]

    # Check single-cell overlap gate directly against all truth items
    elig_ids: list[str] = []
    for it in page_truth["items"]:
        m = box_metrics(it["box"], eblk["box_px"])
        if _passes_overlap_gate(m):
            elig_ids.append(it["id"])

    hit_roles = [items_by_id[i]["role"] for i in hit_ids if i in items_by_id]
    hit_owners = [items_by_id[i]["owner"] for i in hit_ids if i in items_by_id]

    # Case P1: Table container or multi-item merge/union (NEVER promoted to single marked cell!)
    if is_merge or is_table_mech:
        if t_val_id not in hit_ids:
            pclass = "wrong_owner_union_excludes_target"
        elif is_table_mech:
            pclass = "union_table_container_includes_target"
        elif set(hit_ids) == {t_lbl_id, t_val_id}:
            pclass = "union_same_field_label_and_value"
        else:
            pclass = "union_multi_item_includes_target"
        return {
            "provenance_class": pclass,
            "is_single_marked_cell": False,
            "is_union_or_table": True,
            "is_wrong_owner": pclass in WRONG_OWNER_PROVENANCE_CLASSES,
            "is_unknown_or_tie": False,
            "matched_item_ids": hit_ids,
            "matched_item_roles": hit_roles,
            "matched_item_owners": hit_owners,
        }

    # Case P2: Equal-score / spatial tie across items
    if is_tie:
        return {
            "provenance_class": "ambiguous_spatial_tie",
            "is_single_marked_cell": False,
            "is_union_or_table": False,
            "is_wrong_owner": False,
            "is_unknown_or_tie": True,
            "matched_item_ids": hit_ids,
            "matched_item_roles": hit_roles,
            "matched_item_owners": hit_owners,
        }

    # Case P3: Unique single marked cell
    if len(hit_ids) == 1 and len(elig_ids) == 1 and hit_ids[0] == elig_ids[0]:
        mid = hit_ids[0]
        mit = items_by_id[mid]
        if mid == t_val_id:
            pclass = "exact_target_value_cell"
        elif mid == t_lbl_id:
            pclass = "wrong_owner_own_label_cell"
        elif mit["owner"] in TARGET_FIELDS and mit["owner"] != fld:
            pclass = "wrong_owner_other_target_field"
        elif mit["role"] == "distractor":
            pclass = "wrong_owner_distractor"
        else:
            pclass = "wrong_owner_content"
        return {
            "provenance_class": pclass,
            "is_single_marked_cell": True,
            "is_union_or_table": False,
            "is_wrong_owner": pclass in WRONG_OWNER_PROVENANCE_CLASSES,
            "is_unknown_or_tie": False,
            "matched_item_ids": [mid],
            "matched_item_roles": [mit["role"]],
            "matched_item_owners": [mit["owner"]],
        }

    # Case P4: Unmatched or sub-threshold empty/hallucinated region
    return {
        "provenance_class": "unknown_unmatched_region",
        "is_single_marked_cell": False,
        "is_union_or_table": False,
        "is_wrong_owner": False,
        "is_unknown_or_tie": True,
        "matched_item_ids": hit_ids,
        "matched_item_roles": hit_roles,
        "matched_item_owners": hit_owners,
    }


def classify_end_to_end_located_outcome(
    wp49_code: str,
    prov: dict[str, Any],
) -> str:
    """Combine frozen WP-0049 outcome (C/X/A/Fl) with geometric provenance without value-equality credit."""
    if wp49_code == "Fl":
        return "Fl"
    if wp49_code == "A":
        return "A"
    pclass = prov["provenance_class"]
    if wp49_code == "C":
        if pclass == "exact_target_value_cell":
            return "C_CELL"
        if pclass in WRONG_OWNER_PROVENANCE_CLASSES:
            return "X_WRONG_OWNER_SAME_LITERAL"
        if pclass in UNION_PROVENANCE_CLASSES:
            return "C_UNION"
        return "C_UNPROVENANCED"
    # wp49_code == "X"
    if pclass == "exact_target_value_cell":
        return "X_SAME_LOCATION_MISREAD"
    if pclass in WRONG_OWNER_PROVENANCE_CLASSES:
        return "X_WRONG_OWNER"
    return "X_UNION_OR_UNKNOWN"


# ---------------------------------------------------------------------------
# 4. Single page-arm evaluation (authoritative + separated capped prefix)
# ---------------------------------------------------------------------------

def _classify_termination(rec: dict[str, Any] | None) -> str:
    if rec is None:
        return "missing"
    st = rec.get("status")
    fr = rec.get("finish_reason")
    rt = rec.get("raw_text")
    if st == "ok" and fr == "stop" and isinstance(rt, str) and rt.strip():
        return "clean_native_stop"
    if st == "length" or fr == "length":
        return "capped_length"
    if st == "halted" or fr == "halted":
        return "halted"
    if st == "ok" and fr == "stop" and (not isinstance(rt, str) or not rt.strip()):
        return "empty_stop"
    return "error_or_failed"


def _evaluate_text_against_page(
    raw_text: str,
    page_truth: dict[str, Any],
    *,
    is_authoritative_stop: bool,
) -> dict[str, Any]:
    """Run located alignment + frozen selector provenance on a non-empty raw_text string."""
    w, h = int(page_truth["width"]), int(page_truth["height"])
    parsed = parse_emitted_blocks(raw_text, w, h)
    alignment = align_truth_items_to_blocks(page_truth["items"], parsed)
    extracted = extract_fields_v1_1_with_provenance(raw_text)
    items_by_id = {it["id"]: it for it in page_truth["items"]}

    fields_eval: dict[str, dict[str, Any]] = {}
    for fld in TARGET_FIELDS:
        vid = page_truth["fields"][fld]["value_id"]
        lid = page_truth["fields"][fld]["label_id"]
        t_val_norm = wp49_v1_0.normalize_literal(items_by_id[vid]["text"])
        loc_val = alignment["per_item"][vid]
        loc_lbl = alignment["per_item"][lid]
        sel_rec = extracted[fld]
        prov = classify_selected_provenance(fld, sel_rec, page_truth, parsed, alignment)

        if sel_rec["decision"] != "post":
            wp49_code = "A"
        else:
            wp49_code = "C" if sel_rec["extracted"] == t_val_norm else "X"

        e2e_loc = classify_end_to_end_located_outcome(wp49_code, prov)
        fields_eval[fld] = {
            "located_value_status": loc_val["located_status"],
            "located_value_subkind": loc_val["subkind"],
            "located_value_geometry": loc_val["geometry"],
            "located_value_exact": loc_val["literal_exact"],
            "located_value_elsewhere_diagnostic": loc_val["literal_emitted_elsewhere_diagnostic"],
            "located_label_status": loc_lbl["located_status"],
            "selector_decision": sel_rec["decision"],
            "selector_reason": sel_rec["reason"],
            "selector_mechanisms": sel_rec["mechanisms"],
            "wp49_outcome": wp49_code,
            "provenance": prov,
            "end_to_end_located_outcome": e2e_loc,
            "is_wrong_owner_selected_bind": bool(prov["is_wrong_owner"]),
            "is_located_wrong": e2e_loc.startswith("X_"),
            # Private fields stripped prior to public export
            "_private_located_emitted_literal": loc_val["_private_emitted_literal"],
            "_private_selected_extracted": sel_rec["extracted"],
        }

    omitted_count = int(alignment["content_summary_all"]["omitted_or_unlocated_count"])
    return {
        "content_all": alignment["content_summary_all"],
        "content_by_role": alignment["content_summary_by_role"],
        "emitted_block_counts": alignment["emitted_block_counts"],
        "spurious_unmatched_valid_blocks": alignment["spurious_unmatched_valid_blocks"],
        "clean_stop_with_omitted_visible_content": bool(is_authoritative_stop and omitted_count > 0),
        "fields": fields_eval,
    }


def evaluate_page_arm(rec: dict[str, Any] | None, page_truth: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one (page, checkpoint, arm) native wp49-raw/2 row cleanly.

    Authoritative decisions require `clean_native_stop`. For `capped_length`,
    authoritative field outcomes are strictly `Fl` / `unobservable_capped_length`,
    while observed prefix diagnostics are kept in `capped_prefix_diagnostic`.
    """
    term = _classify_termination(rec)
    total_items = len(page_truth["items"])

    base_meta = {
        "termination": term,
        "status": rec.get("status") if rec else "missing",
        "finish_reason": rec.get("finish_reason") if rec else None,
        "n_tokens": rec.get("n_tokens") if rec else None,
        "prompt_tokens": rec.get("prompt_tokens") if rec else None,
        "model_forward_calls": rec.get("model_forward_calls") if rec else None,
        "final_block_calls": rec.get("final_block_calls") if rec else None,
        "wall_s": rec.get("wall_s") if rec else None,
        "native_time_s": rec.get("native_time_s") if rec else None,
        "native_prefill_s": rec.get("native_prefill_s") if rec else None,
        "n_selected": ((rec.get("depth") or {}).get("n_selected") if rec else None),
        "capped_selections": ((rec.get("depth") or {}).get("capped") if rec else None),
        "rollbacks": ((rec.get("depth") or {}).get("rollbacks") if rec else None),
        "bookkeeping_s": ((rec.get("depth") or {}).get("bookkeeping_s") if rec else None),
        "raw_text_sha256": rec.get("raw_text_sha256") if rec else None,
        "token_ids_sha256": rec.get("token_ids_sha256") if rec else None,
        "committed_state_sha256": ((rec.get("depth") or {}).get("committed_state_sha256") if rec else None),
        "peak_allocated_bytes": rec.get("peak_allocated_bytes") if rec else None,
        "peak_reserved_bytes": rec.get("peak_reserved_bytes") if rec else None,
    }

    if term == "clean_native_stop":
        assert rec is not None and isinstance(rec.get("raw_text"), str)
        ev = _evaluate_text_against_page(rec["raw_text"], page_truth, is_authoritative_stop=True)
        return {
            **base_meta,
            "authoritative_stopped": True,
            "clean_stop_with_omitted_visible_content": ev["clean_stop_with_omitted_visible_content"],
            "content_all": ev["content_all"],
            "content_by_role": ev["content_by_role"],
            "emitted_block_counts": ev["emitted_block_counts"],
            "spurious_unmatched_valid_blocks": ev["spurious_unmatched_valid_blocks"],
            "fields": ev["fields"],
            "capped_prefix_diagnostic": None,
        }

    # Authoritative non-stop (`capped_length`, `halted`, `empty_stop`, `error_or_failed`, `missing`)
    unobs_status = "unobservable_capped_length" if term == "capped_length" else f"unobservable_{term}"
    auth_fields: dict[str, dict[str, Any]] = {}
    for fld in TARGET_FIELDS:
        auth_fields[fld] = {
            "located_value_status": unobs_status,
            "located_value_subkind": None,
            "located_value_geometry": None,
            "located_value_exact": False,
            "located_value_elsewhere_diagnostic": False,
            "located_label_status": unobs_status,
            "selector_decision": "failed",
            "selector_reason": term,
            "selector_mechanisms": [],
            "wp49_outcome": "Fl",
            "provenance": {
                "provenance_class": "none_not_posted",
                "is_single_marked_cell": False,
                "is_union_or_table": False,
                "is_wrong_owner": False,
                "is_unknown_or_tie": False,
                "matched_item_ids": [],
                "matched_item_roles": [],
                "matched_item_owners": [],
            },
            "end_to_end_located_outcome": "Fl",
            "is_wrong_owner_selected_bind": False,
            "is_located_wrong": False,
            "_private_located_emitted_literal": None,
            "_private_selected_extracted": None,
        }

    capped_diag: dict[str, Any] | None = None
    if term == "capped_length" and rec is not None and isinstance(rec.get("raw_text"), str) and rec["raw_text"].strip():
        capped_diag = _evaluate_text_against_page(rec["raw_text"], page_truth, is_authoritative_stop=False)
        capped_diag["note"] = "Diagnostic observation of truncated prefix only; authoritative outcome remains Fl."

    return {
        **base_meta,
        "authoritative_stopped": False,
        "clean_stop_with_omitted_visible_content": False,
        "content_all": {
            "total_items": total_items,
            "status_counts": {unobs_status: total_items},
            "single_cell_located_count": 0,
            "single_cell_exact_count": 0,
            "single_cell_wrong_count": 0,
            "merged_multi_item_count": 0,
            "omitted_or_unlocated_count": 0,
            "ambiguous_or_duplicate_count": 0,
            "fraction_single_cell_geo": None,
            "fraction_merged_geo": None,
            "fraction_any_geo": None,
            "fraction_single_cell_literal_exact": None,
            "fraction_omitted_or_unlocated": None,
        },
        "content_by_role": None,
        "emitted_block_counts": None,
        "spurious_unmatched_valid_blocks": None,
        "fields": auth_fields,
        "capped_prefix_diagnostic": capped_diag,
    }


# ---------------------------------------------------------------------------
# 5. Multi-label paired transition taxonomy & contrast summaries
# ---------------------------------------------------------------------------

def classify_field_transition(
    page_a: dict[str, Any],
    page_b: dict[str, Any],
    fld: str,
) -> dict[str, Any]:
    """Compute exact multi-label co-occurring transition events for (arm_a -> arm_b) on one field."""
    fa = page_a["fields"][fld]
    fb = page_b["fields"][fld]
    sa = page_a["termination"]
    sb = page_b["termination"]
    both_stopped = (sa == "clean_native_stop") and (sb == "clean_native_stop")

    la = fa["located_value_status"]
    lb = fb["located_value_status"]
    lit_a = fa["_private_located_emitted_literal"]
    lit_b = fb["_private_located_emitted_literal"]

    events: dict[str, bool] = {
        # Strictly gated corrected misread: both stopped, same single cell, wrong actual literal -> exact
        "corrected_misread_same_location": bool(both_stopped and la == "L_WRONG" and lb == "L_EXACT"),
        "regressed_misread_same_location": bool(both_stopped and la == "L_EXACT" and lb == "L_WRONG"),
        "same_location_wrong_to_different_wrong": bool(
            both_stopped and la == "L_WRONG" and lb == "L_WRONG" and lit_a != lit_b
        ),
        "newly_present_after_clean_stop": bool(
            both_stopped
            and la in ("omitted_or_unlocated", "unlocated_no_valid_box", "L_EMPTY")
            and lb in ("L_EXACT", "L_WRONG")
        ),
        "newly_present_exact_after_clean_stop": bool(
            both_stopped
            and la in ("omitted_or_unlocated", "unlocated_no_valid_box", "L_EMPTY")
            and lb == "L_EXACT"
        ),
        "newly_omitted_after_clean_stop": bool(
            both_stopped
            and la in ("L_EXACT", "L_WRONG")
            and lb in ("omitted_or_unlocated", "unlocated_no_valid_box", "L_EMPTY")
        ),
        "recovered_from_truncation_cap": bool(sa == "capped_length" and sb == "clean_native_stop"),
        "newly_capped_truncation": bool(sa == "clean_native_stop" and sb == "capped_length"),
        "newly_wrong_owner_selected_bind": bool(
            sb == "clean_native_stop"
            and (not fa["is_wrong_owner_selected_bind"])
            and fb["is_wrong_owner_selected_bind"]
        ),
        "repaired_wrong_owner_selected_bind": bool(
            both_stopped
            and fa["is_wrong_owner_selected_bind"]
            and (not fb["is_wrong_owner_selected_bind"])
            and fb["end_to_end_located_outcome"] == "C_CELL"
        ),
        "changed_ownership_evidence": bool(
            both_stopped
            and fa["selector_decision"] == "post"
            and fb["selector_decision"] == "post"
            and (
                fa["provenance"]["provenance_class"] != fb["provenance"]["provenance_class"]
                or fa["provenance"]["matched_item_ids"] != fb["provenance"]["matched_item_ids"]
            )
        ),
        "pairing_or_merge_ambiguity_transition": bool(
            la in ("merged_multi_item", "ambiguous_spatial_tie", "duplicate_emitted_box", "duplicate_with_merged_overlap")
            or lb in ("merged_multi_item", "ambiguous_spatial_tie", "duplicate_emitted_box", "duplicate_with_merged_overlap")
            or fa["selector_reason"] in ("duplicate_label", "ambiguous_spatial_pair", "shared_value_collision", "ambiguous_multi_row_column", "ambiguous_table_orientation")
            or fb["selector_reason"] in ("duplicate_label", "ambiguous_spatial_pair", "shared_value_collision", "ambiguous_multi_row_column", "ambiguous_table_orientation")
        )
        and (
            la != lb
            or fa["selector_reason"] != fb["selector_reason"]
            or fa["end_to_end_located_outcome"] != fb["end_to_end_located_outcome"]
        ),
        "end_to_end_new_wrong_wp49": bool(fa["wp49_outcome"] != "X" and fb["wp49_outcome"] == "X"),
        "end_to_end_new_wrong_located": bool((not fa["is_located_wrong"]) and fb["is_located_wrong"]),
        "residual_unknown": bool(
            la == "unlocated_no_valid_box"
            or lb == "unlocated_no_valid_box"
            or fa["provenance"]["is_unknown_or_tie"]
            or fb["provenance"]["is_unknown_or_tie"]
            or sa in ("halted", "empty_stop", "error_or_failed", "missing")
            or sb in ("halted", "empty_stop", "error_or_failed", "missing")
        ),
    }

    # Capped-prefix sub-classification when transitioning from capped_length -> clean_native_stop
    capped_sub = None
    if events["recovered_from_truncation_cap"]:
        cd = page_a.get("capped_prefix_diagnostic")
        if cd is None:
            capped_sub = "capped_prefix_empty_or_absent"
        else:
            p_st = cd["fields"][fld]["located_value_status"]
            if p_st == "L_EXACT":
                capped_sub = "capped_prefix_already_had_target_exact"
            elif p_st == "L_WRONG":
                capped_sub = "capped_prefix_had_target_wrong"
            elif p_st in ("omitted_or_unlocated", "unlocated_no_valid_box", "L_EMPTY"):
                capped_sub = "addition_after_truncation_missing_in_prefix"
            else:
                capped_sub = f"capped_prefix_{p_st}"

    active_labels = [k for k, v in events.items() if v]
    return {
        "wp49_transition": f"{fa['wp49_outcome']}->{fb['wp49_outcome']}",
        "e2e_located_transition": f"{fa['end_to_end_located_outcome']}->{fb['end_to_end_located_outcome']}",
        "located_value_transition": f"{la}->{lb}",
        "provenance_transition": f"{fa['provenance']['provenance_class']}->{fb['provenance']['provenance_class']}",
        "events": events,
        "active_labels": active_labels,
        "capped_recovery_prefix_class": capped_sub,
    }


def _exact_two_sided_mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def _exact_two_sided_sign_flip_p(diffs: list[float]) -> float:
    m = len(diffs)
    if m == 0:
        return 1.0
    obs = abs(sum(diffs))
    if obs == 0.0:
        return 1.0
    extreme = 0
    total = 1 << m
    for mask in range(total):
        s = 0.0
        for i, d in enumerate(diffs):
            s += d if ((mask >> i) & 1) else -d
        if abs(s) >= obs - 1e-12:
            extreme += 1
    return extreme / total


def _clopper_pearson_upper(k: int, n: int, alpha: float = 0.05) -> float:
    if n <= 0 or k >= n:
        return 1.0
    if k == 0:
        return 1.0 - (alpha ** (1.0 / n))
    # Monotone bisection on exact binomial lower tail P(Bin(n, p) <= k) = alpha
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        cdf = sum(math.comb(n, i) * (mid ** i) * ((1.0 - mid) ** (n - i)) for i in range(0, k + 1))
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def summarize_paired_contrast(
    name: str,
    eval_a: dict[str, dict[str, Any]],
    eval_b: dict[str, dict[str, Any]],
    page_order: list[str],
    *,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Full paired contrast summary over identical opaque page_order (m=6 pages, N=12 fields)."""
    m = len(page_order)
    n_fields = m * len(TARGET_FIELDS)

    wp49_codes = ("C", "X", "A", "Fl")
    wp49_mat = {a: {b: 0 for b in wp49_codes} for a in wp49_codes}
    wp49_rec = wp49_dam = wp49_both_c = wp49_both_nc = 0
    loc_cell_rec = loc_cell_dam = loc_cell_both = loc_cell_neither = 0
    e2e_cell_rec = e2e_cell_dam = e2e_cell_both = e2e_cell_neither = 0

    event_counts: dict[str, int] = {}
    capped_sub_counts: dict[str, int] = {}
    page_term_transitions: dict[str, int] = {}
    per_page_details: list[dict[str, Any]] = []

    fam_diffs_wp49: list[float] = []
    fam_diffs_loc_val: list[float] = []
    fam_diffs_e2e_cell: list[float] = []
    families_with_new_wrong_wp49 = 0
    families_with_new_wrong_located = 0
    token_deltas: list[int] = []
    call_deltas: list[int] = []

    for idx, pid in enumerate(page_order):
        pa = eval_a[pid]
        pb = eval_b[pid]
        pt_key = f"{pa['termination']}->{pb['termination']}"
        page_term_transitions[pt_key] = page_term_transitions.get(pt_key, 0) + 1

        if isinstance(pa.get("n_tokens"), int) and isinstance(pb.get("n_tokens"), int):
            token_deltas.append(pb["n_tokens"] - pa["n_tokens"])
        if isinstance(pa.get("final_block_calls"), int) and isinstance(pb.get("final_block_calls"), int):
            call_deltas.append(pb["final_block_calls"] - pa["final_block_calls"])

        d_wp49 = 0.0
        d_loc = 0.0
        d_e2e = 0.0
        fam_nw_wp49 = False
        fam_nw_loc = False
        f_trans: dict[str, Any] = {}

        for fld in TARGET_FIELDS:
            fa = pa["fields"][fld]
            fb = pb["fields"][fld]
            oa, ob = fa["wp49_outcome"], fb["wp49_outcome"]
            wp49_mat[oa][ob] += 1

            ya, yb = int(oa == "C"), int(ob == "C")
            wp49_both_c += int(ya == 1 and yb == 1)
            wp49_rec += int(ya == 0 and yb == 1)
            wp49_dam += int(ya == 1 and yb == 0)
            wp49_both_nc += int(ya == 0 and yb == 0)
            d_wp49 += (yb - ya) / len(TARGET_FIELDS)

            la, lb = int(fa["located_value_exact"]), int(fb["located_value_exact"])
            loc_cell_both += int(la == 1 and lb == 1)
            loc_cell_rec += int(la == 0 and lb == 1)
            loc_cell_dam += int(la == 1 and lb == 0)
            loc_cell_neither += int(la == 0 and lb == 0)
            d_loc += (lb - la) / len(TARGET_FIELDS)

            ea = int(fa["end_to_end_located_outcome"] == "C_CELL")
            eb = int(fb["end_to_end_located_outcome"] == "C_CELL")
            e2e_cell_both += int(ea == 1 and eb == 1)
            e2e_cell_rec += int(ea == 0 and eb == 1)
            e2e_cell_dam += int(ea == 1 and eb == 0)
            e2e_cell_neither += int(ea == 0 and eb == 0)
            d_e2e += (eb - ea) / len(TARGET_FIELDS)

            tr = classify_field_transition(pa, pb, fld)
            f_trans[fld] = tr
            for k, flag in tr["events"].items():
                if flag:
                    event_counts[k] = event_counts.get(k, 0) + 1
            if tr["capped_recovery_prefix_class"]:
                cs = tr["capped_recovery_prefix_class"]
                capped_sub_counts[cs] = capped_sub_counts.get(cs, 0) + 1
            if tr["events"]["end_to_end_new_wrong_wp49"]:
                fam_nw_wp49 = True
            if tr["events"]["end_to_end_new_wrong_located"]:
                fam_nw_loc = True

        fam_diffs_wp49.append(d_wp49)
        fam_diffs_loc_val.append(d_loc)
        fam_diffs_e2e_cell.append(d_e2e)
        families_with_new_wrong_wp49 += int(fam_nw_wp49)
        families_with_new_wrong_located += int(fam_nw_loc)

        per_page_details.append(
            {
                "ordinal_1based": idx + 1,
                "page_id": pid,
                "termination_transition": pt_key,
                "delta_wp49": d_wp49,
                "delta_located_value_exact": d_loc,
                "delta_e2e_single_cell": d_e2e,
                "fields": f_trans,
            }
        )

    def _lofo_range(diffs: list[float]) -> list[float] | None:
        if len(diffs) < 2:
            return None
        s = sum(diffs)
        vals = [(s - d) / (len(diffs) - 1) for d in diffs]
        return [round(min(vals), 6), round(max(vals), 6)]

    hoeff_hw = 2.0 * math.sqrt(math.log(2.0 / alpha) / (2.0 * m)) if m > 0 else None
    return {
        "contrast": name,
        "denominators": {"pages": m, "fields": n_fields},
        "wp49_end_to_end": {
            "transition_4x4": wp49_mat,
            "both_correct": wp49_both_c,
            "recovered": wp49_rec,
            "regressed": wp49_dam,
            "both_noncorrect": wp49_both_nc,
            "net_fields": wp49_rec - wp49_dam,
            "delta_exact": (wp49_rec - wp49_dam) / n_fields if n_fields else None,
            "family_diffs": fam_diffs_wp49,
            "lofo_range": _lofo_range(fam_diffs_wp49),
            "mcnemar_two_sided_p": _exact_two_sided_mcnemar_p(wp49_rec, wp49_dam),
            "sign_flip_two_sided_p": _exact_two_sided_sign_flip_p(fam_diffs_wp49),
            "hoeffding_95_half_width": round(hoeff_hw, 6) if hoeff_hw is not None else None,
            "families_with_new_wrong": families_with_new_wrong_wp49,
            "clopper_pearson_95_new_wrong_upper": round(_clopper_pearson_upper(families_with_new_wrong_wp49, m, alpha), 6) if m else None,
        },
        "located_single_cell_value": {
            "both_exact": loc_cell_both,
            "recovered": loc_cell_rec,
            "regressed": loc_cell_dam,
            "both_nonexact": loc_cell_neither,
            "net_fields": loc_cell_rec - loc_cell_dam,
            "delta_exact": (loc_cell_rec - loc_cell_dam) / n_fields if n_fields else None,
            "family_diffs": fam_diffs_loc_val,
            "lofo_range": _lofo_range(fam_diffs_loc_val),
            "mcnemar_two_sided_p": _exact_two_sided_mcnemar_p(loc_cell_rec, loc_cell_dam),
            "sign_flip_two_sided_p": _exact_two_sided_sign_flip_p(fam_diffs_loc_val),
        },
        "end_to_end_located_single_cell": {
            "both_c_cell": e2e_cell_both,
            "recovered": e2e_cell_rec,
            "regressed": e2e_cell_dam,
            "both_non_c_cell": e2e_cell_neither,
            "net_fields": e2e_cell_rec - e2e_cell_dam,
            "delta_exact": (e2e_cell_rec - e2e_cell_dam) / n_fields if n_fields else None,
            "family_diffs": fam_diffs_e2e_cell,
            "lofo_range": _lofo_range(fam_diffs_e2e_cell),
            "families_with_new_wrong_located": families_with_new_wrong_located,
            "clopper_pearson_95_new_wrong_located_upper": round(
                _clopper_pearson_upper(families_with_new_wrong_located, m, alpha), 6
            ) if m else None,
        },
        "multi_label_event_counts": dict(sorted(event_counts.items())),
        "capped_recovery_prefix_breakdown": dict(sorted(capped_sub_counts.items())),
        "page_termination_transitions": dict(sorted(page_term_transitions.items())),
        "workload_deltas": {
            "token_delta_sum": sum(token_deltas) if token_deltas else None,
            "final_block_call_delta_sum": sum(call_deltas) if call_deltas else None,
        },
        "per_page": per_page_details,
    }


# ---------------------------------------------------------------------------
# 6. Three-way control parity verification (`stock` / `observe` / `duplicate`)
# ---------------------------------------------------------------------------

def _selected_trace(rec: dict[str, Any] | None) -> list[list[Any]]:
    sel = ((rec or {}).get("depth") or {}).get("selected") or []
    return [[s.get("k"), s.get("token_in"), s.get("pos"), s.get("committed")] for s in sel]


def verify_checkpoint_three_way_parity(
    checkpoint: str,
    stock_rows: dict[str, dict[str, Any]],
    observe_rows: dict[str, dict[str, Any]],
    dup_rows: dict[str, dict[str, Any]],
    page_order: list[str],
) -> dict[str, Any]:
    """Verify full stock == observe == duplicate parity chain + controller invariants."""
    mismatches: list[dict[str, Any]] = []
    total_selected_obs = 0
    total_selected_dup = 0
    zero_selected_pages: list[str] = []

    for pid in page_order:
        sr = stock_rows.get(pid)
        ob = observe_rows.get(pid)
        du = dup_rows.get(pid)
        diffs: list[str] = []
        if sr is None:
            diffs.append("missing_stock")
        if ob is None:
            diffs.append("missing_observe")
        if du is None:
            diffs.append("missing_duplicate")
        if diffs:
            mismatches.append({"page_id": pid, "diffs": diffs})
            continue

        assert sr is not None and ob is not None and du is not None
        for k in ("image_sha256", "checkpoint_sha256", "status", "finish_reason", "raw_text_sha256", "token_ids_sha256", "n_tokens"):
            if sr.get(k) != ob.get(k):
                diffs.append(f"stock_vs_observe_{k}_mismatch")
            if sr.get(k) != du.get(k):
                diffs.append(f"stock_vs_duplicate_{k}_mismatch")

        od = ob.get("depth") or {}
        dd = du.get("depth") or {}
        n_obs = int(od.get("n_selected") or 0)
        n_dup = int(dd.get("n_selected") or 0)
        total_selected_obs += n_obs
        total_selected_dup += n_dup
        if n_dup == 0:
            zero_selected_pages.append(pid)
        if n_obs != n_dup:
            diffs.append(f"n_selected_mismatch(obs={n_obs},dup={n_dup})")

        if _selected_trace(ob) != _selected_trace(du):
            diffs.append("observe_vs_duplicate_committed_trace_mismatch")
        if od.get("committed_state_sha256") != dd.get("committed_state_sha256"):
            diffs.append("observe_vs_duplicate_committed_sha256_mismatch")

        # Physical call count identities
        s_fwd = sr.get("model_forward_calls")
        o_calls = ob.get("final_block_calls")
        d_calls = du.get("final_block_calls")
        if isinstance(s_fwd, int) and isinstance(o_calls, int) and o_calls != s_fwd:
            diffs.append(f"observe_call_count_mismatch({o_calls}!={s_fwd})")
        if isinstance(s_fwd, int) and isinstance(d_calls, int) and d_calls != s_fwd + n_dup:
            diffs.append(f"duplicate_call_increment_mismatch({d_calls}!={s_fwd}+{n_dup})")

        # Native controller invariants on duplicate
        if n_dup > 0 and dd.get("branch_equal_all") is not True:
            diffs.append("duplicate_branch_equal_all_false")
        if n_dup > 0 and dd.get("raw_winner_equal_all") is not True:
            diffs.append("duplicate_raw_winner_equal_all_false")
        if dd.get("one_entry_per_position") is not True:
            diffs.append("duplicate_one_entry_per_position_false")
        if dd.get("alias_restored_all") is not True:
            diffs.append("duplicate_alias_restored_all_false")
        if dd.get("calls_identity") is not True:
            diffs.append("duplicate_calls_identity_false")
        if int(dd.get("rollbacks") or 0) != 0:
            diffs.append(f"duplicate_rollbacks_nonzero({dd.get('rollbacks')})")

        if diffs:
            mismatches.append({"page_id": pid, "diffs": diffs})

    passed_all_pages = len(mismatches) == 0
    non_vacuous = total_selected_dup > 0 and total_selected_obs == total_selected_dup
    return {
        "checkpoint": checkpoint,
        "pages_required": len(page_order),
        "passed": passed_all_pages,
        "non_vacuous": non_vacuous,
        "repeat_efficacy_admissible": bool(passed_all_pages and non_vacuous),
        "total_selected_observe": total_selected_obs,
        "total_selected_duplicate": total_selected_dup,
        "zero_selected_pages": zero_selected_pages,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# 7. Immutable 4-tier recheck priority selection & 8-arm recheck comparison
# ---------------------------------------------------------------------------

def select_recheck_page(
    eval_by_ckpt_arm: dict[tuple[str, str], dict[str, dict[str, Any]]],
    page_order: list[str],
    *,
    primary_freeze_sha256: str | None = None,
) -> dict[str, Any]:
    """Select the single opaque qualifying family under the immutable WP-0050 priority rule.

    Priority (evaluated across checkpoints in deterministic order theta0-stock, fitted;
    within a priority chooses the FIRST page in frozen `page_order`):
      P1: uniquely observed wrong-to-correct at the same source location between
          duplicate and repeat with both decodes cleanly stopped natively.
      P2: newly wrong-owner selected bind between duplicate and repeat.
      P3: capped-to-stopped page (duplicate length -> repeat clean_native_stop).
      P4: fallback to first family in frozen `page_order`.

    Returns ONLY opaque choice & priority metadata (zero truth/literals/strata/families).
    """
    if not page_order:
        raise ValueError("Empty page_order")

    # Precompute per-page priority triggers
    p1_hits: dict[str, list[tuple[str, str]]] = {}
    p2_hits: dict[str, list[tuple[str, str]]] = {}
    p3_hits: dict[str, list[str]] = {}

    for pid in page_order:
        for ckpt in CHECKPOINTS:
            du_map = eval_by_ckpt_arm.get((ckpt, "duplicate"))
            re_map = eval_by_ckpt_arm.get((ckpt, "repeat"))
            if not du_map or not re_map or pid not in du_map or pid not in re_map:
                continue
            pa, pb = du_map[pid], re_map[pid]
            if pa["termination"] == "capped_length" and pb["termination"] == "clean_native_stop":
                p3_hits.setdefault(pid, []).append(ckpt)
            for fld in TARGET_FIELDS:
                tr = classify_field_transition(pa, pb, fld)
                if tr["events"]["corrected_misread_same_location"]:
                    p1_hits.setdefault(pid, []).append((ckpt, fld))
                if tr["events"]["newly_wrong_owner_selected_bind"]:
                    p2_hits.setdefault(pid, []).append((ckpt, fld))

    for pid in page_order:
        if pid in p1_hits:
            return {
                "schema": RECHECK_SELECT_SCHEMA,
                "selected_page_id": pid,
                "selected_ordinal_1based": page_order.index(pid) + 1,
                "priority_rank": 1,
                "priority_code": "P1_same_location_wrong_to_correct",
                "qualifying_checkpoints": sorted({c for c, _ in p1_hits[pid]}),
                "qualifying_fields": sorted({f for _, f in p1_hits[pid]}),
                "primary_freeze_sha256": primary_freeze_sha256,
                "replaces_primary": False,
            }
    for pid in page_order:
        if pid in p2_hits:
            return {
                "schema": RECHECK_SELECT_SCHEMA,
                "selected_page_id": pid,
                "selected_ordinal_1based": page_order.index(pid) + 1,
                "priority_rank": 2,
                "priority_code": "P2_newly_wrong_owner_selected_bind",
                "qualifying_checkpoints": sorted({c for c, _ in p2_hits[pid]}),
                "qualifying_fields": sorted({f for _, f in p2_hits[pid]}),
                "primary_freeze_sha256": primary_freeze_sha256,
                "replaces_primary": False,
            }
    for pid in page_order:
        if pid in p3_hits:
            return {
                "schema": RECHECK_SELECT_SCHEMA,
                "selected_page_id": pid,
                "selected_ordinal_1based": page_order.index(pid) + 1,
                "priority_rank": 3,
                "priority_code": "P3_capped_to_stopped_page",
                "qualifying_checkpoints": sorted(set(p3_hits[pid])),
                "qualifying_fields": [],
                "primary_freeze_sha256": primary_freeze_sha256,
                "replaces_primary": False,
            }

    return {
        "schema": RECHECK_SELECT_SCHEMA,
        "selected_page_id": page_order[0],
        "selected_ordinal_1based": 1,
        "priority_rank": 4,
        "priority_code": "P4_fallback_first_family",
        "qualifying_checkpoints": [],
        "qualifying_fields": [],
        "primary_freeze_sha256": primary_freeze_sha256,
        "replaces_primary": False,
    }


def compare_recheck_8arms(
    page_id: str,
    page_truth: dict[str, Any],
    primary_rows_by_ckpt_arm: dict[tuple[str, str], dict[str, Any] | None],
    recheck_rows_by_ckpt_arm: dict[tuple[str, str], dict[str, Any] | None],
) -> dict[str, Any]:
    """Compare all 8 recheck arms on `page_id` against primary (sequences, codes, traces).

    Never replaces primary rows. Emits safe comparison facts (zero literals).
    """
    comparisons: list[dict[str, Any]] = []
    all_8_present = True
    all_8_token_equal = True
    all_8_codes_equal = True
    all_depth_traces_equal = True

    for ckpt in CHECKPOINTS:
        for arm in ALL_ARMS:
            pr = primary_rows_by_ckpt_arm.get((ckpt, arm))
            rr = recheck_rows_by_ckpt_arm.get((ckpt, arm))
            pe = evaluate_page_arm(pr, page_truth)
            re_ = evaluate_page_arm(rr, page_truth)

            present = pr is not None and rr is not None
            if not present:
                all_8_present = False

            toks_p = pr.get("token_ids") if pr else None
            toks_r = rr.get("token_ids") if rr else None
            first_diff_tok = None
            if isinstance(toks_p, list) and isinstance(toks_r, list):
                for idx in range(min(len(toks_p), len(toks_r))):
                    if toks_p[idx] != toks_r[idx]:
                        first_diff_tok = idx
                        break
                if first_diff_tok is None and len(toks_p) != len(toks_r):
                    first_diff_tok = min(len(toks_p), len(toks_r))
            tok_eq = present and (toks_p == toks_r) and (pe["token_ids_sha256"] == re_["token_ids_sha256"])
            text_eq = present and (pe["raw_text_sha256"] == re_["raw_text_sha256"])
            if not tok_eq:
                all_8_token_equal = False

            codes_p = {
                f: (pe["fields"][f]["wp49_outcome"], pe["fields"][f]["end_to_end_located_outcome"], pe["fields"][f]["located_value_status"], pe["fields"][f]["provenance"]["provenance_class"])
                for f in TARGET_FIELDS
            }
            codes_r = {
                f: (re_["fields"][f]["wp49_outcome"], re_["fields"][f]["end_to_end_located_outcome"], re_["fields"][f]["located_value_status"], re_["fields"][f]["provenance"]["provenance_class"])
                for f in TARGET_FIELDS
            }
            codes_eq = present and (pe["termination"] == re_["termination"]) and (codes_p == codes_r)
            if not codes_eq:
                all_8_codes_equal = False

            trace_eq: bool | None = None
            if arm != "stock":
                trace_eq = present and (_selected_trace(pr) == _selected_trace(rr)) and (
                    pe["committed_state_sha256"] == re_["committed_state_sha256"]
                )
                if not trace_eq:
                    all_depth_traces_equal = False

            comparisons.append(
                {
                    "checkpoint": ckpt,
                    "arm": arm,
                    "present_in_both": present,
                    "termination_primary": pe["termination"],
                    "termination_recheck": re_["termination"],
                    "token_sequence_equal": tok_eq,
                    "first_differing_token_index": first_diff_tok,
                    "raw_text_sha256_equal": text_eq,
                    "codes_and_provenance_equal": codes_eq,
                    "selected_state_trace_equal": trace_eq,
                    "n_tokens_primary": pe["n_tokens"],
                    "n_tokens_recheck": re_["n_tokens"],
                    "final_block_calls_primary": pe["final_block_calls"],
                    "final_block_calls_recheck": re_["final_block_calls"],
                    "wall_s_primary": pe["wall_s"],
                    "wall_s_recheck": re_["wall_s"],
                }
            )

    return {
        "schema": RECHECK_COMPARE_SCHEMA,
        "page_id": page_id,
        "replaces_primary": False,
        "arms_checked": len(comparisons),
        "all_8_arms_present": all_8_present,
        "all_8_token_sequences_equal": all_8_token_equal,
        "all_8_codes_and_provenance_equal": all_8_codes_equal,
        "all_depth_selected_state_traces_equal": all_depth_traces_equal,
        "arms": comparisons,
    }


# ---------------------------------------------------------------------------
# 8. Seven-role row partitioning, full cohort scoring & safe leak-free export
# ---------------------------------------------------------------------------

def classify_record_role(rec: dict[str, Any]) -> str:
    """Partition one wp49-raw/2 row into the 7 non-train roles; raise on forbidden train/fit."""
    phase = str(rec.get("phase") or "").strip()
    label = str(rec.get("label") or "").strip()
    if phase in FORBIDDEN_TRAIN_PHASES or label in FORBIDDEN_TRAIN_LABELS:
        raise ValueError(f"Forbidden training record encountered (train absent in WP-0050): phase={phase!r}, label={label!r}")
    if rec.get("warm") is False or phase == "warmup" or label.lower() == "warmup":
        return "warmup"
    if phase in ("smoke", "smoke-depth") or label in ("smoke", "Dsmoke"):
        return "smoke"
    if phase == "qualify-stock" or label in ("S1", "S2", "Z"):
        return "qual_stock"
    if phase in ("qualify-depth", "qualify-fitted-depth", "qualify", "qual") or label in ("P", "O", "D", "R", "Dfixed", "Q"):
        return "qual_depth"
    if phase == "recheck" or label in ("RC", "recheck"):
        return "recheck"
    if phase == "recovery" or label in ("recovery", "interrupted"):
        return "recovery"
    return "primary"


def validate_raw_record_integrity(rec: dict[str, Any], line_no: int) -> list[str]:
    errs: list[str] = []
    if rec.get("schema") != "wp49-raw/2":
        errs.append(f"line {line_no}: expected schema 'wp49-raw/2', got {rec.get('schema')!r}")
    for k in ("page_id", "checkpoint", "arm", "status"):
        if not isinstance(rec.get(k), str) or not rec[k]:
            errs.append(f"line {line_no}: missing/invalid {k}")
    if rec.get("arm") not in ALL_ARMS:
        errs.append(f"line {line_no}: invalid arm {rec.get('arm')!r}")
    rt = rec.get("raw_text")
    if isinstance(rt, str) and rec.get("raw_text_sha256") is not None:
        if sha256_bytes(rt.encode("utf-8")) != rec["raw_text_sha256"]:
            errs.append(f"line {line_no}: raw_text_sha256 mismatch")
    toks = rec.get("token_ids")
    if isinstance(toks, list) and rec.get("token_ids_sha256") is not None:
        tok_sha = sha256_bytes(json.dumps(toks, separators=(",", ":")).encode("utf-8"))
        if tok_sha != rec["token_ids_sha256"]:
            errs.append(f"line {line_no}: token_ids_sha256 mismatch")
    return errs


def summarize_single_arm(
    ckpt: str,
    arm: str,
    evals: dict[str, dict[str, Any]],
    page_order: list[str],
) -> dict[str, Any]:
    """Summarize one (checkpoint, arm) over all pages (m=6 pages, N=12 fields)."""
    m = len(page_order)
    n_fields = m * len(TARGET_FIELDS)
    wp49_counts = {c: 0 for c in ("C", "X", "A", "Fl")}
    e2e_loc_counts: dict[str, int] = {}
    loc_val_counts: dict[str, int] = {}
    prov_counts: dict[str, int] = {}
    term_counts: dict[str, int] = {}
    clean_stop_omitted_pages = 0
    wrong_owner_binds = 0

    f_geo_vals: list[float] = []
    f_merged_vals: list[float] = []
    f_lit_vals: list[float] = []
    f_omit_vals: list[float] = []

    walls: list[float] = []
    toks: list[int] = []
    calls: list[int] = []
    sels: list[int] = []
    books: list[float] = []
    peak_allocs: list[int] = []
    peak_resvs: list[int] = []
    per_page_codes: list[dict[str, Any]] = []

    for idx, pid in enumerate(page_order):
        pe = evals[pid]
        t = pe["termination"]
        term_counts[t] = term_counts.get(t, 0) + 1
        if pe["clean_stop_with_omitted_visible_content"]:
            clean_stop_omitted_pages += 1
        ca = pe["content_all"]
        if pe["authoritative_stopped"]:
            if ca["fraction_single_cell_geo"] is not None:
                f_geo_vals.append(ca["fraction_single_cell_geo"])
            if ca["fraction_merged_geo"] is not None:
                f_merged_vals.append(ca["fraction_merged_geo"])
            if ca["fraction_single_cell_literal_exact"] is not None:
                f_lit_vals.append(ca["fraction_single_cell_literal_exact"])
            if ca["fraction_omitted_or_unlocated"] is not None:
                f_omit_vals.append(ca["fraction_omitted_or_unlocated"])

        if isinstance(pe.get("wall_s"), (int, float)):
            walls.append(float(pe["wall_s"]))
        if isinstance(pe.get("n_tokens"), int):
            toks.append(pe["n_tokens"])
        if isinstance(pe.get("final_block_calls"), int):
            calls.append(pe["final_block_calls"])
        if isinstance(pe.get("n_selected"), int):
            sels.append(pe["n_selected"])
        if isinstance(pe.get("bookkeeping_s"), (int, float)):
            books.append(float(pe["bookkeeping_s"]))
        if isinstance(pe.get("peak_allocated_bytes"), int):
            peak_allocs.append(pe["peak_allocated_bytes"])
        if isinstance(pe.get("peak_reserved_bytes"), int):
            peak_resvs.append(pe["peak_reserved_bytes"])

        pf: dict[str, Any] = {}
        for fld in TARGET_FIELDS:
            f = pe["fields"][fld]
            wp49_counts[f["wp49_outcome"]] += 1
            e2e = f["end_to_end_located_outcome"]
            e2e_loc_counts[e2e] = e2e_loc_counts.get(e2e, 0) + 1
            lv = f["located_value_status"]
            loc_val_counts[lv] = loc_val_counts.get(lv, 0) + 1
            pc = f["provenance"]["provenance_class"]
            prov_counts[pc] = prov_counts.get(pc, 0) + 1
            if f["is_wrong_owner_selected_bind"]:
                wrong_owner_binds += 1
            pf[fld] = {
                "wp49": f["wp49_outcome"],
                "e2e_located": e2e,
                "located_value": lv,
                "provenance": pc,
            }
        per_page_codes.append(
            {
                "ordinal_1based": idx + 1,
                "page_id": pid,
                "termination": t,
                "clean_stop_with_omitted_visible_content": pe["clean_stop_with_omitted_visible_content"],
                "fields": pf,
            }
        )

    return {
        "checkpoint": ckpt,
        "arm": arm,
        "is_efficacy_arm": arm in EFFICACY_ARMS,
        "arm_role": "state_parity_control_excluded_from_efficacy" if arm == "observe" else (
            "uninstrumented_ordinary_stock_baseline" if arm == "stock" else (
                "compute_matched_duplicate_control" if arm == "duplicate" else "output_fed_repeat_treatment"
            )
        ),
        "denominators": {"pages": m, "fields": n_fields},
        "termination_counts": dict(sorted(term_counts.items())),
        "clean_stop_with_omitted_visible_content_pages": clean_stop_omitted_pages,
        "wp49_counts": wp49_counts,
        "wp49_exact_rate": wp49_counts["C"] / n_fields if n_fields else None,
        "end_to_end_located_counts": dict(sorted(e2e_loc_counts.items())),
        "located_value_counts": dict(sorted(loc_val_counts.items())),
        "provenance_counts": dict(sorted(prov_counts.items())),
        "wrong_owner_selected_binds": wrong_owner_binds,
        "stopped_content_completeness_means": {
            "stopped_pages_n": len(f_geo_vals),
            "mean_fraction_single_cell_geo": round(statistics.mean(f_geo_vals), 6) if f_geo_vals else None,
            "mean_fraction_merged_geo": round(statistics.mean(f_merged_vals), 6) if f_merged_vals else None,
            "mean_fraction_single_cell_literal_exact": round(statistics.mean(f_lit_vals), 6) if f_lit_vals else None,
            "mean_fraction_omitted_or_unlocated": round(statistics.mean(f_omit_vals), 6) if f_omit_vals else None,
        },
        "resources": {
            "wall_s_sum": round(sum(walls), 4) if walls else None,
            "wall_s_median": round(statistics.median(walls), 4) if walls else None,
            "output_tokens_total": sum(toks) if toks else None,
            "final_block_calls_total": sum(calls) if calls else None,
            "selected_positions_total": sum(sels) if sels else None,
            "bookkeeping_s_total": round(sum(books), 4) if books else None,
            "peak_allocated_bytes_max": max(peak_allocs) if peak_allocs else None,
            "peak_reserved_bytes_max": max(peak_resvs) if peak_resvs else None,
        },
        "per_page_codes": per_page_codes,
    }


def score_wp50_cohort(
    truth_doc: dict[str, Any],
    pages_doc: dict[str, Any],
    raw_records: list[dict[str, Any]],
    *,
    expected_fitted_sha256: str | None = None,
    primary_freeze_sha256: str | None = None,
) -> dict[str, Any]:
    """Score complete WP-0050 primary (+ optional recheck) wp49-raw/2 records cleanly."""
    page_order = [p["id"] for p in pages_doc["pages"]]
    expected_img_sha = {p["id"]: p["sha256"] for p in pages_doc["pages"]}
    truth_pages = truth_doc["pages"]

    role_counts = {r: 0 for r in RECORD_ROLES}
    schema_errors: list[str] = []
    primary_rows: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    recheck_rows: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    preserved_warmups: list[dict[str, Any]] = []
    preserved_non_primary: dict[str, int] = {}

    for idx, rec in enumerate(raw_records, start=1):
        errs = validate_raw_record_integrity(rec, idx)
        if errs:
            schema_errors.extend(errs)
            continue
        try:
            role = classify_record_role(rec)
        except ValueError as exc:
            schema_errors.append(f"line {idx}: {exc}")
            continue
        role_counts[role] += 1

        if role == "warmup":
            preserved_warmups.append(
                {
                    "page_id": rec.get("page_id"),
                    "checkpoint": rec.get("checkpoint"),
                    "arm": rec.get("arm"),
                    "status": rec.get("status"),
                    "finish_reason": rec.get("finish_reason"),
                    "wall_s": rec.get("wall_s"),
                    "n_tokens": rec.get("n_tokens"),
                }
            )
            continue
        if role in ("smoke", "qual_stock", "qual_depth", "recovery"):
            preserved_non_primary[role] = preserved_non_primary.get(role, 0) + 1
            continue

        pid = rec["page_id"]
        ckpt = rec["checkpoint"]
        arm = rec["arm"]
        if pid not in truth_pages:
            schema_errors.append(f"line {idx}: unknown page_id {pid!r} for role {role}")
            continue
        if expected_img_sha.get(pid) and rec.get("image_sha256") != expected_img_sha[pid]:
            schema_errors.append(f"line {idx}: image_sha256 mismatch for {pid}")
        if expected_fitted_sha256 is not None and ckpt == "fitted":
            if rec.get("checkpoint_sha256") != expected_fitted_sha256:
                schema_errors.append(f"line {idx}: fitted checkpoint_sha256 mismatch")
        if ckpt == "theta0-stock" and rec.get("checkpoint_sha256") is not None:
            schema_errors.append(f"line {idx}: theta0-stock must have null sidecar checkpoint_sha256")

        bucket = primary_rows if role == "primary" else recheck_rows
        arm_map = bucket.setdefault((ckpt, arm), {})
        if pid in arm_map:
            schema_errors.append(f"line {idx}: duplicate {role} record for ({ckpt}, {arm}, {pid})")
            continue
        arm_map[pid] = rec

    # Evaluate all 8 (checkpoint, arm) combinations across all pages
    eval_by_ckpt_arm: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    arm_summaries: dict[str, dict[str, Any]] = {}
    for ckpt in CHECKPOINTS:
        for arm in ALL_ARMS:
            rmap = primary_rows.get((ckpt, arm), {})
            emap = {pid: evaluate_page_arm(rmap.get(pid), truth_pages[pid]) for pid in page_order}
            eval_by_ckpt_arm[(ckpt, arm)] = emap
            arm_summaries[f"{ckpt}::{arm}"] = summarize_single_arm(ckpt, arm, emap, page_order)

    # Three-way parity verification per checkpoint (stock == observe == duplicate)
    parity: dict[str, Any] = {}
    for ckpt in CHECKPOINTS:
        parity[ckpt] = verify_checkpoint_three_way_parity(
            ckpt,
            primary_rows.get((ckpt, "stock"), {}),
            primary_rows.get((ckpt, "observe"), {}),
            primary_rows.get((ckpt, "duplicate"), {}),
            page_order,
        )

    # Required paired contrasts (all over identical 6 families / 12 fields)
    contrast_specs = [
        ("theta0_stock_vs_fitted_stock", ("theta0-stock", "stock"), ("fitted", "stock")),
        ("theta0_stock_vs_duplicate", ("theta0-stock", "stock"), ("theta0-stock", "duplicate")),
        ("fitted_stock_vs_duplicate", ("fitted", "stock"), ("fitted", "duplicate")),
        ("theta0_duplicate_vs_repeat", ("theta0-stock", "duplicate"), ("theta0-stock", "repeat")),
        ("fitted_duplicate_vs_repeat", ("fitted", "duplicate"), ("fitted", "repeat")),
        ("theta0_stock_vs_fitted_repeat", ("theta0-stock", "stock"), ("fitted", "repeat")),
        ("theta0_stock_vs_observe_control", ("theta0-stock", "stock"), ("theta0-stock", "observe")),
        ("fitted_stock_vs_observe_control", ("fitted", "stock"), ("fitted", "observe")),
    ]
    contrasts: dict[str, Any] = {}
    for cname, key_a, key_b in contrast_specs:
        c = summarize_paired_contrast(cname, eval_by_ckpt_arm[key_a], eval_by_ckpt_arm[key_b], page_order)
        if cname == "theta0_duplicate_vs_repeat":
            c["admissible"] = parity["theta0-stock"]["repeat_efficacy_admissible"]
        elif cname == "fitted_duplicate_vs_repeat":
            c["admissible"] = parity["fitted"]["repeat_efficacy_admissible"]
        elif cname == "theta0_stock_vs_fitted_repeat":
            c["admissible"] = parity["fitted"]["repeat_efficacy_admissible"]
        else:
            c["admissible"] = True
        contrasts[cname] = c

    # Immutable 4-tier recheck selection (strictly opaque)
    recheck_selection = select_recheck_page(
        eval_by_ckpt_arm,
        page_order,
        primary_freeze_sha256=primary_freeze_sha256,
    )

    # Optional separate 8-arm recheck comparison (never replaces primary!)
    recheck_comparison = None
    if recheck_rows:
        rc_pid = recheck_selection["selected_page_id"]
        rc_prim = {(c, a): primary_rows.get((c, a), {}).get(rc_pid) for c in CHECKPOINTS for a in ALL_ARMS}
        rc_new = {(c, a): recheck_rows.get((c, a), {}).get(rc_pid) for c in CHECKPOINTS for a in ALL_ARMS}
        recheck_comparison = compare_recheck_8arms(rc_pid, truth_pages[rc_pid], rc_prim, rc_new)

    primary_recorded_count = sum(len(primary_rows.get((c, a), {})) for c in CHECKPOINTS for a in ALL_ARMS)
    return {
        "schema": SCORER_SCHEMA,
        "geo_params": GEO_PARAMS,
        "schema_errors": schema_errors,
        "valid_without_schema_errors": len(schema_errors) == 0,
        "record_role_counts": role_counts,
        "primary_page_arms_recorded": primary_recorded_count,
        "primary_page_arms_expected": len(page_order) * len(CHECKPOINTS) * len(ALL_ARMS),
        "preserved_warmups_count": len(preserved_warmups),
        "preserved_warmups": preserved_warmups,
        "preserved_non_primary_counts": preserved_non_primary,
        "parity": parity,
        "arms": arm_summaries,
        "contrasts": contrasts,
        "recheck_selection": recheck_selection,
        "recheck_comparison": recheck_comparison,
        # Private evaluations (stripped in build_public_safe_report!)
        "_private_page_evals": {
            f"{c}::{a}": eval_by_ckpt_arm[(c, a)] for c in CHECKPOINTS for a in ALL_ARMS
        },
    }


def strip_private_fields(obj: Any) -> Any:
    """Recursively remove any `_private_*` keys for public safe reporting."""
    if isinstance(obj, dict):
        return {k: strip_private_fields(v) for k, v in obj.items() if not str(k).startswith("_private")}
    if isinstance(obj, list):
        return [strip_private_fields(x) for x in obj]
    return obj


HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def audit_no_secret_leaks(public_obj: Any, truth_doc: dict[str, Any]) -> dict[str, Any]:
    """Scan every non-hash string leaf in `public_obj` to prove zero truth literals or family names leak."""
    protected: set[str] = set()
    public_field_names = {"Reference", "Amount", "Reference:", "Amount:"}
    for pt in truth_doc.get("pages", {}).values():
        if isinstance(pt.get("family"), str) and pt["family"].strip():
            protected.add(pt["family"].strip())
        for it in pt.get("items", []):
            if it.get("role") == "label":
                continue
            txt = str(it.get("text") or "").strip()
            if txt in public_field_names:
                continue
            # Protect all target values, distractor literals, and distinctive >= 6-char content items
            if it.get("role") in ("value", "distractor") and len(txt) >= 2:
                protected.add(txt)
            elif len(txt) >= 6:
                protected.add(txt)

    leaves: list[str] = []

    def _walk(x: Any) -> None:
        if isinstance(x, dict):
            for k, v in x.items():
                leaves.append(str(k))
                _walk(v)
        elif isinstance(x, list):
            for v in x:
                _walk(v)
        elif isinstance(x, str):
            leaves.append(x)

    _walk(public_obj)
    non_hash_leaves = [s for s in leaves if not HEX64_RE.match(s)]
    leaks = 0
    currency_found = False
    for leaf in non_hash_leaves:
        if "$" in leaf:
            currency_found = True
        for secret in protected:
            if secret in leaf:
                leaks += 1
                break
    return {
        "protected_literals_checked": len(protected),
        "non_hash_string_leaves_scanned": len(non_hash_leaves),
        "leaks_found": leaks,
        "currency_symbol_found": currency_found,
        "passed": leaks == 0 and (not currency_found),
    }


def build_public_safe_report(full_result: dict[str, Any], truth_doc: dict[str, Any]) -> dict[str, Any]:
    """Produce a guaranteed leak-free public aggregate report from a full private score result."""
    safe = strip_private_fields(full_result)
    audit = audit_no_secret_leaks(safe, truth_doc)
    if not audit["passed"]:
        raise RuntimeError(f"Secret redaction audit failed: leaks={audit['leaks_found']}, currency={audit['currency_symbol_found']}")
    safe["redaction_audit"] = audit
    return safe


def _load_jsonl_files(paths: list[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in paths:
        for line in p.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s:
                rows.append(json.loads(s))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0050 independent located-field scorer (offline CPU)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("score", help="Score one or more wp49-raw/2 raw.jsonl files against private truth")
    sc.add_argument("--input-dir", required=True, type=Path)
    sc.add_argument("--truth", required=True, type=Path)
    sc.add_argument("--raw", required=True, type=Path, nargs="+")
    sc.add_argument("--expected-fitted-sha256", type=str, default=None)
    sc.add_argument("--primary-freeze-sha256", type=str, default=None)
    sc.add_argument("--private-out", type=Path, default=None)
    sc.add_argument("--safe-out", type=Path, default=None)

    args = ap.parse_args(argv)
    if args.cmd == "score":
        pages_doc = json.loads((args.input_dir / "pages.json").read_text(encoding="utf-8"))
        truth_doc = json.loads(args.truth.read_text(encoding="utf-8"))
        rows = _load_jsonl_files(args.raw)
        full = score_wp50_cohort(
            truth_doc,
            pages_doc,
            rows,
            expected_fitted_sha256=args.expected_fitted_sha256,
            primary_freeze_sha256=args.primary_freeze_sha256,
        )
        safe = build_public_safe_report(full, truth_doc)
        if args.private_out is not None:
            args.private_out.parent.mkdir(parents=True, exist_ok=True)
            args.private_out.write_text(json.dumps(full, indent=2) + "\n", encoding="utf-8")
        if args.safe_out is not None:
            args.safe_out.parent.mkdir(parents=True, exist_ok=True)
            args.safe_out.write_text(json.dumps(safe, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(safe, indent=2))
        return 0 if full["valid_without_schema_errors"] else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
