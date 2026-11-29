"""WP-0047 Stage 1a (r2) independent case-blind live/raw scorer and offline control engine.

Minimal surgical update over r1 (3504b161), preserving frozen v1/r0 (a60c5e39 / d643007c)
and r1 (3504b161 / 5254cfae) untouched.

Pure Python standard library only. Zero third-party imports, zero torch/CUDA,
zero subprocess launches, zero network I/O.

Reconciliation with eld-rd-reviewer (f0518d98) findings:
- B1/R5: Verifies meta_path_initial (3 stdlib classes) and path_hooks_initial (2 stdlib hooks).
- R1: evaluate_route_records() and score_run() enforce exact match on verdict,
  order_integrity, conflict_keys, missing_keys, first_conflict, and first_finding
  for all 5 units plus 5-supervisor / 5-worker / 14-NTFS-object distinctness.
- R2: Verifies creation.<edge>.call_brackets_birth using exact keys call_filetime <=
  returned_instance[1] <= returned_filetime (missing -> U, violated -> M).
- R3: Verifies creation.<edge>.suspend_count using exact key resume_previous_suspend_count == 1.
- R4: Verifies member.<m>.write_denied using exact scorer.json write_probes[m]['error'] == 32
  (and Process-2 supervisor write_probe_error == 32 when present).
- N1: score_run() catches per-unit incomplete/corrupt raw data errors, records the unit
  with verdict U and scoring_error diagnostic, and continues accounting so results.json
  is never lost.
- N2: Sanitizes unnormalizable external DLL paths to '<external>/<basename>' in public
  witnesses while keeping the exact M conflict key (dll.<idx>.<basename>).
- N4: Implements documented score-unit CLI subcommand alongside score-run, eval-offline,
  and eval-wp46-bridge.
- N6: Reports explicit non-waiving original_register_compatibility (cpu.env.closed_allowlist_31 = M,
  cpu.env.PATH = M) alongside Stage-1a amended scoring.

CLI modes:
  score-run         Score an entire 5-unit Stage-1a run directory independently.
  score-unit        Score one committed unit directory independently.
  eval-offline      Evaluate an offline finite control suite against frozen expectations.
  eval-wp46-bridge  Evaluate WP-0046 final bridge cases (XB1-XB4) with repaired XB1.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
from struct import pack, unpack
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
NINF = 0xFF800000
DIRECT_LAUNCH_FLAGS = 0x08000006
STAGE1A_JOB_FLAGS = 0x2200
STAGE1A_JOB_COMMIT_BYTES = 512 * (1 << 20)
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
CREATE_NEW = 1
ERROR_SHARING_VIOLATION = 32

STAGE_RANK = {"0": 0, "1a": 1, "1b": 1.5, "2": 2, "3": 3}

OS_PASSTHROUGH_7 = [
    "ComSpec",
    "NUMBER_OF_PROCESSORS",
    "OS",
    "PATHEXT",
    "PROCESSOR_ARCHITECTURE",
    "SystemRoot",
    "windir",
]

ALLOWED_STAGE1A_MODULE_ROOTS = {
    "built-in",
    "frozen",
    "@base/Lib",
    "@base/DLLs",
    "@source",
}

ALLOWED_STDLIB_SYNTHETIC_ALIASES = {
    "typing.io": "stdlib_synthetic_alias:@base/Lib",
    "typing.re": "stdlib_synthetic_alias:@base/Lib",
}

ALLOWED_STAGE1A_DLL_PREFIXES = (
    "@system_root/",
    "@base/",
)

FORBIDDEN_DLL_RE = re.compile(
    r"(?i)^(?:nvcuda|nvml|cudart.*|cublas.*|cudnn.*|cufft.*|curand.*|cusolver.*|cusparse.*|c10.*|torch.*)\.dll$"
)

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)

STAGE1A_UNIT_ORDER_EDGES: list[list[str]] = [
    ["command.orig_argv", "flags.isolated"],
    ["flags.isolated", "flags.ignore_environment"],
    ["flags.ignore_environment", "flags.hash_randomization"],
    ["flags.ignore_environment", "flags.utf8_mode"],
    ["e_launch.__PYVENV_LAUNCHER__", "resolution.executable"],
    ["resolution.executable", "resolution.prefix"],
    ["resolution.prefix", "sys_path.4"],
    ["sys_path.4", "sys_path.5"],
    ["e_launch.SETUPTOOLS_USE_DISTUTILS", "e_child.SETUPTOOLS_USE_DISTUTILS"],
    ["e_child.SETUPTOOLS_USE_DISTUTILS", "forbidden_module._distutils_hack"],
    ["e_child.SETUPTOOLS_USE_DISTUTILS", "meta_path.length"],
    ["creation.outer.image", "creation.worker.image"],
    ["inventory.hmac_auth", "inventory.omit:rehearsal-payload.bin"],
]


def strict_equal(a: Any, b: Any) -> bool:
    """Strict type-preserving JSON equality: bool != int (0 != False, 1 != True)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_equal(a[k], b[k]) for k in a)
    return a == b


def is_tagged(val: Any) -> bool:
    return isinstance(val, dict) and val.get("state") in ("present", "absent", "unobserved")


def canonical_encode(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(canonical_encode(obj)).hexdigest()


def sanitize_public_path(value: str | None) -> str | None:
    """N2 helper: keep @... symbolic paths; collapse unnormalizable host paths to <external>/<basename>."""
    if value is None:
        return None
    if value.startswith("@"):
        return value
    if HOST_PATH_RE.search(value):
        bname = value.replace("\\", "/").rsplit("/", 1)[-1]
        return f"<external>/{bname}"
    return value


def _sanitize_error_text(exc: BaseException) -> str:
    """Sanitize exception text for public-safe scoring_errors without leaking host paths."""
    err_tag = type(exc).__name__
    msg = str(exc)
    if HOST_PATH_RE.search(msg):
        msg = re.sub(r"[A-Za-z]:[/\\][^\s'\"<>]+", "<private_path>", msg)
        if HOST_PATH_RE.search(msg):
            return f"{err_tag}: <redacted_private_detail>"
    return f"{err_tag}: {msg[:240]}"


def expand_stage1a_path(system_root: str) -> str:
    """Deterministic R-F3 Windows PATH expansion rule for Stage 1a (omits @venv/Scripts)."""
    if not isinstance(system_root, str) or not system_root.strip():
        raise ValueError("system_root must be a non-empty string")
    clean = system_root.rstrip("\\/")
    return f"{clean}\\System32;{clean}"


def check_strict_partial_order(nodes: set[str], edges: list[list[str]]) -> tuple[bool, str | None]:
    """Validate irreflexive, acyclic strict precedence edges (malformed -> reflexive -> cyclic)."""
    adj: dict[str, set[str]] = {n: set() for n in nodes}
    for pair in edges:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or not all(isinstance(x, str) for x in pair):
            return False, "malformed"
    for u, v in edges:
        if u == v:
            return False, "reflexive"
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set())
    indeg = {n: 0 for n in adj}
    for u, nbrs in adj.items():
        for v in nbrs:
            indeg[v] += 1
    queue = [n for n, d in indeg.items() if d == 0]
    visited = 0
    while queue:
        cur = queue.pop()
        visited += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if visited != len(adj):
        return False, "cyclic"
    return True, None


def strict_minimal(events: set[str], edges: list[list[str]]) -> list[str]:
    """Minimal elements under transitive closure of strict order edges (D6)."""
    if not events:
        return []
    adj: dict[str, set[str]] = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
    ancestors: dict[str, set[str]] = {}
    for start in adj:
        seen: set[str] = set()
        stack = list(adj.get(start, ()))
        while stack:
            cur = stack.pop()
            if cur not in seen:
                seen.add(cur)
                stack.extend(adj.get(cur, ()))
        for target in seen:
            ancestors.setdefault(target, set()).add(start)
    return sorted(e for e in events if not (ancestors.get(e, set()) & events))


