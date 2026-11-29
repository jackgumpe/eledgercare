"""Deterministic stdlib generator and verifier for WP-0047 Stage 1a (r1) artifacts.

Generates and verifies (without importing or executing stage1a_scorer.py!):
  1. docs/research/WP-0047/r1/expected-live-schema-r1.json
  2. docs/research/WP-0047/r1/offline-cases-r1.json (42 cases: 35 v1 + 7 r1 regressions)
  3. docs/research/WP-0047/r1/offline-expected-r1.json
  4. docs/research/WP-0047/r1/ready-plan-template-r1.json
  5. docs/research/WP-0047/r1/source-manifest-r1.json (with --write-manifest or --verify)

Supports --repo <path> so --verify works even from a git-exported directory outside
the repository checkout. Preserves all 17 v1 files in docs/research/WP-0047/ untouched.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
V1_FREEZE_COMMIT = "a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7"
V1_EVIDENCE_COMMIT = "d643007c94383fbc8eed4d9e13420be1a8f1883a"
RESERVATION_BASE = "9422408e58d22b26ba4da54c7bd9e2f2a5f8306c"

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)

EXPECTED_PATH_HOOKS_2 = [
    "zipimport.zipimporter",
    "_frozen_importlib_external.FileFinder.path_hook.<locals>.path_hook_for_FileFinder",
]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _serialize(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"


def _check_hygiene(text: str, name: str) -> None:
    m = HOST_PATH_RE.search(text)
    if m:
        raise ValueError(f"Host path leaked into {name}: {m.group(0)!r}")


def _resolve_repo_root(explicit_repo: Path | None) -> Path:
    if explicit_repo is not None:
        return explicit_repo.resolve()
    cand = HERE.parents[3]
    if (cand / "docs" / "research" / "WP-0047" / "expected-live-schema.json").is_file():
        return cand
    raise FileNotFoundError("Cannot auto-locate repo root; pass --repo <path>")


def build_expected_live_schema_r1(repo_root: Path) -> dict[str, Any]:
    v1_dir = repo_root / "docs" / "research" / "WP-0047"
    v1_schema = json.loads((v1_dir / "expected-live-schema.json").read_bytes().decode("utf-8"))
    s = copy.deepcopy(v1_schema)
    s["schema"] = "wp0047-stage1a-expected-live-schema/2"
    s["candidate_revision"] = "r1"
    s["preserves_v1_freeze_commit"] = V1_FREEZE_COMMIT
    s["preserves_v1_evidence_commit"] = V1_EVIDENCE_COMMIT
    s["expected_path_hooks_2"] = list(EXPECTED_PATH_HOOKS_2)
    s["expected_per_unit_records"]["c01"]["expected_orig_argv"] = [
        "@base/python.exe",
        "-I",
        "-s",
        "-P",
        "-B",
        "-u",
        "@source/stage1a_worker.py",
    ]
    s["projected_numerical_counts"]["stdlib_path_hooks"] = 2
    s["r1_amendments_from_v1"] = [
        "DEFECT-V1-01: Fixed sys.meta_path class qualname formatting in stage1a_worker.py (type(f) returned builtins.type on CPython 3.12 classes).",
        "DEFECT-V1-02: Hardened stage1a_scorer.py:score_run/evaluate_route_records to verify exact conflict_keys, missing_keys, first_conflict, first_finding, and order_integrity per unit (not verdict-only).",
        "DEFECT-V1-03: Fixed stage1a_supervisor.py:verify-manifest to validate Gemini ready-plan SHA-256 only for Gemini roots manifest, enabling reviewer/export portability.",
        "DEFECT-V1-04: Fixed eval_bridge_delta_v2 to treat preflight.verdict=='U' as U (Kleene 3-valued logic) and support scope<2 deferred status.",
        "OPERATIONAL-GLUE-V1-05: Added GetSystemTimeAsFileTime/GetSystemTimePreciseAsFileTime birth bracketing, ResumeThread suspend_count, debug_event_pids/create_events, passive write_probe_error==32, supervisor-release overlap timestamps, sys.path_hooks, Process 2 supervisor_os_7, preflight model_revision_witness/underscore_pth/registry_pythonpath, expanded forbidden module names, c01 ['-I','-s','-P','-B','-u'] alignment, and explicit non-waiving original_register_compatibility diagnostics.",
    ]
    return s


def _make_synth_route(expected_schema: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build deterministic minimal synthetic unit_scores + unit_witnesses matching expected_schema."""
    unit_scores: dict[str, Any] = {}
    unit_witnesses: dict[str, Any] = {}
    exp_recs = expected_schema["expected_per_unit_records"]
    for idx, uid in enumerate(expected_schema["scheduled_units"]):
        er = exp_recs[uid]
        unit_scores[uid] = {
            "case_id": uid,
            "verdict": er["verdict"],
            "order_integrity": er["order_integrity"],
            "conflict_keys": list(er["conflict_keys"]),
            "missing_keys": list(er["missing_keys"]),
            "first_conflict": list(er["first_conflict"]),
            "first_finding": list(er["first_finding"]),
        }
        members = list(er["expected_sealed_members"])
        unit_witnesses[uid] = {
            "unit_id": uid,
            "instances_sha256": {
                "recorder": f"rec_{idx:02d}".ljust(64, "a"),
                "supervisor": f"sup_{idx:02d}".ljust(64, "b"),
                "worker": f"wrk_{idx:02d}".ljust(64, "c"),
            },
            "inventory": {
                "member_objects_sha256": {
                    m: f"obj_{idx:02d}_{mi:02d}".ljust(64, "d") for mi, m in enumerate(members)
                }
            },
        }
    return unit_scores, unit_witnesses


