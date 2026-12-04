"""Independent CPU-only verification of WP-0049 operational candidate c016e92c and supervision 9b0fff96.

Strictly read-only against exported inputs under ~/eLedgerCare-Speed/WP-0049/review/inputs/.
Zero GPU access, zero CUDA initialization (CUDA_VISIBLE_DEVICES=-1), zero native model loads,
zero access to partner scratch (author/), w049-native checkout files, legacy/Packet B, or sealed held-out data.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import io
import json
import os
import shutil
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
QUOTA_EXPORT = REVIEW_INPUTS / "quota-partial"
OP_CAND_EXPORT = REVIEW_INPUTS / "operational-r3"
OP_SUP_EXPORT = REVIEW_INPUTS / "operational-supervision"
OP_CAND_CODE = OP_CAND_EXPORT / "docs" / "research" / "WP-0049"
OP_SUP_CODE = OP_SUP_EXPORT / "docs" / "coordination" / "WP-0049"
Q0_VENV_PY = Path.home() / "eLedgerCare-Q0" / "WP-0005" / "venv" / "Scripts" / "python.exe"

EXPECTED_PLAN_SHAS = {
    "smoke": "8759ced4e14477976a00da1f852b089a61f7945fef35b7de66737d097010903f",
    "qualify-stock": "fd06473747539a13915b2b9b1fe8e0673e8a02efc825225b02d3c08d6cc27f0b",
    "fit": "aade9d701e36031d8d0c3499e6b3971a24004e1bfb5fec690ba708bba032238a",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_export_manifest(root: Path) -> dict[str, Any]:
    man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    checked = 0
    mismatches: list[str] = []
    for rel, info in sorted(man["files"].items()):
        p = root / rel
        if not p.is_file():
            mismatches.append(f"MISSING:{rel}")
            continue
        if p.stat().st_size != info["bytes"] or sha256_file(p) != info["sha256"]:
            mismatches.append(f"HASH_OR_SIZE:{rel}")
            continue
        checked += 1
    return {
        "role": man["role"],
        "revision": man["revision"],
        "files_verified": checked,
        "files_expected": len(man["files"]),
        "passed": len(mismatches) == 0 and checked == len(man["files"]),
        "mismatches": mismatches,
    }


def check_delta_and_syntax() -> dict[str, Any]:
    m_prev = json.loads((QUOTA_EXPORT / "manifest.json").read_text(encoding="utf-8"))
    m_curr = json.loads((OP_CAND_EXPORT / "manifest.json").read_text(encoding="utf-8"))
    changed_files: list[str] = []
    diff_line_counts: dict[str, dict[str, int]] = {}
    syntax_ok = True
    syntax_errors: list[str] = []

    for rel, info in sorted(m_curr["files"].items()):
        p_curr = OP_CAND_EXPORT / rel
        if p_curr.suffix == ".py":
            try:
                ast.parse(p_curr.read_text(encoding="utf-8"), filename=rel)
            except SyntaxError as exc:
                syntax_ok = False
                syntax_errors.append(f"{rel}: {exc}")
        prev = m_prev["files"].get(rel)
        if not prev or prev["sha256"] != info["sha256"]:
            changed_files.append(rel)
            a = (QUOTA_EXPORT / rel).read_text(encoding="utf-8").splitlines()
            b = p_curr.read_text(encoding="utf-8").splitlines()
            diff = list(difflib.unified_diff(a, b, lineterm="", n=0))
            added = sum(1 for ln in diff if ln.startswith("+") and not ln.startswith("+++"))
            removed = sum(1 for ln in diff if ln.startswith("-") and not ln.startswith("---"))
            diff_line_counts[rel] = {"added": added, "removed": removed}

    # Also check syntax of operational-supervision python files
    for pyf in sorted(OP_SUP_CODE.glob("*.py")):
        try:
            ast.parse(pyf.read_text(encoding="utf-8"), filename=pyf.name)
        except SyntaxError as exc:
            syntax_ok = False
            syntax_errors.append(f"supervision/{pyf.name}: {exc}")

    return {
        "changed_vs_quota_partial": changed_files,
        "diff_line_counts": diff_line_counts,
        "total_added_lines": sum(v["added"] for v in diff_line_counts.values()),
        "total_removed_lines": sum(v["removed"] for v in diff_line_counts.values()),
        "all_python_syntax_ok": syntax_ok,
        "syntax_errors": syntax_errors,
    }


def check_bf16_hash_and_env_and_handshake() -> dict[str, Any]:
    import torch

    if os.environ.get("CUDA_VISIBLE_DEVICES") != "-1" or torch.cuda.is_initialized():
        raise RuntimeError("CUDA must remain hidden and uninitialized")

    sys.path.insert(0, str(OP_CAND_CODE))
    import common
    import gate
    import native
    import sidecar

    orig_repo = common.REPO
    common.REPO = REPO_ROOT
    gate.REPO = REPO_ROOT
    try:
        # 1. BF16 & FP32 raw byte hash verification (including -0.0 vs +0.0 and 2D lm_head shape)
        rc = json.loads((OP_SUP_CODE / "receipt-controls.json").read_text(encoding="utf-8"))
        x_bf16 = torch.tensor([1.0, -0.0, -1.5], dtype=torch.bfloat16)
        x_fp32 = torch.tensor([1.0, -0.0, -1.5], dtype=torch.float32)
        h_bf16 = sidecar.tensor_sha(torch, x_bf16)
        h_fp32 = sidecar.tensor_sha(torch, x_fp32)
        h_pos0 = sidecar.tensor_sha(torch, torch.tensor([0.0], dtype=torch.bfloat16))
        h_neg0 = sidecar.tensor_sha(torch, torch.tensor([-0.0], dtype=torch.bfloat16))
        h_2d = sidecar.tensor_sha(torch, torch.zeros((64, 32), dtype=torch.bfloat16))
        h_2d_flip = sidecar.tensor_sha(torch, torch.ones((64, 32), dtype=torch.bfloat16))
        h_0d = sidecar.tensor_sha(torch, torch.tensor(1.5, dtype=torch.bfloat16))

        # 2. gate.child_env verification
        with tempfile.TemporaryDirectory() as td:
            cenv = gate.child_env(Path(td) / "run")
        env_expected = {
            "CUBLAS_WORKSPACE_CONFIG": ":4096:8",
            "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "TOKENIZERS_PARALLELISM": "false",
        }
        env_match = all(cenv.get(k) == v for k, v in env_expected.items())
        path_parts = cenv["PATH"].split(os.pathsep)
        path_has_venv = str(common.VENV_PYTHON.parent) in path_parts
        path_has_base = sys.base_prefix in path_parts
        which_cmd_works = shutil.which("cmd.exe", path=cenv["PATH"]) is not None
        which_smi_works = shutil.which("nvidia-smi.exe", path=cenv["PATH"]) is not None

        # 3. Live strict parent join + gate.verify_worker_identity through Q0_VENV_PY
        interp = gate.base_interpreter()
        base_hash_ok = sha256_file(Path(interp["path"])) == interp["sha256"]
        child_code = (
            "import json, sys; from pathlib import Path; "
            f"sys.path.insert(0, {str(OP_CAND_CODE)!r}); "
            "import common, gate, native; "
            f"common.REPO = gate.REPO = Path({str(REPO_ROOT)!r}); "
            "ident = native.self_identity(); "
            "exp_sup = ident['grandparent_pid'] if ident['venv_relation'] == 'launcher-parent' else ident['ppid']; "
            "print(json.dumps({'ident': ident, 'expected_supervisor': exp_sup}), flush=True); "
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
            payload = json.loads(line.strip())
            ident = payload["ident"]
            exp_sup = payload["expected_supervisor"]
            root, desc = gate.snapshot_tree(proc.pid)
            owned, rejected = gate.classify(root, desc, interp)
            ok_id, why_id = gate.verify_worker_identity(ident, owned, interp)
        finally:
            if proc.stdin:
                try:
                    proc.stdin.write("x")
                    proc.stdin.flush()
                    proc.stdin.close()
                except OSError:
                    pass
            proc.wait(timeout=15)

        strict_join_exact_supervisor = exp_sup == os.getpid()
        strict_join_rejects_outer_ancestor = (os.getppid() != exp_sup) and (os.getppid() != os.getpid())

        # 4. Verify coordinator supervise.py operational corrections statically
        sup_src = (OP_SUP_CODE / "supervise.py").read_text(encoding="utf-8")
        sup_checks = {
            "non_gpu_cuda_visible_devices_minus_one": 'CUDA_VISIBLE_DEVICES=UUID if gpu else "-1"' in sup_src,
            "exact_pid_and_exe_observed_contexts": 'allowed={str(v["pid"]):v["exe"].casefold() for v in lease["observed_contexts"]}' in sup_src,
            "job_member_enforced_for_non_resident": "if not job_member(int(pid),handle):" in sup_src,
            "outer_device_lock_used": 'with device_lock(PRIVATE.parent/(UUID+".lock")):' in sup_src,
        }

        return {
            "cuda_initialized_after": torch.cuda.is_initialized(),
            "bf16_hash_matches_receipt_controls": h_bf16 == rc["checks"]["hashes"]["bf16"],
            "fp32_hash_matches_receipt_controls": h_fp32 == rc["checks"]["hashes"]["fp32"],
            "bf16_raw_bytes_match_expected": h_bf16 == hashlib.sha256(bytes.fromhex("803f0080c0bf")).hexdigest(),
            "bf16_distinguishes_neg_zero_from_pos_zero": h_pos0 != h_neg0,
            "bf16_2d_and_0d_hash_ok": len(h_2d) == 64 and h_2d != h_2d_flip and len(h_0d) == 64,
            "child_env_determinism_all_match": env_match,
            "child_env_preserves_pathext": cenv.get("PATHEXT") == os.environ.get("PATHEXT"),
            "child_env_path_has_venv_and_base": path_has_venv and path_has_base,
            "child_env_path_resolves_cmd_and_smi": which_cmd_works and which_smi_works,
            "base_interpreter_hash_matches_wp0041": base_hash_ok,
            "worker_venv_relation": ident["venv_relation"],
            "strict_join_matches_constructing_supervisor": strict_join_exact_supervisor,
            "strict_join_rejects_outer_ancestor": strict_join_rejects_outer_ancestor,
            "verify_worker_identity_passed": ok_id and why_id == "ok",
            "rejected_exes": [r["exe"] for r in rejected],
            "supervise_py_checks": sup_checks,
        }
    finally:
        common.REPO = orig_repo
        gate.REPO = orig_repo


def check_w049_native_plan_shas_and_cpu_suite() -> dict[str, Any]:
    """Independently recompute exact w049-native plan SHAs without touching author/ or w049-native files."""
    sys.path.insert(0, str(OP_CAND_CODE))
    sys.path.insert(0, str(OP_CAND_CODE / "tests"))
    import cli
    import common
    import fixtures
    import gate
    import native
    import test_cpu

    # 1. Recompute exact plan SHAs for w049-native at c016e92c using public commitments/fixtures.json manifest_sha256
    cand_rev = "c016e92c01eecfb17d5fbe5808b7c34591bdae66"
    cand_tree = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "rev-parse", f"{cand_rev}:docs/research/WP-0049"], text=True
    ).strip()
    comm = json.loads((OP_CAND_CODE / "commitments" / "fixtures.json").read_text(encoding="utf-8"))
    manifest_sha = comm["manifest_sha256"]

    native_repo = Path(r"C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-native")
    native_cli = native_repo / "docs" / "research" / "WP-0049" / "cli.py"

    orig_repo, orig_cli, orig_tree, orig_inputs = cli.REPO, cli.CLI, cli.tree_of, cli.inputs_for
    plan_verification: dict[str, Any] = {"candidate_tree": cand_tree, "manifest_sha256": manifest_sha, "phases": {}}
    try:
        cli.REPO = native_repo
        cli.CLI = native_cli
        cli.tree_of = lambda rev, path="docs/research/WP-0049": cand_tree
        cli.inputs_for = lambda phase, args: {"manifest_sha256": manifest_sha}
        for phase, expected_sha in EXPECTED_PLAN_SHAS.items():
            ns = argparse.Namespace(phase=phase, attempt=1, input=None, fitted=None, fitted_sha256=None, selector="field-v1")
            p = cli.plan(ns)
            got_sha = common.digest(p)
            plan_verification["phases"][phase] = {
                "computed_plan_sha256": got_sha,
                "expected_plan_sha256": expected_sha,
                "matches_frozen_plan_sha": got_sha == expected_sha,
                "phase_limits": p["phase_limits"],
                "argv": p["argv"],
                "output": p["output"],
            }
    finally:
        cli.REPO, cli.CLI, cli.tree_of, cli.inputs_for = orig_repo, orig_cli, orig_tree, orig_inputs

    # 2. Run author's 13-test CPU suite against operational-r3 using isolated temp fixtures (zero author/ access)
    orig_common_repo = common.REPO
    orig_common_fx = common.FIXTURES
    with tempfile.TemporaryDirectory() as td:
        tmp_fx = Path(td) / "fixtures-v2"
        fixtures.build(root=tmp_fx, write=True)
        for mod in (common, cli, gate, native, test_cpu):
            if hasattr(mod, "REPO"):
                mod.REPO = REPO_ROOT
            if hasattr(mod, "FIXTURES"):
                mod.FIXTURES = tmp_fx
        orig_cli_tree = cli.tree_of
        orig_gate_tree = gate.tree_of
        cli.tree_of = lambda rev, path="docs/research/WP-0049": cand_tree
        gate.tree_of = cli.tree_of
        try:
            suite = unittest.defaultTestLoader.loadTestsFromModule(test_cpu)
            buf = io.StringIO()
            res = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
            cpu_suite = {
                "tests_run": res.testsRun,
                "passed": res.testsRun - len(res.failures) - len(res.errors),
                "failures": [{"test": str(t), "tail": tb.splitlines()[-1] if tb else ""} for t, tb in res.failures],
                "errors": [{"test": str(t), "tail": tb.splitlines()[-1] if tb else ""} for t, tb in res.errors],
            }
        finally:
            cli.tree_of = orig_cli_tree
            gate.tree_of = orig_gate_tree
            for mod in (common, cli, gate, native, test_cpu):
                if hasattr(mod, "REPO"):
                    mod.REPO = orig_common_repo
                if hasattr(mod, "FIXTURES"):
                    mod.FIXTURES = orig_common_fx

    return {
        "plan_sha_verification": plan_verification,
        "author_cpu_suite": cpu_suite,
    }


def main() -> int:
    report = {
        "schema": "wp49-operational-r3-cpu-checks/1",
        "reviewed_candidate_revision": "c016e92c01eecfb17d5fbe5808b7c34591bdae66",
        "prior_candidate_revision": "233dec5d2c9f1b4b57c87c5bc239ddef8a1f91d9",
        "supervision_revision": "9b0fff96009c91e470bdaaf3fbb45f7391658732",
        "exports": {
            "operational_r3": verify_export_manifest(OP_CAND_EXPORT),
            "operational_supervision": verify_export_manifest(OP_SUP_EXPORT),
        },
        "delta_and_syntax": check_delta_and_syntax(),
        "operational_controls": check_bf16_hash_and_env_and_handshake(),
        "plans_and_suite": check_w049_native_plan_shas_and_cpu_suite(),
    }
    out_path = Path(__file__).resolve().parent / "operational-r3-checks.json"
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
