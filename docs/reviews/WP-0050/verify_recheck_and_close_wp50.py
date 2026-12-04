"""WP-0050 final non-author verification: second-route metadata-only primary recomputation,
independent 8-arm recheck verification (reviewer + author + coordinator proof), and
complete integrity audit against coordinator cut f9f6935a and author /001 dc06a8f4.

Role: eld-rd-reviewer (Gemini 4 Neon, extra-high effort requested; non-author custodian).
Mode: Strictly offline CPU (`CUDA_VISIBLE_DEVICES=-1`; zero GPU/torch/model runs).
Redaction: All fresh raw text, source literals, actual coordinates, family names, seeds,
and private images stay strictly local; public JSON is audited for zero leaks before write.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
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
FINAL_PUBLIC = REVIEW_INPUTS / "final-public-evidence"
PUBLISHED_AUTHOR = REVIEW_INPUTS / "published-author"
RECHECK_RAW = PRIVATE_WP50 / "native-runs" / "recheck-01" / "unit" / "raw.jsonl"
RECHECK_UNIT = PRIVATE_WP50 / "native-runs" / "recheck-01" / "unit" / "unit.json"
RECHECK_PLAN = PRIVATE_WP50 / "native-runs" / "recheck-01" / "unit" / "plan.json"
NATIVE_TREE = Path(r"C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w050-native")
PRIVATE_OUT_DIR = PRIVATE_WP50 / "review" / "final-verification"
Q0_PYTHON = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "venv" / "Scripts" / "python.exe"

# Pinned immutable commits
BASE_COMMIT = "597c007f9d54a3dbd41a45d6426b8838542a39fa"
RESERVATION = "ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0"
REVIEW_FREEZE_COMMIT = "5e9272788d20163b94c542e9ededb5c71be5ade3"
READINESS_COMMIT = "bde7c08164252c6d6c1fe2650993b84846711d95"
PRIMARY_SCORING_COMMIT = "f031236ac40b608f82ba5c92728f294d70d67080"
AUTHOR_CANDIDATE_COMMIT = "6ad9c0d1eba8a40d7b0951054eb52c4eba640068"
AUTHOR_RESPONSE_COMMIT = "94be6b90c0a139ede870922a3f8229e00cbcb1ac"
AUTHOR_REPORT_COMMIT = "dc06a8f4bec71627dbbb91aa87fc8765783be202"
COORD_PRIMARY_FREEZE_COMMIT = "cc1395bebf0fe049e74a407676206d24d2b86503"
COORD_FINAL_CUT_COMMIT = "f9f6935a6cb597653a8312c7150664907730c3b6"

EXPECTED_PRIMARY_SHA = "2c254c454a75b88460bac8294ad9adbfd51e17b57d91c42b28606ec397dbff3c"
EXPECTED_RECHECK_SHA = "5e20b118a5d7e6471cfb7bb1aa3743a8669480a3c2cfb0d9480903b1fa074e41"
EXPECTED_FITTED_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"
EXPECTED_RECHECK_PAGE = "p50_2e29a8fac1e4"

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


def check_deliveries_and_sources() -> dict[str, Any]:
    """Verify final coordinator cut f9f6935a, author /001 dc06a8f4, frozen sources, and private files."""
    fp_manifest = json.loads((FINAL_PUBLIC / "manifest.json").read_text(encoding="utf-8"))
    fp_mismatches = []
    for rel, info in fp_manifest["files"].items():
        disk_b = (FINAL_PUBLIC / rel).read_bytes()
        git_b = git_out(["show", f"{COORD_FINAL_CUT_COMMIT}:{rel}"])
        if sha256_bytes(disk_b) != info["sha256"] or disk_b != git_b:
            fp_mismatches.append(rel)

    pa_manifest = json.loads((PUBLISHED_AUTHOR / "manifest.json").read_text(encoding="utf-8"))
    pa_mismatches = []
    for rel, info in pa_manifest["files"].items():
        disk_b = (PUBLISHED_AUTHOR / rel).read_bytes()
        git_b = git_out(["show", f"{AUTHOR_REPORT_COMMIT}:{rel}"])
        if sha256_bytes(disk_b) != info["sha256"] or disk_b != git_b:
            pa_mismatches.append(rel)

    # Verify all 12 prior reviewer files at HEAD == f031236a
    rev_prior_files = [
        "oracle_verifier.py", "wp50_scorer.py", "test_wp50_controls.py",
        "sealed-commitments.json", "preregistration-and-math.md",
        "readiness.md", "verify_readiness_cpu.py", "readiness-cpu-checks.json",
        "score_primary_wp50.py", "primary-scored-bundle.json",
        "recheck-choice.json", "primary-scoring-summary.md",
    ]
    rev_all_exact = all(
        (HERE / f).read_bytes().replace(b"\r\n", b"\n") == git_out(["show", f"{PRIMARY_SCORING_COMMIT}:docs/reviews/WP-0050/{f}"])
        for f in rev_prior_files
    )

    # Check coordinator recheck-choice.json reviewer_original_choice_sha256 (CRLF disk vs LF git blob)
    coord_rc = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/recheck-choice.json").read_text(encoding="utf-8"))
    rc_disk_sha = sha256_file(HERE / "recheck-choice.json")
    rc_git_sha = sha256_bytes(git_out(["show", f"{PRIMARY_SCORING_COMMIT}:docs/reviews/WP-0050/recheck-choice.json"]))

    # Verify sealed oracle & primary/recheck raw files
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
    prim_sha = sha256_file(PRIMARY_LOCKED / "primary.jsonl")
    rc_raw_sha = sha256_file(RECHECK_RAW)
    rc_ret = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/returns/recheck-01.json").read_text(encoding="utf-8"))

    # Verify native checkout untouched
    native_head = git_out(["rev-parse", "HEAD"], cwd=NATIVE_TREE).decode().strip()
    native_clean = git_out(["status", "--porcelain"], cwd=NATIVE_TREE).decode().strip() == ""

    return {
        "final_public_files_count": len(fp_manifest["files"]),
        "final_public_matches_git_f9f6935a": len(fp_mismatches) == 0,
        "published_author_files_count": len(pa_manifest["files"]),
        "published_author_matches_git_dc06a8f4": len(pa_mismatches) == 0,
        "author_001_report_sha256": pa_manifest["files"]["docs/agent-reports/eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md"]["sha256"],
        "prior_12_reviewer_files_match_f031236a": rev_all_exact,
        "w050_native_head_exact": native_head == AUTHOR_CANDIDATE_COMMIT,
        "w050_native_clean": native_clean,
        "recheck_choice_disk_sha256": rc_disk_sha,
        "recheck_choice_git_lf_sha256": rc_git_sha,
        "coord_recheck_choice_recorded_sha256": coord_rc["reviewer_original_choice_sha256"],
        "coord_recorded_sha_matches_disk_crlf": coord_rc["reviewer_original_choice_sha256"] == rc_disk_sha,
        "oracle_passed": res_full["passed"],
        "oracle_verified_regions": res_full["total_proof_items_verified"],
        "oracle_canonical_sha_matches_mark_verification": rev_scorer.canon_hash(res_full) == "c0bb7bfc973a9339010863205661e9fdff13d384d490534cbdce4d7ec4f3bbaa",
        "primary_jsonl_sha256": prim_sha,
        "primary_jsonl_sha_exact": prim_sha == EXPECTED_PRIMARY_SHA,
        "recheck_raw_jsonl_sha256": rc_raw_sha,
        "recheck_raw_jsonl_sha_exact": rc_raw_sha == EXPECTED_RECHECK_SHA and rc_raw_sha == rc_ret["private_native_file_digests"]["raw.jsonl"],
        "recheck_unit_json_sha_exact": sha256_file(RECHECK_UNIT) == rc_ret["private_native_file_digests"]["unit.json"],
        "recheck_plan_json_sha_exact": sha256_file(RECHECK_PLAN) == rc_ret["private_native_file_digests"]["plan.json"],
        "recheck_raw_bytes": RECHECK_RAW.stat().st_size,
        "recheck_raw_lines": len([ln for ln in RECHECK_RAW.read_bytes().splitlines() if ln.strip()]),
    }


def run_unmodified_frozen_cli_recheck() -> dict[str, Any]:
    """Re-verify unmodified frozen wp50_scorer.py preserves its original 0/48 primary role dispatch."""
    PRIVATE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    priv_out = PRIVATE_OUT_DIR / "rev_unmodified_rerun_private.json"
    safe_out = PRIVATE_OUT_DIR / "rev_unmodified_rerun_safe.json"
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    p = subprocess.run(
        [
            str(Q0_PYTHON), "-B", "-s", str(HERE / "wp50_scorer.py"), "score",
            "--input-dir", str(SEALED_DIR / "input"),
            "--truth", str(SEALED_DIR / "truth.json"),
            "--raw", str(PRIMARY_LOCKED / "primary.jsonl"),
            "--expected-fitted-sha256", EXPECTED_FITTED_SHA,
            "--primary-freeze-sha256", EXPECTED_PRIMARY_SHA,
            "--private-out", str(priv_out),
            "--safe-out", str(safe_out),
        ],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    safe = json.loads(safe_out.read_text(encoding="utf-8"))
    return {
        "exit_code": p.returncode,
        "valid_without_schema_errors": safe["valid_without_schema_errors"],
        "primary_page_arms_recorded": safe["primary_page_arms_recorded"],
        "preserved_warmups_count": safe["preserved_warmups_count"],
        "preserved_non_primary_counts": safe["preserved_non_primary_counts"],
        "matches_turn3_unmodified_safe_sha": sha256_file(safe_out) == "7979c0721e7662a5cb2025ab498b9d0e2e6875707a0d1d0dc74543b1baac2dcd",
        "safe_out_sha256": sha256_file(safe_out),
    }


def recompute_primary_via_second_metadata_schedule_route() -> dict[str, Any]:
    """Second independent route: select primary rows strictly from pre-frozen admission-freeze.json
    and primary-freeze.json schedule metadata, then call ONLY unchanged frozen wp50_scorer field/summary
    functions directly (zero monkey-patching of classify_record_role). Prove 100% equivalence to both
    Turn 3 reconciled primary-scored-bundle.json and coordinator paired-field-audit.json / phase-partition-check.json.
    """
    adm = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/admission-freeze.json").read_text(encoding="utf-8"))
    pf = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/primary-freeze.json").read_text(encoding="utf-8"))
    coord_part = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/phase-partition-check.json").read_text(encoding="utf-8"))
    coord_audit = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/paired-field-audit.json").read_text(encoding="utf-8"))
    turn3_bundle = json.loads((HERE / "primary-scored-bundle.json").read_text(encoding="utf-8"))

    pages_doc = json.loads((SEALED_DIR / "input/pages.json").read_text(encoding="utf-8"))
    truth_doc = json.loads((SEALED_DIR / "truth.json").read_text(encoding="utf-8"))
    page_order = [p["id"] for p in pages_doc["pages"]]

    # Split primary.jsonl strictly into 6 exact 9-row segments matching primary-freeze.json raw_sha256
    raw_lines = (PRIMARY_LOCKED / "primary.jsonl").read_bytes().splitlines(keepends=True)
    assert len(raw_lines) == 54, f"Expected 54 lines, got {len(raw_lines)}"

    plans_by_unit = {u["unit"]: u for u in adm["study_family_units"]}
    primary_rows: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    warmup_count = 0
    primary_count = 0
    unmodified_role_counts: dict[str, int] = {}

    for seg_idx, seg in enumerate(pf["order"]):
        seg_bytes = raw_lines[seg_idx * 9 : (seg_idx + 1) * 9]
        assert sha256_bytes(b"".join(seg_bytes)) == seg["raw_sha256"], f"Segment SHA mismatch {seg['unit']}"
        plan = plans_by_unit[seg["unit"]]
        for i, line_b in enumerate(seg_bytes):
            rec = json.loads(line_b.decode("utf-8"))
            assert not rev_scorer.validate_raw_record_integrity(rec, seg_idx * 9 + i + 1)
            unmod_role = rev_scorer.classify_record_role(rec)
            unmodified_role_counts[unmod_role] = unmodified_role_counts.get(unmod_role, 0) + 1
            if i == 0:
                assert rec["warm"] is False and rec["label"] == "warmup" and rec["page_id"] == "T2-p0"
                warmup_count += 1
            else:
                sched = plan["ordered_conditions"][i - 1]
                exp_ck = "theta0-stock" if sched["checkpoint"] == "theta0" else "fitted"
                assert rec["page_id"] == plan["page_id"] == seg["page_id"]
                assert rec["image_sha256"] == plan["image_sha256"] == seg["image_sha256"]
                assert rec["checkpoint"] == exp_ck and rec["arm"] == sched["arm"]
                assert rec["schedule_position"] == sched["position"]
                assert rec["phase"] == "wp50-primary" and rec["label"] == "P" and rec["warm"] is True
                if exp_ck == "fitted":
                    assert rec["checkpoint_sha256"] == EXPECTED_FITTED_SHA
                else:
                    assert rec["checkpoint_sha256"] is None
                primary_rows.setdefault((exp_ck, sched["arm"]), {})[plan["page_id"]] = rec
                primary_count += 1

    # Directly invoke unchanged frozen wp50_scorer field & aggregation functions (no classify_record_role patch!)
    eval_by_ckpt_arm: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    arm_summaries: dict[str, dict[str, Any]] = {}
    for ck in rev_scorer.CHECKPOINTS:
        for arm in rev_scorer.ALL_ARMS:
            emap = {pid: rev_scorer.evaluate_page_arm(primary_rows[(ck, arm)][pid], truth_doc["pages"][pid]) for pid in page_order}
            eval_by_ckpt_arm[(ck, arm)] = emap
            arm_summaries[f"{ck}::{arm}"] = rev_scorer.summarize_single_arm(ck, arm, emap, page_order)

    parity = {
        ck: rev_scorer.verify_checkpoint_three_way_parity(
            ck,
            primary_rows[(ck, "stock")],
            primary_rows[(ck, "observe")],
            primary_rows[(ck, "duplicate")],
            page_order,
        )
        for ck in rev_scorer.CHECKPOINTS
    }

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
    for cname, ka, kb in contrast_specs:
        c = rev_scorer.summarize_paired_contrast(cname, eval_by_ckpt_arm[ka], eval_by_ckpt_arm[kb], page_order)
        if cname == "theta0_duplicate_vs_repeat":
            c["admissible"] = parity["theta0-stock"]["repeat_efficacy_admissible"]
        elif cname in ("fitted_duplicate_vs_repeat", "theta0_stock_vs_fitted_repeat"):
            c["admissible"] = parity["fitted"]["repeat_efficacy_admissible"]
        else:
            c["admissible"] = True
        contrasts[cname] = c

    recheck_sel = rev_scorer.select_recheck_page(eval_by_ckpt_arm, page_order, primary_freeze_sha256=EXPECTED_PRIMARY_SHA)

    # Assert 100% exact equality against Turn 3 reconciled safe outputs
    t3_rev = turn3_bundle["reviewer_reconciled_safe"]
    arms_identical = arm_summaries == t3_rev["arms"]
    parity_identical = parity == t3_rev["parity"]
    contrasts_identical = contrasts == t3_rev["contrasts"]
    recheck_sel_identical = recheck_sel == t3_rev["recheck_selection"]

    # Cross-check against coordinator phase-partition-check.json & paired-field-audit.json
    part_matches_coord = (
        unmodified_role_counts == coord_part["pre_outcome_scorer_roles"]
        and {"warmup": warmup_count, "primary": primary_count} == coord_part["independent_assignment_from_pre_run_schedule"]
        and (warmup_count + primary_count) == coord_part["rows_checked"]
    )
    paired_audit_matches = True
    for ck in rev_scorer.CHECKPOINTS:
        for arm in rev_scorer.ALL_ARMS:
            ca = coord_audit["conditions"][f"{ck}/{arm}"]
            ra = arm_summaries[f"{ck}::{arm}"]
            if ca["stops"] != ra["termination_counts"].get("clean_native_stop", 0):
                paired_audit_matches = False
            if ca["known_wrong_owner_selections"] != ra["wrong_owner_selected_binds"]:
                paired_audit_matches = False
            if {k: v for k, v in ra["wp49_counts"].items() if v > 0} != ca["selector"]:
                paired_audit_matches = False
            if ra["located_value_counts"] != ca["literal_at_value"]:
                paired_audit_matches = False
            if ra["end_to_end_located_counts"] != ca["selected_evidence"]:
                paired_audit_matches = False

    # Also verify coordinator verify_partition.py reproduces phase-partition-check.json
    vp_mod = load_module_from("coord_verify_partition", FINAL_PUBLIC / "docs/coordination/WP-0050/verify_partition.py")
    vp_live = vp_mod.verify(FINAL_PUBLIC / "docs/coordination/WP-0050", HERE)
    coord_verify_partition_reproduced = (vp_live == coord_part)

    return {
        "schedule_selected_warmups": warmup_count,
        "schedule_selected_primary": primary_count,
        "unmodified_frozen_role_counts": unmodified_role_counts,
        "exact_match_to_coord_phase_partition_check": part_matches_coord,
        "coord_verify_partition_live_reproduced": coord_verify_partition_reproduced,
        "arms_100pct_identical_to_turn3_reconciled": arms_identical,
        "parity_100pct_identical_to_turn3_reconciled": parity_identical,
        "contrasts_100pct_identical_to_turn3_reconciled": contrasts_identical,
        "recheck_selection_100pct_identical_to_turn3_reconciled": recheck_sel_identical,
        "conditions_100pct_match_coord_paired_field_audit": paired_audit_matches,
        "second_route_arms_sha256": rev_scorer.canon_hash(arm_summaries),
        "second_route_contrasts_sha256": rev_scorer.canon_hash(contrasts),
        "second_route_parity_sha256": rev_scorer.canon_hash(parity),
        "second_route_recheck_selection_sha256": rev_scorer.canon_hash(recheck_sel),
    }


def verify_8arm_recheck_all_routes() -> dict[str, Any]:
    """Compare separate recheck-01 (p50_2e29a8fac1e4 / U1) across all 8 arms using:
      1) Frozen reviewer wp50_scorer.compare_recheck_8arms (+ full selected records, v1_0, 17-item inventory, box-jitter check)
      2) Frozen author located.py compare-recheck (isolated subprocess, native-draw + letterbox)
      3) Coordinator verify_recheck.py & recheck-comparison.json + audit_traces.py on recheck-01
    Never adds recheck to primary denominators (`primary_denominator_increment == 0`).
    """
    truth_doc = json.loads((SEALED_DIR / "truth.json").read_text(encoding="utf-8"))
    rc_choice = json.loads((HERE / "recheck-choice.json").read_text(encoding="utf-8"))
    rc_pid = rc_choice["page_id"]
    assert rc_pid == EXPECTED_RECHECK_PAGE
    page_truth = truth_doc["pages"][rc_pid]

    prim_raw = [json.loads(ln) for ln in (PRIMARY_LOCKED / "primary.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    rc_raw = [json.loads(ln) for ln in RECHECK_RAW.read_text(encoding="utf-8").splitlines() if ln.strip()]

    # Validate every recheck row
    rc_errs = []
    for idx, r in enumerate(rc_raw, start=1):
        rc_errs.extend(rev_scorer.validate_raw_record_integrity(r, idx))

    rc_warmups = [r for r in rc_raw if r.get("warm") is False or r.get("label") == "warmup"]
    rc_measured = [r for r in rc_raw if r.get("label") == "RC" and r.get("phase") == "wp50-recheck" and r.get("warm") is True]
    assert len(rc_warmups) == 1 and len(rc_measured) == 8 and len(rc_errs) == 0
    assert {r["page_id"] for r in rc_measured} == {rc_pid}

    prim_u1 = {(r["checkpoint"], r["arm"]): r for r in prim_raw if r.get("label") == "P" and r.get("page_id") == rc_pid}
    rc_u1 = {(r["checkpoint"], r["arm"]): r for r in rc_measured}
    assert len(prim_u1) == 8 and set(prim_u1.keys()) == set(rc_u1.keys())

    # 1. Frozen reviewer wp50_scorer.compare_recheck_8arms
    rev_cmp = rev_scorer.compare_recheck_8arms(rc_pid, page_truth, prim_u1, rc_u1)

    # Extra deep verification per arm: full selected records (including branch0/h/h0/h1/raw0/raw1/deciding),
    # v1_0 codes, 17-item content inventory, selector/checkpoint/image equality, and wall deltas
    deep_arms = []
    all_full_selected_records_equal = True
    all_v1_0_equal = True
    all_items_17_equal = True
    all_meta_equal = True
    for ck in rev_scorer.CHECKPOINTS:
        for arm in rev_scorer.ALL_ARMS:
            pr, rr = prim_u1[(ck, arm)], rc_u1[(ck, arm)]
            pe = rev_scorer.evaluate_page_arm(pr, page_truth)
            re_ = rev_scorer.evaluate_page_arm(rr, page_truth)
            meta_eq = all(
                pr.get(k) == rr.get(k)
                for k in ("image_sha256", "checkpoint_sha256", "selector", "status", "finish_reason", "n_tokens", "model_forward_calls", "final_block_calls")
            )
            if not meta_eq:
                all_meta_equal = False

            # v1_0 check
            v10_p = rev_scorer.wp49_v1_0.extract_fields(pr["raw_text"])
            v10_r = rev_scorer.wp49_v1_0.extract_fields(rr["raw_text"])
            v10_eq = all(v10_p[f]["decision"] == v10_r[f]["decision"] and v10_p[f]["extracted"] == v10_r[f]["extracted"] for f in rev_scorer.TARGET_FIELDS)
            if not v10_eq:
                all_v1_0_equal = False

            items_eq = pe["content_all"] == re_["content_all"]
            if not items_eq:
                all_items_17_equal = False

            full_sel_eq: bool | None = None
            n_sel_p = n_sel_r = None
            if arm != "stock":
                sp = (pr.get("depth") or {}).get("selected") or []
                sr = (rr.get("depth") or {}).get("selected") or []
                n_sel_p, n_sel_r = len(sp), len(sr)
                full_sel_eq = (len(sp) > 0 and sp == sr)
                if not full_sel_eq:
                    all_full_selected_records_equal = False

            deep_arms.append({
                "checkpoint": ck,
                "arm": arm,
                "meta_and_calls_equal": meta_eq,
                "v1_0_identical": v10_eq,
                "content_17_items_identical": items_eq,
                "full_selected_records_equal": full_sel_eq,
                "n_selected_primary": n_sel_p,
                "n_selected_recheck": n_sel_r,
                "wall_primary_s": round(pr["wall_s"], 4),
                "wall_recheck_s": round(rr["wall_s"], 4),
                "wall_delta_recheck_minus_primary_s": round(rr["wall_s"] - pr["wall_s"], 4),
                "ref_e2e_and_loc": [re_["fields"]["Reference"]["wp49_outcome"], re_["fields"]["Reference"]["end_to_end_located_outcome"], re_["fields"]["Reference"]["located_value_status"]],
                "amt_e2e_and_loc": [re_["fields"]["Amount"]["wp49_outcome"], re_["fields"]["Amount"]["end_to_end_located_outcome"], re_["fields"]["Amount"]["located_value_status"]],
            })

    # Verify standalone recheck-01 parity (audit_traces + wp50_scorer three-way parity)
    audit_mod = load_module_from("coord_audit_traces_rc", FINAL_PUBLIC / "docs/coordination/WP-0050/audit_traces.py")
    rc_audit = audit_mod.audit(RECHECK_RAW, "RC")
    rc_rev_parity = {
        ck: rev_scorer.verify_checkpoint_three_way_parity(
            ck,
            {rc_pid: rc_u1[(ck, "stock")]},
            {rc_pid: rc_u1[(ck, "observe")]},
            {rc_pid: rc_u1[(ck, "duplicate")]},
            [rc_pid],
        )
        for ck in rev_scorer.CHECKPOINTS
    }

    # Verify exact reproduction of the 2-token fitted dup->rep normalized 0..999 box shift on U1
    f_du_toks = rc_u1[("fitted", "duplicate")]["token_ids"]
    f_re_toks = rc_u1[("fitted", "repeat")]["token_ids"]
    rc_diff_pos = [i for i in range(min(len(f_du_toks), len(f_re_toks))) if f_du_toks[i] != f_re_toks[i]]
    p_du_toks = prim_u1[("fitted", "duplicate")]["token_ids"]
    p_re_toks = prim_u1[("fitted", "repeat")]["token_ids"]
    prim_diff_pos = [i for i in range(min(len(p_du_toks), len(p_re_toks))) if p_du_toks[i] != p_re_toks[i]]

    w, h = int(page_truth["width"]), int(page_truth["height"])
    pb_du = rev_scorer.parse_emitted_blocks(rc_u1[("fitted", "duplicate")]["raw_text"], w, h)["blocks"]
    pb_re = rev_scorer.parse_emitted_blocks(rc_u1[("fitted", "repeat")]["raw_text"], w, h)["blocks"]
    rc_changed_blocks = [
        {
            "block_index": idx,
            "box_norm_changed": pb_du[idx]["box_norm"] != pb_re[idx]["box_norm"],
            "box_norm_l1_delta_in_0_999_units": sum(abs(a - b) for a, b in zip(pb_du[idx]["box_norm"], pb_re[idx]["box_norm"])),
            "body_text_changed": pb_du[idx]["content"] != pb_re[idx]["content"],
        }
        for idx in range(len(pb_du))
        if pb_du[idx]["box_norm"] != pb_re[idx]["box_norm"] or pb_du[idx]["content"] != pb_re[idx]["content"]
    ]

    # 2. Frozen author located.py compare-recheck (isolated subprocess)
    PRIVATE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    auth_rc_out = PRIVATE_OUT_DIR / "auth_recheck_compare.json"
    if auth_rc_out.exists():
        auth_rc_out.unlink()
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    p_auth = subprocess.run(
        [
            str(Q0_PYTHON), "-B", "-s", "docs/research/WP-0050/located.py", "compare-recheck",
            "--primary", str(PRIMARY_LOCKED / "primary.jsonl"),
            "--recheck", str(RECHECK_RAW),
            "--truth", str(SEALED_DIR / "truth.json"),
            "--out", str(auth_rc_out),
        ],
        cwd=str(NATIVE_TREE),
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if p_auth.returncode != 0:
        raise RuntimeError(f"Author located.py compare-recheck failed: {p_auth.stdout}\n{p_auth.stderr}")
    auth_rc_json = json.loads(auth_rc_out.read_text(encoding="utf-8"))

    # 3. Coordinator verify_recheck.py live reproduction vs committed recheck-comparison.json
    vr_mod = load_module_from("coord_verify_recheck", FINAL_PUBLIC / "docs/coordination/WP-0050/verify_recheck.py")
    p_u1_only = {k: v for k, v in vr_mod.rows(PRIMARY_LOCKED / "primary.jsonl", "P").items() if k[0] == rc_pid}
    r_u1_only = vr_mod.rows(RECHECK_RAW, "RC")
    coord_vr_live = vr_mod.compare(p_u1_only, r_u1_only)
    coord_vr_committed = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/recheck-comparison.json").read_text(encoding="utf-8"))

    # Recheck unit load & warmup metadata
    rc_unit_json = json.loads(RECHECK_UNIT.read_text(encoding="utf-8"))
    rc_warm = rc_warmups[0]

    return {
        "recheck_page_id": rc_pid,
        "recheck_unit_ordinal": 1,
        "primary_denominator_increment": 0,
        "recheck_row_integrity_errors": len(rc_errs),
        "recheck_cold_load_s": round(rc_unit_json["worker"]["load"]["cold_load_s"], 4),
        "recheck_excluded_warmup": {
            "page_id": rc_warm["page_id"],
            "status": rc_warm["status"],
            "finish_reason": rc_warm["finish_reason"],
            "n_tokens": rc_warm["n_tokens"],
            "wall_s": round(rc_warm["wall_s"], 4),
        },
        "reviewer_compare_recheck_8arms": rev_cmp,
        "reviewer_deep_checks": {
            "all_8_meta_and_calls_equal": all_meta_equal,
            "all_8_v1_0_equal": all_v1_0_equal,
            "all_8_content_17_items_equal": all_items_17_equal,
            "all_6_controller_full_selected_records_equal": all_full_selected_records_equal,
            "per_arm": deep_arms,
        },
        "recheck_standalone_parity": {
            "coord_audit_traces_both_pass": all(rc_audit[ck]["controls_pass"] for ck in ("theta0-stock", "fitted")),
            "reviewer_three_way_parity_both_pass": all(rc_rev_parity[ck]["repeat_efficacy_admissible"] for ck in ("theta0-stock", "fitted")),
            "coord_audit_traces": rc_audit,
        },
        "fitted_dup_vs_rep_box_shift_reproduction": {
            "primary_diff_token_positions": prim_diff_pos,
            "recheck_diff_token_positions": rc_diff_pos,
            "diff_positions_exact_match": prim_diff_pos == rc_diff_pos,
            "recheck_changed_blocks": rc_changed_blocks,
            "note_units": "Normalized native 0..999 coordinate integers (not input raster pixels; 1 unit = W/999 or H/999 source pixels).",
        },
        "author_located_compare_recheck": {
            "exit_code": p_auth.returncode,
            "output_sha256": sha256_file(auth_rc_out),
            "all_8_tokens_equal": all(v["tokens_equal"] for v in auth_rc_json.values()),
            "all_8_text_equal": all(v["text_equal"] for v in auth_rc_json.values()),
            "all_8_status_equal": all(v["status_equal"] for v in auth_rc_json.values()),
            "all_8_committed_state_equal": all(v["committed_state_equal"] for v in auth_rc_json.values()),
            "all_8_codes_equal": all(v["codes_equal"] for v in auth_rc_json.values()),
            "arms": auth_rc_json,
        },
        "coord_verify_recheck_cross_check": {
            "live_matches_committed_recheck_comparison_json": coord_vr_live == coord_vr_committed,
            "committed_primary_denominator_increment": coord_vr_committed["primary_denominator_increment"],
            "all_8_complete_observed_output_match": all(v["complete_observed_output_match"] for v in coord_vr_committed["arms"].values()),
            "all_6_controller_selected_records_equal": all(
                v["all_observed_selected_records_equal"] and v["cumulative_committed_hash_equal"]
                for k, v in coord_vr_committed["arms"].items()
                if not k.endswith("/stock")
            ),
        },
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

    deliveries = check_deliveries_and_sources()
    unmod = run_unmodified_frozen_cli_recheck()
    second_route = recompute_primary_via_second_metadata_schedule_route()
    recheck_ver = verify_8arm_recheck_all_routes()

    # Re-verify author located.py analyze on primary.jsonl matches Turn 3 hashes
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    auth_rerun_matches = {}
    t3_bundle = json.loads((HERE / "primary-scored-bundle.json").read_text(encoding="utf-8"))
    for conv, bkey in (("native-draw", "author_route_native_draw"), ("letterbox", "author_route_letterbox")):
        tag = conv.replace("-", "_")
        pp = PRIVATE_OUT_DIR / f"auth_rerun_{tag}_priv.json"
        pu = PRIVATE_OUT_DIR / f"auth_rerun_{tag}_pub.json"
        pr = PRIVATE_OUT_DIR / f"auth_rerun_{tag}_rc.json"
        for p in (pp, pu, pr):
            if p.exists():
                p.unlink()
        proc = subprocess.run(
            [
                str(Q0_PYTHON), "-B", "-s", "docs/research/WP-0050/located.py", "analyze",
                "--rows", str(PRIMARY_LOCKED / "primary.jsonl"),
                "--truth", str(SEALED_DIR / "truth.json"),
                "--pages-json", str(SEALED_DIR / "input/pages.json"),
                "--label", "P", "--convention", conv,
                "--out-private", str(pp), "--out-public", str(pu), "--recheck-choice", str(pr),
            ],
            cwd=str(NATIVE_TREE), env=env, capture_output=True, text=True, timeout=120,
        )
        assert proc.returncode == 0
        auth_rerun_matches[conv] = {
            "private_sha_matches_turn3": sha256_file(pp) == t3_bundle[bkey]["private_out_sha256"],
            "public_sha_matches_turn3": sha256_file(pu) == t3_bundle[bkey]["public_out_sha256"],
            "recheck_sha_matches_turn3": sha256_file(pr) == t3_bundle[bkey]["recheck_out_sha256"],
        }

    # Verify final resource-return.json cumulative accounting
    res_ret = json.loads((FINAL_PUBLIC / "docs/coordination/WP-0050/resource-return.json").read_text(encoding="utf-8"))
    ret_dir = FINAL_PUBLIC / "docs/coordination/WP-0050/returns"
    ret_files = sorted(ret_dir.glob("*.json"))
    ret_loaded = [json.loads(p.read_text(encoding="utf-8")) for p in ret_files]
    resource_audit = {
        "return_files_count": len(ret_files),
        "sum_charged_starts": sum(r["charged_starts"] for r in ret_loaded),
        "matches_resource_return_charged_starts": sum(r["charged_starts"] for r in ret_loaded) == res_ret["charged_starts"] == 81,
        "sum_completed_rows": sum(r["observed_complete_native_rows"] for r in ret_loaded),
        "matches_resource_return_completed_rows": sum(r["observed_complete_native_rows"] for r in ret_loaded) == res_ret["total_completed_native_rows"] == 72,
        "sum_outer_wall_s": round(sum(r["outer_wall_s"] for r in ret_loaded), 3),
        "matches_resource_return_outer_wall_s": abs(sum(r["outer_wall_s"] for r in ret_loaded) - res_ret["outer_supervised_seconds"]) < 1e-6,
        "within_packet_ceilings": res_ret["charged_starts"] <= 84 and res_ret["outer_supervised_seconds"] <= 14400,
        "pre_and_post_fingerprint_values_equal": res_ret["pre_and_post_fingerprint_values_equal"],
        "serial_observed_intervals": res_ret["serial_observed_intervals"],
    }

    evidence = {
        "schema": "wp50-recheck-and-close-evidence/1",
        "reviewer_role": "eld-rd-reviewer",
        "reviewer_session": "60f9463a-2a09-4ba6-8408-5d683b4e1924",
        "commits": {
            "base": BASE_COMMIT,
            "reservation": RESERVATION,
            "reviewer_first_freeze": REVIEW_FREEZE_COMMIT,
            "reviewer_readiness": READINESS_COMMIT,
            "reviewer_primary_scoring": PRIMARY_SCORING_COMMIT,
            "author_candidate": AUTHOR_CANDIDATE_COMMIT,
            "author_response": AUTHOR_RESPONSE_COMMIT,
            "author_canonical_001": AUTHOR_REPORT_COMMIT,
            "coord_primary_freeze": COORD_PRIMARY_FREEZE_COMMIT,
            "coord_final_evidence_cut": COORD_FINAL_CUT_COMMIT,
        },
        "deliveries_and_sources": deliveries,
        "unmodified_frozen_scorer_rerun": unmod,
        "second_metadata_schedule_route": second_route,
        "author_comparator_rerun_matches_turn3": auth_rerun_matches,
        "recheck_8arm_verification": recheck_ver,
        "resource_return_audit": resource_audit,
    }

    # Strict leak audit before writing to Git or stdout
    lk = rev_scorer.audit_no_secret_leaks(_mask_hex40(evidence), truth_doc)
    raw_str = json.dumps(evidence)
    mseed = str(seed_doc["master_seed_hex"])
    seed_hit = (mseed in raw_str) or (mseed[:16] in raw_str)
    if not (lk["passed"] and not seed_hit):
        raise RuntimeError(f"Leak audit failed: lk={lk}, seed_hit={seed_hit}")
    evidence["redaction_audit"] = lk

    out_path = HERE / "recheck-and-close-evidence.json"
    out_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    # Compact redacted summary to stdout
    summary = {
        "all_deliveries_and_sources_ok": (
            deliveries["final_public_matches_git_f9f6935a"]
            and deliveries["published_author_matches_git_dc06a8f4"]
            and deliveries["prior_12_reviewer_files_match_f031236a"]
            and deliveries["w050_native_head_exact"]
            and deliveries["w050_native_clean"]
            and deliveries["oracle_passed"]
            and deliveries["oracle_canonical_sha_matches_mark_verification"]
            and deliveries["primary_jsonl_sha_exact"]
            and deliveries["recheck_raw_jsonl_sha_exact"]
            and deliveries["recheck_unit_json_sha_exact"]
            and deliveries["recheck_plan_json_sha_exact"]
        ),
        "coord_recorded_choice_sha_matches_disk_crlf": deliveries["coord_recorded_sha_matches_disk_crlf"],
        "unmodified_0_of_48_preserved": unmod["primary_page_arms_recorded"] == 0 and unmod["matches_turn3_unmodified_safe_sha"],
        "second_route_100pct_equivalent": (
            second_route["exact_match_to_coord_phase_partition_check"]
            and second_route["coord_verify_partition_live_reproduced"]
            and second_route["arms_100pct_identical_to_turn3_reconciled"]
            and second_route["parity_100pct_identical_to_turn3_reconciled"]
            and second_route["contrasts_100pct_identical_to_turn3_reconciled"]
            and second_route["recheck_selection_100pct_identical_to_turn3_reconciled"]
            and second_route["conditions_100pct_match_coord_paired_field_audit"]
        ),
        "author_comparator_rerun_all_exact": all(all(v.values()) for v in auth_rerun_matches.values()),
        "recheck_8arm_all_exact": (
            recheck_ver["reviewer_compare_recheck_8arms"]["all_8_arms_present"]
            and recheck_ver["reviewer_compare_recheck_8arms"]["all_8_token_sequences_equal"]
            and recheck_ver["reviewer_compare_recheck_8arms"]["all_8_codes_and_provenance_equal"]
            and recheck_ver["reviewer_compare_recheck_8arms"]["all_depth_selected_state_traces_equal"]
            and recheck_ver["reviewer_deep_checks"]["all_8_meta_and_calls_equal"]
            and recheck_ver["reviewer_deep_checks"]["all_8_v1_0_equal"]
            and recheck_ver["reviewer_deep_checks"]["all_8_content_17_items_equal"]
            and recheck_ver["reviewer_deep_checks"]["all_6_controller_full_selected_records_equal"]
            and recheck_ver["recheck_standalone_parity"]["coord_audit_traces_both_pass"]
            and recheck_ver["recheck_standalone_parity"]["reviewer_three_way_parity_both_pass"]
            and recheck_ver["fitted_dup_vs_rep_box_shift_reproduction"]["diff_positions_exact_match"]
            and recheck_ver["author_located_compare_recheck"]["all_8_tokens_equal"]
            and recheck_ver["author_located_compare_recheck"]["all_8_text_equal"]
            and recheck_ver["author_located_compare_recheck"]["all_8_status_equal"]
            and recheck_ver["author_located_compare_recheck"]["all_8_committed_state_equal"]
            and recheck_ver["author_located_compare_recheck"]["all_8_codes_equal"]
            and recheck_ver["coord_verify_recheck_cross_check"]["live_matches_committed_recheck_comparison_json"]
        ),
        "resource_return_all_exact": all(
            resource_audit[k]
            for k in (
                "matches_resource_return_charged_starts",
                "matches_resource_return_completed_rows",
                "matches_resource_return_outer_wall_s",
                "within_packet_ceilings",
                "pre_and_post_fingerprint_values_equal",
                "serial_observed_intervals",
            )
        ),
        "redaction_audit": lk,
    }
    print(json.dumps(summary, indent=2))
    assert all(v is True for k, v in summary.items() if k != "redaction_audit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