def build_offline_cases_and_expected_r1(repo_root: Path, expected_schema_r1: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    v1_dir = repo_root / "docs" / "research" / "WP-0047"
    v1_cases = json.loads((v1_dir / "offline-cases.json").read_bytes().decode("utf-8"))
    v1_exp = json.loads((v1_dir / "offline-expected.json").read_bytes().decode("utf-8"))

    cases = copy.deepcopy(v1_cases["cases"])
    expected_map = copy.deepcopy(v1_exp["cases"])

    # New r1 regression 1: XB1j preflight verdict U -> U (Kleene 3-valued logic, DEFECT-V1-04)
    cases.append(
        {
            "case_id": "XB1j_r1_preflight_U",
            "kind": "bridge_delta",
            "description": "DEFECT-V1-04 regression: preflight verdict U yields U (bridge.preflight_verdict), not M.",
            "input": {
                "scope": "2",
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {
                    "verdict": "U",
                    "projection": {
                        "CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""},
                        "route": {"state": "present", "value": "direct-stock"},
                    },
                },
                "stage2": {
                    "projection": {
                        "CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-11111111-2222-3333-4444-555555555555"},
                        "route": {"state": "present", "value": "direct-stock"},
                    }
                },
            },
        }
    )
    expected_map["XB1j_r1_preflight_U"] = {
        "case_id": "XB1j_r1_preflight_U",
        "clause": "T8a Eq. (12) R-F1 endpoint-predicated bridge",
        "conflict_classes": [],
        "conflict_keys": [],
        "conflicts": [],
        "cut": "stage2.pre_admission_bridge",
        "deferred": [],
        "details": {
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "endpoint_report": {
                "CUDA_VISIBLE_DEVICES": {
                    "early_observed": True,
                    "endpoint_violations": [],
                    "late_observed": True,
                    "predicate_bound": True,
                }
            },
            "joined": False,
        },
        "first_conflict": [],
        "first_finding": ["bridge.preflight_verdict"],
        "missing": [{"key": "bridge.preflight_verdict", "reason": "preflight_verdict_unobserved_or_U"}],
        "missing_keys": ["bridge.preflight_verdict"],
        "order_integrity": None,
        "stage": "2",
        "subject": "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
        "verdict": "U",
    }

    # New r1 regression 2: XB1h scope 1a deferred (DEFECT-V1-04)
    cases.append(
        {
            "case_id": "XB1h_r1_scope_1a_deferred",
            "kind": "bridge_delta",
            "description": "DEFECT-V1-04 regression: scope='1a' (< Stage 2) returns deferred without scoring Stage-2 bridge.",
            "input": {
                "scope": "1a",
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-WRONG"}}},
                "stage2": {"projection": {}},
            },
        }
    )
    expected_map["XB1h_r1_scope_1a_deferred"] = {
        "case_id": "XB1h_r1_scope_1a_deferred",
        "clause": "T8a Eq. (12) R-F1 endpoint-predicated bridge",
        "conflict_classes": [],
        "conflict_keys": [],
        "conflicts": [],
        "cut": "stage2.pre_admission_bridge",
        "deferred": ["gate.stage1_to_stage2_bridge"],
        "details": {"deferred_below_stage2": True, "joined": False, "scope": "1a"},
        "first_conflict": [],
        "first_finding": [],
        "missing": [],
        "missing_keys": [],
        "order_integrity": None,
        "stage": "1a",
        "subject": "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
        "verdict": "deferred",
    }

    # New r1 regressions 3..7: Route-level qualification (DEFECT-V1-02)
    slim_schema = {
        "scheduled_units": expected_schema_r1["scheduled_units"],
        "expected_unit_verdicts": expected_schema_r1["expected_unit_verdicts"],
        "expected_per_unit_records": expected_schema_r1["expected_per_unit_records"],
    }

    # RQ1: All 5 units match exact expected records and distinctness -> P
    sc1, wt1 = _make_synth_route(expected_schema_r1)
    cases.append(
        {
            "case_id": "RQ1_all_5_units_expected",
            "kind": "route_qualification",
            "description": "DEFECT-V1-02 positive control: all 5 units match exact expected keys/firsts with 5+5+14 distinctness.",
            "input": {"unit_scores": sc1, "unit_witnesses": wt1, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ1_all_5_units_expected"] = {
        "case_id": "RQ1_all_5_units_expected",
        "clause": "T8/R-F2/DEFECT-V1-02 route qualification",
        "control_statuses": {"c01": "P", "c02": "P", "c03": "P", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": [],
        "distinct_protected_ntfs_objects": 14,
        "distinct_supervisors": 5,
        "distinct_workers": 5,
        "route_qualified_stage1a": True,
        "stage": "1a",
        "unattempted_units": [],
        "verdict": "P",
    }

    # RQ2: Reused worker instance across u01 and u02 -> M
    sc2, wt2 = _make_synth_route(expected_schema_r1)
    wt2["u02"]["instances_sha256"]["worker"] = wt2["u01"]["instances_sha256"]["worker"]
    cases.append(
        {
            "case_id": "RQ2_reused_worker_instance",
            "kind": "route_qualification",
            "description": "Route distinctness: u02 reusing u01 worker instance must fail route qualification (M).",
            "input": {"unit_scores": sc2, "unit_witnesses": wt2, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ2_reused_worker_instance"] = {
        "case_id": "RQ2_reused_worker_instance",
        "clause": "T8/R-F2/DEFECT-V1-02 route qualification",
        "control_statuses": {"c01": "P", "c02": "P", "c03": "P", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": ["cross_unit.worker_reuse.u02"],
        "distinct_protected_ntfs_objects": 14,
        "distinct_supervisors": 5,
        "distinct_workers": 4,
        "route_qualified_stage1a": False,
        "stage": "1a",
        "unattempted_units": [],
        "verdict": "M",
    }

    # RQ3: c01 fails with verdict M for WRONG reason (-I alone adds flags.dont_write_bytecode) -> M!
    sc3, wt3 = _make_synth_route(expected_schema_r1)
    sc3["c01"]["conflict_keys"] = sorted(sc3["c01"]["conflict_keys"] + ["flags.dont_write_bytecode"])
    cases.append(
        {
            "case_id": "RQ3_c01_wrong_reason_I_alone",
            "kind": "route_qualification",
            "description": "DEFECT-V1-02 discriminator: c01 verdict M with extra flags.dont_write_bytecode MUST fail route qualification (M).",
            "input": {"unit_scores": sc3, "unit_witnesses": wt3, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ3_c01_wrong_reason_I_alone"] = {
        "case_id": "RQ3_c01_wrong_reason_I_alone",
        "clause": "T8/R-F2/DEFECT-V1-02 route qualification",
        "control_statuses": {"c01": "M", "c02": "P", "c03": "P", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": [],
        "distinct_protected_ntfs_objects": 14,
        "distinct_supervisors": 5,
        "distinct_workers": 5,
        "route_qualified_stage1a": False,
        "stage": "1a",
        "unattempted_units": [],
        "verdict": "M",
    }

    # RQ4: c03 unattempted -> U
    sc4, wt4 = _make_synth_route(expected_schema_r1)
    del sc4["c03"]
    del wt4["c03"]
    cases.append(
        {
            "case_id": "RQ4_c03_unattempted",
            "kind": "route_qualification",
            "description": "Unattempted unit c03 must yield route verdict U and route_qualified_stage1a=False.",
            "input": {"unit_scores": sc4, "unit_witnesses": wt4, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ4_c03_unattempted"] = {
        "case_id": "RQ4_c03_unattempted",
        "clause": "T8/R-F2/DEFECT-V1-02 route qualification",
        "control_statuses": {"c01": "P", "c02": "P", "c03": "U", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": [],
        "distinct_protected_ntfs_objects": 12,
        "distinct_supervisors": 4,
        "distinct_workers": 4,
        "route_qualified_stage1a": False,
        "stage": "1a",
        "unattempted_units": ["c03"],
        "verdict": "U",
    }

    # RQ5: c02 yields U for WRONG missing key (token.worker instead of 18 flags.*) -> M!
    sc5, wt5 = _make_synth_route(expected_schema_r1)
    sc5["c02"]["missing_keys"] = ["token.worker"]
    sc5["c02"]["first_finding"] = ["token.worker"]
    cases.append(
        {
            "case_id": "RQ5_c02_wrong_missing_key",
            "kind": "route_qualification",
            "description": "DEFECT-V1-02 discriminator: c02 verdict U for wrong missing key (token.worker) MUST fail route qualification (M).",
            "input": {"unit_scores": sc5, "unit_witnesses": wt5, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ5_c02_wrong_missing_key"] = {
        "case_id": "RQ5_c02_wrong_missing_key",
        "clause": "T8/R-F2/DEFECT-V1-02 route qualification",
        "control_statuses": {"c01": "P", "c02": "M", "c03": "P", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": [],
        "distinct_protected_ntfs_objects": 14,
        "distinct_supervisors": 5,
        "distinct_workers": 5,
        "route_qualified_stage1a": False,
        "stage": "1a",
        "unattempted_units": [],
        "verdict": "M",
    }

    cases_bundle = {
        "schema": "wp0047-stage1a-offline-cases/2",
        "candidate_revision": "r1",
        "author": "eld-owner-probe",
        "frozen_before_r1_execution": True,
        "preserves_v1_cases_35": True,
        "cases_count": len(cases),
        "cases": cases,
    }
    expected_bundle = {
        "schema": "wp0047-stage1a-offline-expected/2",
        "candidate_revision": "r1",
        "author": "eld-owner-probe",
        "frozen_before_r1_execution": True,
        "cases_count": len(expected_map),
        "cases": expected_map,
    }
    return cases_bundle, expected_bundle


def build_ready_plan_template_r1() -> dict[str, Any]:
    return {
        "schema": "wp0047-stage1a-ready-plan-template/2",
        "candidate_revision": "r1",
        "author": "eld-owner-probe",
        "preserves_v1_freeze_commit": V1_FREEZE_COMMIT,
        "purpose": "Public host-path-free r1 invocation template. Each role instantiates its private ready-plan.json with concrete paths resolved from its coordinator-issued roots.json.",
        "invocation": {
            "argv": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@source/r1/stage1a_supervisor.py",
                "run",
                "--roots",
                "@speed_root/WP-0047/<role>/roots.json",
                "--out",
                "@run_root",
            ],
            "cwd": "@worktree",
            "timeout": 300,
        },
        "independent_rescore_invocation": {
            "argv": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@source/r1/stage1a_scorer.py",
                "score-run",
                "--roots",
                "@speed_root/WP-0047/<role>/roots.json",
                "--run-dir",
                "@run_root",
            ],
            "cwd": "@worktree",
            "timeout": 60,
        },
        "required_runtime_token": {
            "integrity_rid": 8192,
            "elevated": 0,
            "effective_admin": False,
        },
        "ceilings": {
            "units": 5,
            "retries": 0,
            "wall_s": 300,
            "preflight_hash_s": 240,
            "per_unit_s": 60,
            "job_commit_bytes": 536870912,
            "output_bytes": 33554432,
            "log_bytes": 4194304,
            "files": 128,
            "disk_free_initial_bytes": 2147483648,
            "disk_free_during_bytes": 1073741824,
        },
        "portability": {
            "works_from_gemini_worktree": True,
            "works_from_claude_worktree": True,
            "works_from_git_exported_reviewed_source": True,
            "note": "Copy docs/research/WP-0047/r1/ to any standalone directory, pass the role's coordinator-committed roots.json and a fresh non-existent --out directory inside @speed_root.",
        },
    }


def build_source_manifest_r1(repo_root: Path, ready_plan_sha: str) -> dict[str, Any]:
    tracked = [
        "CHANGELOG-r1.md",
        "build_stage1a_r1_artifacts.py",
        "expected-live-schema-r1.json",
        "offline-cases-r1.json",
        "offline-expected-r1.json",
        "ready-plan-template-r1.json",
        "stage1a_scorer.py",
        "stage1a_supervisor.py",
        "stage1a_worker.py",
        "win_coop.py",
    ]
    files: dict[str, dict[str, Any]] = {}
    for fname in tracked:
        fp = HERE / fname
        if not fp.is_file():
            raise FileNotFoundError(f"missing r1 file for manifest: {fname}")
        raw = fp.read_bytes()
        _check_hygiene(raw.decode("utf-8"), fname)
        files[fname] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    rc_sha = _sha256_file(repo_root / "docs" / "coordination" / "WP-0047" / "roots-commitments.json")
    return {
        "schema": "wp0047-stage1a-source-manifest/2",
        "candidate_revision": "r1",
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "preserves_v1_freeze_commit": V1_FREEZE_COMMIT,
        "preserves_v1_evidence_commit": V1_EVIDENCE_COMMIT,
        "roots_commitments_sha256": rc_sha,
        "files_count": len(files),
        "files": files,
        "private_ready_plan": {
            "filename": "ready-plan.json",
            "location_symbolic": "@speed_root/WP-0047/gemini/ready-plan.json",
            "sha256": ready_plan_sha,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and verify WP-0047 Stage 1a (r1) deterministic public artifacts.")
    ap.add_argument("--repo", type=Path, default=None, help="Explicit repository root (optional when running inside repo).")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--write-manifest", action="store_true")
    ap.add_argument("--ready-plan-sha256", type=str, default=None)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    repo_root = _resolve_repo_root(args.repo)
    exp_schema = build_expected_live_schema_r1(repo_root)
    cases_bundle, expected_bundle = build_offline_cases_and_expected_r1(repo_root, exp_schema)
    rp_tmpl = build_ready_plan_template_r1()

    targets = {
        "expected-live-schema-r1.json": _serialize(exp_schema),
        "offline-cases-r1.json": _serialize(cases_bundle),
        "offline-expected-r1.json": _serialize(expected_bundle),
        "ready-plan-template-r1.json": _serialize(rp_tmpl),
    }
    for name, text in targets.items():
        _check_hygiene(text, name)

    if args.write:
        for name, text in targets.items():
            (HERE / name).write_text(text, encoding="utf-8", newline="\n")
        print(json.dumps({"written": sorted(targets), "offline_cases": cases_bundle["cases_count"]}, indent=2))

    if args.write_manifest:
        if not args.ready_plan_sha256:
            raise ValueError("--write-manifest requires --ready-plan-sha256")
        man = build_source_manifest_r1(repo_root, args.ready_plan_sha256)
        mtxt = _serialize(man)
        _check_hygiene(mtxt, "source-manifest-r1.json")
        (HERE / "source-manifest-r1.json").write_text(mtxt, encoding="utf-8", newline="\n")
        print(json.dumps({"manifest_written": True, "files_count": man["files_count"], "manifest_sha256": _sha256_file(HERE / "source-manifest-r1.json")}, indent=2))

    if args.verify:
        mismatches = []
        for name, text in targets.items():
            fp = HERE / name
            if not fp.is_file() or fp.read_text(encoding="utf-8") != text:
                mismatches.append(name)
        man_path = HERE / "source-manifest-r1.json"
        if man_path.is_file():
            existing = json.loads(man_path.read_bytes().decode("utf-8"))
            rebuilt = build_source_manifest_r1(repo_root, existing["private_ready_plan"]["sha256"])
            if _serialize(rebuilt) != man_path.read_text(encoding="utf-8"):
                mismatches.append("source-manifest-r1.json")
        if mismatches:
            print(json.dumps({"verified": False, "mismatches": mismatches}, indent=2))
            return 1
        print(json.dumps({"verified": True, "candidate_revision": "r1", "files_verified": len(targets) + (1 if man_path.is_file() else 0), "offline_cases": cases_bundle["cases_count"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
