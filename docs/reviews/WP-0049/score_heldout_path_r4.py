"""Frozen pre-held-out scoring path wrapper (r4 / wp49-raw/2 + D0-D7 + 18-object base provenance).

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); zero GPU/torch/model dependencies.

Design guarantees:
1. Preserves immutable `scorer.py` (v1.0), `scorer_v1_1.py` (v1.1), and prior `score_heldout_path.py`
   untouched; 100% of blind extraction, literal classification, and paired statistics remain delegated
   to normative `scorer_v1_1.py`.
2. Adapts `r4-author` (`001e1aa3...`) schema `wp49-raw/2` (and `wp49-raw/1` / `wp49-page-prediction/1`),
   verifying `raw_text_sha256` & `token_ids_sha256`, mapping `status="halted"` cleanly to runtime
   failure (`Fl`), and supporting `phase="recheck"` (`label="RC"`, kept separate from primary held-out).
3. Supports both `r4-author` `D0-D7` dev depth qualification receipts (nested `depth` dict) and legacy
   `D0-D6` receipts for receipt-supported depth parity admissibility, while keeping stock-only
   `Delta_train_stock` independently admissible.
4. Explicit two-tier checkpoint SHA provenance semantics:
   - `checkpoint_sha256` in native `wp49-raw/{1,2}` is strictly `sidecar_adapter_sha256`.
   - On `theta0-stock` (untrained base), `sidecar_adapter_sha256` MUST be `null` (appropriate for no
     sidecar, but NEVER sufficient alone to prove base-weight provenance); native base-weight provenance
     is bound to `worker.json` (18 verified base model objects preflight & postflight, 8 dynamic module
     SHA-256s matching pinned `BASE:docs/research/WP-0041/source.json`, `lm_head` shape/dtype,
     `grad_enabled_params == 0`, `eos_observed == 1`, pinned GPU UUID) plus optional `qualify-stock.json`
     (`lm_head_sha256 == 462ba7ee...`, `G1-G4` all `True`).
   - On `fitted` / `fitted-k8`, BOTH the 18-object base-weight provenance AND strict non-null
     `sidecar_adapter_sha256 == expected_fitted_sha256` are enforced fail-closed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402
import score_heldout_path as prev_wrap  # noqa: E402

WRAPPER_SCHEMA = "wp49-frozen-scoring-path/1.2-r4"
GIB = 1 << 30
EXPECTED_BASE_COMMIT = "f5087544066ebc8f7aeb327772b357ade29b065e"
EXPECTED_BASE_REVISION = "0480966938291445591f69f08a13b041c073a96a"
EXPECTED_GPU_UUID_NAKED = "9d2642d1-db40-49ad-1a0e-0fb10f9c857d"
EXPECTED_LM_HEAD_SHA256 = "462ba7ee67baa4c7045ffd854209e52bf506acb1511a7105576387bd58f473b9"

REQUIRED_DEV_DEPTH_GATES_D0_D7 = (
    "D0_observer_neutral_nonvacuous",
    "D1_duplicate_whole_output",
    "D2_committed_state_position_matched",
    "D3_branch_equal_nonvacuous",
    "D4_entry_alias_calls_increment",
    "D5_selector_fired_all_arms",
    "D6_deciding_win_is_chosen",
    "D7_repeat_completed",
)
REQUIRED_DEV_DEPTH_GATES_D0_D6 = prev_wrap.REQUIRED_DEV_DEPTH_GATES

# Pinned 8 dynamic native python module digests from BASE:docs/research/WP-0041/source.json (part of the 18 base objects)
PINNED_DYNAMIC_MODULE_SHAS = {
    "_sparse_base_impl.py": "86da9c5638704bb9338575040568a97b3e10820bbeb426f51c07e866f3423ccd",
    "configuration_deepseek_v2.py": "b8470dd616ba8745fce6e27b093aef73a098863cc891b2477dcf9326a36000f7",
    "conversation.py": "ec7b6ce89bcda643de1f43269ffa66a7b2e65dc3ed30e427958f776546b4ba03",
    "dash_attention.py": "960b460acd816df8e561e73dccd5683acb95445eddc723c4f0d6ed1f462b2f77",
    "deepencoder.py": "419b63388c1645b9b72c716070cdca36cd0be6047049424dc75941d3a00aaf1f",
    "modeling_deepseekv2.py": "24a15dfd47578ab24a7a4d4e977dc5d7a23dfef0a2a4c4bf73fcf3e2ce7acaf2",
    "modeling_unlimitedocr.py": "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f",
    "packing_patch.py": "e60d842c210c9f1d6cd2ae328cf9127a75f7941a0cea2a8e9abc14662f770c6c",
}


def load_pinned_18_base_digests(fingerprints_json: Path | None = None) -> dict[str, dict[str, Any]]:
    """Load the 18 pinned base checkpoint digests from fingerprints JSON or BASE:docs/research/WP-0041/source.json."""
    if fingerprints_json is not None:
        doc = json.loads(fingerprints_json.read_text(encoding="utf-8"))
        objs = doc.get("model_objects_read_via_sha256") or doc.get("files") or {}
        if len(objs) != 18:
            raise ValueError(f"Expected 18 base model objects in {fingerprints_json}, found {len(objs)}")
        return {k: {"bytes": int(v["bytes"]), "sha256": str(v["sha256"])} for k, v in sorted(objs.items())}
    try:
        raw = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "show", f"{EXPECTED_BASE_COMMIT}:docs/research/WP-0041/source.json"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        objs = json.loads(raw)["files"]
        return {k: {"bytes": int(v["bytes"]), "sha256": str(v["sha256"])} for k, v in sorted(objs.items())}
    except Exception:
        return {}


def verify_base_weight_provenance(
    worker_json: Path | None,
    *,
    stock_qual_json: Path | None = None,
    fingerprints_json: Path | None = None,
) -> dict[str, Any]:
    """Bind untrained theta0 (and frozen base beneath fitted) to the 18 verified base objects & native load identity."""
    pinned_18 = load_pinned_18_base_digests(fingerprints_json)
    out: dict[str, Any] = {
        "base_checkpoint_revision": EXPECTED_BASE_REVISION,
        "pinned_18_objects_count": len(pinned_18),
        "pinned_18_objects_manifest_sha256": hashlib.sha256(
            json.dumps(pinned_18, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        if pinned_18
        else None,
        "worker_present": worker_json is not None,
        "stock_qual_present": stock_qual_json is not None,
        "checks": {},
        "verified": False,
        "failure_reasons": [],
    }
    if worker_json is None:
        out["failure_reasons"].append("missing_worker_json_for_18_object_base_provenance")
        return out

    w = json.loads(worker_json.read_text(encoding="utf-8"))
    pre = w.get("preflight") or {}
    post = w.get("postflight") or {}
    ld = w.get("load") or {}
    dev = ld.get("device") or {}
    lm = ld.get("lm_head") or {}
    mods = ld.get("modules") or {}

    # Verify all 8 loaded dynamic modules against pinned digests (and against pinned_18 if available)
    expected_mod_shas = {
        k: pinned_18[k]["sha256"] if k in pinned_18 else v for k, v in PINNED_DYNAMIC_MODULE_SHAS.items()
    }
    obs_mods = {k.rsplit(".", 1)[-1] + ".py": v for k, v in mods.items()}
    mods_exact = obs_mods == expected_mod_shas

    checks = {
        "worker_status_finished": w.get("status") == "finished",
        "preflight_18_objects_hashed_before_load": pre.get("model_objects") == 18
        and pre.get("weights_hashed_before_load") is True,
        "postflight_18_objects_unchanged": post.get("model_objects_unchanged") == 18,
        "dynamic_8_modules_match_pinned_sha256": mods_exact,
        "device_uuid_matches": str(dev.get("uuid", "")).removeprefix("GPU-") == EXPECTED_GPU_UUID_NAKED,
        "lm_head_shape_dtype_matches": lm.get("shape") == [129280, 1280] and lm.get("dtype") == "torch.bfloat16",
        "grad_enabled_params_zero": ld.get("grad_enabled_params") == 0,
        "eos_observed_is_1": ld.get("eos_observed") == 1,
    }

    if stock_qual_json is not None:
        sq = json.loads(stock_qual_json.read_text(encoding="utf-8"))
        g = sq.get("gates") or {}
        checks["stock_qual_G1_G4_all_true"] = all(
            g.get(k) is True
            for k in (
                "G1_stock_repeatable",
                "G2_theta0_sidecar_output_equal",
                "G3_tf_replay_exact_observed_eos",
                "G4_theta0_logits_identical",
            )
        )
        checks["stock_qual_lm_head_sha256_matches"] = sq.get("lm_head_sha256") == EXPECTED_LM_HEAD_SHA256
        out["stock_qual_sha256"] = v1_0.sha256_file(stock_qual_json)
        out["lm_head_sha256"] = sq.get("lm_head_sha256")

    out["checks"] = checks
    out["failure_reasons"] = [k for k, ok in checks.items() if not ok]
    out["verified"] = all(checks.values())
    out["worker_sha256"] = v1_0.sha256_file(worker_json)
    return out


def normalize_raw_record_for_v1_1(rec: dict[str, Any], line_no: int) -> tuple[dict[str, Any], str]:
    """Losslessly bridge `wp49-raw/2` -> `wp49-raw/1` for immutable `scorer_v1_1`, verifying row digests."""
    orig_schema = str(rec.get("schema", "unknown"))
    if orig_schema != "wp49-raw/2":
        return rec, orig_schema

    # Verify wp49-raw/2 built-in row digests fail-closed before delegating
    raw_text = rec.get("raw_text")
    if isinstance(raw_text, str) and rec.get("raw_text_sha256") is not None:
        if v1_0.sha256_bytes(raw_text.encode("utf-8")) != rec["raw_text_sha256"]:
            raise ValueError(f"line {line_no}: wp49-raw/2 raw_text_sha256 integrity mismatch")
    toks = rec.get("token_ids")
    if isinstance(toks, list) and rec.get("token_ids_sha256") is not None:
        tok_sha = v1_0.sha256_bytes(json.dumps(toks, separators=(",", ":")).encode("utf-8"))
        if tok_sha != rec["token_ids_sha256"]:
            raise ValueError(f"line {line_no}: wp49-raw/2 token_ids_sha256 integrity mismatch")

    bridged = dict(rec)
    bridged["schema"] = "wp49-raw/1"
    # Map r4 `halted` status cleanly to `error` so immutable v1_1 classifies it as runtime_error -> Fl
    if bridged.get("status") == "halted":
        bridged["status"] = "error"
        bridged["finish_reason"] = None
    # Map r4 `recheck` phase cleanly to `dev_parity` when scoring recheck separately (never mixed into primary heldout!)
    if bridged.get("phase") == "recheck" and bridged.get("warm") is not False:
        bridged["phase"] = "dev_parity"
    return bridged, orig_schema


def inspect_dev_depth_receipt_r4(
    path: Path,
    *,
    expected_checkpoint: str,
    expected_ckpt_sha256: str | None = None,
) -> dict[str, Any]:
    """Verify either r4 `D0-D7` (`depth` summary dict) or legacy `D0-D6` (`n_selected` map) dev depth receipt."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    gates = doc.get("gates") or {}
    is_r4 = set(gates.keys()) == set(REQUIRED_DEV_DEPTH_GATES_D0_D7)
    req_gates = REQUIRED_DEV_DEPTH_GATES_D0_D7 if is_r4 else REQUIRED_DEV_DEPTH_GATES_D0_D6
    gate_results = {g: bool(gates.get(g) is True) for g in req_gates}
    ckpt_ok = doc.get("checkpoint") == expected_checkpoint
    if expected_checkpoint == "theta0-stock":
        sha_ok = doc.get("checkpoint_sha256") is None
    else:
        sha_ok = (expected_ckpt_sha256 is None) or (doc.get("checkpoint_sha256") == expected_ckpt_sha256)

    # Extract n_selected positivity from either r4 `depth` dict or legacy `n_selected` dict
    if isinstance(doc.get("depth"), dict) and doc["depth"]:
        n_sel_vals = [v.get("n_selected") for v in doc["depth"].values() if isinstance(v, dict)]
        all_n_sel_pos = bool(n_sel_vals) and all(isinstance(v, int) and v > 0 for v in n_sel_vals)
    else:
        n_sel_map = doc.get("n_selected") or {}
        all_n_sel_pos = bool(n_sel_map) and all(isinstance(v, int) and v > 0 for v in n_sel_map.values())

    no_err = doc.get("error") is None
    passed = all(gate_results.values()) and ckpt_ok and sha_ok and all_n_sel_pos and no_err
    return {
        "path_name": path.name,
        "sha256": v1_0.sha256_file(path),
        "gate_schema": "D0-D7" if is_r4 else "D0-D6",
        "checkpoint": doc.get("checkpoint"),
        "sidecar_adapter_sha256": doc.get("checkpoint_sha256"),
        "checkpoint_matches_expected": ckpt_ok,
        "sidecar_sha_matches_expected": sha_ok,
        "error_is_null": no_err,
        "gates": gate_results,
        "all_gates_true": all(gate_results.values()),
        "n_selected_all_positive": all_n_sel_pos,
        "verified": passed,
    }


