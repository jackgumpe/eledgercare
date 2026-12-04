"""WP-0050 independent offline primary scoring, dual-route reconciliation, and recheck selection.

Role: eld-rd-reviewer (Gemini 4 Neon, extra-high effort requested; non-author custodian).
Mode: Strictly offline CPU (`CUDA_VISIBLE_DEVICES=-1`; zero GPU/torch/model execution).
Security & redaction:
  - Performs programmatic file-to-file scoring against private sealed truth and
    private `primary.jsonl`.
  - Writes private detailed outputs strictly under `%USERPROFILE%/eLedgerCare-Speed/WP-0050/review/primary-scoring/`.
  - Audits every public artifact with frozen `wp50_scorer.audit_no_secret_leaks`
    plus strict value/numeric/family/seed/raw-text checks before writing to Git
    or stdout. Zero source literals, raw OCR strings, coordinates, family names,
    or secret descriptions are ever emitted.
  - Preserves frozen `wp50_scorer.py` (`5e927278...`) and author `located.py`
    (`6ad9c0d1...`) unmodified; records unmodified `wp50_scorer.py` CLI output
    verbatim alongside the narrow 1-line phase-first role-dispatch reconciliation.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PRIVATE_WP50 = Path.home() / "eLedgerCare-Speed" / "WP-0050"
SEALED_DIR = PRIVATE_WP50 / "sealed"
REVIEW_INPUTS = PRIVATE_WP50 / "review" / "inputs"
PRIMARY_LOCKED = REVIEW_INPUTS / "primary-locked"
PUBLIC_EVIDENCE = REVIEW_INPUTS / "public-primary-evidence"
AUTHOR_RESPONSE = REVIEW_INPUTS / "author-response"
NATIVE_TREE = Path(r"C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w050-native")
PRIVATE_OUT_DIR = PRIVATE_WP50 / "review" / "primary-scoring"
Q0_PYTHON = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "venv" / "Scripts" / "python.exe"

# Pinned immutable commits & hashes
BASE_COMMIT = "597c007f9d54a3dbd41a45d6426b8838542a39fa"
RESERVATION = "ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0"
REVIEW_FREEZE_COMMIT = "5e9272788d20163b94c542e9ededb5c71be5ade3"
READINESS_COMMIT = "bde7c08164252c6d6c1fe2650993b84846711d95"
AUTHOR_CANDIDATE_COMMIT = "6ad9c0d1eba8a40d7b0951054eb52c4eba640068"
AUTHOR_RESPONSE_COMMIT = "94be6b90c0a139ede870922a3f8229e00cbcb1ac"
COORD_PRIMARY_FREEZE_COMMIT = "cc1395bebf0fe049e74a407676206d24d2b86503"

EXPECTED_WP49_TREE = "03fbf11e38ef471aac60760420768cee4a45ba40"
EXPECTED_WP50_TREE = "64f03f4f219524352b3779336a6fc75a9350bbe4"
EXPECTED_PRIMARY_JSONL_SHA = "2c254c454a75b88460bac8294ad9adbfd51e17b57d91c42b28606ec397dbff3c"
EXPECTED_PRIMARY_JSONL_BYTES = 1450822
EXPECTED_FITTED_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"
EXPECTED_WP50_SCORER_SHA = "bfac60fdd0b5887bcda08a8aa9a867c22fdbca03ef176c3b9a7738e1a6cdfcac"
EXPECTED_ORACLE_VERIFIER_SHA = "a7419c2af3becf2cd0bd08a44cefe0ba4a639dfc624d83a9982339b8958d5b87"
EXPECTED_AUTHOR_LOCATED_SHA = "52d10df8de64b5afee98573aef4fd5aa086ea17d999ee0dc108df356d6a2addb"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import oracle_verifier  # noqa: E402
import wp50_scorer as rev_scorer  # noqa: E402


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_out(args: list[str], cwd: Path = REPO_ROOT) -> bytes:
    return subprocess.check_output(["git", "-C", str(cwd), *args], stderr=subprocess.DEVNULL)


def load_module_from(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_commit_and_file_integrity() -> dict[str, Any]:
    """Verify every frozen source commit, delivered manifest, private sealed proof, and 6+48 primary stream."""
    pub_commit = json.loads((HERE / "sealed-commitments.json").read_text(encoding="utf-8"))
    coord_mark = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/mark-verification.json").read_text(encoding="utf-8"))
    coord_freezes = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/first-freezes.json").read_text(encoding="utf-8"))
    coord_raster = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/raster-reconciliation.json").read_text(encoding="utf-8"))
    pf_locked = json.loads((PRIMARY_LOCKED / "primary-freeze.json").read_text(encoding="utf-8"))
    pf_pub = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/primary-freeze.json").read_text(encoding="utf-8"))

    # 1. Source commits & trees
    scorer_blob_sha = sha256_bytes(git_out(["show", f"{REVIEW_FREEZE_COMMIT}:docs/reviews/WP-0050/wp50_scorer.py"]))
    oracle_blob_sha = sha256_bytes(git_out(["show", f"{REVIEW_FREEZE_COMMIT}:docs/reviews/WP-0050/oracle_verifier.py"]))
    scorer_disk_sha = sha256_file(HERE / "wp50_scorer.py")
    oracle_disk_sha = sha256_file(HERE / "oracle_verifier.py")

    native_head = git_out(["rev-parse", "HEAD"], cwd=NATIVE_TREE).decode().strip()
    native_clean = git_out(["status", "--porcelain"], cwd=NATIVE_TREE).decode().strip() == ""
    native_wp50_tree = git_out(["rev-parse", "HEAD:docs/research/WP-0050"], cwd=NATIVE_TREE).decode().strip()
    native_wp49_tree = git_out(["rev-parse", "HEAD:docs/research/WP-0049"], cwd=NATIVE_TREE).decode().strip()
    located_disk_sha = sha256_file(NATIVE_TREE / "docs/research/WP-0050/located.py")

    # Verify author-response delivery against Git commit 94be6b90... and verify code files identical to 6ad9c0d1...
    ar_manifest = json.loads((AUTHOR_RESPONSE / "manifest.json").read_text(encoding="utf-8"))
    ar_mismatches = []
    ar_code_identical_to_candidate = True
    for rel, info in ar_manifest["files"].items():
        disk_b = (AUTHOR_RESPONSE / rel).read_bytes()
        git_b = git_out(["show", f"{AUTHOR_RESPONSE_COMMIT}:{rel}"])
        if sha256_bytes(disk_b) != info["sha256"] or disk_b != git_b:
            ar_mismatches.append(rel)
        if not rel.endswith("readiness-response.md"):
            cand_b = git_out(["show", f"{AUTHOR_CANDIDATE_COMMIT}:{rel}"])
            if git_b != cand_b:
                ar_code_identical_to_candidate = False

    # Verify public-primary-evidence delivery against Git commit cc1395be...
    pe_manifest = json.loads((PUBLIC_EVIDENCE / "manifest.json").read_text(encoding="utf-8"))
    pe_mismatches = []
    for rel, info in pe_manifest["files"].items():
        disk_b = (PUBLIC_EVIDENCE / rel).read_bytes()
        git_b = git_out(["show", f"{COORD_PRIMARY_FREEZE_COMMIT}:{rel}"])
        if sha256_bytes(disk_b) != info["sha256"] or disk_b != git_b:
            pe_mismatches.append(rel)

    # 2. Private sealed cohort rehash & full oracle proof check
    res_full = oracle_verifier.verify_cohort(
        SEALED_DIR / "input",
        SEALED_DIR / "truth.json",
        bg_dir=SEALED_DIR / "bg",
        proofs_path=SEALED_DIR / "item-proofs.json",
        expected_pages=6,
        expected_strata_counts={
            "long_termination_stress": 2,
            "spatial_ownership_distractors": 2,
            "readable_recognition_controls": 2,
        },
    )
    pages_doc = json.loads((SEALED_DIR / "input/pages.json").read_text(encoding="utf-8"))
    page_order = [p["id"] for p in pages_doc["pages"]]

    freeze_payload = {
        "pages_json_sha256": res_full["pages_json_sha256"],
        "truth_json_sha256": res_full["truth_json_sha256"],
        "item_proofs_sha256": sha256_file(SEALED_DIR / "item-proofs.json"),
        "private_manifest_sha256": sha256_file(SEALED_DIR / "private-manifest.json"),
        "private_seed_sha256": sha256_file(SEALED_DIR / "private-seed.json"),
        "private_generator_sha256": sha256_file(SEALED_DIR / "generate_cohort.py"),
        "pages": [
            {"id": p["id"], "image": p["image"], "image_sha256": p["image_sha256"], "image_bytes": p["image_bytes"]}
            for p in res_full["pages"]
        ],
    }
    live_freeze_sha = sha256_bytes(json.dumps(freeze_payload, sort_keys=True, separators=(",", ":")).encode("utf-8"))

    # Background PNG SHA commitment check against coordinator raster-reconciliation.json
    bg_shas = [sha256_file(SEALED_DIR / "bg" / f"{pid}_bg.png") for pid in page_order]
    bg_cand_hashes = {
        "newline_joined_hex": sha256_bytes(("\n".join(bg_shas) + "\n").encode("utf-8")),
        "newline_no_trail": sha256_bytes("\n".join(bg_shas).encode("utf-8")),
        "concat_hex": sha256_bytes("".join(bg_shas).encode("utf-8")),
        "json_list_compact": sha256_bytes(json.dumps(bg_shas, separators=(",", ":")).encode("utf-8")),
        "json_dict_compact": sha256_bytes(json.dumps(dict(zip(page_order, bg_shas)), sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "json_pairs_compact": sha256_bytes(json.dumps([[p, s] for p, s in zip(page_order, bg_shas)], separators=(",", ":")).encode("utf-8")),
    }
    coord_bg_commit = coord_raster["ordered_background_sha256_commitment"]
    bg_commit_matched_format = next((k for k, v in bg_cand_hashes.items() if v == coord_bg_commit), None)

    # 3. Primary locked stream & 6+48 layout check
    prim_path = PRIMARY_LOCKED / "primary.jsonl"
    prim_bytes = prim_path.read_bytes()
    prim_sha = sha256_bytes(prim_bytes)
    lines = [ln for ln in prim_bytes.splitlines() if ln.strip()]
    parsed_rows = [json.loads(ln.decode("utf-8")) for ln in lines]

    # Verify exact concatenation matches the 6 per-segment raw_sha256s in primary-freeze.json
    raw_lines_exact = prim_bytes.splitlines(keepends=True)
    seg_hashes_match = False
    if len(raw_lines_exact) == 54:
        seg_hashes = [sha256_bytes(b"".join(raw_lines_exact[i * 9 : (i + 1) * 9])) for i in range(6)]
        seg_hashes_match = seg_hashes == [o["raw_sha256"] for o in pf_locked["order"]]

    warm_rows = [r for r in parsed_rows if r.get("label") == "warmup" or r.get("warm") is False]
    prim_rows = [r for r in parsed_rows if r.get("label") == "P" and r.get("phase") == "wp50-primary"]
    other_rows = [r for r in parsed_rows if r not in warm_rows and r not in prim_rows]

    prim_keys = [(r["page_id"], r["checkpoint"], r["arm"]) for r in prim_rows]
    expected_keys = [(pid, ck, arm) for pid in page_order for ck in ("theta0-stock", "fitted") for arm in ("stock", "observe", "duplicate", "repeat")]
    row_integrity_errors: list[str] = []
    for idx, r in enumerate(parsed_rows, start=1):
        row_integrity_errors.extend(rev_scorer.validate_raw_record_integrity(r, idx))

    return {
        "sources_verified": {
            "reviewer_wp50_scorer_matches_freeze_blob": scorer_blob_sha == EXPECTED_WP50_SCORER_SHA and scorer_disk_sha == EXPECTED_WP50_SCORER_SHA,
            "reviewer_oracle_verifier_matches_freeze_blob": oracle_blob_sha == EXPECTED_ORACLE_VERIFIER_SHA and oracle_disk_sha == EXPECTED_ORACLE_VERIFIER_SHA,
            "native_tree_head_exact": native_head == AUTHOR_CANDIDATE_COMMIT,
            "native_tree_clean": native_clean,
            "native_wp50_tree_exact": native_wp50_tree == EXPECTED_WP50_TREE,
            "native_wp49_tree_exact": native_wp49_tree == EXPECTED_WP49_TREE,
            "author_located_disk_sha_exact": located_disk_sha == EXPECTED_AUTHOR_LOCATED_SHA,
            "author_response_files_count": len(ar_manifest["files"]),
            "author_response_matches_git_94be6b90": len(ar_mismatches) == 0,
            "author_response_code_unchanged_from_6ad9c0d1": ar_code_identical_to_candidate,
            "public_evidence_files_count": len(pe_manifest["files"]),
            "public_evidence_matches_git_cc1395be": len(pe_mismatches) == 0,
            "primary_freeze_locked_equals_public": pf_locked == pf_pub,
        },
        "sealed_cohort_rehash": {
            "oracle_full_passed": res_full["passed"],
            "image_verified_regions": res_full["total_proof_items_verified"],
            "overlap_pairs": res_full["total_overlap_pairs"],
            "undeclared_ink_pixels": res_full["total_undeclared_ink_pixels"],
            "live_freeze_sha_matches_committed": live_freeze_sha == pub_commit["opaque_freeze_sha256"],
            "live_freeze_sha256": live_freeze_sha,
            "pages_json_sha256": res_full["pages_json_sha256"],
            "pages_json_matches_first_freezes": res_full["pages_json_sha256"] == coord_freezes["cohort_artifacts"]["input/pages.json"],
            "truth_json_sha256": res_full["truth_json_sha256"],
            "truth_json_matches_first_freezes": res_full["truth_json_sha256"] == coord_freezes["cohort_artifacts"]["truth.json"],
            "item_proofs_sha256": freeze_payload["item_proofs_sha256"],
            "item_proofs_matches_first_freezes": freeze_payload["item_proofs_sha256"] == coord_freezes["cohort_artifacts"]["item-proofs.json"],
            "private_generator_sha256": freeze_payload["private_generator_sha256"],
            "private_generator_matches_raster_reconciliation": freeze_payload["private_generator_sha256"] == coord_raster["private_generator_sha256"],
            "mark_verification_whole_result_sha_matches": rev_scorer.canon_hash(res_full) == coord_mark["whole_result_sha256"],
            "bg_png_count": len(bg_shas),
            "bg_png_sha256_ordered": bg_shas,
            "coord_bg_commitment_matched_format": bg_commit_matched_format,
        },
        "primary_stream_verified": {
            "primary_jsonl_bytes": len(prim_bytes),
            "primary_jsonl_bytes_exact": len(prim_bytes) == EXPECTED_PRIMARY_JSONL_BYTES,
            "primary_jsonl_sha256": prim_sha,
            "primary_jsonl_sha256_exact": prim_sha == EXPECTED_PRIMARY_JSONL_SHA,
            "primary_freeze_json_sha256": sha256_file(PRIMARY_LOCKED / "primary-freeze.json"),
            "total_lines": len(parsed_rows),
            "excluded_warmups": len(warm_rows),
            "primary_measured_rows": len(prim_rows),
            "other_rows": len(other_rows),
            "exact_6_plus_48_layout": len(warm_rows) == 6 and len(prim_rows) == 48 and len(other_rows) == 0,
            "all_48_unique_page_ckpt_arm_present": set(prim_keys) == set(expected_keys) and len(prim_keys) == 48,
            "per_segment_9_row_sha256_all_exact": seg_hashes_match,
            "row_integrity_errors_count": len(row_integrity_errors),
            "unique_phases": sorted({str(r.get("phase")) for r in parsed_rows}),
            "unique_labels": sorted({str(r.get("label")) for r in parsed_rows}),
            "zero_train_records": all(
                r.get("phase") not in rev_scorer.FORBIDDEN_TRAIN_PHASES and r.get("label") not in rev_scorer.FORBIDDEN_TRAIN_LABELS
                for r in parsed_rows
            ),
        },
    }


def run_unmodified_frozen_reviewer_cli() -> dict[str, Any]:
    """Execute unmodified frozen wp50_scorer.py CLI on primary.jsonl to preserve its exact first result."""
    PRIVATE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    priv_out = PRIVATE_OUT_DIR / "rev_unmodified_private.json"
    safe_out = PRIVATE_OUT_DIR / "rev_unmodified_safe.json"
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [
        str(Q0_PYTHON), "-B", "-s", str(HERE / "wp50_scorer.py"), "score",
        "--input-dir", str(SEALED_DIR / "input"),
        "--truth", str(SEALED_DIR / "truth.json"),
        "--raw", str(PRIMARY_LOCKED / "primary.jsonl"),
        "--expected-fitted-sha256", EXPECTED_FITTED_SHA,
        "--primary-freeze-sha256", EXPECTED_PRIMARY_JSONL_SHA,
        "--private-out", str(priv_out),
        "--safe-out", str(safe_out),
    ]
    p = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, capture_output=True, text=True, timeout=120)
    safe = json.loads(safe_out.read_text(encoding="utf-8"))
    return {
        "exit_code": p.returncode,
        "valid_without_schema_errors": safe["valid_without_schema_errors"],
        "record_role_counts": safe["record_role_counts"],
        "primary_page_arms_recorded": safe["primary_page_arms_recorded"],
        "primary_page_arms_expected": safe["primary_page_arms_expected"],
        "preserved_warmups_count": safe["preserved_warmups_count"],
        "preserved_non_primary_counts": safe["preserved_non_primary_counts"],
        "private_out_sha256": sha256_file(priv_out),
        "safe_out_sha256": sha256_file(safe_out),
        "defect_diagnosis": (
            "Unmodified Turn 1 wp50_scorer.classify_record_role() inherited WP-0049's "
            "`label in ('P','O','D','R','Dfixed','Q') -> 'qual_depth'` rule before seeing "
            "author w50.py (`phase='wp50-primary'`, `label='P'`). Thus all 48 primary rows "
            "were routed to `qual_depth` instead of `primary`. Reconciled by phase-first "
            "dispatch (`phase=='wp50-primary' & label=='P' -> 'primary'`) with zero changes "
            "to any frozen parsing, geometry, extraction, provenance, parity, contrast, or recheck rule."
        ),
    }


def _to_px_letterbox(box_norm: list[int], width: int, height: int) -> list[float]:
    """Alternative letterbox transform matching ImageOps.pad(image, (1024, 1024), centering=(0.5,0.5))."""
    if width / height > 1.0:
        nw, nh = 1024, round(height / width * 1024)
    else:
        nw, nh = round(width / height * 1024), 1024
    ox = round((1024 - nw) * 0.5)
    oy = round((1024 - nh) * 0.5)
    scale = nw / width
    return [((v * 1024.0 / 999.0) - (ox if j % 2 == 0 else oy)) / scale for j, v in enumerate(box_norm)]


def _parse_emitted_blocks_letterbox(raw_text: str, width: int, height: int) -> dict[str, Any]:
    parsed = rev_scorer.parse_emitted_blocks(raw_text, width, height)
    for blk in parsed["blocks"]:
        if blk["box_norm"] is not None:
            blk["box_px"] = _to_px_letterbox(blk["box_norm"], width, height)
    return parsed


def _evaluate_page_arm_letterbox_reviewer(rec: dict[str, Any], page_truth: dict[str, Any]) -> dict[str, Any]:
    """Diagnostic sensitivity: run frozen wp50_scorer geometry/provenance under letterbox 1024 transform."""
    w, h = int(page_truth["width"]), int(page_truth["height"])
    raw_text = rec["raw_text"]
    parsed = _parse_emitted_blocks_letterbox(raw_text, w, h)
    alignment = rev_scorer.align_truth_items_to_blocks(page_truth["items"], parsed)
    extracted = rev_scorer.extract_fields_v1_1_with_provenance(raw_text)
    items_by_id = {it["id"]: it for it in page_truth["items"]}
    fields_out = {}
    for fld in rev_scorer.TARGET_FIELDS:
        vid = page_truth["fields"][fld]["value_id"]
        t_val_norm = rev_scorer.wp49_v1_0.normalize_literal(items_by_id[vid]["text"])
        loc_val = alignment["per_item"][vid]
        sel_rec = extracted[fld]
        prov = rev_scorer.classify_selected_provenance(fld, sel_rec, page_truth, parsed, alignment)
        wp49_code = "A" if sel_rec["decision"] != "post" else ("C" if sel_rec["extracted"] == t_val_norm else "X")
        e2e_loc = rev_scorer.classify_end_to_end_located_outcome(wp49_code, prov)
        fields_out[fld] = {
            "located_value_status": loc_val["located_status"],
            "located_value_exact": loc_val["literal_exact"],
            "wp49_outcome": wp49_code,
            "provenance_class": prov["provenance_class"],
            "end_to_end_located_outcome": e2e_loc,
        }
    return {
        "content_all": alignment["content_summary_all"],
        "spurious_unmatched_valid_blocks": alignment["spurious_unmatched_valid_blocks"],
        "fields": fields_out,
    }


def _classify_wrong_literal_kind(emitted: str | None, target_text: str, items: list[dict[str, Any]], target_id: str) -> str | None:
    if emitted is None:
        return None
    if emitted == target_text:
        return "exact"
    if any(str(it["text"]).strip() == emitted for it in items if it["id"] != target_id):
        return "other_item"
    # Levenshtein distance (small strings)
    a, b = emitted, target_text
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    dist = prev[-1]
    return "glyph" if dist <= max(1, int(0.34 * len(b))) else "whole"


def _analyze_redacted_pair_diff(
    row_a: dict[str, Any],
    row_b: dict[str, Any],
    page_truth: dict[str, Any],
) -> dict[str, Any]:
    """Strictly redacted structural diff between two raw rows (zero text or coordinates emitted)."""
    toks_a = row_a.get("token_ids") or []
    toks_b = row_b.get("token_ids") or []
    same_tokens = toks_a == toks_b
    diff_tok_positions = [i for i in range(min(len(toks_a), len(toks_b))) if toks_a[i] != toks_b[i]]
    len_diff = len(toks_b) - len(toks_a)

    w, h = int(page_truth["width"]), int(page_truth["height"])
    pa = rev_scorer.parse_emitted_blocks(row_a.get("raw_text") or "", w, h)
    pb = rev_scorer.parse_emitted_blocks(row_b.get("raw_text") or "", w, h)
    aa = rev_scorer.align_truth_items_to_blocks(page_truth["items"], pa)
    ab = rev_scorer.align_truth_items_to_blocks(page_truth["items"], pb)
    items_by_id = {it["id"]: it for it in page_truth["items"]}

    n_blk_a, n_blk_b = len(pa["blocks"]), len(pb["blocks"])
    changed_blocks = []
    for idx in range(max(n_blk_a, n_blk_b)):
        ba = pa["blocks"][idx] if idx < n_blk_a else None
        bb = pb["blocks"][idx] if idx < n_blk_b else None
        if ba is None or bb is None:
            changed_blocks.append({"block_index": idx, "change_kind": "added_or_removed_block"})
            continue
        box_diff = ba["box_norm"] != bb["box_norm"]
        text_diff = ba["content"] != bb["content"]
        type_diff = ba["kind"] != bb["kind"]
        if box_diff or text_diff or type_diff:
            # Find which truth item roles/owners overlap this block (never item text or coords)
            roles_a = sorted({items_by_id[iid]["role"] for iid in aa["block_hit_items"].get(idx, [])})
            owners_a = sorted({str(items_by_id[iid]["owner"]) for iid in aa["block_hit_items"].get(idx, []) if items_by_id[iid]["owner"]})
            roles_b = sorted({items_by_id[iid]["role"] for iid in ab["block_hit_items"].get(idx, [])})
            owners_b = sorted({str(items_by_id[iid]["owner"]) for iid in ab["block_hit_items"].get(idx, []) if items_by_id[iid]["owner"]})
            box_l1 = None
            if ba["box_norm"] and bb["box_norm"]:
                box_l1 = sum(abs(x - y) for x, y in zip(ba["box_norm"], bb["box_norm"]))
            changed_blocks.append({
                "block_index": idx,
                "block_type_changed": type_diff,
                "box_norm_changed": box_diff,
                "box_norm_l1_delta": box_l1,
                "body_text_changed": text_diff,
                "body_char_len_delta": len(bb["content"]) - len(ba["content"]),
                "hit_roles_a": roles_a,
                "hit_owners_a": owners_a,
                "hit_roles_b": roles_b,
                "hit_owners_b": owners_b,
            })

    # Check if differing token indices fall inside selected positions
    sel_pos_a = {s["pos"]: s["k"] for s in ((row_a.get("depth") or {}).get("selected") or [])}
    sel_pos_b = {s["pos"]: s["k"] for s in ((row_b.get("depth") or {}).get("selected") or [])}
    sel_k_a = {s["k"] for s in ((row_a.get("depth") or {}).get("selected") or [])}
    first_diff = diff_tok_positions[0] if diff_tok_positions else (min(len(toks_a), len(toks_b)) if len_diff != 0 else None)

    return {
        "tokens_identical": same_tokens,
        "token_length_delta": len_diff,
        "differing_token_count": len(diff_tok_positions),
        "first_differing_token_index": first_diff,
        "first_diff_is_at_selected_k": (first_diff in sel_k_a) if first_diff is not None else None,
        "selected_positions_identical": sel_pos_a == sel_pos_b,
        "blocks_count_a": n_blk_a,
        "blocks_count_b": n_blk_b,
        "changed_blocks_count": len(changed_blocks),
        "changed_blocks": changed_blocks,
    }


def run_reconciled_reviewer_route() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Run exact frozen wp50_scorer.py scoring engine with 1-line phase-first role dispatch."""
    pages_doc = json.loads((SEALED_DIR / "input/pages.json").read_text(encoding="utf-8"))
    truth_doc = json.loads((SEALED_DIR / "truth.json").read_text(encoding="utf-8"))
    page_order = [p["id"] for p in pages_doc["pages"]]
    raw_rows = [json.loads(ln) for ln in (PRIMARY_LOCKED / "primary.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]

    # Preserve original raw rows unmodified; dispatch ONLY phase=='wp50-primary' & label=='P' as role 'primary'
    orig_classify = rev_scorer.classify_record_role

    def _phase_first_classify(rec: dict[str, Any]) -> str:
        phase = str(rec.get("phase") or "").strip()
        label = str(rec.get("label") or "").strip()
        if phase == "wp50-primary" and label == "P" and rec.get("warm") is not False:
            return "primary"
        if phase == "wp50-recheck" and label == "RC" and rec.get("warm") is not False:
            return "recheck"
        if phase == "wp50-qualification" and label == "Q" and rec.get("warm") is not False:
            return "qual_depth"
        return orig_classify(rec)

    rev_scorer.classify_record_role = _phase_first_classify
    try:
        full = rev_scorer.score_wp50_cohort(
            truth_doc,
            pages_doc,
            raw_rows,
            expected_fitted_sha256=EXPECTED_FITTED_SHA,
            primary_freeze_sha256=EXPECTED_PRIMARY_JSONL_SHA,
        )
    finally:
        rev_scorer.classify_record_role = orig_classify

    safe = rev_scorer.build_public_safe_report(full, truth_doc)
    PRIVATE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    priv_path = PRIVATE_OUT_DIR / "rev_reconciled_private.json"
    safe_path = PRIVATE_OUT_DIR / "rev_reconciled_safe.json"
    priv_path.write_text(json.dumps(full, indent=2) + "\n", encoding="utf-8")
    safe_path.write_text(json.dumps(safe, indent=2) + "\n", encoding="utf-8")

    # Build indexed primary row lookup for diagnostic checks (v1.0, letterbox, syntax, diffs, per-page items)
    prim_by_key: dict[tuple[str, str, str], dict[str, Any]] = {}
    for r in raw_rows:
        if r.get("phase") == "wp50-primary" and r.get("label") == "P":
            prim_by_key[(r["page_id"], r["checkpoint"], r["arm"])] = r

    # Extra redacted diagnostics: v1.0 vs v1.1, letterbox sensitivity, syntax tags, sub-threshold overlaps, repeat diffs
    syntax_summary = {
        "rows_checked": 0,
        "rows_with_BBOX_tag": 0,
        "rows_with_det_tag": 0,
        "rows_with_html_table": 0,
        "total_valid_blocks": 0,
        "total_invalid_blocks": 0,
        "total_absent_blocks": 0,
        "total_html_tables": 0,
        "all_valid_boxes_in_0_999": True,
    }
    v1_0_by_ckpt_arm: dict[str, dict[str, dict[str, Any]]] = {}
    rev_lb_by_ckpt_arm: dict[str, dict[str, dict[str, Any]]] = {}
    per_page_arm_rows: list[dict[str, Any]] = []

    for idx, pid in enumerate(page_order):
        pt = truth_doc["pages"][pid]
        items_by_id = {it["id"]: it for it in pt["items"]}
        unit = f"U{idx + 1}"
        for ckpt in rev_scorer.CHECKPOINTS:
            for arm in rev_scorer.ALL_ARMS:
                r = prim_by_key[(pid, ckpt, arm)]
                rt = r["raw_text"]
                syntax_summary["rows_checked"] += 1
                if "<BBOX>" in rt:
                    syntax_summary["rows_with_BBOX_tag"] += 1
                if "<|det|>" in rt:
                    syntax_summary["rows_with_det_tag"] += 1
                if "<table" in rt.lower():
                    syntax_summary["rows_with_html_table"] += 1

                pe = full["_private_page_evals"][f"{ckpt}::{arm}"][pid]
                bc = pe["emitted_block_counts"] or {}
                syntax_summary["total_valid_blocks"] += int(bc.get("valid_box_blocks") or 0)
                syntax_summary["total_invalid_blocks"] += int(bc.get("invalid_box_blocks") or 0)
                syntax_summary["total_absent_blocks"] += int(bc.get("absent_box_blocks") or 0)
                syntax_summary["total_html_tables"] += int(bc.get("html_table_blocks") or 0)

                w, h = int(pt["width"]), int(pt["height"])
                parsed_std = rev_scorer.parse_emitted_blocks(rt, w, h)
                for blk in parsed_std["blocks"]:
                    if blk["box_norm"] is not None and any(v < 0 or v > 999 for v in blk["box_norm"]):
                        syntax_summary["all_valid_boxes_in_0_999"] = False

                # Frozen WP-0049 v1.0 extractor comparison
                ext_v1_0 = rev_scorer.wp49_v1_0.extract_fields(rt)
                v1_0_fields = {}
                for fld in rev_scorer.TARGET_FIELDS:
                    vid = pt["fields"][fld]["value_id"]
                    t_norm = rev_scorer.wp49_v1_0.normalize_literal(items_by_id[vid]["text"])
                    e0 = ext_v1_0[fld]
                    code0 = "A" if e0["decision"] != "post" else ("C" if e0["extracted"] == t_norm else "X")
                    v1_0_fields[fld] = {"code": code0, "decision": e0["decision"], "reason": e0["reason"]}
                v1_0_by_ckpt_arm.setdefault(f"{ckpt}::{arm}", {})[pid] = v1_0_fields

                # Reviewer letterbox sensitivity
                lb_ev = _evaluate_page_arm_letterbox_reviewer(r, pt)
                rev_lb_by_ckpt_arm.setdefault(f"{ckpt}::{arm}", {})[pid] = lb_ev

                # Per-field detailed redacted record (including wrong_kind and sub-threshold neighbor overlap)
                f_safe: dict[str, Any] = {}
                for fld in rev_scorer.TARGET_FIELDS:
                    vid = pt["fields"][fld]["value_id"]
                    fe = pe["fields"][fld]
                    wk = None
                    if fe["located_value_status"] == "L_WRONG":
                        wk = _classify_wrong_literal_kind(fe["_private_located_emitted_literal"], items_by_id[vid]["text"], pt["items"], vid)
                    f_safe[fld] = {
                        "located_value_status": fe["located_value_status"],
                        "located_value_subkind": fe["located_value_subkind"],
                        "located_value_exact": fe["located_value_exact"],
                        "located_value_wrong_kind": wk,
                        "located_value_elsewhere_diagnostic": fe["located_value_elsewhere_diagnostic"],
                        "located_label_status": fe["located_label_status"],
                        "selector_decision": fe["selector_decision"],
                        "selector_reason": fe["selector_reason"],
                        "selector_mechanisms": fe["selector_mechanisms"],
                        "wp49_v1_1": fe["wp49_outcome"],
                        "wp49_v1_0": v1_0_fields[fld]["code"],
                        "wp49_v1_0_reason": v1_0_fields[fld]["reason"],
                        "provenance_class": fe["provenance"]["provenance_class"],
                        "is_single_marked_cell": fe["provenance"]["is_single_marked_cell"],
                        "is_union_or_table": fe["provenance"]["is_union_or_table"],
                        "is_wrong_owner": fe["is_wrong_owner_selected_bind"],
                        "e2e_located": fe["end_to_end_located_outcome"],
                        "letterbox_located_status": lb_ev["fields"][fld]["located_value_status"],
                        "letterbox_e2e_located": lb_ev["fields"][fld]["end_to_end_located_outcome"],
                    }

                ca = pe["content_all"]
                ca_lb = lb_ev["content_all"]
                per_page_arm_rows.append({
                    "ordinal_1based": idx + 1,
                    "unit": unit,
                    "page_id": pid,
                    "checkpoint": ckpt,
                    "arm": arm,
                    "termination": pe["termination"],
                    "clean_stop_with_omitted_visible_content": pe["clean_stop_with_omitted_visible_content"],
                    "n_tokens": pe["n_tokens"],
                    "model_forward_calls": pe["model_forward_calls"],
                    "final_block_calls": pe["final_block_calls"],
                    "n_selected": pe["n_selected"],
                    "rollbacks": pe["rollbacks"],
                    "wall_s": round(pe["wall_s"], 4) if pe["wall_s"] is not None else None,
                    "bookkeeping_s": round(pe["bookkeeping_s"], 4) if pe["bookkeeping_s"] is not None else None,
                    "items_total": ca["total_items"],
                    "items_single_cell_geo": ca["single_cell_located_count"],
                    "items_single_cell_exact": ca["single_cell_exact_count"],
                    "items_single_cell_wrong": ca["single_cell_wrong_count"],
                    "items_merged_multi": ca["merged_multi_item_count"],
                    "items_omitted_or_unlocated": ca["omitted_or_unlocated_count"],
                    "items_ambiguous_or_dup": ca["ambiguous_or_duplicate_count"],
                    "frac_single_cell_geo": ca["fraction_single_cell_geo"],
                    "frac_any_geo": ca["fraction_any_geo"],
                    "frac_single_cell_exact": ca["fraction_single_cell_literal_exact"],
                    "letterbox_items_single_cell_geo": ca_lb["single_cell_located_count"],
                    "letterbox_items_single_cell_exact": ca_lb["single_cell_exact_count"],
                    "letterbox_items_omitted": ca_lb["omitted_or_unlocated_count"],
                    "emitted_block_counts": bc,
                    "spurious_unmatched_valid_blocks": pe["spurious_unmatched_valid_blocks"],
                    "fields": f_safe,
                })

    # Repeat vs duplicate structural diff & comparable wrong-emission opportunity summary per checkpoint
    dup_vs_rep_diagnostics: dict[str, Any] = {}
    for ckpt in rev_scorer.CHECKPOINTS:
        page_diffs = []
        comp_both_stopped = 0
        comp_unique_both = 0
        comp_baseline_wrong_opps = 0
        strict_wrong_to_exact = 0
        strict_exact_to_wrong = 0
        both_wrong_same_lit = 0
        both_wrong_diff_lit = 0
        wrong_owner_new = 0
        wrong_owner_repaired = 0
        correct_literal_wrong_place_dup = 0
        correct_literal_wrong_place_rep = 0

        for idx, pid in enumerate(page_order):
            du = prim_by_key[(pid, ckpt, "duplicate")]
            re_ = prim_by_key[(pid, ckpt, "repeat")]
            pe_du = full["_private_page_evals"][f"{ckpt}::duplicate"][pid]
            pe_re = full["_private_page_evals"][f"{ckpt}::repeat"][pid]
            dinfo = _analyze_redacted_pair_diff(du, re_, truth_doc["pages"][pid])
            page_diffs.append({"ordinal_1based": idx + 1, "unit": f"U{idx + 1}", "page_id": pid, **dinfo})

            both_stop = pe_du["termination"] == "clean_native_stop" and pe_re["termination"] == "clean_native_stop"
            for fld in rev_scorer.TARGET_FIELDS:
                if both_stop:
                    comp_both_stopped += 1
                f_du = pe_du["fields"][fld]
                f_re = pe_re["fields"][fld]
                la, lb = f_du["located_value_status"], f_re["located_value_status"]
                if both_stop and la in ("L_EXACT", "L_WRONG") and lb in ("L_EXACT", "L_WRONG"):
                    comp_unique_both += 1
                if both_stop and la == "L_WRONG":
                    comp_baseline_wrong_opps += 1
                if both_stop and la == "L_WRONG" and lb == "L_EXACT":
                    strict_wrong_to_exact += 1
                if both_stop and la == "L_EXACT" and lb == "L_WRONG":
                    strict_exact_to_wrong += 1
                if both_stop and la == "L_WRONG" and lb == "L_WRONG":
                    if f_du["_private_located_emitted_literal"] == f_re["_private_located_emitted_literal"]:
                        both_wrong_same_lit += 1
                    else:
                        both_wrong_diff_lit += 1
                if f_re["end_to_end_located_outcome"] == "X_WRONG_OWNER_SAME_LITERAL":
                    correct_literal_wrong_place_rep += 1
                if f_du["end_to_end_located_outcome"] == "X_WRONG_OWNER_SAME_LITERAL":
                    correct_literal_wrong_place_dup += 1
                tr = rev_scorer.classify_field_transition(pe_du, pe_re, fld)
                if tr["events"]["newly_wrong_owner_selected_bind"]:
                    wrong_owner_new += 1
                if tr["events"]["repaired_wrong_owner_selected_bind"]:
                    wrong_owner_repaired += 1

        dup_vs_rep_diagnostics[ckpt] = {
            "field_denominator": len(page_order) * 2,
            "both_stopped_fields": comp_both_stopped,
            "comparable_unique_single_cell_both_arms": comp_unique_both,
            "comparable_wrong_emission_opportunities": comp_baseline_wrong_opps,
            "strict_local_wrong_to_exact": strict_wrong_to_exact,
            "strict_local_exact_to_wrong": strict_exact_to_wrong,
            "both_wrong_unchanged_literal": both_wrong_same_lit,
            "both_wrong_changed_literal_still_wrong": both_wrong_diff_lit,
            "newly_wrong_owner_selected_bind": wrong_owner_new,
            "repaired_wrong_owner_selected_bind": wrong_owner_repaired,
            "correct_literal_wrong_place_duplicate": correct_literal_wrong_place_dup,
            "correct_literal_wrong_place_repeat": correct_literal_wrong_place_rep,
            "per_page_structural_diffs": page_diffs,
        }

    # Summarize v1.0 & letterbox aggregate counts per (ckpt, arm)
    v1_0_arm_summary = {}
    lb_arm_summary = {}
    for ckpt in rev_scorer.CHECKPOINTS:
        for arm in rev_scorer.ALL_ARMS:
            key = f"{ckpt}::{arm}"
            c10 = {"C": 0, "X": 0, "A": 0}
            for pid in page_order:
                for fld in rev_scorer.TARGET_FIELDS:
                    c10[v1_0_by_ckpt_arm[key][pid][fld]["code"]] += 1
            v1_0_arm_summary[key] = c10

            lb_loc: dict[str, int] = {}
            lb_e2e: dict[str, int] = {}
            lb_geo_sum = lb_exact_sum = lb_tot_sum = 0
            for pid in page_order:
                ev = rev_lb_by_ckpt_arm[key][pid]
                lb_tot_sum += ev["content_all"]["total_items"]
                lb_geo_sum += ev["content_all"]["single_cell_located_count"]
                lb_exact_sum += ev["content_all"]["single_cell_exact_count"]
                for fld in rev_scorer.TARGET_FIELDS:
                    st = ev["fields"][fld]["located_value_status"]
                    eo = ev["fields"][fld]["end_to_end_located_outcome"]
                    lb_loc[st] = lb_loc.get(st, 0) + 1
                    lb_e2e[eo] = lb_e2e.get(eo, 0) + 1
            lb_arm_summary[key] = {
                "items_total": lb_tot_sum,
                "items_single_cell_geo": lb_geo_sum,
                "items_single_cell_exact": lb_exact_sum,
                "located_value_counts": dict(sorted(lb_loc.items())),
                "e2e_located_counts": dict(sorted(lb_e2e.items())),
            }

    # Cohort-summed 227-item denominators per (checkpoint, arm) and per role (native-draw)
    cohort_item_totals_by_arm: dict[str, Any] = {}
    for ckpt in rev_scorer.CHECKPOINTS:
        for arm in rev_scorer.ALL_ARMS:
            key = f"{ckpt}::{arm}"
            tot = {"total_items": 0, "single_cell_geo": 0, "merged_geo": 0, "any_geo": 0,
                   "single_cell_exact": 0, "single_cell_wrong": 0, "omitted_or_unlocated": 0, "ambiguous_or_duplicate": 0}
            by_role = {
                role: {"total_items": 0, "single_cell_geo": 0, "merged_geo": 0, "any_geo": 0,
                       "single_cell_exact": 0, "single_cell_wrong": 0, "omitted_or_unlocated": 0, "ambiguous_or_duplicate": 0}
                for role in ("label", "value", "distractor", "content")
            }
            for pid in page_order:
                pe = full["_private_page_evals"][key][pid]
                ca = pe["content_all"]
                tot["total_items"] += ca["total_items"]
                tot["single_cell_geo"] += ca["single_cell_located_count"]
                tot["merged_geo"] += ca["merged_multi_item_count"]
                tot["any_geo"] += ca["single_cell_located_count"] + ca["merged_multi_item_count"]
                tot["single_cell_exact"] += ca["single_cell_exact_count"]
                tot["single_cell_wrong"] += ca["single_cell_wrong_count"]
                tot["omitted_or_unlocated"] += ca["omitted_or_unlocated_count"]
                tot["ambiguous_or_duplicate"] += ca["ambiguous_or_duplicate_count"]
                cbr = pe["content_by_role"] or {}
                for role in ("label", "value", "distractor", "content"):
                    rc = cbr.get(role) or {}
                    by_role[role]["total_items"] += int(rc.get("total_items") or 0)
                    by_role[role]["single_cell_geo"] += int(rc.get("single_cell_located_count") or 0)
                    by_role[role]["merged_geo"] += int(rc.get("merged_multi_item_count") or 0)
                    by_role[role]["any_geo"] += int(rc.get("single_cell_located_count") or 0) + int(rc.get("merged_multi_item_count") or 0)
                    by_role[role]["single_cell_exact"] += int(rc.get("single_cell_exact_count") or 0)
                    by_role[role]["single_cell_wrong"] += int(rc.get("single_cell_wrong_count") or 0)
                    by_role[role]["omitted_or_unlocated"] += int(rc.get("omitted_or_unlocated_count") or 0)
                    by_role[role]["ambiguous_or_duplicate"] += int(rc.get("ambiguous_or_duplicate_count") or 0)
            cohort_item_totals_by_arm[key] = {"all": tot, "by_role": by_role}

    # Redacted U6 (ordinal 6) diagnostic for the sole real target glyph error & non-target anomalies
    u6_pid = page_order[5]
    u6_truth = truth_doc["pages"][u6_pid]
    u6_items = {it["id"]: it for it in u6_truth["items"]}
    u6_du_row = prim_by_key[(u6_pid, "fitted", "duplicate")]
    u6_re_row = prim_by_key[(u6_pid, "fitted", "repeat")]
    du_amt_ext = full["_private_page_evals"]["fitted::duplicate"][u6_pid]["fields"]["Amount"]["_private_selected_extracted"] or ""
    re_amt_ext = full["_private_page_evals"]["fitted::repeat"][u6_pid]["fields"]["Amount"]["_private_selected_extracted"] or ""
    true_amt_norm = rev_scorer.wp49_v1_0.normalize_literal(u6_items[u6_truth["fields"]["Amount"]["value_id"]]["text"])
    prev = list(range(len(true_amt_norm) + 1))
    for i, ca_ch in enumerate(du_amt_ext, 1):
        cur = [i]
        for j, cb_ch in enumerate(true_amt_norm, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca_ch != cb_ch)))
        prev = cur
    u6_lev = prev[-1]
    u6_sel_k = [s["k"] for s in ((u6_du_row.get("depth") or {}).get("selected") or [])]
    u6_clusters: list[list[int]] = []
    for k_idx in u6_sel_k:
        if not u6_clusters or k_idx > u6_clusters[-1][1] + 1:
            u6_clusters.append([k_idx, k_idx])
        else:
            u6_clusters[-1][1] = k_idx
    parsed_u6f = rev_scorer.parse_emitted_blocks(u6_du_row["raw_text"], int(u6_truth["width"]), int(u6_truth["height"]))
    al_u6f = rev_scorer.align_truth_items_to_blocks(u6_truth["items"], parsed_u6f)
    u6_ref_blk = next((i for i in range(len(parsed_u6f["blocks"])) if u6_truth["fields"]["Reference"]["value_id"] in al_u6f["block_hit_items"].get(i, [])), None)
    u6_amt_blk = next((i for i in range(len(parsed_u6f["blocks"])) if u6_truth["fields"]["Amount"]["value_id"] in al_u6f["block_hit_items"].get(i, [])), None)
    u6_diagnostic = {
        "unit": "U6",
        "page_id": u6_pid,
        "fitted_amount_dup_equals_rep_extracted": du_amt_ext == re_amt_ext,
        "fitted_amount_len_true": len(true_amt_norm),
        "fitted_amount_len_extracted": len(du_amt_ext),
        "fitted_amount_levenshtein_dist": u6_lev,
        "fitted_amount_matches_any_other_truth_item": any(
            rev_scorer.wp49_v1_0.normalize_literal(it["text"]) == du_amt_ext for it in u6_truth["items"]
        ),
        "fitted_reference_block_index": u6_ref_blk,
        "fitted_amount_block_index": u6_amt_blk,
        "fitted_total_blocks": len(parsed_u6f["blocks"]),
        "fitted_selected_k_clusters": u6_clusters,
        "fitted_dup_and_rep_selected_k_identical": u6_sel_k == [s["k"] for s in ((u6_re_row.get("depth") or {}).get("selected") or [])],
    }

    # Checkpoint stock vs fitted stock structural diff (also redacted)
    ckpt_stock_diffs = [
        {
            "ordinal_1based": idx + 1,
            "unit": f"U{idx + 1}",
            "page_id": pid,
            **_analyze_redacted_pair_diff(
                prim_by_key[(pid, "theta0-stock", "stock")],
                prim_by_key[(pid, "fitted", "stock")],
                truth_doc["pages"][pid],
            ),
        }
        for idx, pid in enumerate(page_order)
    ]

    extra = {
        "private_out_sha256": sha256_file(priv_path),
        "safe_out_sha256": sha256_file(safe_path),
        "syntax_summary": syntax_summary,
        "v1_0_arm_summary": v1_0_arm_summary,
        "v1_0_vs_v1_1_disagreement_count_over_96_fields": sum(
            1 for r in per_page_arm_rows for fld in rev_scorer.TARGET_FIELDS
            if r["fields"][fld]["wp49_v1_1"] != r["fields"][fld]["wp49_v1_0"]
        ),
        "cohort_item_totals_by_arm": cohort_item_totals_by_arm,
        "reviewer_letterbox_arm_summary": lb_arm_summary,
        "u6_fitted_error_diagnostic": u6_diagnostic,
        "duplicate_vs_repeat_diagnostics": dup_vs_rep_diagnostics,
        "theta0_stock_vs_fitted_stock_structural_diffs": ckpt_stock_diffs,
        "per_page_arm_rows": per_page_arm_rows,
    }
    return full, safe, extra


