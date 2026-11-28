"""Deterministic pure-stdlib generator & verifier for WP-0047 bridge-exact artifacts.

NEVER imports bridge_exact.py or r2/stage1a_scorer.py! Independently constructs and pins:
  1. reference-plan-offline.json                (illustrative offline GPU-Y + guard exact plan)
  2. reference-plan-uuid-offline.json           (illustrative offline v1 UUID exact plan)
  3. reference-plan-invalid-prefix-fixture.json (negative fixture testing prefix rejection)
  4. bridge-exact-cases.json                    (27 finite offline discriminator & no-regression cases)
  5. bridge-exact-expected.json                 (27 independently derived exact expected return records)
  6. source-manifest.json                       (SHA-256 manifest of all frozen bridge-exact sources)

Preserves r2/, r1/, v1/, prereview/, and ALL private plans byte-identical.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

HERE = Path(__file__).resolve().parent
CONTRACT_SCHEMA = "wp0047-bridge-exact/1"
REFERENCE_PLAN_SCHEMA = "wp0047-bridge-exact-reference-plan/1"
RESERVATION_BASE = "9422408e58d22b26ba4da54c7bd9e2f2a5f8306c"
R2_FREEZE_COMMIT = "fb7d5a4fa8731d5b005c3a30a3b853bf2b37108a"
R2_EVIDENCE_COMMIT = "2dc63e2a2896ec452fef0db07819441cd09fd9d0"
R2_SCORER_SHA256 = "e493b238077e7372e8348bab0cb98701e2ed9d8412b72f5e625382ee7b0d88eb"
R2_MANIFEST_SHA256 = "24e5b6f8755697eb6bb870a8a969a80f36125d706b7746f64d6a765d5be22d1a"

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)


def _serialize(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _check_hygiene(text: str, name: str) -> None:
    m = HOST_PATH_RE.search(text)
    if m:
        raise ValueError(f"Host path leaked into {name}: {m.group(0)!r}")


def _p(val: Any) -> dict[str, Any]:
    return {"state": "present", "value": val}


def _abs() -> dict[str, Any]:
    return {"state": "absent"}


def build_reference_plans() -> dict[str, dict[str, Any]]:
    plan_gpu_y = {
        "schema": REFERENCE_PLAN_SCHEMA,
        "plan_id": "wp0047-offline-exact-gpu-y-v1",
        "author": "eld-owner-probe",
        "constructed_offline_illustrative_only": True,
        "host_or_device_queried": False,
        "stage2_executed": False,
        "purpose": (
            "Separately pinned offline two-endpoint exact-value reference plan reusing the frozen "
            "illustrative GPU-Y tag (no host/device query, no Stage-2 execution)."
        ),
        "bindings": {
            "CUDA_VISIBLE_DEVICES": {
                "early": {"op": "exact", "expected": _p("")},
                "late": {"op": "exact", "expected": _p("GPU-Y")},
                "binding_classification": {
                    "early": "binding_stage1a_register_cpu.env.CUDA_VISIBLE_DEVICES",
                    "late": "constructed_offline_illustrative_exact_binding_only (real leased UUID deferred to Stage-2 Rev_2)",
                },
            },
            "SETUPTOOLS_USE_DISTUTILS": {
                "early": {"op": "exact", "expected": _p("stdlib")},
                "late": {"op": "exact", "expected": _abs()},
                "binding_classification": {
                    "early": "binding_stage1a_guard_key",
                    "late": "constructed_offline_exact_revert_binding_only (single Stage-2 value frozen at Rev_2)",
                },
            },
        },
    }

    plan_uuid_v1 = {
        "schema": REFERENCE_PLAN_SCHEMA,
        "plan_id": "wp0047-offline-exact-v1-uuid-v1",
        "author": "eld-owner-probe",
        "constructed_offline_illustrative_only": True,
        "host_or_device_queried": False,
        "stage2_executed": False,
        "purpose": (
            "Second separately pinned offline exact-value reference plan reusing the frozen v1 "
            "illustrative UUID tag GPU-11111111-2222-3333-4444-555555555555 to prove binding is "
            "plan-driven and never hardcoded in evaluator code."
        ),
        "bindings": {
            "CUDA_VISIBLE_DEVICES": {
                "early": {"op": "exact", "expected": _p("")},
                "late": {"op": "exact", "expected": _p("GPU-11111111-2222-3333-4444-555555555555")},
                "binding_classification": {
                    "early": "binding_stage1a_register_cpu.env.CUDA_VISIBLE_DEVICES",
                    "late": "constructed_offline_illustrative_exact_binding_only (real leased UUID deferred to Stage-2 Rev_2)",
                },
            },
        },
    }

    plan_invalid_prefix = {
        "schema": REFERENCE_PLAN_SCHEMA,
        "plan_id": "wp0047-negative-fixture-prefix-forbidden-v1",
        "author": "eld-owner-probe",
        "constructed_offline_illustrative_only": True,
        "host_or_device_queried": False,
        "stage2_executed": False,
        "purpose": (
            "Negative test fixture verifying that generic prefix substitution (present_prefix_nonempty) "
            "is rejected as M_static_plan under wp0047-bridge-exact/1."
        ),
        "bindings": {
            "CUDA_VISIBLE_DEVICES": {
                "early": {"op": "exact", "expected": _p("")},
                "late": {"op": "present_prefix_nonempty", "prefix": "GPU-"},
            },
        },
    }

    return {
        "reference-plan-offline.json": plan_gpu_y,
        "reference-plan-uuid-offline.json": plan_uuid_v1,
        "reference-plan-invalid-prefix-fixture.json": plan_invalid_prefix,
    }


def _expected_rec(
    *,
    case_id: str,
    conflicts: list[dict[str, Any]],
    missing: list[dict[str, Any]],
    declared_deltas: list[str],
    endpoint_report: dict[str, Any],
    ref_plan_id: str | None,
    ref_plan_sha256: str | None,
    ref_offline_only: bool | None,
    cand_ignored: bool = False,
) -> dict[str, Any]:
    conflict_keys = sorted({c["key"] for c in conflicts})
    missing_keys = sorted({m["key"] for m in missing})
    classes = sorted({c.get("class", "M_field") for c in conflicts})
    verdict = "M" if conflicts else "U" if missing else "P"
    all_keys = sorted(set(conflict_keys) | set(missing_keys))
    return {
        "case_id": case_id,
        "clause": "T8a Eq. (12) R-F1 exact-value bridge",
        "conflict_classes": classes,
        "conflict_keys": conflict_keys,
        "conflicts": sorted(conflicts, key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", "")))),
        "cut": "stage2.pre_admission_bridge",
        "deferred": [],
        "details": {
            "bridge_exact_contract": CONTRACT_SCHEMA,
            "candidate_embedded_predicates_ignored": cand_ignored,
            "declared_deltas": sorted(declared_deltas),
            "default_predicates_disabled": True,
            "endpoint_report": endpoint_report,
            "joined": len(conflicts) == 0 and len(missing) == 0,
            "r2_scorer_sha256": R2_SCORER_SHA256,
            "reference_plan_id": ref_plan_id,
            "reference_plan_offline_only": ref_offline_only,
            "reference_plan_sha256": ref_plan_sha256,
        },
        "first_conflict": conflict_keys,
        "first_finding": all_keys,
        "missing": sorted(missing, key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", "")))),
        "missing_keys": missing_keys,
        "order_integrity": None,
        "stage": "2",
        "subject": "Stage-1 to Stage-2 Delta(e1, e2) exact-value bridge (separate reference plan)",
        "verdict": verdict,
    }


def build_cases_and_expected(plan_texts: dict[str, str], plan_docs: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    sha_y = _sha256_text(plan_texts["reference-plan-offline.json"])
    id_y = plan_docs["reference-plan-offline.json"]["plan_id"]
    sha_u = _sha256_text(plan_texts["reference-plan-uuid-offline.json"])
    id_u = plan_docs["reference-plan-uuid-offline.json"]["plan_id"]
    sha_inv = _sha256_text(plan_texts["reference-plan-invalid-prefix-fixture.json"])
    id_inv = plan_docs["reference-plan-invalid-prefix-fixture.json"]["plan_id"]

    cases: list[dict[str, Any]] = []
    expected: dict[str, dict[str, Any]] = {}

    def add(case_id: str, category: str, desc: str, inp: dict[str, Any], exp: dict[str, Any], *, plan_ref: str = "default") -> None:
        cases.append(
            {
                "case_id": case_id,
                "category": category,
                "description": desc,
                "test_plan_ref": plan_ref,
                "input": inp,
            }
        )
        expected[case_id] = exp

    # 1. Bounded true acceptable changes
    add(
        "BE01_permitted_exact_cvd_gpu_y",
        "true_acceptable_change",
        "Exact Stage-1a present('') -> Stage-2 present('GPU-Y') matches separate frozen GPU-Y reference plan -> P.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE01_permitted_exact_cvd_gpu_y",
            conflicts=[],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE02_permitted_exact_cvd_uuid_v1",
        "true_acceptable_change",
        "Exact Stage-1a present('') -> Stage-2 illustrative v1 UUID matches separate UUID reference plan -> P.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("GPU-11111111-2222-3333-4444-555555555555")}},
        },
        _expected_rec(
            case_id="BE02_permitted_exact_cvd_uuid_v1",
            conflicts=[],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_u,
            ref_plan_sha256=sha_u,
            ref_offline_only=True,
        ),
        plan_ref="uuid_v1",
    )

    add(
        "BE03_permitted_exact_guard_revert",
        "true_acceptable_change",
        "Exact SETUPTOOLS_USE_DISTUTILS present('stdlib') -> absent matches separate reference plan -> P.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"],
            "preflight": {"verdict": "P", "projection": {"SETUPTOOLS_USE_DISTUTILS": _p("stdlib")}},
            "stage2": {"projection": {"SETUPTOOLS_USE_DISTUTILS": _abs()}},
        },
        _expected_rec(
            case_id="BE03_permitted_exact_guard_revert",
            conflicts=[],
            missing=[],
            declared_deltas=["SETUPTOOLS_USE_DISTUTILS"],
            endpoint_report={"SETUPTOOLS_USE_DISTUTILS": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    # 2. Wrong early / wrong late / wrong both
    add(
        "BE04_wrong_early_cvd",
        "wrong_early",
        "Original XB1 failure mode: Stage-1a observed GPU-X instead of '' -> M on early endpoint.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("GPU-X")}},
            "stage2": {"projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE04_wrong_early_cvd",
            conflicts=[{"class": "M_field", "endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-X"), "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["early"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE05_wrong_late_cvd_index_zero",
        "wrong_late",
        "Stage-2 observed numeric device '0' instead of exact 'GPU-Y' -> M on late endpoint.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("0")}},
        },
        _expected_rec(
            case_id="BE05_wrong_late_cvd_index_zero",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("0"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE06_wrong_late_cvd_unchanged",
        "wrong_late",
        "XB1c: Stage-2 kept '' unchanged instead of exact 'GPU-Y' -> M on late endpoint.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
        },
        _expected_rec(
            case_id="BE06_wrong_late_cvd_unchanged",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p(""), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE07_wrong_both_endpoints",
        "wrong_both",
        "Both endpoints wrong (early GPU-X, late look-alike GPU-Z vs expected '' -> GPU-Y) -> M recording BOTH early and late violations.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-X")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Z")}},
        },
        _expected_rec(
            case_id="BE07_wrong_both_endpoints",
            conflicts=[
                {"class": "M_field", "endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-X"), "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch"},
                {"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-Z"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"},
            ],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["early", "late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE08_wrong_early_guard_absent",
        "wrong_early",
        "XB1l: SETUPTOOLS_USE_DISTUTILS absent at Stage 1a instead of 'stdlib' -> M on early endpoint.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"],
            "preflight": {"verdict": "P", "projection": {"SETUPTOOLS_USE_DISTUTILS": _abs()}},
            "stage2": {"projection": {"SETUPTOOLS_USE_DISTUTILS": _abs()}},
        },
        _expected_rec(
            case_id="BE08_wrong_early_guard_absent",
            conflicts=[{"class": "M_field", "endpoint": "early", "key": "bridge.SETUPTOOLS_USE_DISTUTILS", "observed": _abs(), "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["SETUPTOOLS_USE_DISTUTILS"],
            endpoint_report={"SETUPTOOLS_USE_DISTUTILS": {"early_observed": True, "endpoint_violations": ["early"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    # 3. Look-alike nonempty GPU- labels & anti-smuggling / anti-prefix enforcement
    add(
        "BE09_lookalike_gpu_z_vs_gpu_y",
        "lookalike_gpu_label",
        "Claude XB1b discriminator: observed nonempty look-alike GPU-Z against separate reference GPU-Y -> M (fixes old default false P).",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Z")}},
        },
        _expected_rec(
            case_id="BE09_lookalike_gpu_z_vs_gpu_y",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-Z"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE10_lookalike_gpu_uuid_other",
        "lookalike_gpu_label",
        "Look-alike nonempty GPU-99999999-... UUID against separate v1 UUID reference GPU-11111111-... -> M.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-99999999-8888-7777-6666-555555555555")}},
        },
        _expected_rec(
            case_id="BE10_lookalike_gpu_uuid_other",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-99999999-8888-7777-6666-555555555555"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_u,
            ref_plan_sha256=sha_u,
            ref_offline_only=True,
        ),
        plan_ref="uuid_v1",
    )

    add(
        "BE11_candidate_embedded_predicate_smuggling_ignored",
        "anti_self_reference",
        "Candidate evidence embeds delta_predicates + lease matching GPU-Z to self-approve; bridge-exact ignores them and rejects GPU-Z against separate GPU-Y plan -> M.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "lease": "GPU-Z",
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "delta_predicates": {
                "CUDA_VISIBLE_DEVICES": {
                    "early": {"op": "exact", "expected": _p("")},
                    "late": {"op": "exact", "expected": _p("GPU-Z")},
                }
            },
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Z")}},
        },
        _expected_rec(
            case_id="BE11_candidate_embedded_predicate_smuggling_ignored",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-Z"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
            cand_ignored=True,
        ),
    )

    add(
        "BE12_prefix_predicate_in_reference_plan_rejected",
        "anti_prefix_substitution",
        "Reference plan attempting generic present_prefix_nonempty('GPU-') is rejected as M_static_plan (cannot pass even on GPU-Y or GPU-Z).",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Z")}},
        },
        _expected_rec(
            case_id="BE12_prefix_predicate_in_reference_plan_rejected",
            conflicts=[{"class": "M_static_plan", "key": "bridge.CUDA_VISIBLE_DEVICES.predicate", "reason": "non_exact_predicate_forbidden_in_bridge_exact", "rejected_ops": {"early": "exact", "late": "present_prefix_nonempty"}}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"predicate_bound": False, "predicate_rejected_non_exact": True}},
            ref_plan_id=id_inv,
            ref_plan_sha256=sha_inv,
            ref_offline_only=True,
        ),
        plan_ref="invalid_prefix",
    )

    # 4. Absent reference (plan absent / key absent / absent plan + conflict)
    add(
        "BE13_absent_reference_plan",
        "absent_reference",
        "No reference plan supplied on valid '' -> GPU-Y observation -> U (cannot pass and never falls back to permissive defaults).",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE13_absent_reference_plan",
            conflicts=[],
            missing=[
                {"key": "bridge.CUDA_VISIBLE_DEVICES.predicate", "reason": "declared_delta_predicate_unbound"},
                {"key": "bridge.reference_plan", "reason": "reference_plan_absent"},
            ],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"predicate_bound": False}},
            ref_plan_id=None,
            ref_plan_sha256=None,
            ref_offline_only=None,
        ),
        plan_ref="absent",
    )

    add(
        "BE14_absent_key_in_reference_plan",
        "absent_reference",
        "Declared delta PATH is absent from reference-plan-offline.json -> U (never falls back to DEFAULT_BRIDGE_DELTA_PREDICATES).",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["PATH"],
            "preflight": {"verdict": "P", "projection": {"PATH": _p("@system_root/System32;@system_root")}},
            "stage2": {"projection": {"PATH": _p("@venv/Scripts;@system_root/System32;@system_root")}},
        },
        _expected_rec(
            case_id="BE14_absent_key_in_reference_plan",
            conflicts=[],
            missing=[{"key": "bridge.PATH.predicate", "reason": "declared_delta_predicate_unbound"}],
            declared_deltas=["PATH"],
            endpoint_report={"PATH": {"predicate_bound": False}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE15_absent_reference_plan_with_undeclared_conflict",
        "missing_with_conflict",
        "Absent reference plan PLUS undeclared PYTHONUTF8 change -> M retaining BOTH conflict and missing reference keys.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p(""), "PYTHONUTF8": _p("1")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Y"), "PYTHONUTF8": _abs()}},
        },
        _expected_rec(
            case_id="BE15_absent_reference_plan_with_undeclared_conflict",
            conflicts=[{"class": "M_field", "key": "bridge.PYTHONUTF8", "reason": "undeclared_stage1_to_stage2_delta", "stage1": _p("1"), "stage2": _abs()}],
            missing=[
                {"key": "bridge.CUDA_VISIBLE_DEVICES.predicate", "reason": "declared_delta_predicate_unbound"},
                {"key": "bridge.reference_plan", "reason": "reference_plan_absent"},
            ],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"predicate_bound": False}},
            ref_plan_id=None,
            ref_plan_sha256=None,
            ref_offline_only=None,
        ),
        plan_ref="absent",
    )

    # 5. Missing endpoints
    add(
        "BE16_missing_late_endpoint",
        "missing_endpoints",
        "XB1d: Stage-2 CUDA_VISIBLE_DEVICES omitted while Stage-1a is valid '' -> U.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {}},
        },
        _expected_rec(
            case_id="BE16_missing_late_endpoint",
            conflicts=[],
            missing=[{"endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "late_endpoint_unobserved"}],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": False, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE17_missing_early_endpoint",
        "missing_endpoints",
        "XB1e: Stage-1a CUDA_VISIBLE_DEVICES omitted while Stage-2 is exact GPU-Y -> U.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE17_missing_early_endpoint",
            conflicts=[],
            missing=[{"endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "early_endpoint_unobserved"}],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": False, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE18_missing_both_endpoints_declared_delta",
        "missing_endpoints",
        "Declared CUDA_VISIBLE_DEVICES omitted from BOTH early and late projections -> U with both early and late missing entries.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock")}},
            "stage2": {"projection": {"route": _p("direct-stock")}},
        },
        _expected_rec(
            case_id="BE18_missing_both_endpoints_declared_delta",
            conflicts=[],
            missing=[
                {"endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "early_endpoint_unobserved"},
                {"endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "late_endpoint_unobserved"},
            ],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": False, "endpoint_violations": [], "late_observed": False, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE19_missing_stage2_receipt",
        "missing_endpoints",
        "XB1i: Entire stage2 receipt omitted -> U with late_endpoint_unobserved on both declared and undeclared projected keys.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock"), "CUDA_VISIBLE_DEVICES": _p("")}},
        },
        _expected_rec(
            case_id="BE19_missing_stage2_receipt",
            conflicts=[],
            missing=[
                {"endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "late_endpoint_unobserved"},
                {"endpoint": "late", "key": "bridge.route", "reason": "late_endpoint_unobserved"},
            ],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": False, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    # 6. Missing with conflict retained together
    add(
        "BE20_wrong_early_plus_missing_late",
        "missing_with_conflict",
        "XB1f: Wrong early GPU-X plus missing late endpoint -> M retaining BOTH conflict and missing.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-X")}},
            "stage2": {"projection": {}},
        },
        _expected_rec(
            case_id="BE20_wrong_early_plus_missing_late",
            conflicts=[{"class": "M_field", "endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-X"), "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[{"endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "late_endpoint_unobserved"}],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": ["early"], "late_observed": False, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE21_missing_early_plus_wrong_lookalike_late",
        "missing_with_conflict",
        "Symmetric missing+conflict: missing early endpoint plus wrong look-alike GPU-Z late -> M retaining BOTH conflict and missing.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Z")}},
        },
        _expected_rec(
            case_id="BE21_missing_early_plus_wrong_lookalike_late",
            conflicts=[{"class": "M_field", "endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "observed": _p("GPU-Z"), "reason": "declared_delta_late_endpoint_violation:endpoint_exact_mismatch"}],
            missing=[{"endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "early_endpoint_unobserved"}],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": False, "endpoint_violations": ["late"], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    # 7. Original no-regression controls
    add(
        "BE22_undeclared_delta_xb2_projected",
        "no_regression_control",
        "Claude XB2: undeclared PYTHONUTF8 change with valid projected CUDA_VISIBLE_DEVICES -> M on PYTHONUTF8 only.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"PYTHONUTF8": _p("1"), "CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"PYTHONUTF8": _abs(), "CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE22_undeclared_delta_xb2_projected",
            conflicts=[{"class": "M_field", "key": "bridge.PYTHONUTF8", "reason": "undeclared_stage1_to_stage2_delta", "stage1": _p("1"), "stage2": _abs()}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE23_original_wp46_xb2_preserved",
        "no_regression_control",
        "Original WP-0046 XB2 shape preserved: undeclared PYTHONUTF8 drift plus declared CUDA_VISIBLE_DEVICES unprojected on both sides -> M with both conflict and missing.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"PYTHONUTF8": _p("1")}},
            "stage2": {"projection": {"PYTHONUTF8": _p("0")}},
        },
        _expected_rec(
            case_id="BE23_original_wp46_xb2_preserved",
            conflicts=[{"class": "M_field", "key": "bridge.PYTHONUTF8", "reason": "undeclared_stage1_to_stage2_delta", "stage1": _p("1"), "stage2": _p("0")}],
            missing=[
                {"endpoint": "early", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "early_endpoint_unobserved"},
                {"endpoint": "late", "key": "bridge.CUDA_VISIBLE_DEVICES", "reason": "late_endpoint_unobserved"},
            ],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": False, "endpoint_violations": [], "late_observed": False, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE24_one_sided_undeclared_key_xb3",
        "no_regression_control",
        "XB3: one-sided undeclared key debugger_attachment absent in stage2 -> U.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": [],
            "preflight": {"verdict": "P", "projection": {"route": _p("direct-stock"), "debugger_attachment": _p("DEBUG_ONLY_THIS_PROCESS")}},
            "stage2": {"projection": {"route": _p("direct-stock")}},
        },
        _expected_rec(
            case_id="BE24_one_sided_undeclared_key_xb3",
            conflicts=[],
            missing=[{"endpoint": "late", "key": "bridge.debugger_attachment", "reason": "late_endpoint_unobserved"}],
            declared_deltas=[],
            endpoint_report={},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE25_rev2_false_xb4",
        "no_regression_control",
        "XB4: Rev_2=False with valid exact endpoints -> M on bridge.Rev_2.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": False,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE25_rev2_false_xb4",
            conflicts=[{"class": "M_field", "key": "bridge.Rev_2", "reason": "stage2_unreviewed"}],
            missing=[],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE26_preflight_verdict_u",
        "no_regression_control",
        "XB1j: preflight verdict U with valid exact endpoints -> U on bridge.preflight_verdict.",
        {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "U", "projection": {"CUDA_VISIBLE_DEVICES": _p("")}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-Y")}},
        },
        _expected_rec(
            case_id="BE26_preflight_verdict_u",
            conflicts=[],
            missing=[{"key": "bridge.preflight_verdict", "reason": "preflight_verdict_unobserved_or_U"}],
            declared_deltas=["CUDA_VISIBLE_DEVICES"],
            endpoint_report={"CUDA_VISIBLE_DEVICES": {"early_observed": True, "endpoint_violations": [], "late_observed": True, "predicate_bound": True}},
            ref_plan_id=id_y,
            ref_plan_sha256=sha_y,
            ref_offline_only=True,
        ),
    )

    add(
        "BE27_scope_1a_deferred",
        "no_regression_control",
        "XB1h: scope='1a' (< Stage 2) returns deferred without scoring Stage-2 bridge.",
        {
            "scope": "1a",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": _p("GPU-X")}},
        },
        {
            "case_id": "BE27_scope_1a_deferred",
            "clause": "T8a Eq. (12) R-F1 endpoint-predicated bridge",
            "conflict_classes": [],
            "conflict_keys": [],
            "conflicts": [],
            "cut": "stage2.pre_admission_bridge",
            "deferred": ["gate.stage1_to_stage2_bridge"],
            "details": {
                "bridge_exact_contract": CONTRACT_SCHEMA,
                "candidate_embedded_predicates_ignored": False,
                "default_predicates_disabled": True,
                "deferred_below_stage2": True,
                "joined": False,
                "r2_scorer_sha256": R2_SCORER_SHA256,
                "reference_plan_id": id_y,
                "reference_plan_sha256": sha_y,
                "scope": "1a",
            },
            "first_conflict": [],
            "first_finding": [],
            "missing": [],
            "missing_keys": [],
            "order_integrity": None,
            "stage": "1a",
            "subject": "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
            "verdict": "deferred",
        },
    )

    cases_bundle = {
        "schema": "wp0047-bridge-exact-cases/1",
        "contract": CONTRACT_SCHEMA,
        "author": "eld-owner-probe",
        "frozen_before_execution": True,
        "stage2_executed": False,
        "separate_reference_plans": {
            "default": "reference-plan-offline.json",
            "uuid_v1": "reference-plan-uuid-offline.json",
            "invalid_prefix": "reference-plan-invalid-prefix-fixture.json",
        },
        "cases_count": len(cases),
        "cases": cases,
    }
    expected_bundle = {
        "schema": "wp0047-bridge-exact-expected/1",
        "contract": CONTRACT_SCHEMA,
        "author": "eld-owner-probe",
        "frozen_before_execution": True,
        "cases_count": len(expected),
        "cases": expected,
    }
    return cases_bundle, expected_bundle


def build_source_manifest() -> dict[str, Any]:
    tracked = [
        "README.md",
        "bridge-exact-cases.json",
        "bridge-exact-expected.json",
        "bridge_exact.py",
        "build_bridge_exact_artifacts.py",
        "reference-plan-invalid-prefix-fixture.json",
        "reference-plan-offline.json",
        "reference-plan-uuid-offline.json",
    ]
    files: dict[str, dict[str, Any]] = {}
    for fname in tracked:
        fp = HERE / fname
        if not fp.is_file():
            raise FileNotFoundError(f"missing bridge-exact file: {fname}")
        raw = fp.read_bytes()
        _check_hygiene(raw.decode("utf-8"), fname)
        files[fname] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    return {
        "schema": "wp0047-bridge-exact-source-manifest/1",
        "contract": CONTRACT_SCHEMA,
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "preserves_r2_freeze_commit": R2_FREEZE_COMMIT,
        "preserves_r2_evidence_commit": R2_EVIDENCE_COMMIT,
        "reused_r2_scorer_sha256": R2_SCORER_SHA256,
        "reused_r2_manifest_sha256": R2_MANIFEST_SHA256,
        "files_count": len(files),
        "files": files,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and verify WP-0047 bridge-exact frozen offline artifacts.")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--write-manifest", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    plan_docs = build_reference_plans()
    plan_texts = {name: _serialize(doc) for name, doc in plan_docs.items()}
    cases_bundle, expected_bundle = build_cases_and_expected(plan_texts, plan_docs)

    targets = {
        **plan_texts,
        "bridge-exact-cases.json": _serialize(cases_bundle),
        "bridge-exact-expected.json": _serialize(expected_bundle),
    }
    for name, txt in targets.items():
        _check_hygiene(txt, name)

    if args.write:
        for name, txt in targets.items():
            (HERE / name).write_text(txt, encoding="utf-8", newline="\n")
        print(json.dumps({"written": sorted(targets), "cases_count": cases_bundle["cases_count"]}, indent=2))

    if args.write_manifest:
        man = build_source_manifest()
        mtxt = _serialize(man)
        _check_hygiene(mtxt, "source-manifest.json")
        (HERE / "source-manifest.json").write_text(mtxt, encoding="utf-8", newline="\n")
        print(
            json.dumps(
                {
                    "manifest_written": True,
                    "files_count": man["files_count"],
                    "manifest_sha256": _sha256_text(mtxt),
                },
                indent=2,
            )
        )

    if args.verify:
        mismatches = []
        for name, txt in targets.items():
            fp = HERE / name
            if not fp.is_file() or fp.read_text(encoding="utf-8") != txt:
                mismatches.append(name)
        mp = HERE / "source-manifest.json"
        if mp.is_file():
            rebuilt = _serialize(build_source_manifest())
            if mp.read_text(encoding="utf-8") != rebuilt:
                mismatches.append("source-manifest.json")
        if mismatches:
            print(json.dumps({"verified": False, "mismatches": mismatches}, indent=2))
            return 1
        print(
            json.dumps(
                {
                    "verified": True,
                    "contract": CONTRACT_SCHEMA,
                    "files_verified": len(targets) + (1 if mp.is_file() else 0),
                    "cases_count": cases_bundle["cases_count"],
                },
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
