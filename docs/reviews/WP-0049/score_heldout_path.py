"""Frozen pre-held-out scoring path wrapper around normative blind scorer v1.1 for WP-0049.

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); zero model/torch/GPU dependencies.

Design & custody guarantees:
1. Normative extraction and literal field classification remain 100% delegated to immutable
   `docs/reviews/WP-0049/scorer_v1_1.py` (which delegates HTML/MD/inline/statistics to immutable
   `docs/reviews/WP-0049/scorer.py` v1.0). Neither v1.0 nor v1.1 is modified.
2. Wraps v1.1 to freeze the exact end-to-end transport path BEFORE any held-out access:
   - Explicit legacy `warm=False` vs actual `label` (`warmup`/`H`/`V`/`S1`/`S2`/`D`/`Dfixed`)
     separation and filtering without relaxing held-out `(checkpoint, arm, page_id)` uniqueness.
   - Explicit checkpoint naming and optional `--expected-fitted-sha256` receipt enforcement
     (e.g., pinning selected `sidecar-0008.safetensors` SHA-256).
   - Receipt-supported depth parity: enforces non-vacuous `n_selected > 0`, held-out controller
     invariants, AND optional dev `qualify-depth.json` / `qualify-fitted-depth.json` `D0-D6`
     receipt binding before marking `repeat_efficacy_admissible_with_receipts = True`, while
     keeping stock-only `Delta_train_stock` independently admissible.
   - Clean separation of cold load (`worker.json`), excluded warm-up wall times, measured warm
     per-arm wall/native times, allocator peaks (bytes & GiB), inner `worker.active_s`, and
     outer `supervisor.elapsed_s`.
   - Zero raw OCR text or truth literals emitted in output JSON or stdout summaries.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402

WRAPPER_SCHEMA = "wp49-frozen-scoring-path/1.1"
GIB = 1 << 30
REQUIRED_DEV_DEPTH_GATES = (
    "D0_observer_neutral",
    "D1_duplicate_whole_output",
    "D2_committed_state_vs_observed_stock",
    "D3_branch_equal",
    "D4_one_entry_alias_calls_no_rollback",
    "D5_selector_fired",
    "D6_deciding_win_is_chosen",
)


def load_truth(truth_path: Path | None, truth_dir: Path | None) -> dict[str, Any]:
    """Load either one combined truth.json or a directory of per-page wp49-truth/1 JSON files."""
    if (truth_path is None) == (truth_dir is None):
        raise ValueError("Specify exactly one of truth_path or truth_dir")
    if truth_path is not None:
        return json.loads(truth_path.read_text(encoding="utf-8"))
    assert truth_dir is not None
    pages: dict[str, Any] = {}
    for p in sorted(truth_dir.glob("*.json")):
        doc = json.loads(p.read_text(encoding="utf-8"))
        pid = doc["page_id"]
        pages[pid] = {
            "family": doc.get("family", pid),
            "image_sha256": doc["image_sha256"],
            "fields": {
                fld: (doc["fields"][fld]["value"] if isinstance(doc["fields"][fld], dict) else doc["fields"][fld])
                for fld in v1_0.TARGET_FIELDS
            },
        }
    return {"pages": pages}


def inspect_dev_depth_receipt(
    path: Path,
    *,
    expected_checkpoint: str,
    expected_ckpt_sha256: str | None = None,
) -> dict[str, Any]:
    """Verify a development qualify-depth.json or qualify-fitted-depth.json receipt (D0-D6)."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    gates = doc.get("gates") or {}
    gate_results = {g: bool(gates.get(g) is True) for g in REQUIRED_DEV_DEPTH_GATES}
    ckpt_ok = doc.get("checkpoint") == expected_checkpoint
    sha_ok = (expected_ckpt_sha256 is None) or (doc.get("checkpoint_sha256") == expected_ckpt_sha256)
    n_sel_map = doc.get("n_selected") or {}
    all_n_sel_pos = bool(n_sel_map) and all(isinstance(v, int) and v > 0 for v in n_sel_map.values())
    passed = all(gate_results.values()) and ckpt_ok and sha_ok and all_n_sel_pos
    return {
        "path_name": path.name,
        "sha256": v1_0.sha256_file(path),
        "checkpoint": doc.get("checkpoint"),
        "checkpoint_sha256": doc.get("checkpoint_sha256"),
        "checkpoint_matches_expected": ckpt_ok,
        "checkpoint_sha_matches_expected": sha_ok,
        "gates": gate_results,
        "all_D0_D6_true": all(gate_results.values()),
        "n_selected_all_positive": all_n_sel_pos,
        "verified": passed,
    }


