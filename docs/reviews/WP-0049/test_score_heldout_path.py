"""Unit and control tests for the frozen pre-held-out scoring path wrapper (`score_heldout_path.py`).

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); zero GPU/model/torch dependencies; zero held-out access.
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

import score_heldout_path as shp  # noqa: E402
import scorer as v1_0  # noqa: E402
import scorer_v1_1 as v1_1  # noqa: E402

EXPECTED_V1_0_SHA = "b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d"
EXPECTED_V1_1_SHA = "e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2"
SELECTED_K8_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"
FIT_VAL_DIR = Path(r"C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\fit-validation")


def _synth_truth() -> dict[str, Any]:
    return {
        "pages": {
            "P1": {
                "family": "F1",
                "image_sha256": "1" * 64,
                "fields": {"Reference": "0123", "Amount": "$45.67"},
            },
            "P2": {
                "family": "F2",
                "image_sha256": "2" * 64,
                "fields": {"Reference": "8901", "Amount": "$123.45"},
            },
        }
    }


def _raw_row(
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
    raw_text: str = "Reference: 0123\nAmount: $45.67",
    token_ids: list[int] | None = None,
    wall_s: float = 15.0,
    depth: dict[str, Any] | None = None,
) -> dict[str, Any]:
    toks = [10, 20, 30] if token_ids is None else token_ids
    n_tok = len(toks)
    n_sel = int((depth or {}).get("n_selected", 0) or 0)
    final_calls = 1 + n_tok + (n_sel if arm in ("duplicate", "repeat") else 0)
    rec: dict[str, Any] = {
        "schema": "wp49-raw/1",
        "phase": phase,
        "label": label,
        "page_id": page_id,
        "image": f"{page_id}.png",
        "image_sha256": image_sha,
        "arm": arm,
        "checkpoint": checkpoint,
        "checkpoint_sha256": checkpoint_sha256,
        "selector": selector,
        "warm": warm,
        "status": "ok",
        "finish_reason": "stop",
        "error": None,
        "raw_text": raw_text,
        "token_ids": toks,
        "n_tokens": n_tok,
        "prompt_tokens": 279,
        "prompt_sha256": "p" * 64,
        "wall_s": wall_s,
        "native_time_s": wall_s - 0.1,
        "native_prefill_s": 0.35,
        "model_forward_calls": 1 + n_tok,
        "final_block_calls": final_calls,
        "final_block_basis": "counted by controller" if depth is not None else "derived from native loop source",
        "peak_allocated_bytes": 7_000_000_000,
        "peak_reserved_bytes": 8_000_000_000,
        "device_free_after": 7_500_000_000,
    }
    if depth is not None:
        rec["depth"] = depth
    return rec


def _depth_payload(
    *,
    n_selected: int = 2,
    branch_equal_all: bool = True,
    rollbacks: int = 0,
    committed_tag: str = "h_ok",
) -> dict[str, Any]:
    sel = [
        {"k": i + 1, "committed": f"{committed_tag}_{i}", "branch0": f"{committed_tag}_{i}"}
        for i in range(n_selected)
    ]
    return {
        "n_selected": n_selected,
        "selected": sel,
        "branch_equal_all": branch_equal_all,
        "one_entry_per_position": True,
        "alias_restored_all": True,
        "calls_identity": True,
        "rollbacks": rollbacks,
    }


def _write_dev_receipt(
    path: Path,
    *,
    checkpoint: str,
    checkpoint_sha256: str | None = None,
    gate_overrides: dict[str, bool] | None = None,
    n_selected: dict[str, int] | None = None,
) -> Path:
    gates = {g: True for g in shp.REQUIRED_DEV_DEPTH_GATES}
    if gate_overrides:
        gates.update(gate_overrides)
    doc: dict[str, Any] = {
        "checkpoint": checkpoint,
        "gates": gates,
        "n_selected": n_selected if n_selected is not None else {"D:T1-p0": 4, "R:T1-p0": 4},
    }
    if checkpoint_sha256 is not None:
        doc["checkpoint_sha256"] = checkpoint_sha256
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


class TestFrozenScoringPath(unittest.TestCase):
    def test_v1_0_and_v1_1_untouched_sha256(self) -> None:
        self.assertEqual(v1_0.sha256_file(HERE / "scorer.py"), EXPECTED_V1_0_SHA)
        self.assertEqual(v1_0.sha256_file(HERE / "scorer_v1_1.py"), EXPECTED_V1_1_SHA)

    def test_explicit_warmup_excluded_and_logged(self) -> None:
        truth = _synth_truth()
        rows = [
            _raw_row("T2-p0", "9" * 64, phase="predict", label="warmup", warm=False, wall_s=19.5),
            _raw_row("P1", "1" * 64, raw_text="Reference: 0123\nAmount: $45.67", wall_s=14.0),
            _raw_row("P2", "2" * 64, raw_text="Reference: 8901\nAmount: $123.45", wall_s=16.0),
        ]
        res = shp.score_frozen_path(truth, rows, phase_filter="heldout", label_filter="H")
        self.assertEqual(res["transport_audit"]["excluded_warmups_count"], 1)
        self.assertAlmostEqual(res["resource_receipts"]["excluded_warmup_wall_s_sum"], 19.5)
        self.assertEqual(res["score"]["arms"]["theta0-stock::stock"]["counts"]["C"], 4)
        self.assertEqual(res["resource_receipts"]["per_arm_warm_resources"]["theta0-stock::stock"]["warm_wall_s_n"], 2)

    def test_legacy_warm_false_non_warmup_fails_closed_by_default(self) -> None:
        truth = _synth_truth()
        rows = [
            _raw_row("P1", "1" * 64, phase="predict", label="H", warm=False, wall_s=22.0),
            _raw_row("P2", "2" * 64, phase="predict", label="H", warm=True, wall_s=16.0),
        ]
        with self.assertRaises(ValueError) as ctx:
            shp.score_frozen_path(truth, rows, phase_filter="heldout", label_filter="H")
        self.assertIn("warm=False", str(ctx.exception))

    def test_legacy_cold_smoke_allowed_explicitly_without_polluting_warm_timing(self) -> None:
        truth = _synth_truth()
        rows = [
            _raw_row("P1", "1" * 64, phase="smoke", label="smoke", warm=False, raw_text="Reference: 0123\nAmount: $45.67", wall_s=25.5),
            _raw_row("P2", "2" * 64, phase="smoke", label="smoke", warm=False, raw_text="Reference: 8901\nAmount: $123.45", wall_s=24.5),
        ]
        res = shp.score_frozen_path(
            truth, rows, phase_filter="warmup", label_filter="smoke", include_warm_false=True
        )
        self.assertEqual(res["transport_audit"]["excluded_warmups_count"], 0)
        self.assertEqual(res["transport_audit"]["cold_non_warmup_rows_count"], 2)
        self.assertAlmostEqual(res["resource_receipts"]["cold_non_warmup_wall_s_sum"], 50.0)
        self.assertEqual(res["score"]["arms"]["theta0-stock::stock"]["counts"]["C"], 4)
        self.assertEqual(res["score"]["arms"]["theta0-stock::stock"]["resources"]["warm_wall_s_n"], 0)

    def test_multi_label_and_selector_filtering(self) -> None:
        truth = _synth_truth()
        rows = [
            _raw_row("T2-p0", "9" * 64, phase="qualify-stock", label="warmup", warm=False),
            _raw_row("P1", "1" * 64, phase="qualify-stock", label="S1", raw_text="Reference: 0123\nAmount: $45.67"),
            _raw_row("P2", "2" * 64, phase="qualify-stock", label="S1", raw_text="Reference: 8901\nAmount: $123.45"),
            _raw_row("P1", "1" * 64, phase="qualify-stock", label="S2", raw_text="Reference: 0123\nAmount: $45.67"),
            _raw_row("P2", "2" * 64, phase="qualify-stock", label="S2", raw_text="Reference: 8901\nAmount: $123.45"),
        ]
        res = shp.score_frozen_path(truth, rows, phase_filter="dev_parity", label_filter="S1")
        self.assertEqual(res["transport_audit"]["excluded_by_label_or_selector_filter"], 2)
        self.assertEqual(res["score"]["arms"]["theta0-stock::stock"]["counts"]["C"], 4)

    def test_checkpoint_sha_pinning_pass_mismatch_missing_and_nonuniform(self) -> None:
        truth = _synth_truth()
        fit_sha = "f" * 64
        base_rows = [
            _raw_row("P1", "1" * 64, checkpoint="theta0-stock", raw_text="Reference: 0123\nAmount: $45.67"),
            _raw_row("P2", "2" * 64, checkpoint="theta0-stock", raw_text="Reference: 8901\nAmount: $123.45"),
            _raw_row("P1", "1" * 64, checkpoint="fitted", checkpoint_sha256=fit_sha, raw_text="Reference: 0123\nAmount: $45.67"),
            _raw_row("P2", "2" * 64, checkpoint="fitted", checkpoint_sha256=fit_sha, raw_text="Reference: 8901\nAmount: $123.45"),
        ]
        ok = shp.score_frozen_path(truth, base_rows, phase_filter="heldout", expected_fitted_sha256=fit_sha)
        self.assertTrue(ok["checkpoint_sha_audit"]["verified"])
        self.assertTrue(ok["stock_train_contrast_independent_of_depth"])

        # Mismatch fails closed
        with self.assertRaises(ValueError):
            shp.score_frozen_path(truth, base_rows, phase_filter="heldout", expected_fitted_sha256="e" * 64)

        # Missing fitted checkpoint fails closed when expected SHA is requested
        with self.assertRaises(ValueError):
            shp.score_frozen_path(truth, base_rows[:2], phase_filter="heldout", expected_fitted_sha256=fit_sha)

        # Non-uniform SHA across rows of one checkpoint fails closed
        mixed = list(base_rows)
        mixed[-1] = _raw_row("P2", "2" * 64, checkpoint="fitted", checkpoint_sha256="a" * 64, raw_text="Reference: 8901\nAmount: $123.45")
        with self.assertRaises(ValueError):
            shp.score_frozen_path(truth, mixed, phase_filter="heldout", expected_fitted_sha256=fit_sha)

    def test_receipt_supported_depth_parity_full_matrix_controls(self) -> None:
        truth = _synth_truth()
        fit_sha = SELECTED_K8_SHA

        def build_full_rows(dup_n_sel: int = 2, rep_n_sel: int = 2) -> list[dict[str, Any]]:
            rows: list[dict[str, Any]] = []
            for pid, isha, txt in (
                ("P1", "1" * 64, "Reference: 0123\nAmount: $45.67"),
                ("P2", "2" * 64, "Reference: 8901\nAmount: $123.45"),
            ):
                for ck, sha in (("theta0-stock", None), ("fitted", fit_sha)):
                    rows.append(_raw_row(pid, isha, checkpoint=ck, checkpoint_sha256=sha, arm="stock", raw_text=txt))
                    rows.append(
                        _raw_row(
                            pid,
                            isha,
                            checkpoint=ck,
                            checkpoint_sha256=sha,
                            arm="duplicate",
                            selector="field-v1",
                            raw_text=txt,
                            depth=_depth_payload(n_selected=dup_n_sel, committed_tag=f"{ck}_{pid}"),
                        )
                    )
                    rows.append(
                        _raw_row(
                            pid,
                            isha,
                            checkpoint=ck,
                            checkpoint_sha256=sha,
                            arm="repeat",
                            selector="field-v1",
                            raw_text=txt,
                            depth=_depth_payload(n_selected=rep_n_sel, committed_tag=f"{ck}_{pid}_rep"),
                        )
                    )
            return rows

        full_rows = build_full_rows()

        # Case A: No dev receipts -> repeat contrasts blocked, stock Delta_train_stock still admissible
        no_rec = shp.score_frozen_path(truth, full_rows, phase_filter="heldout", expected_fitted_sha256=fit_sha)
        self.assertTrue(no_rec["stock_train_contrast_independent_of_depth"])
        self.assertFalse(no_rec["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
        self.assertIn("missing_or_failed_dev_D0_D6_receipt", no_rec["receipt_supported_parity"]["theta0-stock"]["blocking_reasons"])
        self.assertFalse(no_rec["score"]["contrasts"]["Delta_rep_frozen"]["parity_admissible_with_receipts"])
        self.assertFalse(no_rec["score"]["interactions"]["I_S"]["parity_admissible_with_receipts"])

        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            d_frozen = _write_dev_receipt(tdir / "qualify-depth.json", checkpoint="theta0-stock")
            d_fitted = _write_dev_receipt(
                tdir / "qualify-fitted-depth.json", checkpoint="fitted", checkpoint_sha256=fit_sha
            )

            # Case B: Both dev D0-D6 receipts pass + non-vacuous -> admissible
            ok = shp.score_frozen_path(
                truth,
                full_rows,
                phase_filter="heldout",
                expected_fitted_sha256=fit_sha,
                dev_depth_receipt=d_frozen,
                dev_fitted_depth_receipt=d_fitted,
            )
            self.assertTrue(ok["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
            self.assertTrue(ok["receipt_supported_parity"]["fitted"]["repeat_efficacy_admissible_with_receipts"])
            self.assertTrue(ok["score"]["contrasts"]["Delta_rep_frozen"]["parity_admissible_with_receipts"])
            self.assertTrue(ok["score"]["contrasts"]["Delta_rep_fitted"]["parity_admissible_with_receipts"])
            self.assertTrue(ok["score"]["interactions"]["I_S"]["parity_admissible_with_receipts"])

            # Case C: Failed D2 in fitted receipt blocks fitted repeat & I_S, leaves frozen repeat admissible
            d_fitted_bad = _write_dev_receipt(
                tdir / "qualify-fitted-bad.json",
                checkpoint="fitted",
                checkpoint_sha256=fit_sha,
                gate_overrides={"D2_committed_state_vs_observed_stock": False},
            )
            partial = shp.score_frozen_path(
                truth,
                full_rows,
                phase_filter="heldout",
                expected_fitted_sha256=fit_sha,
                dev_depth_receipt=d_frozen,
                dev_fitted_depth_receipt=d_fitted_bad,
            )
            self.assertTrue(partial["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
            self.assertFalse(partial["receipt_supported_parity"]["fitted"]["repeat_efficacy_admissible_with_receipts"])
            self.assertFalse(partial["score"]["interactions"]["I_S"]["parity_admissible_with_receipts"])

            # Case D: Vacuous repeat (n_selected=0) blocked even when dev receipts pass
            vac_rep_rows = build_full_rows(dup_n_sel=2, rep_n_sel=0)
            vac = shp.score_frozen_path(
                truth,
                vac_rep_rows,
                phase_filter="heldout",
                expected_fitted_sha256=fit_sha,
                dev_depth_receipt=d_frozen,
                dev_fitted_depth_receipt=d_fitted,
            )
            self.assertFalse(vac["receipt_supported_parity"]["theta0-stock"]["repeat_efficacy_admissible_with_receipts"])
            self.assertIn("vacuous_repeat_zero_selected_positions", vac["receipt_supported_parity"]["theta0-stock"]["blocking_reasons"])

    def test_direct_observe_stock_admissible_without_external_dev_receipt(self) -> None:
        truth = _synth_truth()
        rows = []
        for pid, isha, txt in (
            ("P1", "1" * 64, "Reference: 0123\nAmount: $45.67"),
            ("P2", "2" * 64, "Reference: 8901\nAmount: $123.45"),
        ):
            d = _depth_payload(n_selected=2, committed_tag=f"obs_{pid}")
            rows.append(_raw_row(pid, isha, phase="qualify-depth", label="P", arm="stock", raw_text=txt))
            rows.append(_raw_row(pid, isha, phase="qualify-depth", label="O", arm="observe", selector="field-v1", raw_text=txt, depth=d))
            rows.append(_raw_row(pid, isha, phase="qualify-depth", label="D", arm="duplicate", selector="field-v1", raw_text=txt, depth=d))
            rows.append(_raw_row(pid, isha, phase="qualify-depth", label="R", arm="repeat", selector="field-v1", raw_text=txt, depth=d))
        res = shp.score_frozen_path(truth, rows, phase_filter="dev_parity", selector_filter="field-v1")
        rp = res["receipt_supported_parity"]["theta0-stock"]
        self.assertTrue(rp["direct_committed_state_verified"])
        self.assertTrue(rp["repeat_efficacy_admissible_with_receipts"])

    @unittest.skipUnless(FIT_VAL_DIR.exists(), "Private dev fit-validation inputs not present")
    def test_cli_end_to_end_on_dev_fit_validation_no_leak(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = Path(td) / "val-score.json"
            rc = shp.main(
                [
                    "--truth-dir",
                    str(FIT_VAL_DIR / "truth"),
                    "--predictions",
                    str(FIT_VAL_DIR / "raw.jsonl"),
                    "--phase",
                    "val",
                    "--label",
                    "V",
                    "--frozen-ckpt",
                    "theta0-stock",
                    "--fitted-ckpt",
                    "fitted-k8",
                    "--expected-fitted-sha256",
                    SELECTED_K8_SHA,
                    "--worker-json",
                    str(FIT_VAL_DIR / "worker.json"),
                    "--supervisor-json",
                    str(FIT_VAL_DIR / "supervisor.json"),
                    "--out",
                    str(out_path),
                ]
            )
            self.assertEqual(rc, 0)
            out_txt = out_path.read_text(encoding="utf-8")
            doc = json.loads(out_txt)
            self.assertEqual(doc["transport_audit"]["excluded_warmups_count"], 1)
            self.assertEqual(doc["score"]["arms"]["theta0-stock::stock"]["counts"], {"C": 12, "X": 0, "A": 0, "Fl": 0})
            self.assertEqual(doc["score"]["arms"]["fitted-k8::stock"]["counts"], {"C": 11, "X": 0, "A": 1, "Fl": 0})
            self.assertEqual(doc["score"]["arms"]["fitted-k16::stock"]["counts"], {"C": 9, "X": 0, "A": 3, "Fl": 0})
            self.assertAlmostEqual(doc["resource_receipts"]["worker"]["cold_load_s"], 12.8764485, places=5)
            self.assertAlmostEqual(doc["resource_receipts"]["worker"]["active_s"], 1291.375, places=3)
            self.assertAlmostEqual(doc["resource_receipts"]["supervisor"]["elapsed_s"], 1293.391, places=3)
            # Zero raw text or dollar-value literals emitted
            self.assertNotIn("raw_text", out_txt)
            self.assertNotIn("$", out_txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