def score_frozen_path_r4(
    truth_doc: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    phase_filter: str = "heldout",
    label_filter: str | None = None,
    selector_filter: str | None = None,
    include_warm_false: bool = False,
    frozen_ckpt: str | None = None,
    fitted_ckpt: str | None = None,
    expected_fitted_sha256: str | None = None,
    worker_json: Path | None = None,
    supervisor_json: Path | None = None,
    stock_qual_json: Path | None = None,
    fingerprints_json: Path | None = None,
    require_base_provenance: bool = True,
    dev_depth_receipt: Path | None = None,
    dev_fitted_depth_receipt: Path | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Execute the frozen r4 pre-held-out scoring path strictly backed by immutable scorer_v1_1."""
    # Map CLI phase="recheck" cleanly to canonical "dev_parity" while requiring label="RC" isolation
    canonical_phase = "dev_parity" if phase_filter == "recheck" else phase_filter
    effective_label = "RC" if (phase_filter == "recheck" and label_filter is None) else label_filter

    orig_schemas: set[str] = set()
    bridged_records: list[dict[str, Any]] = []
    halted_rows_observed = 0
    for idx, rec in enumerate(records, start=1):
        if rec.get("status") == "halted":
            halted_rows_observed += 1
        b_rec, orig_s = normalize_raw_record_for_v1_1(rec, idx)
        orig_schemas.add(orig_s)
        bridged_records.append(b_rec)

    cold_load_s, res_audit = prev_wrap.parse_resource_receipts(worker_json, supervisor_json)
    filtered_rows, row_audit = prev_wrap.filter_and_audit_raw_rows(
        bridged_records,
        label_filter=effective_label,
        selector_filter=selector_filter,
        include_warm_false=include_warm_false,
    )

    # Delegate normative extraction, classification & paired statistics strictly to immutable v1.1
    base = v1_1.score_predictions_v1_1(
        truth_doc,
        filtered_rows,
        phase_filter=canonical_phase,
        frozen_ckpt=frozen_ckpt,
        fitted_ckpt=fitted_ckpt,
        cold_load_s=cold_load_s,
        alpha=alpha,
    )

    resolved_frozen = base["frozen_checkpoint_name"]
    resolved_fitted = base["fitted_checkpoint_name"]

    # Inspect exact scored rows
    scored_rows: list[dict[str, Any]] = []
    for i, r in enumerate(filtered_rows, start=1):
        adapted, _ = v1_1.adapt_or_validate_record(r, i, cold_load_s=cold_load_s)
        if adapted.get("phase") == canonical_phase:
            scored_rows.append(r)

    # Explicit two-tier checkpoint SHA provenance audit
    observed_sidecar_shas: dict[str, set[str | None]] = {}
    for r in scored_rows:
        ck = r.get("checkpoint")
        sha = r.get("checkpoint_sha256") if r.get("schema") == "wp49-raw/1" else r.get("checkpoint_receipt_sha256")
        observed_sidecar_shas.setdefault(ck, set()).add(sha)

    obs_clean = {
        ck: sorted(v, key=lambda x: "" if x is None else str(x)) for ck, v in sorted(observed_sidecar_shas.items())
    }
    for ck, shas in obs_clean.items():
        if len(shas) != 1:
            raise ValueError(f"Non-uniform sidecar_adapter_sha256 values under checkpoint {ck!r}: {shas}")

    # Untrained theta0 MUST carry null sidecar_adapter_sha256 (never a sidecar digest), AND relies on 18-object base provenance!
    if resolved_frozen in obs_clean and obs_clean[resolved_frozen] != [None]:
        raise ValueError(
            f"Untrained base checkpoint {resolved_frozen!r} must have null sidecar_adapter_sha256, "
            f"observed={obs_clean[resolved_frozen]}"
        )

    # Fitted arm MUST carry strict non-null sidecar_adapter_sha256 matching expected_fitted_sha256
    if expected_fitted_sha256 is not None:
        if resolved_fitted not in obs_clean:
            raise ValueError(
                f"Expected fitted checkpoint {resolved_fitted!r} (sidecar sha={expected_fitted_sha256}) "
                f"absent from scored rows (observed={sorted(obs_clean)})"
            )
        if obs_clean[resolved_fitted] != [expected_fitted_sha256]:
            raise ValueError(
                f"Fitted sidecar_adapter_sha256 mismatch for {resolved_fitted!r}: "
                f"observed={obs_clean[resolved_fitted]}, expected={[expected_fitted_sha256]}"
            )

    base_prov = verify_base_weight_provenance(
        worker_json, stock_qual_json=stock_qual_json, fingerprints_json=fingerprints_json
    )
    if require_base_provenance and not base_prov["verified"]:
        raise ValueError(
            "Native 18-object base-weight provenance verification failed "
            f"(null sidecar SHA on theta0 is NOT sufficient provenance): {base_prov['failure_reasons']}"
        )

    ckpt_provenance = {
        "semantics": {
            "row_checkpoint_sha256_meaning": "sidecar_adapter_sha256 (null on untrained theta0; pinned safetensors SHA-256 on fitted)",
            "theta0_base_weight_proof": "Bound to worker.json 18-object preflight/postflight + 8 pinned dynamic module SHAs + native load identity (+ optional qualify-stock.json lm_head_sha256)",
            "fitted_full_proof": "Bound to BOTH 18-object native base-weight provenance AND strict non-null sidecar_adapter_sha256",
        },
        "observed_sidecar_adapter_sha256_by_checkpoint": obs_clean,
        "expected_fitted_sidecar_sha256": expected_fitted_sha256,
        "sidecar_sha_verified": True,
        "base_weight_provenance": base_prov,
    }

    # Dev depth receipts (D0-D7 or D0-D6)
    dev_receipts: dict[str, Any] = {}
    if dev_depth_receipt is not None:
        dev_receipts[resolved_frozen] = inspect_dev_depth_receipt_r4(
            dev_depth_receipt, expected_checkpoint=resolved_frozen, expected_ckpt_sha256=None
        )
    if dev_fitted_depth_receipt is not None:
        dev_receipts[resolved_fitted] = inspect_dev_depth_receipt_r4(
            dev_fitted_depth_receipt, expected_checkpoint=resolved_fitted, expected_ckpt_sha256=expected_fitted_sha256
        )

    # Repeat non-vacuity & bookkeeping/resource summary
    repeat_stats: dict[str, dict[str, Any]] = {}
    bookkeeping_by_arm: dict[str, float] = {}
    for r in scored_rows:
        arm_key = f"{r.get('checkpoint')}::{r.get('arm')}"
        d = r.get("depth") if isinstance(r.get("depth"), dict) else None
        if d is not None and isinstance(d.get("bookkeeping_s"), (int, float)):
            bookkeeping_by_arm[arm_key] = bookkeeping_by_arm.get(arm_key, 0.0) + float(d["bookkeeping_s"])
        if r.get("arm") == "repeat":
            ck = r.get("checkpoint")
            st = repeat_stats.setdefault(
                ck, {"present": True, "selected_positions_sum": 0, "rollbacks_sum": 0, "zero_selected_pages": []}
            )
            ns = int((d or {}).get("n_selected", 0) or 0) if r.get("schema") == "wp49-raw/1" else int(
                (r.get("depth_checks") or {}).get("selected_positions_count", 0) or 0
            )
            rb = int((d or {}).get("rollbacks", 0) or 0) if r.get("schema") == "wp49-raw/1" else int(
                (r.get("depth_checks") or {}).get("rollbacks", 0) or 0
            )
            st["selected_positions_sum"] += ns
            st["rollbacks_sum"] += rb
            if ns == 0:
                st["zero_selected_pages"].append(r.get("page_id"))

    per_arm_res: dict[str, Any] = {}
    for arm_key, arm_summ in base["arms"].items():
        rsrc = arm_summ.get("resources") or {}
        pa, pr = rsrc.get("peak_allocated_bytes_max"), rsrc.get("peak_reserved_bytes_max")
        per_arm_res[arm_key] = {
            "warm_wall_s_n": rsrc.get("warm_wall_s_n"),
            "warm_wall_s_median": rsrc.get("warm_wall_s_median"),
            "warm_wall_s_mean": rsrc.get("warm_wall_s_mean"),
            "warm_wall_s_max": rsrc.get("warm_wall_s_max"),
            "bookkeeping_s_sum": bookkeeping_by_arm.get(arm_key),
            "cold_load_s_values": rsrc.get("cold_load_s_values"),
            "output_tokens_total": rsrc.get("output_tokens_total"),
            "selected_positions_sum": rsrc.get("selected_positions_sum"),
            "peak_allocated_bytes_max": pa,
            "peak_allocated_gib_max": round(pa / GIB, 3) if isinstance(pa, int) else None,
            "peak_reserved_bytes_max": pr,
            "peak_reserved_gib_max": round(pr / GIB, 3) if isinstance(pr, int) else None,
        }
    res_audit["excluded_warmup_wall_s_sum"] = row_audit["excluded_warmup_wall_s_sum"]
    res_audit["cold_non_warmup_wall_s_sum"] = row_audit["cold_non_warmup_wall_s_sum"]
    res_audit["per_arm_warm_resources"] = per_arm_res

    receipt_parity: dict[str, Any] = {}
    for ckpt, par in base["parity_checks"].items():
        modes = par.get("committed_state_verification_modes") or []
        direct_obs = all(m in ("duplicate_vs_observe_stock", "duplicate_vs_stock_direct") for m in modes) and bool(modes)
        dev_rec = dev_receipts.get(ckpt)
        dev_ok = bool(dev_rec and dev_rec["verified"])
        rep_st = repeat_stats.get(ckpt)
        rep_present = bool(rep_st and rep_st["present"])
        rep_non_vacuous = (not rep_present) or (rep_st["selected_positions_sum"] > 0)
        admissible = bool(par["passed"] and par["nonzero_selected_positions"] and rep_non_vacuous and (direct_obs or dev_ok))
        reasons: list[str] = []
        if not par["passed"]:
            reasons.append("heldout_parity_failed")
        if not par["nonzero_selected_positions"]:
            reasons.append("vacuous_duplicate_zero_selected_positions")
        if not rep_non_vacuous:
            reasons.append("vacuous_repeat_zero_selected_positions")
        if not (direct_obs or dev_ok):
            reasons.append("missing_or_failed_dev_depth_receipt")
        receipt_parity[ckpt] = {
            "heldout_parity_passed": par["passed"],
            "heldout_duplicate_non_vacuous": par["nonzero_selected_positions"],
            "duplicate_selected_positions_sum": par["total_selected_positions_in_duplicate"],
            "duplicate_zero_selected_pages": par["zero_selected_pages"],
            "repeat_arm_present": rep_present,
            "repeat_non_vacuous": rep_non_vacuous,
            "repeat_selected_positions_sum": rep_st["selected_positions_sum"] if rep_present else None,
            "repeat_rollbacks_sum": rep_st["rollbacks_sum"] if rep_present else None,
            "repeat_zero_selected_pages": sorted(rep_st["zero_selected_pages"]) if rep_present else [],
            "committed_state_modes": modes,
            "direct_committed_state_verified": direct_obs,
            "dev_depth_receipt_verified": dev_ok,
            "repeat_efficacy_admissible_with_receipts": admissible,
            "blocking_reasons": reasons,
        }

    for ckpt, cname in ((resolved_frozen, "Delta_rep_frozen"), (resolved_fitted, "Delta_rep_fitted")):
        if cname in base["contrasts"] and ckpt in receipt_parity:
            base["contrasts"][cname]["parity_admissible_with_receipts"] = receipt_parity[ckpt][
                "repeat_efficacy_admissible_with_receipts"
            ]
    if "I_S" in base["interactions"]:
        base["interactions"]["I_S"]["parity_admissible_with_receipts"] = bool(
            receipt_parity.get(resolved_frozen, {}).get("repeat_efficacy_admissible_with_receipts", False)
            and receipt_parity.get(resolved_fitted, {}).get("repeat_efficacy_admissible_with_receipts", False)
        )

    return {
        "schema": WRAPPER_SCHEMA,
        "counts_in_primary_estimate": phase_filter != "recheck",
        "original_schemas_ingested": sorted(orig_schemas),
        "halted_rows_mapped_to_Fl": halted_rows_observed,
        "normative_engine": {
            "v1_0_file": "scorer.py",
            "v1_0_sha256": v1_0.sha256_file(HERE / "scorer.py"),
            "v1_1_file": "scorer_v1_1.py",
            "v1_1_sha256": v1_0.sha256_file(HERE / "scorer_v1_1.py"),
            "prior_wrapper_file": "score_heldout_path.py",
            "prior_wrapper_sha256": v1_0.sha256_file(HERE / "score_heldout_path.py"),
            "r4_wrapper_sha256": v1_0.sha256_file(Path(__file__).resolve()),
        },
        "transport_audit": row_audit,
        "checkpoint_provenance": ckpt_provenance,
        "resource_receipts": res_audit,
        "dev_depth_receipts": dev_receipts,
        "receipt_supported_parity": receipt_parity,
        "stock_train_contrast_independent_of_depth": "Delta_train_stock" in base["contrasts"],
        "score": base,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0049 frozen r4 pre-held-out scoring path wrapper around immutable v1.1.")
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", default=None)
    ap.add_argument("--truth-dir", default=None)
    ap.add_argument("--phase", default="heldout", help="heldout|val|dev_parity|recheck|warmup")
    ap.add_argument("--label", default=None)
    ap.add_argument("--selector", default=None)
    ap.add_argument("--include-warm-false", action="store_true")
    ap.add_argument("--frozen-ckpt", default=None)
    ap.add_argument("--fitted-ckpt", default=None)
    ap.add_argument("--expected-fitted-sha256", default=None)
    ap.add_argument("--worker-json", default=None)
    ap.add_argument("--supervisor-json", default=None)
    ap.add_argument("--stock-qual-json", default=None)
    ap.add_argument("--fingerprints-json", default=None)
    ap.add_argument("--allow-unverified-base-provenance", action="store_true", help="Synthetic unit tests only.")
    ap.add_argument("--dev-depth-receipt", default=None)
    ap.add_argument("--dev-fitted-depth-receipt", default=None)
    ap.add_argument("--commitments", default=None)
    ap.add_argument("--input-dir", default=None)
    args = ap.parse_args(argv)

    if args.commitments:
        if not args.input_dir:
            raise SystemExit("--input-dir is required with --commitments")
        rc = v1_0.verify_commitments_cli(
            argparse.Namespace(commitments=args.commitments, input_dir=args.input_dir, truth=args.truth)
        )
        if rc != 0:
            return rc

    truth_doc = prev_wrap.load_truth(Path(args.truth) if args.truth else None, Path(args.truth_dir) if args.truth_dir else None)
    records = [json.loads(ln) for ln in Path(args.predictions).read_text(encoding="utf-8").splitlines() if ln.strip()]

    out_doc = score_frozen_path_r4(
        truth_doc,
        records,
        phase_filter=args.phase,
        label_filter=args.label,
        selector_filter=args.selector,
        include_warm_false=args.include_warm_false,
        frozen_ckpt=args.frozen_ckpt,
        fitted_ckpt=args.fitted_ckpt,
        expected_fitted_sha256=args.expected_fitted_sha256,
        worker_json=Path(args.worker_json) if args.worker_json else None,
        supervisor_json=Path(args.supervisor_json) if args.supervisor_json else None,
        stock_qual_json=Path(args.stock_qual_json) if args.stock_qual_json else None,
        fingerprints_json=Path(args.fingerprints_json) if args.fingerprints_json else None,
        require_base_provenance=not args.allow_unverified_base_provenance,
        dev_depth_receipt=Path(args.dev_depth_receipt) if args.dev_depth_receipt else None,
        dev_fitted_depth_receipt=Path(args.dev_fitted_depth_receipt) if args.dev_fitted_depth_receipt else None,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out_doc, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "SCORED",
                "schema": WRAPPER_SCHEMA,
                "out": str(out_path),
                "out_sha256": v1_0.sha256_file(out_path),
                "original_schemas": out_doc["original_schemas_ingested"],
                "base_weight_provenance_verified": out_doc["checkpoint_provenance"]["base_weight_provenance"]["verified"],
                "arms": list(out_doc["score"]["arms"].keys()),
                "receipt_supported_parity": {
                    k: v["repeat_efficacy_admissible_with_receipts"]
                    for k, v in out_doc["receipt_supported_parity"].items()
                },
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