def filter_and_audit_raw_rows(
    records: list[dict[str, Any]],
    *,
    label_filter: str | None = None,
    selector_filter: str | None = None,
    include_warm_false: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Separate explicit warmups, legacy warm=False non-warmup rows, and optional label/selector filters.

    Rules:
    1. Explicit warmups (`label == "warmup"` on wp49-raw/1, or `phase == "warmup"` + `timing.is_warmup`
       on wp49-page-prediction/1) are ALWAYS excluded from measured scoring and logged separately.
    2. Legacy `warm=False` rows whose `label != "warmup"` (e.g., cold `smoke` pass with `label="smoke"`):
       - If excluded by `label_filter`, count under `excluded_by_label_or_selector_filter`.
       - Else if `include_warm_false=False` (strict default for heldout/val/dev_parity), FAIL CLOSED with
         `ValueError` so a cold non-warmup pass can never be silently dropped or pooled into warm timings.
       - Else (`include_warm_false=True`), retain for scoring while logging under `cold_non_warmup_rows`
         so cold pass wall times stay separated from warm latencies.
    """
    kept: list[dict[str, Any]] = []
    excluded_warmups: list[dict[str, Any]] = []
    cold_non_warmup_rows: list[dict[str, Any]] = []
    unexpected_warm_false: list[dict[str, Any]] = []
    excluded_by_filter = 0

    for rec in records:
        schema = rec.get("schema")
        is_native = schema == "wp49-raw/1"
        if is_native:
            lbl = rec.get("label")
            warm_false = rec.get("warm") is False
            is_explicit_warmup = lbl == "warmup"
            wall_s = rec.get("wall_s")
        else:
            lbl = None
            is_warmup_flag = bool((rec.get("timing") or {}).get("is_warmup", False))
            warm_false = is_warmup_flag
            is_explicit_warmup = is_warmup_flag and rec.get("phase") == "warmup"
            wall_s = (rec.get("timing") or {}).get("total_wall_s")

        if is_explicit_warmup:
            excluded_warmups.append(
                {
                    "page_id": rec.get("page_id"),
                    "checkpoint": rec.get("checkpoint"),
                    "arm": rec.get("arm"),
                    "label": lbl,
                    "warm": rec.get("warm") if is_native else (not is_explicit_warmup),
                    "wall_s": wall_s,
                    "reason": "explicit_warmup_label_and_warm_false" if warm_false else "explicit_warmup_label",
                }
            )
            continue

        if label_filter is not None and lbl != label_filter:
            excluded_by_filter += 1
            continue
        if selector_filter is not None and rec.get("arm") != "stock" and rec.get("selector") != selector_filter:
            excluded_by_filter += 1
            continue

        if warm_false:
            info = {
                "page_id": rec.get("page_id"),
                "checkpoint": rec.get("checkpoint"),
                "arm": rec.get("arm"),
                "phase": rec.get("phase"),
                "label": lbl,
                "warm": False,
                "wall_s": wall_s,
            }
            if not include_warm_false:
                unexpected_warm_false.append(info)
                continue
            cold_non_warmup_rows.append(info)

        kept.append(rec)

    if unexpected_warm_false:
        raise ValueError(
            "Encountered non-warmup row(s) with warm=False while include_warm_false=False "
            f"(fail-closed to prevent silent drop or warm-timing contamination): {unexpected_warm_false[:3]}"
        )

    audit = {
        "input_records_total": len(records),
        "excluded_warmups_count": len(excluded_warmups),
        "excluded_warmups": excluded_warmups,
        "excluded_warmup_wall_s_sum": sum(x["wall_s"] for x in excluded_warmups if isinstance(x.get("wall_s"), (int, float))),
        "cold_non_warmup_rows_count": len(cold_non_warmup_rows),
        "cold_non_warmup_rows": cold_non_warmup_rows,
        "cold_non_warmup_wall_s_sum": sum(
            x["wall_s"] for x in cold_non_warmup_rows if isinstance(x.get("wall_s"), (int, float))
        ),
        "excluded_by_label_or_selector_filter": excluded_by_filter,
        "measured_records_passed_to_v1_1": len(kept),
        "label_filter": label_filter,
        "selector_filter": selector_filter,
        "include_warm_false": include_warm_false,
    }
    return kept, audit


def parse_resource_receipts(
    worker_json: Path | None,
    supervisor_json: Path | None,
) -> tuple[float | None, dict[str, Any]]:
    """Extract cold load, allocator/device metadata, inner active_s, and outer elapsed_s cleanly."""
    cold_load_s: float | None = None
    audit: dict[str, Any] = {"worker": None, "supervisor": None}

    if worker_json is not None:
        w = json.loads(worker_json.read_text(encoding="utf-8"))
        ld = w.get("load") or {}
        if isinstance(ld.get("cold_load_s"), (int, float)):
            cold_load_s = float(ld["cold_load_s"])
        audit["worker"] = {
            "sha256": v1_0.sha256_file(worker_json),
            "status": w.get("status"),
            "passes": w.get("passes"),
            "active_s": w.get("active_s"),
            "cold_load_s": cold_load_s,
            "allocated_after_load_bytes": ld.get("allocated_after_load"),
            "allocated_after_load_gib": round(ld["allocated_after_load"] / GIB, 3)
            if isinstance(ld.get("allocated_after_load"), int)
            else None,
            "free_before_load_bytes": ld.get("free_before_load"),
            "deterministic_algorithms": ld.get("deterministic_algorithms"),
            "tf32_matmul": ld.get("tf32_matmul"),
            "cudnn_tf32": ld.get("cudnn_tf32"),
            "eos_observed": ld.get("eos_observed"),
            "venv_relation": (w.get("identity") or {}).get("venv_relation"),
            "preflight": w.get("preflight"),
            "postflight": w.get("postflight"),
        }

    if supervisor_json is not None:
        s = json.loads(supervisor_json.read_text(encoding="utf-8"))
        audit["supervisor"] = {
            "sha256": v1_0.sha256_file(supervisor_json),
            "phase": s.get("phase"),
            "plan_sha256": s.get("plan_sha256"),
            "exit_code": s.get("exit_code"),
            "stop_reason": s.get("stop_reason"),
            "elapsed_s": s.get("elapsed_s"),
            "output_bytes": s.get("output_bytes"),
            "worker_identity_verified": (s.get("worker_identity") or {}).get("verified"),
        }

    return cold_load_s, audit


def score_frozen_path(
    truth_doc: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    phase_filter: str = "heldout",
    label_filter: str | None = None,
    selector_filter: str | None = None,
    include_warm_false: bool = False,
    frozen_ckpt: str | None = None,
    fitted_ckpt: str | None = None,
    expected_frozen_sha256: str | None = None,
    expected_fitted_sha256: str | None = None,
    worker_json: Path | None = None,
    supervisor_json: Path | None = None,
    dev_depth_receipt: Path | None = None,
    dev_fitted_depth_receipt: Path | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Execute the frozen pre-held-out scoring path backed strictly by normative scorer_v1_1."""
    cold_load_s, res_audit = parse_resource_receipts(worker_json, supervisor_json)
    filtered_rows, row_audit = filter_and_audit_raw_rows(
        records,
        label_filter=label_filter,
        selector_filter=selector_filter,
        include_warm_false=include_warm_false,
    )

    # Delegate scoring strictly to frozen normative v1.1
    base = v1_1.score_predictions_v1_1(
        truth_doc,
        filtered_rows,
        phase_filter=phase_filter,
        frozen_ckpt=frozen_ckpt,
        fitted_ckpt=fitted_ckpt,
        cold_load_s=cold_load_s,
        alpha=alpha,
    )

    resolved_frozen = base["frozen_checkpoint_name"]
    resolved_fitted = base["fitted_checkpoint_name"]

    # Restrict post-v1.1 SHA and repeat audits to the exact rows whose canonical phase matched phase_filter
    scored_rows: list[dict[str, Any]] = []
    for i, r in enumerate(filtered_rows, start=1):
        adapted, _ = v1_1.adapt_or_validate_record(r, i, cold_load_s=cold_load_s)
        if adapted.get("phase") == phase_filter:
            scored_rows.append(r)

    # Enforce per-checkpoint SHA-256 uniformity and fail-closed expected SHA pinning
    ckpt_sha_audit: dict[str, Any] = {
        "expected_frozen_sha256": expected_frozen_sha256,
        "expected_fitted_sha256": expected_fitted_sha256,
        "observed_by_checkpoint": {},
        "verified": True,
    }
    for r in scored_rows:
        ck = r.get("checkpoint")
        sha = r.get("checkpoint_sha256") if r.get("schema") == "wp49-raw/1" else r.get("checkpoint_receipt_sha256")
        ckpt_sha_audit["observed_by_checkpoint"].setdefault(ck, set()).add(sha)
    ckpt_sha_audit["observed_by_checkpoint"] = {
        ck: sorted(v, key=lambda x: "" if x is None else str(x)) for ck, v in ckpt_sha_audit["observed_by_checkpoint"].items()
    }
    for ck, obs_shas in ckpt_sha_audit["observed_by_checkpoint"].items():
        if len(obs_shas) != 1:
            ckpt_sha_audit["verified"] = False
            raise ValueError(f"Non-uniform checkpoint_sha256 values observed for checkpoint {ck!r}: {obs_shas}")

    for label_role, ck_name, exp_sha in (
        ("frozen", resolved_frozen, expected_frozen_sha256),
        ("fitted", resolved_fitted, expected_fitted_sha256),
    ):
        if exp_sha is not None:
            if ck_name not in ckpt_sha_audit["observed_by_checkpoint"]:
                ckpt_sha_audit["verified"] = False
                raise ValueError(
                    f"Expected {label_role} checkpoint {ck_name!r} (sha={exp_sha}) not present in scored rows "
                    f"(observed checkpoints={sorted(ckpt_sha_audit['observed_by_checkpoint'])})"
                )
            obs_shas = ckpt_sha_audit["observed_by_checkpoint"][ck_name]
            if obs_shas != [exp_sha]:
                ckpt_sha_audit["verified"] = False
                raise ValueError(
                    f"{label_role.capitalize()} checkpoint SHA mismatch for {ck_name!r}: "
                    f"observed={obs_shas}, expected={[exp_sha]}"
                )

    # Receipt-supported depth parity admissibility (separate from stock-only Delta_train_stock!)
    dev_receipts: dict[str, Any] = {}
    if dev_depth_receipt is not None:
        dev_receipts[resolved_frozen] = inspect_dev_depth_receipt(
            dev_depth_receipt, expected_checkpoint=resolved_frozen, expected_ckpt_sha256=expected_frozen_sha256
        )
    if dev_fitted_depth_receipt is not None:
        dev_receipts[resolved_fitted] = inspect_dev_depth_receipt(
            dev_fitted_depth_receipt, expected_checkpoint=resolved_fitted, expected_ckpt_sha256=expected_fitted_sha256
        )

    # Collect per-(ckpt, arm) repeat non-vacuity and per-arm resource breakdown cleanly
    repeat_stats_by_ckpt: dict[str, dict[str, Any]] = {}
    per_arm_resources: dict[str, dict[str, Any]] = {}
    for arm_key, arm_summ in base["arms"].items():
        rsrc = arm_summ.get("resources") or {}
        pa = rsrc.get("peak_allocated_bytes_max")
        pr = rsrc.get("peak_reserved_bytes_max")
        per_arm_resources[arm_key] = {
            "warm_wall_s_n": rsrc.get("warm_wall_s_n"),
            "warm_wall_s_median": rsrc.get("warm_wall_s_median"),
            "warm_wall_s_mean": rsrc.get("warm_wall_s_mean"),
            "warm_wall_s_max": rsrc.get("warm_wall_s_max"),
            "cold_load_s_values": rsrc.get("cold_load_s_values"),
            "output_tokens_total": rsrc.get("output_tokens_total"),
            "selected_positions_sum": rsrc.get("selected_positions_sum"),
            "peak_allocated_bytes_max": pa,
            "peak_allocated_gib_max": round(pa / GIB, 3) if isinstance(pa, int) else None,
            "peak_reserved_bytes_max": pr,
            "peak_reserved_gib_max": round(pr / GIB, 3) if isinstance(pr, int) else None,
        }

    for r in scored_rows:
        if r.get("arm") == "repeat":
            ck = r.get("checkpoint")
            st = repeat_stats_by_ckpt.setdefault(
                ck, {"present": True, "selected_positions_sum": 0, "rollbacks_sum": 0, "zero_selected_pages": []}
            )
            if r.get("schema") == "wp49-raw/1":
                d = r.get("depth") or {}
                ns = int(d.get("n_selected", 0) or 0)
                rb = int(d.get("rollbacks", 0) or 0)
            else:
                d = r.get("depth_checks") or {}
                ns = int(d.get("selected_positions_count", 0) or 0)
                rb = int(d.get("rollbacks", 0) or 0)
            st["selected_positions_sum"] += ns
            st["rollbacks_sum"] += rb
            if ns == 0:
                st["zero_selected_pages"].append(r.get("page_id"))

    res_audit["excluded_warmup_wall_s_sum"] = row_audit["excluded_warmup_wall_s_sum"]
    res_audit["cold_non_warmup_wall_s_sum"] = row_audit["cold_non_warmup_wall_s_sum"]
    res_audit["per_arm_warm_resources"] = per_arm_resources

    receipt_parity: dict[str, Any] = {}
    for ckpt, par in base["parity_checks"].items():
        modes = par.get("committed_state_verification_modes") or []
        direct_obs = all(m in ("duplicate_vs_observe_stock", "duplicate_vs_stock_direct") for m in modes) and bool(modes)
        dev_rec = dev_receipts.get(ckpt)
        dev_ok = bool(dev_rec and dev_rec["verified"])
        rep_st = repeat_stats_by_ckpt.get(ckpt)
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
            reasons.append("missing_or_failed_dev_D0_D6_receipt")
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
            "dev_D0_D6_receipt_verified": dev_ok,
            "repeat_efficacy_admissible_with_receipts": admissible,
            "blocking_reasons": reasons,
        }

    # Update repeat contrast & interaction admissibility flags cleanly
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
        "normative_engine": {
            "v1_0_file": "scorer.py",
            "v1_0_sha256": v1_0.sha256_file(HERE / "scorer.py"),
            "v1_1_file": "scorer_v1_1.py",
            "v1_1_sha256": v1_0.sha256_file(HERE / "scorer_v1_1.py"),
            "wrapper_sha256": v1_0.sha256_file(Path(__file__).resolve()),
        },
        "transport_audit": row_audit,
        "checkpoint_sha_audit": ckpt_sha_audit,
        "resource_receipts": res_audit,
        "dev_depth_receipts": dev_receipts,
        "receipt_supported_parity": receipt_parity,
        "stock_train_contrast_independent_of_depth": "Delta_train_stock" in base["contrasts"],
        "score": base,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0049 frozen pre-held-out scoring path wrapper around v1.1.")
    ap.add_argument("--predictions", required=True, help="Path to frozen raw.jsonl / predictions JSONL.")
    ap.add_argument("--out", required=True, help="Output aggregate score JSON path.")
    ap.add_argument("--truth", default=None, help="Path to combined truth.json (e.g. sealed/truth.json).")
    ap.add_argument("--truth-dir", default=None, help="Directory of per-page wp49-truth/1 JSON files (dev only).")
    ap.add_argument("--phase", default="heldout", help="Canonical phase filter (heldout|val|dev_parity|warmup).")
    ap.add_argument("--label", default=None, help="Optional native label filter (e.g. H, V, S1, D).")
    ap.add_argument("--selector", default=None, help="Optional native selector filter for non-stock arms.")
    ap.add_argument("--include-warm-false", action="store_true", help="Include legacy warm=False non-warmup rows (smoke audit only).")
    ap.add_argument("--frozen-ckpt", default=None)
    ap.add_argument("--fitted-ckpt", default=None)
    ap.add_argument("--expected-frozen-sha256", default=None)
    ap.add_argument("--expected-fitted-sha256", default=None)
    ap.add_argument("--worker-json", default=None)
    ap.add_argument("--supervisor-json", default=None)
    ap.add_argument("--dev-depth-receipt", default=None)
    ap.add_argument("--dev-fitted-depth-receipt", default=None)
    ap.add_argument("--commitments", default=None, help="Optional sealed-commitments.json to verify pre-scoring.")
    ap.add_argument("--input-dir", default=None, help="Required with --commitments to verify blind PNG/pages.json hashes.")
    args = ap.parse_args(argv)

    if args.commitments:
        if not args.input_dir:
            raise SystemExit("--input-dir is required with --commitments")
        rc = v1_0.verify_commitments_cli(
            argparse.Namespace(commitments=args.commitments, input_dir=args.input_dir, truth=args.truth)
        )
        if rc != 0:
            return rc

    truth_doc = load_truth(Path(args.truth) if args.truth else None, Path(args.truth_dir) if args.truth_dir else None)
    records = [json.loads(ln) for ln in Path(args.predictions).read_text(encoding="utf-8").splitlines() if ln.strip()]

    out_doc = score_frozen_path(
        truth_doc,
        records,
        phase_filter=args.phase,
        label_filter=args.label,
        selector_filter=args.selector,
        include_warm_false=args.include_warm_false,
        frozen_ckpt=args.frozen_ckpt,
        fitted_ckpt=args.fitted_ckpt,
        expected_frozen_sha256=args.expected_frozen_sha256,
        expected_fitted_sha256=args.expected_fitted_sha256,
        worker_json=Path(args.worker_json) if args.worker_json else None,
        supervisor_json=Path(args.supervisor_json) if args.supervisor_json else None,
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
                "arms": list(out_doc["score"]["arms"].keys()),
                "warmups_excluded": out_doc["transport_audit"]["excluded_warmups_count"],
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
