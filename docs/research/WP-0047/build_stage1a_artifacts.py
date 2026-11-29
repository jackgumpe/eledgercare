"""Deterministic stdlib generator and verifier for WP-0047 Stage 1a public artifacts.

Generates and verifies (without importing or executing stage1a_scorer.py!):
  1. docs/research/WP-0047/register-wp0047-stage1a.json
  2. docs/research/WP-0047/expected-live-schema.json
  3. docs/research/WP-0047/offline-cases.json
  4. docs/research/WP-0047/offline-expected.json
  5. docs/research/WP-0047/ready-plan-template.json
  6. docs/research/WP-0047/source-manifest.json (with --write-manifest or --verify)

Zero third-party imports, zero Q0 child invocations, zero host paths in public
artifacts (enforced by strict HOST_PATH_RE hygiene check on every output).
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
REPO_ROOT = HERE.parents[2]
RESERVATION_BASE = "9422408e58d22b26ba4da54c7bd9e2f2a5f8306c"
WP47_PARENT = "a7a4184062a3cddd90b067ea6bba81a5cfdeb0a5"
STAGE_ORDER = ["0", "1a", "1b", "2", "3"]

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)

DERIVED_SYS_FLAGS_18: dict[str, int | bool] = {
    "bytes_warning": 0,
    "debug": 0,
    "dev_mode": False,
    "dont_write_bytecode": 1,
    "hash_randomization": 0,
    "ignore_environment": 0,
    "inspect": 0,
    "int_max_str_digits": 4300,
    "interactive": 0,
    "isolated": 0,
    "no_site": 0,
    "no_user_site": 1,
    "optimize": 0,
    "quiet": 0,
    "safe_path": True,
    "utf8_mode": 1,
    "verbose": 0,
    "warn_default_encoding": 0,
}

C01_EXPECTED_SYS_FLAGS_18: dict[str, int | bool] = {
    **DERIVED_SYS_FLAGS_18,
    "isolated": 1,
    "ignore_environment": 1,
    "hash_randomization": 1,
    "utf8_mode": 0,
}

OS_PASSTHROUGH_7 = [
    "ComSpec",
    "NUMBER_OF_PROCESSORS",
    "OS",
    "PATHEXT",
    "PROCESSOR_ARCHITECTURE",
    "SystemRoot",
    "windir",
]

ALLOWLIST_CHILD_32 = sorted(
    [
        *OS_PASSTHROUGH_7,
        "CUDA_CACHE_PATH",
        "CUDA_DEVICE_ORDER",
        "CUDA_VISIBLE_DEVICES",
        "HF_HOME",
        "HF_HUB_DISABLE_TELEMETRY",
        "HF_HUB_DISABLE_XET",
        "HF_HUB_OFFLINE",
        "HF_MODULES_CACHE",
        "HOME",
        "PATH",
        "PIP_NO_INDEX",
        "PYTHONDONTWRITEBYTECODE",
        "PYTHONHASHSEED",
        "PYTHONIOENCODING",
        "PYTHONNOUSERSITE",
        "PYTHONUNBUFFERED",
        "PYTHONUTF8",
        "SETUPTOOLS_USE_DISTUTILS",
        "TEMP",
        "TMP",
        "TORCHINDUCTOR_CACHE_DIR",
        "TORCH_HOME",
        "TRANSFORMERS_OFFLINE",
        "USERPROFILE",
        "XDG_CACHE_HOME",
    ]
)
ALLOWLIST_LAUNCH_33 = sorted([*ALLOWLIST_CHILD_32, "__PYVENV_LAUNCHER__"])
assert len(ALLOWLIST_CHILD_32) == 32
assert len(ALLOWLIST_LAUNCH_33) == 33

FORBIDDEN_ABSENT_ENV_SENTINELS_13 = [
    "__PYVENV_LAUNCHER__",
    "PYTHONPATH",
    "PYTHONHOME",
    "PYTHONSAFEPATH",
    "PYTHONCASEOK",
    "PYTHONWARNINGS",
    "PYTHONUSERBASE",
    "PYTHONSTARTUP",
    "VIRTUAL_ENV",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "CUBLAS_WORKSPACE_CONFIG",
]

EXPECTED_SYS_PATH_6 = [
    "@base/python312.zip",
    "@base/DLLs",
    "@base/Lib",
    "@base",
    "@venv",
    "@venv/Lib/site-packages",
]

EXPECTED_META_PATH_3 = [
    "_frozen_importlib.BuiltinImporter",
    "_frozen_importlib.FrozenImporter",
    "_frozen_importlib_external.PathFinder",
]

EXPECTED_MEMBERS_3 = [
    "cut1a-metadata.json",
    "cut1a-startup.json",
    "rehearsal-payload.bin",
]

C02_EXPECTED_MISSING_FLAGS_18 = sorted(f"flags.{k}" for k in DERIVED_SYS_FLAGS_18)
C02_EXPECTED_FIRST_FINDING_15 = sorted(
    set(C02_EXPECTED_MISSING_FLAGS_18)
    - {"flags.ignore_environment", "flags.hash_randomization", "flags.utf8_mode"}
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _load_repo_json(rel: str) -> Any:
    return json.loads((REPO_ROOT / rel).read_bytes().decode("utf-8"))


def _check_hygiene(text: str, name: str) -> None:
    m = HOST_PATH_RE.search(text)
    if m:
        raise ValueError(f"Host path leaked into {name}: {m.group(0)!r}")


def _serialize(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"


def _normalize_pep503(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


# =============================================================================
# 1. Register: resolves all 105 WP-0046 Pi_1a obligations + 1 narrow guard
# =============================================================================

def build_register() -> dict[str, Any]:
    reg46 = _load_repo_json("docs/research/WP-0046/register-r2.json")
    rc = _load_repo_json("docs/coordination/WP-0047/roots-commitments.json")
    rc_sha = _sha256_file(REPO_ROOT / "docs/coordination/WP-0047/roots-commitments.json")

    entries = copy.deepcopy(reg46["entries"])
    extended = copy.deepcopy(reg46["extended_obligations"])
    by_orig = {e["key"]: e for e in entries}
    by_ext = {e["key"]: e for e in extended}

    # --- Update Stage-0 & Stage-1a bindings resolving all 4 hard-unbound + 5 pending + R-F1..R-F9 ---
    # 1. static.venv.pyvenv_cfg (was unbound_pre_stage1a -> bound_static_rule)
    cfg = by_ext["static.venv.pyvenv_cfg"]
    cfg["expected"] = {
        "bytes": rc["static_q0_intake"]["pyvenv.cfg"]["bytes"],
        "sha256": rc["static_q0_intake"]["pyvenv.cfg"]["sha256"],
        "semantic_fields": {
            "home": "@base",
            "include-system-site-packages": "false",
            "version": "3.12.10",
            "executable": "@base/python.exe",
        },
        "pre_launch_guard": "FILE_SHARE_READ handle held across worker execution",
    }
    cfg["binding_status"] = "bound_static_rule"
    cfg["status"] = "bound_wp0047_stage1a_ready_for_rev1a"
    cfg["missing_precondition"] = ["Independent Rev_1a review and coordinator internal Stage-1a admission"]
    cfg["alternatives_or_notes"] = "Resolved in WP-0047 Stage 1a via coordinator roots-commitments.json and read-only static audit (328 B, sha256 351dd698...)."

    # 2. static.venv.pth_inventory (was unbound_pre_stage1a -> bound_static_rule)
    pth = by_ext["static.venv.pth_inventory"]
    pth["expected"] = {
        "venv_recursive_pth_inventory": {
            "Lib/site-packages/distutils-precedence.pth": {
                "bytes": rc["static_q0_intake"]["distutils-precedence.pth"]["bytes"],
                "sha256": rc["static_q0_intake"]["distutils-precedence.pth"]["sha256"],
            }
        },
        "base_recursive_pth_or_customize_files": {},
        "venv_customize_files": [],
        "startup_hook_analysis": {
            "file": "Lib/site-packages/distutils-precedence.pth",
            "default_behavior_under_old_31_key_env": "os.environ.get('SETUPTOOLS_USE_DISTUTILS', 'local') == 'local' -> imports third-party _distutils_hack and installs DistutilsMetaFinder (INCOMPATIBLE with Stage-1a pure-stdlib gate!)",
            "narrow_stage1a_guard": "e_launch['SETUPTOOLS_USE_DISTUTILS'] = 'stdlib' -> enabled=False on BOTH standard (-s -P -B -u) AND wrong-flags control c01 (-I -B -u), preserving unmodified executables/config and zero third-party startup imports.",
        },
        "pre_launch_guard": "FILE_SHARE_READ handle held across worker execution",
    }
    pth["binding_status"] = "bound_static_rule"
    pth["status"] = "bound_wp0047_stage1a_ready_for_rev1a"
    pth["missing_precondition"] = ["Independent Rev_1a review and coordinator internal Stage-1a admission"]
    pth["alternatives_or_notes"] = "Resolved in WP-0047 Stage 1a via read-only audit and coordinator roots-commitments.json (151 B, sha256 2638ce9e...)."

    # 3. cpu.entry.coordinator_roots_manifest (was unbound_pre_stage1a -> bound_static_rule)
    crm = by_ext["cpu.entry.coordinator_roots_manifest"]
    crm["expected"] = {
        "commitments_file": "docs/coordination/WP-0047/roots-commitments.json",
        "commitments_file_sha256": rc_sha,
        "required_symbolic_roots": rc["roles"]["gemini"]["symbols"],
        "role_manifest_sha256_commitments": {
            r: v["manifest_sha256"] for r, v in sorted(rc["roles"].items())
        },
    }
    crm["binding_status"] = "bound_static_rule"
    crm["status"] = "bound_wp0047_stage1a_ready_for_rev1a"
    crm["missing_precondition"] = ["Coordinator internal Stage-1a admission"]
    crm["alternatives_or_notes"] = "Resolved in WP-0047 Stage 1a by coordinator-issued roots-commitments.json and verified private roots.json (78761a3b...)."

    # 4. cpu.entry.stage1a_source_pin (was unbound_pre_stage1a -> bound_stage1a_frozen_source)
    sp = by_ext["cpu.entry.stage1a_source_pin"]
    sp["expected"] = {
        "required_files": [
            "docs/research/WP-0047/win_coop.py",
            "docs/research/WP-0047/stage1a_worker.py",
            "docs/research/WP-0047/stage1a_scorer.py",
            "docs/research/WP-0047/stage1a_supervisor.py",
            "docs/research/WP-0047/build_stage1a_artifacts.py",
            "docs/research/WP-0047/expected-live-schema.json",
            "docs/research/WP-0047/register-wp0047-stage1a.json",
            "docs/research/WP-0047/ready-plan-template.json",
        ],
        "manifest_locator": "docs/research/WP-0047/source-manifest.json",
        "private_ready_plan_filename": "ready-plan.json",
    }
    sp["binding_status"] = "bound_static_rule"
    sp["status"] = "bound_wp0047_stage1a_pending_rev1a"
    sp["missing_precondition"] = ["Independent Rev_1a review of frozen WP-0047 source commit and coordinator internal admission"]
    sp["alternatives_or_notes"] = "Resolved in WP-0047 Stage 1a: executable supervisor/worker/scorer and manifest authored and frozen before live execution."

    # 5..9: Previously pending Pi_1a keys -> bound_static_rule (awaiting Rev_1a + live execution)
    lim = by_orig["limits"]
    lim["binding_status"] = "bound_static_rule"
    lim["status"] = "bound_wp0047_stage1a_ceilings"
    lim["expected"]["wp0047_stage1a_active_ceilings"] = {
        "scheduled_units": 5,
        "retries": 0,
        "concurrency": 1,
        "wall_s": 300,
        "preflight_hash_s": 240,
        "per_unit_s": 60,
        "host_job_commit_bytes": 512 * (1 << 20),
        "output_bytes": 32 * (1 << 20),
        "log_bytes": 4 * (1 << 20),
        "files": 128,
        "disk_free_initial_bytes": 2 * (1 << 30),
        "disk_free_during_bytes": 1 * (1 << 30),
        "gpu_leases": 0,
        "cuda_calls": 0,
        "torch_imports": 0,
        "third_party_startup_imports": 0,
        "formal_resource_release_owner": "eld-coordinator",
    }
    lim["missing_precondition"] = ["Coordinator internal Stage-1a admission (Stage 1b/2 remain separately held)"]

    rr = by_orig["cpu.route_rehearsal"]
    rr["binding_status"] = "bound_static_rule"
    rr["status"] = "bound_wp0047_stage1a_pending_execution"
    rr["expected"]["decisive_units"] = ["u01", "u02"]
    rr["expected"]["control_units"] = [
        {"id": "c01", "control_kind": "deliberate_launch_intervention", "expected_verdict": "M"},
        {"id": "c02", "control_kind": "dropped_flag_observation", "expected_verdict": "U"},
        {"id": "c03", "control_kind": "joint_member_omission", "expected_verdict": "M"},
    ]
    rr["expected"]["handoff_mechanism"] = "ReOpenFile two-step read-only exclusive FILE_OBJECT + DuplicateHandle(GENERIC_READ) + FILE_SHARE_READ-only scorer fresh open"
    rr["missing_precondition"] = ["Rev_1a independent review and coordinator internal Stage-1a admission"]

    oi = by_orig["cpu.original_inventory"]
    oi["binding_status"] = "bound_static_rule"
    oi["status"] = "bound_wp0047_stage1a_pending_execution"
    oi["expected"]["expected_member_keys_per_unit"] = EXPECTED_MEMBERS_3
    oi["expected"]["rf2_custody_scope_resolved"] = "M_chk = {k in I_r : E_r == None or k in E_r}; zero spurious member.<k>.record U on omitted members (c03/XI1)."
    oi["missing_precondition"] = ["Rev_1a independent review and coordinator internal Stage-1a admission"]

    # R-F6: Replace ALL legacy aggregate booleans in cpu.import_resolution with keyed per-origin atoms!
    cir = by_orig["cpu.import_resolution"]
    cir["binding_status"] = "bound_static_rule"
    cir["status"] = "bound_wp0047_stage1a_pending_execution"
    cir["expected"] = {
        "rf6_aggregate_booleans_removed": True,
        "venv_activation_hypothesis_O3": "e_launch.__PYVENV_LAUNCHER__ == present('@venv/Scripts/python.exe') and e_child.__PYVENV_LAUNCHER__ == absent (prospective on real Q0 @venv; tested in Stage 1a)",
        "startup_guard_amendment": "e_launch.SETUPTOOLS_USE_DISTUTILS == e_child.SETUPTOOLS_USE_DISTUTILS == present('stdlib') preventing distutils-precedence.pth from importing _distutils_hack on both standard (-s -P -B -u) and c01 (-I -B -u)",
        "per_origin_keyed_atoms": {
            "resolution": {
                "executable": "@venv/Scripts/python.exe",
                "_base_executable": "@base/python.exe",
                "prefix": "@venv",
                "exec_prefix": "@venv",
                "base_prefix": "@base",
                "base_exec_prefix": "@base",
                "site_loaded": True,
                "enable_user_site": False,
            },
            "sys_path_indexed_atoms": {f"sys_path.{i}": v for i, v in enumerate(EXPECTED_SYS_PATH_6)},
            "meta_path_indexed_atoms": {f"meta_path.{i}": v for i, v in enumerate(EXPECTED_META_PATH_3)},
            "per_module_origin_rule": "Every loaded module m (initial and post-metadata) emits module.<m>.origin in {'built-in','frozen','@base/Lib','@base/DLLs','@source'} (plus documented CPython 3.12 stdlib synthetic aliases typing.io/typing.re tied to @base/Lib/typing.py).",
            "per_dll_origin_rule": "Every passive LOAD_DLL_DEBUG_EVENT emits dll.<idx>.<basename> restricted to @system_root/ or @base/ and excluding CUDA/torch DLLs.",
            "per_distribution_atoms": "33 keyed dist.<pep503_name> atoms (exact version + origin_root=='@venv/Lib/site-packages') plus conflict dist.<extra> for any unlisted distribution.",
            "per_forbidden_spec_atoms": ["forbidden_spec.flash_attn", "forbidden_spec.triton", "forbidden_spec.xformers", "customize_spec.sitecustomize", "customize_spec.usercustomize"],
            "per_forbidden_module_atoms": ["forbidden_module._distutils_hack", "forbidden_module.torch", "forbidden_module.transformers", "forbidden_module.numpy", "forbidden_module.psutil", "forbidden_module.pypdfium2", "forbidden_module.PIL"],
            "per_runtime_file_atoms": [
                "runtime_file.transformers/cache_utils.py",
                "runtime_file.torch/_torch_docs.py",
                "runtime_file.torch/version.py",
                "runtime_file.torch/lib/cudart64_13.dll",
                "runtime_file.torch/cuda/streams.py",
            ],
            "base_site_packages_inventory_ref": "extended:static.venv.base_site_packages_inventory",
        },
        "torch_imported_in_stage1a": False,
        "stage1b_torch_and_dlls_ref": "extended:cpu.stage1b.torch_import_and_dlls",
    }
    cir["missing_precondition"] = ["Rev_1a independent review and coordinator internal Stage-1a admission"]
    cir["alternatives_or_notes"] = "Resolves R-F6 completely: removes all legacy aggregate booleans so every failing module, DLL, finder, path index, or distribution preserves its exact identity in firstConflict/firstFinding."

    ctrls = by_ext["cpu.controls.stage1a_3_live_controls"]
    ctrls["binding_status"] = "bound_static_rule"
    ctrls["status"] = "bound_wp0047_stage1a_pending_execution"
    ctrls["expected"] = {
        "controls": [
            {
                "id": "c01",
                "control_kind": "deliberate_launch_intervention",
                "perturbation": "launch with -I -B -u instead of -s -P -B -u under same 33-key e_launch",
                "expected_verdict": "M",
                "expected_conflict_keys": ["command.orig_argv", "flags.hash_randomization", "flags.ignore_environment", "flags.isolated", "flags.utf8_mode"],
                "expected_missing_keys": [],
                "expected_first_conflict": ["command.orig_argv"],
            },
            {
                "id": "c02",
                "control_kind": "dropped_flag_observation",
                "perturbation": "unmodified -s -P -B -u launch with capture_sys_flags=False in unit observation cut",
                "expected_verdict": "U",
                "expected_conflict_keys": [],
                "expected_missing_keys": C02_EXPECTED_MISSING_FLAGS_18,
                "expected_first_finding": C02_EXPECTED_FIRST_FINDING_15,
            },
            {
                "id": "c03",
                "control_kind": "joint_member_omission",
                "perturbation": "unmodified -s -P -B -u launch omitting rehearsal-payload.bin from both I_r and R_r while retained in independent E_r",
                "expected_verdict": "M",
                "expected_conflict_keys": ["inventory.omit:rehearsal-payload.bin"],
                "expected_missing_keys": [],
                "expected_first_conflict": ["inventory.omit:rehearsal-payload.bin"],
            },
        ]
    }
    ctrls["missing_precondition"] = ["Rev_1a independent review and coordinator internal Stage-1a admission"]

    # R-F3: Resolve cpu.env.PATH with deterministic expansion rule instead of literal template!
    epath = by_ext["cpu.env.PATH"]
    epath["expected"] = {
        "expansion_rule": "expand_stage1a_path(SystemRoot) = SystemRoot.rstrip('\\\\/') + '\\\\System32;' + SystemRoot.rstrip('\\\\/')",
        "normalized_symbolic_form": "@system_root\\System32;@system_root",
        "venv_scripts_excluded": True,
        "replaces_literal_template_RF3": True,
        "bridge_projection_included": True,
    }
    epath["comparator"] = "deterministic_expansion_exact_string"
    epath["alternatives_or_notes"] = "Resolves R-F3: replaces unexpanded '%SystemRoot%/System32;%SystemRoot%' literal with deterministic expand_stage1a_path(SystemRoot) evaluated against concrete supervisor OS SystemRoot receipt."

    # R-F4: Reclassify os_passthrough_7 honestly as bound_relational_with_bridge_projection!
    os18 = by_ext["cpu.env.cache_and_os_keys_18"]
    os18["binding_status"] = "bound_relational_with_bridge_projection"
    os18["expected"]["os_passthrough_7_classification_RF4"] = "bound_relational_with_bridge_projection"
    os18["expected"]["os_passthrough_7_rule"] = (
        "Captured from ordinary-user supervisor OS env into private os-passthrough-receipt.json, "
        "verified verbatim in e_launch and e_child (Win32 raw + uppercase os.environ), and exported "
        "(SHA-256 publicly, exact string privately) into Stage-1->2 bridge projection so session/host drift yields M."
    )
    os18["alternatives_or_notes"] = "Resolves R-F4: stops labelling relational supervisor OS keys as static host-independent literals and binds them into the Stage-1->2 bridge projection."

    # Update cpu.env.closed_allowlist_31 -> document old 31-key incompatibility + new 32/33 closed allowlist!
    c31 = by_ext["cpu.env.closed_allowlist_31"]
    c31["expected"]["old_wp0043_stock_allowlist_31_preserved"] = c31["expected"]["exact_child_allowlist_31"]
    c31["expected"]["old_31_key_stage1a_incompatibility"] = (
        "INCOMPATIBLE with WP-0047 Stage 1a pure-stdlib startup gate: omitting SETUPTOOLS_USE_DISTUTILS causes Q0 "
        "@venv/Lib/site-packages/distutils-precedence.pth (sha256 2638ce9e...) to default to 'local' and execute "
        "__import__('_distutils_hack').add_shim() during Python startup."
    )
    c31["expected"]["wp0047_stage1a_amended_child_allowlist_32"] = ALLOWLIST_CHILD_32
    c31["expected"]["wp0047_stage1a_amended_launch_allowlist_33"] = ALLOWLIST_LAUNCH_33
    c31["expected"]["windows_case_handling"] = (
        "e_launch and child Win32 GetEnvironmentStringsW() match exact canonical casing (ComSpec, SystemRoot, windir); "
        "child Python os.environ matches uppercased 32-key bijection."
    )
    c31["alternatives_or_notes"] = "Preserves exact old 31-key stock profile incompatibility and binds the narrow 32-child / 33-launch WP-0047 Stage-1a profile adding SETUPTOOLS_USE_DISTUTILS='stdlib'."

    # R-F1: Update gate.stage1_to_stage2_bridge with endpoint-predicated Delta(e1, e2) including SETUPTOOLS_USE_DISTUTILS & OS-7!
    g12 = by_ext["gate.stage1_to_stage2_bridge"]
    g12["expected"]["rf1_endpoint_predicated_bridge_fix"] = (
        "Implemented offline in docs/research/WP-0047/stage1a_scorer.py:eval_bridge_delta_v2. Every declared delta MUST carry "
        "early and late endpoint predicates (unbound predicate fails closed U); observed endpoints are evaluated even when "
        "the opposite endpoint is unobserved (missing+mismatch -> M); fixes WP-0046 XB1 from false P to required M (4/4)."
    )
    g12["expected"]["bridge_delta_Delta_e1_e2"]["permitted_deltas"]["SETUPTOOLS_USE_DISTUTILS"] = {
        "stage1": {"state": "present", "value": "stdlib"},
        "stage2": "Reviewed Stage-2 decision record: either present('stdlib') or absent (matching WP-0043 stock 31-key profile)",
        "predicate": "Explicit endpoint-predicated delta distinguishing Stage-1a 32-key env from historical 31-key stock env",
    }
    g12["expected"]["bridge_delta_Delta_e1_e2"]["os_passthrough_7_bridge_projection_RF4"] = (
        "All 7 OS pass-through keys + expanded PATH are included as non-delta projected keys (any host/session drift yields M)."
    )

    # R-F8: Update plan.diagnostics with canonical Stage-1a order-integrity schema and Stage-2 deferred P3/L3
    pd = by_orig["plan.diagnostics"]
    pd["expected"]["rf8_stage1a_canonical_order_integrity"] = {
        "valid_dag": {"order_integrity": None, "first_conflict": "strict_minimal(X)", "first_finding": "strict_minimal(X U U)"},
        "invalid_order": {
            "order_integrity": "malformed | reflexive | cyclic (deterministic priority)",
            "conflicts_addition": {"key": "order.integrity", "class": "M_integrity"},
            "first_conflict": None,
            "first_finding": None,
        },
        "stage2_deferred_conventions": {
            "P3_X_oob": "Stage-2 deferred (0 score vectors in Stage 1a); recommended amended mode (unconditional X_oob) + paper-r1-strict mode both tested offline.",
            "L3_empty_view": "Stage-2 deferred (0 CUDA tensors in Stage 1a); recommended amended mode (0 <= b*o <= B_storage) + paper-r1-strict outside_domain both tested offline.",
        },
    }

    # R-F7 wording clarification note on native.1445..1449 archive reference
    for pos in range(1445, 1450):
        for ph in ("C0_raw", "C1_post_rep", "C2_post_page"):
            by_orig[f"native.{pos}.{ph}"]["expected"]["historical_reference_distinct_from_pass_rule"]["rf7_index_convention_note"] = (
                "WP-0043/archive.py index g=618..622 is the 0-based last consumed token index; history length is n=g+1=619..623, "
                "giving 585..589 starts (2,935 total) and H[n]==emission 5/5."
            )

    # Add 1 NEW WP-0047 Stage-1a extended obligation: cpu.env.SETUPTOOLS_USE_DISTUTILS
    extended.append(
        {
            "index": len(extended),
            "key": "cpu.env.SETUPTOOLS_USE_DISTUTILS",
            "paper_clauses": ["T2a", "T4", "T8", "T8a"],
            "earliest_stage": None,
            "direct_stock_stage": "1a",
            "subject": "Narrow prospective WP-0047 Stage-1a startup guard suppressing Q0 distutils-precedence.pth third-party _distutils_hack import (32 child / 33 launch keys)",
            "cut": "stage1a.cut1a_startup",
            "type": "tagged_env_presence_string",
            "expected": {
                "e_launch": {"state": "present", "value": "stdlib"},
                "e_child": {"state": "present", "value": "stdlib"},
                "old_stock_31_key_value": {"state": "absent"},
                "applies_to_standard_and_c01_isolated": True,
                "reason": "Q0 @venv/Lib/site-packages/distutils-precedence.pth (151 B, sha256 2638ce9e...) defaults to 'local' and imports _distutils_hack unless SETUPTOOLS_USE_DISTUTILS!='local'.",
            },
            "comparator": "tagged_presence_and_exact_string",
            "evidence_source": "Supervisor lpEnvironment + child Win32/os.environ + sys.modules/sys.meta_path audit",
            "evidence_locator": "prospective:@arm/members/cut1a-startup.json#/environment",
            "historical_reference": "docs/coordination/WP-0047/assignment.md; docs/coordination/WP-0047/roots-commitments.json#/static_q0_intake/distutils-precedence.pth",
            "binding_status": "bound_static_rule",
            "observation_status": "unobserved_prospective_stage1a",
            "status": "bound_wp0047_stage1a_pending_execution",
            "missing_precondition": ["Rev_1a independent review and coordinator internal Stage-1a admission"],
            "alternatives_or_notes": "Explicitly declared Stage-1a distinction from historical 31-key WP-0043 stock profile; carried as declared endpoint-predicated delta in Stage-1->2 bridge.",
        }
    )

    all_items = entries + extended
    assert len(entries) == 118
    assert len(extended) == 53
    assert len(all_items) == 171
    assert len({e["key"] for e in all_items}) == 171

    # R-F5 clean scoped plan summary separating strict `unbound_*` from `deferred_stage3`!
    scoped_summary: dict[str, Any] = {}
    for idx, st in enumerate(STAGE_ORDER):
        in_stages = set(STAGE_ORDER[: idx + 1])
        pi_s = [e for e in all_items if e["direct_stock_stage"] in in_stages]
        outside_s = [e for e in all_items if e["direct_stock_stage"] not in in_stages]
        bound_static = [e["key"] for e in pi_s if e["binding_status"] == "bound_static_rule"]
        bound_rel = [e["key"] for e in pi_s if e["binding_status"] == "bound_relational_with_bridge_projection"]
        hard_unbound = sorted(e["key"] for e in pi_s if e["binding_status"].startswith("unbound_"))
        deferred_s3 = sorted(e["key"] for e in pi_s if e["binding_status"] == "deferred_stage3")
        pending_non_bound = sorted(
            e["key"]
            for e in pi_s
            if e["binding_status"] not in ("bound_static_rule", "bound_relational_with_bridge_projection")
        )
        outside_non_bound = sorted(
            e["key"]
            for e in outside_s
            if e["binding_status"] not in ("bound_static_rule", "bound_relational_with_bridge_projection")
        )
        scoped_summary[f"Pi_{st}"] = {
            "included_stages": sorted(in_stages, key=STAGE_ORDER.index),
            "total_obligations": len(pi_s),
            "original_118_count": sum(1 for e in entries if e["direct_stock_stage"] in in_stages),
            "extended_53_count": sum(1 for e in extended if e["direct_stock_stage"] in in_stages),
            "bound_static_rule_count": len(bound_static),
            "bound_relational_with_bridge_projection_count": len(bound_rel),
            "hard_unbound_strict_prefix_count": len(hard_unbound),
            "hard_unbound_strict_prefix": hard_unbound,
            "deferred_stage3_in_scope_count": len(deferred_s3),
            "deferred_stage3_in_scope": deferred_s3,
            "all_pending_or_unbound_or_deferred_in_scope_count": len(pending_non_bound),
            "all_pending_or_unbound_or_deferred_in_scope": pending_non_bound,
            "outside_scope_non_bound_count": len(outside_non_bound),
        }

    return {
        "schema": "wp0047-stage1a-register/1",
        "proposal_id": "wp0047-stage1a-direct-stock-candidate-01",
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "wp0047_parent": WP47_PARENT,
        "wp0046_baseline_inherited": {
            "register": "docs/research/WP-0046/register-r2.json",
            "original_118": 118,
            "wp0046_extended": 52,
            "wp0046_pi1a_total": 105,
            "wp0046_pi1a_hard_unbound": 4,
            "wp0046_pi1a_pending": 5,
            "wp0047_added_narrow_guard": 1,
            "wp0047_pi1a_total": 106,
            "wp0047_pi1a_hard_unbound": 0,
        },
        "original_118_count": len(entries),
        "extended_obligations_count": len(extended),
        "total_obligations_count": len(all_items),
        "stage_counts_total_171": {
            st: sum(1 for e in all_items if e["direct_stock_stage"] == st) for st in STAGE_ORDER
        },
        "binding_status_counts_total_171": {
            bs: sum(1 for e in all_items if e["binding_status"] == bs)
            for bs in sorted({e["binding_status"] for e in all_items})
        },
        "observation_status_counts_total_171": {
            os_: sum(1 for e in all_items if e["observation_status"] == os_)
            for os_ in sorted({e["observation_status"] for e in all_items})
        },
        "scoped_plan_summary": scoped_summary,
        "rf_findings_disposition": {
            "R-F1": "resolved_offline_in_stage1a_scorer_eval_bridge_delta_v2",
            "R-F2": "resolved_in_stage1a_scorer_M_chk_I_intersect_E",
            "R-F3": "resolved_deterministic_expand_stage1a_path_SystemRoot",
            "R-F4": "resolved_reclassified_bound_relational_with_bridge_projection",
            "R-F5": "resolved_separate_hard_unbound_strict_prefix_vs_deferred_stage3",
            "R-F6": "resolved_keyed_per_origin_atoms_zero_aggregate_booleans",
            "R-F7": "resolved_wording_clarification_g_618_622_vs_n_619_623",
            "R-F8": "stage1a_canonical_order_integrity_frozen_P3_L3_deferred_stage2",
            "R-F9": "stage1a_hypotheses_bound_for_live_test_stage1b_2_3_held",
        },
        "entries": entries,
        "extended_obligations": extended,
    }


# =============================================================================
# 2. Frozen Pre-Run Expected Live Schema (complete field/verdict records)
# =============================================================================

def build_expected_live_schema() -> dict[str, Any]:
    reg46 = _load_repo_json("docs/research/WP-0046/register-r2.json")
    rc = _load_repo_json("docs/coordination/WP-0047/roots-commitments.json")
    rc_sha = _sha256_file(REPO_ROOT / "docs/coordination/WP-0047/roots-commitments.json")
    inputs43 = _load_repo_json("docs/coordination/WP-0043/native-inputs.json")
    wheels05 = _load_repo_json("docs/reviews/WP-0005/eld-q0-reviewer/runtime-005/checks/02-verify-wheelhouse.json")
    venv33 = _load_repo_json("docs/reviews/WP-0005/eld-q0-reviewer/runtime-005/checks/03-pip-check-and-venv-inventory.json")
    source41 = _load_repo_json("docs/research/WP-0041/source.json")
    device43 = _load_repo_json("docs/coordination/WP-0043/device-release.json")

    by_ext46 = {e["key"]: e for e in reg46["extended_obligations"]}
    closed_33 = {
        _normalize_pep503(d["name"]): d["version"] for d in venv33["installed_distributions"]
    }
    assert len(closed_33) == 33

    runtime_5 = {
        **source41["versions"]["runtime_source_sha256"],
        "torch/lib/cudart64_13.dll": "58c509047f9dd1879cf82c6d5375a95c02c7bd295ae6c8362c745c936e2afc31",
        "torch/cuda/streams.py": "44762c1ec5b741b6430812e37fcc7364c6a5556834caa6ba2f15b1154fad699d",
    }

    model_18 = {
        fname: {"sha256": rec["sha256"], "bytes": rec["bytes"]}
        for fname, rec in sorted(inputs43["model_objects_read_via_sha256"].items())
    }
    assert len(model_18) == 18

    wheels_32 = {
        w["wheel"]: {"sha256": w["sha256"], "size": w["size"]}
        for w in sorted(wheels05["wheels"], key=lambda x: x["wheel"])
    }
    assert len(wheels_32) == 32

    closure_6 = {
        mfile: {
            "repo_path": f"docs/research/WP-0043/{mfile}",
            "sha256": device43["worktree_executables"][mfile]["git_source_sha256"],
        }
        for mfile in ("timing.py", "bindings.py", "capture.py", "transfer.py", "native_observer.py", "limits.py")
    }
    dev_2 = {
        fam: {"path": rec["path"], "sha256": rec["verified_pdf_sha256"], "git_blob": rec["git_blob"]}
        for fam, rec in sorted(inputs43["development_inputs"].items())
    }

    return {
        "schema": "wp0047-stage1a-expected-live-schema/1",
        "frozen_before_live_execution": True,
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "scope": "Stage 1a pure-stdlib CPU rehearsal ONLY (CUDA-ABSENT, TORCH-ABSENT, THIRD-PARTY-STARTUP-ABSENT)",
        "coordinator_roots_commitments": {
            "file": "docs/coordination/WP-0047/roots-commitments.json",
            "file_sha256": rc_sha,
            "roles": rc["roles"],
        },
        "scheduled_units": ["u01", "u02", "c01", "c02", "c03"],
        "expected_unit_verdicts": {
            "u01": "P",
            "u02": "P",
            "c01": "M",
            "c02": "U",
            "c03": "M",
        },
        "expected_members_per_unit": EXPECTED_MEMBERS_3,
        "expected_worker_orig_argv": [
            "@base/python.exe",
            "-s",
            "-P",
            "-B",
            "-u",
            "@source/stage1a_worker.py",
        ],
        "expected_sys_path_6": EXPECTED_SYS_PATH_6,
        "expected_meta_path_3": EXPECTED_META_PATH_3,
        "derived_sys_flags_18": DERIVED_SYS_FLAGS_18,
        "allowlist_child_32": ALLOWLIST_CHILD_32,
        "allowlist_launch_33": ALLOWLIST_LAUNCH_33,
        "forbidden_absent_env_sentinels_13": FORBIDDEN_ABSENT_ENV_SENTINELS_13,
        "projected_numerical_counts": {
            "scheduled_cold_units": 5,
            "decisive_units": 2,
            "control_units": 3,
            "retries_allowed": 0,
            "distinct_supervisors": 5,
            "distinct_workers": 5,
            "distinct_protected_ntfs_objects_across_5_units": 14,
            "members_per_unit_u01_u02_c01_c02": 3,
            "members_sealed_c03": 2,
            "members_omitted_c03": 1,
            "e_launch_keys": 33,
            "e_child_keys": 32,
            "old_stock_e_launch_keys": 32,
            "old_stock_e_child_keys": 31,
            "typed_sys_flags": 18,
            "ordered_sys_path_entries": 6,
            "stdlib_meta_path_finders": 3,
            "closed_venv_distributions": 33,
            "forbidden_absent_specs": 3,
            "pinned_runtime_files": 5,
            "pinned_model_files": 18,
            "pinned_wheels": 32,
            "pinned_wp0043_local_closure_files": 6,
            "pinned_dev_pdfs": 2,
            "venv_pth_files": 1,
            "base_pth_files": 0,
            "pi_1a_inherited_obligations": 105,
            "pi_1a_added_guard_obligations": 1,
            "pi_1a_total_obligations": 106,
            "pi_1a_hard_unbound_remaining": 0,
            "deferred_out_of_stage1a_obligations": 65,
        },
        "predeclared_legitimate_deviations_from_wp0043_stock_31": [
            {
                "id": "DEV-01",
                "field": "SETUPTOOLS_USE_DISTUTILS",
                "old_stock_31": {"state": "absent"},
                "wp0047_stage1a_32": {"state": "present", "value": "stdlib"},
                "justification": "Original 31-key profile is incompatible with Stage 1a pure-stdlib gate because Q0 distutils-precedence.pth (151 B, sha256 2638ce9e...) defaults to 'local' and imports third-party _distutils_hack at startup. Setting 'stdlib' suppresses _distutils_hack on both standard (-s -P -B -u) and c01 (-I -B -u) while keeping all executables/config unmodified.",
            },
            {
                "id": "DEV-02",
                "field": "CUDA_VISIBLE_DEVICES",
                "old_stock_31": {"state": "present", "value": "<leased_GPU_UUID>"},
                "wp0047_stage1a_32": {"state": "present", "value": ""},
                "justification": "Stage 1a is strictly CPU-only / CUDA-ABSENT / TORCH-ABSENT.",
            },
            {
                "id": "DEV-03",
                "field": "PATH",
                "old_stock_31": "@venv/Scripts;@system_root\\System32;@system_root",
                "wp0047_stage1a_32": "expand_stage1a_path(SystemRoot) = @system_root\\System32;@system_root",
                "justification": "Omits @venv/Scripts in Stage 1a (R-F3 concrete expansion rule; verified against torch DLL search only in Stage 1b).",
            },
            {
                "id": "DEV-04",
                "field": "direct_launch_and_flags",
                "old_stock_31": "@venv/Scripts/python.exe -B -u worker43.py",
                "wp0047_stage1a_32": "@base/python.exe -s -P -B -u @source/stage1a_worker.py with e_launch.__PYVENV_LAUNCHER__=@venv/Scripts/python.exe",
                "justification": "Eliminates venv redirector hop (WP-0043 historical M / WP-0044 U), enforces -s -P isolation, uses self-contained pure-stdlib worker.",
            },
            {
                "id": "DEV-05",
                "field": "custody_handoff_mechanism",
                "old_stock_31": "close-then-path-hash (WP-0043) / DuplicateHandle+SHARE_RW (WP-0045)",
                "wp0047_stage1a_32": "ReOpenFile two-step read-only exclusive FILE_OBJECT + DuplicateHandle(GENERIC_READ) + scorer FILE_SHARE_READ-only fresh open",
                "justification": "Destroys writer FILE_OBJECT WriteAccess flag in NT kernel so scorer FILE_SHARE_READ-only open succeeds while rejecting leaked writer handles and blocking concurrent write/delete opens.",
            },
        ],
        "expected_per_unit_records": {
            "u01": {
                "control_kind": "standard_direct_stock",
                "verdict": "P",
                "order_integrity": None,
                "conflict_classes": [],
                "conflict_keys": [],
                "missing_keys": [],
                "first_conflict": [],
                "first_finding": [],
                "expected_orig_argv": ["@base/python.exe", "-s", "-P", "-B", "-u", "@source/stage1a_worker.py"],
                "expected_sys_flags_18": DERIVED_SYS_FLAGS_18,
                "expected_sealed_members": EXPECTED_MEMBERS_3,
                "expected_read_members": EXPECTED_MEMBERS_3,
                "expected_member_scope_M_chk": EXPECTED_MEMBERS_3,
                "expected_e_launch_count": 33,
                "expected_e_child_count": 32,
                "expected_distributions_count": 33,
                "expected_torch_imported": False,
                "expected_distutils_hack_imported": False,
            },
            "u02": {
                "control_kind": "standard_direct_stock",
                "verdict": "P",
                "order_integrity": None,
                "conflict_classes": [],
                "conflict_keys": [],
                "missing_keys": [],
                "first_conflict": [],
                "first_finding": [],
                "expected_orig_argv": ["@base/python.exe", "-s", "-P", "-B", "-u", "@source/stage1a_worker.py"],
                "expected_sys_flags_18": DERIVED_SYS_FLAGS_18,
                "expected_sealed_members": EXPECTED_MEMBERS_3,
                "expected_read_members": EXPECTED_MEMBERS_3,
                "expected_member_scope_M_chk": EXPECTED_MEMBERS_3,
                "expected_e_launch_count": 33,
                "expected_e_child_count": 32,
                "expected_distributions_count": 33,
                "expected_torch_imported": False,
                "expected_distutils_hack_imported": False,
                "must_be_distinct_from_u01": ["supervisor_instance", "worker_instance", "all_3_ntfs_member_objects"],
            },
            "c01": {
                "control_kind": "deliberate_launch_intervention",
                "verdict": "M",
                "order_integrity": None,
                "conflict_classes": ["M_field"],
                "conflict_keys": [
                    "command.orig_argv",
                    "flags.hash_randomization",
                    "flags.ignore_environment",
                    "flags.isolated",
                    "flags.utf8_mode",
                ],
                "missing_keys": [],
                "first_conflict": ["command.orig_argv"],
                "first_finding": ["command.orig_argv"],
                "expected_orig_argv": ["@base/python.exe", "-I", "-B", "-u", "@source/stage1a_worker.py"],
                "expected_observed_sys_flags_18": C01_EXPECTED_SYS_FLAGS_18,
                "expected_sealed_members": EXPECTED_MEMBERS_3,
                "expected_read_members": EXPECTED_MEMBERS_3,
                "expected_member_scope_M_chk": EXPECTED_MEMBERS_3,
                "expected_e_launch_count": 33,
                "expected_e_child_count": 32,
                "expected_distributions_count": 33,
                "expected_torch_imported": False,
                "expected_distutils_hack_imported": False,
                "note_c01_venv_and_guard": "Inert non-Q0 probe verified CPython 3.12.10 on Windows still honors __PYVENV_LAUNCHER__ under -I, so distutils-precedence.pth is still reached and still suppressed by SETUPTOOLS_USE_DISTUTILS=stdlib; encodings.cp1252 loads under utf8_mode=0 (allowed @base/Lib root).",
            },
            "c02": {
                "control_kind": "dropped_flag_observation",
                "verdict": "U",
                "order_integrity": None,
                "conflict_classes": [],
                "conflict_keys": [],
                "missing_keys": C02_EXPECTED_MISSING_FLAGS_18,
                "first_conflict": [],
                "first_finding": C02_EXPECTED_FIRST_FINDING_15,
                "expected_orig_argv": ["@base/python.exe", "-s", "-P", "-B", "-u", "@source/stage1a_worker.py"],
                "expected_observed_sys_flags": {"state": "unobserved"},
                "expected_sealed_members": EXPECTED_MEMBERS_3,
                "expected_read_members": EXPECTED_MEMBERS_3,
                "expected_member_scope_M_chk": EXPECTED_MEMBERS_3,
                "expected_e_launch_count": 33,
                "expected_e_child_count": 32,
                "expected_distributions_count": 33,
                "expected_torch_imported": False,
                "expected_distutils_hack_imported": False,
                "note_distinction": "Pure U dropped observation (zero conflicts) cleanly distinguished from c01 deliberate launch intervention (M).",
            },
            "c03": {
                "control_kind": "joint_member_omission",
                "verdict": "M",
                "order_integrity": None,
                "conflict_classes": ["M_field"],
                "conflict_keys": ["inventory.omit:rehearsal-payload.bin"],
                "missing_keys": [],
                "first_conflict": ["inventory.omit:rehearsal-payload.bin"],
                "first_finding": ["inventory.omit:rehearsal-payload.bin"],
                "expected_orig_argv": ["@base/python.exe", "-s", "-P", "-B", "-u", "@source/stage1a_worker.py"],
                "expected_sys_flags_18": DERIVED_SYS_FLAGS_18,
                "expected_sealed_members": ["cut1a-metadata.json", "cut1a-startup.json"],
                "expected_read_members": ["cut1a-metadata.json", "cut1a-startup.json"],
                "expected_member_scope_M_chk": ["cut1a-metadata.json", "cut1a-startup.json"],
                "expected_e_launch_count": 33,
                "expected_e_child_count": 32,
                "expected_distributions_count": 33,
                "expected_torch_imported": False,
                "expected_distutils_hack_imported": False,
                "note_rf2": "R-F2 scopes custody to I_r intersect E_r so omitting rehearsal-payload.bin produces clean M conflict inventory.omit:rehearsal-payload.bin with zero spurious missing_keys.",
            },
        },
        "static_pins": {
            "pinned_model_revision": inputs43["pinned_model_revision"],
            "base_python_sha256": by_ext46["static.python.base_exe"]["expected"]["sha256"],
            "venv_launcher_sha256": by_ext46["static.python.venv_launcher"]["expected"]["sha256"],
            "pyvenv_cfg": rc["static_q0_intake"]["pyvenv.cfg"],
            "venv_pth_inventory": {
                "Lib/site-packages/distutils-precedence.pth": rc["static_q0_intake"]["distutils-precedence.pth"]
            },
            "base_site_packages_dists": {
                "pip": {"name": "pip", "version": "25.0.1", "dir": "pip-25.0.1.dist-info"}
            },
            "runtime_5_sha256": runtime_5,
            "closed_33_distributions_pep503": closed_33,
            "model_18_files": model_18,
            "wheelhouse_32_wheels": wheels_32,
            "wp0043_local_closure_6": closure_6,
            "dev_inputs_2": dev_2,
        },
        "deferred_outside_stage1a_summary": [
            "stage1b:cpu.stage1b.entry_source_pin",
            "stage1b:cpu.stage1b.torch_import_and_dlls",
            "stage2:exec.*_and_native.*_and_P3_L3_conventions (61 obligations)",
            "stage3:private.plan_and_private.parity (2 obligations)",
        ],
    }


# =============================================================================
# 3. Label-Free Offline Control Cases & Separately Frozen Expectations (35 cases)
# =============================================================================

def _ret(
    *,
    case_id: str,
    subject: str,
    stage: str,
    clause: str,
    cut: str,
    verdict: str,
    order_integrity: str | None = None,
    conflict_classes: list[str] | None = None,
    conflict_keys: list[str] | None = None,
    missing_keys: list[str] | None = None,
    conflicts: list[dict[str, Any]] | None = None,
    missing: list[dict[str, Any]] | None = None,
    first_conflict: list[str] | None = None,
    first_finding: list[str] | None = None,
    deferred: list[str] | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    c_list = sorted(conflicts or [], key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", ""))))
    m_list = sorted(missing or [], key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", ""))))
    return {
        "case_id": case_id,
        "subject": subject,
        "stage": stage,
        "clause": clause,
        "cut": cut,
        "verdict": verdict,
        "order_integrity": order_integrity,
        "conflict_classes": sorted(conflict_classes or []),
        "conflict_keys": sorted(conflict_keys or []),
        "missing_keys": sorted(missing_keys or []),
        "conflicts": c_list,
        "missing": m_list,
        "first_conflict": first_conflict if first_conflict is not None or order_integrity is not None else [],
        "first_finding": first_finding if first_finding is not None or order_integrity is not None else [],
        "deferred": sorted(deferred or []),
        "details": details or {},
    }


def build_offline_suite() -> tuple[dict[str, Any], dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    expected: dict[str, Any] = {}

    def add(case_obj: dict[str, Any], exp_obj: dict[str, Any]) -> None:
        cid = case_obj["case_id"]
        assert cid not in expected, f"Duplicate case_id {cid}"
        cases.append(case_obj)
        expected[cid] = exp_obj

    br_subj = "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge"
    br_clause = "T8a Eq. (12) R-F1 endpoint-predicated bridge"
    br_cut = "stage2.pre_admission_bridge"

    # --- 1..13: XB1 / R-F1 Endpoint-Predicated Bridge Suite ---
    add(
        {
            "case_id": "XB1_orig_wrong_early",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"route": {"state": "present", "value": "direct-stock"}, "CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-X"}}},
                "stage2": {"projection": {"route": {"state": "present", "value": "direct-stock"}, "CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-Y"}}},
            },
        },
        _ret(
            case_id="XB1_orig_wrong_early",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "early", "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch", "observed": {"state": "present", "value": "GPU-X"}}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["early"]}}},
        ),
    )

    add(
        {
            "case_id": "XB4_legit_cuda_change",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"route": {"state": "present", "value": "direct-stock"}, "CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
                "stage2": {"projection": {"route": {"state": "present", "value": "direct-stock"}, "CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-Y"}}},
            },
        },
        _ret(
            case_id="XB4_legit_cuda_change",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="P",
            details={"joined": True, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": []}}},
        ),
    )

    add(
        {
            "case_id": "XB_wrong_early_absent",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "absent"}}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-Y"}}},
            },
        },
        _ret(
            case_id="XB_wrong_early_absent",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "early", "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch", "observed": {"state": "absent"}}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["early"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_wrong_late_empty",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
            },
        },
        _ret(
            case_id="XB_wrong_late_empty",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "late", "reason": "declared_delta_late_endpoint_violation:endpoint_prefix_or_empty_violation", "observed": {"state": "present", "value": ""}}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["late"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_wrong_late_absent",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "absent"}}},
            },
        },
        _ret(
            case_id="XB_wrong_late_absent",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "late", "reason": "declared_delta_late_endpoint_violation:endpoint_prefix_or_empty_violation", "observed": {"state": "absent"}}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["late"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_wrong_both",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-X"}}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
            },
        },
        _ret(
            case_id="XB_wrong_both",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[
                {"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "early", "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch", "observed": {"state": "present", "value": "GPU-X"}},
                {"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "late", "reason": "declared_delta_late_endpoint_violation:endpoint_prefix_or_empty_violation", "observed": {"state": "present", "value": ""}},
            ],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["early", "late"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_missing_plus_mismatch_late_unobs",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-X"}}},
                "stage2": {"projection": {}},
            },
        },
        _ret(
            case_id="XB_missing_plus_mismatch_late_unobs",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            missing_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "early", "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch", "observed": {"state": "present", "value": "GPU-X"}}],
            missing=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "endpoint": "late", "reason": "late_endpoint_unobserved"}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": False, "endpoint_violations": ["early"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_missing_plus_mismatch_early_unobs",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
            },
        },
        _ret(
            case_id="XB_missing_plus_mismatch_early_unobs",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            missing_keys=["bridge.CUDA_VISIBLE_DEVICES"],
            conflicts=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "class": "M_field", "endpoint": "late", "reason": "declared_delta_late_endpoint_violation:endpoint_prefix_or_empty_violation", "observed": {"state": "present", "value": ""}}],
            missing=[{"key": "bridge.CUDA_VISIBLE_DEVICES", "endpoint": "early", "reason": "early_endpoint_unobserved"}],
            first_conflict=["bridge.CUDA_VISIBLE_DEVICES"],
            first_finding=["bridge.CUDA_VISIBLE_DEVICES"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": False, "late_observed": True, "endpoint_violations": ["late"]}}},
        ),
    )

    add(
        {
            "case_id": "XB_unbound_delta_predicate",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["UNBOUND_CUSTOM_DELTA"],
                "preflight": {"verdict": "P", "projection": {"UNBOUND_CUSTOM_DELTA": {"state": "present", "value": "a"}}},
                "stage2": {"projection": {"UNBOUND_CUSTOM_DELTA": {"state": "present", "value": "b"}}},
            },
        },
        _ret(
            case_id="XB_unbound_delta_predicate",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="U",
            missing_keys=["bridge.UNBOUND_CUSTOM_DELTA.predicate"],
            missing=[{"key": "bridge.UNBOUND_CUSTOM_DELTA.predicate", "reason": "declared_delta_predicate_unbound"}],
            first_finding=["bridge.UNBOUND_CUSTOM_DELTA.predicate"],
            details={"joined": False, "declared_deltas": ["UNBOUND_CUSTOM_DELTA"], "endpoint_report": {"UNBOUND_CUSTOM_DELTA": {"predicate_bound": False}}},
        ),
    )

    add(
        {
            "case_id": "XB_setuptools_guard_legit",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"],
                "preflight": {"verdict": "P", "projection": {"SETUPTOOLS_USE_DISTUTILS": {"state": "present", "value": "stdlib"}}},
                "stage2": {"projection": {"SETUPTOOLS_USE_DISTUTILS": {"state": "absent"}}},
            },
        },
        _ret(
            case_id="XB_setuptools_guard_legit",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="P",
            details={"joined": True, "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"], "endpoint_report": {"SETUPTOOLS_USE_DISTUTILS": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": []}}},
        ),
    )

    add(
        {
            "case_id": "XB_setuptools_guard_wrong_early",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"],
                "preflight": {"verdict": "P", "projection": {"SETUPTOOLS_USE_DISTUTILS": {"state": "absent"}}},
                "stage2": {"projection": {"SETUPTOOLS_USE_DISTUTILS": {"state": "absent"}}},
            },
        },
        _ret(
            case_id="XB_setuptools_guard_wrong_early",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.SETUPTOOLS_USE_DISTUTILS"],
            conflicts=[{"key": "bridge.SETUPTOOLS_USE_DISTUTILS", "class": "M_field", "endpoint": "early", "reason": "declared_delta_early_endpoint_violation:endpoint_exact_mismatch", "observed": {"state": "absent"}}],
            first_conflict=["bridge.SETUPTOOLS_USE_DISTUTILS"],
            first_finding=["bridge.SETUPTOOLS_USE_DISTUTILS"],
            details={"joined": False, "declared_deltas": ["SETUPTOOLS_USE_DISTUTILS"], "endpoint_report": {"SETUPTOOLS_USE_DISTUTILS": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": ["early"]}}},
        ),
    )

    add(
        {
            "case_id": "XB2_undeclared_diff_os_drift",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}, "os_passthrough.NUMBER_OF_PROCESSORS": {"state": "present", "value": "12"}}},
                "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-Y"}, "os_passthrough.NUMBER_OF_PROCESSORS": {"state": "present", "value": "16"}}},
            },
        },
        _ret(
            case_id="XB2_undeclared_diff_os_drift",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["bridge.os_passthrough.NUMBER_OF_PROCESSORS"],
            conflicts=[{"key": "bridge.os_passthrough.NUMBER_OF_PROCESSORS", "class": "M_field", "reason": "undeclared_stage1_to_stage2_delta", "stage1": {"state": "present", "value": "12"}, "stage2": {"state": "present", "value": "16"}}],
            first_conflict=["bridge.os_passthrough.NUMBER_OF_PROCESSORS"],
            first_finding=["bridge.os_passthrough.NUMBER_OF_PROCESSORS"],
            details={"joined": False, "declared_deltas": ["CUDA_VISIBLE_DEVICES"], "endpoint_report": {"CUDA_VISIBLE_DEVICES": {"predicate_bound": True, "early_observed": True, "late_observed": True, "endpoint_violations": []}}},
        ),
    )

    add(
        {
            "case_id": "XB3_missing_non_delta",
            "kind": "bridge_delta",
            "input": {
                "Plan_2": True,
                "Rev_2": True,
                "declared_deltas": [],
                "preflight": {"verdict": "P", "projection": {"route": {"state": "present", "value": "direct-stock"}, "debugger_attachment": {"state": "present", "value": "DEBUG_ONLY_THIS_PROCESS"}}},
                "stage2": {"projection": {"route": {"state": "present", "value": "direct-stock"}}},
            },
        },
        _ret(
            case_id="XB3_missing_non_delta",
            subject=br_subj,
            stage="2",
            clause=br_clause,
            cut=br_cut,
            verdict="U",
            missing_keys=["bridge.debugger_attachment"],
            missing=[{"key": "bridge.debugger_attachment", "endpoint": "late", "reason": "late_endpoint_unobserved"}],
            first_finding=["bridge.debugger_attachment"],
            details={"joined": False, "declared_deltas": [], "endpoint_report": {}},
        ),
    )

    # --- 14..17: R-F2 Inventory Scope & Custody ---
    def _ok_member(oid: list[int]) -> dict[str, Any]:
        return {
            "writer_ok": True,
            "bound_write": True,
            "seal_ok": True,
            "handle_covers_interval": True,
            "share_excludes_write_delete": True,
            "scorer_share_read_only": True,
            "object_id_match": True,
            "digest_match": True,
            "physical_object_id": oid,
        }

    add(
        {
            "case_id": "RF2_c03_joint_omission",
            "kind": "inventory",
            "input": {
                "qr_authenticated": True,
                "inventory_custody": True,
                "expected_keys": EXPECTED_MEMBERS_3,
                "sealed_keys": ["cut1a-metadata.json", "cut1a-startup.json"],
                "read_keys": ["cut1a-metadata.json", "cut1a-startup.json"],
                "members": {
                    "cut1a-metadata.json": _ok_member([1, 101]),
                    "cut1a-startup.json": _ok_member([1, 102]),
                },
            },
        },
        _ret(
            case_id="RF2_c03_joint_omission",
            subject="arm member inventory",
            stage="1a",
            clause="T3/T3a R-F2",
            cut="stage1a.seal_through_scorer_read",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["inventory.omit:rehearsal-payload.bin"],
            conflicts=[{"key": "inventory.omit:rehearsal-payload.bin", "class": "M_field", "reason": "expected_member_omitted_from_sealed"}],
            first_conflict=["inventory.omit:rehearsal-payload.bin"],
            first_finding=["inventory.omit:rehearsal-payload.bin"],
            details={"member_scope_M_chk": ["cut1a-metadata.json", "cut1a-startup.json"], "expected_count": 3},
        ),
    )

    bad_m = _ok_member([1, 201])
    bad_m["writer_ok"] = False
    add(
        {
            "case_id": "RF2_XC2_missing_schema_bad_member",
            "kind": "inventory",
            "input": {
                "qr_authenticated": True,
                "inventory_custody": True,
                "expected_keys": None,
                "sealed_keys": ["a"],
                "read_keys": ["a"],
                "members": {"a": bad_m},
            },
        },
        _ret(
            case_id="RF2_XC2_missing_schema_bad_member",
            subject="arm member inventory",
            stage="1a",
            clause="T3/T3a R-F2",
            cut="stage1a.seal_through_scorer_read",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["member.a.writer_ok"],
            missing_keys=["inventory.expected_keys"],
            conflicts=[{"key": "member.a.writer_ok", "class": "M_field", "reason": "custody_failed:writer_ok"}],
            missing=[{"key": "inventory.expected_keys", "reason": "expected_schema_unobserved"}],
            first_conflict=["member.a.writer_ok"],
            first_finding=["inventory.expected_keys", "member.a.writer_ok"],
            details={"member_scope_M_chk": ["a"], "expected_count": None},
        ),
    )

    add(
        {
            "case_id": "RF2_XC4_ordered_reversed",
            "kind": "inventory",
            "input": {
                "qr_authenticated": True,
                "inventory_custody": True,
                "ordered": True,
                "expected_keys": ["a", "b"],
                "sealed_keys": ["a", "b"],
                "read_keys": ["b", "a"],
                "members": {"a": _ok_member([1, 301]), "b": _ok_member([1, 302])},
            },
        },
        _ret(
            case_id="RF2_XC4_ordered_reversed",
            subject="arm member inventory",
            stage="1a",
            clause="T3/T3a R-F2",
            cut="stage1a.seal_through_scorer_read",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["inventory.read_order"],
            conflicts=[{"key": "inventory.read_order", "class": "M_field", "reason": "ordered_read_sequence_differs_from_sealed"}],
            first_conflict=["inventory.read_order"],
            first_finding=["inventory.read_order"],
            details={"member_scope_M_chk": ["a", "b"], "expected_count": 2},
        ),
    )

    add(
        {
            "case_id": "RF2_I5_shared_physical_object",
            "kind": "inventory",
            "input": {
                "qr_authenticated": True,
                "inventory_custody": True,
                "expected_keys": ["a", "b"],
                "sealed_keys": ["a", "b"],
                "read_keys": ["a", "b"],
                "members": {"a": _ok_member([1, 401]), "b": _ok_member([1, 401])},
            },
        },
        _ret(
            case_id="RF2_I5_shared_physical_object",
            subject="arm member inventory",
            stage="1a",
            clause="T3/T3a R-F2",
            cut="stage1a.seal_through_scorer_read",
            verdict="M",
            conflict_classes=["M_integrity"],
            conflict_keys=["member.b.physical_uniqueness"],
            conflicts=[{"key": "member.b.physical_uniqueness", "class": "M_integrity", "reason": "shared_physical_object_with:a"}],
            first_conflict=["member.b.physical_uniqueness"],
            first_finding=["member.b.physical_uniqueness"],
            details={"member_scope_M_chk": ["a", "b"], "expected_count": 2},
        ),
    )

    # --- 18..23: Startup 32/33 + R-F3 PATH + 18 Flags + c01/c02/XC1 ---
    base_exp_env_launch = {
        "__PYVENV_LAUNCHER__": {"state": "present", "value": "@venv/Scripts/python.exe"},
        "SETUPTOOLS_USE_DISTUTILS": {"state": "present", "value": "stdlib"},
        "PYTHONHASHSEED": {"state": "present", "value": "0"},
        "PYTHONUTF8": {"state": "present", "value": "1"},
        "CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""},
    }
    base_exp_env_child = {
        "__PYVENV_LAUNCHER__": {"state": "absent"},
        "SETUPTOOLS_USE_DISTUTILS": {"state": "present", "value": "stdlib"},
        "PYTHONHASHSEED": {"state": "present", "value": "0"},
        "PYTHONUTF8": {"state": "present", "value": "1"},
        "CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""},
    }
    ok_flags_obs = {k: {"state": "present", "value": v} for k, v in DERIVED_SYS_FLAGS_18.items()}

    add(
        {
            "case_id": "SU_pass_32_33_expanded_path",
            "kind": "startup",
            "input": {
                "system_root_for_path_expansion": "@system_root",
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18, "resolution": {"sys_prefix": "@venv"}},
                "observed": {
                    "e_launch": {**base_exp_env_launch, "PATH": {"state": "present", "value": "@system_root\\System32;@system_root"}},
                    "e_child": {**base_exp_env_child, "PATH": {"state": "present", "value": "@system_root\\System32;@system_root"}},
                    "flags": ok_flags_obs,
                    "resolution": {"sys_prefix": {"state": "present", "value": "@venv"}},
                },
            },
        },
        _ret(
            case_id="SU_pass_32_33_expanded_path",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="P",
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    add(
        {
            "case_id": "SU_old_31_missing_setuptools_guard",
            "kind": "startup",
            "input": {
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18},
                "observed": {
                    "e_launch": {**base_exp_env_launch, "SETUPTOOLS_USE_DISTUTILS": {"state": "absent"}},
                    "e_child": {**base_exp_env_child, "SETUPTOOLS_USE_DISTUTILS": {"state": "absent"}},
                    "flags": ok_flags_obs,
                },
            },
        },
        _ret(
            case_id="SU_old_31_missing_setuptools_guard",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["e_child.SETUPTOOLS_USE_DISTUTILS", "e_launch.SETUPTOOLS_USE_DISTUTILS"],
            conflicts=[
                {"key": "e_child.SETUPTOOLS_USE_DISTUTILS", "class": "M_field", "reason": "env_mismatch", "expected": {"state": "present", "value": "stdlib"}, "observed": {"state": "absent"}},
                {"key": "e_launch.SETUPTOOLS_USE_DISTUTILS", "class": "M_field", "reason": "env_mismatch", "expected": {"state": "present", "value": "stdlib"}, "observed": {"state": "absent"}},
            ],
            first_conflict=["e_child.SETUPTOOLS_USE_DISTUTILS", "e_launch.SETUPTOOLS_USE_DISTUTILS"],
            first_finding=["e_child.SETUPTOOLS_USE_DISTUTILS", "e_launch.SETUPTOOLS_USE_DISTUTILS"],
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    add(
        {
            "case_id": "SU_RF3_unexpanded_template_path_rejected",
            "kind": "startup",
            "input": {
                "system_root_for_path_expansion": "@system_root",
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18},
                "observed": {
                    "e_launch": {**base_exp_env_launch, "PATH": {"state": "present", "value": "%SystemRoot%/System32;%SystemRoot%"}},
                    "e_child": {**base_exp_env_child, "PATH": {"state": "present", "value": "%SystemRoot%/System32;%SystemRoot%"}},
                    "flags": ok_flags_obs,
                },
            },
        },
        _ret(
            case_id="SU_RF3_unexpanded_template_path_rejected",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["e_child.PATH", "e_launch.PATH"],
            conflicts=[
                {"key": "e_child.PATH", "class": "M_field", "reason": "env_mismatch", "expected": {"state": "present", "value": "@system_root\\System32;@system_root"}, "observed": {"state": "present", "value": "%SystemRoot%/System32;%SystemRoot%"}},
                {"key": "e_launch.PATH", "class": "M_field", "reason": "env_mismatch", "expected": {"state": "present", "value": "@system_root\\System32;@system_root"}, "observed": {"state": "present", "value": "%SystemRoot%/System32;%SystemRoot%"}},
            ],
            first_conflict=["e_child.PATH", "e_launch.PATH"],
            first_finding=["e_child.PATH", "e_launch.PATH"],
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    c01_flags_obs = {k: {"state": "present", "value": v} for k, v in C01_EXPECTED_SYS_FLAGS_18.items()}
    c01_edges = [
        ["flags.isolated", "flags.ignore_environment"],
        ["flags.ignore_environment", "flags.hash_randomization"],
        ["flags.ignore_environment", "flags.utf8_mode"],
    ]
    add(
        {
            "case_id": "SU_c01_isolated_wrong_flags",
            "kind": "startup",
            "input": {
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18},
                "observed": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": c01_flags_obs},
                "order_edges": c01_edges,
            },
        },
        _ret(
            case_id="SU_c01_isolated_wrong_flags",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["flags.hash_randomization", "flags.ignore_environment", "flags.isolated", "flags.utf8_mode"],
            conflicts=[
                {"key": "flags.hash_randomization", "class": "M_field", "reason": "flag_mismatch", "expected": 0, "observed": 1},
                {"key": "flags.ignore_environment", "class": "M_field", "reason": "flag_mismatch", "expected": 0, "observed": 1},
                {"key": "flags.isolated", "class": "M_field", "reason": "flag_mismatch", "expected": 0, "observed": 1},
                {"key": "flags.utf8_mode", "class": "M_field", "reason": "flag_mismatch", "expected": 1, "observed": 0},
            ],
            first_conflict=["flags.isolated"],
            first_finding=["flags.isolated"],
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    add(
        {
            "case_id": "SU_c02_dropped_flags_pure_U",
            "kind": "startup",
            "input": {
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18},
                "observed": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": {"state": "unobserved"}},
                "order_edges": c01_edges,
            },
        },
        _ret(
            case_id="SU_c02_dropped_flags_pure_U",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="U",
            missing_keys=C02_EXPECTED_MISSING_FLAGS_18,
            missing=[{"key": k, "reason": "flags_block_unobserved"} for k in C02_EXPECTED_MISSING_FLAGS_18],
            first_finding=C02_EXPECTED_FIRST_FINDING_15,
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    add(
        {
            "case_id": "SU_XC1_unlisted_env_key_closure",
            "kind": "startup",
            "input": {
                "expected": {"e_launch": base_exp_env_launch, "e_child": base_exp_env_child, "flags": DERIVED_SYS_FLAGS_18},
                "observed": {
                    "e_launch": base_exp_env_launch,
                    "e_child": {**base_exp_env_child, "PYTHONCASEOK": {"state": "present", "value": "1"}},
                    "flags": ok_flags_obs,
                },
            },
        },
        _ret(
            case_id="SU_XC1_unlisted_env_key_closure",
            subject="direct-stock Stage-1a startup",
            stage="1a",
            clause="T2a R-F3",
            cut="stage1a.cut1a_startup",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["e_child.PYTHONCASEOK"],
            conflicts=[{"key": "e_child.PYTHONCASEOK", "class": "M_field", "reason": "unlisted_env_key_present_violates_closure", "expected": {"state": "absent"}, "observed": {"state": "present", "value": "1"}}],
            first_conflict=["e_child.PYTHONCASEOK"],
            first_finding=["e_child.PYTHONCASEOK"],
            details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
        ),
    )

    # --- 24..27: R-F6 Per-Origin Import Resolution (ZERO aggregate booleans!) ---
    base_mods = {"sys": {"origin_root": "built-in"}, "os": {"origin_root": "@base/Lib", "path": "@base/Lib/os.py"}}
    base_dists = {"pip": {"version": "25.0.1", "origin_root": "@venv/Lib/site-packages"}}
    base_dlls = ["@system_root/System32/ntdll.dll", "@base/python312.dll"]

    add(
        {
            "case_id": "RF6_clean_stdlib_pass",
            "kind": "import_resolution",
            "input": {
                "expected_sys_path": EXPECTED_SYS_PATH_6,
                "observed_sys_path": EXPECTED_SYS_PATH_6,
                "observed_modules": base_mods,
                "expected_distributions": {"pip": "25.0.1"},
                "observed_distributions": base_dists,
                "observed_dlls": base_dlls,
            },
        },
        _ret(
            case_id="RF6_clean_stdlib_pass",
            subject="Stage-1a per-origin import resolution",
            stage="1a",
            clause="T2a R-F6 per-origin atoms",
            cut="stage1a.cut1a_metadata",
            verdict="P",
            details={"aggregate_booleans_used": False},
        ),
    )

    add(
        {
            "case_id": "RF6_stray_distutils_hack_module",
            "kind": "import_resolution",
            "input": {
                "expected_sys_path": EXPECTED_SYS_PATH_6,
                "observed_sys_path": EXPECTED_SYS_PATH_6,
                "observed_modules": {**base_mods, "_distutils_hack": {"origin_root": "@venv/Lib/site-packages", "path": "@venv/Lib/site-packages/_distutils_hack/__init__.py"}},
                "expected_distributions": {"pip": "25.0.1"},
                "observed_distributions": base_dists,
                "observed_dlls": base_dlls,
            },
        },
        _ret(
            case_id="RF6_stray_distutils_hack_module",
            subject="Stage-1a per-origin import resolution",
            stage="1a",
            clause="T2a R-F6 per-origin atoms",
            cut="stage1a.cut1a_metadata",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["module._distutils_hack.origin"],
            conflicts=[{"key": "module._distutils_hack.origin", "class": "M_field", "reason": "disallowed_module_origin_root", "observed_root": "@venv/Lib/site-packages", "path": "@venv/Lib/site-packages/_distutils_hack/__init__.py"}],
            first_conflict=["module._distutils_hack.origin"],
            first_finding=["module._distutils_hack.origin"],
            details={"aggregate_booleans_used": False},
        ),
    )

    add(
        {
            "case_id": "RF6_stray_extra_dist",
            "kind": "import_resolution",
            "input": {
                "expected_sys_path": EXPECTED_SYS_PATH_6,
                "observed_sys_path": EXPECTED_SYS_PATH_6,
                "observed_modules": base_mods,
                "expected_distributions": {"pip": "25.0.1"},
                "observed_distributions": {**base_dists, "pypdf": {"version": "6.16.2", "origin_root": "@user_site"}},
                "observed_dlls": base_dlls,
            },
        },
        _ret(
            case_id="RF6_stray_extra_dist",
            subject="Stage-1a per-origin import resolution",
            stage="1a",
            clause="T2a R-F6 per-origin atoms",
            cut="stage1a.cut1a_metadata",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["dist.pypdf"],
            conflicts=[{"key": "dist.pypdf", "class": "M_field", "reason": "unexpected_extra_distribution", "observed": {"version": "6.16.2", "origin_root": "@user_site"}}],
            first_conflict=["dist.pypdf"],
            first_finding=["dist.pypdf"],
            details={"aggregate_booleans_used": False},
        ),
    )

    add(
        {
            "case_id": "RF6_forbidden_cuda_dll",
            "kind": "import_resolution",
            "input": {
                "expected_sys_path": EXPECTED_SYS_PATH_6,
                "observed_sys_path": EXPECTED_SYS_PATH_6,
                "observed_modules": base_mods,
                "expected_distributions": {"pip": "25.0.1"},
                "observed_distributions": base_dists,
                "observed_dlls": ["@system_root/System32/ntdll.dll", "@venv/Lib/site-packages/torch/lib/cudart64_13.dll"],
            },
        },
        _ret(
            case_id="RF6_forbidden_cuda_dll",
            subject="Stage-1a per-origin import resolution",
            stage="1a",
            clause="T2a R-F6 per-origin atoms",
            cut="stage1a.cut1a_metadata",
            verdict="M",
            conflict_classes=["M_field"],
            conflict_keys=["dll.1.cudart64_13.dll"],
            conflicts=[{"key": "dll.1.cudart64_13.dll", "class": "M_field", "reason": "disallowed_stage1a_dll_origin", "observed": "@venv/Lib/site-packages/torch/lib/cudart64_13.dll"}],
            first_conflict=["dll.1.cudart64_13.dll"],
            first_finding=["dll.1.cudart64_13.dll"],
            details={"aggregate_booleans_used": False},
        ),
    )

    # --- 28..35: R-F8 Order Integrity, Stage-2-Deferred P3/L3, and R-F5 Assess ---
    add(
        {
            "case_id": "RF8_D6_transitive_closure",
            "kind": "order_integrity",
            "input": {"events": ["a", "c"], "precedes": [["a", "b"], ["b", "c"]], "order_schema": "stage1a-canonical"},
        },
        _ret(
            case_id="RF8_D6_transitive_closure",
            subject="R-F8 order integrity discriminator",
            stage="1a",
            clause="T4 R-F8 order integrity",
            cut="stage1a.order_integrity",
            verdict="M",
            order_integrity=None,
            conflict_classes=["M_field"],
            conflict_keys=["a", "c"],
            conflicts=[{"key": "a", "class": "M_field", "reason": "synthetic_event"}, {"key": "c", "class": "M_field", "reason": "synthetic_event"}],
            first_conflict=["a"],
            first_finding=["a"],
            details={"mode": "stage1a-canonical"},
        ),
    )

    add(
        {
            "case_id": "RF8_D7_cyclic_canonical",
            "kind": "order_integrity",
            "input": {"events": ["a", "b"], "precedes": [["a", "b"], ["b", "a"]], "order_schema": "stage1a-canonical"},
        },
        _ret(
            case_id="RF8_D7_cyclic_canonical",
            subject="R-F8 order integrity discriminator",
            stage="1a",
            clause="T4 R-F8 order integrity",
            cut="stage1a.order_integrity",
            verdict="M",
            order_integrity="cyclic",
            conflict_classes=["M_field", "M_integrity"],
            conflict_keys=["a", "b", "order.integrity"],
            conflicts=[
                {"key": "a", "class": "M_field", "reason": "synthetic_event"},
                {"key": "b", "class": "M_field", "reason": "synthetic_event"},
                {"key": "order.integrity", "class": "M_integrity", "reason": "order_integrity:cyclic"},
            ],
            first_conflict=None,
            first_finding=None,
            details={"mode": "stage1a-canonical"},
        ),
    )

    add(
        {
            "case_id": "RF8_D8_reflexive_canonical",
            "kind": "order_integrity",
            "input": {"events": ["a"], "precedes": [["a", "a"]], "order_schema": "stage1a-canonical"},
        },
        _ret(
            case_id="RF8_D8_reflexive_canonical",
            subject="R-F8 order integrity discriminator",
            stage="1a",
            clause="T4 R-F8 order integrity",
            cut="stage1a.order_integrity",
            verdict="M",
            order_integrity="reflexive",
            conflict_classes=["M_field", "M_integrity"],
            conflict_keys=["a", "order.integrity"],
            conflicts=[
                {"key": "a", "class": "M_field", "reason": "synthetic_event"},
                {"key": "order.integrity", "class": "M_integrity", "reason": "order_integrity:reflexive"},
            ],
            first_conflict=None,
            first_finding=None,
            details={"mode": "stage1a-canonical"},
        ),
    )

    add(
        {
            "case_id": "RF8_P3_amended_stage2_deferred",
            "kind": "score_phase",
            "input": {"mode": "amended-r1", "z0": ["3f800000", "40000000"], "z1": ["ff800000", "40000000"], "z2": ["ff800000", "ff800000"], "D1": [0], "D2": [1], "emitted": 0},
        },
        {"case_id": "RF8_P3_amended_stage2_deferred", "stage_scope": "deferred_stage2_offline_discriminator_only", "mode": "amended-r1", "verdict": "M", "X": ["oob", "supp"], "U": [], "winner": None},
    )

    add(
        {
            "case_id": "RF8_P3_strict_stage2_deferred",
            "kind": "score_phase",
            "input": {"mode": "paper-r1-strict", "z0": ["3f800000", "40000000"], "z1": ["ff800000", "40000000"], "z2": ["ff800000", "ff800000"], "D1": [0], "D2": [1], "emitted": 0},
        },
        {"case_id": "RF8_P3_strict_stage2_deferred", "stage_scope": "deferred_stage2_offline_discriminator_only", "mode": "paper-r1-strict", "verdict": "M", "X": ["supp"], "U": [], "winner": None},
    )

    add(
        {
            "case_id": "RF8_L3_amended_stage2_deferred",
            "kind": "tensor_layout",
            "input": {"mode": "amended-r1", "n": [0, 4], "s": [4, 1], "o": 0, "b": 2, "capacity": 0},
        },
        {"case_id": "RF8_L3_amended_stage2_deferred", "stage_scope": "deferred_stage2_offline_discriminator_only", "mode": "amended-r1", "result": True},
    )

    add(
        {
            "case_id": "RF8_L3_strict_stage2_deferred",
            "kind": "tensor_layout",
            "input": {"mode": "paper-r1-strict", "n": [0, 4], "s": [4, 1], "o": 0, "b": 2, "capacity": 0},
        },
        {"case_id": "RF8_L3_strict_stage2_deferred", "stage_scope": "deferred_stage2_offline_discriminator_only", "mode": "paper-r1-strict", "result": "outside_domain"},
    )

    add(
        {
            "case_id": "RF5_assess_pi3_unbound_vs_deferred",
            "kind": "assess",
            "input": {
                "stage": 3,
                "atoms": [
                    {"key": "exec.backend", "due_stage": 2, "binding_status": "unbound_stage2", "prescriptions": [{"state": "unobserved"}], "observed": {"state": "unobserved"}},
                    {"key": "private.parity", "due_stage": 3, "binding_status": "deferred_stage3", "prescriptions": [{"state": "unobserved"}], "observed": {"state": "unobserved"}},
                ],
            },
        },
        _ret(
            case_id="RF5_assess_pi3_unbound_vs_deferred",
            subject="T8 scoped assessment with R-F5 separation",
            stage="3",
            clause="T8 Eq. (11) R-F5",
            cut="stage3.assess",
            verdict="U",
            missing_keys=["exec.backend", "private.parity"],
            missing=[
                {"key": "exec.backend", "reason": "missing_due_receipt"},
                {"key": "exec.backend", "reason": "missing_static_binding"},
                {"key": "private.parity", "reason": "missing_due_receipt"},
                {"key": "private.parity", "reason": "missing_static_binding"},
            ],
            first_finding=["exec.backend", "private.parity"],
            details={"scope_stages": [0, 1, 2, 3], "hard_unbound_in_scope": ["exec.backend"], "deferred_stage3_in_scope": ["private.parity"]},
        ),
    )

    assert len(cases) == 35
    cases_doc = {
        "schema": "wp0047-stage1a-offline-cases/1",
        "author": "eld-owner-probe",
        "frozen_before_execution": True,
        "cases_total": len(cases),
        "cases": cases,
    }
    expected_doc = {
        "schema": "wp0047-stage1a-offline-expected/1",
        "author": "eld-owner-probe",
        "frozen_before_execution": True,
        "derivation_note": "Written from mathematical specification without executing stage1a_scorer.py prior to freeze.",
        "cases_total": len(expected),
        "cases": expected,
    }
    return cases_doc, expected_doc


# =============================================================================
# 4. Public Ready-Plan Template (host-path-free!)
# =============================================================================

def build_ready_plan_template() -> dict[str, Any]:
    return {
        "schema": "wp0047-stage1a-ready-plan-template/1",
        "author": "eld-owner-probe",
        "purpose": "Public host-path-free invocation template. Each role instantiates its private ready-plan.json with concrete paths resolved from its coordinator-issued roots.json.",
        "invocation": {
            "argv": [
                "@base/python.exe",
                "-I",
                "-S",
                "-B",
                "@source/stage1a_supervisor.py",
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
                "@source/stage1a_scorer.py",
                "score-run",
                "--roots",
                "@speed_root/WP-0047/<role>/roots.json",
                "--run-dir",
                "@run_root",
            ],
            "cwd": "@worktree",
            "timeout": 60,
        },
        "portability": {
            "works_from_gemini_worktree": True,
            "works_from_claude_worktree": True,
            "works_from_git_exported_reviewed_source": True,
            "note": "Replace @source with the exported reviewed source directory, @roots with the role's coordinator-committed roots.json, and @run_root with any fresh non-existent directory strictly inside @speed_root.",
        },
        "required_runtime_token": {"integrity_rid": 8192, "elevated": 0, "effective_admin": False},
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
    }


FROZEN_MANIFEST_FILES = [
    "win_coop.py",
    "stage1a_worker.py",
    "stage1a_scorer.py",
    "stage1a_supervisor.py",
    "build_stage1a_artifacts.py",
    "register-wp0047-stage1a.json",
    "expected-live-schema.json",
    "offline-cases.json",
    "offline-expected.json",
    "ready-plan-template.json",
    "design-and-proofs.md",
    "dev-error-log.md",
    "README.md",
]


def build_source_manifest(private_ready_plan_sha256: str) -> dict[str, Any]:
    rc_sha = _sha256_file(REPO_ROOT / "docs/coordination/WP-0047/roots-commitments.json")
    files_map: dict[str, dict[str, Any]] = {}
    for fname in FROZEN_MANIFEST_FILES:
        fp = HERE / fname
        if not fp.is_file():
            raise FileNotFoundError(f"Missing frozen file for manifest: {fname}")
        raw = fp.read_bytes()
        _check_hygiene(raw.decode("utf-8"), fname)
        files_map[fname] = {"sha256": _sha256_bytes(raw), "bytes": len(raw)}
    return {
        "schema": "wp0047-stage1a-source-manifest/1",
        "author": "eld-owner-probe",
        "reservation_base": RESERVATION_BASE,
        "roots_commitments_sha256": rc_sha,
        "private_ready_plan": {
            "filename": "ready-plan.json",
            "location_symbolic": "@speed_root/WP-0047/gemini/ready-plan.json",
            "sha256": private_ready_plan_sha256,
        },
        "files_count": len(files_map),
        "files": files_map,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build or verify WP-0047 Stage 1a public artifacts.")
    parser.add_argument("--verify", action="store_true", help="Verify all committed generated files and source-manifest.json.")
    parser.add_argument("--write-manifest", action="store_true", help="Also write source-manifest.json using --private-plan-sha256.")
    parser.add_argument("--private-plan-sha256", type=str, default=None, help="SHA-256 of private ready-plan.json.")
    args = parser.parse_args()

    reg = build_register()
    exp_live = build_expected_live_schema()
    off_cases, off_exp = build_offline_suite()
    plan_tpl = build_ready_plan_template()

    targets = [
        ("register-wp0047-stage1a.json", reg),
        ("expected-live-schema.json", exp_live),
        ("offline-cases.json", off_cases),
        ("offline-expected.json", off_exp),
        ("ready-plan-template.json", plan_tpl),
    ]

    if args.verify:
        digests: dict[str, str] = {}
        for fname, obj in targets:
            rendered = _serialize(obj)
            _check_hygiene(rendered, fname)
            fp = HERE / fname
            actual = fp.read_text(encoding="utf-8")
            _check_hygiene(actual, fname)
            if actual != rendered:
                raise SystemExit(f"{fname} differs from deterministic generator output")
            digests[fname] = _sha256_bytes(rendered.encode("utf-8"))

        sm_path = HERE / "source-manifest.json"
        sm = json.loads(sm_path.read_text(encoding="utf-8"))
        _check_hygiene(sm_path.read_text(encoding="utf-8"), "source-manifest.json")
        rebuilt_sm = build_source_manifest(sm["private_ready_plan"]["sha256"])
        if _serialize(rebuilt_sm) != sm_path.read_text(encoding="utf-8"):
            raise SystemExit("source-manifest.json differs from actual frozen file hashes")
        print(
            json.dumps(
                {
                    "verified": True,
                    "pi_1a_total": reg["scoped_plan_summary"]["Pi_1a"]["total_obligations"],
                    "pi_1a_hard_unbound": reg["scoped_plan_summary"]["Pi_1a"]["hard_unbound_strict_prefix_count"],
                    "pi_3_hard_unbound_strict": reg["scoped_plan_summary"]["Pi_3"]["hard_unbound_strict_prefix_count"],
                    "pi_3_deferred_stage3": reg["scoped_plan_summary"]["Pi_3"]["deferred_stage3_in_scope_count"],
                    "offline_cases_total": off_cases["cases_total"],
                    "source_manifest_files": sm["files_count"],
                    "source_manifest_sha256": _sha256_file(sm_path),
                    "private_ready_plan_sha256": sm["private_ready_plan"]["sha256"],
                    "digests": digests,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    for fname, obj in targets:
        rendered = _serialize(obj)
        _check_hygiene(rendered, fname)
        (HERE / fname).write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Wrote {fname}: sha256={_sha256_bytes(rendered.encode('utf-8'))}")

    if args.write_manifest:
        if not args.private_plan_sha256:
            raise SystemExit("--write-manifest requires --private-plan-sha256")
        sm = build_source_manifest(args.private_plan_sha256)
        rendered_sm = _serialize(sm)
        _check_hygiene(rendered_sm, "source-manifest.json")
        (HERE / "source-manifest.json").write_text(rendered_sm, encoding="utf-8", newline="\n")
        print(f"Wrote source-manifest.json: sha256={_sha256_bytes(rendered_sm.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
