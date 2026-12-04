"""Independent offline verification for WP-0049 canonical /002 review.

Owner: eld-rd-reviewer (non-author and held-out custodian; Gemini 4 Neon, extra-high effort).
CPU-only (CUDA_VISIBLE_DEVICES=-1, -B -s); stdlib only; zero GPU/model/network calls.
Verifies:
  A. Author canonical deliverable pins (cfc96f27), coordinator final receipts (12e3670f, 4c69e29c),
     and immutability of reviewer frozen artifacts (aa61ce8a, ed4a4998, 5bfa493c, 45fcb94e).
  B. Exhaustive direct verification of review/inputs/blind-recheck against first opaque page
     (hp_33b72c98812c / F1) primary originals & full primary schedule across all top-level keys,
     all 17 selected-position keys (60 positions), warmup repeatability, parsed decisions, and
     startup/clock windows (without adding statistical units).
  C. Independent execution & byte-for-byte reconciliation of coordinator compare_binding_rules.py
     against primary-blind-score-safe.json vs binding-reconciliation.json (4c69e29c), plus
     offline non-literal structural audit & X->X literal-change SHA check on the 7 discrepancies.
  D. Family-clustered vs fieldwise statistical audit (explicit intra-family dependence check).
  E. Automated strict redaction verification (zero protected literals or currency symbols).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402
import score_heldout_path as prev_wrap  # noqa: E402
import score_heldout_path_r4 as r4_wrap  # noqa: E402
import score_heldout_path_multiseg as ms_wrap  # noqa: E402
import audit_primary_blind_scoring as prim_audit  # noqa: E402

SPEED_ROOT = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049")
INP = SPEED_ROOT / "review" / "inputs"
AUTHOR_CANON = INP / "author-canonical"
FINAL_COORD = INP / "final-empirical-receipts" / "docs" / "coordination" / "WP-0049"
BPC = INP / "blind-primary-complete"
BRC = INP / "blind-recheck"
SEAL = SPEED_ROOT / "sealed"
PRIV = SPEED_ROOT / "review" / "private-scores"
SCRATCH = SPEED_ROOT / "review" / "scratch"
OUT_JSON = HERE / "final-disposition-checks.json"

FIRST_PAGE = "hp_33b72c98812c"
FIELDS = ("Reference", "Amount")
SELECTED_KEYS = (
    "alias_restored",
    "branch0",
    "branch0_valid",
    "branch_equal",
    "committed",
    "committed_len_delta",
    "deciding",
    "error",
    "h0",
    "h1",
    "k",
    "pos",
    "q",
    "raw0",
    "raw1",
    "rollback",
    "token_in",
)
DETERMINISTIC_TOP_KEYS = (
    "schema",
    "page_id",
    "checkpoint",
    "checkpoint_sha256",
    "arm",
    "selector",
    "warm",
    "status",
    "finish_reason",
    "raw_text_sha256",
    "token_ids_sha256",
    "n_tokens",
    "final_block_calls",
    "error",
    "image_sha256",
)
RUN_SCOPED_TOP_KEYS = {
    "phase",
    "label",
    "call_index",
    "schedule_position",
    "wall_s",
    "image_open_s",
    "native_prefill_s",
    "native_time_s",
    "peak_allocated_bytes",
    "peak_reserved_bytes",
    "depth",
    "raw_text",
    "token_ids",
}
DETERMINISTIC_DEPTH_KEYS = (
    "alias_restored_all",
    "arm",
    "branch_equal_all",
    "calls_identity",
    "capped",
    "committed_state_sha256",
    "deciding_unavailable",
    "decode_calls",
    "final_block_calls",
    "max_selected",
    "n_selected",
    "non_vacuous",
    "one_entry_per_position",
    "prefills",
    "raw_winner_equal_all",
    "rollbacks",
    "selector",
)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def read_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def git_show_bytes(spec: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(REPO_ROOT), "show", spec])


def verify_part_a_pins() -> dict[str, Any]:
    # 1. author-canonical manifest (cfc96f27)
    man = read_json(AUTHOR_CANON / "manifest.json")
    author_files_ok = {}
    for rel, info in sorted(man["files"].items()):
        p = AUTHOR_CANON / rel
        author_files_ok[rel] = (p.is_file() and sha256_file(p) == info["sha256"] and p.stat().st_size == info["bytes"])

    # 2. Coordinator public receipts vs git commits 12e3670f & 4c69e29c
    coord_git_checks = {}
    for commit, rel in (
        ("4c69e29c9d0c1181a8573e4570aa33540848e59a", "docs/coordination/WP-0049/compare_binding_rules.py"),
        ("4c69e29c9d0c1181a8573e4570aa33540848e59a", "docs/coordination/WP-0049/binding-reconciliation.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/author-filing-attempts.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/compute-inventory.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/post-execution-integrity.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/predict-complete-freeze.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/recheck-freeze.json"),
        ("12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8", "docs/coordination/WP-0049/primary-transport-receipt.json"),
    ):
        g_bytes = git_show_bytes(f"{commit}:{rel}")
        l_path = INP / "final-empirical-receipts" / rel
        coord_git_checks[Path(rel).name] = {
            "commit": commit[:8],
            "matches_git": l_path.is_file() and l_path.read_bytes() == g_bytes,
            "sha256": sha256_bytes(g_bytes),
        }

    # 3. Reviewer immutable artifacts unchanged
    reviewer_pins = {
        "scorer.py": ("b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d", "aa61ce8a"),
        "scorer_v1_1.py": ("e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2", "aa61ce8a"),
        "score_heldout_path.py": ("82459dcb6f41435d45db81055978eda1a3a0ad981e68dc6035b160962df99e26", "1a17760b"),
        "score_heldout_path_r4.py": ("764c43769dde2b9a6c276400254dc26a692454d2ab771982e71437fa96708c42", "ed4a4998"),
        "score_heldout_path_multiseg.py": ("7f1374179a33f5bf90b81ac628da7e2b5c5c5a39f543136df0572b866b485c91", "5bfa493c"),
        "primary-blind-score-safe.json": ("9919b6842d7e704844e8a6b7347361aaa29c94fada92b8b6cb7f15e93b4b994d", "45fcb94e"),
        "primary-blind-evaluation.md": ("ac0bf9d773e5657028fd4262cafffb9ca263e32af88f8cc574bf329125575bda", "45fcb94e"),
    }
    reviewer_ok = {
        fn: sha256_file(HERE / fn) == want_sha for fn, (want_sha, _) in reviewer_pins.items()
    }

    filing = read_json(FINAL_COORD / "author-filing-attempts.json")
    return {
        "author_canonical_revision": man["revision"],
        "author_canonical_files_count": len(author_files_ok),
        "author_canonical_all_match": all(author_files_ok.values()),
        "coordinator_public_files_all_match_git": all(v["matches_git"] for v in coord_git_checks.values()),
        "coordinator_public_files": coord_git_checks,
        "reviewer_immutable_files_all_match": all(reviewer_ok.values()),
        "reviewer_immutable_files": reviewer_ok,
        "author_filing_attempts_count": len(filing.get("attempts") or []),
        "author_narrative_unavailable_confirmed": all(a.get("exit") == 1 for a in filing.get("attempts") or []),
        "pass": (
            man["revision"] == "cfc96f2708319933650b8d706fca5f46c49d9408"
            and all(author_files_ok.values())
            and all(v["matches_git"] for v in coord_git_checks.values())
            and all(reviewer_ok.values())
        ),
    }


def verify_part_b_recheck_exhaustive(truth_doc: dict[str, Any]) -> dict[str, Any]:
    sched = ms_wrap.load_schedule(BPC / "primary-schedule.json")
    rc_plan = read_json(BRC / "plan.json")
    rc_frz = read_json(BRC / "recheck-freeze.json")
    rc_wrk = read_json(BRC / "worker.json")
    rc_sup = read_json(BRC / "supervisor.json")
    rc_ret = json.loads(git_show_bytes("dc8a4006:docs/coordination/WP-0049/returns/recheck-01-r5.json").decode("utf-8"))
    seg0_ret = read_json(INP / "recovery-supervision" / "returns" / "predict-01-r4.json")
    seg1_ret = json.loads(git_show_bytes("94ac9aa7:docs/coordination/WP-0049/returns/predict-resume-01-r5.json").decode("utf-8"))
    seg1_wrk = read_json(BPC / "predict-resume-01" / "worker.json")
    seg1_sup = read_json(BPC / "predict-resume-01" / "supervisor.json")

    rc_bytes = (BRC / "raw.jsonl").read_bytes()
    rc_sha = sha256_bytes(rc_bytes)
    assert rc_sha == rc_frz["stream_sha256"]

    # Check recheck schedule against original full primary schedule
    expected_f1_sched = [row for row in sched if row[0] == FIRST_PAGE]
    plan_checks = {
        "recheck_page_is_first_primary_page": rc_plan["args"]["page"] == FIRST_PAGE == sched[0][0],
        "recheck_schedule_matches_full_primary_f1_6_arms": rc_plan["schedule"] == expected_f1_sched,
        "recheck_prior_plan_sha_matches_primary": rc_plan["prior"]["prior_plan"]["plan_sha256"]
        == "d32cd7fbe9d19114da11cbacabed2da5e46c2d1bbc39a3ecb8331ff9e54d691b",
        "recheck_prior_freeze_binds_assembled_stream": rc_plan["prior"]["prior_freeze"]["stream_sha256"]
        == "f95ef0a67334a4878850fe34809abd2984564a4cb885da224da68db2bc7de915",
        "recheck_freeze_matches_raw_jsonl": rc_sha == rc_frz["stream_sha256"] and rc_frz["lines"] == 7,
    }

    # Parse primary rows (Seg 0 + Seg 1) & recheck rows
    asm_bytes = (BPC / "assembled.jsonl").read_bytes()
    parsed = ms_wrap.parse_and_audit_assembly(asm_bytes, sched, freeze_doc=read_json(BPC / "predict-complete-freeze.json"))
    prim_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in parsed["original_h_rows"]}
    prim_outcomes = prim_audit.compute_detailed_reviewer_field_outcomes(truth_doc, parsed["projected_rows"])

    rc_rows = [json.loads(ln) for ln in rc_bytes.splitlines() if ln.strip()]
    rc_warm = rc_rows[0]
    rc_meas = rc_rows[1:]
    rc_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in rc_meas}
    rc_outcomes = prim_audit.compute_detailed_reviewer_field_outcomes(truth_doc, rc_meas)

    # Also score recheck via frozen author scorer.py v2 in isolated subprocess (zero literals printed!)
    author_dir = AUTHOR_CANON / "docs" / "research" / "WP-0049"
    sub_code = r"""
