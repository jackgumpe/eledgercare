"""Deterministic stdlib generator and verifier for WP-0047 Stage 1a (r2) artifacts.

Generates and verifies (without importing or executing stage1a_scorer.py!):
  1. docs/research/WP-0047/r2/expected-live-schema.json
  2. docs/research/WP-0047/r2/offline-cases.json (44 cases: 35 v1 + 7 r1 + 2 r2)
  3. docs/research/WP-0047/r2/offline-expected.json
  4. docs/research/WP-0047/r2/ready-plan-template.json
  5. docs/research/WP-0047/r2/source-manifest.json (with --write-manifest or --verify)

Uses standard basenames inside r2/ for zero-friction reviewer export compatibility
(export docs/research/WP-0047/r2/ and point --source-dir directly to it).
Supports --repo <path> so --verify works even from a git-exported directory outside
the repository checkout. Preserves all frozen v1/r0 (a60c5e39 / d643007c), r1
(3504b161 / 5254cfae), and prior prereview artifacts untouched.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
from typing import Any

HERE = Path(__file__).resolve().parent
RESERVATION_BASE = "9422408e58d22b26ba4da54c7bd9e2f2a5f8306c"
V1_FREEZE_COMMIT = "a60c5e399cb2dbeb774b834ef9f0ab08f653c4f7"
V1_EVIDENCE_COMMIT = "d643007c94383fbc8eed4d9e13420be1a8f1883a"
R1_FREEZE_COMMIT = "3504b161c92f824a66ea6eed3e36f3f31fb4b78e"
R1_EVIDENCE_COMMIT = "5254cfae3c615078b7432cbbc935012caaf1439e"
PEER_REVIEW_COMMIT = "f0518d98d81b35e48840103c8fd3d8cd079a3b38"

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


def build_expected_live_schema_r2(repo_root: Path) -> dict[str, Any]:
    r1_dir = repo_root / "docs" / "research" / "WP-0047" / "r1"
    r1_schema = json.loads((r1_dir / "expected-live-schema-r1.json").read_bytes().decode("utf-8"))
    s = copy.deepcopy(r1_schema)
    s["schema"] = "wp0047-stage1a-expected-live-schema/3"
    s["candidate_revision"] = "r2"
    s["preserves_v1_freeze_commit"] = V1_FREEZE_COMMIT
    s["preserves_v1_evidence_commit"] = V1_EVIDENCE_COMMIT
    s["preserves_r1_freeze_commit"] = R1_FREEZE_COMMIT
    s["preserves_r1_evidence_commit"] = R1_EVIDENCE_COMMIT
    s["reconciled_peer_review_commit"] = PEER_REVIEW_COMMIT
    s["expected_path_hooks_2"] = list(EXPECTED_PATH_HOOKS_2)
    s["expected_raw_witness_fields_r2"] = {
        "B1": "cut1a-startup.json:meta_path_initial (3 stdlib class qualnames via _qual())",
        "R1": "results.json:control_records (exact verdict, order_integrity, conflict_keys, missing_keys, first_conflict, first_finding)",
        "R2": "child-call.json & supervisor-call.json:call_filetime (coarse FILETIME) and returned_filetime (precise FILETIME)",
        "R3": "child-call.json & supervisor-call.json:resume_previous_suspend_count == 1",
        "R4": "scorer.json:write_probes[m] = {error: 32, requested_access: 0x40000000, share: 7, at, at_ft} + supervisor receipt write_probe_error == 32",
        "R5": "cut1a-startup.json:path_hooks_initial (2 stdlib hooks)",
        "N1": "results.json:scoring_errors (per-unit defensive catch -> U without losing results.json)",
        "N2": "scorer.json & unit-witness.json: unnormalizable external DLL sanitized to <external>/<basename> while retaining M conflict",
        "N3": "stage1a_supervisor.py verify-manifest: role-aware ready-plan validation supporting both Gemini and Claude structures",
        "N4": "stage1a_scorer.py score-unit: implemented standalone single-unit CLI subcommand",
        "N5": "capacities.json:disk_free_initial_bytes, disk_free_min_bytes, disk_free_end_bytes; preflight.json:model_revision_witness from @model/.cache/*.metadata",
        "N6": "unit-score.json & unit-witness.json:original_register_compatibility (non-waiving M reporting of WP-0046 register-r2 31-key & literal PATH rows)",
    }
    s["r2_reconciliation_with_claude_f0518d98"] = {
        "peer_commit": PEER_REVIEW_COMMIT,
        "resolved_blocking": ["B1", "R1"],
        "resolved_required_witnesses": ["R2", "R3", "R4", "R5"],
        "fallback_F_R2R5_needed": False,
        "resolved_recommended": ["N1", "N2", "N3", "N4", "N5", "N6"],
        "preserved_genuine_discrepancies_and_deferrals": ["XB1g", "XB2", "D1", "D2", "D3"],
    }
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


def build_offline_cases_and_expected_r2(
    repo_root: Path, expected_schema_r2: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    r1_dir = repo_root / "docs" / "research" / "WP-0047" / "r1"
    r1_cases = json.loads((r1_dir / "offline-cases-r1.json").read_bytes().decode("utf-8"))
    r1_exp = json.loads((r1_dir / "offline-expected-r1.json").read_bytes().decode("utf-8"))

    cases = copy.deepcopy(r1_cases["cases"])
    expected_map = copy.deepcopy(r1_exp["cases"])

    # Align RQ1..RQ5 clause label to r2 scorer's R1 label (verdict/fields unchanged).
    for cid in (
        "RQ1_all_5_units_expected",
        "RQ2_reused_worker_instance",
        "RQ3_c01_wrong_reason_I_alone",
        "RQ4_c03_unattempted",
        "RQ5_c02_wrong_missing_key",
    ):
        expected_map[cid]["clause"] = "T8/R-F2/R1 route qualification"

    slim_schema = {
        "scheduled_units": expected_schema_r2["scheduled_units"],
        "expected_unit_verdicts": expected_schema_r2["expected_unit_verdicts"],
        "expected_per_unit_records": expected_schema_r2["expected_per_unit_records"],
    }

    # New r2 regression 1: RQ6 Claude exact wrongcause (c01 + PYTHONPATH, c03 omits cut1a-metadata.json)
    sc6, wt6 = _make_synth_route(expected_schema_r2)
    sc6["c01"]["conflict_keys"] = sorted(
        sc6["c01"]["conflict_keys"] + ["e_child.PYTHONPATH", "e_launch.PYTHONPATH"]
    )
    sc6["c01"]["first_conflict"] = sorted(
        sc6["c01"]["first_conflict"] + ["e_child.PYTHONPATH", "e_launch.PYTHONPATH"]
    )
    sc6["c01"]["first_finding"] = list(sc6["c01"]["first_conflict"])
    sc6["c03"]["conflict_keys"] = ["inventory.omit:cut1a-metadata.json"]
    sc6["c03"]["missing_keys"] = ["member.cut1a-metadata.json.content"]
    sc6["c03"]["first_conflict"] = ["inventory.omit:cut1a-metadata.json"]
    sc6["c03"]["first_finding"] = [
        "inventory.omit:cut1a-metadata.json",
        "member.cut1a-metadata.json.content",
    ]
    cases.append(
        {
            "case_id": "RQ6_claude_wrongcause",
            "kind": "route_qualification",
            "description": "R1 Claude exact wrongcause discriminator: c01 has extra PYTHONPATH and c03 omits cut1a-metadata.json; route MUST reject (M).",
            "input": {"unit_scores": sc6, "unit_witnesses": wt6, "expected_schema": slim_schema},
        }
    )
    expected_map["RQ6_claude_wrongcause"] = {
        "case_id": "RQ6_claude_wrongcause",
        "clause": "T8/R-F2/R1 route qualification",
        "control_statuses": {"c01": "M", "c02": "P", "c03": "M", "u01": "P", "u02": "P"},
        "cross_unit_conflict_keys": [],
        "distinct_protected_ntfs_objects": 14,
        "distinct_supervisors": 5,
        "distinct_workers": 5,
        "route_qualified_stage1a": False,
        "stage": "1a",
        "unattempted_units": [],
        "verdict": "M",
    }

    # New r2 regression 2: XB2 both-endpoints-missing declared delta distinction
    cases.append(
        {
            "case_id": "XB2_both_endpoints_missing_declared_delta",
            "kind": "bridge_delta",
            "description": "Explicitly distinguishes a declared delta omitted from BOTH early and late projections (U with both early_endpoint_unobserved and late_endpoint_unobserved) from one-endpoint-missing and from undeclared mismatch (WP-0046 XB2).",
            "input": {
                "scope": "2",
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {
                    "verdict": "P",
                    "projection": {
                        "PYTHONUTF8": {"state": "present", "value": "1"},
                        "route": {"state": "present", "value": "direct-stock"},
                    },
                },
                "stage2": {
                    "projection": {
                        "PYTHONUTF8": {"state": "present", "value": "1"},
                        "route": {"state": "present", "value": "direct-stock"},
                    }
                },
            },
        }
    )
    expected_map["XB2_both_endpoints_missing_declared_delta"] = {
        "case_id": "XB2_both_endpoints_missing_declared_delta",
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
                    "early_observed": False,
                    "endpoint_violations": [],
                    "late_observed": False,
                    "predicate_bound": True,
                }
            },
            "joined": False,
        },
        "first_conflict": [],
        "first_finding": ["bridge.CUDA_VISIBLE_DEVICES"],
        "missing": [
            {
                "endpoint": "early",
                "key": "bridge.CUDA_VISIBLE_DEVICES",
                "reason": "early_endpoint_unobserved",
            },
            {
                "endpoint": "late",
                "key": "bridge.CUDA_VISIBLE_DEVICES",
                "reason": "late_endpoint_unobserved",
            },
        ],
        "missing_keys": ["bridge.CUDA_VISIBLE_DEVICES"],
        "order_integrity": None,
        "stage": "2",
        "subject": "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
        "verdict": "U",
    }

    cases_bundle = {
        "schema": "wp0047-stage1a-offline-cases/3",
        "candidate_revision": "r2",
        "author": "eld-owner-probe",
        "frozen_before_r2_execution": True,
        "preserves_v1_cases_35": True,
        "preserves_r1_cases_42": True,
        "cases_count": len(cases),
        "cases": cases,
    }
    expected_bundle = {
        "schema": "wp0047-stage1a-offline-expected/3",
        "candidate_revision": "r2",
        "author": "eld-owner-probe",
        "frozen_before_r2_execution": True,
        "cases_count": len(expected_map),
        "cases": expected_map,
    }
    return cases_bundle, expected_bundle


def build_ready_plan_template_r2() -> dict[str, Any]:
    return {
        "schema": "wp0047-stage1a-ready-plan-template/3",
        "candidate_revision": "r2",
        "author": "eld-owner-probe",
        "preserves_v1_freeze_commit": V1_FREEZE_COMMIT,
        "preserves_r1_freeze_commit": R1_FREEZE_COMMIT,
        "reconciled_peer_review_commit": PEER_REVIEW_COMMIT,
        "purpose": "Public host-path-free r2 invocation template. Each role instantiates its private ready-plan.json with concrete paths resolved from its coordinator-issued roots.json.",
        "invocation": {
            "argv": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@source/r2/stage1a_supervisor.py",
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
                "@source/r2/stage1a_scorer.py",
                "score-run",
                "--roots",
                "@speed_root/WP-0047/<role>/roots.json",
                "--run-dir",
                "@run_root",
            ],
            "cwd": "@worktree",
            "timeout": 60,
        },
        "single_unit_rescore_invocation": {
            "argv": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@source/r2/stage1a_scorer.py",
                "score-unit",
                "--roots",
                "@speed_root/WP-0047/<role>/roots.json",
                "--arm-dir",
                "@run_root/<unit_id>",
            ],
            "cwd": "@worktree",
            "timeout": 30,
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
        "reviewer_export_instructions": {
            "export_subpath": "docs/research/WP-0047/r2",
            "standard_basenames_inside_r2": True,
            "verify_command": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@export/docs/research/WP-0047/r2/stage1a_supervisor.py",
                "verify-manifest",
                "--roots",
                "@speed_root/WP-0047/claude/roots.json",
            ],
            "route_command": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@export/docs/research/WP-0047/r2/stage1a_supervisor.py",
                "run",
                "--roots",
                "@speed_root/WP-0047/claude/roots.json",
                "--out",
                "@run_root",
            ],
            "adapter_source_dir_flag": "--source-dir @export/docs/research/WP-0047/r2",
            "note": "All r2 artifacts use standard basenames (source-manifest.json, expected-live-schema.json, offline-cases.json, offline-expected.json, ready-plan-template.json) inside r2/, so reviewer tools (admission.py, adapt_gemini.py, repro.py) target @export/docs/research/WP-0047/r2 directly without renaming or mutating coordinator roots.json.",
        },
    }


def build_source_manifest_r2(repo_root: Path, ready_plan_sha: str) -> dict[str, Any]:
    tracked = [
        "CHANGELOG-r2.md",
        "build_stage1a_artifacts.py",
        "expected-live-schema.json",
        "offline-cases.json",
        "offline-expected.json",
        "ready-plan-template.json",
        "stage1a_scorer.py",
        "stage1a_supervisor.py",
        "stage1a_worker.py",
        "win_coop.py",
    ]
    files: dict[str, dict[str, Any]] = {}
    for fname in tracked:
        fp = HERE / fname
        if not fp.is_file():
            raise FileNotFoundError(f"missing r2 file for manifest: {fname}")
        raw = fp.read_bytes()
        _check_hygiene(raw.decode("utf-8"), fname)
        files[fname] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    rc_sha = _sha256_file(repo_root / "docs" / "coordination" / "WP-0047" / "roots-commitments.json")
    return {
        "schema": "wp0047-stage1a-source-manifest/3",
        "candidate_revision": "r2",
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "preserves_v1_freeze_commit": V1_FREEZE_COMMIT,
        "preserves_v1_evidence_commit": V1_EVIDENCE_COMMIT,
        "preserves_r1_freeze_commit": R1_FREEZE_COMMIT,
        "preserves_r1_evidence_commit": R1_EVIDENCE_COMMIT,
        "reconciled_peer_review_commit": PEER_REVIEW_COMMIT,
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
    ap = argparse.ArgumentParser(description="Build and verify WP-0047 Stage 1a (r2) deterministic public artifacts.")
    ap.add_argument("--repo", type=Path, default=None, help="Explicit repository root (optional when running inside repo).")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--write-manifest", action="store_true")
    ap.add_argument("--ready-plan-sha256", type=str, default=None)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    repo_root = _resolve_repo_root(args.repo)
    exp_schema = build_expected_live_schema_r2(repo_root)
    cases_bundle, expected_bundle = build_offline_cases_and_expected_r2(repo_root, exp_schema)
    rp_tmpl = build_ready_plan_template_r2()

    targets = {
        "expected-live-schema.json": _serialize(exp_schema),
        "offline-cases.json": _serialize(cases_bundle),
        "offline-expected.json": _serialize(expected_bundle),
        "ready-plan-template.json": _serialize(rp_tmpl),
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
        man = build_source_manifest_r2(repo_root, args.ready_plan_sha256)
        mtxt = _serialize(man)
        _check_hygiene(mtxt, "source-manifest.json")
        (HERE / "source-manifest.json").write_text(mtxt, encoding="utf-8", newline="\n")
        print(
            json.dumps(
                {
                    "manifest_written": True,
                    "files_count": man["files_count"],
                    "manifest_sha256": _sha256_file(HERE / "source-manifest.json"),
                },
                indent=2,
            )
        )

    if args.verify:
        mismatches = []
        for name, text in targets.items():
            fp = HERE / name
            if not fp.is_file() or fp.read_text(encoding="utf-8") != text:
                mismatches.append(name)
        man_path = HERE / "source-manifest.json"
        if man_path.is_file():
            existing = json.loads(man_path.read_bytes().decode("utf-8"))
            rebuilt = build_source_manifest_r2(repo_root, existing["private_ready_plan"]["sha256"])
            if _serialize(rebuilt) != man_path.read_text(encoding="utf-8"):
                mismatches.append("source-manifest.json")
        if mismatches:
            print(json.dumps({"verified": False, "mismatches": mismatches}, indent=2))
            return 1
        print(
            json.dumps(
                {
                    "verified": True,
                    "candidate_revision": "r2",
                    "files_verified": len(targets) + (1 if man_path.is_file() else 0),
                    "offline_cases": cases_bundle["cases_count"],
                },
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