def run_frozen_author_route() -> dict[str, Any]:
    """Execute author's frozen located.py (`6ad9c0d1...`) in an isolated subprocess for both conventions."""
    PRIVATE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    out_summary: dict[str, Any] = {}
    truth_doc = json.loads((SEALED_DIR / "truth.json").read_text(encoding="utf-8"))

    for conv in ("native-draw", "letterbox"):
        tag = conv.replace("-", "_")
        p_priv = PRIVATE_OUT_DIR / f"auth_{tag}_private.json"
        p_pub = PRIVATE_OUT_DIR / f"auth_{tag}_public.json"
        p_rc = PRIVATE_OUT_DIR / f"auth_{tag}_recheck.json"
        for p in (p_priv, p_pub, p_rc):
            if p.exists():
                p.unlink()
        cmd = [
            str(Q0_PYTHON), "-B", "-s", "docs/research/WP-0050/located.py", "analyze",
            "--rows", str(PRIMARY_LOCKED / "primary.jsonl"),
            "--truth", str(SEALED_DIR / "truth.json"),
            "--pages-json", str(SEALED_DIR / "input/pages.json"),
            "--label", "P",
            "--convention", conv,
            "--out-private", str(p_priv),
            "--out-public", str(p_pub),
            "--recheck-choice", str(p_rc),
        ]
        proc = subprocess.run(cmd, cwd=str(NATIVE_TREE), env=env, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            raise RuntimeError(f"Author located.py ({conv}) failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}")

        pub_raw = json.loads(p_pub.read_text(encoding="utf-8"))
        rc_raw = json.loads(p_rc.read_text(encoding="utf-8"))
        # Strip per-unit stratum in Git-committed safe projection to maintain strict pre-recheck opacity
        pub_proj = copy.deepcopy(pub_raw)
        pub_proj["units"] = [{"unit": u["unit"]} for u in pub_raw["units"]]
        lk_pub = rev_scorer.audit_no_secret_leaks(pub_proj, truth_doc)
        lk_rc = rev_scorer.audit_no_secret_leaks(rc_raw, truth_doc)
        if not (lk_pub["passed"] and lk_rc["passed"]):
            raise RuntimeError(f"Author {conv} leak check failed: pub={lk_pub}, rc={lk_rc}")

        out_summary[conv] = {
            "exit_code": proc.returncode,
            "private_out_sha256": sha256_file(p_priv),
            "public_out_sha256": sha256_file(p_pub),
            "recheck_out_sha256": sha256_file(p_rc),
            "recheck_choice": rc_raw,
            "redaction_audit": lk_pub,
            "safe_projection": pub_proj,
        }
    return out_summary


def verify_coordinator_public_aggregates() -> dict[str, Any]:
    """Cross-verify coordinator native-parity.json & native-costs.json against direct audit_traces on primary.jsonl."""
    audit_mod = load_module_from("coord_audit_traces", PUBLIC_EVIDENCE / "docs/coordination/WP-0050/audit_traces.py")
    pf = json.loads((PRIMARY_LOCKED / "primary-freeze.json").read_text(encoding="utf-8"))
    coord_par = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/native-parity.json").read_text(encoding="utf-8"))
    coord_costs = json.loads((PUBLIC_EVIDENCE / "docs/coordination/WP-0050/native-costs.json").read_text(encoding="utf-8"))

    raw_rows = [json.loads(ln) for ln in (PRIMARY_LOCKED / "primary.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    prim_rows = [r for r in raw_rows if r.get("label") == "P"]

    by_page: dict[str, list[dict[str, Any]]] = {}
    for r in prim_rows:
        by_page.setdefault(r["page_id"], []).append(r)

    audit_matches_coord = True
    per_unit_audit: dict[str, Any] = {}
    for entry in pf["order"]:
        unit_name = entry["unit"]
        pid = entry["page_id"]
        prows = by_page[pid]
        per_unit_audit[unit_name] = {}
        for ck in ("theta0-stock", "fitted"):
            res = audit_mod.check([r for r in prows if r["checkpoint"] == ck])
            cp = coord_par[unit_name][ck]
            match = (
                res["controls_pass"] == cp["original_combined_audit"]
                and res["matched_commit_entries"] == cp["matched_commit_entries"]
                and res["matched_branch0_hidden"] == cp["matched_branch0_hidden"]
                and res["repeat_matches_duplicate_output"] == cp["repeat_matches_duplicate_complete_output"]
            )
            if not match:
                audit_matches_coord = False
            per_unit_audit[unit_name][ck] = {
                "controls_pass": res["controls_pass"],
                "matched_commit_entries": res["matched_commit_entries"],
                "matched_branch0_hidden": res["matched_branch0_hidden"],
                "selected_observe": res["selected_observe"],
                "selected_duplicate": res["selected_duplicate"],
                "selected_repeat": res["selected_repeat"],
                "repeat_matches_duplicate_output": res["repeat_matches_duplicate_output"],
                "matches_native_parity_json": match,
            }

    # Verify native-costs.json arm totals match primary.jsonl exactly
    costs_match = True
    for ck in ("theta0-stock", "fitted"):
        for arm in ("stock", "observe", "duplicate", "repeat"):
            sub = [r for r in prim_rows if r["checkpoint"] == ck and r["arm"] == arm]
            at = coord_costs["arm_totals"][f"{ck}/{arm}"]
            if sum(r["n_tokens"] for r in sub) != at["total_output_tokens"]:
                costs_match = False
            if sum(r["final_block_calls"] for r in sub) != at["total_final_block_calls"]:
                costs_match = False
            if abs(sum(r["wall_s"] for r in sub) - at["total_wall_s"]) > 1e-6:
                costs_match = False

    # Cumulative resource returns (including zero-start primary-02 failure)
    ret_dir = PUBLIC_EVIDENCE / "docs/coordination/WP-0050/returns"
    ret_rows = []
    for rp in sorted(ret_dir.glob("*.json")):
        rd = json.loads(rp.read_text(encoding="utf-8"))
        ret_rows.append({
            "label": rd["label"],
            "phase": rd["phase"],
            "success": rd["success"],
            "charged_starts": rd["charged_starts"],
            "observed_rows": rd["observed_complete_native_rows"],
            "outer_wall_s": round(rd["outer_wall_s"], 3),
        })

    return {
        "audit_traces_matches_native_parity_json": audit_matches_coord,
        "primary_jsonl_matches_native_costs_json": costs_match,
        "all_12_unit_checkpoints_controls_pass": all(
            v[ck]["controls_pass"] for v in per_unit_audit.values() for ck in ("theta0-stock", "fitted")
        ),
        "cumulative_returns": {
            "units": ret_rows,
            "total_charged_starts": sum(r["charged_starts"] for r in ret_rows),
            "ceiling_starts": 84,
            "remaining_starts": 84 - sum(r["charged_starts"] for r in ret_rows),
            "total_outer_wall_s": round(sum(r["outer_wall_s"] for r in ret_rows), 3),
            "ceiling_outer_wall_s": 14400,
        },
        "per_unit_audit": per_unit_audit,
        "loads_from_native_costs": coord_costs["loads"],
        "arm_totals_from_native_costs": coord_costs["arm_totals"],
    }


def build_recheck_choice_artifact(
    rev_full: dict[str, Any],
    rev_safe: dict[str, Any],
    auth_out: dict[str, Any],
    rev_extra: dict[str, Any],
) -> dict[str, Any]:
    """Produce docs/reviews/WP-0050/recheck-choice.json with opaque page_id, priority, reason, and verifiable flags."""
    pages_doc = json.loads((SEALED_DIR / "input/pages.json").read_text(encoding="utf-8"))
    page_order = [p["id"] for p in pages_doc["pages"]]
    pf_sha = sha256_file(PRIMARY_LOCKED / "primary-freeze.json")

    gov = rev_safe["recheck_selection"]
    gov_sha = rev_scorer.canon_hash(gov)

    auth_nd_rc = auth_out["native-draw"]["recheck_choice"]
    auth_lb_rc = auth_out["letterbox"]["recheck_choice"]
    auth_nd_recs = auth_out["native-draw"]["safe_projection"]["records"]

    per_family_flags = []
    for idx, pid in enumerate(page_order):
        unit = f"U{idx + 1}"
        ck_flags: dict[str, Any] = {}
        for ck in rev_scorer.CHECKPOINTS:
            pa = rev_full["_private_page_evals"][f"{ck}::duplicate"][pid]
            pb = rev_full["_private_page_evals"][f"{ck}::repeat"][pid]
            p1_flds, p2_flds = [], []
            f_trans = {}
            for fld in rev_scorer.TARGET_FIELDS:
                tr = rev_scorer.classify_field_transition(pa, pb, fld)
                if tr["events"]["corrected_misread_same_location"]:
                    p1_flds.append(fld)
                if tr["events"]["newly_wrong_owner_selected_bind"]:
                    p2_flds.append(fld)
                f_trans[fld] = {
                    "located_value_transition": tr["located_value_transition"],
                    "e2e_located_transition": tr["e2e_located_transition"],
                    "provenance_transition": tr["provenance_transition"],
                    "active_events": tr["active_labels"],
                }
            p3_flag = pa["termination"] == "capped_length" and pb["termination"] == "clean_native_stop"
            dinfo = next(
                x for x in rev_extra["duplicate_vs_repeat_diagnostics"][ck]["per_page_structural_diffs"]
                if x["page_id"] == pid
            )
            # Author native-draw flags for the same unit & checkpoint
            ak = "theta0" if ck == "theta0-stock" else "fitted"
            ar_du = auth_nd_recs[f"{unit}|{ak}|duplicate"]
            ar_re = auth_nd_recs[f"{unit}|{ak}|repeat"]
            a_p1 = any(
                ar_du["termination"] == "stop" and ar_re["termination"] == "stop"
                and ar_du["authoritative"]["fields"][f]["cls"] == "wrong"
                and ar_re["authoritative"]["fields"][f]["cls"] == "exact"
                and "repeated_location" not in ar_du["authoritative"]["fields"][f]["flags"]
                and "repeated_location" not in ar_re["authoritative"]["fields"][f]["flags"]
                for f in rev_scorer.TARGET_FIELDS
            )
            a_p2 = any(
                ar_re["authoritative"]["fields"][f]["region"] == "wrong_owner"
                and ar_re["authoritative"]["fields"][f]["code"] in ("C", "X")
                and ar_du["authoritative"]["fields"][f]["region"] != "wrong_owner"
                for f in rev_scorer.TARGET_FIELDS
            )
            a_p3 = ar_du["termination"] == "cap" and ar_re["termination"] == "stop"
            ck_flags[ck] = {
                "duplicate_termination": pa["termination"],
                "repeat_termination": pb["termination"],
                "repeat_diverged_from_duplicate": not dinfo["tokens_identical"],
                "differing_token_count": dinfo["differing_token_count"],
                "reviewer_P1_same_location_wrong_to_correct": len(p1_flds) > 0,
                "reviewer_P1_fields": p1_flds,
                "reviewer_P2_newly_wrong_owner_selected_bind": len(p2_flds) > 0,
                "reviewer_P2_fields": p2_flds,
                "reviewer_P3_capped_to_stopped_page": p3_flag,
                "reviewer_field_transitions": f_trans,
                "author_native_draw_P1": a_p1,
                "author_native_draw_P2": a_p2,
                "author_native_draw_P3": a_p3,
            }
        per_family_flags.append({
            "ordinal_1based": idx + 1,
            "unit": unit,
            "page_id": pid,
            "checkpoints": ck_flags,
        })

    routes_agree_page = (gov["selected_page_id"] == auth_nd_rc["page_id"])
    routes_agree_priority = (gov["priority_rank"] == auth_nd_rc["priority"])

    return {
        "schema": "wp50-recheck-choice/2",
        "page_id": gov["selected_page_id"],
        "selected_page_id": gov["selected_page_id"],
        "selected_ordinal_1based": gov["selected_ordinal_1based"],
        "selected_unit": f"U{gov['selected_ordinal_1based']}",
        "priority": gov["priority_rank"],
        "priority_rank": gov["priority_rank"],
        "reason": gov["priority_code"],
        "priority_code": gov["priority_code"],
        "qualifying_checkpoints": gov["qualifying_checkpoints"],
        "qualifying_fields": gov["qualifying_fields"],
        "replaces_primary": False,
        "primary_stream_sha256": EXPECTED_PRIMARY_JSONL_SHA,
        "primary_freeze_json_sha256": pf_sha,
        "reviewer_source_commit": REVIEW_FREEZE_COMMIT,
        "author_candidate_commit": AUTHOR_CANDIDATE_COMMIT,
        "coord_primary_freeze_commit": COORD_PRIMARY_FREEZE_COMMIT,
        "governing_reviewer_record": gov,
        "governing_reviewer_record_sha256": gov_sha,
        "author_route_proposals": {
            "native_draw": auth_nd_rc,
            "letterbox": auth_lb_rc,
            "agrees_with_governing_page_id": routes_agree_page,
            "agrees_with_governing_priority": routes_agree_priority,
            "note": (
                "Both governing reviewer wp50_scorer.py and author located.py (native-draw and letterbox) "
                "agree on selected page and priority."
                if (routes_agree_page and routes_agree_priority and auth_nd_rc == auth_lb_rc)
                else "See per_family_candidate_flags and primary-scoring-summary.md for exact route reconciliation."
            ),
        },
        "per_family_candidate_flags": per_family_flags,
    }


def _mask_hex40(obj: Any) -> Any:
    h40 = re.compile(r"^[0-9a-f]{40}$")
    if isinstance(obj, dict):
        return {k: _mask_hex40(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_mask_hex40(v) for v in obj]
    if isinstance(obj, str) and h40.match(obj):
        return "<git_sha1>"
    return obj


def main() -> int:
    truth_doc = json.loads((SEALED_DIR / "truth.json").read_text(encoding="utf-8"))
    seed_doc = json.loads((SEALED_DIR / "private-seed.json").read_text(encoding="utf-8"))

    integrity = check_commit_and_file_integrity()
    unmod = run_unmodified_frozen_reviewer_cli()
    rev_full, rev_safe, rev_extra = run_reconciled_reviewer_route()
    auth_out = run_frozen_author_route()
    coord_check = verify_coordinator_public_aggregates()
    recheck_choice = build_recheck_choice_artifact(rev_full, rev_safe, auth_out, rev_extra)

    # Compact public bundle containing both safe projections, reconciliation, hashes, and diagnostic tables
    bundle = {
        "schema": "wp50-primary-scored-bundle/1",
        "reviewer_role": "eld-rd-reviewer",
        "reviewer_session": "60f9463a-2a09-4ba6-8408-5d683b4e1924",
        "commits": {
            "base": BASE_COMMIT,
            "reservation": RESERVATION,
            "reviewer_first_freeze": REVIEW_FREEZE_COMMIT,
            "reviewer_readiness": READINESS_COMMIT,
            "author_candidate": AUTHOR_CANDIDATE_COMMIT,
            "author_response": AUTHOR_RESPONSE_COMMIT,
            "coord_primary_freeze": COORD_PRIMARY_FREEZE_COMMIT,
        },
        "integrity": integrity,
        "coordinator_public_cross_check": coord_check,
        "reviewer_unmodified_first_run": unmod,
        "reviewer_reconciled_safe": rev_safe,
        "reviewer_diagnostics": rev_extra,
        "author_route_native_draw": {
            "private_out_sha256": auth_out["native-draw"]["private_out_sha256"],
            "public_out_sha256": auth_out["native-draw"]["public_out_sha256"],
            "recheck_out_sha256": auth_out["native-draw"]["recheck_out_sha256"],
            "recheck_choice": auth_out["native-draw"]["recheck_choice"],
            "safe_projection": auth_out["native-draw"]["safe_projection"],
        },
        "author_route_letterbox": {
            "private_out_sha256": auth_out["letterbox"]["private_out_sha256"],
            "public_out_sha256": auth_out["letterbox"]["public_out_sha256"],
            "recheck_out_sha256": auth_out["letterbox"]["recheck_out_sha256"],
            "recheck_choice": auth_out["letterbox"]["recheck_choice"],
            "safe_projection": auth_out["letterbox"]["safe_projection"],
        },
        "recheck_choice": recheck_choice,
    }

    # Strict leak audits BEFORE writing any file to Git or printing anything to stdout
    lk_bundle = rev_scorer.audit_no_secret_leaks(_mask_hex40(bundle), truth_doc)
    lk_rc = rev_scorer.audit_no_secret_leaks(_mask_hex40(recheck_choice), truth_doc)
    raw_json_bundle = json.dumps(bundle)
    master_seed = str(seed_doc["master_seed_hex"])
    seed_hit = (master_seed in raw_json_bundle) or (master_seed[:16] in raw_json_bundle)
    if not (lk_bundle["passed"] and lk_rc["passed"] and not seed_hit):
        raise RuntimeError(f"Leak audit failed! bundle={lk_bundle}, rc={lk_rc}, seed_hit={seed_hit}")

    recheck_choice["redaction_audit"] = lk_rc
    bundle["redaction_audit"] = lk_bundle

    rc_path = HERE / "recheck-choice.json"
    bundle_path = HERE / "primary-scored-bundle.json"
    rc_path.write_text(json.dumps(recheck_choice, indent=2) + "\n", encoding="utf-8")
    bundle_path.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")

    # Print ONLY a compact redacted digest to stdout (full bundle is written cleanly to disk)
    digest_out = {
        "integrity_all_ok": (
            all(integrity["sources_verified"].values())
            and integrity["sealed_cohort_rehash"]["oracle_full_passed"]
            and integrity["sealed_cohort_rehash"]["live_freeze_sha_matches_committed"]
            and integrity["primary_stream_verified"]["primary_jsonl_sha256_exact"]
            and integrity["primary_stream_verified"]["exact_6_plus_48_layout"]
            and integrity["primary_stream_verified"]["all_48_unique_page_ckpt_arm_present"]
            and integrity["primary_stream_verified"]["per_segment_9_row_sha256_all_exact"]
            and integrity["primary_stream_verified"]["row_integrity_errors_count"] == 0
        ),
        "coord_cross_check_ok": (
            coord_check["audit_traces_matches_native_parity_json"]
            and coord_check["primary_jsonl_matches_native_costs_json"]
            and coord_check["all_12_unit_checkpoints_controls_pass"]
        ),
        "bg_commit_matched_format": integrity["sealed_cohort_rehash"]["coord_bg_commitment_matched_format"],
        "unmodified_rev_recorded": unmod["primary_page_arms_recorded"],
        "reconciled_rev_recorded": rev_safe["primary_page_arms_recorded"],
        "recheck_choice_summary": {
            "page_id": recheck_choice["page_id"],
            "unit": recheck_choice["selected_unit"],
            "priority": recheck_choice["priority"],
            "reason": recheck_choice["reason"],
            "author_nd": auth_out["native-draw"]["recheck_choice"],
            "author_lb": auth_out["letterbox"]["recheck_choice"],
        },
        "redaction_audit": lk_bundle,
    }
    print(json.dumps(digest_out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