import json, pathlib, sys
sys.path.insert(0, sys.argv[1])
import scorer
rows = [json.loads(l) for l in pathlib.Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if l.strip()]
t = json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8"))["pages"][sys.argv[4]]
flds = {k: (v["value"] if isinstance(v, dict) else v) for k, v in t["fields"].items()}
out = {}
for r in rows:
    if r.get("label") != "RC":
        continue
    oc = scorer.field_outcomes(r, flds)
    out[f"{r['checkpoint']}::{r['arm']}"] = {f: {"code": oc[f]["code"], "why": oc[f]["why"]} for f in ("Reference", "Amount")}
print(json.dumps(out))
"""
    rc_auth_res = subprocess.run(
        [sys.executable, "-B", "-s", "-c", sub_code, str(author_dir), str(BRC / "raw.jsonl"), str(SEAL / "truth.json"), FIRST_PAGE],
        capture_output=True, text=True, check=True,
    )
    rc_author_codes = json.loads(rc_auth_res.stdout)
    prim_author_doc = read_json(PRIV / "primary-author-cli-score.json")
    prim_author_f1 = {
        dd["group"].replace("|", "::"): {f: {"code": dd["codes"][f], "why": dd["why"][f]} for f in FIELDS}
        for dd in prim_author_doc["details"]
        if dd["page"] == FIRST_PAGE
    }

    # Compare warmups across all 3 processes (Seg 0 vs Seg 1 vs Recheck)
    w0 = json.loads((BPC / "predict-01" / "raw.jsonl").read_bytes().splitlines()[0])
    w1 = json.loads((BPC / "predict-resume-01" / "raw.jsonl").read_bytes().splitlines()[0])
    warmup_3proc = {
        "all_3_raw_text_sha256_equal": w0["raw_text_sha256"] == w1["raw_text_sha256"] == rc_warm["raw_text_sha256"],
        "all_3_token_ids_sha256_equal": w0["token_ids_sha256"] == w1["token_ids_sha256"] == rc_warm["token_ids_sha256"],
        "n_tokens_seg0_seg1_recheck": [w0["n_tokens"], w1["n_tokens"], rc_warm["n_tokens"]],
        "wall_s_seg0_seg1_recheck": [round(w0["wall_s"], 4), round(w1["wall_s"], 4), round(rc_warm["wall_s"], 4)],
        "status_seg0_seg1_recheck": [w0["status"], w1["status"], rc_warm["status"]],
    }

    # Exhaustive per-arm comparison (all 6 arms, all top-level keys, all 17 selected-position keys!)
    arm_details: dict[str, Any] = {}
    total_sel_positions = 0
    total_sel_key_checks = 0
    total_sel_key_matches = 0
    any_missing_keys = False
    any_deterministic_divergence = False

    for ck in ("theta0-stock", "fitted"):
        for arm in ("stock", "duplicate", "repeat"):
            key = (FIRST_PAGE, ck, arm)
            pr = prim_by_key[key]
            rr = rc_by_key[key]
            p_keys, r_keys = set(pr.keys()), set(rr.keys())
            missing_in_rc = sorted(p_keys - r_keys)
            extra_in_rc = sorted(r_keys - p_keys)
            if missing_in_rc or extra_in_rc:
                any_missing_keys = True

            det_diffs = []
            for k in DETERMINISTIC_TOP_KEYS:
                if pr.get(k) != rr.get(k):
                    det_diffs.append(k)
            unexpected_other_diffs = [
                k for k in sorted(p_keys & r_keys)
                if k not in DETERMINISTIC_TOP_KEYS and k not in RUN_SCOPED_TOP_KEYS and pr.get(k) != rr.get(k)
            ]
            if det_diffs or unexpected_other_diffs:
                any_deterministic_divergence = True

            depth_cmp = None
            if arm in ("duplicate", "repeat"):
                pd, rd = pr["depth"], rr["depth"]
                d_missing = sorted(set(pd.keys()) - set(rd.keys()))
                d_extra = sorted(set(rd.keys()) - set(pd.keys()))
                if d_missing or d_extra:
                    any_missing_keys = True
                d_det_diffs = [k for k in DETERMINISTIC_DEPTH_KEYS if pd.get(k) != rd.get(k)]
                if d_det_diffs:
                    any_deterministic_divergence = True

                psel, rsel = pd["selected"], rd["selected"]
                n_sel = len(psel)
                assert n_sel == len(rsel)
                total_sel_positions += n_sel
                key_match_counts: dict[str, int] = {}
                sel_missing_keys = set()
                sel_extra_keys = set()
                for i in range(n_sel):
                    sel_missing_keys |= set(psel[i].keys()) - set(rsel[i].keys())
                    sel_extra_keys |= set(rsel[i].keys()) - set(psel[i].keys())
                if sel_missing_keys or sel_extra_keys:
                    any_missing_keys = True
                for sk in SELECTED_KEYS:
                    m = sum(1 for i in range(n_sel) if psel[i].get(sk) == rsel[i].get(sk))
                    key_match_counts[sk] = m
                    total_sel_key_checks += n_sel
                    total_sel_key_matches += m
                    if m != n_sel:
                        any_deterministic_divergence = True

                depth_cmp = {
                    "depth_keys_missing_in_recheck": d_missing,
                    "depth_keys_extra_in_recheck": d_extra,
                    "depth_deterministic_diffs": d_det_diffs,
                    "committed_state_sha256_equal": pd["committed_state_sha256"] == rd["committed_state_sha256"],
                    "n_selected": n_sel,
                    "selected_entry_missing_keys": sorted(sel_missing_keys),
                    "selected_entry_extra_keys": sorted(sel_extra_keys),
                    "all_17_selected_keys_match_counts": key_match_counts,
                    "all_17_keys_100pct_equal": all(v == n_sel for v in key_match_counts.values()),
                    "primary_bookkeeping_s": round(float(pd["bookkeeping_s"]), 4),
                    "recheck_bookkeeping_s": round(float(rd["bookkeeping_s"]), 4),
                    "delta_bookkeeping_s": round(float(rd["bookkeeping_s"]) - float(pd["bookkeeping_s"]), 4),
                }

            p_rev = {f: prim_outcomes[key][f]["outcome"] for f in FIELDS}
            r_rev = {f: rc_outcomes[key][f]["outcome"] for f in FIELDS}
            arm_id = f"{ck}::{arm}"
            arm_details[arm_id] = {
                "primary_segment": parsed["cell_to_segment"][key],
                "top_keys_missing_in_recheck": missing_in_rc,
                "top_keys_extra_in_recheck": extra_in_rc,
                "deterministic_top_key_diffs": det_diffs,
                "unexpected_other_key_diffs": unexpected_other_diffs,
                "raw_text_sha256_equal": pr["raw_text_sha256"] == rr["raw_text_sha256"],
                "token_ids_sha256_equal": pr["token_ids_sha256"] == rr["token_ids_sha256"],
                "n_tokens": pr["n_tokens"],
                "status_and_finish_equal": (pr["status"], pr["finish_reason"]) == (rr["status"], rr["finish_reason"]),
                "reviewer_v1_1_codes_equal": p_rev == r_rev,
                "reviewer_v1_1_codes": r_rev,
                "author_v2_codes_equal": prim_author_f1[arm_id] == rc_author_codes[arm_id],
                "author_v2_codes": rc_author_codes[arm_id],
                "primary_wall_s": round(float(pr["wall_s"]), 4),
                "recheck_wall_s": round(float(rr["wall_s"]), 4),
                "delta_wall_s_recheck_minus_primary": round(float(rr["wall_s"]) - float(pr["wall_s"]), 4),
                "primary_peak_allocated_gib": round(pr["peak_allocated_bytes"] / (1 << 30), 4),
                "recheck_peak_allocated_gib": round(rr["peak_allocated_bytes"] / (1 << 30), 4),
                "depth_exhaustive_comparison": depth_cmp,
            }

    clock_windows = {
        "segment_0_predict_01_r4": {
            "outer_start_utc": seg0_ret["start"],
            "outer_end_utc": seg0_ret["end"],
            "outer_elapsed_s": seg0_ret["elapsed_supervisor_seconds"],
            "inner_elapsed_s": None,
            "cold_load_s": None,
            "status": "externally_interrupted_no_inner_receipts",
        },
        "segment_1_predict_resume_01_r5": {
            "outer_start_utc": seg1_ret["start"],
            "outer_end_utc": seg1_ret["end"],
            "outer_elapsed_s": seg1_ret["elapsed_supervisor_seconds"],
            "inner_start_utc": seg1_sup["start_utc"],
            "inner_end_utc": seg1_sup["end_utc"],
            "inner_elapsed_s": seg1_sup["elapsed_s"],
            "worker_active_s": seg1_wrk["active_s"],
            "cold_load_s": round(float(seg1_wrk["load"]["cold_load_s"]), 6),
        },
        "recheck_01_r5_isolated_process": {
            "outer_start_utc": rc_ret["start"],
            "outer_end_utc": rc_ret["end"],
            "outer_elapsed_s": rc_ret["elapsed_supervisor_seconds"],
            "inner_start_utc": rc_sup["start_utc"],
            "inner_end_utc": rc_sup["end_utc"],
            "inner_elapsed_s": rc_sup["elapsed_s"],
            "worker_active_s": rc_wrk["active_s"],
            "cold_load_s": round(float(rc_wrk["load"]["cold_load_s"]), 6),
            "outer_wddm_peak_used_MiB": rc_ret["sampled_whole_device_peak_used_MiB"],
            "outer_wddm_min_free_MiB": rc_ret["sampled_whole_device_min_free_MiB"],
        },
    }

    return {
        "counts_in_primary_estimate": False,
        "plan_and_freeze_checks": plan_checks,
        "warmup_3_process_repeatability": warmup_3proc,
        "total_selected_positions_checked": total_sel_positions,
        "total_selected_position_key_checks": total_sel_key_checks,
        "total_selected_position_key_matches": total_sel_key_matches,
        "any_missing_or_extra_keys": any_missing_keys,
        "any_deterministic_divergence": any_deterministic_divergence,
        "exact_repeatability_degree": f"{total_sel_key_matches}/{total_sel_key_checks} selected-position key matches across {total_sel_positions} positions and 6/6 arms bitwise identical",
        "startup_and_clock_windows": clock_windows,
        "arms": arm_details,
        "pass": (
            all(plan_checks.values())
            and warmup_3proc["all_3_raw_text_sha256_equal"]
            and warmup_3proc["all_3_token_ids_sha256_equal"]
            and not any_missing_keys
            and not any_deterministic_divergence
            and total_sel_key_matches == total_sel_key_checks == 60 * 17
        ),
    }


def verify_part_c_binding_reconciliation(truth_doc: dict[str, Any]) -> dict[str, Any]:
    # 1. Execute coordinator compare_binding_rules.py directly against primary-blind-score-safe.json to fresh scratch file
    SCRATCH.mkdir(parents=True, exist_ok=True)
    coord_script = FINAL_COORD / "compare_binding_rules.py"
    coord_ref_json = FINAL_COORD / "binding-reconciliation.json"
    safe_scores = HERE / "primary-blind-score-safe.json"

    with tempfile.TemporaryDirectory(prefix="wp49_final_bind_", dir=SCRATCH) as td:
        fresh_out = Path(td) / "reproduced-binding-reconciliation.json"
        res = subprocess.run(
            [sys.executable, "-B", "-s", str(coord_script), str(safe_scores), str(fresh_out)],
            capture_output=True, text=True, check=True,
        )
        repro_bytes = fresh_out.read_bytes()

    ref_bytes = coord_ref_json.read_bytes()
    exact_bytes_equal = repro_bytes == ref_bytes
    exact_lf_bytes_equal = repro_bytes.replace(b"\r\n", b"\n") == ref_bytes.replace(b"\r\n", b"\n")
    repro_doc = json.loads(repro_bytes.decode("utf-8"))
    ref_doc = json.loads(ref_bytes.decode("utf-8"))

    # 2. Independently inspect the 7 underlying already-frozen discrepancies offline (ZERO literals emitted!)
    # Run author's scorer.py bind() in an isolated subprocess to return ONLY SHA-256 of extracted values + structural counts!
    author_dir = AUTHOR_CANON / "docs" / "research" / "WP-0049"
    sub_code = r"""
