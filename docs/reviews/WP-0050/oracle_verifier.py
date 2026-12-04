"""Independent raster-grounded oracle and mark verifier for WP-0050.

Owner: eld-rd-reviewer (non-author and held-out custodian).
CPU-only (stdlib + Pillow + NumPy). Never prints secret literals, coordinates,
family names, stratum assignments, or raw transcripts.

Verification layers:
1. Schema & ownership invariants:
   - Exact blind pages.json <-> truth.json bijection and PNG SHA-256 identity.
   - Strict role/owner invariants (`label`/`value` own Reference/Amount;
     `distractor`/`content` must have owner=None; fields.label_id/value_id
     must point to distinct items with matching role, owner, and exact label).
   - Zero duplicate target labels or target-word leakage outside target labels.
   - Strict pairwise non-overlap across all declared item boxes.
2. Independent raster-grounded pixel verification from saved disk PNG bytes:
   - Binary PNG chunk scan verifying zero text metadata chunks (tEXt/zTXt/iTXt)
     and exact RGB mode + (width, height).
   - Intrinsic 4-edge ink tightness and 1-px exterior bleed guard inside each
     declared half-open box [x0, y0, x1, y1), detecting registration shifts
     and clipped glyphs directly from rendered pixels.
   - Real-pixel WCAG 2.1 luminance contrast ratio and 1024-px global-view
     scaled glyph height measurement.
3. Full differential-mask & independent per-item proof verification (optional
   private background PNG + per-item independent render proofs):
   - Proves 100% exhaustive text-ink accounting (`undeclared_ink_pixels == 0`).
   - Proves exact bitwise crop & ink-mask identity per item against isolated
     unclipped renders (`swapped_mark`, `occlusion`, `clipping`, and 1-px
     `registration_shift` all fail closed).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
WP49_REVIEW_DIR = REPO_ROOT / "docs" / "reviews" / "WP-0049"
if str(WP49_REVIEW_DIR) not in sys.path:
    sys.path.insert(0, str(WP49_REVIEW_DIR))

import scorer as wp49_v1_0  # noqa: E402

TARGET_FIELDS: tuple[str, str] = ("Reference", "Amount")
ALLOWED_ROLES: frozenset[str] = frozenset({"label", "value", "distractor", "content"})
ALLOWED_OWNERS: frozenset[str | None] = frozenset({"Reference", "Amount", None})
REFERENCE_VAL_RE = re.compile(r"^[0-9]{4}$")
AMOUNT_VAL_RE = re.compile(r"^\$[0-9]{1,3}(?:,[0-9]{3})*\.[0-9]{2}$")
TARGET_WORD_RE = re.compile(r"\b(?:reference|amount)\b", re.I)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FORBIDDEN_PNG_TEXT_CHUNKS = frozenset({b"tEXt", b"zTXt", b"iTXt"})


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def inspect_png_chunks(raw_bytes: bytes) -> tuple[bool, list[str]]:
    """Parse PNG chunks directly to confirm valid PNG and zero text metadata chunks."""
    if not raw_bytes.startswith(PNG_SIGNATURE):
        return False, ["INVALID_PNG_SIGNATURE"]
    pos = len(PNG_SIGNATURE)
    found_text: list[str] = []
    saw_ihdr = False
    saw_iend = False
    n = len(raw_bytes)
    while pos + 8 <= n:
        length, ctype = struct.unpack(">I4s", raw_bytes[pos : pos + 8])
        pos += 8
        if pos + length + 4 > n:
            return False, ["TRUNCATED_PNG_CHUNK"]
        if ctype == b"IHDR":
            saw_ihdr = True
        elif ctype == b"IEND":
            saw_iend = True
        elif ctype in FORBIDDEN_PNG_TEXT_CHUNKS:
            found_text.append(ctype.decode("ascii", errors="replace"))
        pos += length + 4
        if saw_iend:
            break
    errs: list[str] = []
    if not saw_ihdr or not saw_iend:
        errs.append("MISSING_IHDR_OR_IEND")
    if found_text:
        errs.append(f"FORBIDDEN_PNG_TEXT_CHUNKS:{','.join(sorted(set(found_text)))}")
    return len(errs) == 0, errs


def _srgb_channel_to_linear(c: np.ndarray) -> np.ndarray:
    x = c.astype(np.float64) / 255.0
    return np.where(x <= 0.03928, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def relative_luminance(rgb: np.ndarray) -> np.ndarray:
    """WCAG 2.1 relative luminance for array shaped (..., 3) uint8."""
    r = _srgb_channel_to_linear(rgb[..., 0])
    g = _srgb_channel_to_linear(rgb[..., 1])
    b = _srgb_channel_to_linear(rgb[..., 2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast_ratio(lum1: float, lum2: float) -> float:
    hi = max(lum1, lum2)
    lo = min(lum1, lum2)
    return float((hi + 0.05) / (lo + 0.05))


def _boxes_overlap(a: list[int], b: list[int]) -> bool:
    return (min(a[2], b[2]) > max(a[0], b[0])) and (min(a[3], b[3]) > max(a[1], b[1]))


def _min_box_gap_px(a: list[int], b: list[int]) -> int:
    dx = max(0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0, max(a[1] - b[3], b[1] - a[3]))
    return max(dx, dy) if (dx > 0 or dy > 0) else 0


def _local_ring_background(arr: np.ndarray, box: list[int], pad: int = 2) -> np.ndarray:
    """Estimate local background RGB from the exterior perimeter ring around box."""
    h, w, _ = arr.shape
    x0, y0, x1, y1 = box
    rx0, ry0 = max(0, x0 - pad), max(0, y0 - pad)
    rx1, ry1 = min(w, x1 + pad), min(h, y1 + pad)
    ring_pixels: list[np.ndarray] = []
    if ry0 < y0:
        ring_pixels.append(arr[ry0:y0, rx0:rx1].reshape(-1, 3))
    if y1 < ry1:
        ring_pixels.append(arr[y1:ry1, rx0:rx1].reshape(-1, 3))
    if rx0 < x0:
        ring_pixels.append(arr[y0:y1, rx0:x0].reshape(-1, 3))
    if x1 < rx1:
        ring_pixels.append(arr[y0:y1, x1:rx1].reshape(-1, 3))
    if not ring_pixels:
        return np.array([255, 255, 255], dtype=np.uint8)
    stacked = np.concatenate(ring_pixels, axis=0)
    # Use the bright upper half so adjacent dark borders do not skew paper estimate.
    lums = relative_luminance(stacked)
    cutoff = np.percentile(lums, 50)
    bg_samples = stacked[lums >= cutoff]
    if bg_samples.size == 0:
        bg_samples = stacked
    return np.median(bg_samples, axis=0).astype(np.uint8)


def verify_page_schema(page_id: str, page_truth: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """Verify canonical independent truth schema, ownership, and geometry bounds for one page."""
    errors: list[str] = []
    req_page_keys = {"width", "height", "stratum", "family", "items", "fields"}
    missing_keys = sorted(req_page_keys - set(page_truth.keys()))
    if missing_keys:
        errors.append(f"MISSING_PAGE_KEYS:{','.join(missing_keys)}")
        return errors, {}

    w = page_truth["width"]
    h = page_truth["height"]
    if not isinstance(w, int) or not isinstance(h, int) or w <= 0 or h <= 0:
        errors.append("INVALID_PAGE_DIMENSIONS")
        return errors, {}
    if not isinstance(page_truth["stratum"], str) or not page_truth["stratum"].strip():
        errors.append("INVALID_STRATUM")
    if not isinstance(page_truth["family"], str) or not page_truth["family"].strip():
        errors.append("INVALID_FAMILY")

    items = page_truth["items"]
    if not isinstance(items, list) or len(items) < 4:
        errors.append("INVALID_OR_TOO_FEW_ITEMS")
        return errors, {}

    items_by_id: dict[str, dict[str, Any]] = {}
    role_counts: dict[str, int] = {r: 0 for r in ALLOWED_ROLES}
    owner_role_counts: dict[tuple[str | None, str], int] = {}

    for idx, it in enumerate(items):
        if not isinstance(it, dict):
            errors.append(f"ITEM_NOT_DICT:{idx}")
            continue
        req_it = {"id", "role", "owner", "text", "box"}
        if not req_it.issubset(it.keys()):
            errors.append(f"ITEM_MISSING_KEYS:{idx}")
            continue
        iid = it["id"]
        role = it["role"]
        owner = it["owner"]
        text = it["text"]
        box = it["box"]

        if not isinstance(iid, str) or not iid.strip():
            errors.append(f"INVALID_ITEM_ID:{idx}")
            continue
        if iid in items_by_id:
            errors.append(f"DUPLICATE_ITEM_ID:{iid}")
            continue
        if role not in ALLOWED_ROLES:
            errors.append(f"INVALID_ITEM_ROLE:{iid}")
            continue
        if owner not in ALLOWED_OWNERS:
            errors.append(f"INVALID_ITEM_OWNER:{iid}")
            continue
        # Strict ownership consistency
        if role in ("label", "value") and owner not in TARGET_FIELDS:
            errors.append(f"WRONG_OWNER_TARGET_ROLE_MISSING_OWNER:{iid}")
        if role in ("distractor", "content") and owner is not None:
            errors.append(f"WRONG_OWNER_NON_TARGET_HAS_OWNER:{iid}")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"EMPTY_ITEM_TEXT:{iid}")
        if (
            not isinstance(box, list)
            or len(box) != 4
            or not all(isinstance(v, int) and not isinstance(v, bool) for v in box)
        ):
            errors.append(f"INVALID_ITEM_BOX_FORMAT:{iid}")
            continue
        x0, y0, x1, y1 = box
        if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
            errors.append(f"ITEM_BOX_OUT_OF_BOUNDS:{iid}")

        items_by_id[iid] = it
        role_counts[role] += 1
        owner_role_counts[(owner, role)] = owner_role_counts.get((owner, role), 0) + 1

    fields = page_truth["fields"]
    if not isinstance(fields, dict) or set(fields.keys()) != set(TARGET_FIELDS):
        errors.append("INVALID_FIELDS_KEYS")
        return errors, {}

    target_label_ids: set[str] = set()
    target_value_ids: set[str] = set()
    for fld in TARGET_FIELDS:
        fobj = fields[fld]
        if not isinstance(fobj, dict) or set(fobj.keys()) != {"label_id", "value_id"}:
            errors.append(f"INVALID_FIELD_SPEC:{fld}")
            continue
        lid = fobj["label_id"]
        vid = fobj["value_id"]
        if lid not in items_by_id:
            errors.append(f"MISSING_LABEL_ITEM_ID:{fld}")
            continue
        if vid not in items_by_id:
            errors.append(f"MISSING_VALUE_ITEM_ID:{fld}")
            continue
        if lid == vid:
            errors.append(f"NON_DISTINCT_LABEL_VALUE_ID:{fld}")
        lit = items_by_id[lid]
        vit = items_by_id[vid]
        if lit["role"] != "label" or lit["owner"] != fld:
            errors.append(f"WRONG_OWNER_OR_ROLE_FOR_FIELD_LABEL:{fld}")
        if vit["role"] != "value" or vit["owner"] != fld:
            errors.append(f"WRONG_OWNER_OR_ROLE_FOR_FIELD_VALUE:{fld}")
        if wp49_v1_0.match_exact_target_label(lit["text"]) != fld:
            errors.append(f"LABEL_TEXT_DOES_NOT_MATCH_FIELD:{fld}")
        val_norm = wp49_v1_0.normalize_literal(vit["text"])
        if fld == "Reference" and not REFERENCE_VAL_RE.match(val_norm):
            errors.append("INVALID_REFERENCE_LITERAL_DOMAIN")
        if fld == "Amount" and not AMOUNT_VAL_RE.match(val_norm):
            errors.append("INVALID_AMOUNT_LITERAL_DOMAIN")
        if owner_role_counts.get((fld, "label"), 0) != 1:
            errors.append(f"NON_UNIQUE_OWNER_LABEL_COUNT:{fld}")
        if owner_role_counts.get((fld, "value"), 0) != 1:
            errors.append(f"NON_UNIQUE_OWNER_VALUE_COUNT:{fld}")
        target_label_ids.add(lid)
        target_value_ids.add(vid)

    # Zero duplicate target labels or target-word contamination outside declared target label items
    for iid, it in items_by_id.items():
        if iid in target_label_ids:
            continue
        if wp49_v1_0.match_exact_target_label(it["text"]) is not None:
            errors.append(f"DUPLICATE_TARGET_LABEL_IN_OTHER_ITEM:{iid}")
        if TARGET_WORD_RE.search(it["text"]):
            errors.append(f"TARGET_WORD_CONTAMINATION_IN_OTHER_ITEM:{iid}")

    # Pairwise non-overlap across all declared boxes
    valid_items = [it for it in items_by_id.values() if isinstance(it.get("box"), list) and len(it["box"]) == 4]
    overlap_pairs = 0
    min_gap = 10**9
    for i in range(len(valid_items)):
        bi = valid_items[i]["box"]
        for j in range(i + 1, len(valid_items)):
            bj = valid_items[j]["box"]
            if _boxes_overlap(bi, bj):
                overlap_pairs += 1
                errors.append(f"OVERLAPPING_ITEM_BOXES:{valid_items[i]['id']}+{valid_items[j]['id']}")
            else:
                g = _min_box_gap_px(bi, bj)
                if g < min_gap:
                    min_gap = g

    target_vals = {
        wp49_v1_0.normalize_literal(items_by_id[vid]["text"])
        for vid in target_value_ids
        if vid in items_by_id
    }
    distractor_val_collisions = 0
    for iid, it in items_by_id.items():
        if iid in target_value_ids:
            continue
        if wp49_v1_0.normalize_literal(it["text"]) in target_vals:
            distractor_val_collisions += 1

    meta = {
        "page_id": page_id,
        "width": w,
        "height": h,
        "item_count": len(items_by_id),
        "role_counts": role_counts,
        "overlap_pairs": overlap_pairs,
        "min_pairwise_box_gap_px": min_gap if len(valid_items) >= 2 else None,
        "distractor_target_value_collisions": distractor_val_collisions,
    }
    return errors, meta


def verify_page_raster(
    png_path: Path,
    page_truth: dict[str, Any],
    *,
    expected_png_sha256: str | None = None,
    bg_png_path: Path | None = None,
    item_proofs: dict[str, dict[str, Any]] | None = None,
    intrinsic_ink_diff_threshold: int = 24,
    intrinsic_edge_slack_px: int = 1,
    min_target_wcag: float = 7.0,
    min_all_wcag: float = 4.5,
    min_target_h_at_1024: float = 10.0,
) -> dict[str, Any]:
    """Verify rendered PNG bytes, pixel ink grounding, contrast, and optional differential masks.

    Returns ONLY safe structural diagnostics (zero literal text, zero coordinates, zero seeds).
    """
    errors: list[str] = []
    if not png_path.exists():
        return {"passed": False, "errors": ["MISSING_PNG_FILE"]}

    raw_bytes = png_path.read_bytes()
    actual_sha = sha256_bytes(raw_bytes)
    if expected_png_sha256 is not None and actual_sha != expected_png_sha256:
        errors.append("PNG_SHA256_MISMATCH")

    chunks_ok, chunk_errs = inspect_png_chunks(raw_bytes)
    if not chunks_ok:
        errors.extend(chunk_errs)

    with Image.open(png_path) as im:
        im.load()
        mode = im.mode
        size = im.size
        if mode != "RGB":
            errors.append(f"NON_RGB_PNG_MODE:{mode}")
        arr = np.asarray(im.convert("RGB"), dtype=np.uint8)

    w, h = int(page_truth["width"]), int(page_truth["height"])
    if size != (w, h):
        errors.append(f"PNG_SIZE_MISMATCH:{size[0]}x{size[1]}!={w}x{h}")
        return {"passed": False, "png_sha256": actual_sha, "png_bytes": len(raw_bytes), "errors": errors}

    bg_arr: np.ndarray | None = None
    if bg_png_path is not None:
        if not bg_png_path.exists():
            errors.append("MISSING_BG_PNG_FILE")
        else:
            with Image.open(bg_png_path) as bim:
                bim.load()
                if bim.size != (w, h):
                    errors.append("BG_PNG_SIZE_MISMATCH")
                else:
                    bg_arr = np.asarray(bim.convert("RGB"), dtype=np.uint8)

    items = page_truth["items"]
    fields = page_truth["fields"]
    target_ids = {
        fields[fld][k]
        for fld in TARGET_FIELDS
        if fld in fields and isinstance(fields[fld], dict)
        for k in ("label_id", "value_id")
        if k in fields[fld]
    }

    min_wcag_target = float("inf")
    min_wcag_all = float("inf")
    min_h1024_target = float("inf")
    min_h1024_all = float("inf")
    total_declared_ink = 0
    covered_union = np.zeros((h, w), dtype=bool)
    proof_items_verified = 0

    scale_1024 = 1024.0 / float(max(w, h))

    for it in items:
        iid = it["id"]
        x0, y0, x1, y1 = it["box"]
        if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
            errors.append(f"RASTER_BOX_OOB:{iid}")
            continue

        covered_union[y0:y1, x0:x1] = True
        crop = arr[y0:y1, x0:x1]
        bw, bh = x1 - x0, y1 - y0
        h1024 = bh * scale_1024
        if h1024 < min_h1024_all:
            min_h1024_all = h1024
        if iid in target_ids and h1024 < min_h1024_target:
            min_h1024_target = h1024
            if h1024 < min_target_h_at_1024:
                errors.append(f"TARGET_HEIGHT_TOO_SMALL_AT_1024:{iid}")

        if bg_arr is not None:
            bg_crop = bg_arr[y0:y1, x0:x1]
            diff = np.max(np.abs(crop.astype(np.int16) - bg_crop.astype(np.int16)), axis=2)
            ink_mask = diff > 0
            local_bg_rgb = np.median(bg_crop.reshape(-1, 3), axis=0).astype(np.uint8)
            edge_slack = 0
        else:
            local_bg_rgb = _local_ring_background(arr, [x0, y0, x1, y1], pad=2)
            diff = np.max(
                np.abs(crop.astype(np.int16) - local_bg_rgb.reshape(1, 1, 3).astype(np.int16)),
                axis=2,
            )
            ink_mask = diff > intrinsic_ink_diff_threshold
            edge_slack = intrinsic_edge_slack_px

        ink_count = int(np.sum(ink_mask))
        total_declared_ink += ink_count
        if ink_count == 0:
            errors.append(f"EMPTY_INK_IN_DECLARED_BOX:{iid}")
            continue

        ys, xs = np.nonzero(ink_mask)
        ix0, ix1 = int(xs.min()), int(xs.max()) + 1
        iy0, iy1 = int(ys.min()), int(ys.max()) + 1
        if (
            ix0 > edge_slack
            or iy0 > edge_slack
            or (bw - ix1) > edge_slack
            or (bh - iy1) > edge_slack
        ):
            errors.append(f"REGISTRATION_SHIFT_OR_UNTIGHT_BOX:{iid}")

        # 1-px exterior bleed check (detects clipped glyph ink spilling outside declared box)
        if bg_arr is not None:
            bleed = 0
            if y0 > 0:
                bleed += int(np.sum(np.any(arr[y0 - 1, x0:x1] != bg_arr[y0 - 1, x0:x1], axis=1)))
            if y1 < h:
                bleed += int(np.sum(np.any(arr[y1, x0:x1] != bg_arr[y1, x0:x1], axis=1)))
            if x0 > 0:
                bleed += int(np.sum(np.any(arr[y0:y1, x0 - 1] != bg_arr[y0:y1, x0 - 1], axis=1)))
            if x1 < w:
                bleed += int(np.sum(np.any(arr[y0:y1, x1] != bg_arr[y0:y1, x1], axis=1)))
            if bleed > 0:
                errors.append(f"CLIPPED_INK_BLEED_OUTSIDE_BOX:{iid}")
        else:
            # Intrinsic bleed check: pixels touching a box interior edge shouldn't continue as
            # identical dark ink 1 px immediately outside into the local paper background.
            bleed_hits = 0
            if y0 > 0 and np.any(ink_mask[0, :]):
                top_cols = np.nonzero(ink_mask[0, :])[0]
                ext = arr[y0 - 1, x0 + top_cols]
                ext_diff = np.max(np.abs(ext.astype(np.int16) - local_bg_rgb.astype(np.int16)), axis=1)
                bleed_hits += int(np.sum(ext_diff > intrinsic_ink_diff_threshold))
            if y1 < h and np.any(ink_mask[-1, :]):
                bot_cols = np.nonzero(ink_mask[-1, :])[0]
                ext = arr[y1, x0 + bot_cols]
                ext_diff = np.max(np.abs(ext.astype(np.int16) - local_bg_rgb.astype(np.int16)), axis=1)
                bleed_hits += int(np.sum(ext_diff > intrinsic_ink_diff_threshold))
            if x0 > 0 and np.any(ink_mask[:, 0]):
                left_rows = np.nonzero(ink_mask[:, 0])[0]
                ext = arr[y0 + left_rows, x0 - 1]
                ext_diff = np.max(np.abs(ext.astype(np.int16) - local_bg_rgb.astype(np.int16)), axis=1)
                bleed_hits += int(np.sum(ext_diff > intrinsic_ink_diff_threshold))
            if x1 < w and np.any(ink_mask[:, -1]):
                right_rows = np.nonzero(ink_mask[:, -1])[0]
                ext = arr[y0 + right_rows, x1]
                ext_diff = np.max(np.abs(ext.astype(np.int16) - local_bg_rgb.astype(np.int16)), axis=1)
                bleed_hits += int(np.sum(ext_diff > intrinsic_ink_diff_threshold))
            if bleed_hits > 0:
                errors.append(f"INTRINSIC_CLIPPED_INK_BLEED:{iid}")

        # Real-pixel WCAG contrast ratio
        ink_rgb = crop[ink_mask]
        ink_lums = relative_luminance(ink_rgb)
        fg_lum = float(np.percentile(ink_lums, 5))
        bg_lum = float(relative_luminance(local_bg_rgb.reshape(1, 3))[0])
        contrast = wcag_contrast_ratio(fg_lum, bg_lum)
        if contrast < min_wcag_all:
            min_wcag_all = contrast
        if contrast < min_all_wcag:
            errors.append(f"LOW_WCAG_CONTRAST_ALL:{iid}")
        if iid in target_ids:
            if contrast < min_wcag_target:
                min_wcag_target = contrast
            if contrast < min_target_wcag:
                errors.append(f"LOW_WCAG_CONTRAST_TARGET:{iid}")

        # Independent isolated-render proof verification (detects swapped marks & occlusion!)
        if item_proofs is not None:
            proof = item_proofs.get(iid)
            if proof is None:
                errors.append(f"MISSING_ITEM_PROOF:{iid}")
            else:
                proof_items_verified += 1
                if bw != proof["unclipped_w"] or bh != proof["unclipped_h"]:
                    errors.append(f"SWAPPED_OR_CLIPPED_DIM_MISMATCH:{iid}")
                if ink_count != proof["unclipped_ink_count"]:
                    errors.append(f"SWAPPED_OR_CLIPPED_INK_COUNT_MISMATCH:{iid}")
                actual_crop_sha = sha256_bytes(crop.tobytes())
                actual_mask_sha = sha256_bytes(ink_mask.astype(np.uint8).tobytes())
                if actual_crop_sha != proof["crop_rgb_sha256"]:
                    errors.append(f"SWAPPED_MARK_CROP_HASH_MISMATCH:{iid}")
                if actual_mask_sha != proof["ink_mask_sha256"]:
                    errors.append(f"SWAPPED_MARK_MASK_HASH_MISMATCH:{iid}")

    undeclared_ink_pixels: int | None = None
    if bg_arr is not None:
        diff_all = np.any(arr != bg_arr, axis=2)
        undeclared_ink_pixels = int(np.sum(diff_all & (~covered_union)))
        if undeclared_ink_pixels != 0:
            errors.append(f"UNDECLARED_INK_PIXELS:{undeclared_ink_pixels}")
        if int(np.sum(diff_all)) != total_declared_ink:
            errors.append("INK_PARTITION_SUM_MISMATCH")

    if item_proofs is not None and proof_items_verified != len(items):
        errors.append("ITEM_PROOF_COUNT_MISMATCH")

    return {
        "passed": len(errors) == 0,
        "png_sha256": actual_sha,
        "png_bytes": len(raw_bytes),
        "rgb_no_text_chunks": chunks_ok and mode == "RGB",
        "size": [w, h],
        "items_checked": len(items),
        "proof_items_verified": proof_items_verified,
        "total_declared_ink_pixels": total_declared_ink,
        "undeclared_ink_pixels": undeclared_ink_pixels,
        "min_wcag_contrast_target": round(min_wcag_target, 3) if min_wcag_target < float("inf") else None,
        "min_wcag_contrast_all": round(min_wcag_all, 3) if min_wcag_all < float("inf") else None,
        "min_target_height_at_1024_px": round(min_h1024_target, 3) if min_h1024_target < float("inf") else None,
        "min_all_height_at_1024_px": round(min_h1024_all, 3) if min_h1024_all < float("inf") else None,
        "errors": errors,
    }


def verify_cohort(
    input_dir: Path,
    truth_path: Path,
    *,
    bg_dir: Path | None = None,
    proofs_path: Path | None = None,
    expected_pages: int | None = 6,
    expected_strata_counts: dict[str, int] | None = None,
    require_zero_distractor_value_collisions: bool = True,
) -> dict[str, Any]:
    """Verify full sealed cohort integrity without ever returning literal text, coords, or seeds."""
    errors: list[str] = []
    pages_json_path = input_dir / "pages.json"
    if not pages_json_path.exists():
        return {"passed": False, "errors": ["MISSING_PAGES_JSON"]}
    if not truth_path.exists():
        return {"passed": False, "errors": ["MISSING_TRUTH_JSON"]}

    pages_doc = json.loads(pages_json_path.read_text(encoding="utf-8"))
    truth_doc = json.loads(truth_path.read_text(encoding="utf-8"))
    proofs_doc = json.loads(proofs_path.read_text(encoding="utf-8")) if proofs_path and proofs_path.exists() else None

    if not isinstance(pages_doc, dict) or not isinstance(pages_doc.get("pages"), list):
        return {"passed": False, "errors": ["INVALID_PAGES_JSON_STRUCTURE"]}
    if not isinstance(truth_doc, dict) or not isinstance(truth_doc.get("pages"), dict):
        return {"passed": False, "errors": ["INVALID_TRUTH_JSON_STRUCTURE"]}

    # Blind input directory isolation: only pages.json and the declared PNGs may reside in input_dir
    declared_files = {"pages.json"}
    input_entries = pages_doc["pages"]
    seen_ids: list[str] = []
    for entry in input_entries:
        if not isinstance(entry, dict) or not {"id", "image", "sha256"}.issubset(entry.keys()):
            errors.append("INVALID_PAGES_JSON_ENTRY")
            continue
        extra_keys = set(entry.keys()) - {"id", "image", "sha256"}
        if extra_keys:
            errors.append(f"UNEXPECTED_BLIND_METADATA_KEYS:{','.join(sorted(extra_keys))}")
        img_name = entry["image"]
        if Path(img_name).name != img_name or not img_name.lower().endswith(".png"):
            errors.append(f"INVALID_IMAGE_BASENAME:{entry['id']}")
        seen_ids.append(entry["id"])
        declared_files.add(img_name)

    actual_files = {p.name for p in input_dir.iterdir()}
    if actual_files != declared_files:
        errors.append("BLIND_INPUT_DIR_EXTRA_OR_MISSING_FILES")

    if len(seen_ids) != len(set(seen_ids)):
        errors.append("DUPLICATE_PAGE_IDS_IN_PAGES_JSON")
    if set(seen_ids) != set(truth_doc["pages"].keys()):
        errors.append("PAGE_ID_MISMATCH_BETWEEN_PAGES_JSON_AND_TRUTH")
    if expected_pages is not None and len(seen_ids) != expected_pages:
        errors.append(f"UNEXPECTED_PAGE_COUNT:{len(seen_ids)}!={expected_pages}")

    families_seen: set[str] = set()
    strata_counts: dict[str, int] = {}
    per_page_safe: list[dict[str, Any]] = []
    item_counts_all: list[int] = []
    total_role_counts: dict[str, int] = {r: 0 for r in ALLOWED_ROLES}
    total_overlap_pairs = 0
    total_undeclared_ink: int | None = 0
    total_proof_verified = 0
    min_gap_all: int | None = None
    min_wcag_target_all: float | None = None
    min_wcag_any_all: float | None = None
    min_h1024_target_all: float | None = None
    has_leading_zero_ref = False
    has_comma_amount = False
    cent_patterns: set[str] = set()

    for entry in input_entries:
        pid = entry["id"]
        if pid not in truth_doc["pages"]:
            continue
        pt = truth_doc["pages"][pid]
        s_errs, s_meta = verify_page_schema(pid, pt)
        if require_zero_distractor_value_collisions and s_meta.get("distractor_target_value_collisions", 0) > 0:
            s_errs.append("DISTRACTOR_TARGET_VALUE_COLLISION")

        fam = pt.get("family")
        strat = pt.get("stratum")
        if isinstance(fam, str):
            if fam in families_seen:
                s_errs.append("DUPLICATE_FAMILY_NAME_ACROSS_PAGES")
            families_seen.add(fam)
        if isinstance(strat, str):
            strata_counts[strat] = strata_counts.get(strat, 0) + 1

        # Aggregate domain diversity flags (never revealing values)
        items_by_id = {it["id"]: it for it in pt.get("items", []) if isinstance(it, dict) and "id" in it}
        ref_id = (pt.get("fields") or {}).get("Reference", {}).get("value_id")
        amt_id = (pt.get("fields") or {}).get("Amount", {}).get("value_id")
        if ref_id in items_by_id and str(items_by_id[ref_id]["text"]).strip().startswith("0"):
            has_leading_zero_ref = True
        if amt_id in items_by_id:
            amt_txt = str(items_by_id[amt_id]["text"]).strip()
            if "," in amt_txt:
                has_comma_amount = True
            if "." in amt_txt:
                c = amt_txt.rsplit(".", 1)[1]
                if c == "00":
                    cent_patterns.add("00")
                elif c.startswith("0"):
                    cent_patterns.add("0x")
                elif c.endswith("0"):
                    cent_patterns.add("x0")
                else:
                    cent_patterns.add("xy")

        bg_path = (bg_dir / f"{pid}_bg.png") if bg_dir is not None else None
        p_proofs = (proofs_doc.get("pages", {}).get(pid)) if proofs_doc is not None else None
        r_res = verify_page_raster(
            input_dir / entry["image"],
            pt,
            expected_png_sha256=entry["sha256"],
            bg_png_path=bg_path,
            item_proofs=p_proofs,
        )
        page_errs = s_errs + r_res.get("errors", [])
        if page_errs:
            errors.extend(f"{pid}:{e}" for e in page_errs)

        ic = int(s_meta.get("item_count") or 0)
        item_counts_all.append(ic)
        for rk, rv in (s_meta.get("role_counts") or {}).items():
            total_role_counts[rk] = total_role_counts.get(rk, 0) + int(rv)
        total_overlap_pairs += int(s_meta.get("overlap_pairs") or 0)
        mg = s_meta.get("min_pairwise_box_gap_px")
        if mg is not None:
            min_gap_all = mg if min_gap_all is None else min(min_gap_all, mg)
        ui = r_res.get("undeclared_ink_pixels")
        if ui is None:
            total_undeclared_ink = None
        elif total_undeclared_ink is not None:
            total_undeclared_ink += int(ui)
        total_proof_verified += int(r_res.get("proof_items_verified") or 0)
        wt = r_res.get("min_wcag_contrast_target")
        if wt is not None:
            min_wcag_target_all = wt if min_wcag_target_all is None else min(min_wcag_target_all, wt)
        wa = r_res.get("min_wcag_contrast_all")
        if wa is not None:
            min_wcag_any_all = wa if min_wcag_any_all is None else min(min_wcag_any_all, wa)
        ht = r_res.get("min_target_height_at_1024_px")
        if ht is not None:
            min_h1024_target_all = ht if min_h1024_target_all is None else min(min_h1024_target_all, ht)

        # Strictly opaque per-page record (zero item counts / dimensions / strata per page_id)
        per_page_safe.append(
            {
                "id": pid,
                "image": entry["image"],
                "image_sha256": r_res.get("png_sha256"),
                "image_bytes": r_res.get("png_bytes"),
                "passed": len(page_errs) == 0,
                "error_count": len(page_errs),
            }
        )

    if expected_strata_counts is not None and strata_counts != expected_strata_counts:
        errors.append("STRATA_ALLOCATION_MISMATCH")

    total_items = sum(item_counts_all)
    return {
        "schema": "wp50-oracle-verification/1",
        "passed": len(errors) == 0,
        "pages_count": len(per_page_safe),
        "unique_families_count": len(families_seen),
        "strata_counts": dict(sorted(strata_counts.items())),
        "total_items_across_cohort": total_items,
        "min_items_per_page": min(item_counts_all) if item_counts_all else None,
        "max_items_per_page": max(item_counts_all) if item_counts_all else None,
        "cohort_role_counts": total_role_counts,
        "total_target_fields": len(per_page_safe) * len(TARGET_FIELDS),
        "total_overlap_pairs": total_overlap_pairs,
        "min_pairwise_box_gap_px": min_gap_all,
        "total_undeclared_ink_pixels": total_undeclared_ink,
        "total_proof_items_verified": total_proof_verified,
        "all_proof_items_verified": (total_proof_verified == total_items) if proofs_doc is not None else False,
        "all_rgb_no_text_chunks": all(p["passed"] for p in per_page_safe) and len(errors) == 0,
        "leading_zero_references_present": has_leading_zero_ref,
        "comma_formatted_amounts_present": has_comma_amount,
        "cent_pattern_classes_present": sorted(cent_patterns),
        "min_wcag_contrast_target": min_wcag_target_all,
        "min_wcag_contrast_all": min_wcag_any_all,
        "min_target_height_at_1024_px": min_h1024_target_all,
        "pages_json_sha256": sha256_file(pages_json_path),
        "truth_json_sha256": sha256_file(truth_path),
        "pages": per_page_safe,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0050 independent raster-grounded oracle verifier (safe stdout only)")
    ap.add_argument("--input-dir", required=True, type=Path)
    ap.add_argument("--truth", required=True, type=Path)
    ap.add_argument("--bg-dir", type=Path, default=None)
    ap.add_argument("--proofs", type=Path, default=None)
    ap.add_argument("--expected-pages", type=int, default=6)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    expected_strata = (
        {
            "long_termination_stress": 2,
            "spatial_ownership_distractors": 2,
            "readable_recognition_controls": 2,
        }
        if args.expected_pages == 6
        else None
    )
    res = verify_cohort(
        args.input_dir,
        args.truth,
        bg_dir=args.bg_dir,
        proofs_path=args.proofs,
        expected_pages=args.expected_pages,
        expected_strata_counts=expected_strata,
    )
    out_txt = json.dumps(res, indent=2, sort_keys=True)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_txt + "\n", encoding="utf-8")
    print(out_txt)
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
