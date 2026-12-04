"""Independent CPU-only pre-run verification of WP-0049 quota-partial candidate (233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9).

Strictly read-only against exported inputs under ~/eLedgerCare-Speed/WP-0049/review/inputs/.
Zero GPU access, zero CUDA initialization (CUDA_VISIBLE_DEVICES=-1), zero native model loads,
zero access to partner scratch (author/), legacy/Packet B, or sealed held-out truth/PNGs.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

REPO_ROOT = Path(__file__).resolve().parents[3]
REVIEW_INPUTS = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs"
FIRST_EXPORT = REVIEW_INPUTS / "first-candidate"
QUOTA_EXPORT = REVIEW_INPUTS / "quota-partial"
QUOTA_CODE = QUOTA_EXPORT / "docs" / "research" / "WP-0049"
Q0_VENV_PY = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "venv" / "Scripts" / "python.exe"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_manifest_and_delta() -> dict[str, Any]:
    m_first = json.loads((FIRST_EXPORT / "manifest.json").read_text(encoding="utf-8"))
    m_quota = json.loads((QUOTA_EXPORT / "manifest.json").read_text(encoding="utf-8"))
    checked = 0
    mismatches: list[str] = []
    changed: list[str] = []
    unchanged: list[str] = []
    for rel, info in sorted(m_quota["files"].items()):
        p = QUOTA_EXPORT / rel
        if not p.is_file():
            mismatches.append(f"MISSING:{rel}")
            continue
        if p.stat().st_size != info["bytes"] or sha256_file(p) != info["sha256"]:
            mismatches.append(f"HASH_OR_SIZE:{rel}")
            continue
        checked += 1
        prev = m_first["files"].get(rel)
        if prev and prev["sha256"] == info["sha256"] and prev["bytes"] == info["bytes"]:
            unchanged.append(rel)
        else:
            changed.append(rel)
    return {
        "revision": m_quota["revision"],
        "files_verified": checked,
        "files_expected": len(m_quota["files"]),
        "passed": len(mismatches) == 0 and checked == len(m_quota["files"]),
        "mismatches": mismatches,
        "changed_vs_first_candidate": changed,
        "unchanged_vs_first_candidate": unchanged,
    }


def check_live_venv_ownership_pipeline() -> dict[str, Any]:
    """Run quota-partial gate.py + native.self_identity() live on CPU through Q0 venv launcher."""
    sys.path.insert(0, str(QUOTA_CODE))
    import common
    import gate

    # Point REPO to our worktree so git("show", BASE:SOURCE_RECEIPT) resolves against the same Git repo
    orig_repo = common.REPO
    common.REPO = REPO_ROOT
    gate.REPO = REPO_ROOT
    try:
        interp = gate.base_interpreter()
        base_hash_matches = sha256_file(Path(interp["path"])) == interp["sha256"]

        # Launch Q0_VENV_PY running native.self_identity() and waiting on stdin EOF
        child_code = (
            "import json, sys; from pathlib import Path; "
            f"sys.path.insert(0, {str(QUOTA_CODE)!r}); "
            "import common, gate, native; "
            f"common.REPO = gate.REPO = Path({str(REPO_ROOT)!r}); "
            "ident = native.self_identity(); "
            "print(json.dumps(ident), flush=True); "
            "sys.stdin.read(1)"
        )
        proc = subprocess.Popen(
            [str(Q0_VENV_PY), "-B", "-s", "-c", child_code],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            line = proc.stdout.readline()
            if not line:
                raise RuntimeError(f"child failed: {proc.stderr.read()}")
            ident = json.loads(line.strip())
            root, desc = gate.snapshot_tree(proc.pid)
            owned, rejected = gate.classify(root, desc, interp)
            verified, why = gate.verify_worker_identity(ident, owned, interp)
        finally:
            if proc.stdin:
                try:
                    proc.stdin.write("x")
                    proc.stdin.flush()
                    proc.stdin.close()
                except OSError:
                    pass
            proc.wait(timeout=15)

        # Negative controls on gate.classify and gate.verify_worker_identity
        fake_foreign = dict(desc[0], pid=999991, exe=r"C:\Windows\System32\cmd.exe")
        _, rej_foreign = gate.classify(root, [fake_foreign], interp)

        fake_recycled = dict(desc[0], pid=999992, create_time=root["create_time"] - 10.0)
        _, rej_recycled = gate.classify(root, [fake_recycled], interp)

        bad_ppid_ident = dict(ident, ppid=999999)
        bad_ppid_ok, bad_ppid_why = gate.verify_worker_identity(bad_ppid_ident, owned, interp)

        # Check gate.child_env propagation
        with tempfile.TemporaryDirectory() as td:
            cenv = gate.child_env(Path(td) / "run")

        return {
            "base_interpreter_path_exists": Path(interp["path"]).is_file(),
            "base_interpreter_sha256_matches_wp0041": base_hash_matches,
            "popen_stub_pid": proc.pid,
            "worker_pid": ident["pid"],
            "worker_ppid": ident["ppid"],
            "worker_venv_relation": ident["venv_relation"],
            "owned_pids": [o["pid"] for o in owned],
            "worker_pid_in_owned": ident["pid"] in [o["pid"] for o in owned],
            "rejected_count": len(rejected),
            "rejected_exes": [r["exe"] for r in rejected],
            "verify_worker_identity_passed": verified,
            "verify_worker_identity_why": why,
            "neg_foreign_exe_rejected": len(rej_foreign) == 1,
            "neg_recycled_create_time_rejected": len(rej_recycled) == 1,
            "neg_unowned_ppid_rejected": (not bad_ppid_ok) and ("parent" in bad_ppid_why),
            "child_env_preserves_pathext": "PATHEXT" in cenv,
            "child_env_has_cublas_workspace_config": "CUBLAS_WORKSPACE_CONFIG" in cenv,
            "child_env_has_omp_num_threads": "OMP_NUM_THREADS" in cenv,
        }
    finally:
        common.REPO = orig_repo
        gate.REPO = orig_repo


def check_plans_cpu_suite_and_runtime_hazards() -> dict[str, Any]:
    """Run no-model cli.plan checks, isolated 13-test suite, bfloat16 check, and pure gate checks."""
    import torch

    if os.environ.get("CUDA_VISIBLE_DEVICES") != "-1" or torch.cuda.is_initialized():
        raise RuntimeError("CUDA must remain hidden and uninitialized")

    sys.path.insert(0, str(QUOTA_CODE))
    sys.path.insert(0, str(QUOTA_CODE / "tests"))
    import cli
    import common
    import depth
    import fixtures
    import gate
    import native
    import sidecar
    import test_cpu

    # Point REPO to our worktree (same git history) and FIXTURES to an isolated temp dir (NEVER touch author/)
    orig_repo = common.REPO
    orig_fixtures = common.FIXTURES
    with tempfile.TemporaryDirectory() as td:
        tmp_fx = Path(td) / "fixtures-v2"
        fixtures.build(root=tmp_fx, write=True)

        # Fake blind dir for predict plan check (no sealed access)
        tmp_blind = Path(td) / "blind"
        tmp_blind.mkdir()
        (tmp_blind / "p0.png").write_bytes((tmp_fx / "val" / "V1-p0.png").read_bytes())
        (tmp_blind / "pages.json").write_text(json.dumps({"pages": [{"id": "P0", "image": "p0.png"}]}), encoding="utf-8")
        tmp_fitted = Path(td) / "dummy.safetensors"
        tmp_fitted.write_bytes(b"dummy")
        tmp_fitted_sha = sha256_file(tmp_fitted)

        for mod in (common, cli, gate, native, test_cpu):
            if hasattr(mod, "REPO"):
                mod.REPO = REPO_ROOT
            if hasattr(mod, "FIXTURES"):
                mod.FIXTURES = tmp_fx
        # Use candidate tree at 233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9 (note: cli.plan calls tree_of("HEAD"),
        # which needs docs/research/WP-0049; in our review worktree that path doesn't exist, so patch tree_of
        # strictly to return the exact exported tree id for plan construction)
        orig_tree_of = cli.tree_of
        orig_gate_tree_of = gate.tree_of
        cli.tree_of = lambda rev, path="docs/research/WP-0049": "233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9:tree-mock"
        gate.tree_of = cli.tree_of
        try:
            # 1. Plan construction & worker-contract checks for all 6 phases
            plans: dict[str, Any] = {}
            for phase in ("smoke", "qualify-stock", "fit", "qualify-depth", "qualify-fitted-depth"):
                ns = argparse.Namespace(phase=phase, attempt=1, input=None, fitted=None, fitted_sha256=None, selector="field-v1")
                p = cli.plan(ns)
                plans[phase] = {
                    "plan_constructs": True,
                    "plan_sha256_len": len(common.digest(p)),
                    "phase_limits": p["phase_limits"],
                    "has_receipts_key": "receipts" in p,
                    "args": p["args"],
                }

            # Check qualify-fitted-depth fitted_ckpt() KeyError on unchanged cli.py plan
            ns_qfd = argparse.Namespace(phase="qualify-fitted-depth", attempt=1, input=None, fitted=None, fitted_sha256=None, selector="field-v1")
            p_qfd = cli.plan(ns_qfd)
            qfd_err = None
            try:
                _ = p_qfd["receipts"]["fit_receipt"]["selected"]
            except Exception as exc:
                qfd_err = f"{type(exc).__name__}: {exc}"
            plans["qualify-fitted-depth"]["worker_fitted_ckpt_error"] = qfd_err

            # Check predict plan with --fitted (missing matrix & receipts) and without --fitted (SystemExit)
            ns_pred = argparse.Namespace(
                phase="predict", attempt=1, input=str(tmp_blind), fitted=str(tmp_fitted),
                fitted_sha256=tmp_fitted_sha, selector="field-v1"
            )
            p_pred = cli.plan(ns_pred)
            pred_matrix_err = None
            try:
                _ = native.MATRICES[p_pred["args"]["matrix"]]
            except Exception as exc:
                pred_matrix_err = f"{type(exc).__name__}: {exc}"
            pred_receipts_err = None
            try:
                _ = p_pred["receipts"]["fit_receipt"]["selected"]
            except Exception as exc:
                pred_receipts_err = f"{type(exc).__name__}: {exc}"

            ns_pred_nofit = argparse.Namespace(
                phase="predict", attempt=1, input=str(tmp_blind), fitted=None, fitted_sha256=None, selector="field-v1"
            )
            pred_nofit_exit = False
            try:
                cli.plan(ns_pred_nofit)
            except SystemExit:
                pred_nofit_exit = True

            plans["predict"] = {
                "plan_constructs_with_fitted": True,
                "plan_without_fitted_raises_system_exit": pred_nofit_exit,
                "has_matrix_in_args": "matrix" in p_pred["args"],
                "has_receipts_key": "receipts" in p_pred,
                "worker_matrix_lookup_error": pred_matrix_err,
                "worker_fitted_ckpt_error": pred_receipts_err,
            }

            # Check packet budget sums in gate.PHASES
            total_passes = sum(v["passes"] for v in gate.PHASES.values())
            total_wall_s = sum(v["wall_s"] for v in gate.PHASES.values())
            packet_budget = {
                "phases_count": len(gate.PHASES),
                "sum_passes": total_passes,
                "cap_passes": gate.PACKET_CAPS["passes"],
                "passes_within_cap": total_passes <= gate.PACKET_CAPS["passes"],
                "sum_wall_s": total_wall_s,
                "cap_wall_s": gate.PACKET_CAPS["wall_s"],
                "wall_within_cap": total_wall_s <= gate.PACKET_CAPS["wall_s"],
            }

            # 2. Run author's 13-test CPU suite against quota-partial
            suite = unittest.defaultTestLoader.loadTestsFromModule(test_cpu)
            buf = io.StringIO()
            res = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
            cpu_suite = {
                "tests_run": res.testsRun,
                "passed": res.testsRun - len(res.failures) - len(res.errors),
                "failures": [{"test": str(t), "tail": tb.splitlines()[-1] if tb else ""} for t, tb in res.failures],
                "errors": [{"test": str(t), "tail": tb.splitlines()[-1] if tb else ""} for t, tb in res.errors],
            }

            # 3. Confirm sidecar.tensor_sha STILL crashes on torch.bfloat16 (native.py:263, 568, 583)
            bf16_err = None
            try:
                sidecar.tensor_sha(torch, torch.zeros((4, 4), dtype=torch.bfloat16))
            except Exception as exc:
                bf16_err = f"{type(exc).__name__}: {exc}"

            # Verify native.py line 263 still calls sidecar.tensor_sha(torch, lm)
            native_lines = (QUOTA_CODE / "native.py").read_text(encoding="utf-8").splitlines()
            native_load_calls_tensor_sha = "sidecar.tensor_sha(torch, lm)" in native_lines[262]
            native_fit_calls_tensor_sha = (
                "sidecar.tensor_sha(torch, base.weight)" in native_lines[567]
                and "sidecar.tensor_sha(torch, base.weight)" in native_lines[582]
            )

            # 4. Verify native.parity_summary still passes vacuously when duplicate_n_selected == 0
            vac_rows = [
                {"page_id": "P1", "checkpoint": "theta0-stock", "arm": "stock", "status": "ok", "finish_reason": "stop", "token_ids": [10, 11], "raw_text": "ab"},
                {"page_id": "P1", "checkpoint": "theta0-stock", "arm": "duplicate", "status": "ok", "finish_reason": "stop", "token_ids": [10, 11], "raw_text": "ab",
                 "depth": {"branch_equal_all": True, "rollbacks": 0, "n_selected": 0}},
                {"page_id": "P1", "checkpoint": "theta0-stock", "arm": "repeat", "status": "ok", "finish_reason": "stop", "token_ids": [10, 11], "raw_text": "ab",
                 "depth": {"rollbacks": 0, "n_selected": 0}},
            ]
            ps = native.parity_summary(vac_rows)

            return {
                "cuda_initialized_after": torch.cuda.is_initialized(),
                "plans": plans,
                "packet_budget": packet_budget,
                "author_cpu_suite": cpu_suite,
                "bfloat16_blocker": {
                    "sidecar_tensor_sha_bfloat16_crashes": bf16_err is not None,
                    "error": bf16_err,
                    "native_load_line263_calls_tensor_sha": native_load_calls_tensor_sha,
                    "native_fit_lines568_583_call_tensor_sha": native_fit_calls_tensor_sha,
                },
                "parity_summary_vacuous_zero_selected_interpretable": ps["repeat_interpretable"].get("theta0-stock"),
            }
        finally:
            cli.tree_of = orig_tree_of
            gate.tree_of = orig_gate_tree_of
            for mod in (common, cli, gate, native, test_cpu):
                if hasattr(mod, "REPO"):
                    mod.REPO = orig_repo
                if hasattr(mod, "FIXTURES"):
                    mod.FIXTURES = orig_fixtures


def main() -> int:
    report = {
        "schema": "wp49-quota-partial-cpu-checks/1",
        "reviewed_candidate_revision": "233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9",
        "prior_candidate_revision": "3d4b119cb6386dc528f9001ebdcc7f4460c07e6f",
        "supervision_revision": "93a48710b52be3ea2b0869d1893335f32167f32c",
        "manifest_and_delta": verify_manifest_and_delta(),
        "live_venv_ownership_pipeline": check_live_venv_ownership_pipeline(),
        "plans_suite_and_hazards": check_plans_cpu_suite_and_runtime_hazards(),
    }
    out_path = Path(__file__).resolve().parent / "quota-partial-checks.json"
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
