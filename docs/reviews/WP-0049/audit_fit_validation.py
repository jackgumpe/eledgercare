"""Independent CPU-only development audit of WP-0049 fit-validation artifacts.

Privacy & custody invariants:
- Reads private development outputs under ~/eLedgerCare-Speed/WP-0049/review/inputs/fit-validation/
  locally; NEVER emits raw OCR text, target transcripts, literal field values, or PNG bytes.
- Outputs ONLY safe aggregate JSON (hashes, tensor shapes/dtypes/norms, update/grad/loss numbers,
  aggregate C/X/A/Fl codes, non-literal reason tags, timing/memory receipts, parity/selection checks).
- Zero GPU access (CUDA_VISIBLE_DEVICES=-1, torch.cuda.is_initialized() verified False before/after),
  zero model loads, zero access to sealed/ held-out data or partner author/ scratch.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import statistics
import struct
import sys
from pathlib import Path
from typing import Any

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402

FIT_DIR = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs" / "fit-validation"
CAND_COMMITMENT = (
    Path.home()
    / "eLedgerCare-Speed"
    / "WP-0049"
    / "review"
    / "inputs"
    / "operational-r3"
    / "docs"
    / "research"
    / "WP-0049"
    / "commitments"
    / "fixtures.json"
)
EXPECTED_FIT_PLAN_SHA = "aade9d701e36031d8d0c3499e6b3971a24004e1bfb5fec690ba708bba032238a"
GIB = 1 << 30


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def canon_sha(obj: Any) -> str:
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def read_safetensors_header(path: Path) -> dict[str, Any]:
    with path.open("rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n).decode("utf-8"))
    return header


def tensor_sha_raw(torch: Any, t: Any) -> str:
    return hashlib.sha256(t.detach().to("cpu").contiguous().reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()


def audit_delivery_and_manifest() -> dict[str, Any]:
    delivery = json.loads((FIT_DIR / "delivery.json").read_text(encoding="utf-8"))
    if isinstance(delivery.get("files"), dict):
        files_map = delivery["files"]
    else:
        files_map = {k: v for k, v in delivery.items() if isinstance(v, str) and len(v) == 64}
    checked = 0
    mismatches: list[str] = []
    for rel, info in sorted(files_map.items()):
        p = FIT_DIR / rel.replace("\\", "/")
        if not p.is_file():
            mismatches.append(f"MISSING:{rel}")
            continue
        exp_sha = info["sha256"] if isinstance(info, dict) else info
        exp_bytes = info.get("bytes") if isinstance(info, dict) else None
        if sha256_file(p) != exp_sha or (exp_bytes is not None and p.stat().st_size != exp_bytes):
            mismatches.append(f"MISMATCH:{rel}")
            continue
        checked += 1

    manifest_sha = sha256_file(FIT_DIR / "manifest.json")
    comm = json.loads(CAND_COMMITMENT.read_text(encoding="utf-8"))
    manifest = json.loads((FIT_DIR / "manifest.json").read_text(encoding="utf-8"))
    pages = manifest["pages"]
    tr_fams = sorted({p["family"] for p in pages if p["split"] == "train"})
    va_fams = sorted({p["family"] for p in pages if p["split"] == "val"})

    plan = json.loads((FIT_DIR / "plan.json").read_text(encoding="utf-8"))
    plan_sha = canon_sha(plan)

    # Extract only safe metadata keys from delivery.json
    safe_delivery_meta = {
        k: v
        for k, v in delivery.items()
        if k not in ("files",) and isinstance(v, (str, int, float, bool, type(None)))
    }
    return {
        "delivery_meta": safe_delivery_meta,
        "delivery_files_verified": checked,
        "delivery_files_expected": len(files_map),
        "delivery_passed": len(mismatches) == 0 and checked == len(files_map),
        "delivery_mismatches": mismatches,
        "manifest_sha256": manifest_sha,
        "manifest_matches_public_commitment": manifest_sha == comm["manifest_sha256"],
        "train_pages": sum(p["split"] == "train" for p in pages),
        "val_pages": sum(p["split"] == "val" for p in pages),
        "train_families": tr_fams,
        "val_families": va_fams,
        "families_disjoint": len(set(tr_fams) & set(va_fams)) == 0,
        "plan_sha256": plan_sha,
        "plan_matches_frozen_fit_sha": plan_sha == EXPECTED_FIT_PLAN_SHA,
        "plan_candidate_tree": plan.get("candidate_tree"),
        "plan_phase_limits": plan.get("phase_limits"),
    }


def audit_sidecars_cpu(fit_doc: dict[str, Any]) -> dict[str, Any]:
    import torch
    from safetensors.torch import load_file

    if os.environ.get("CUDA_VISIBLE_DEVICES") != "-1" or torch.cuda.is_initialized():
        raise RuntimeError("CUDA must remain hidden and uninitialized")

    cuda_before = torch.cuda.is_initialized()
    g = torch.Generator(device="cpu").manual_seed(49)
    A0 = torch.randn(16, 1280, generator=g, dtype=torch.float32) / math.sqrt(1280)
    A0_sha = tensor_sha_raw(torch, A0)
    B0_sha = tensor_sha_raw(torch, torch.zeros(129280, 16, dtype=torch.float32))

    loaded: dict[str, dict[str, Any]] = {}
    out: dict[str, Any] = {
        "cuda_initialized_before": cuda_before,
        "reconstructed_A0_sha256": A0_sha,
        "reconstructed_B0_sha256": B0_sha,
        "A0_sha_matches_fit_training": A0_sha == fit_doc["training"]["A0_sha256"],
        "B0_sha_matches_fit_training": B0_sha == fit_doc["training"]["B0_sha256"],
        "checkpoints": {},
    }

    for k_str, fname in (("8", "sidecar-0008.safetensors"), ("16", "sidecar-0016.safetensors")):
        p = FIT_DIR / fname
        f_sha = sha256_file(p)
        hdr = read_safetensors_header(p)
        meta = hdr.get("__metadata__", {})
        tensors = load_file(str(p), device="cpu")
        loaded[k_str] = tensors
        ck_rec = fit_doc["checkpoints"][k_str]

        A, B = tensors["A"], tensors["B"]
        A_sha, B_sha = tensor_sha_raw(torch, A), tensor_sha_raw(torch, B)
        out["checkpoints"][k_str] = {
            "file": fname,
            "bytes": p.stat().st_size,
            "file_sha256": f_sha,
            "file_sha_matches_fit_json": f_sha == ck_rec["sha256"],
            "header_metadata": meta,
            "tensor_names": sorted(tensors.keys()),
            "A": {
                "shape": list(A.shape),
                "dtype": str(A.dtype),
                "nbytes": A.numel() * A.element_size(),
                "all_finite": bool(torch.isfinite(A).all()),
                "l2_norm": float(A.norm()),
                "absmax": float(A.abs().max()),
                "delta_from_A0_l2": float((A - A0).norm()),
                "sha256": A_sha,
                "sha_matches_fit_json": A_sha == ck_rec["A_sha256"],
            },
            "B": {
                "shape": list(B.shape),
                "dtype": str(B.dtype),
                "nbytes": B.numel() * B.element_size(),
                "all_finite": bool(torch.isfinite(B).all()),
                "nonzero_elements": int((B != 0).sum()),
                "total_elements": int(B.numel()),
                "l2_norm": float(B.norm()),
                "absmax": float(B.abs().max()),
                "sha256": B_sha,
                "sha_matches_fit_json": B_sha == ck_rec["B_sha256"],
            },
        }

    out["k16_minus_k8_A_l2"] = float((loaded["16"]["A"] - loaded["8"]["A"]).norm())
    out["k16_minus_k8_B_l2"] = float((loaded["16"]["B"] - loaded["8"]["B"]).norm())
    out["selected_in_fit_json"] = {
        "k": fit_doc["selected"]["k"],
        "sha256": fit_doc["selected"]["sha256"],
        "rule": fit_doc["selected"]["rule"],
        "selected_sha_matches_disk_file": (
            fit_doc["selected"]["sha256"] == out["checkpoints"][str(fit_doc["selected"]["k"])]["file_sha256"]
        ),
    }
    out["cuda_initialized_after"] = torch.cuda.is_initialized()
    if out["cuda_initialized_after"]:
        raise RuntimeError("CUDA became initialized during CPU sidecar audit!")
    return out


def audit_worker_supervisor_and_training(fit_doc: dict[str, Any]) -> dict[str, Any]:
    wrk = json.loads((FIT_DIR / "worker.json").read_text(encoding="utf-8"))
    sup = json.loads((FIT_DIR / "supervisor.json").read_text(encoding="utf-8"))

    # Teacher-forced extraction summary (no raw text)
    tf_rows = fit_doc["tf"]
    tf_summary: dict[str, Any] = {}
    for split in ("train", "val"):
        sub = [r for r in tf_rows if r["split"] == split]
        tf_summary[split] = {
            "pages": len(sub),
            "tf_s_sum": sum(r["tf_s"] for r in sub),
            "tf_s_mean": statistics.mean(r["tf_s"] for r in sub),
            "total_tokens": sum(r["n"] for r in sub),
            "prompt_tokens_min_max": [min(r["prompt_tokens"] for r in sub), max(r["prompt_tokens"] for r in sub)],
            **{
                f"{kind}_guarded_match": f"{sum(r[f'guarded_match_{kind}'] for r in sub)}/{sum(r[f'n_{kind}'] for r in sub)}"
                for kind in ("field", "box", "other", "eos")
            },
            **{
                f"{kind}_raw_match": f"{sum(r[f'raw_match_{kind}'] for r in sub)}/{sum(r[f'n_{kind}'] for r in sub)}"
                for kind in ("field", "box", "other", "eos")
            },
        }

    updates = fit_doc["training"]["updates"]
    obs = sup.get("observations") or []
    rej_exes = sorted({d.get("exe") for item in obs for d in item.get("unowned_descendants", []) if isinstance(d, dict)})

    load = wrk.get("load") or {}
    return {
        "worker": {
            "status": wrk.get("status"),
            "passes": wrk.get("passes"),
            "active_s": wrk.get("active_s"),
            "preflight": wrk.get("preflight"),
            "postflight": wrk.get("postflight"),
            "venv_relation": (wrk.get("identity") or {}).get("venv_relation"),
            "env_determinism": {
                k: ((wrk.get("identity") or {}).get("env") or {}).get(k)
                for k in ("CUBLAS_WORKSPACE_CONFIG", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "TOKENIZERS_PARALLELISM", "PATHEXT")
            },
            "load": {
                "cold_load_s": load.get("cold_load_s"),
                "torch": load.get("torch"),
                "cuda": load.get("cuda"),
                "device": load.get("device"),
                "free_before_load_bytes": load.get("free_before_load"),
                "allocated_after_load_bytes": load.get("allocated_after_load"),
                "allocated_after_load_gib": round(load.get("allocated_after_load", 0) / GIB, 3),
                "lm_head": load.get("lm_head"),
                "deterministic_algorithms": load.get("deterministic_algorithms"),
                "tf32_matmul": load.get("tf32_matmul"),
                "cudnn_tf32": load.get("cudnn_tf32"),
                "grad_enabled_params": load.get("grad_enabled_params"),
                "eos_observed": load.get("eos_observed"),
                "dynamic_modules_count": len(load.get("modules") or {}),
            },
        },
        "supervisor": {
            "phase": sup.get("phase"),
            "plan_sha256": sup.get("plan_sha256"),
            "exit_code": sup.get("exit_code"),
            "stop_reason": sup.get("stop_reason"),
            "elapsed_s": sup.get("elapsed_s"),
            "output_bytes": sup.get("output_bytes"),
            "start_utc": sup.get("start_utc"),
            "end_utc": sup.get("end_utc"),
            "worker_identity_verified": (sup.get("worker_identity") or {}).get("verified"),
            "worker_identity_why": (sup.get("worker_identity") or {}).get("why"),
            "initial_device": sup.get("initial_device"),
            "last_device": sup.get("last_device"),
            "packet_usage_before": sup.get("packet_usage_before"),
            "observations_count": len(obs),
            "observations_unowned_exes": rej_exes,
        },
        "tf_extraction_summary": tf_summary,
        "training_recipe_and_trajectory": {
            "recipe": fit_doc["recipe"],
            "documents": fit_doc["training"]["documents"],
            "families": fit_doc["training"]["families"],
            "n_updates": len(updates),
            "update1_gradA_zero_gradB_pos": updates[0]["grad_norm_A"] == 0.0 and updates[0]["grad_norm_B"] > 0.0,
            "updates_2_to_16_both_grads_pos": all(u["grad_norm_A"] > 0.0 and u["grad_norm_B"] > 0.0 for u in updates[1:]),
            "all_grads_and_losses_finite": all(
                math.isfinite(u["loss_before_step"]) and math.isfinite(u["grad_norm_total_preclip"]) for u in updates
            ),
            "loss_update1": updates[0]["loss_before_step"],
            "loss_update8": updates[7]["loss_before_step"],
            "loss_update16": updates[15]["loss_before_step"],
            "grad_norm_B_update1": updates[0]["grad_norm_B"],
            "grad_norm_A_update2": updates[1]["grad_norm_A"],
            "grad_norm_total_preclip_min_max": [
                min(u["grad_norm_total_preclip"] for u in updates),
                max(u["grad_norm_total_preclip"] for u in updates),
            ],
            "updates_table": updates,
            "adam_state": fit_doc["training"]["adam_state"],
            "train_optimizer_s": fit_doc["train_s"],
            "train_peak_allocated_bytes": fit_doc["train_peak_allocated"],
            "train_peak_allocated_gib": round(fit_doc["train_peak_allocated"] / GIB, 3),
            "checks": fit_doc["checks"],
            "val_tf_loss": fit_doc["val_tf_loss"],
            "checkpoint_val_logit_deltas": {
                k: {
                    "val_logit_delta_absmax": c["val_logit_delta_absmax"],
                    "val_argmax_changed": c["val_argmax_changed"],
                    "reload_equal": c["reload_equal"],
                }
                for k, c in fit_doc["checkpoints"].items()
            },
        },
        "author_val_selection": {
            "val_rates": fit_doc["val_rates"],
            "val_paired_vs_theta0": fit_doc["val_paired_vs_theta0"],
            "selected": fit_doc["selected"],
        },
    }


def audit_validation_rescore_and_timings(fit_doc: dict[str, Any]) -> dict[str, Any]:
    wrk = json.loads((FIT_DIR / "worker.json").read_text(encoding="utf-8"))
    cold_load_s = (wrk.get("load") or {}).get("cold_load_s")

    # Build combined in-memory validation truth from the 6 private truth/*.json files (NEVER emitted!)
    truth_pages: dict[str, Any] = {}
    family_map: dict[str, str] = {}
    for tf in sorted((FIT_DIR / "truth").glob("*.json")):
        td = json.loads(tf.read_text(encoding="utf-8"))
        pid = td["page_id"]
        family_map[pid] = td["family"]
        truth_pages[pid] = {
            "family": td["family"],
            "image_sha256": td["image_sha256"],
            "fields": {fld: td["fields"][fld]["value"] for fld in v1_0.TARGET_FIELDS},
        }
    truth_doc = {"pages": truth_pages}

    raw_rows = [
        json.loads(line)
        for line in (FIT_DIR / "raw.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    # Raw row transport & timing/memory summary (STRICTLY ZERO raw_text or literal values!)
    warmup_rows = [r for r in raw_rows if not r.get("warm", True)]
    val_rows = [r for r in raw_rows if r.get("warm", True) and r.get("label") == "V"]

    per_arm_raw: dict[str, Any] = {}
    for ckpt in sorted({r["checkpoint"] for r in val_rows}):
        sub = [r for r in val_rows if r["checkpoint"] == ckpt]
        walls = [r["wall_s"] for r in sub]
        ntoks = [r["n_tokens"] for r in sub if isinstance(r.get("n_tokens"), int)]
        palloc = [r["peak_allocated_bytes"] for r in sub]
        presv = [r["peak_reserved_bytes"] for r in sub]
        dfree = [r["device_free_after"] for r in sub]
        per_arm_raw[ckpt] = {
            "n_rows": len(sub),
            "labels": sorted({r.get("label") for r in sub}),
            "statuses": {s: sum(r["status"] == s for r in sub) for s in sorted({r["status"] for r in sub})},
            "finish_reasons": {
                str(fr): sum(r.get("finish_reason") == fr for r in sub) for fr in sorted({str(r.get("finish_reason")) for r in sub})
            },
            "wall_s_sum": sum(walls),
            "wall_s_median": statistics.median(walls),
            "wall_s_mean": statistics.mean(walls),
            "wall_s_min_max": [min(walls), max(walls)],
            "native_time_s_sum": sum(r["native_time_s"] for r in sub if isinstance(r.get("native_time_s"), (int, float))),
            "native_prefill_s_mean": statistics.mean(r["native_prefill_s"] for r in sub if isinstance(r.get("native_prefill_s"), (int, float))),
            "n_tokens_sum": sum(ntoks),
            "n_tokens_min_max": [min(ntoks), max(ntoks)] if ntoks else None,
            "peak_allocated_bytes_max": max(palloc),
            "peak_allocated_gib_max": round(max(palloc) / GIB, 3),
            "peak_reserved_bytes_max": max(presv),
            "peak_reserved_gib_max": round(max(presv) / GIB, 3),
            "device_free_after_bytes_min": min(dfree),
            "device_free_after_gib_min": round(min(dfree) / GIB, 3),
            "within_10gib_allocator_cap": max(presv) <= 10 * GIB,
            "above_2gib_device_free_floor": min(dfree) >= 2 * GIB,
        }

    # Independent scoring with frozen v1.1 (exact phase="val", explicit label="V" verification)
    assert all(r.get("label") == "V" for r in val_rows)
    res_v1_1_k8 = v1_1.score_predictions_v1_1(
        truth_doc, raw_rows, phase_filter="val", frozen_ckpt="theta0-stock", fitted_ckpt="fitted-k8", cold_load_s=cold_load_s
    )
    res_v1_1_k16 = v1_1.score_predictions_v1_1(
        truth_doc, raw_rows, phase_filter="val", frozen_ckpt="theta0-stock", fitted_ckpt="fitted-k16", cold_load_s=cold_load_s
    )

    # Also compute per-(page, field) SAFE non-literal outcome codes + reason + mechanisms under v1.0 and v1.1
    # (NEVER emit `extracted` or `truth` strings!)
    per_arm_safe_codes: dict[str, dict[str, Any]] = {}
    v1_0_arm_counts: dict[str, dict[str, int]] = {}
    v1_0_arm_eq_fam: dict[str, float] = {}
    v1_1_arm_eq_fam: dict[str, float] = {}

    for ckpt in ("theta0-stock", "fitted-k8", "fitted-k16"):
        sub = [r for r in val_rows if r["checkpoint"] == ckpt]
        safe_grid: dict[str, Any] = {}
        c0_tot = {"C": 0, "X": 0, "A": 0, "Fl": 0}
        fam_ex0: dict[str, list[int]] = {}
        fam_ex1: dict[str, list[int]] = {}
        for raw_r in sorted(sub, key=lambda x: x["page_id"]):
            pid = raw_r["page_id"]
            fam = family_map[pid]
            ad, errs = v1_1.adapt_or_validate_record(raw_r, 1, cold_load_s=cold_load_s)
            if errs:
                raise RuntimeError(f"Adapter error on {ckpt}/{pid}: {errs}")
            ok_raw = ad["status"] == "ok" and ad["finish_reason"] == "stop" and isinstance(ad.get("raw_text"), str) and ad["raw_text"].strip()
            e0 = v1_0.extract_fields(ad["raw_text"]) if ok_raw else None
            e1 = v1_1.extract_fields_v1_1(ad["raw_text"]) if ok_raw else None
            safe_grid[pid] = {"family": fam, "status": ad["status"], "finish_reason": ad["finish_reason"], "fields": {}}
            for fld in v1_0.TARGET_FIELDS:
                tval = truth_pages[pid]["fields"][fld]
                o0 = v1_0.classify_field_outcome(ad, e0[fld] if e0 else None, tval)
                o1 = v1_0.classify_field_outcome(ad, e1[fld] if e1 else None, tval)
                c0_tot[o0["outcome"]] += 1
                fam_ex0.setdefault(fam, []).append(o0["exact"])
                fam_ex1.setdefault(fam, []).append(o1["exact"])
                safe_grid[pid]["fields"][fld] = {
                    "v1_0_outcome": o0["outcome"],
                    "v1_0_reason": o0["reason"],
                    "v1_1_outcome": o1["outcome"],
                    "v1_1_reason": o1["reason"],
                    "v1_1_mechanisms": o1.get("mechanisms", []),
                }
        per_arm_safe_codes[ckpt] = safe_grid
        v1_0_arm_counts[ckpt] = c0_tot
        v1_0_arm_eq_fam[ckpt] = sum(sum(v) / len(v) for v in fam_ex0.values()) / len(fam_ex0)
        v1_1_arm_eq_fam[ckpt] = sum(sum(v) / len(v) for v in fam_ex1.values()) / len(fam_ex1)

    # Compare selection rule under v1.1 vs author fit.json
    best_v1_1_k = min((8, 16), key=lambda k: (-v1_1_arm_eq_fam[f"fitted-k{k}"], k))
    author_val_rates = fit_doc["val_rates"]

    return {
        "raw_jsonl_row_counts": {
            "total": len(raw_rows),
            "warmup_rows": len(warmup_rows),
            "warmup_wall_s": [r["wall_s"] for r in warmup_rows],
            "warmup_pages": [r["page_id"] for r in warmup_rows],
            "val_rows": len(val_rows),
        },
        "per_arm_raw_telemetry": per_arm_raw,
        "v1_1_arm_summaries": res_v1_1_k16["arms"],
        "v1_1_contrasts_vs_theta0": {
            "theta0_to_fitted_k8": res_v1_1_k8["contrasts"]["Delta_train_stock"],
            "theta0_to_fitted_k16": res_v1_1_k16["contrasts"]["Delta_train_stock"],
        },
        "v1_0_counts_and_eq_family_rates": {
            "counts": v1_0_arm_counts,
            "equal_family_exact": v1_0_arm_eq_fam,
        },
        "v1_1_vs_author_comparison": {
            "author_val_rates_equal_family": author_val_rates,
            "v1_1_val_rates_equal_family": v1_1_arm_eq_fam,
            "exact_rate_match_per_arm": {
                k: abs(author_val_rates[k] - v1_1_arm_eq_fam[k]) < 1e-12 for k in ("theta0-stock", "fitted-k8", "fitted-k16")
            },
            "author_selected_k": fit_doc["selected"]["k"],
            "v1_1_rule_would_select_k": best_v1_1_k,
            "selection_agrees": fit_doc["selected"]["k"] == best_v1_1_k,
        },
        "per_page_safe_codes_no_literals": per_arm_safe_codes,
    }


def main() -> int:
    fit_doc = json.loads((FIT_DIR / "fit.json").read_text(encoding="utf-8"))
    report = {
        "schema": "wp49-fit-validation-audit/1",
        "scorer_v1_0_sha256": sha256_file(HERE / "scorer.py"),
        "scorer_v1_1_sha256": sha256_file(HERE / "scorer_v1_1.py"),
        "delivery_and_manifest": audit_delivery_and_manifest(),
        "sidecars_cpu_audit": audit_sidecars_cpu(fit_doc),
        "worker_supervisor_training": audit_worker_supervisor_and_training(fit_doc),
        "validation_rescore_and_telemetry": audit_validation_rescore_and_timings(fit_doc),
    }

    # Explicit structural + value privacy guard:
    # 1. No raw-content keys anywhere in report
    # 2. No dollar literal anywhere in serialized JSON
    # 3. No leaf string equal to any Reference/Amount literal
    bad_keys = {"raw_text", "token_ids", "extracted", "transcript", "blocks"}
    truth_vals: set[str] = set()
    dollar_vals: set[str] = set()
    for tf in sorted((FIT_DIR / "truth").glob("*.json")):
        td = json.loads(tf.read_text(encoding="utf-8"))
        for fld in v1_0.TARGET_FIELDS:
            val = td["fields"][fld]["value"]
            truth_vals.add(val)
            if "$" in val:
                dollar_vals.add(val)

    def _walk(obj: Any) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in bad_keys:
                    raise RuntimeError(f"Privacy guard: forbidden key {k!r} in audit report")
                _walk(v)
        elif isinstance(obj, list):
            for item in obj:
                _walk(item)
        elif isinstance(obj, str):
            if obj in truth_vals:
                raise RuntimeError("Privacy guard: literal truth value matched a report string leaf")

    _walk(report)
    out_text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    for dv in dollar_vals:
        if dv in out_text:
            raise RuntimeError("Privacy guard: dollar literal appeared in serialized audit JSON")

    out_path = HERE / "fit-validation-audit.json"
    out_path.write_text(out_text, encoding="utf-8")
    print(out_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