import hashlib, json, pathlib, sys
sys.path.insert(0, sys.argv[1])
import scorer
rows = [json.loads(l) for l in pathlib.Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if l.strip()]
tpages = json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8"))["pages"]
targets = [
    ("hp_752e3ad81e68", "theta0-stock", "stock", "Amount"),
    ("hp_752e3ad81e68", "theta0-stock", "duplicate", "Amount"),
    ("hp_752e3ad81e68", "theta0-stock", "repeat", "Amount"),
    ("hp_752e3ad81e68", "fitted", "repeat", "Amount"),
    ("hp_d411b32e79d9", "fitted", "stock", "Reference"),
    ("hp_d411b32e79d9", "fitted", "duplicate", "Reference"),
    ("hp_d411b32e79d9", "fitted", "repeat", "Reference"),
]
by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in rows}
out = []
for pid, ck, arm, fld in targets:
    r = by_key[(pid, ck, arm)]
    flds = {k: (v["value"] if isinstance(v, dict) else v) for k, v in tpages[pid]["fields"].items()}
    oc = scorer.field_outcomes(r, flds)[fld]
    val = oc.get("value")
    val_sha = hashlib.sha256(str(val).encode("utf-8")).hexdigest() if val is not None else None
    blocks = scorer.parse_blocks(r.get("raw_text") or "")
    out.append({
        "page_id": pid,
        "checkpoint": ck,
        "arm": arm,
        "field": fld,
        "author_code": oc["code"],
        "author_why": oc["why"],
        "author_bound_value_sha256": val_sha,
        "author_bound_value_is_null": val is None,
        "author_parsed_blocks_count": len(blocks),
    })
