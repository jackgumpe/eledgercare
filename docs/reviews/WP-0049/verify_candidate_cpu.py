"""Independent CPU-only pre-run verification of WP-0049 author candidate and coordinator supervision.

Strictly read-only against exported inputs under ~/eLedgerCare-Speed/WP-0049/review/inputs/ and
WP-0043 limits.py in this worktree. Zero GPU access, zero CUDA initialization
(CUDA_VISIBLE_DEVICES=-1), zero native model loads, zero access to partner scratch (author/),
legacy/Packet B, or sealed held-out truth/PNGs.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

REPO_ROOT = Path(__file__).resolve().parents[3]
REVIEW_INPUTS = Path.home() / "eLedgerCare-Speed" / "WP-0049" / "review" / "inputs"
CAND_EXPORT = REVIEW_INPUTS / "first-candidate"
SUP_EXPORT = REVIEW_INPUTS / "supervision"
CAND_CODE = CAND_EXPORT / "docs" / "research" / "WP-0049"
SUP_CODE = SUP_EXPORT / "docs" / "coordination" / "WP-0049"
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


def check_windows_venv_redirector() -> dict[str, Any]:
    """Synchronized empirical probe of Windows venv redirector, psutil descendants, and Job Objects."""
    import psutil

    sys.path.insert(0, str(REPO_ROOT / "docs" / "research" / "WP-0043"))
    from limits import job, job_member

    # 1-hop launch: supervisor -> venv stub -> effective base python (blocks on stdin EOF while observed)
    code_1hop = (
        "import json, os, sys, psutil; "
        "p = psutil.Process(); "
        "parents = [{'pid': x.pid, 'name': x.name(), 'exe': x.exe()} for x in p.parents()[:4]]; "
        "print(json.dumps({'pid': os.getpid(), 'ppid': os.getppid(), 'exe': sys.executable, "
        "'base_exe': sys._base_executable, 'rss': p.memory_info().rss, 'parents': parents}), flush=True); "
        "sys.stdin.read(1)"
    )
    proc = subprocess.Popen(
        [str(Q0_VENV_PY), "-B", "-s", "-c", code_1hop],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW | 4,  # CREATE_SUSPENDED for Job Object assignment
    )
    stub_pid = proc.pid
    with job(proc, 4 << 30) as jhandle:
        first_line = proc.stdout.readline()
        if not first_line:
            stderr = proc.stderr.read()
            raise RuntimeError(f"1-hop venv probe produced no output: {stderr}")
        child_info = json.loads(first_line.strip())
        real_pid = child_info["pid"]
        real_ppid = child_info["ppid"]
        sp = psutil.Process(stub_pid)
        stub_rss = sp.memory_info().rss
        kids = sp.children(recursive=True)
        kid_pids = [c.pid for c in kids]
        tree_rss = stub_rss + sum(c.memory_info().rss for c in kids)
        in_job_stub = job_member(stub_pid, jhandle)
        in_job_real = job_member(real_pid, jhandle)
        proc.stdin.write("x")
        proc.stdin.flush()
        proc.stdin.close()
        proc.wait(timeout=15)

    supervisor_pid = os.getpid()
    parent_pids = [x["pid"] for x in child_info["parents"]]
    parent0_exe = child_info["parents"][0]["exe"] if child_info["parents"] else ""

    # 2-hop nested launch: supervise.py (Job) -> stub1 -> launch_py -> stub2 -> worker_py
    inner_code = (
        "import json, os, sys; "
        "print(json.dumps({'worker_pid': os.getpid(), 'worker_ppid': os.getppid()}), flush=True); "
        "sys.stdin.read(1)"
    )
    outer_code = (
        "import json, os, subprocess, sys; "
        f"p = subprocess.Popen([{str(Q0_VENV_PY)!r}, '-B', '-s', '-c', {inner_code!r}], "
        "stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, creationflags=subprocess.CREATE_NO_WINDOW); "
        "line = p.stdout.readline(); "
        "info = json.loads(line); info['launch_pid'] = os.getpid(); info['stub2_pid'] = p.pid; "
        "print(json.dumps(info), flush=True); "
        "sys.stdin.read(1); p.stdin.write('x'); p.stdin.close(); p.wait(timeout=10)"
    )
    proc2 = subprocess.Popen(
        [str(Q0_VENV_PY), "-B", "-s", "-c", outer_code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW | 4,
    )
    with job(proc2, 4 << 30) as jhandle2:
        line2 = proc2.stdout.readline()
        if not line2:
            raise RuntimeError(f"2-hop probe failed: {proc2.stderr.read()}")
        info2 = json.loads(line2.strip())
        nested_worker_in_outer_job = job_member(info2["worker_pid"], jhandle2)
        nested_kids = [c.pid for c in psutil.Process(proc2.pid).children(recursive=True)]
        proc2.stdin.write("x")
        proc2.stdin.flush()
        proc2.stdin.close()
        proc2.wait(timeout=15)

    return {
        "supervisor_pid": supervisor_pid,
        "popen_returned_pid_is_venv_stub": stub_pid,
        "effective_python_pid": real_pid,
        "effective_python_ppid": real_ppid,
        "two_hop_venv_redirector_observed": (real_pid != stub_pid) and (real_ppid == stub_pid),
        "gate_owned_tuple_contains_real_pid": real_pid in (stub_pid,),
        "recursive_children_contains_real_pid": real_pid in kid_pids,
        "job_member_stub_pid": in_job_stub,
        "job_member_effective_pid": in_job_real,
        "nested_worker_in_outer_job": nested_worker_in_outer_job,
        "nested_worker_in_outer_recursive_children": info2["worker_pid"] in nested_kids,
        "stub_rss_bytes": stub_rss,
        "effective_rss_bytes": child_info["rss"],
        "tree_rss_bytes": tree_rss,
        "supervisor_in_parents_set": supervisor_pid in parent_pids,
        "supervisor_is_direct_ppid": supervisor_pid == real_ppid,
        "supervisor_is_grandparent_via_stub": (len(parent_pids) >= 2 and parent_pids[0] == stub_pid and parent_pids[1] == supervisor_pid),
        "direct_parent_exe_is_venv_stub": Path(parent0_exe).resolve() == Q0_VENV_PY.resolve(),
        "sys_executable_resolve_matches_venv": Path(child_info["exe"]).resolve() == Q0_VENV_PY.resolve(),
    }


def _load_module(name: str, path: Path) -> Any:
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_author_fixtures_and_scorers() -> dict[str, Any]:
    """Re-render author fixtures in memory, verify commitments, and compare author vs reviewer scorer."""
    sys.path.insert(0, str(CAND_CODE))
    import fixtures as afx

    ascorer = _load_module("wp49_author_scorer", CAND_CODE / "scorer.py")
    rscorer = _load_module("wp49_reviewer_scorer", Path(__file__).resolve().parent / "scorer.py")

    comm = json.loads((CAND_CODE / "commitments" / "fixtures.json").read_text(encoding="utf-8"))
    fresh = afx.build(write=False)

    keys = ("page_id", "family", "split", "image_sha256", "rgb_sha256", "truth_sha256", "target_sha256", "n_target_tokens", "n_field_tokens", "n_box_tokens")
    got_pages = [{k: p[k] for k in keys} for p in fresh["pages"]]
    exp_pages = [{k: p[k] for k in keys} for p in comm["pages"]]

    tr = [p for p in fresh["pages"] if p["split"] == "train"]
    va = [p for p in fresh["pages"] if p["split"] == "val"]
    tr_fams = {p["family"] for p in tr}
    va_fams = {p["family"] for p in va}
    tr_fonts = {afx.FAMILIES[f][k] for f in tr_fams for k in ("font", "bold")}
    va_fonts = {afx.FAMILIES[f][k] for f in va_fams for k in ("font", "bold")}

    all_sans_2col = all(
        afx.FAMILIES[f]["font"] in ("arial.ttf", "verdana.ttf", "tahoma.ttf", "segoeui.ttf", "calibri.ttf", "trebuc.ttf")
        and len(afx.FAMILIES[f]["xs"]) == 4
        for f in afx.FAMILIES
    )

    # Compare author vs reviewer scorer on duplicate identical labels (known semantic divergence)
    dup_identical_raw = "Reference: 0123\nReference: 0123\nAmount: $45.67"
    author_dup_ref = ascorer.bind(dup_identical_raw)["Reference"]["status"]
    reviewer_dup_ref = rscorer.extract_fields(dup_identical_raw)["Reference"]["decision"]

    # Verify author scorer vs reviewer scorer on all 22 target transcripts (should agree 44/44)
    val_and_train_exact_author = 0
    val_and_train_exact_reviewer = 0
    for page_id, fam, _split in afx.page_ids():
        spec = afx.page_spec(page_id, fam)
        _img, blocks = afx.render(spec)
        text, _boxes, _values = afx.transcript(blocks)
        rec = {"status": "ok", "finish_reason": "stop", "raw_text": text}
        tf = {f: spec["truth"][f] for f in ("Reference", "Amount")}
        ao = ascorer.field_outcomes(rec, tf)
        val_and_train_exact_author += sum(v["code"] == "C" for v in ao.values())
        ro = rscorer.extract_fields(text)
        for f, val in tf.items():
            if ro[f]["decision"] == "post" and ro[f]["extracted"] == val:
                val_and_train_exact_reviewer += 1

    return {
        "train_pages": len(tr),
        "val_pages": len(va),
        "train_val_families_disjoint": len(tr_fams & va_fams) == 0,
        "train_val_fonts_disjoint": len(tr_fonts & va_fonts) == 0,
        "all_22_page_digests_match_public_commitment": got_pages == exp_pages,
        "pages_json_sha256_matches_commitment": fresh["pages_json_sha256"] == comm["pages_json_sha256"],
        "tokenizer_sha256_matches_commitment": fresh["tokenizer_sha256"] == comm["tokenizer_sha256"],
        "within_declared_training_design_space": all_sans_2col,
        "total_target_tokens": sum(p["n_target_tokens"] for p in fresh["pages"]),
        "total_field_tokens": sum(p["n_field_tokens"] for p in fresh["pages"]),
        "total_box_tokens": sum(p["n_box_tokens"] for p in fresh["pages"]),
        "author_scorer_matches_on_dev_targets": val_and_train_exact_author,
        "author_scorer_44_of_44_on_dev_targets": val_and_train_exact_author == 44,
        "reviewer_scorer_matches_on_dev_targets": val_and_train_exact_reviewer,
        "reviewer_scorer_44_of_44_on_dev_targets": val_and_train_exact_reviewer == 44,
        "duplicate_identical_label_author_status": author_dup_ref,
        "duplicate_identical_label_reviewer_status": reviewer_dup_ref,
    }


def check_torch_cpu_contracts_and_bugs() -> dict[str, Any]:
    """Run CPU-only PyTorch checks on author's sidecar.py and depth.py (CUDA hidden & uninitialized)."""
    import torch

    if os.environ.get("CUDA_VISIBLE_DEVICES") != "-1" or torch.cuda.is_initialized():
        raise RuntimeError("CUDA must remain hidden and uninitialized")

    sys.path.insert(0, str(CAND_CODE))
    import depth as adepth
    import sidecar as asidecar

    results: dict[str, Any] = {"cuda_initialized_before": torch.cuda.is_initialized()}

    # 1. Reproduce BLOCKER-1: sidecar.tensor_sha on torch.bfloat16 (called at native.py:123, 395, 410)
    bf16_w = torch.zeros((4, 4), dtype=torch.bfloat16)
    bf16_error = None
    try:
        asidecar.tensor_sha(torch, bf16_w)
    except Exception as exc:
        bf16_error = f"{type(exc).__name__}: {exc}"
    results["sidecar_tensor_sha_bfloat16_crashes"] = bf16_error is not None
    results["sidecar_tensor_sha_bfloat16_error"] = bf16_error

    # Verify .view(torch.uint8) handles bfloat16 cleanly and detects 1-bit change
    bf16_w2 = bf16_w.clone()
    bf16_w2[0, 0] = 1.0
    sha1 = hashlib.sha256(bf16_w.detach().to("cpu").contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()
    sha2 = hashlib.sha256(bf16_w2.detach().to("cpu").contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()
    results["uint8_view_fix_bfloat16_ok"] = len(sha1) == 64 and sha1 != sha2

    # 2. Verify sidecar F1 (theta0 identity), F2 (exact gradient), fit, save/reload on CPU
    torch.manual_seed(7)
    d, V = 16, 32
    base = torch.nn.Linear(d, V, bias=False).to(torch.bfloat16)
    base.requires_grad_(False)
    w0 = base.weight.detach().clone()
    Head = asidecar.build(torch)
    rec = dict(asidecar.RECIPE, rank=4, alpha=4.0, updates=4, warmup_updates=1, checkpoint_grid=[2, 4])
    A0, B0 = asidecar.init_params(torch, d, V, "cpu", rec)
    h = torch.randn(10, d).to(torch.bfloat16)
    with torch.no_grad():
        f1_exact = bool(torch.equal(Head(base, A0, B0, rec["alpha"])(h), base(h).float()))

    docs = [
        {"family": "T1", "h": torch.randn(8, d).to(torch.bfloat16), "y": torch.randint(0, V, (8,)), "w": torch.tensor([1.0, 0.0, 4.0, 4.0, 1.0, 0.0, 1.0, 1.0])},
        {"family": "T2", "h": torch.randn(8, d).to(torch.bfloat16), "y": torch.randint(0, V, (8,)), "w": torch.tensor([1.0, 4.0, 0.0, 1.0, 4.0, 1.0, 0.0, 1.0])},
    ]
    saved: dict[int, tuple[Path, str]] = {}
    with tempfile.TemporaryDirectory() as td:
        def on_ckpt(k, A, B):
            p = Path(td) / f"s{k}.safetensors"
            saved[k] = (p, asidecar.save(torch, p, A, B, {"k": k}))

        fit_rec = asidecar.fit(torch, base, docs, "cpu", on_ckpt, r=rec)
        A4, B4 = asidecar.load(torch, saved[4][0], saved[4][1], "cpu")
        with torch.no_grad():
            reload_delta = float((Head(base, A4, B4, rec["alpha"])(h) - base(h).float()).abs().max())

    u = fit_rec["updates"]
    results["sidecar_f1_theta0_exact"] = f1_exact
    results["sidecar_update1_gradA_zero_gradB_pos"] = (u[0]["grad_norm_A"] == 0.0) and (u[0]["grad_norm_B"] > 0.0)
    results["sidecar_update2_gradA_pos_gradB_pos"] = (u[1]["grad_norm_A"] > 0.0) and (u[1]["grad_norm_B"] > 0.0)
    results["sidecar_loss_decreased"] = u[-1]["loss_before_step"] < u[0]["loss_before_step"]
    results["sidecar_base_weight_unchanged"] = bool(torch.equal(base.weight, w0))
    results["sidecar_reload_retained_change"] = reload_delta > 0.0

    # 3. Verify depth.py vacuous branch_equal_all when n_selected == 0 AND duplicate/repeat mock parity
    sys.path.insert(0, str(CAND_CODE / "tests"))
    import test_cpu as atest

    m = atest.mock_model(torch)
    ctrl_vac = adepth.FinalBlockController(torch, m, lambda ids: "".join(chr(97 + i) for i in ids), "duplicate", "field-v1")
    ctrl_vac.install()
    try:
        m.generate([1, 2, 3], 6)
    finally:
        ctrl_vac.remove()
    sv = ctrl_vac.summary()
    results["depth_vacuous_n_selected_zero"] = sv["n_selected"] == 0
    results["depth_vacuous_branch_equal_all_true_when_zero_selected"] = sv["branch_equal_all"] is True

    m2 = atest.mock_model(torch)
    g_stock, c_stock = m2.generate([1, 2, 3], 8)
    ctrl_obs = adepth.FinalBlockController(torch, m2, lambda ids: "", "observe", "fixed-1-2")
    ctrl_obs.install()
    try:
        g_obs, _ = m2.generate([1, 2, 3], 8)
    finally:
        ctrl_obs.remove()
    ctrl_dup = adepth.FinalBlockController(torch, m2, lambda ids: "", "duplicate", "fixed-1-2")
    ctrl_dup.install()
    try:
        g_dup, c_dup = m2.generate([1, 2, 3], 8)
    finally:
        ctrl_dup.remove()
    so, sd = ctrl_obs.summary(), ctrl_dup.summary()
    results["depth_mock_nonvacuous_parity_ok"] = (
        g_stock == g_obs == g_dup
        and sd["n_selected"] == 2
        and sd["branch_equal_all"]
        and sd["one_entry_per_position"]
        and sd["alias_restored_all"]
        and sd["calls_identity"]
        and {r["k"]: r["committed"] for r in sd["selected"]} == {r["k"]: r["committed"] for r in so["selected"]}
        and bool(torch.equal(c_dup.key_cache[1], c_stock.key_cache[1]))
    )

    # 4. Verify depth.py finish_reason == "length" stale probe.last defect
    m3 = atest.mock_model(torch)
    base_head = m3.lm_head
    probe = Head(base_head, capture=True)
    m3.lm_head = probe
    ctrl_len = adepth.FinalBlockController(torch, m3, lambda ids: "", "duplicate", "fixed-1-2", probe=probe, norm=m3.model.norm)
    ctrl_len.selector = lambda k, txt: k == 7
    ctrl_len.install()
    try:
        g_len, _ = m3.generate([1, 2, 3], 8)
        ctrl_len.finish(g_len, "length")
    finally:
        ctrl_len.remove()
        m3.lm_head = base_head
    s_len = ctrl_len.summary()
    last_deciding = s_len["selected"][0].get("deciding") if s_len["selected"] else None
    results["depth_truncated_last_step_attaches_stale_deciding"] = (
        last_deciding is not None and last_deciding.get("chosen") is None and last_deciding.get("win_is_chosen") is False
    )

    results["cuda_initialized_after"] = torch.cuda.is_initialized()
    if results["cuda_initialized_after"]:
        raise RuntimeError("CUDA became initialized during CPU checks!")
    return results


def check_static_interface_and_supervision_findings() -> dict[str, Any]:
    """Static verification of exact lines for env propagation, continuation modes, and supervision checks."""
    gate_src = (CAND_CODE / "gate.py").read_text(encoding="utf-8")
    cli_src = (CAND_CODE / "cli.py").read_text(encoding="utf-8")
    native_src = (CAND_CODE / "native.py").read_text(encoding="utf-8")
    sup_src = (SUP_CODE / "supervise.py").read_text(encoding="utf-8")

    return {
        "gate_child_env_preserves_pathext": '"PATHEXT"' in gate_src,
        "gate_child_env_strips_cublas_and_thread_pins": (
            "CUBLAS_WORKSPACE_CONFIG" not in gate_src
            and "OMP_NUM_THREADS" not in gate_src
            and "MKL_NUM_THREADS" not in gate_src
        ),
        "cli_predict_hard_requires_fitted": "if not (ns.input and ns.fitted and ns.fitted_sha256):" in cli_src,
        "cli_warmup_label_stale_fixtures_v1": '"warmup": "fixtures-v1 train T2-p0 (excluded)"' in cli_src,
        "native_qualify_depth_theta0_only": 'def qualify_depth(w):' in native_src and 'args["fitted"]' not in native_src.split("def fit(w):")[0],
        "native_predict_hardcodes_6_arms": 'schedule = [(THETA0, "stock"), (THETA0, "duplicate"), (THETA0, "repeat"),' in native_src,
        "supervise_non_gpu_sets_empty_cuda_visible_devices": 'CUDA_VISIBLE_DEVICES=UUID if gpu else ""' in sup_src,
        "supervise_allows_resident_by_exe_name_only": 'allowed={v.casefold() for v in lease["resident_executables"]}' in sup_src,
    }


def main() -> int:
    report = {
        "schema": "wp49-prerun-cpu-checks/1",
        "author_candidate_revision": "3d4b119cb6386dc528f9001ebdcc7f4460c07e6f",
        "supervision_revision": "93a48710b52be3ea2b0869d1893335f32167f32c",
        "reviewer_pre_exposure_freeze": "aa61ce8ab40c617306d8bf9fedb9813118218362",
        "exports": {
            "first_candidate": verify_export_manifest(CAND_EXPORT),
            "supervision": verify_export_manifest(SUP_EXPORT),
        },
        "windows_venv_redirector": check_windows_venv_redirector(),
        "author_fixtures_and_scorers": check_author_fixtures_and_scorers(),
        "torch_cpu_contracts": check_torch_cpu_contracts_and_bugs(),
        "static_findings": check_static_interface_and_supervision_findings(),
    }
    out_path = Path(__file__).resolve().parent / "pre-run-checks.json"
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
