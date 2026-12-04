"""Unit and control tests for `score_heldout_path_r4.py` (wp49-raw/2 + D0-D7 + 18-object base provenance).

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); zero GPU/torch/model dependencies; zero held-out access.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import score_heldout_path_r4 as r4  # noqa: E402
import scorer as v1_0  # noqa: E402

EXPECTED_V1_0_SHA = "b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d"
EXPECTED_V1_1_SHA = "e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2"
EXPECTED_PREV_WRAP_SHA = "82459dcb6f41435d45db81055978eda1a3a0ad981e68dc6035b160962df99e26"
SELECTED_K8_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"

FIT_VAL_DIR = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\fit-validation")
FORMAL_STOCK_DIR = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\formal-stock-before-fit")
COORD_FP = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\r4-coord\docs\coordination\WP-0049\input-fingerprints.json")


def _synth_truth() -> dict[str, Any]:
    return {
        "pages": {
            "P1": {"family": "F1", "image_sha256": "1" * 64, "fields": {"Reference": "0123", "Amount": "$45.67"}},
            "P2": {"family": "F2", "image_sha256": "2" * 64, "fields": {"Reference": "8901", "Amount": "$123.45"}},
        }
    }


def _raw2_row(
    page_id: str,
    image_sha: str,
    *,
    checkpoint: str = "theta0-stock",
    checkpoint_sha256: str | None = None,
    arm: str = "stock",
    phase: str = "predict",
    label: str = "H",
    warm: bool = True,
    selector: str | None = None,
    status: str = "ok",
    finish_reason: str | None = "stop",
    raw_text: str | None = "Reference: 0123\nAmount: $45.67",
    token_ids: list[int] | None = None,
    depth: dict[str, Any] | None = None,
) -> dict[str, Any]:
    toks = ([10, 20, 30] if status == "ok" else None) if token_ids is None else token_ids
    n_tok = None if toks is None else len(toks)
    n_sel = int((depth or {}).get("n_selected", 0) or 0)
    rec: dict[str, Any] = {
        "schema": "wp49-raw/2",
        "phase": phase,
        "label": label,
        "page_id": page_id,
        "image": f"{page_id}.png",
        "image_sha256": image_sha,
        "image_open_s": 0.01,
        "arm": arm,
        "checkpoint": checkpoint,
        "checkpoint_sha256": checkpoint_sha256,
        "selector": selector,
        "warm": warm,
        "status": status,
        "finish_reason": finish_reason,
        "error": None if status == "ok" else "halted",
        "raw_text": raw_text if status == "ok" else None,
        "raw_text_sha256": v1_0.sha256_bytes(raw_text.encode("utf-8")) if (status == "ok" and raw_text is not None) else None,
        "token_ids": toks,
        "token_ids_sha256": v1_0.sha256_bytes(json.dumps(toks, separators=(",", ":")).encode("utf-8")) if toks is not None else None,
        "n_tokens": n_tok,
        "prompt_tokens": 279,
        "prompt_sha256": "p" * 64,
        "wall_s": 16.0,
        "native_time_s": 15.8,
        "native_prefill_s": 0.35,
        "model_forward_calls": None if n_tok is None else 1 + n_tok,
        "final_block_calls": None if n_tok is None else 1 + n_tok + (n_sel if arm in ("duplicate", "repeat") else 0),
        "final_block_basis": "counted by controller" if depth is not None else "derived from native loop source",
        "peak_allocated_bytes": 7_000_000_000,
        "peak_reserved_bytes": 8_000_000_000,
        "device_free_after": 7_500_000_000,
    }
    if depth is not None:
        rec["depth"] = depth
    return rec


def _depth_payload_r4(n_selected: int = 2, tag: str = "ok") -> dict[str, Any]:
    sel = [{"k": i + 1, "token_in": 5, "pos": 280 + i, "committed": f"{tag}_{i}", "branch0": f"{tag}_{i}"} for i in range(n_selected)]
    return {
        "n_selected": n_selected,
        "non_vacuous": n_selected > 0,
        "capped": 0,
        "bookkeeping_s": 0.125,
        "selected": sel,
        "branch_equal_all": n_selected > 0,
        "raw_winner_equal_all": n_selected > 0,
        "one_entry_per_position": True,
        "alias_restored_all": True,
        "calls_identity": True,
        "rollbacks": 0,
    }


def _write_mock_worker(path: Path, *, post_objects: int = 18, bad_module: bool = False) -> Path:
    mods = {f"transformers_modules.Unlimited_OCR_2_04809669.{k.removesuffix('.py')}": v for k, v in r4.PINNED_DYNAMIC_MODULE_SHAS.items()}
    if bad_module:
        mods["transformers_modules.Unlimited_OCR_2_04809669.dash_attention"] = "0" * 64
    doc = {
        "status": "finished",
        "passes": 13,
        "active_s": 300.0,
        "preflight": {"model_objects": 18, "weights_hashed_before_load": True},
        "postflight": {"model_objects_unchanged": post_objects, "passes": 13},
        "load": {
            "cold_load_s": 12.0,
            "allocated_after_load": 6_786_129_920,
            "free_before_load": 15_000_000_000,
            "device": {"uuid": r4.EXPECTED_GPU_UUID_NAKED},
            "lm_head": {"device": "cuda:0", "dtype": "torch.bfloat16", "shape": [129280, 1280]},
            "grad_enabled_params": 0,
            "eos_observed": 1,
            "modules": mods,
        },
        "identity": {"venv_relation": "launcher-parent"},
    }
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def _write_r4_depth_receipt(
    path: Path, *, checkpoint: str, sidecar_sha: str | None = None, overrides: dict[str, bool] | None = None, n_sel: int = 4, err: str | None = None
) -> Path:
    gates = {g: True for g in r4.REQUIRED_DEV_DEPTH_GATES_D0_D7}
    if overrides:
        gates.update(overrides)
    doc = {
        "checkpoint": checkpoint,
        "checkpoint_sha256": sidecar_sha,
        "error": err,
        "gates": gates,
        "depth": {"D:T1-p0": {"n_selected": n_sel}, "R:T1-p0": {"n_selected": n_sel}},
    }
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


class TestScoreHeldoutPathR4(unittest.TestCase):
    def test_prior_frozen_files_untouched(self) -> None:
        self.assertEqual(v1_0.sha256_file(HERE / "scorer.py"), EXPECTED_V1_0_SHA)
        self.assertEqual(v1_0.sha256_file(HERE / "scorer_v1_1.py"), EXPECTED_V1_1_SHA)
        self.assertEqual(v1_0.sha256_file(HERE / "score_heldout_path.py"), EXPECTED_PREV_WRAP_SHA)

    def test_theta0_null_sidecar_requires_18_object_worker_provenance(self) -> None:
        truth = _synth_truth()
        rows = [
            _raw2_row("P1", "1" * 64, raw_text="Reference: 0123\nAmount: $45.67"),
            _raw2_row("P2", "2" * 64, raw_text="Reference: 8901\nAmount: $123.45"),
        ]
        # Missing worker_json MUST fail closed when require_base_provenance=True
        with self.assertRaises(ValueError) as ctx:
            r4.score_frozen_path_r4(truth, rows, phase_filter="heldout", require_base_provenance=True)
        self.assertIn("18-object", str(ctx.exception))

        # Non-null sidecar SHA on untrained theta0 MUST fail closed
        bad_theta0 = [_raw2_row("P1", "1" * 64, checkpoint_sha256="a" * 64), rows[1]]
        with tempfile.TemporaryDirectory() as td:
            w_ok = _write_mock_worker(Path(td) / "worker.json")
            with self.assertRaises(ValueError):
                r4.score_frozen_path_r4(truth, bad_theta0, phase_filter="heldout", worker_json=w_ok)

            # Tampered postflight or dynamic module MUST fail closed
            w_bad_post = _write_mock_worker(Path(td) / "w_bad_post.json", post_objects=17)
            with self.assertRaises(ValueError):
                r4.score_frozen_path_r4(truth, rows, phase_filter="heldout", worker_json=w_bad_post)

            w_bad_mod = _write_mock_worker(Path(td) / "w_bad_mod.json", bad_module=True)
            with self.assertRaises(ValueError):
                r4.score_frozen_path_r4(truth, rows, phase_filter="heldout", worker_json=w_bad_mod)

            # Valid 18-object worker.json PASSES and documents explicit provenance semantics
            ok = r4.score_frozen_path_r4(truth, rows, phase_filter="heldout", worker_json=w_ok)
            self.assertTrue(ok["checkpoint_provenance"]["base_weight_provenance"]["verified"])
            self.assertEqual(ok["checkpoint_provenance"]["observed_sidecar_adapter_sha256_by_checkpoint"], {"theta0-stock": [None]})
            self.assertEqual(ok["original_schemas_ingested"], ["wp49-raw/2"])
            self.assertEqual(ok["score"]["arms"]["theta0-stock::stock"]["counts"]["C"], 4)

    def test_wp49_raw_v2_tampered_digest_and_halted_status(self) -> None:
        truth = _synth_truth()
        with tempfile.TemporaryDirectory() as td:
            w_ok = _write_mock_worker(Path(td) / "worker.json")
            bad = _raw2_row("P1", "1" * 64)
            bad["raw_text_sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                r4.score_frozen_path_r4(truth, [bad], phase_filter="heldout", worker_json=w_ok)

            # Halted row maps cleanly to Fl (both fields)
            rows = [
                _raw2_row("P1", "1" * 64, status="halted", finish_reason="halted"),
                _raw2_row("P2", "2" * 64, raw_text="Reference: 8901\nAmount: $123.45"),
            ]
            res = r4.score_frozen_path_r4(truth, rows, phase_filter="heldout", worker_json=w_ok)
            self.assertEqual(res["halted_rows_mapped_to_Fl"], 1)
            self.assertEqual(res["score"]["arms"]["theta0-stock::stock"]["counts"], {"C": 2, "X": 0, "A": 0, "Fl": 2})

    def test_r4_D0_D7_receipts_and_recheck_isolation(self) -> None:
        truth = _synth_truth()
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            w_ok = _write_mock_worker(tdir / "worker.json")
            d_frozen = _write_r4_depth_receipt(tdir / "qd.json", checkpoint="theta0-stock", sidecar_sha=None)
            d_fitted = _write_r4_depth_receipt(tdir / "qfd.json", checkpoint="fitted", sidecar_sha=SELECTED_K8_SHA)
            d_fitted_fail = _write_r4_depth_receipt(
                tdir / "qfd_fail.json", checkpoint="fitted", sidecar_sha=SELECTED_K8_SHA, overrides={"D7_repeat_completed": False}
            )

            rows = []
            for pid, sha, txt in (("P1", "1" * 64, "Reference: 0123\nAmount: $45.67"), ("P2", "2" * 64, "Reference: 8901\nAmount: $123.45")):
                for ck, ssha in (("theta0-stock", None), ("fitted", SELECTED_K8_SHA)):
                    rows.append(_raw2_row(pid, sha, checkpoint=ck, checkpoint_sha256=ssha, arm="stock", raw_text=txt))
                    rows.append(_raw2_row(pid, sha, checkpoint=ck, checkpoint_sha256=ssha, arm="duplicate", selector="field-v1", raw_text=txt, depth=_depth_payload_r4(2, f"{ck}_{pid}")))
                    rows.append(_raw2_row(pid, sha, checkpoint=ck, checkpoint_sha256=ssha, arm="repeat", selector="field-v1", raw_text=txt, depth=_depth_payload_r4(2, f"{ck}_{pid}_r")))

            ok = r4.score_frozen_path_r4(
                truth, rows, phase_filter="heldout", expected_fitted_sha256=SELECTED_K8_SHA,
                worker_json=w_ok, dev_depth_receipt=d_frozen, dev_fitted_depth_receipt=d_fitted,
            )
            self.assertEqual(ok["dev_depth_receipts"]["theta0-stock"]["gate_schema"], "D0-D7")
            self.assertTrue(ok["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
            self.assertTrue(ok["receipt_supported_parity"]["fitted"]["repeat_efficacy_admissible_with_receipts"])
            self.assertTrue(ok["score"]["interactions"]["I_S"]["parity_admissible_with_receipts"])
            self.assertAlmostEqual(ok["resource_receipts"]["per_arm_warm_resources"]["theta0-stock::duplicate"]["bookkeeping_s_sum"], 0.25)

            bad_fit = r4.score_frozen_path_r4(
                truth, rows, phase_filter="heldout", expected_fitted_sha256=SELECTED_K8_SHA,
                worker_json=w_ok, dev_depth_receipt=d_frozen, dev_fitted_depth_receipt=d_fitted_fail,
            )
            self.assertTrue(bad_fit["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
            self.assertFalse(bad_fit["receipt_supported_parity"]["fitted"]["repeat_efficacy_admissible_with_receipts"])
            self.assertFalse(bad_fit["score"]["interactions"]["I_S"]["parity_admissible_with_receipts"])

            # Recheck phase scored separately with label="RC" & counts_in_primary_estimate=False
            rc_truth = {"pages": {"P1": truth["pages"]["P1"]}}
            rc_rows = [
                _raw2_row("T2-p0", "9" * 64, phase="recheck", label="warmup", warm=False),
                _raw2_row("P1", "1" * 64, phase="recheck", label="RC", checkpoint="theta0-stock", raw_text="Reference: 0123\nAmount: $45.67"),
                _raw2_row("P1", "1" * 64, phase="recheck", label="RC", checkpoint="fitted", checkpoint_sha256=SELECTED_K8_SHA, raw_text="Reference: 0123\nAmount: $45.67"),
            ]
            rc_res = r4.score_frozen_path_r4(
                rc_truth, rc_rows, phase_filter="recheck", expected_fitted_sha256=SELECTED_K8_SHA, worker_json=w_ok
            )
            self.assertFalse(rc_res["counts_in_primary_estimate"])
            self.assertEqual(rc_res["transport_audit"]["excluded_warmups_count"], 1)
            self.assertEqual(rc_res["score"]["arms"]["fitted::stock"]["counts"]["C"], 2)

    @unittest.skipUnless(FIT_VAL_DIR.exists() and FORMAL_STOCK_DIR.exists() and COORD_FP.exists(), "Private dev inputs absent")
    def test_cli_real_dev_fit_with_18_object_base_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = Path(td) / "r4-val.json"
            rc = r4.main([
                "--truth-dir", str(FIT_VAL_DIR / "truth"),
                "--predictions", str(FIT_VAL_DIR / "raw.jsonl"),
                "--phase", "val", "--label", "V",
                "--frozen-ckpt", "theta0-stock", "--fitted-ckpt", "fitted-k8",
                "--expected-fitted-sha256", SELECTED_K8_SHA,
                "--worker-json", str(FIT_VAL_DIR / "worker.json"),
                "--supervisor-json", str(FIT_VAL_DIR / "supervisor.json"),
                "--stock-qual-json", str(FORMAL_STOCK_DIR / "qualify-stock.json"),
                "--fingerprints-json", str(COORD_FP),
                "--out", str(out_path),
            ])
            self.assertEqual(rc, 0)
            txt = out_path.read_text(encoding="utf-8")
            doc = json.loads(txt)
            self.assertTrue(doc["checkpoint_provenance"]["base_weight_provenance"]["verified"])
            self.assertEqual(doc["checkpoint_provenance"]["base_weight_provenance"]["pinned_18_objects_count"], 18)
            self.assertEqual(doc["score"]["arms"]["theta0-stock::stock"]["counts"], {"C": 12, "X": 0, "A": 0, "Fl": 0})
            self.assertEqual(doc["score"]["arms"]["fitted-k8::stock"]["counts"], {"C": 11, "X": 0, "A": 1, "Fl": 0})
            self.assertNotIn("raw_text", txt)
            self.assertNotIn("$", txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