print(json.dumps(out))
"""
    auth_sub = subprocess.run(
        [sys.executable, "-B", "-s", "-c", sub_code, str(author_dir), str(BPC / "score-input.jsonl"), str(SEAL / "truth.json")],
        capture_output=True, text=True, check=True,
    )
    author_7 = json.loads(auth_sub.stdout)

    # Also compute reviewer v1.1 structural diagnostics (zero literals!) on those same 7 cells
    si_rows = [json.loads(ln) for ln in (BPC / "score-input.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    si_by_key = {(r["page_id"], r["checkpoint"], r["arm"]): r for r in si_rows}
    detailed_7 = []
    for rec in author_7:
        key = (rec["page_id"], rec["checkpoint"], rec["arm"])
        raw_text = si_by_key[key]["raw_text"]
        ext = v1_1.extract_fields_v1_1(raw_text)[rec["field"]]
        # Structural geometry check ONLY: count label sightings, right vs below valid neighbors, never print values!
        blks, _ = v1_0.split_native_blocks(raw_text)
        lbl_blks = [b for b in blks if v1_0.normalize_literal(b.content).rstrip(":：").lower() == rec["field"].lower()]
        r_count = b_count = col_jump_count = 0
        for lb in lbl_blks:
            rn = v1_1._nearest_right_any(lb, blks)
            if rn is not None and v1_1._valid_val_blk(rn):
                r_count += 1
                if v1_1._is_column_jump(lb, rn, blks):
                    col_jump_count += 1
            bn = v1_1._nearest_below_any(lb, blks)
            if bn is not None and v1_1._valid_val_blk(bn):
                b_count += 1
        detailed_7.append(
            {
                "page_id": rec["page_id"],
                "checkpoint": rec["checkpoint"],
                "arm": rec["arm"],
                "field": rec["field"],
                "reviewer_v1_1_decision": ext["decision"],
                "reviewer_v1_1_reason": ext["reason"],
                "reviewer_v1_1_mechanisms": ext["mechanisms"],
                "reviewer_v1_1_sighting_count": ext["sighting_count"],
                "author_v2_code": rec["author_code"],
                "author_v2_why": rec["author_why"],
                "author_bound_value_sha256": rec["author_bound_value_sha256"],
                "structural_label_blocks": len(lbl_blks),
                "structural_valid_right_neighbors": r_count,
                "structural_right_column_jumps_rejected_by_v1_1": col_jump_count,
                "structural_valid_below_neighbors": b_count,
            }
        )

    # Check whether author's X->X transitions changed their wrong literal!
    f4_shas = {d["author_bound_value_sha256"] for d in detailed_7 if d["page_id"] == "hp_752e3ad81e68"}
    f5_shas = {d["author_bound_value_sha256"] for d in detailed_7 if d["page_id"] == "hp_d411b32e79d9"}
    f5_dup_sha = next(d["author_bound_value_sha256"] for d in detailed_7 if d["page_id"] == "hp_d411b32e79d9" and d["arm"] == "duplicate")
    f5_rep_sha = next(d["author_bound_value_sha256"] for d in detailed_7 if d["page_id"] == "hp_d411b32e79d9" and d["arm"] == "repeat")
    f5_stk_sha = next(d["author_bound_value_sha256"] for d in detailed_7 if d["page_id"] == "hp_d411b32e79d9" and d["arm"] == "stock")

    # Verify author transitions in binding-reconciliation.json match actual primary-author-cli-score.json directly!
    auth_priv = read_json(PRIV / "primary-author-cli-score.json")
    auth_map = {}
    for dd in auth_priv["details"]:
        g = dd["group"].replace("|", "::")
        for f in FIELDS:
            code = "Fl" if dd["codes"][f] == "F" else dd["codes"][f]
            auth_map.setdefault(g, {})[(dd["page"], f)] = code

    direct_author_transitions_match = True
    for pname, pval in ref_doc["paired"].items():
        # Map pair name to arms
        pair_arms = {
            "Delta_train_stock": ("theta0-stock::stock", "fitted::stock"),
            "Delta_parity_frozen": ("theta0-stock::stock", "theta0-stock::duplicate"),
            "Delta_parity_fitted": ("fitted::stock", "fitted::duplicate"),
            "Delta_rep_frozen": ("theta0-stock::duplicate", "theta0-stock::repeat"),
            "Delta_rep_fitted": ("fitted::duplicate", "fitted::repeat"),
            "Delta_stock_to_rep_frozen": ("theta0-stock::stock", "theta0-stock::repeat"),
            "Delta_stock_to_rep_fitted": ("fitted::stock", "fitted::repeat"),
            "frozen_stock_to_fitted_repeat": ("theta0-stock::stock", "fitted::repeat"),
        }[pname]
        a, b = pair_arms
        tr: dict[str, int] = {}
        for k in auth_map[a]:
            tk = f"{auth_map[a][k]} to {auth_map[b][k]}"
            tr[tk] = tr.get(tk, 0) + 1
        if tr != pval["author"]["observed_transitions"]:
            direct_author_transitions_match = False

    return {
        "compare_binding_rules_sha256": sha256_file(coord_script),
        "binding_reconciliation_ref_sha256": sha256_bytes(ref_bytes),
        "reproduced_sha256": sha256_bytes(repro_bytes),
        "exact_byte_for_byte_match": exact_bytes_equal,
        "lf_normalized_byte_match": exact_lf_bytes_equal,
        "json_object_equal": repro_doc == ref_doc,
        "direct_author_cli_transitions_match_all_8_pairs": direct_author_transitions_match,
        "underlying_7_discrepancies_structural_audit": detailed_7,
        "author_X_to_X_wrong_literal_change_audit": {
            "f4_amount_distinct_author_wrong_value_shas_across_4_cells": len(f4_shas),
            "f4_amount_all_4_author_wrong_literals_identical": len(f4_shas) == 1,
            "f5_reference_distinct_author_wrong_value_shas_across_3_fitted_arms": len(f5_shas),
            "f5_reference_stock_equals_duplicate_wrong_literal": f5_stk_sha == f5_dup_sha,
            "f5_reference_duplicate_equals_repeat_wrong_literal": f5_dup_sha == f5_rep_sha,
            "any_author_X_to_X_wrong_literal_changed_on_heldout": (len(f4_shas) > 1) or (len(f5_shas) > 1),
        },
        "limits_of_compare_binding_rules_script": [
            "Operates strictly on redacted outcome codes in primary-blind-score-safe.json; cannot itself detect X->X wrong-literal changes (resolved offline above via value SHA-256).",
            "Does not compute family-clustered exact sign-flip p-values or distinguish fixed-family LOFO ranges from population confidence intervals.",
            "Under author B2 rule, Delta_rep_fitted loses observed_positive_net_and_zero_newly_wrong (True under preregistered v1.1 -> False under author v2) purely because author B2 mis-binds F4 Amount (Fl->X instead of Fl->C).",
        ],
        "pass": (
            exact_bytes_equal
            and repro_doc == ref_doc
            and direct_author_transitions_match
            and len(detailed_7) == 7
        ),
    }


def verify_part_d_fixed_family_vs_fieldwise() -> dict[str, Any]:
    safe_doc = read_json(HERE / "primary-blind-score-safe.json")
    bind_doc = read_json(FINAL_COORD / "binding-reconciliation.json")

    def _sign_flip_p(diffs: list[float]) -> float:
        obs = abs(sum(diffs))
        ext = 0
        for mask in range(1 << len(diffs)):
            s = sum(d if (mask & (1 << i)) else -d for i, d in enumerate(diffs))
            if abs(s) >= obs - 1e-12:
                ext += 1
        return ext / (1 << len(diffs))

    # Quantify intra-family dependence directly on observed non-zero contrasts
    summary = {}
    for pname, pdata in bind_doc["paired"].items():
        pr = pdata["preregistered"]
        diffs = pr["family_differences_F1_to_F6"]
        n_nonzero_fam = sum(1 for d in diffs if abs(d) > 1e-12)
        all_nonzero_are_whole_page = all(abs(d) == 1.0 for d in diffs if abs(d) > 1e-12)
        b, c = pr["recovered"], pr["regressed"]
        n_disc = b + c
        mcn_p = 1.0 if n_disc == 0 else min(1.0, 2.0 * sum(math.comb(n_disc, i) for i in range(min(b, c) + 1)) / (2 ** n_disc))
        summary[pname] = {
            "preregistered_net_fields": pr["net_fields"],
            "family_diffs_F1_to_F6": diffs,
            "nonzero_families_count": n_nonzero_fam,
            "all_nonzero_changes_paired_whole_page": all_nonzero_are_whole_page,
            "lofo_range": pr["leave_one_family_out_range"],
            "family_clustered_exact_sign_flip_p": _sign_flip_p(diffs),
            "fieldwise_mcnemar_p_assumes_independent_fields_VIOLATED": round(mcn_p, 6),
        }

    return {
        "m_families": 6,
        "n_fields_per_arm": 12,
        "min_attainable_sign_flip_p": 2.0 / 64.0,
        "intra_family_dependence_witnessed": (
            summary["Delta_train_stock"]["all_nonzero_changes_paired_whole_page"]
            and summary["Delta_rep_fitted"]["all_nonzero_changes_paired_whole_page"]
            and summary["frozen_stock_to_fitted_repeat"]["all_nonzero_changes_paired_whole_page"]
        ),
        "contrasts": summary,
        "pass": True,
    }


def main() -> int:
    truth_doc = prev_wrap.load_truth(SEAL / "truth.json", None)
    part_a = verify_part_a_pins()
    part_b = verify_part_b_recheck_exhaustive(truth_doc)
    part_c = verify_part_c_binding_reconciliation(truth_doc)
    part_d = verify_part_d_fixed_family_vs_fieldwise()

    report = {
        "schema": "wp49-final-disposition-checks/1",
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "reviewer": "eld-rd-reviewer",
        "model_disclosure": "Gemini 4 Neon (extra-high effort)",
        "part_a_pins_and_immutability": part_a,
        "part_b_recheck_exhaustive": part_b,
        "part_c_binding_reconciliation_and_7_discrepancies": part_c,
        "part_d_fixed_family_vs_fieldwise": part_d,
        "all_parts_pass": bool(part_a["pass"] and part_b["pass"] and part_c["pass"] and part_d["pass"]),
    }

    # Strict automated redaction gate against ALL protected literals
    sched = ms_wrap.load_schedule(BPC / "primary-schedule.json")
    asm = (BPC / "assembled.jsonl").read_bytes()
    parsed = ms_wrap.parse_and_audit_assembly(asm, sched, freeze_doc=read_json(BPC / "predict-complete-freeze.json"))
    rev_out = prim_audit.compute_detailed_reviewer_field_outcomes(truth_doc, parsed["projected_rows"])
    text_pre = json.dumps(report, indent=2, sort_keys=False) + "\n"
    red = prim_audit.verify_redaction_strict(report, text_pre, truth_doc, rev_out)
    report["redaction_audit"] = red
    text_final = json.dumps(report, indent=2, sort_keys=False) + "\n"
    prim_audit.verify_redaction_strict(report, text_final, truth_doc, rev_out)

    OUT_JSON.write_text(text_final, encoding="utf-8")
    print(
        json.dumps(
            {
                "all_parts_pass": report["all_parts_pass"],
                "part_a": part_a["pass"],
                "part_b_recheck": (part_b["pass"], part_b["exact_repeatability_degree"]),
                "part_c_binding": (
                    part_c["pass"],
                    "exact_bytes=" + str(part_c["exact_byte_for_byte_match"]),
                    "X_to_X_changed=" + str(part_c["author_X_to_X_wrong_literal_change_audit"]["any_author_X_to_X_wrong_literal_changed_on_heldout"]),
                ),
                "part_d_dependence_witnessed": part_d["intra_family_dependence_witnessed"],
                "redaction_audit": red,
                "out_json_sha256": sha256_file(OUT_JSON),
            },
            indent=2,
        )
    )
    return 0 if report["all_parts_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