def make_return(
    *,
    case_id: str,
    subject: str,
    stage: str,
    clause: str,
    cut: str,
    conflicts: list[dict[str, Any]],
    missing: list[dict[str, Any]],
    deferred: list[str],
    order_edges: list[list[str]],
    details: dict[str, Any],
    order_schema: str = "stage1a-canonical",
) -> dict[str, Any]:
    """Build canonical WP-0047 Stage-1a scorer return record with R-F8 order integrity."""
    conflict_keys = sorted({c["key"] for c in conflicts})
    missing_keys = sorted({m["key"] for m in missing})
    all_keys = set(conflict_keys) | set(missing_keys)
    ok_order, order_err = check_strict_partial_order(all_keys, order_edges)
    order_integrity: str | None = None
    first_conflict: list[str] | None
    first_finding: list[str] | None

    if not ok_order:
        order_integrity = order_err
        conflicts = list(conflicts) + [
            {"key": "order.integrity", "class": "M_integrity", "reason": f"order_integrity:{order_err}"}
        ]
        conflict_keys = sorted({c["key"] for c in conflicts})
        if order_schema == "r2-sentinel":
            first_conflict = ["order.integrity"]
            first_finding = ["order.integrity"]
        else:
            first_conflict = None
            first_finding = None
    else:
        first_conflict = strict_minimal(set(conflict_keys), order_edges)
        first_finding = strict_minimal(set(conflict_keys) | set(missing_keys), order_edges)

    classes = sorted({c.get("class", "M_field") for c in conflicts})
    verdict = "M" if conflicts else "U" if missing else "P"
    return {
        "case_id": case_id,
        "subject": subject,
        "stage": stage,
        "clause": clause,
        "cut": cut,
        "verdict": verdict,
        "order_integrity": order_integrity,
        "conflict_classes": classes,
        "conflict_keys": conflict_keys,
        "missing_keys": missing_keys,
        "conflicts": sorted(conflicts, key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", "")))),
        "missing": sorted(missing, key=lambda x: (x["key"], x.get("reason", ""), str(x.get("endpoint", "")))),
        "first_conflict": first_conflict,
        "first_finding": first_finding,
        "deferred": sorted(deferred),
        "details": details,
    }


# =============================================================================
# PART 1: Repaired Offline Evaluators (XB1 / R-F1 through R-F8)
# =============================================================================

DEFAULT_BRIDGE_DELTA_PREDICATES: dict[str, dict[str, Any]] = {
    "CUDA_VISIBLE_DEVICES": {
        "early": {"op": "exact", "expected": {"state": "present", "value": ""}},
        "late": {"op": "present_prefix_nonempty", "prefix": "GPU-"},
    },
    "SETUPTOOLS_USE_DISTUTILS": {
        "early": {"op": "exact", "expected": {"state": "present", "value": "stdlib"}},
        "late": {
            "op": "in_set",
            "allowed": [{"state": "present", "value": "stdlib"}, {"state": "absent"}],
        },
    },
    "PATH": {
        "early": {"op": "present_nonempty_str"},
        "late": {"op": "present_nonempty_str"},
    },
    "debugger_attachment": {
        "early": {"op": "exact", "expected": {"state": "present", "value": "DEBUG_ONLY_THIS_PROCESS"}},
        "late": {
            "op": "in_set",
            "allowed": [
                {"state": "present", "value": "DEBUG_ONLY_THIS_PROCESS"},
                {"state": "present", "value": "DebugActiveProcessStop_after_cut"},
            ],
        },
    },
    "entry_files": {
        "early": {"op": "present_nonempty_list"},
        "late": {"op": "present_nonempty_list"},
    },
}


def _check_endpoint_predicate(val: Any, spec: dict[str, Any]) -> tuple[bool, str]:
    """Evaluate a frozen endpoint predicate Phi_k^(i)(v) on an observed tagged value."""
    op = spec["op"]
    if op == "exact":
        ok = strict_equal(val, spec["expected"])
        return ok, "exact_match" if ok else "endpoint_exact_mismatch"
    if op == "in_set":
        ok = any(strict_equal(val, cand) for cand in spec["allowed"])
        return ok, "in_allowed_set" if ok else "endpoint_not_in_allowed_set"
    if op == "present_prefix_nonempty":
        prefix = spec["prefix"]
        ok = (
            is_tagged(val)
            and val["state"] == "present"
            and isinstance(val.get("value"), str)
            and val["value"].startswith(prefix)
            and len(val["value"]) > len(prefix)
        )
        return ok, "prefix_nonempty_ok" if ok else "endpoint_prefix_or_empty_violation"
    if op == "present_nonempty_str":
        ok = is_tagged(val) and val["state"] == "present" and isinstance(val.get("value"), str) and len(val["value"]) > 0
        return ok, "nonempty_str_ok" if ok else "endpoint_nonempty_str_violation"
    if op == "present_nonempty_list":
        ok = is_tagged(val) and val["state"] == "present" and isinstance(val.get("value"), list) and len(val["value"]) > 0
        return ok, "nonempty_list_ok" if ok else "endpoint_nonempty_list_violation"
    if op == "present_regex":
        ok = (
            is_tagged(val)
            and val["state"] == "present"
            and isinstance(val.get("value"), str)
            and re.fullmatch(spec["pattern"], val["value"]) is not None
        )
        return ok, "regex_ok" if ok else "endpoint_regex_violation"
    raise ValueError(f"Unsupported bridge endpoint predicate op: {op!r}")


def eval_bridge_delta_v2(
    case: dict[str, Any],
    *,
    use_default_predicates: bool = True,
) -> dict[str, Any]:
    """Repaired T8a Eq. (12) Stage-1 -> Stage-2 bridge evaluator (R-F1 / XB1).

    Note on declared-but-unprojected deltas (WP-0046 XB2 distinction):
      Because all_keys = dom(early) U dom(late) U declared_deltas, any declared delta
      omitted from BOTH projections emits BOTH early_endpoint_unobserved and
      late_endpoint_unobserved (missing_keys += 'bridge.<k>'). This strictly
      distinguishes a key genuinely observed on both sides from a declared delta with
      both endpoints missing; other conflicts (e.g. undeclared PYTHONUTF8 change) still
      produce verdict M.
    """
    inp = case["input"]
    scope = str(inp.get("scope", "2"))
    if STAGE_RANK.get(scope, 2) < 2:
        return {
            "case_id": case["case_id"],
            "subject": "Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
            "stage": scope,
            "clause": "T8a Eq. (12) R-F1 endpoint-predicated bridge",
            "cut": "stage2.pre_admission_bridge",
            "verdict": "deferred",
            "order_integrity": None,
            "conflict_classes": [],
            "conflict_keys": [],
            "missing_keys": [],
            "conflicts": [],
            "missing": [],
            "first_conflict": [],
            "first_finding": [],
            "deferred": ["gate.stage1_to_stage2_bridge"],
            "details": {"joined": False, "deferred_below_stage2": True, "scope": scope},
        }

    pre = inp["preflight"]
    s2 = inp["stage2"]
    declared_deltas = set(inp.get("declared_deltas", []))
    explicit_preds = inp.get("delta_predicates")
    if explicit_preds is not None:
        predicates = dict(explicit_preds)
    elif use_default_predicates:
        predicates = dict(DEFAULT_BRIDGE_DELTA_PREDICATES)
    else:
        predicates = {}

    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    endpoint_report: dict[str, dict[str, Any]] = {}

    pre_v = pre.get("verdict")
    if pre_v is None or pre_v in ("?", "U"):
        missing.append({"key": "bridge.preflight_verdict", "reason": "preflight_verdict_unobserved_or_U"})
    elif pre_v != "P":
        conflicts.append({"key": "bridge.preflight_verdict", "class": "M_field", "reason": f"preflight_not_P:{pre_v}"})

    for gate_k, cls, miss_r, fail_r in (
        ("Plan_2", "M_static_plan", "stage2_plan_unobserved", "stage2_plan_incomplete"),
        ("Rev_2", "M_field", "stage2_review_unobserved", "stage2_unreviewed"),
    ):
        gv = inp.get(gate_k)
        if gv is None:
            missing.append({"key": f"bridge.{gate_k}", "reason": miss_r})
        elif gv is not True:
            conflicts.append({"key": f"bridge.{gate_k}", "class": cls, "reason": fail_r})

    pre_proj = pre.get("projection", {})
    s2_proj = s2.get("projection", {})
    all_keys = sorted(set(pre_proj) | set(s2_proj) | declared_deltas)

    for k in all_keys:
        v1 = pre_proj.get(k, {"state": "unobserved"})
        v2 = s2_proj.get(k, {"state": "unobserved"})
        v1_obs = is_tagged(v1) and v1["state"] != "unobserved"
        v2_obs = is_tagged(v2) and v2["state"] != "unobserved"

        if not v1_obs:
            missing.append({"key": f"bridge.{k}", "endpoint": "early", "reason": "early_endpoint_unobserved"})
        if not v2_obs:
            missing.append({"key": f"bridge.{k}", "endpoint": "late", "reason": "late_endpoint_unobserved"})

        if k not in declared_deltas:
            if v1_obs and v2_obs and not strict_equal(v1, v2):
                conflicts.append(
                    {
                        "key": f"bridge.{k}",
                        "class": "M_field",
                        "reason": "undeclared_stage1_to_stage2_delta",
                        "stage1": v1,
                        "stage2": v2,
                    }
                )
            continue

        spec = predicates.get(k)
        if not isinstance(spec, dict) or "early" not in spec or "late" not in spec:
            missing.append({"key": f"bridge.{k}.predicate", "reason": "declared_delta_predicate_unbound"})
            endpoint_report[k] = {"predicate_bound": False}
            continue

        violations: list[str] = []
        if v1_obs:
            ok1, r1 = _check_endpoint_predicate(v1, spec["early"])
            if not ok1:
                violations.append("early")
                conflicts.append(
                    {
                        "key": f"bridge.{k}",
                        "class": "M_field",
                        "endpoint": "early",
                        "reason": f"declared_delta_early_endpoint_violation:{r1}",
                        "observed": v1,
                    }
                )
        if v2_obs:
            ok2, r2 = _check_endpoint_predicate(v2, spec["late"])
            if not ok2:
                violations.append("late")
                conflicts.append(
                    {
                        "key": f"bridge.{k}",
                        "class": "M_field",
                        "endpoint": "late",
                        "reason": f"declared_delta_late_endpoint_violation:{r2}",
                        "observed": v2,
                    }
                )
        if v1_obs and v2_obs and spec.get("require_different") is True and strict_equal(v1, v2):
            violations.append("joint")
            conflicts.append(
                {
                    "key": f"bridge.{k}",
                    "class": "M_field",
                    "endpoint": "joint",
                    "reason": "declared_delta_expected_change_absent",
                    "stage1": v1,
                    "stage2": v2,
                }
            )
        endpoint_report[k] = {
            "predicate_bound": True,
            "early_observed": v1_obs,
            "late_observed": v2_obs,
            "endpoint_violations": violations,
        }

    return make_return(
        case_id=case["case_id"],
        subject="Stage-1 to Stage-2 Delta(e1, e2) endpoint-predicated bridge",
        stage="2",
        clause="T8a Eq. (12) R-F1 endpoint-predicated bridge",
        cut="stage2.pre_admission_bridge",
        conflicts=conflicts,
        missing=missing,
        deferred=inp.get("deferred", []),
        order_edges=inp.get("order_edges", []),
        details={
            "joined": len(conflicts) == 0 and len(missing) == 0,
            "declared_deltas": sorted(declared_deltas),
            "endpoint_report": endpoint_report,
        },
    )


def eval_inventory_v2(case: dict[str, Any]) -> dict[str, Any]:
    """T3/T3a amended M3 + R-F2 inventory evaluator (M_chk = I_r intersect E_r)."""
    inp = case["input"]
    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []

    qr_auth = inp.get("qr_authenticated")
    if qr_auth is None:
        missing.append({"key": "inventory.qr_auth", "reason": "schedule_auth_unobserved"})
    elif qr_auth is not True:
        conflicts.append({"key": "inventory.qr_auth", "class": "M_integrity", "reason": "schedule_unauthenticated"})

    schema = inp.get("expected_keys")
    sealed = inp.get("sealed_keys")
    read = inp.get("read_keys")
    inv_custody = inp.get("inventory_custody")
    members = inp.get("members", {})

    if inv_custody is None:
        missing.append({"key": "inventory.custody", "reason": "inventory_custody_unobserved"})
    elif inv_custody is not True:
        conflicts.append({"key": "inventory.custody", "class": "M_integrity", "reason": "inventory_custody_failed"})

    if schema is None:
        missing.append({"key": "inventory.expected_keys", "reason": "expected_schema_unobserved"})
    elif not isinstance(schema, list):
        conflicts.append({"key": "inventory.expected_keys", "class": "M_integrity", "reason": "invalid_expected_keys"})
    else:
        for k, cnt in sorted(Counter(schema).items()):
            if cnt > 1:
                conflicts.append({"key": f"inventory.schema.duplicate:{k}", "class": "M_integrity", "reason": "duplicate_expected_key"})

    if sealed is None:
        missing.append({"key": "inventory.sealed_keys", "reason": "sealed_inventory_unobserved"})
    elif not isinstance(sealed, list):
        conflicts.append({"key": "inventory.sealed_keys", "class": "M_integrity", "reason": "invalid_sealed_keys"})
    elif isinstance(schema, list):
        ce, ci = Counter(schema), Counter(sealed)
        for k in sorted(ce):
            if ce[k] > ci[k]:
                conflicts.append({"key": f"inventory.omit:{k}", "class": "M_field", "reason": "expected_member_omitted_from_sealed"})
        for k in sorted(ci):
            if ci[k] > ce[k]:
                conflicts.append({"key": f"inventory.extra:{k}", "class": "M_field", "reason": "unexpected_member_in_sealed"})

    if read is None:
        missing.append({"key": "inventory.read_keys", "reason": "scorer_read_sequence_unobserved"})
    elif not isinstance(read, list):
        conflicts.append({"key": "inventory.read_keys", "class": "M_integrity", "reason": "invalid_read_keys"})
    elif isinstance(sealed, list):
        ci, cr = Counter(sealed), Counter(read)
        for k in sorted(ci):
            if ci[k] > cr[k]:
                conflicts.append({"key": f"inventory.read.missing:{k}", "class": "M_field", "reason": "sealed_member_missing_from_read"})
        for k in sorted(cr):
            if cr[k] > ci[k]:
                conflicts.append({"key": f"inventory.read.extra:{k}", "class": "M_field", "reason": "unexpected_member_in_read"})
        if inp.get("ordered") and ci == cr and list(read) != list(sealed):
            conflicts.append({"key": "inventory.read_order", "class": "M_field", "reason": "ordered_read_sequence_differs_from_sealed"})

    member_scope: list[str] = []
    if isinstance(sealed, list):
        schema_set = set(schema) if isinstance(schema, list) else None
        member_scope = [k for k in dict.fromkeys(sealed) if schema_set is None or k in schema_set]

    seen_physical: dict[str, str] = {}
    for k in member_scope:
        mrec = members.get(k)
        if not isinstance(mrec, dict):
            missing.append({"key": f"member.{k}.record", "reason": "member_custody_unobserved"})
            continue
        for field in (
            "writer_ok",
            "bound_write",
            "seal_ok",
            "handle_covers_interval",
            "share_excludes_write_delete",
            "scorer_share_read_only",
            "object_id_match",
            "digest_match",
        ):
            val = mrec.get(field)
            if val is None:
                missing.append({"key": f"member.{k}.{field}", "reason": "custody_term_unobserved"})
            elif val is not True:
                conflicts.append({"key": f"member.{k}.{field}", "class": "M_field", "reason": f"custody_failed:{field}"})
        phys = mrec.get("physical_object_id")
        if phys is None:
            missing.append({"key": f"member.{k}.physical_object_id", "reason": "physical_object_id_unobserved"})
        else:
            pkey = json.dumps(phys, sort_keys=True)
            if pkey in seen_physical:
                conflicts.append(
                    {
                        "key": f"member.{k}.physical_uniqueness",
                        "class": "M_integrity",
                        "reason": f"shared_physical_object_with:{seen_physical[pkey]}",
                    }
                )
            else:
                seen_physical[pkey] = k

    return make_return(
        case_id=case["case_id"],
        subject=case.get("subject", "arm member inventory"),
        stage=str(case.get("stage", "1a")),
        clause=case.get("clause", "T3/T3a R-F2"),
        cut=case.get("cut", "stage1a.seal_through_scorer_read"),
        conflicts=conflicts,
        missing=missing,
        deferred=inp.get("deferred", []),
        order_edges=inp.get("order_edges", []),
        details={"member_scope_M_chk": member_scope, "expected_count": len(schema) if isinstance(schema, list) else None},
    )


def eval_startup_v2(case: dict[str, Any]) -> dict[str, Any]:
    """T2a closed 33-launch / 32-child startup evaluator with R-F3 PATH expansion & 18 typed flags."""
    inp = case["input"]
    expected = inp["expected"]
    observed = inp["observed"]
    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []

    exp_e_launch = dict(expected.get("e_launch", {}))
    exp_e_child = dict(expected.get("e_child", {}))
    if "system_root_for_path_expansion" in inp:
        sr = inp["system_root_for_path_expansion"]
        expanded_tag = {"state": "present", "value": expand_stage1a_path(sr)}
        exp_e_launch["PATH"] = expanded_tag
        exp_e_child["PATH"] = expanded_tag

    for scope_name, exp_env in (("e_launch", exp_e_launch), ("e_child", exp_e_child)):
        obs_env = observed.get(scope_name)
        if not isinstance(obs_env, dict):
            missing.append({"key": f"env.{scope_name}", "reason": "environment_map_unobserved"})
            continue
        for k, exp_tag in sorted(exp_env.items()):
            obs_tag = obs_env.get(k)
            fkey = f"{scope_name}.{k}"
            if not is_tagged(obs_tag) or obs_tag["state"] == "unobserved":
                missing.append({"key": fkey, "reason": "env_key_unobserved"})
            elif not strict_equal(obs_tag, exp_tag):
                conflicts.append(
                    {"key": fkey, "class": "M_field", "reason": "env_mismatch", "expected": exp_tag, "observed": obs_tag}
                )
        for k in sorted(set(obs_env) - set(exp_env)):
            obs_tag = obs_env[k]
            fkey = f"{scope_name}.{k}"
            if not is_tagged(obs_tag) or obs_tag["state"] == "unobserved":
                missing.append({"key": fkey, "reason": "unlisted_env_key_unobserved"})
            elif obs_tag["state"] != "absent":
                conflicts.append(
                    {
                        "key": fkey,
                        "class": "M_field",
                        "reason": "unlisted_env_key_present_violates_closure",
                        "expected": {"state": "absent"},
                        "observed": obs_tag,
                    }
                )

    exp_flags = expected.get("flags", {})
    obs_flags = observed.get("flags")
    if obs_flags is None or (is_tagged(obs_flags) and obs_flags["state"] == "unobserved"):
        for k in sorted(exp_flags):
            missing.append({"key": f"flags.{k}", "reason": "flags_block_unobserved"})
    elif not isinstance(obs_flags, dict):
        missing.append({"key": "flags", "reason": "flags_unobserved"})
    else:
        for k, exp_v in sorted(exp_flags.items()):
            fkey = f"flags.{k}"
            obs_tag = obs_flags.get(k)
            if not is_tagged(obs_tag) or obs_tag["state"] == "unobserved":
                missing.append({"key": fkey, "reason": "flag_unobserved"})
            elif obs_tag["state"] != "present":
                conflicts.append({"key": fkey, "class": "M_field", "reason": "flag_absent", "expected": exp_v, "observed": obs_tag})
            elif not strict_equal(obs_tag.get("value"), exp_v):
                conflicts.append(
                    {"key": fkey, "class": "M_field", "reason": "flag_mismatch", "expected": exp_v, "observed": obs_tag.get("value")}
                )

    exp_res = expected.get("resolution", {})
    obs_res = observed.get("resolution")
    if not isinstance(obs_res, dict):
        if exp_res:
            missing.append({"key": "resolution", "reason": "resolution_unobserved"})
    else:
        for k, exp_v in sorted(exp_res.items()):
            fkey = f"resolution.{k}"
            obs_tag = obs_res.get(k)
            if not is_tagged(obs_tag) or obs_tag["state"] == "unobserved":
                missing.append({"key": fkey, "reason": "resolution_field_unobserved"})
            elif obs_tag["state"] != "present":
                conflicts.append({"key": fkey, "class": "M_field", "reason": "resolution_field_absent", "expected": exp_v, "observed": obs_tag})
            elif not strict_equal(obs_tag.get("value"), exp_v):
                conflicts.append(
                    {"key": fkey, "class": "M_field", "reason": "resolution_mismatch", "expected": exp_v, "observed": obs_tag.get("value")}
                )

    return make_return(
        case_id=case["case_id"],
        subject=case.get("subject", "direct-stock Stage-1a startup"),
        stage=str(case.get("stage", "1a")),
        clause=case.get("clause", "T2a R-F3"),
        cut=case.get("cut", "stage1a.cut1a_startup"),
        conflicts=conflicts,
        missing=missing,
        deferred=inp.get("deferred", []),
        order_edges=inp.get("order_edges", []),
        details={"checked_groups": ["e_launch", "e_child", "flags", "resolution"]},
    )


def eval_import_resolution_v2(case: dict[str, Any]) -> dict[str, Any]:
    """R-F6 per-origin keyed import/module/DLL/distribution evaluator (ZERO aggregate booleans)."""
    inp = case["input"]
    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []

    exp_sys_path = inp.get("expected_sys_path")
    obs_sys_path = inp.get("observed_sys_path")
    if obs_sys_path is None:
        missing.append({"key": "sys_path", "reason": "sys_path_unobserved"})
    elif exp_sys_path is not None:
        for idx, exp_entry in enumerate(exp_sys_path):
            if idx >= len(obs_sys_path):
                conflicts.append({"key": f"sys_path.{idx}", "class": "M_field", "reason": "sys_path_entry_missing", "expected": exp_entry})
            elif obs_sys_path[idx] != exp_entry:
                conflicts.append(
                    {"key": f"sys_path.{idx}", "class": "M_field", "reason": "sys_path_entry_mismatch", "expected": exp_entry, "observed": obs_sys_path[idx]}
                )
        for idx in range(len(exp_sys_path), len(obs_sys_path)):
            conflicts.append({"key": f"sys_path.extra.{idx}", "class": "M_field", "reason": "unexpected_sys_path_entry", "observed": obs_sys_path[idx]})

    allowed_roots = set(inp.get("allowed_module_roots", ALLOWED_STAGE1A_MODULE_ROOTS))
    obs_modules = inp.get("observed_modules")
    if obs_modules is None:
        missing.append({"key": "modules", "reason": "modules_unobserved"})
    else:
        for mname, mrec in sorted(obs_modules.items()):
            root = mrec.get("origin_root")
            if root is None:
                missing.append({"key": f"module.{mname}.origin", "reason": "module_origin_unobserved"})
            elif root not in allowed_roots:
                conflicts.append(
                    {"key": f"module.{mname}.origin", "class": "M_field", "reason": "disallowed_module_origin_root", "observed_root": root, "path": mrec.get("path")}
                )

    exp_dists = inp.get("expected_distributions", {})
    obs_dists = inp.get("observed_distributions")
    if obs_dists is None:
        missing.append({"key": "distributions", "reason": "distributions_unobserved"})
    else:
        for dname, dver in sorted(exp_dists.items()):
            if dname not in obs_dists:
                conflicts.append({"key": f"dist.{dname}", "class": "M_field", "reason": "expected_distribution_missing", "expected_version": dver})
            else:
                orec = obs_dists[dname]
                if orec.get("version") != dver:
                    conflicts.append({"key": f"dist.{dname}", "class": "M_field", "reason": "distribution_version_mismatch", "expected": dver, "observed": orec.get("version")})
                if orec.get("origin_root") != "@venv/Lib/site-packages":
                    conflicts.append({"key": f"dist.{dname}.origin", "class": "M_field", "reason": "distribution_wrong_origin_root", "observed": orec.get("origin_root")})
        for extra in sorted(set(obs_dists) - set(exp_dists)):
            conflicts.append({"key": f"dist.{extra}", "class": "M_field", "reason": "unexpected_extra_distribution", "observed": obs_dists[extra]})

    obs_dlls = inp.get("observed_dlls", [])
    for idx, dll_path in enumerate(obs_dlls):
        if dll_path is None:
            continue
        base_name = dll_path.rsplit("/", 1)[-1]
        if not dll_path.startswith(ALLOWED_STAGE1A_DLL_PREFIXES) or FORBIDDEN_DLL_RE.match(base_name):
            conflicts.append({"key": f"dll.{idx}.{base_name}", "class": "M_field", "reason": "disallowed_stage1a_dll_origin", "observed": sanitize_public_path(dll_path)})

    return make_return(
        case_id=case["case_id"],
        subject=case.get("subject", "Stage-1a per-origin import resolution"),
        stage="1a",
        clause="T2a R-F6 per-origin atoms",
        cut="stage1a.cut1a_metadata",
        conflicts=conflicts,
        missing=missing,
        deferred=inp.get("deferred", []),
        order_edges=inp.get("order_edges", []),
        details={"aggregate_booleans_used": False},
    )


def eval_order_integrity_v2(case: dict[str, Any]) -> dict[str, Any]:
    """R-F8 order-integrity check supporting canonical Stage-1a + WP-0046 modes."""
    inp = case["input"]
    mode = inp.get("order_schema", "stage1a-canonical")
    events = set(inp["events"])
    edges = [list(e) for e in inp["precedes"]]
    ok, err = check_strict_partial_order(events, edges)
    if mode == "r1-null-minimal":
        if not ok:
            return {"case_id": case["case_id"], "minimal": None, "order_integrity": err}
        return {"case_id": case["case_id"], "minimal": strict_minimal(events, edges), "order_integrity": None}
    conflicts = [{"key": e, "class": "M_field", "reason": "synthetic_event"} for e in sorted(events)]
    return make_return(
        case_id=case["case_id"],
        subject="R-F8 order integrity discriminator",
        stage="1a",
        clause="T4 R-F8 order integrity",
        cut="stage1a.order_integrity",
        conflicts=conflicts,
        missing=[],
        deferred=[],
        order_edges=edges,
        details={"mode": mode},
        order_schema=mode,
    )


def eval_score_phase_stage2_deferred(case: dict[str, Any]) -> dict[str, Any]:
    """Stage-2-deferred P3 / P7 score-phase discriminator (both amended X_oob and paper-r1-strict)."""
    inp = case["input"]
    mode = inp.get("mode", "amended-r1")
    include_oob = mode == "amended-r1"
    z = [[int(w, 16) for w in inp[name]] for name in ("z0", "z1", "z2")]
    n = len(z[0])
    masks = [None, set(inp["D1"]), set(inp["D2"])]
    X: list[str] = []
    U: list[str] = []
    for j in range(n):
        if (z[0][j] & 0x7F800000) == 0x7F800000:
            X.append(f"0/{j}")
    for p in (1, 2):
        for j in range(n):
            want = NINF if j in masks[p] else z[p - 1][j]
            if z[p][j] != want:
                X.append(f"{p}/{j}")
    allowed = [j for j in range(n) if j not in (masks[1] | masks[2])]
    if not allowed:
        X.append("supp")
    clean = len(X) == 0
    winner_cand = None
    if clean:
        best = max(unpack(">f", pack(">I", z[2][j]))[0] for j in allowed)
        winner_cand = min(j for j in allowed if unpack(">f", pack(">I", z[2][j]))[0] == best)
    y = inp["emitted"]
    if y == "?":
        U.append("emission")
    else:
        if include_oob and (type(y) is not int or y not in allowed):
            X.append("oob")
        if clean and y != winner_cand:
            X.append("choice")
    verdict = "M" if X else "U" if U else "P"
    return {
        "case_id": case["case_id"],
        "stage_scope": "deferred_stage2_offline_discriminator_only",
        "mode": mode,
        "verdict": verdict,
        "X": sorted(X),
        "U": sorted(U),
        "winner": winner_cand if verdict == "P" else None,
    }


def eval_layout_stage2_deferred(case: dict[str, Any]) -> dict[str, Any]:
    """Stage-2-deferred L3 empty-view layout discriminator (both amended and paper-r1-strict)."""
    inp = case["input"]
    mode = inp.get("mode", "amended-r1")
    n, s, o, b, cap = inp["n"], inp["s"], inp["o"], inp["b"], inp["capacity"]
    if any(type(x) is not int for x in (*n, *s, o, b, cap)) or len(n) != len(s) or any(x < 0 for x in n) or any(x < 0 for x in s) or o < 0 or b <= 0:
        res: Any = "outside_domain"
    elif any(x == 0 for x in n):
        res = (0 <= b * o <= cap) if mode == "amended-r1" else "outside_domain"
    else:
        res = b * (1 + o + sum((ni - 1) * si for ni, si in zip(n, s))) <= cap
    return {
        "case_id": case["case_id"],
        "stage_scope": "deferred_stage2_offline_discriminator_only",
        "mode": mode,
        "result": res,
    }


def eval_assess_v2(case: dict[str, Any]) -> dict[str, Any]:
    """T8 Eq. (11) scoped plan assessment with R-F5 strict unbound vs deferred separation."""
    inp = case["input"]
    stage = inp["stage"]
    scope_stages = set(inp.get("required_binding_stages", list(range(0, stage + 1))))
    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    deferred: list[str] = []
    hard_unbound_in_scope: list[str] = []
    deferred_stage3_in_scope: list[str] = []

    for atom in inp["atoms"]:
        key = atom["key"]
        due = atom["due_stage"]
        bstatus = atom.get("binding_status", "")
        prescriptions = atom["prescriptions"]
        observed = atom.get("observed", {"state": "unobserved"})

        known_sets: list[list[Any]] = []
        has_missing_pres = False
        for p in prescriptions:
            if not is_tagged(p) or p["state"] == "unobserved":
                has_missing_pres = True
            elif p["state"] == "present":
                known_sets.append(p["values"])

        if not known_sets or has_missing_pres:
            if due in scope_stages or atom.get("in_scope_binding", False):
                missing.append({"key": key, "reason": "missing_static_binding"})
                if bstatus.startswith("unbound_"):
                    hard_unbound_in_scope.append(key)
                elif bstatus == "deferred_stage3":
                    deferred_stage3_in_scope.append(key)

        inter: list[Any] | None = None
        if known_sets:
            cur = list(known_sets[0])
            for nxt in known_sets[1:]:
                cur = [v for v in cur if any(strict_equal(v, w) for w in nxt)]
            inter = cur
            if len(inter) == 0:
                conflicts.append({"key": key, "class": "M_static_plan", "reason": "incompatible_static_prescriptions"})

        if due > stage:
            deferred.append(key)
            continue

        if not is_tagged(observed) or observed["state"] == "unobserved":
            missing.append({"key": key, "reason": "missing_due_receipt"})
        elif inter is not None and not any(strict_equal(observed, v) for v in inter):
            conflicts.append({"key": key, "class": "M_field", "reason": "runtime_value_mismatch", "observed": observed})

    return make_return(
        case_id=case["case_id"],
        subject="T8 scoped assessment with R-F5 separation",
        stage=str(stage),
        clause="T8 Eq. (11) R-F5",
        cut=f"stage{stage}.assess",
        conflicts=conflicts,
        missing=missing,
        deferred=deferred,
        order_edges=inp.get("order_edges", []),
        details={
            "scope_stages": sorted(scope_stages),
            "hard_unbound_in_scope": sorted(hard_unbound_in_scope),
            "deferred_stage3_in_scope": sorted(deferred_stage3_in_scope),
        },
    )


def evaluate_route_records(
    unit_scores: dict[str, dict[str, Any]],
    unit_witnesses: dict[str, dict[str, Any]],
    expected_schema: dict[str, Any],
    *,
    scoring_errors: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Pure route-level qualification engine (resolves R1 / DEFECT-V1-02 + N1).

    Checks:
      1. All scheduled_units attempted with zero scoring errors (missing/error -> U).
      2. Cross-unit distinctness: 5 distinct supervisors, 5 distinct workers, and
         distinct protected NTFS member objects across all units.
      3. Exact per-unit record match on verdict, order_integrity, conflict_keys,
         missing_keys, first_conflict, and first_finding against expected_per_unit_records.
    """
    unit_ids = expected_schema["scheduled_units"]
    exp_records = expected_schema["expected_per_unit_records"]
    expected_verdicts = expected_schema["expected_unit_verdicts"]
    err_map = dict(scoring_errors or {})

    unattempted: list[str] = []
    seen_sup: set[str] = set()
    seen_wk: set[str] = set()
    seen_objs: dict[str, str] = {}
    cross_unit_conflicts: list[dict[str, Any]] = []
    control_records: dict[str, dict[str, Any]] = {}

    for uid in unit_ids:
        if uid in err_map:
            control_records[uid] = {"status": "U", "reason": "scoring_error", "detail": err_map[uid]}
            continue
        if uid not in unit_scores or uid not in unit_witnesses:
            unattempted.append(uid)
            control_records[uid] = {"status": "U", "reason": "unit_not_attempted"}
            continue
        sc = unit_scores[uid]
        wt = unit_witnesses[uid]

        sup_h = wt["instances_sha256"]["supervisor"]
        wk_h = wt["instances_sha256"]["worker"]
        if sup_h in seen_sup:
            cross_unit_conflicts.append({"key": f"cross_unit.supervisor_reuse.{uid}", "class": "M_integrity"})
        seen_sup.add(sup_h)
        if wk_h in seen_wk:
            cross_unit_conflicts.append({"key": f"cross_unit.worker_reuse.{uid}", "class": "M_integrity"})
        seen_wk.add(wk_h)
        for mname, obj_h in wt["inventory"]["member_objects_sha256"].items():
            if obj_h in seen_objs:
                cross_unit_conflicts.append(
                    {"key": f"cross_unit.object_reuse.{uid}.{mname}", "class": "M_integrity", "shared_with": seen_objs[obj_h]}
                )
            else:
                seen_objs[obj_h] = f"{uid}/{mname}"

        exp_r = exp_records[uid]
        obs_c = sorted(sc.get("conflict_keys", []))
        exp_c = sorted(exp_r["conflict_keys"])
        obs_m = sorted(sc.get("missing_keys", []))
        exp_m = sorted(exp_r["missing_keys"])
        fc_ok = strict_equal(sc.get("first_conflict"), exp_r["first_conflict"])
        ff_ok = strict_equal(sc.get("first_finding"), exp_r["first_finding"])
        oi_ok = strict_equal(sc.get("order_integrity"), exp_r["order_integrity"])
        v_ok = sc.get("verdict") == exp_r["verdict"]
        exact_ok = v_ok and oi_ok and obs_c == exp_c and obs_m == exp_m and fc_ok and ff_ok
        control_records[uid] = {
            "status": "P" if exact_ok else "M",
            "verdict": sc.get("verdict"),
            "expected_verdict": exp_r["verdict"],
            "unexpected_conflicts": sorted(set(obs_c) - set(exp_c)),
            "absent_required_conflicts": sorted(set(exp_c) - set(obs_c)),
            "missing_diff": sorted(set(obs_m) ^ set(exp_m)),
            "first_conflict_match": fc_ok,
            "first_finding_match": ff_ok,
            "order_integrity_match": oi_ok,
        }

    verdict_counts = dict(sorted(Counter(sc["verdict"] for sc in unit_scores.values()).items()))
    verdict_only_matches = {
        uid: (uid in unit_scores and uid not in err_map and unit_scores[uid]["verdict"] == exp_v)
        for uid, exp_v in expected_verdicts.items()
    }
    exact_record_matches = {uid: (control_records[uid]["status"] == "P") for uid in unit_ids}

    has_conflict = bool(cross_unit_conflicts) or any(r["status"] == "M" for r in control_records.values())
    has_missing = bool(unattempted) or bool(err_map) or any(r["status"] == "U" for r in control_records.values())
    route_verdict = "M" if has_conflict else "U" if has_missing else "P"

    return {
        "schema": "wp0047-stage1a-run-score/3",
        "candidate_revision": "r2",
        "scheduled_units": unit_ids,
        "completed_units": [uid for uid in unit_ids if uid in unit_scores and uid not in err_map],
        "unattempted_units": unattempted,
        "scoring_errors": err_map,
        "verdict_counts": verdict_counts,
        "expected_unit_verdicts": expected_verdicts,
        "observed_unit_verdicts": {uid: unit_scores[uid]["verdict"] for uid in unit_ids if uid in unit_scores},
        "per_unit_verdict_matches_expected": verdict_only_matches,
        "per_unit_exact_record_matches_expected": exact_record_matches,
        "control_records": control_records,
        "distinct_supervisors": len(seen_sup),
        "distinct_workers": len(seen_wk),
        "distinct_protected_ntfs_objects": len(seen_objs),
        "cross_unit_conflicts": cross_unit_conflicts,
        "stage1a_route_verdict": route_verdict,
        "route_qualified_stage1a": route_verdict == "P",
        "units": unit_scores,
        "witnesses": unit_witnesses,
    }


def eval_route_offline(case: dict[str, Any]) -> dict[str, Any]:
    """Offline route-level regression evaluator using the exact live qualification engine."""
    inp = case["input"]
    res = evaluate_route_records(
        inp["unit_scores"],
        inp["unit_witnesses"],
        inp["expected_schema"],
        scoring_errors=inp.get("scoring_errors"),
    )
    return {
        "case_id": case["case_id"],
        "stage": "1a",
        "clause": "T8/R-F2/R1 route qualification",
        "verdict": res["stage1a_route_verdict"],
        "route_qualified_stage1a": res["route_qualified_stage1a"],
        "unattempted_units": res["unattempted_units"],
        "distinct_supervisors": res["distinct_supervisors"],
        "distinct_workers": res["distinct_workers"],
        "distinct_protected_ntfs_objects": res["distinct_protected_ntfs_objects"],
        "cross_unit_conflict_keys": sorted(c["key"] for c in res["cross_unit_conflicts"]),
        "control_statuses": {k: v["status"] for k, v in sorted(res["control_records"].items())},
    }


def evaluate_offline_case(case: dict[str, Any]) -> dict[str, Any]:
    kind = case["kind"]
    if kind == "bridge_delta":
        return eval_bridge_delta_v2(case)
    if kind == "inventory":
        return eval_inventory_v2(case)
    if kind == "startup":
        return eval_startup_v2(case)
    if kind == "import_resolution":
        return eval_import_resolution_v2(case)
    if kind == "order_integrity":
        return eval_order_integrity_v2(case)
    if kind == "score_phase":
        return eval_score_phase_stage2_deferred(case)
    if kind == "tensor_layout":
        return eval_layout_stage2_deferred(case)
    if kind == "assess":
        return eval_assess_v2(case)
    if kind == "route_qualification":
        return eval_route_offline(case)
    raise ValueError(f"Unknown offline case kind: {kind!r}")


# =============================================================================
# PART 2: Live/Raw Independent Case-Blind Stage-1a Unit & Run Scorer
# =============================================================================

def _read_json(path: Path) -> Any:
    return json.loads(path.read_bytes().decode("utf-8"))


def _sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _call_order_ok(c: dict[str, Any]) -> bool:
    try:
        return bool(
            c["call"]
            <= c["returned"]
            <= c["assigned"]
            <= c["resumed"]
            <= c["image"]["at"]
            <= c["creation_continue"]
            <= c["exit"][1]
        )
    except (KeyError, TypeError):
        return False


def _expected_env_for_unit(
    arm_dir: Path,
    roots: dict[str, str],
    os_receipt: dict[str, Any],
) -> tuple[dict[str, str], dict[str, str]]:
    """Build exact concrete expected e_launch (33 keys) and e_child (32 keys) for an arm."""
    os_vals = os_receipt["os_passthrough_7"]
    sr = os_vals["SystemRoot"]
    expanded_path = expand_stage1a_path(sr)
    e_child: dict[str, str] = {}
    for k in OS_PASSTHROUGH_7:
        if k in os_vals and os_vals[k] is not None:
            e_child[k] = os_vals[k]
    e_child.update(
        {
            "PATH": expanded_path,
            "TEMP": str((arm_dir / "tmp").resolve()),
            "TMP": str((arm_dir / "tmp").resolve()),
            "HOME": str((arm_dir / "home").resolve()),
            "USERPROFILE": str((arm_dir / "home").resolve()),
            "HF_HOME": str((arm_dir / "hf").resolve()),
            "HF_MODULES_CACHE": str((arm_dir / "modules").resolve()),
            "CUDA_CACHE_PATH": str((arm_dir / "cuda").resolve()),
            "TORCH_HOME": str((arm_dir / "torch").resolve()),
            "TORCHINDUCTOR_CACHE_DIR": str((arm_dir / "inductor").resolve()),
            "XDG_CACHE_HOME": str((arm_dir / "xdg").resolve()),
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "HF_HUB_DISABLE_TELEMETRY": "1",
            "HF_HUB_DISABLE_XET": "1",
            "PIP_NO_INDEX": "1",
            "CUDA_DEVICE_ORDER": "PCI_BUS_ID",
            "CUDA_VISIBLE_DEVICES": "",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
            "PYTHONHASHSEED": "0",
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUNBUFFERED": "1",
            "SETUPTOOLS_USE_DISTUTILS": "stdlib",
        }
    )
    e_launch = dict(e_child)
    e_launch["__PYVENV_LAUNCHER__"] = str((Path(roots["@venv"]).resolve() / "Scripts" / "python.exe"))
    return e_launch, e_child


def score_unit(
    arm_dir: Path,
    *,
    roots: dict[str, str],
    expected_schema: dict[str, Any],
    preflight: dict[str, Any],
    os_receipt: dict[str, Any],
    source_manifest: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Independently score ONE committed unit directory (case-identity-blind!)."""
    conflicts: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []

    req = _read_json(arm_dir / "unit-request.json")
    unit_id = req["unit_id"]
    expected_members = list(expected_schema["expected_members_per_unit"])
    expected_payload_sha256 = hashlib.sha256(bytes.fromhex(req["payload_hex"])).hexdigest()

    # 0. Verify raw-commitments.json integrity BEFORE trusting any raw artifact
    raw_comm_path = arm_dir / "raw-commitments.json"
    if not raw_comm_path.is_file():
        missing.append({"key": "raw.commitments", "reason": "raw_commitments_missing"})
    else:
        raw_comm = _read_json(raw_comm_path)
        for rel, want_sha in sorted(raw_comm.items()):
            fp = arm_dir / rel
            if not fp.is_file():
                conflicts.append({"key": f"raw.commitment:{rel}", "class": "M_integrity", "reason": "committed_raw_file_missing"})
            else:
                got_sha = _sha256_file(fp)
                if got_sha != want_sha:
                    conflicts.append({"key": f"raw.commitment:{rel}", "class": "M_integrity", "reason": "committed_raw_file_altered"})

    # Load raw ledgers
    outer = _read_json(arm_dir / "supervisor-call.json")
    child = _read_json(arm_dir / "child-call.json")
    sp = _read_json(arm_dir / "supervisor.json")
    wk = _read_json(arm_dir / "worker.json")
    sup_held = _read_json(arm_dir / "supervisor-held.json")
    sup_rel_path = arm_dir / "supervisor-release.json"
    sup_rel = _read_json(sup_rel_path) if sup_rel_path.is_file() else None
    scorer_raw = _read_json(arm_dir / "scorer.json")
    scorer_held = _read_json(arm_dir / "scorer-held.json")

    # 1. Ordinary non-admin medium token check across ALL THREE processes
    ordinary_want = {"integrity_rid": 8192, "elevated": 0, "effective_admin": False}
    for role_k, tok in (
        ("token.recorder", scorer_raw.get("outer_token")),
        ("token.supervisor", sp.get("token")),
        ("token.worker", wk.get("token")),
    ):
        if tok is None:
            missing.append({"key": role_k, "reason": "token_unobserved"})
        elif not strict_equal(tok, ordinary_want):
            conflicts.append({"key": role_k, "class": "M_integrity", "reason": "non_ordinary_token", "observed": tok})

    # 1b. Process 2 supervisor OS-7 passthrough verification
    sup_os7 = sp.get("supervisor_os_7")
    if not isinstance(sup_os7, dict):
        missing.append({"key": "supervisor_env.os7", "reason": "supervisor_os7_unobserved"})
    else:
        for k in OS_PASSTHROUGH_7:
            want_v = os_receipt["os_passthrough_7"].get(k)
            if k not in sup_os7:
                missing.append({"key": f"supervisor_env.{k}", "reason": "supervisor_os_key_unobserved"})
            elif sup_os7[k] != want_v:
                conflicts.append({"key": f"supervisor_env.{k}", "class": "M_field", "reason": "supervisor_os_passthrough_drift"})

    # 2. Creation join, R2 FILETIME birth bracket, R3 suspend_count, debug scope, image pin, JobObject 512 MiB cap, QPC order
    base_exe = Path(roots["@base"]).resolve() / "python.exe"
    base_sha = expected_schema["static_pins"]["base_python_sha256"]
    init_img_obj = scorer_raw.get("initial_image_object")

    for edge_name, call_rec, expected_self, expected_caller in (
        ("outer", outer, sp.get("instance"), outer.get("caller")),
        ("worker", child, wk.get("instance"), outer.get("returned_instance")),
    ):
        img = call_rec.get("image")
        if not isinstance(img, dict):
            missing.append({"key": f"creation.{edge_name}.image", "reason": "create_process_debug_event_missing"})
            continue
        if call_rec.get("caller") != call_rec.get("caller_after") or call_rec.get("caller_tid") != call_rec.get("caller_tid_after") or call_rec.get("caller") != expected_caller:
            conflicts.append({"key": f"creation.{edge_name}.caller", "class": "M_integrity", "reason": "caller_instance_or_tid_mismatch"})
        if not img.get("returned_same_object"):
            conflicts.append({"key": f"creation.{edge_name}.same_object", "class": "M_integrity", "reason": "CompareObjectHandles_false"})
        if call_rec.get("returned_instance") != img.get("event_instance") or call_rec.get("returned_instance") != expected_self:
            conflicts.append({"key": f"creation.{edge_name}.child_join", "class": "M_integrity", "reason": "returned_event_self_instance_mismatch"})
        if call_rec.get("child_tid") != img.get("event_tid"):
            conflicts.append({"key": f"creation.{edge_name}.tid_join", "class": "M_integrity", "reason": "child_tid_mismatch"})
        if (
            img.get("sha256") != base_sha
            or Path(img.get("image_path", "")).resolve() != base_exe
            or img.get("object") != init_img_obj
            or img.get("n_links") != 1
        ):
            conflicts.append({"key": f"creation.{edge_name}.image", "class": "M_integrity", "reason": "image_pin_or_object_mismatch"})
        if call_rec.get("flags") != DIRECT_LAUNCH_FLAGS or call_rec.get("inherit_handles") is not False or call_rec.get("exit", [None])[0] != 0:
            conflicts.append({"key": f"creation.{edge_name}.flags", "class": "M_field", "reason": "creation_flags_inherit_or_exit_mismatch"})
        # R3: ResumeThread previous suspend count
        susp = call_rec.get("resume_previous_suspend_count")
        if susp is None:
            missing.append({"key": f"creation.{edge_name}.suspend_count", "reason": "resume_previous_suspend_count_unobserved"})
        elif susp != 1:
            conflicts.append({"key": f"creation.{edge_name}.suspend_count", "class": "M_integrity", "reason": "resume_suspend_count_not_1", "observed": susp})
        # Debug scope
        ev_pids = call_rec.get("debug_event_pids")
        if ev_pids is None:
            ev_pids = [e[1] for e in call_rec.get("events", [])]
        c_ev = call_rec.get("create_events")
        if c_ev is None:
            c_ev = sum(1 for e in call_rec.get("events", []) if e[0] == 3)
        if c_ev != 1 or not ev_pids or any(p != call_rec.get("child_pid") for p in ev_pids):
            conflicts.append({"key": f"creation.{edge_name}.debug_scope", "class": "M_integrity", "reason": "debug_event_scope_violation"})
        # R2: same-clock FILETIME birth bracket
        c_ft = call_rec.get("call_filetime")
        r_ft = call_rec.get("returned_filetime")
        if c_ft is None or r_ft is None:
            missing.append({"key": f"creation.{edge_name}.birth_bracket", "reason": "filetime_birth_bracket_unobserved"})
        else:
            birth_ft = call_rec["returned_instance"][1]
            if not (c_ft <= birth_ft <= r_ft):
                conflicts.append({"key": f"creation.{edge_name}.birth_bracket", "class": "M_integrity", "reason": "filetime_birth_outside_call"})
        if (
            call_rec.get("policy") != STAGE1A_JOB_FLAGS
            or call_rec.get("job_commit_limit_bytes") != STAGE1A_JOB_COMMIT_BYTES
            or not img.get("member")
            or int(call_rec.get("peak_job_commit_bytes", STAGE1A_JOB_COMMIT_BYTES + 1)) > STAGE1A_JOB_COMMIT_BYTES
        ):
            conflicts.append({"key": f"job.{edge_name}", "class": "M_field", "reason": "job_policy_commit_or_membership_mismatch"})

    if outer.get("returned_instance") != sp.get("instance") or child.get("caller") != sp.get("instance"):
        conflicts.append({"key": "creation.supervisor_join", "class": "M_integrity", "reason": "supervisor_edge_broken"})

    if not _call_order_ok(outer):
        conflicts.append({"key": "order.outer_call", "class": "M_integrity", "reason": "outer_qpc_order_violated"})
    if not _call_order_ok(child):
        conflicts.append({"key": "order.worker_call", "class": "M_integrity", "reason": "worker_qpc_order_violated"})
    if not (
        outer["creation_continue"] <= sp["snapshot"]["startup_cut_ns"] <= child["call"]
        and child["creation_continue"] <= wk["startup_cut_ns"] <= child["exit"][1]
        and child["exit"][1] <= sp["signed_ns"] <= scorer_held["pulled_ns"] <= outer["exit"][1]
    ):
        conflicts.append({"key": "order.handoff_chain", "class": "M_integrity", "reason": "cross_process_qpc_order_violated"})

    # Check OS-level passive LOAD_DLL_DEBUG_EVENT origins on worker (N2 hygiene-safe!)
    dll_norm_list: list[str | None] = [sanitize_public_path(p) for p in scorer_raw.get("worker_loaded_dlls_normalized", [])]
    for idx, dpath in enumerate(dll_norm_list):
        if dpath is None:
            continue
        bname = dpath.rsplit("/", 1)[-1]
        if not dpath.startswith(ALLOWED_STAGE1A_DLL_PREFIXES) or FORBIDDEN_DLL_RE.match(bname):
            conflicts.append({"key": f"dll.{idx}.{bname}", "class": "M_field", "reason": "disallowed_stage1a_dll_origin", "observed": dpath})

    # 3. Closed inventory & per-member continuous handle custody (R-F2: M_chk = I_r intersect E_r!)
    receipt = sp.get("receipt", {})
    key_bytes = (arm_dir / "key.bin").read_bytes() if (arm_dir / "key.bin").is_file() else None
    if key_bytes is None or "mac" not in sp:
        missing.append({"key": "inventory.hmac_auth", "reason": "hmac_key_or_mac_missing"})
        hmac_ok = False
    else:
        calc_mac = hmac.digest(key_bytes, canonical_encode(receipt), "sha256")
        hmac_ok = hmac.compare_digest(calc_mac, bytes.fromhex(sp["mac"])) and bool(scorer_raw.get("authentic"))
        if not hmac_ok or receipt.get("unit_id") != unit_id or receipt.get("supervisor_instance") != sp.get("instance") or receipt.get("worker_instance") != child.get("returned_instance"):
            conflicts.append({"key": "inventory.hmac_auth", "class": "M_integrity", "reason": "hmac_or_receipt_origin_mismatch"})

    sealed_keys = receipt.get("sealed_keys")
    read_keys = scorer_raw.get("read_keys")
    if not isinstance(sealed_keys, list):
        missing.append({"key": "inventory.sealed_keys", "reason": "sealed_keys_unobserved"})
    else:
        ce, ci = Counter(expected_members), Counter(sealed_keys)
        for k in sorted(ce):
            if ce[k] > ci[k]:
                conflicts.append({"key": f"inventory.omit:{k}", "class": "M_field", "reason": "expected_member_omitted_from_sealed"})
        for k in sorted(ci):
            if ci[k] > ce[k]:
                conflicts.append({"key": f"inventory.extra:{k}", "class": "M_field", "reason": "unexpected_member_in_sealed"})

    if not isinstance(read_keys, list):
        missing.append({"key": "inventory.read_keys", "reason": "read_keys_unobserved"})
    elif isinstance(sealed_keys, list):
        ci, cr = Counter(sealed_keys), Counter(read_keys)
        for k in sorted(ci):
            if ci[k] > cr[k]:
                conflicts.append({"key": f"inventory.read.missing:{k}", "class": "M_field", "reason": "sealed_member_missing_from_read"})
        for k in sorted(cr):
            if cr[k] > ci[k]:
                conflicts.append({"key": f"inventory.read.extra:{k}", "class": "M_field", "reason": "unexpected_member_in_read"})

    # R-F2: scope member custody strictly to M_chk = I_r intersect E_r
    member_scope = [k for k in dict.fromkeys(sealed_keys or []) if k in set(expected_members)]
    seen_phys: dict[str, str] = {}
    verified_member_objects: dict[str, list[int]] = {}
    verified_member_sha256: dict[str, str] = {}
    scorer_write_probes = scorer_raw.get("write_probes") or {}

    for mname in member_scope:
        wm = wk.get("members", {}).get(mname)
        sm = sup_held.get("members", {}).get(mname)
        rm = receipt.get("members", {}).get(mname)
        sv = sp.get("views", {}).get(mname)
        sh = scorer_held.get("members", {}).get(mname)
        sf = scorer_raw.get("fresh_reads", {}).get(mname)
        sg = scorer_raw.get("end_guards", {}).get(mname)
        if not all(isinstance(x, dict) for x in (wm, sm, rm, sv, sh, sf, sg)) or not isinstance(sup_rel, dict):
            missing.append({"key": f"member.{mname}.record", "reason": "incomplete_member_custody_chain"})
            continue

        if not (
            wm["requested_access"] == (GENERIC_READ | GENERIC_WRITE)
            and wm["share"] == FILE_SHARE_READ
            and wm["disposition"] == CREATE_NEW
            and wm["inherit"] is False
            and wm.get("flushed") is True
            and wm["duplicated_access"] == GENERIC_READ
            and wm.get("view_share_mode") == FILE_SHARE_READ
            and sm["desired"] == GENERIC_READ
            and sh["desired"] == GENERIC_READ
            and wm["n_links"] == 1
        ):
            conflicts.append({"key": f"member.{mname}.writer_open", "class": "M_field", "reason": "writer_or_duplicate_access_policy_mismatch"})

        # R4: scorer-side passive write-open probe (while pulled views are held) must return 32
        wp = scorer_write_probes.get(mname)
        if not isinstance(wp, dict) or wp.get("error") is None:
            missing.append({"key": f"member.{mname}.write_denied", "reason": "scorer_write_probe_unobserved"})
        elif wp.get("error") != ERROR_SHARING_VIOLATION:
            conflicts.append({"key": f"member.{mname}.write_denied", "class": "M_integrity", "reason": "scorer_write_probe_not_sharing_violation", "observed": wp.get("error")})
        # Process-2 write probe check when recorded in receipt
        if "write_probe_error" in rm and rm.get("write_probe_error") != ERROR_SHARING_VIOLATION:
            conflicts.append({"key": f"member.{mname}.supervisor_write_denied", "class": "M_integrity", "reason": "supervisor_write_probe_not_sharing_violation", "observed": rm.get("write_probe_error")})

        if not (
            wm["created_ns"]
            <= wm["written_ns"]
            <= wm["bridge_opened_ns"]
            < wm["closed_ns"]
            <= wm["duplicated_ns"]
            < wm["bridge_closed_ns"]
            <= sm["pulled_ns"]
            < child["exit"][1]
        ):
            conflicts.append({"key": f"member.{mname}.writer_order", "class": "M_integrity", "reason": "writer_to_supervisor_handle_gap"})

        if not (
            sm["pulled_ns"] < sp["signed_ns"] <= sh["pulled_ns"] <= sf["open_ns"] <= sf["close_ns"] <= sup_rel["released_ns"] < outer["exit"][1]
            and sm["pulled_ft"] <= sf["open_ft"] <= sf["close_ft"] <= sup_rel["released_ft"] <= outer["exit_ft"]
        ):
            conflicts.append({"key": f"member.{mname}.handoff_order", "class": "M_integrity", "reason": "supervisor_to_scorer_handle_gap"})

        if not (
            sf["share_mode"] == FILE_SHARE_READ
            and sf["requested_access"] == GENERIC_READ
            and sf["filesystem"] == "NTFS"
            and sf["n_links"] == 1
            and sf["eof"] is True
        ):
            conflicts.append({"key": f"member.{mname}.scorer_open", "class": "M_field", "reason": "scorer_fresh_open_policy_mismatch"})

        obj_chain = [
            wm["created_object"],
            wm["view_object"],
            sm["object"],
            sv["object"],
            rm["object"],
            sh["object"],
            sg["object"],
            sf["object"],
        ]
        if any(o != obj_chain[0] for o in obj_chain):
            conflicts.append({"key": f"member.{mname}.object_chain", "class": "M_integrity", "reason": "ntfs_object_identity_drift"})

        direct_disk_sha = _sha256_file(arm_dir / "members" / mname)
        if not (wm["sha256"] == rm["sha256"] == sf["sha256"] == direct_disk_sha and wm["size"] == rm["size"] == sf["size"]):
            conflicts.append({"key": f"member.{mname}.digest_chain", "class": "M_integrity", "reason": "member_sha256_or_size_mismatch"})

        if mname == "rehearsal-payload.bin" and direct_disk_sha != expected_payload_sha256:
            conflicts.append({"key": "member.rehearsal-payload.bin.content", "class": "M_field", "reason": "payload_digest_mismatch"})

        pkey = json.dumps(obj_chain[0])
        if pkey in seen_phys:
            conflicts.append({"key": f"member.{mname}.physical_uniqueness", "class": "M_integrity", "reason": f"shared_object_with:{seen_phys[pkey]}"})
        else:
            seen_phys[pkey] = mname
        verified_member_objects[mname] = obj_chain[0]
        verified_member_sha256[mname] = direct_disk_sha

    # 4. Read protected original cut1a-startup.json directly and score command, 33/32 env, 18 flags, resolution, meta_path, path_hooks
    startup_path = arm_dir / "members" / "cut1a-startup.json"
    startup_doc = _read_json(startup_path) if startup_path.is_file() else None
    orig_compat: dict[str, str] = {}
    if startup_doc is None:
        missing.append({"key": "member.cut1a-startup.json.content", "reason": "startup_original_missing"})
    else:
        cmd = startup_doc["command"]
        exp_orig_argv = expected_schema["expected_worker_orig_argv"]
        if not strict_equal(cmd["orig_argv"], exp_orig_argv):
            conflicts.append({"key": "command.orig_argv", "class": "M_field", "reason": "orig_argv_mismatch", "expected": exp_orig_argv, "observed": cmd["orig_argv"]})
        if cmd["cwd"] != "@arm":
            conflicts.append({"key": "command.cwd", "class": "M_field", "reason": "cwd_mismatch", "observed": cmd["cwd"]})
        want_worker_sha = source_manifest["files"]["stage1a_worker.py"]["sha256"]
        if cmd["script_path"] != "@source/stage1a_worker.py" or cmd["script_sha256"] != want_worker_sha:
            conflicts.append({"key": "command.script", "class": "M_integrity", "reason": "worker_script_pin_mismatch"})

        exp_launch_env, exp_child_env = _expected_env_for_unit(arm_dir, roots, os_receipt)
        obs_launch_env = child.get("environment", {})
        for k, want_v in sorted(exp_launch_env.items()):
            if k not in obs_launch_env:
                conflicts.append({"key": f"e_launch.{k}", "class": "M_field", "reason": "launch_env_key_missing"})
            elif obs_launch_env[k] != want_v:
                conflicts.append({"key": f"e_launch.{k}", "class": "M_field", "reason": "launch_env_value_mismatch"})
        for extra_k in sorted(set(obs_launch_env) - set(exp_launch_env)):
            conflicts.append({"key": f"e_launch.{extra_k}", "class": "M_field", "reason": "unlisted_launch_env_key_violates_closure"})

        obs_raw_child = startup_doc["environment"]["win32_raw_env"]
        obs_upper_child = startup_doc["environment"]["os_environ_raw"]
        for k, want_v in sorted(exp_child_env.items()):
            if k not in obs_raw_child:
                conflicts.append({"key": f"e_child.{k}", "class": "M_field", "reason": "child_env_key_missing"})
            elif obs_raw_child[k] != want_v:
                conflicts.append({"key": f"e_child.{k}", "class": "M_field", "reason": "child_env_value_mismatch"})
            uk = k.upper()
            if uk not in obs_upper_child or obs_upper_child[uk] != want_v:
                conflicts.append({"key": f"e_child.upper.{uk}", "class": "M_field", "reason": "child_os_environ_upper_mismatch"})
        for extra_k in sorted(set(obs_raw_child) - set(exp_child_env)):
            conflicts.append({"key": f"e_child.{extra_k}", "class": "M_field", "reason": "unlisted_child_env_key_violates_closure"})
        exp_upper_keys = {k.upper() for k in exp_child_env}
        for extra_uk in sorted(set(obs_upper_child) - exp_upper_keys):
            conflicts.append({"key": f"e_child.upper.{extra_uk}", "class": "M_field", "reason": "unlisted_child_os_environ_key"})

        # N6: Non-waiving compatibility diagnostic against original WP-0046 register-r2 rows
        orig_compat["cpu.env.closed_allowlist_31"] = "P" if ("SETUPTOOLS_USE_DISTUTILS" not in obs_raw_child and len(obs_raw_child) == 31) else "M"
        orig_compat["cpu.env.PATH"] = "P" if obs_raw_child.get("PATH") == "%SystemRoot%/System32;%SystemRoot%" else "M"

        for sent in expected_schema["forbidden_absent_env_sentinels_13"]:
            if sent in obs_raw_child or sent.upper() in obs_upper_child:
                conflicts.append({"key": f"e_child.forbidden_sentinel.{sent}", "class": "M_field", "reason": "forbidden_sentinel_present_in_child"})

        exp_flags = expected_schema["derived_sys_flags_18"]
        flags_block = startup_doc.get("sys_flags")
        if not isinstance(flags_block, dict) or flags_block.get("state") == "unobserved":
            for fk in sorted(exp_flags):
                missing.append({"key": f"flags.{fk}", "reason": "flags_block_unobserved"})
        else:
            obs_fvals = flags_block.get("values", {})
            for fk, exp_fv in sorted(exp_flags.items()):
                if fk not in obs_fvals:
                    missing.append({"key": f"flags.{fk}", "reason": "flag_field_unobserved"})
                elif not strict_equal(obs_fvals[fk], exp_fv):
                    conflicts.append({"key": f"flags.{fk}", "class": "M_field", "reason": "flag_mismatch", "expected": exp_fv, "observed": obs_fvals[fk]})

        res = startup_doc["resolution"]
        for rk, rwant in (
            ("executable", "@venv/Scripts/python.exe"),
            ("_base_executable", "@base/python.exe"),
            ("prefix", "@venv"),
            ("exec_prefix", "@venv"),
            ("base_prefix", "@base"),
            ("base_exec_prefix", "@base"),
            ("site_loaded", True),
            ("enable_user_site", False),
        ):
            if not strict_equal(res.get(rk), rwant):
                conflicts.append({"key": f"resolution.{rk}", "class": "M_field", "reason": "resolution_mismatch", "expected": rwant, "observed": res.get(rk)})

        exp_sp = expected_schema["expected_sys_path_6"]
        obs_sp = res.get("sys_path", [])
        for idx, want_p in enumerate(exp_sp):
            if idx >= len(obs_sp):
                conflicts.append({"key": f"sys_path.{idx}", "class": "M_field", "reason": "sys_path_entry_missing", "expected": want_p})
            elif obs_sp[idx] != want_p:
                conflicts.append({"key": f"sys_path.{idx}", "class": "M_field", "reason": "sys_path_entry_mismatch", "expected": want_p, "observed": obs_sp[idx]})
        for idx in range(len(exp_sp), len(obs_sp)):
            conflicts.append({"key": f"sys_path.extra.{idx}", "class": "M_field", "reason": "unexpected_sys_path_entry", "observed": obs_sp[idx]})

        exp_mp = expected_schema["expected_meta_path_3"]
        obs_mp = startup_doc.get("meta_path_initial", [])
        if len(obs_mp) != len(exp_mp):
            conflicts.append({"key": "meta_path.length", "class": "M_field", "reason": "meta_path_length_mismatch", "expected": len(exp_mp), "observed": len(obs_mp)})
        for idx, want_f in enumerate(exp_mp):
            if idx < len(obs_mp) and obs_mp[idx] != want_f:
                conflicts.append({"key": f"meta_path.{idx}", "class": "M_field", "reason": "meta_path_finder_mismatch", "expected": want_f, "observed": obs_mp[idx]})
        for idx in range(len(exp_mp), len(obs_mp)):
            conflicts.append({"key": f"meta_path.extra.{idx}", "class": "M_field", "reason": "unexpected_meta_path_finder", "observed": obs_mp[idx]})

        # R5: path_hooks_initial check
        exp_ph = expected_schema["expected_path_hooks_2"]
        obs_ph = startup_doc.get("path_hooks_initial")
        if not isinstance(obs_ph, list):
            missing.append({"key": "path_hooks", "reason": "path_hooks_unobserved"})
        else:
            if len(obs_ph) != len(exp_ph):
                conflicts.append({"key": "path_hooks.length", "class": "M_field", "reason": "path_hooks_length_mismatch", "expected": len(exp_ph), "observed": len(obs_ph)})
            for idx, want_h in enumerate(exp_ph):
                if idx < len(obs_ph) and obs_ph[idx] != want_h:
                    conflicts.append({"key": f"path_hooks.{idx}", "class": "M_field", "reason": "path_hook_mismatch", "expected": want_h, "observed": obs_ph[idx]})
            for idx in range(len(exp_ph), len(obs_ph)):
                conflicts.append({"key": f"path_hooks.extra.{idx}", "class": "M_field", "reason": "unexpected_path_hook", "observed": obs_ph[idx]})

        for mname, mrec in sorted(startup_doc.get("modules_initial", {}).items()):
            mroot = mrec.get("origin_root")
            if mroot not in ALLOWED_STAGE1A_MODULE_ROOTS and mroot != ALLOWED_STDLIB_SYNTHETIC_ALIASES.get(mname):
                conflicts.append({"key": f"module.{mname}.origin", "class": "M_field", "reason": "disallowed_initial_module_origin", "observed_root": mroot})
        for fm, loaded in sorted(startup_doc.get("forbidden_loaded_initial", {}).items()):
            if loaded:
                conflicts.append({"key": f"forbidden_module.{fm}", "class": "M_field", "reason": "forbidden_module_loaded_at_startup"})

    # 5. Read protected original cut1a-metadata.json directly and score R-F6 per-origin atoms
    meta_path = arm_dir / "members" / "cut1a-metadata.json"
    meta_doc = _read_json(meta_path) if meta_path.is_file() else None
    if meta_doc is None:
        missing.append({"key": "member.cut1a-metadata.json.content", "reason": "metadata_original_missing"})
    else:
        exp_dists = expected_schema["static_pins"]["closed_33_distributions_pep503"]
        obs_dists = meta_doc.get("distributions", {})
        for dname, dver in sorted(exp_dists.items()):
            if dname not in obs_dists:
                conflicts.append({"key": f"dist.{dname}", "class": "M_field", "reason": "expected_distribution_missing", "expected": dver})
            else:
                drec = obs_dists[dname]
                if drec.get("version") != dver:
                    conflicts.append({"key": f"dist.{dname}", "class": "M_field", "reason": "distribution_version_mismatch", "expected": dver, "observed": drec.get("version")})
                if drec.get("origin_root") != "@venv/Lib/site-packages":
                    conflicts.append({"key": f"dist.{dname}.origin", "class": "M_field", "reason": "distribution_wrong_origin_root", "observed": drec.get("origin_root")})
        for extra_d in sorted(set(obs_dists) - set(exp_dists)):
            conflicts.append({"key": f"dist.{extra_d}", "class": "M_field", "reason": "unexpected_extra_distribution"})
        for dup in meta_doc.get("duplicate_distributions", []):
            conflicts.append({"key": f"dist.duplicate.{dup.get('normalized_name')}", "class": "M_field", "reason": "duplicate_distribution_visible"})

        for fspec in ("flash_attn", "triton", "xformers"):
            srec = meta_doc.get("forbidden_specs", {}).get(fspec)
            if not isinstance(srec, dict):
                missing.append({"key": f"forbidden_spec.{fspec}", "reason": "forbidden_spec_unobserved"})
            elif srec.get("state") != "absent":
                conflicts.append({"key": f"forbidden_spec.{fspec}", "class": "M_field", "reason": "forbidden_spec_present", "observed": srec})

        for cspec in ("sitecustomize", "usercustomize"):
            crec = meta_doc.get("customize_specs", {}).get(cspec)
            if not isinstance(crec, dict):
                missing.append({"key": f"customize_spec.{cspec}", "reason": "customize_spec_unobserved"})
            elif crec.get("state") != "absent":
                conflicts.append({"key": f"customize_spec.{cspec}", "class": "M_field", "reason": "customize_module_present", "observed": crec})

        for rel, want_sha in sorted(expected_schema["static_pins"]["runtime_5_sha256"].items()):
            rrec = meta_doc.get("runtime_files_5", {}).get(rel)
            if not isinstance(rrec, dict) or rrec.get("state") != "present":
                conflicts.append({"key": f"runtime_file.{rel}", "class": "M_field", "reason": "runtime_file_absent"})
            elif rrec.get("sha256") != want_sha:
                conflicts.append({"key": f"runtime_file.{rel}", "class": "M_field", "reason": "runtime_file_sha256_mismatch"})

        cfg = meta_doc.get("pyvenv_cfg", {})
        want_cfg = expected_schema["static_pins"]["pyvenv_cfg"]
        if (
            cfg.get("state") != "present"
            or cfg.get("sha256") != want_cfg["sha256"]
            or cfg.get("bytes") != want_cfg["bytes"]
            or cfg.get("include_system_site_packages") != "false"
            or cfg.get("version") != "3.12.10"
        ):
            conflicts.append({"key": "venv.pyvenv_cfg", "class": "M_field", "reason": "pyvenv_cfg_pin_or_semantic_mismatch"})

        want_pth = expected_schema["static_pins"]["venv_pth_inventory"]
        if not strict_equal(meta_doc.get("venv_pth_files"), want_pth):
            conflicts.append({"key": "venv.pth_inventory", "class": "M_field", "reason": "venv_pth_inventory_mismatch"})
        if meta_doc.get("base_pth_files") != {}:
            conflicts.append({"key": "base.pth_inventory", "class": "M_field", "reason": "unexpected_base_pth_files"})
        if not strict_equal(meta_doc.get("base_site_packages_dists"), expected_schema["static_pins"]["base_site_packages_dists"]):
            conflicts.append({"key": "base_site.inventory", "class": "M_field", "reason": "base_site_packages_dists_mismatch"})

        for mname, mrec in sorted(meta_doc.get("modules_post_metadata", {}).items()):
            mroot = mrec.get("origin_root")
            if mroot not in ALLOWED_STAGE1A_MODULE_ROOTS and mroot != ALLOWED_STDLIB_SYNTHETIC_ALIASES.get(mname):
                conflicts.append({"key": f"module.post.{mname}.origin", "class": "M_field", "reason": "disallowed_post_metadata_module_origin", "observed_root": mroot})
        for fm, loaded in sorted(meta_doc.get("forbidden_loaded_post_metadata", {}).items()):
            if loaded:
                conflicts.append({"key": f"forbidden_module.post.{fm}", "class": "M_field", "reason": "forbidden_module_loaded_post_metadata"})

    # 6. Join static preflight status (including N5 model_revision_witness)
    if not preflight.get("all_static_pins_matched"):
        for fk in preflight.get("failed_static_keys", []):
            conflicts.append({"key": f"preflight.{fk}", "class": "M_field", "reason": "static_preflight_pin_mismatch"})
    mrev = preflight.get("model_revision_witness")
    if not isinstance(mrev, dict):
        missing.append({"key": "preflight.static.model_revision", "reason": "model_revision_witness_unobserved"})
    elif not mrev.get("matches_pin") or mrev.get("distinct_revisions") != [expected_schema["static_pins"]["pinned_model_revision"]]:
        conflicts.append({"key": "preflight.static.model_revision", "class": "M_field", "reason": "model_revision_witness_mismatch"})

    score_rec = make_return(
        case_id=unit_id,
        subject=f"WP-0047 Stage 1a (r2) cold unit {unit_id}",
        stage="1a",
        clause="T2a/T3/T3a/T4/T8 Stage-1a pure-stdlib direct-stock",
        cut="stage1a.unit_complete_pre_torch",
        conflicts=conflicts,
        missing=missing,
        deferred=expected_schema["deferred_outside_stage1a_summary"],
        order_edges=STAGE1A_UNIT_ORDER_EDGES,
        details={
            "unit_id": unit_id,
            "control_kind_audit_only_not_scored": req.get("control_kind"),
            "original_register_compatibility": orig_compat,
            "sealed_members": sealed_keys,
            "read_members": read_keys,
            "member_scope_M_chk": member_scope,
            "worker_modules_initial_count": startup_doc["modules_initial_count"] if startup_doc else None,
            "worker_modules_post_metadata_count": meta_doc["modules_post_metadata_count"] if meta_doc else None,
            "worker_distributions_count": meta_doc["distributions_count"] if meta_doc else None,
            "worker_loaded_dll_count": len(dll_norm_list),
            "torch_imported": meta_doc["torch_imported"] if meta_doc else None,
            "distutils_hack_imported": meta_doc["distutils_hack_imported"] if meta_doc else None,
        },
    )

    # 7. Build public-safe normalized unit witness (ZERO host paths, ZERO raw originals, ZERO HMAC keys!)
    t0 = outer["call"]
    witness = {
        "schema": "wp0047-stage1a-unit-witness/3",
        "candidate_revision": "r2",
        "unit_id": unit_id,
        "verdict": score_rec["verdict"],
        "order_integrity": score_rec["order_integrity"],
        "conflict_keys": score_rec["conflict_keys"],
        "missing_keys": score_rec["missing_keys"],
        "first_conflict": score_rec["first_conflict"],
        "first_finding": score_rec["first_finding"],
        "original_register_compatibility": orig_compat,
        "raw_commitments_sha256": _sha256_file(raw_comm_path) if raw_comm_path.is_file() else None,
        "tokens": {
            "recorder": scorer_raw.get("outer_token"),
            "supervisor": sp.get("token"),
            "worker": wk.get("token"),
        },
        "instances_sha256": {
            "recorder": canonical_sha256(outer["caller"]),
            "supervisor": canonical_sha256(sp["instance"]),
            "worker": canonical_sha256(wk["instance"]),
        },
        "outer_to_supervisor": {
            "clock": outer.get("clock"),
            "returned_same_object": outer["image"]["returned_same_object"],
            "image_sha256": outer["image"]["sha256"],
            "resume_previous_suspend_count": outer.get("resume_previous_suspend_count"),
            "create_events": outer.get("create_events"),
            "call_brackets_birth_ft": bool(
                outer.get("call_filetime") is not None
                and outer.get("returned_filetime") is not None
                and outer["call_filetime"] <= outer["returned_instance"][1] <= outer["returned_filetime"]
            ),
            "job_policy": outer["policy"],
            "job_commit_limit_bytes": outer["job_commit_limit_bytes"],
            "peak_job_commit_bytes": outer.get("peak_job_commit_bytes"),
            "job_member": outer["image"]["member"],
            "job_total_processes": outer.get("job_total_processes"),
            "creation_flags": outer["flags"],
            "inherit_handles": outer["inherit_handles"],
            "exit": outer["exit"][0],
            "qpc_delta_ns": {
                k: outer[k] - t0 for k in ("call", "returned", "assigned", "resumed", "creation_continue")
            } | {"create_event": outer["image"]["at"] - t0, "exit": outer["exit"][1] - t0},
        },
        "supervisor_to_worker": {
            "clock": child.get("clock"),
            "returned_same_object": child["image"]["returned_same_object"],
            "image_sha256": child["image"]["sha256"],
            "resume_previous_suspend_count": child.get("resume_previous_suspend_count"),
            "create_events": child.get("create_events"),
            "call_brackets_birth_ft": bool(
                child.get("call_filetime") is not None
                and child.get("returned_filetime") is not None
                and child["call_filetime"] <= child["returned_instance"][1] <= child["returned_filetime"]
            ),
            "job_policy": child["policy"],
            "job_commit_limit_bytes": child["job_commit_limit_bytes"],
            "peak_job_commit_bytes": child.get("peak_job_commit_bytes"),
            "job_member": child["image"]["member"],
            "job_total_processes": child.get("job_total_processes"),
            "creation_flags": child["flags"],
            "inherit_handles": child["inherit_handles"],
            "exit": child["exit"][0],
            "loaded_dlls_normalized": dll_norm_list,
            "qpc_delta_ns": {
                k: child[k] - t0 for k in ("call", "returned", "assigned", "resumed", "creation_continue")
            } | {"create_event": child["image"]["at"] - t0, "exit": child["exit"][1] - t0},
        },
        "startup_summary": {
            "orig_argv": startup_doc["command"]["orig_argv"] if startup_doc else None,
            "sys_flags": startup_doc["sys_flags"] if startup_doc else None,
            "resolution": startup_doc["resolution"] if startup_doc else None,
            "e_launch_count": len(child.get("environment", {})),
            "e_child_win32_count": startup_doc["environment"]["win32_raw_count"] if startup_doc else None,
            "e_child_upper_count": startup_doc["environment"]["os_environ_count"] if startup_doc else None,
            "meta_path_initial": startup_doc["meta_path_initial"] if startup_doc else None,
            "path_hooks_initial": startup_doc.get("path_hooks_initial") if startup_doc else None,
            "modules_initial_count": startup_doc["modules_initial_count"] if startup_doc else None,
            "modules_post_metadata_count": meta_doc["modules_post_metadata_count"] if meta_doc else None,
            "distributions_count": meta_doc["distributions_count"] if meta_doc else None,
            "forbidden_specs": meta_doc["forbidden_specs"] if meta_doc else None,
            "torch_imported": meta_doc["torch_imported"] if meta_doc else None,
            "distutils_hack_imported": meta_doc["distutils_hack_imported"] if meta_doc else None,
        },
        "inventory": {
            "expected_members": expected_members,
            "sealed_members": sealed_keys,
            "read_members": read_keys,
            "hmac_verified": hmac_ok,
            "scorer_write_probe_errors": {m: (scorer_write_probes.get(m) or {}).get("error") for m in sorted(member_scope)},
            "supervisor_write_probe_errors": {m: receipt.get("members", {}).get(m, {}).get("write_probe_error") for m in sorted(member_scope)},
            "member_objects_sha256": {k: canonical_sha256(v) for k, v in sorted(verified_member_objects.items())},
            "member_content_sha256": dict(sorted(verified_member_sha256.items())),
        },
    }
    rendered_w = json.dumps(witness, sort_keys=True, ensure_ascii=True)
    m = HOST_PATH_RE.search(rendered_w)
    if m:
        raise ValueError(f"Host path leaked into unit-witness for {unit_id}: {m.group(0)!r}")
    return score_rec, witness


def score_run(
    run_dir: Path,
    *,
    roots: dict[str, str],
    expected_schema: dict[str, Any],
    source_manifest: dict[str, Any],
) -> dict[str, Any]:
    """Independently score all 5 units in a Stage-1a run directory plus cross-unit distinctness & exact controls.

    N1 defensive guarantee: incomplete or corrupt raw unit files record scoring_error with
    verdict U and allow scoring to continue for remaining units so results.json is never lost.
    """
    unit_ids = expected_schema["scheduled_units"]
    preflight_p = run_dir / "preflight.json"
    os_receipt_p = run_dir / "os-passthrough-receipt.json"
    if not preflight_p.is_file() or not os_receipt_p.is_file():
        missing_top = []
        if not preflight_p.is_file():
            missing_top.append("preflight.json")
        if not os_receipt_p.is_file():
            missing_top.append("os-passthrough-receipt.json")
        return evaluate_route_records(
            {},
            {},
            expected_schema,
            scoring_errors={"_run_top_level": f"missing_required_run_files:{','.join(missing_top)}"},
        )

    preflight = _read_json(preflight_p)
    os_receipt = _read_json(os_receipt_p)

    unit_scores: dict[str, Any] = {}
    unit_witnesses: dict[str, Any] = {}
    scoring_errors: dict[str, str] = {}

    for uid in unit_ids:
        arm_dir = run_dir / uid
        if not (arm_dir / "raw-commitments.json").is_file():
            continue
        try:
            sc, wt = score_unit(
                arm_dir,
                roots=roots,
                expected_schema=expected_schema,
                preflight=preflight,
                os_receipt=os_receipt,
                source_manifest=source_manifest,
            )
            unit_scores[uid] = sc
            unit_witnesses[uid] = wt
        except (OSError, KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
            err_tag = f"{type(exc).__name__}"
            scoring_errors[uid] = _sanitize_error_text(exc)
            unit_scores[uid] = {
                "case_id": uid,
                "verdict": "U",
                "order_integrity": None,
                "conflict_classes": [],
                "conflict_keys": [],
                "missing_keys": [f"scoring_error:{err_tag}"],
                "first_conflict": [],
                "first_finding": [f"scoring_error:{err_tag}"],
                "scoring_error": scoring_errors[uid],
            }

    return evaluate_route_records(unit_scores, unit_witnesses, expected_schema, scoring_errors=scoring_errors)


def _run_offline_cli(cases_path: Path, expected_path: Path | None, out_path: Path | None) -> int:
    bundle = _read_json(cases_path)
    expected_map = _read_json(expected_path)["cases"] if expected_path is not None else None
    results = []
    mismatches = []
    for c in bundle["cases"]:
        cid = c["case_id"]
        actual = evaluate_offline_case(c)
        matched = None
        diff_keys = []
        if expected_map is not None:
            exp = expected_map[cid]
            matched = strict_equal(actual, exp)
            if not matched:
                mismatches.append(cid)
                diff_keys = sorted(k for k in (set(actual) | set(exp)) if not strict_equal(actual.get(k), exp.get(k)))
        results.append(
            {
                "case_id": cid,
                "kind": c["kind"],
                "verdict": actual.get("verdict", actual.get("result", actual.get("order_integrity"))),
                "matched_expected": matched,
                "diff_keys": diff_keys,
                "result": actual,
            }
        )
    payload = {
        "schema": "wp0047-stage1a-offline-results/3",
        "candidate_revision": "r2",
        "cases_total": len(results),
        "expected_matches": sum(1 for r in results if r["matched_expected"] is True) if expected_map is not None else None,
        "expected_mismatches": len(mismatches),
        "mismatch_ids": mismatches,
        "results": results,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    if out_path is not None:
        out_path.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0 if not mismatches else 1


def _run_wp46_bridge_cli(cases_path: Path, expected_path: Path, out_path: Path | None) -> int:
    bundle = _read_json(cases_path)
    expected = _read_json(expected_path)["cases"]
    rows = []
    req_matches = 0
    for c in bundle["cases"]:
        cid = c["case_id"]
        actual = eval_bridge_delta_v2(c, use_default_predicates=True)
        exp = expected[cid]
        req = exp["required"]
        ok = actual["verdict"] == req["verdict"]
        if exp["relation"] == "projection":
            for ck in req.get("must_include_conflicts", []):
                if ck not in actual["conflict_keys"]:
                    ok = False
        else:
            if actual["conflict_keys"] != req["conflict_keys"] or actual["missing_keys"] != req["missing_keys"]:
                ok = False
        if ok:
            req_matches += 1
        rows.append(
            {
                "case_id": cid,
                "required_relation": exp["relation"],
                "required_matched": ok,
                "actual_verdict": actual["verdict"],
                "actual_conflict_keys": actual["conflict_keys"],
                "actual_missing_keys": actual["missing_keys"],
                "details": actual["details"],
            }
        )
    payload = {
        "schema": "wp0047-wp46-bridge-xb1-repair-repro/3",
        "candidate_revision": "r2",
        "cases_total": len(rows),
        "required_matches": req_matches,
        "all_required_matched": req_matches == len(rows),
        "results": rows,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    if out_path is not None:
        out_path.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0 if req_matches == len(rows) else 1


def main() -> int:
    p = argparse.ArgumentParser(description="WP-0047 Stage 1a (r2) independent scorer and offline evaluator.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_off = sub.add_parser("eval-offline")
    p_off.add_argument("--cases", type=Path, required=True)
    p_off.add_argument("--expected", type=Path, default=None)
    p_off.add_argument("--out", type=Path, default=None)

    p_xb = sub.add_parser("eval-wp46-bridge")
    p_xb.add_argument("--cases", type=Path, required=True)
    p_xb.add_argument("--expected", type=Path, required=True)
    p_xb.add_argument("--out", type=Path, default=None)

    p_run = sub.add_parser("score-run")
    p_run.add_argument("--roots", type=Path, required=True)
    p_run.add_argument("--run-dir", type=Path, required=True)
    p_run.add_argument("--expected-schema", type=Path, default=HERE / "expected-live-schema.json")
    p_run.add_argument("--source-manifest", type=Path, default=HERE / "source-manifest.json")
    p_run.add_argument("--out", type=Path, default=None)

    p_unit = sub.add_parser("score-unit", help="Score one committed unit directory independently (N4).")
    p_unit.add_argument("--roots", type=Path, required=True)
    p_unit.add_argument("--arm-dir", type=Path, required=True)
    p_unit.add_argument("--preflight", type=Path, default=None, help="Defaults to <arm-dir>/../preflight.json")
    p_unit.add_argument("--os-receipt", type=Path, default=None, help="Defaults to <arm-dir>/../os-passthrough-receipt.json")
    p_unit.add_argument("--expected-schema", type=Path, default=HERE / "expected-live-schema.json")
    p_unit.add_argument("--source-manifest", type=Path, default=HERE / "source-manifest.json")
    p_unit.add_argument("--out", type=Path, default=None)

    args = p.parse_args()
    if args.cmd == "eval-offline":
        return _run_offline_cli(args.cases, args.expected, args.out)
    if args.cmd == "eval-wp46-bridge":
        return _run_wp46_bridge_cli(args.cases, args.expected, args.out)
    if args.cmd == "score-run":
        roots_doc = _read_json(args.roots)
        expected_schema = _read_json(args.expected_schema)
        source_manifest = _read_json(args.source_manifest)
        res = score_run(
            args.run_dir.resolve(),
            roots=roots_doc["roots"],
            expected_schema=expected_schema,
            source_manifest=source_manifest,
        )
        rendered = json.dumps(res, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
        if args.out is not None:
            args.out.write_text(rendered, encoding="utf-8", newline="\n")
        else:
            sys.stdout.write(rendered)
        return 0 if res["route_qualified_stage1a"] else 1
    if args.cmd == "score-unit":
        arm_dir = args.arm_dir.resolve()
        roots_doc = _read_json(args.roots)
        expected_schema = _read_json(args.expected_schema)
        source_manifest = _read_json(args.source_manifest)
        pf_path = args.preflight or (arm_dir.parent / "preflight.json")
        os_path = args.os_receipt or (arm_dir.parent / "os-passthrough-receipt.json")
        sc, wt = score_unit(
            arm_dir,
            roots=roots_doc["roots"],
            expected_schema=expected_schema,
            preflight=_read_json(pf_path),
            os_receipt=_read_json(os_path),
            source_manifest=source_manifest,
        )
        out_obj = {"schema": "wp0047-stage1a-score-unit/1", "score": sc, "witness": wt}
        rendered = json.dumps(out_obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
        if args.out is not None:
            args.out.write_text(rendered, encoding="utf-8", newline="\n")
        else:
            sys.stdout.write(rendered)
        return 0 if sc["verdict"] == "P" else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
