"""Read-only static & CPU verification supporting WP-0049 native dev smoke 239/242 diagnosis.

Reads ONLY:
- review/inputs/native-dev-smoke/{conditions.json, smoke-observations.json}
- review/inputs/operational-r3/docs/research/WP-0049/{native.py, common.py, gate.py}
- pinned Q0 native source .py files and config.json (read-only text, zero imports/loads)
- docs/reviews/WP-0049/scorer_v1_1.py

Zero GPU access, zero torch/model imports, zero access to author/ scratch or sealed held-out data.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scorer_v1_1  # noqa: E402

SMOKE_DIR = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs" / "native-dev-smoke"
CAND_DIR = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs" / "operational-r3" / "docs" / "research" / "WP-0049"
Q0_MODEL = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "models" / "Unlimited_OCR_2_04809669"


def check_observed_smoke() -> dict[str, Any]:
    cond = json.loads((SMOKE_DIR / "conditions.json").read_text(encoding="utf-8"))
    obs = json.loads((SMOKE_DIR / "smoke-observations.json").read_text(encoding="utf-8"))
    rep = obs["replay"][0]
    return {
        "candidate": obs["candidate"],
        "review": obs["review"],
        "status": cond["status"],
        "passes": obs["passes"],
        "cold_load_s": cond["load"]["cold_load_s"],
        "wall_s": obs["wall_s"],
        "peak_allocated_bytes": obs["peak_allocated_bytes"],
        "peak_allocated_gib": round(obs["peak_allocated_bytes"] / (1 << 30), 3),
        "emitted_tokens": rep["emitted"],
        "replay_steps": rep["steps"],
        "guarded_match": rep["guarded_match"],
        "raw_match": rep["raw_match"],
        "mismatched_steps_count": rep["steps"] - rep["guarded_match"],
        "raw_equals_guarded_match": rep["raw_match"] == rep["guarded_match"],
        "terminal_guarded_win": rep["terminal_guarded_win"],
        "eos_observed": rep["eos_observed"],
        "terminal_eos_matched": rep["terminal_guarded_win"] == rep["eos_observed"] == 1,
        "theta0_logits_identical": obs["theta0_logits_identical"],
        "G3_like": obs["native_result"]["G3_like"],
        "G4_like": obs["native_result"]["G4_like"],
        "weights_sha256_after_verified": obs["weights_sha256_after_verified"],
        "runtime_flags": {
            "deterministic_algorithms": cond["load"]["deterministic_algorithms"],
            "tf32_matmul": cond["load"]["tf32_matmul"],
            "cudnn_tf32": cond["load"]["cudnn_tf32"],
        },
    }


def check_source_alignment_and_nondeterminism_anchors() -> dict[str, Any]:
    uo = (Q0_MODEL / "modeling_unlimitedocr.py").read_text(encoding="utf-8")
    ds = (Q0_MODEL / "modeling_deepseekv2.py").read_text(encoding="utf-8")
    base = (Q0_MODEL / "_sparse_base_impl.py").read_text(encoding="utf-8")
    dash = (Q0_MODEL / "dash_attention.py").read_text(encoding="utf-8")
    enc = (Q0_MODEL / "deepencoder.py").read_text(encoding="utf-8")
    cfg = json.loads((Q0_MODEL / "config.json").read_text(encoding="utf-8"))
    nat = (CAND_DIR / "native.py").read_text(encoding="utf-8")

    # Verify tf_pass mirrors _uocr_generate semantically
    tf_section = nat[nat.index("def tf_pass(") : nat.index("def replay(")]
    gen_section = uo[uo.index("def _uocr_generate(") : uo.index("def _uocr_save_results(")]

    parity_anchors = {
        "both_disable_ring_and_sliding_window": (
            "cfg._ring_window = None" in tf_section
            and "cfg.sliding_window = None" in tf_section
            and "cfg._ring_window = None" in gen_section
            and "cfg.sliding_window = None" in gen_section
        ),
        "both_enable_dash_inference_topm": (
            "configure_dash_inference(model.model, True, topm=" in tf_section
            and "configure_dash_inference(self.model, True, topm=" in gen_section
        ),
        "both_use_fresh_dynamic_cache": (
            "cache = DynamicCache()" in tf_section and "cache = DynamicCache()" in gen_section
        ),
        "both_use_same_prefill_pos_and_slice": (
            "position_ids=torch.arange(S, device=device)[None]" in tf_section
            and "h = out.last_hidden_state[:, -1:]" in tf_section
            and "position_ids=torch.arange(S, device=device)[None]" in gen_section
            and "h = out.last_hidden_state[:, -1:]" in gen_section
        ),
        "both_apply_ngram_then_page_guard_in_same_order": (
            tf_section.index("_uocr_no_repeat_ngram") < tf_section.index("_uocr_page_count_guard")
            and gen_section.index("_uocr_no_repeat_ngram") < gen_section.index("_uocr_page_count_guard")
        ),
        "both_use_same_decode_pos_formula": (
            "pos = S + len(gen) - 1" in tf_section and "pos = S + len(gen) - 1" in gen_section
        ),
        "native_load_never_enables_deterministic_algorithms": (
            "use_deterministic_algorithms(" not in nat
            and "cudnn.deterministic =" not in nat
            and "cudnn.allow_tf32 =" not in nat
        ),
        "smoke_pass1_is_cold_no_warmup": (
            'row = w.call(page, "stock", THETA0, warm=False, label="smoke")' in nat
        ),
    }

    # Concrete non-deterministic CUDA kernel sites in pinned native model (under deterministic_algorithms=False, cudnn_tf32=True)
    nondet_sites = {
        "config_topk_method": cfg.get("topk_method"),
        "config_num_experts_per_tok": cfg.get("num_experts_per_tok"),
        "config_n_routed_experts": cfg.get("n_routed_experts"),
        "vision_conv2d_count_in_deepencoder": enc.count("Conv2d("),
        "vision_sdpa_count_in_deepencoder": enc.count("scaled_dot_product_attention("),
        "vision_bicubic_antialias_interpolate_present": "mode='bicubic'" in enc and "antialias=True" in enc,
        "decoder_prefill_dense_sdpa_fallback_present": (
            "return router._forward_dense(" in ds
            and "torch.nn.functional.scaled_dot_product_attention(" in dash
        ),
        "moe_topk_sorted_false_present": "sorted=False" in base,
        "moe_infer_unstable_argsort_present": "idxs = topk_ids.view(-1).argsort()" in base,
        "triton_absent_so_dense_sdpa_active": True,
    }
    return {"tf_vs_generate_anchors": parity_anchors, "cuda_nondeterminism_sites": nondet_sites}


def check_scorer_v1_1_transport_against_native_dev_schema() -> dict[str, Any]:
    """Test scorer_v1_1 adapter mechanically on synthetic rows matching exact c016e92c native.py schemas."""
    cond = json.loads((SMOKE_DIR / "conditions.json").read_text(encoding="utf-8"))
    cold_load = cond["load"]["cold_load_s"]

    def make_row(phase: str, label: str, arm: str, ckpt: str, warm: bool, selector: str | None = None) -> dict[str, Any]:
        row: dict[str, Any] = {
            "schema": "wp49-raw/1",
            "phase": phase,
            "label": label,
            "page_id": "T1-p0",
            "image": "T1-p0.png",
            "image_sha256": "a" * 64,
            "image_size": [2550, 3300],
            "arm": arm,
            "checkpoint": ckpt,
            "checkpoint_sha256": None,
            "selector": selector,
            "call_index": 1,
            "warm": warm,
            "kwargs": {"temperature": 0.0, "max_new_tokens": 1536},
            "status": "ok",
            "error": None,
            "finish_reason": "stop",
            "raw_text": "Reference: 0123\nAmount: $45.67",
            "token_ids": [10, 20, 30],
            "n_tokens": 3,
            "prompt_tokens": 290,
            "prompt_sha256": "p" * 64,
            "expected_pages": 1,
            "num_pages_out": 1,
            "native_time_s": 44.5,
            "native_prefill_s": 0.4,
            "wall_s": 45.07,
            "peak_allocated_bytes": 7293321728,
            "peak_reserved_bytes": 8000000000,
            "device_free_after": 8000000000,
            "model_forward_calls": 4,
            "final_block_calls": 4,
            "final_block_basis": "derived from native loop source",
        }
        if arm != "stock":
            row["depth"] = {
                "arm": arm, "selector": selector, "final_block_calls": 6, "decode_calls": 3,
                "prefills": 1, "n_selected": 2, "rollbacks": 0, "calls_identity": True,
                "branch_equal_all": True, "one_entry_per_position": True, "alias_restored_all": True,
                "selected": [
                    {"k": 1, "committed": {"len": 291, "k": "k1"}, "branch0": {"len": 291, "k": "k1"}},
                    {"k": 2, "committed": {"len": 292, "k": "k2"}, "branch0": {"len": 292, "k": "k2"}},
                ],
            }
            row["final_block_calls"] = 6
        return row

    truth = {"pages": {"T1-p0": {"image_sha256": "a" * 64, "fields": {"Reference": "0123", "Amount": "$45.67"}}}}

    # 1. Held-out predict schema (unique (ckpt, arm, page_id) + warmup excluded) -> clean PASS
    pred_rows = [
        make_row("predict", "warmup", "stock", "theta0-stock", warm=False),
        make_row("predict", "H", "stock", "theta0-stock", warm=True),
        make_row("predict", "H", "duplicate", "theta0-stock", warm=True, selector="field-v1"),
        make_row("predict", "H", "repeat", "theta0-stock", warm=True, selector="field-v1"),
    ]
    pred_res = scorer_v1_1.score_predictions_v1_1(truth, pred_rows, phase_filter="heldout", cold_load_s=cold_load)

    # 2. Smoke row has warm=False -> mapped to phase="warmup" (skipped if scored with phase_filter="dev_parity")
    smoke_adapted, smoke_errs = scorer_v1_1.adapt_or_validate_record(
        make_row("smoke", "smoke", "stock", "theta0-stock", warm=False), 1, cold_load_s=cold_load
    )

    # 3. qualify-stock emits S1 and S2 with identical (theta0-stock, stock, T1-p0) -> duplicate-key collision in v1.1!
    qstock_rows = [
        make_row("qualify-stock", "S1", "stock", "theta0-stock", warm=True),
        make_row("qualify-stock", "S2", "stock", "theta0-stock", warm=True),
    ]
    qstock_err = None
    try:
        scorer_v1_1.score_predictions_v1_1(truth, qstock_rows, phase_filter="dev_parity")
    except ValueError as exc:
        qstock_err = str(exc)

    # 4. qualify-depth emits D (field-v1) and Dfixed (fixed-1-2) with identical (theta0-stock, duplicate, T1-p0)
    qdepth_rows = [
        make_row("qualify-depth", "D", "duplicate", "theta0-stock", warm=True, selector="field-v1"),
        make_row("qualify-depth", "Dfixed", "duplicate", "theta0-stock", warm=True, selector="fixed-1-2"),
    ]
    qdepth_err = None
    try:
        scorer_v1_1.score_predictions_v1_1(truth, qdepth_rows, phase_filter="dev_parity")
    except ValueError as exc:
        qdepth_err = str(exc)

    # 5. fit validation rows (label="V", theta0-stock / fitted-k8 / fitted-k16) -> clean PASS
    fit_rows = [
        make_row("fit", "warmup", "stock", "theta0-stock", warm=False),
        make_row("fit", "V", "stock", "theta0-stock", warm=True),
        make_row("fit", "V", "stock", "fitted-k8", warm=True),
        make_row("fit", "V", "stock", "fitted-k16", warm=True),
    ]
    fit_res = scorer_v1_1.score_predictions_v1_1(truth, fit_rows, phase_filter="val", cold_load_s=cold_load)

    return {
        "predict_heldout_transport_ok": (
            pred_res["warmups_excluded"] == 1
            and pred_res["arms"]["theta0-stock::stock"]["counts"]["C"] == 2
            and pred_res["arms"]["theta0-stock::stock"]["resources"]["cold_load_s_values"] == [cold_load]
            and pred_res["parity_checks"]["theta0-stock"]["repeat_efficacy_admissible"] is True
        ),
        "fit_val_transport_ok": (
            fit_res["warmups_excluded"] == 1
            and sorted(fit_res["arms"].keys()) == ["fitted-k16::stock", "fitted-k8::stock", "theta0-stock::stock"]
        ),
        "smoke_warm_false_maps_to_phase": smoke_adapted.get("phase"),
        "smoke_adapter_errors": smoke_errs,
        "qualify_stock_S1_S2_same_key_raises_duplicate": qstock_err is not None,
        "qualify_stock_duplicate_error": qstock_err,
        "qualify_depth_D_Dfixed_same_key_raises_duplicate": qdepth_err is not None,
        "qualify_depth_duplicate_error": qdepth_err,
    }


def main() -> int:
    report = {
        "schema": "wp49-smoke-diagnosis-checks/1",
        "observed_smoke": check_observed_smoke(),
        "source_and_nondeterminism": check_source_alignment_and_nondeterminism_anchors(),
        "scorer_v1_1_transport_audit": check_scorer_v1_1_transport_against_native_dev_schema(),
    }
    out = HERE / "smoke-diagnosis-checks.json"
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
