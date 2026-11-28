"""WP-0047 Stage 1a offline exact-value XB1 bridge normal entry (wp0047-bridge-exact/1).

Pure Python standard library only. Zero live code, zero subprocesses, zero host/device/GPU/CUDA calls,
zero third-party imports, zero edits to frozen r2/stage1a_scorer.py.

Contract:
  - Loads exact frozen ../r2/stage1a_scorer.py (verified by SHA-256 against ../r2/source-manifest.json)
    and delegates scoring to r2_scorer.eval_bridge_delta_v2(..., use_default_predicates=False).
  - Requires independent two-endpoint exact-value reference bindings from a SEPARATE frozen
    reference plan file (--reference-plan), NEVER derived from candidate evidence.
  - Strips/ignores any 'delta_predicates' or 'lease' embedded inside candidate evidence.
  - Forbids generic prefix, regex, nonempty-string, or multi-value set substitutions on declared
    deltas (rejects non-exact reference predicates as M_static_plan).
  - Absent reference plan or absent key in reference plan cannot pass (U, or M if conflicted).
  - Retains BOTH missing and conflict findings together whenever both occur.

CLI modes:
  eval-suite                        Run frozen exact-value offline suite against separate reference plans.
  eval-one                          Score one candidate bridge observation JSON against --reference-plan.
  eval-claude-challenge             Run Claude's already-supplied 17-case bridge-cases.json against a
                                    separate frozen reference plan (ignoring candidate lease/predicates).
  verify-regression-default-false-p Verify untouched r2 default still preserves old false P on XB1b
                                    and original WP-0046 XB2 (3/4) while bridge-exact rejects XB1b as M.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
CONTRACT_SCHEMA = "wp0047-bridge-exact/1"
REFERENCE_PLAN_SCHEMA = "wp0047-bridge-exact-reference-plan/1"
R2_SCORER_EXPECTED_SHA256 = "e493b238077e7372e8348bab0cb98701e2ed9d8412b72f5e625382ee7b0d88eb"
R2_MANIFEST_EXPECTED_SHA256 = "24e5b6f8755697eb6bb870a8a969a80f36125d706b7746f64d6a765d5be22d1a"

HOST_PATH_RE = re.compile(
    r"(?i)(?:[A-Z]:[/\\]|[/\\]Users[/\\]|AppData[/\\]Local|"
    + r"Asp\.net" + r" Projects|"
    + r"eLedgerCare" + r"-(?:Speed|Q0)|w04[0-9]-)"
)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_bytes().decode("utf-8"))


def _check_hygiene(text: str, label: str) -> None:
    m = HOST_PATH_RE.search(text)
    if m:
        raise ValueError(f"Host path leaked into public output {label}: {m.group(0)!r}")


def load_verified_r2_scorer(r2_dir: Path | None = None) -> tuple[Any, str]:
    """Load exact frozen r2/stage1a_scorer.py and verify SHA-256 against r2/source-manifest.json."""
    base = (r2_dir.resolve() if r2_dir is not None else (HERE.parent / "r2").resolve())
    man_path = base / "source-manifest.json"
    scorer_path = base / "stage1a_scorer.py"
    if not man_path.is_file() or not scorer_path.is_file():
        raise FileNotFoundError(f"Frozen r2 directory missing source-manifest.json or stage1a_scorer.py at {base}")

    man_sha = _sha256_file(man_path)
    if man_sha != R2_MANIFEST_EXPECTED_SHA256:
        raise ValueError(f"r2/source-manifest.json sha256 mismatch: {man_sha} != {R2_MANIFEST_EXPECTED_SHA256}")
    manifest = _read_json(man_path)
    want_scorer_sha = manifest["files"]["stage1a_scorer.py"]["sha256"]
    got_scorer_sha = _sha256_file(scorer_path)
    if got_scorer_sha != want_scorer_sha or got_scorer_sha != R2_SCORER_EXPECTED_SHA256:
        raise ValueError(f"r2/stage1a_scorer.py sha256 mismatch: {got_scorer_sha} != {R2_SCORER_EXPECTED_SHA256}")

    mod_name = "_wp47_frozen_r2_stage1a_scorer"
    if mod_name in sys.modules:
        return sys.modules[mod_name], got_scorer_sha
    spec = importlib.util.spec_from_file_location(mod_name, scorer_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load frozen r2 scorer from {scorer_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod, got_scorer_sha


def load_reference_plan(
    plan_path: Path | None,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """Load an independent frozen reference plan. Returns (plan_doc, sha256, absent_reason)."""
    if plan_path is None:
        return None, None, "reference_plan_not_provided"
    p = plan_path.resolve()
    if not p.is_file():
        return None, None, "reference_plan_file_absent"
    got_sha = _sha256_file(p)
    if expected_sha256 is not None and got_sha != expected_sha256:
        raise ValueError(f"Reference plan sha256 mismatch: {got_sha} != {expected_sha256}")
    doc = _read_json(p)
    if not isinstance(doc, dict) or doc.get("schema") != REFERENCE_PLAN_SCHEMA:
        raise ValueError(f"Reference plan schema must be {REFERENCE_PLAN_SCHEMA!r}")
    return doc, got_sha, None


def _is_concrete_exact_endpoint(ep: Any) -> bool:
    """True iff ep is {'op': 'exact', 'expected': <concrete tagged present or absent>}."""
    if not isinstance(ep, dict):
        return False
    if ep.get("op") != "exact":
        return False
    exp = ep.get("expected")
    if not isinstance(exp, dict):
        return False
    st = exp.get("state")
    if st == "absent":
        return set(exp.keys()) == {"state"}
    if st == "present":
        return "value" in exp and set(exp.keys()) == {"state", "value"}
    return False


def _validate_exact_binding(spec: Any) -> tuple[bool, dict[str, Any] | None]:
    """Ensure a declared delta binding specifies concrete exact tagged values for BOTH endpoints."""
    if not isinstance(spec, dict) or "early" not in spec or "late" not in spec:
        return False, None
    early = spec["early"]
    late = spec["late"]
    if not (_is_concrete_exact_endpoint(early) and _is_concrete_exact_endpoint(late)):
        return False, None
    out: dict[str, Any] = {"early": early, "late": late}
    if spec.get("require_different") is True:
        out["require_different"] = True
    return True, out


def eval_exact_case(
    case: dict[str, Any],
    ref_plan: dict[str, Any] | None,
    ref_plan_sha256: str | None,
    *,
    r2_scorer: Any,
    r2_scorer_sha256: str,
    ref_absent_reason: str | None = None,
) -> dict[str, Any]:
    """Evaluate one bridge observation strictly against a separate frozen exact-value reference plan.

    Candidate-embedded 'delta_predicates' and 'lease' are explicitly stripped and ignored.
    Always invokes r2_scorer.eval_bridge_delta_v2(..., use_default_predicates=False).
    """
    raw_inp = case["input"]
    scope = str(raw_inp.get("scope", "2"))
    cand_ignored = ("delta_predicates" in raw_inp) or ("lease" in raw_inp)
    ref_plan_id = ref_plan.get("plan_id") if isinstance(ref_plan, dict) else None

    stage2_obs = raw_inp.get("stage2")
    if not isinstance(stage2_obs, dict):
        stage2_obs = {"projection": {}}

    clean_inp: dict[str, Any] = {
        "scope": scope,
        "preflight": raw_inp.get("preflight", {"projection": {}}),
        "stage2": stage2_obs,
        "declared_deltas": list(raw_inp.get("declared_deltas", [])),
    }
    for opt_k in ("Plan_2", "Rev_2", "deferred", "order_edges"):
        if opt_k in raw_inp:
            clean_inp[opt_k] = raw_inp[opt_k]

    if r2_scorer.STAGE_RANK.get(scope, 2) < 2:
        res = r2_scorer.eval_bridge_delta_v2(
            {"case_id": case["case_id"], "input": clean_inp},
            use_default_predicates=False,
        )
        res["details"].update(
            {
                "bridge_exact_contract": CONTRACT_SCHEMA,
                "candidate_embedded_predicates_ignored": cand_ignored,
                "default_predicates_disabled": True,
                "r2_scorer_sha256": r2_scorer_sha256,
                "reference_plan_id": ref_plan_id,
                "reference_plan_sha256": ref_plan_sha256,
            }
        )
        return res

    extra_conflicts: list[dict[str, Any]] = []
    extra_missing: list[dict[str, Any]] = []
    rejected_pred_keys: set[str] = set()
    bound_predicates: dict[str, dict[str, Any]] = {}

    if ref_plan is None:
        extra_missing.append(
            {
                "key": "bridge.reference_plan",
                "reason": ref_absent_reason or "reference_plan_absent",
            }
        )
    else:
        ref_bindings = ref_plan.get("bindings", {})
        if not isinstance(ref_bindings, dict):
            extra_conflicts.append(
                {
                    "key": "bridge.reference_plan",
                    "class": "M_static_plan",
                    "reason": "reference_plan_bindings_malformed",
                }
            )
        else:
            for k in sorted(set(clean_inp["declared_deltas"])):
                if k not in ref_bindings:
                    continue
                ok_exact, exact_spec = _validate_exact_binding(ref_bindings[k])
                if ok_exact and exact_spec is not None:
                    bound_predicates[k] = exact_spec
                else:
                    rejected_pred_keys.add(k)
                    raw_spec = ref_bindings[k]
                    extra_conflicts.append(
                        {
                            "key": f"bridge.{k}.predicate",
                            "class": "M_static_plan",
                            "reason": "non_exact_predicate_forbidden_in_bridge_exact",
                            "rejected_ops": {
                                "early": raw_spec.get("early", {}).get("op") if isinstance(raw_spec, dict) and isinstance(raw_spec.get("early"), dict) else None,
                                "late": raw_spec.get("late", {}).get("op") if isinstance(raw_spec, dict) and isinstance(raw_spec.get("late"), dict) else None,
                            },
                        }
                    )

    clean_inp["delta_predicates"] = bound_predicates
    base_res = r2_scorer.eval_bridge_delta_v2(
        {"case_id": case["case_id"], "input": clean_inp},
        use_default_predicates=False,
    )

    # Merge any extra reference-plan conflicts/missing without losing any conflict or missing finding.
    merged_conflicts = list(base_res["conflicts"]) + extra_conflicts
    merged_missing = [
        m
        for m in base_res["missing"]
        if not (
            m.get("reason") == "declared_delta_predicate_unbound"
            and any(m.get("key") == f"bridge.{rk}.predicate" for rk in rejected_pred_keys)
        )
    ] + extra_missing

    details = dict(base_res["details"])
    for rk in sorted(rejected_pred_keys):
        details["endpoint_report"][rk] = {
            "predicate_bound": False,
            "predicate_rejected_non_exact": True,
        }
    details.update(
        {
            "bridge_exact_contract": CONTRACT_SCHEMA,
            "candidate_embedded_predicates_ignored": cand_ignored,
            "default_predicates_disabled": True,
            "joined": len(merged_conflicts) == 0 and len(merged_missing) == 0,
            "r2_scorer_sha256": r2_scorer_sha256,
            "reference_plan_id": ref_plan_id,
            "reference_plan_sha256": ref_plan_sha256,
            "reference_plan_offline_only": bool(ref_plan.get("constructed_offline_illustrative_only")) if isinstance(ref_plan, dict) else None,
        }
    )

    return r2_scorer.make_return(
        case_id=case["case_id"],
        subject="Stage-1 to Stage-2 Delta(e1, e2) exact-value bridge (separate reference plan)",
        stage="2",
        clause="T8a Eq. (12) R-F1 exact-value bridge",
        cut="stage2.pre_admission_bridge",
        conflicts=merged_conflicts,
        missing=merged_missing,
        deferred=clean_inp.get("deferred", []),
        order_edges=clean_inp.get("order_edges", []),
        details=details,
    )


def _cmd_eval_suite(args: argparse.Namespace) -> int:
    r2_scorer, r2_sha = load_verified_r2_scorer(args.r2_dir)
    suite = _read_json(args.cases)
    expected_map = _read_json(args.expected)["cases"] if args.expected is not None else None
    cases_dir = args.cases.resolve().parent

    # Separate frozen plan registry (never inside candidate case['input'])
    default_plan_path = args.reference_plan.resolve() if args.reference_plan is not None else (cases_dir / "reference-plan-offline.json")
    default_plan, default_sha, default_abs = load_reference_plan(default_plan_path, expected_sha256=args.reference_plan_sha256)

    plan_cache: dict[str, tuple[dict[str, Any] | None, str | None, str | None]] = {
        "default": (default_plan, default_sha, default_abs),
        "absent": (None, None, "reference_plan_absent"),
    }
    for ref_key, fname in sorted(suite.get("separate_reference_plans", {}).items()):
        if ref_key in ("default", "absent"):
            continue
        pp = cases_dir / fname
        plan_cache[ref_key] = load_reference_plan(pp)

    results = []
    mismatches = []
    for c in suite["cases"]:
        cid = c["case_id"]
        pref_key = c.get("test_plan_ref", "default")
        if pref_key not in plan_cache:
            raise ValueError(f"Unknown test_plan_ref {pref_key!r} on case {cid}")
        rplan, rsha, rabs = plan_cache[pref_key]
        actual = eval_exact_case(
            c,
            rplan,
            rsha,
            r2_scorer=r2_scorer,
            r2_scorer_sha256=r2_sha,
            ref_absent_reason=rabs,
        )
        matched = None
        diff_keys: list[str] = []
        if expected_map is not None:
            exp = expected_map[cid]
            matched = r2_scorer.strict_equal(actual, exp)
            if not matched:
                mismatches.append(cid)
                diff_keys = sorted(k for k in (set(actual) | set(exp)) if not r2_scorer.strict_equal(actual.get(k), exp.get(k)))
        results.append(
            {
                "case_id": cid,
                "category": c.get("category"),
                "test_plan_ref": pref_key,
                "verdict": actual["verdict"],
                "conflict_keys": actual["conflict_keys"],
                "missing_keys": actual["missing_keys"],
                "matched_expected": matched,
                "diff_keys": diff_keys,
                "result": actual,
            }
        )

    payload = {
        "schema": "wp0047-bridge-exact-suite-results/1",
        "contract": CONTRACT_SCHEMA,
        "r2_scorer_sha256": r2_sha,
        "cases_total": len(results),
        "expected_matches": sum(1 for r in results if r["matched_expected"] is True) if expected_map is not None else None,
        "expected_mismatches": len(mismatches),
        "mismatch_ids": mismatches,
        "verdict_counts": {v: sum(1 for r in results if r["verdict"] == v) for v in sorted({r["verdict"] for r in results})},
        "results": results,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    _check_hygiene(rendered, "eval-suite")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0 if not mismatches else 1


def _cmd_eval_one(args: argparse.Namespace) -> int:
    r2_scorer, r2_sha = load_verified_r2_scorer(args.r2_dir)
    case_doc = _read_json(args.case)
    if "input" not in case_doc:
        case_doc = {"case_id": case_doc.get("case_id", args.case.stem), "input": case_doc}
    rplan, rsha, rabs = load_reference_plan(args.reference_plan, expected_sha256=args.reference_plan_sha256)
    actual = eval_exact_case(
        case_doc,
        rplan,
        rsha,
        r2_scorer=r2_scorer,
        r2_scorer_sha256=r2_sha,
        ref_absent_reason=rabs,
    )
    rendered = json.dumps(actual, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    _check_hygiene(rendered, "eval-one")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0 if actual["verdict"] == "P" else 1


def _norm_claude_keys(keys: list[str]) -> list[str]:
    out = set()
    for k in keys:
        for suf in (".stage1a_endpoint", ".stage2_endpoint"):
            if k.endswith(suf):
                k = k[: -len(suf)]
        out.add(k.replace(".undeclared_predicate", ".predicate"))
    return sorted(out)


def _cmd_eval_claude_challenge(args: argparse.Namespace) -> int:
    """Run Claude's 17 bridge-cases.json strictly against a SEPARATE frozen reference plan.

    Strips/ignores candidate 'lease' and candidate predicate specs inside 'declared_deltas';
    uses ONLY the declared delta key names from candidate evidence and binds predicates strictly
    from --reference-plan (except XB1g where candidate explicitly declares an unbound predicate
    to test missing-predicate rejection -> evaluated against an empty-bindings plan).
    """
    r2_scorer, r2_sha = load_verified_r2_scorer(args.r2_dir)
    rplan, rsha, rabs = load_reference_plan(args.reference_plan, expected_sha256=args.reference_plan_sha256)
    if rplan is None:
        raise ValueError(f"--reference-plan is required and must exist ({rabs})")

    empty_bindings_plan = {
        "schema": REFERENCE_PLAN_SCHEMA,
        "plan_id": "offline-empty-bindings-for-xb1g-unbound-test",
        "constructed_offline_illustrative_only": True,
        "bindings": {},
    }

    claude_cases = _read_json(args.claude_cases)["cases"]
    claude_exp = _read_json(args.claude_expected)["results"] if args.claude_expected is not None else None

    rows: dict[str, Any] = {}
    for cid, c in sorted(claude_cases.items()):
        raw_dd = c.get("declared_deltas", {})
        declared_names = sorted(raw_dd.keys()) if isinstance(raw_dd, dict) else list(raw_dd)
        # Note: intentionally pass ONLY candidate observations + declared key names (and keep raw 'lease'
        # to prove eval_exact_case strips/ignores candidate lease!).
        cand_inp: dict[str, Any] = {
            "scope": str(c.get("scope", "2")),
            "preflight": c.get("preflight", {"projection": {}}),
            "stage2": c.get("stage2", {"projection": {}}),
            "declared_deltas": declared_names,
        }
        for k in ("Plan_2", "Rev_2", "lease"):
            if k in c:
                cand_inp[k] = c[k]

        # If Claude's fixture explicitly tests an unbound delta (declared_deltas[k] == {}),
        # evaluate against the separate empty-bindings plan rather than fabricating a binding.
        use_empty = isinstance(raw_dd, dict) and any(not v for v in raw_dd.values())
        actual = eval_exact_case(
            {"case_id": cid, "input": cand_inp},
            empty_bindings_plan if use_empty else rplan,
            None if use_empty else rsha,
            r2_scorer=r2_scorer,
            r2_scorer_sha256=r2_sha,
        )
        row: dict[str, Any] = {
            "bridge_exact_verdict": actual["verdict"],
            "bridge_exact_conflicts": actual["conflict_keys"],
            "bridge_exact_missing": actual["missing_keys"],
            "candidate_lease_ignored": actual["details"]["candidate_embedded_predicates_ignored"],
            "used_empty_bindings_plan_for_unbound_test": use_empty,
        }
        if claude_exp is not None and cid in claude_exp:
            want = claude_exp[cid]
            rc_norm = _norm_claude_keys(want["conflict_keys"])
            rm_norm = _norm_claude_keys(want["missing_keys"])
            row["claude_expected_verdict"] = want["verdict"]
            row["claude_expected_conflicts_norm"] = rc_norm
            row["claude_expected_missing_norm"] = rm_norm
            row["verdict_agree"] = actual["verdict"] == want["verdict"]
            row["keys_agree"] = (actual["conflict_keys"] == rc_norm and actual["missing_keys"] == rm_norm)
        rows[cid] = row

    # Contrast directly on XB1b: bridge-exact (M) vs untouched r2 permissive default (false P)
    xb1b = claude_cases["XB1b_wrong_stage2_endpoint"]
    xb1b_old_default = r2_scorer.eval_bridge_delta_v2(
        {
            "case_id": "PROBE_XB1b_old_r2_permissive_default",
            "input": {
                "Plan_2": xb1b["Plan_2"],
                "Rev_2": xb1b["Rev_2"],
                "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
                "preflight": xb1b["preflight"],
                "stage2": xb1b["stage2"],
            },
        },
        use_default_predicates=True,
    )

    payload = {
        "schema": "wp0047-bridge-exact-claude-challenge-results/1",
        "contract": CONTRACT_SCHEMA,
        "r2_scorer_sha256": r2_sha,
        "reference_plan_id": rplan["plan_id"],
        "reference_plan_sha256": rsha,
        "cases_total": len(rows),
        "verdict_agreement": sum(1 for r in rows.values() if r.get("verdict_agree") is True) if claude_exp is not None else None,
        "full_agreement": sum(1 for r in rows.values() if r.get("verdict_agree") and r.get("keys_agree")) if claude_exp is not None else None,
        "disagreements": {k: v for k, v in rows.items() if claude_exp is not None and not (v.get("verdict_agree") and v.get("keys_agree"))},
        "xb1b_contrast": {
            "bridge_exact_with_separate_reference_plan": {
                "verdict": rows["XB1b_wrong_stage2_endpoint"]["bridge_exact_verdict"],
                "conflict_keys": rows["XB1b_wrong_stage2_endpoint"]["bridge_exact_conflicts"],
                "missing_keys": rows["XB1b_wrong_stage2_endpoint"]["bridge_exact_missing"],
            },
            "preserved_old_r2_permissive_default": {
                "verdict": xb1b_old_default["verdict"],
                "conflict_keys": xb1b_old_default["conflict_keys"],
                "missing_keys": xb1b_old_default["missing_keys"],
                "joined": xb1b_old_default["details"]["joined"],
            },
        },
        "cases": rows,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    _check_hygiene(rendered, "eval-claude-challenge")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0


def _cmd_verify_regression(args: argparse.Namespace) -> int:
    """Confirm untouched r2 preserves old permissive default false P on XB1b AND WP-0046 XB2 (3/4)."""
    r2_scorer, r2_sha = load_verified_r2_scorer(args.r2_dir)
    rplan, rsha, _ = load_reference_plan(args.reference_plan or (HERE / "reference-plan-offline.json"))

    xb1b_case = {
        "case_id": "XB1b_lookalike_gpu_z_vs_gpu_y",
        "input": {
            "scope": "2",
            "Plan_2": True,
            "Rev_2": True,
            "declared_deltas": ["CUDA_VISIBLE_DEVICES"],
            "preflight": {"verdict": "P", "projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": ""}}},
            "stage2": {"projection": {"CUDA_VISIBLE_DEVICES": {"state": "present", "value": "GPU-Z"}}},
        },
    }
    old_res = r2_scorer.eval_bridge_delta_v2(xb1b_case, use_default_predicates=True)
    new_res = eval_exact_case(xb1b_case, rplan, rsha, r2_scorer=r2_scorer, r2_scorer_sha256=r2_sha)

    wp46_summary: dict[str, Any] = {"checked": False}
    if args.wp46_cases is not None and args.wp46_expected is not None:
        wp_cases = _read_json(args.wp46_cases)["cases"]
        wp_exp = _read_json(args.wp46_expected)["cases"]
        matched = 0
        xb2_rec = None
        for c in wp_cases:
            cid = c["case_id"]
            got = r2_scorer.eval_bridge_delta_v2(c, use_default_predicates=True)
            req = wp_exp[cid]["required"]
            ok = got["verdict"] == req["verdict"]
            if wp_exp[cid]["relation"] == "projection":
                ok = ok and all(ck in got["conflict_keys"] for ck in req.get("must_include_conflicts", []))
            else:
                ok = ok and got["conflict_keys"] == req["conflict_keys"] and got["missing_keys"] == req["missing_keys"]
            if ok:
                matched += 1
            if cid == "XB2":
                xb2_rec = {
                    "verdict": got["verdict"],
                    "conflict_keys": got["conflict_keys"],
                    "missing_keys": got["missing_keys"],
                    "required_matched": ok,
                }
        wp46_summary = {
            "checked": True,
            "cases_total": len(wp_cases),
            "required_matches": matched,
            "xb2_preserved": xb2_rec,
        }

    ok_all = (
        old_res["verdict"] == "P"
        and new_res["verdict"] == "M"
        and new_res["conflict_keys"] == ["bridge.CUDA_VISIBLE_DEVICES"]
        and (not wp46_summary["checked"] or wp46_summary["required_matches"] == 3)
    )
    payload = {
        "schema": "wp0047-bridge-exact-regression-check/1",
        "r2_scorer_sha256": r2_sha,
        "old_permissive_default_false_p_preserved": old_res["verdict"] == "P",
        "bridge_exact_rejects_lookalike_as_M": new_res["verdict"] == "M" and new_res["conflict_keys"] == ["bridge.CUDA_VISIBLE_DEVICES"],
        "old_default_result": {"verdict": old_res["verdict"], "conflict_keys": old_res["conflict_keys"], "missing_keys": old_res["missing_keys"]},
        "bridge_exact_result": {"verdict": new_res["verdict"], "conflict_keys": new_res["conflict_keys"], "missing_keys": new_res["missing_keys"]},
        "wp46_original_xb2_preservation": wp46_summary,
        "all_verified": ok_all,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    _check_hygiene(rendered, "verify-regression")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0 if ok_all else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="WP-0047 Stage 1a offline exact-value XB1 bridge normal entry.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_suite = sub.add_parser("eval-suite")
    p_suite.add_argument("--cases", type=Path, required=True)
    p_suite.add_argument("--reference-plan", type=Path, default=None)
    p_suite.add_argument("--reference-plan-sha256", type=str, default=None)
    p_suite.add_argument("--expected", type=Path, default=None)
    p_suite.add_argument("--r2-dir", type=Path, default=None)
    p_suite.add_argument("--out", type=Path, default=None)

    p_one = sub.add_parser("eval-one")
    p_one.add_argument("--case", type=Path, required=True)
    p_one.add_argument("--reference-plan", type=Path, default=None)
    p_one.add_argument("--reference-plan-sha256", type=str, default=None)
    p_one.add_argument("--r2-dir", type=Path, default=None)
    p_one.add_argument("--out", type=Path, default=None)

    p_cc = sub.add_parser("eval-claude-challenge")
    p_cc.add_argument("--claude-cases", type=Path, required=True)
    p_cc.add_argument("--reference-plan", type=Path, required=True)
    p_cc.add_argument("--reference-plan-sha256", type=str, default=None)
    p_cc.add_argument("--claude-expected", type=Path, default=None)
    p_cc.add_argument("--r2-dir", type=Path, default=None)
    p_cc.add_argument("--out", type=Path, default=None)

    p_reg = sub.add_parser("verify-regression-default-false-p")
    p_reg.add_argument("--reference-plan", type=Path, default=None)
    p_reg.add_argument("--r2-dir", type=Path, default=None)
    p_reg.add_argument("--wp46-cases", type=Path, default=None)
    p_reg.add_argument("--wp46-expected", type=Path, default=None)
    p_reg.add_argument("--out", type=Path, default=None)

    args = ap.parse_args()
    if args.cmd == "eval-suite":
        return _cmd_eval_suite(args)
    if args.cmd == "eval-one":
        return _cmd_eval_one(args)
    if args.cmd == "eval-claude-challenge":
        return _cmd_eval_claude_challenge(args)
    if args.cmd == "verify-regression-default-false-p":
        return _cmd_verify_regression(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
