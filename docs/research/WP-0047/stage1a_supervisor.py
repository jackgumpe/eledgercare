"""WP-0047 Stage 1a pure-stdlib direct-stock supervisor and normal CLI entry.

Normal decisive invocation (invoked by eld-coordinator via limited ordinary-user task):
    <@base>/python.exe -I -S -B <@source>/stage1a_supervisor.py run --roots <private_roots.json> --out <fresh_run_dir>

Safe read-only pre-run checks (zero Q0 child launches):
    <@base>/python.exe -I -S -B <@source>/stage1a_supervisor.py check-token
    <@base>/python.exe -I -S -B <@source>/stage1a_supervisor.py verify-manifest --roots <private_roots.json>

Pure Python 3.12.10 standard library + ctypes only. Zero torch/CUDA/third-party
imports, zero network I/O, zero retries, concurrency 1, strict ceilings:
  - 5 serial cold units (u01, u02, c01, c02, c03), 0 retries
  - 300 s route wall / 240 s static preflight hash / 60 s per unit
  - 512 MiB Job commit (0x2200 = KILL_ON_JOB_CLOSE | JOB_MEMORY)
  - 32 MiB output / 4 MiB logs / 128 files / 2 GiB initial / 1 GiB during free disk
  - Ordinary medium non-elevated token (RID == 8192, elevated == 0, admin == False)
    verified independently in Process 1 (outer), Process 2 (unit supervisor),
    and Process 3 (worker).
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import datetime as dt
import hashlib
import hmac
import importlib.util
import json
import os
from pathlib import Path
import secrets
import sys
import time
import traceback
from typing import Any

HERE = Path(__file__).resolve().parent


def _load_sibling(mod_name: str, filename: str) -> Any:
    """Load sibling stdlib module by exact file path without mutating sys.path."""
    path = HERE / filename
    spec = importlib.util.spec_from_file_location(mod_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load sibling {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


win = _load_sibling("_wp47_win_coop", "win_coop.py")
scorer = _load_sibling("_wp47_stage1a_scorer", "stage1a_scorer.py")

MIB = 1 << 20
GIB = 1 << 30
CEILINGS = {
    "scheduled_units": 5,
    "retries": 0,
    "wall_s": 300.0,
    "preflight_hash_s": 240.0,
    "per_unit_s": 60.0,
    "job_commit_bytes": 512 * MIB,
    "output_bytes": 32 * MIB,
    "log_bytes": 4 * MIB,
    "files": 128,
    "disk_free_initial_bytes": 2 * GIB,
    "disk_free_during_bytes": 1 * GIB,
}

UNIT_SPECS: list[dict[str, Any]] = [
    {
        "unit_id": "u01",
        "control_kind": "standard_direct_stock",
        "worker_flags": ["-s", "-P", "-B", "-u"],
        "capture_sys_flags": True,
        "omit_members": [],
    },
    {
        "unit_id": "u02",
        "control_kind": "standard_direct_stock",
        "worker_flags": ["-s", "-P", "-B", "-u"],
        "capture_sys_flags": True,
        "omit_members": [],
    },
    {
        "unit_id": "c01",
        "control_kind": "deliberate_launch_intervention",
        "worker_flags": ["-I", "-B", "-u"],
        "capture_sys_flags": True,
        "omit_members": [],
    },
    {
        "unit_id": "c02",
        "control_kind": "dropped_flag_observation",
        "worker_flags": ["-s", "-P", "-B", "-u"],
        "capture_sys_flags": False,
        "omit_members": [],
    },
    {
        "unit_id": "c03",
        "control_kind": "joint_member_omission",
        "worker_flags": ["-s", "-P", "-B", "-u"],
        "capture_sys_flags": True,
        "omit_members": ["rehearsal-payload.bin"],
    },
]

PER_UNIT_ISOLATED_SUBDIRS = ("tmp", "home", "hf", "modules", "cuda", "torch", "inductor", "xdg")


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _is_relative_to(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _verify_roots_and_out(roots_path: Path, out_dir: Path | None, expected_schema: dict[str, Any]) -> tuple[dict[str, Any], str]:
    roots_sha, _ = win.file_sha256(roots_path)
    roots_doc = win.read_json(roots_path)
    roots = roots_doc["roots"]
    committed = expected_schema["coordinator_roots_commitments"]
    allowed_shas = {v["manifest_sha256"] for v in committed["roles"].values()}
    if roots_sha not in allowed_shas:
        raise ValueError(f"roots.json sha256 {roots_sha} does not match any coordinator commitment in roots-commitments.json")

    # Cross-check live workspace roots-commitments.json when reachable
    for key in ("@worktree", "@repo"):
        rc_path = Path(roots[key]) / "docs" / "coordination" / "WP-0047" / "roots-commitments.json"
        if rc_path.is_file():
            rc_sha, _ = win.file_sha256(rc_path)
            if rc_sha != committed["file_sha256"]:
                raise ValueError(f"roots-commitments.json sha256 mismatch at {rc_path}: {rc_sha}")
            break

    if out_dir is not None:
        out_res = out_dir.resolve()
        if out_res.exists():
            raise FileExistsError(f"--out must be a fresh non-existent directory: {out_res}")
        speed_root = Path(roots["@speed_root"]).resolve()
        if not _is_relative_to(out_res, speed_root):
            raise ValueError("--out must reside strictly inside @speed_root")
        for ro_key in ("@repo", "@worktree", "@q0_root", "@base", "@venv", "@model", "@wheelhouse"):
            ro_path = Path(roots[ro_key]).resolve()
            if _is_relative_to(out_res, ro_path) or _is_relative_to(ro_path, out_res):
                raise ValueError(f"--out overlaps read-only root {ro_key}")
    return roots_doc, roots_sha


def _guard_frozen_sources(held: ExitStack, source_manifest: dict[str, Any]) -> dict[str, str]:
    """Open FILE_SHARE_READ handles on all frozen source files and verify SHA-256."""
    verified: dict[str, str] = {}
    for fname, meta in sorted(source_manifest["files"].items()):
        fp = HERE / fname
        if not fp.is_file():
            raise FileNotFoundError(f"missing frozen source file: {fname}")
        h = win.file_open(fp, win.GENERIC_READ, win.FILE_SHARE_READ, win.OPEN_EXISTING)
        held.callback(win.close_handle, h)
        with win.as_stream(win.read_view(win.SELF_PROCESS, h)) as stream:
            got_sha = hashlib.file_digest(stream, "sha256").hexdigest()
        if got_sha != meta["sha256"]:
            raise ValueError(f"frozen source digest mismatch for {fname}: {got_sha} != {meta['sha256']}")
        verified[fname] = got_sha
    return verified


def _inventory_dir(out_dir: Path) -> tuple[int, int, int]:
    files = [p for p in out_dir.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)
    log_bytes = sum(p.stat().st_size for p in files if p.suffix == ".log")
    return len(files), total_bytes, log_bytes


def _check_runtime_ceilings(out_dir: Path, start_mono: float, *, reserve_bytes: int = 256 * 1024) -> None:
    if time.monotonic() - start_mono > CEILINGS["wall_s"]:
        raise TimeoutError(f"route exceeded {CEILINGS['wall_s']}s wall ceiling")
    if win.disk_free_bytes(out_dir) < CEILINGS["disk_free_during_bytes"]:
        raise RuntimeError("during-run disk headroom fell below 1 GiB")
    n_files, total_bytes, log_bytes = _inventory_dir(out_dir)
    if n_files >= CEILINGS["files"]:
        raise RuntimeError(f"file count {n_files} reached ceiling {CEILINGS['files']}")
    if total_bytes + reserve_bytes > CEILINGS["output_bytes"]:
        raise RuntimeError(f"output bytes {total_bytes} reached ceiling {CEILINGS['output_bytes']}")
    if log_bytes > CEILINGS["log_bytes"]:
        raise RuntimeError(f"log bytes {log_bytes} reached ceiling {CEILINGS['log_bytes']}")


def _build_os_passthrough_receipt(roots: dict[str, str]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Capture Process 1 ordinary-user OS pass-through 7 keys & expanded PATH (R-F3, R-F4)."""
    raw_env = win.get_raw_env_pairs()
    # Case-insensitive lookup preserving exact value from ordinary-user OS environment
    by_upper = {k.upper(): v for k, v in raw_env.items()}
    os_vals: dict[str, str | None] = {}
    for k in scorer.OS_PASSTHROUGH_7:
        os_vals[k] = raw_env.get(k, by_upper.get(k.upper()))
    sr = os_vals.get("SystemRoot")
    if not sr:
        raise RuntimeError("SystemRoot missing from ordinary-user supervisor OS environment")
    expanded_path = scorer.expand_stage1a_path(sr)

    private_receipt = {
        "schema": "wp0047-stage1a-os-passthrough-private/1",
        "captured_utc": _utc_now(),
        "os_passthrough_7": os_vals,
        "expanded_stage1a_path": expanded_path,
        "bridge_projection_sha256": {
            **{k: (hashlib.sha256(v.encode("utf-8")).hexdigest() if v is not None else None) for k, v in os_vals.items()},
            "PATH": hashlib.sha256(expanded_path.encode("utf-8")).hexdigest(),
        },
    }
    public_projection = {
        "schema": "wp0047-stage1a-os-passthrough-public/1",
        "classification": "bound_relational_with_bridge_projection",
        "non_sensitive_values": {
            "OS": os_vals.get("OS"),
            "NUMBER_OF_PROCESSORS": os_vals.get("NUMBER_OF_PROCESSORS"),
            "PROCESSOR_ARCHITECTURE": os_vals.get("PROCESSOR_ARCHITECTURE"),
            "PATHEXT": os_vals.get("PATHEXT"),
            "SystemRoot_normalized": "@system_root",
            "windir_normalized": "@system_root" if (os_vals.get("windir") or "").lower() == sr.lower() else "differs_from_system_root",
            "ComSpec_normalized": "@system_root/system32/cmd.exe"
            if (os_vals.get("ComSpec") or "").lower() == f"{sr.lower()}\\system32\\cmd.exe"
            else "non_standard_comspec",
            "PATH_normalized": "@system_root\\System32;@system_root",
        },
        "bridge_projection_sha256": private_receipt["bridge_projection_sha256"],
    }
    win.check_public_hygiene(json.dumps(public_projection, sort_keys=True), "os_passthrough_public")
    return private_receipt, public_projection


def _run_static_preflight(
    roots: dict[str, str],
    out_dir: Path,
    expected_schema: dict[str, Any],
    start_mono: float,
    roots_sha256: str,
    guarded_sources: dict[str, str],
) -> dict[str, Any]:
    """Bounded read-only streaming SHA-256 preflight (ceiling 240 s; zero imports)."""
    preflight_start = time.monotonic()
    pins = expected_schema["static_pins"]
    failed: list[str] = []

    def guard_tick() -> None:
        now = time.monotonic()
        if now - preflight_start > CEILINGS["preflight_hash_s"]:
            raise TimeoutError(f"preflight exceeded {CEILINGS['preflight_hash_s']}s ceiling")
        if now - start_mono > CEILINGS["wall_s"]:
            raise TimeoutError(f"route exceeded {CEILINGS['wall_s']}s wall ceiling")
        if win.disk_free_bytes(out_dir) < CEILINGS["disk_free_during_bytes"]:
            raise RuntimeError("disk headroom below 1 GiB during preflight")

    base_dir = Path(roots["@base"]).resolve()
    venv_dir = Path(roots["@venv"]).resolve()
    model_dir = Path(roots["@model"]).resolve()
    wh_dir = Path(roots["@wheelhouse"]).resolve()
    wt_dir = Path(roots["@worktree"]).resolve()
    repo_dir = Path(roots["@repo"]).resolve()

    def repo_file(rel: str) -> Path:
        p = wt_dir / rel
        return p if p.is_file() else (repo_dir / rel)

    base_exe_sha, base_exe_sz = win.file_sha256(base_dir / "python.exe", on_chunk=guard_tick)
    if base_exe_sha != pins["base_python_sha256"]:
        failed.append("static.python.base_exe")

    venv_exe_sha, venv_exe_sz = win.file_sha256(venv_dir / "Scripts" / "python.exe", on_chunk=guard_tick)
    if venv_exe_sha != pins["venv_launcher_sha256"]:
        failed.append("static.python.venv_launcher")

    cfg_sha, cfg_sz = win.file_sha256(venv_dir / "pyvenv.cfg", on_chunk=guard_tick)
    if cfg_sha != pins["pyvenv_cfg"]["sha256"] or cfg_sz != pins["pyvenv_cfg"]["bytes"]:
        failed.append("static.venv.pyvenv_cfg")

    venv_pth: dict[str, dict[str, Any]] = {}
    for pth in sorted(venv_dir.rglob("*.pth")):
        if pth.is_file():
            psha, psz = win.file_sha256(pth, on_chunk=guard_tick)
            venv_pth[pth.relative_to(venv_dir).as_posix()] = {"sha256": psha, "bytes": psz}
    if venv_pth != pins["venv_pth_inventory"]:
        failed.append("static.venv.pth_inventory")

    base_pth: dict[str, dict[str, Any]] = {}
    for pat in ("*.pth", "*._pth", "*sitecustomize*", "*usercustomize*"):
        for f in sorted(base_dir.rglob(pat)):
            if f.is_file():
                fsha, fsz = win.file_sha256(f, on_chunk=guard_tick)
                base_pth[f.relative_to(base_dir).as_posix()] = {"sha256": fsha, "bytes": fsz}
    if base_pth:
        failed.append("static.base.unexpected_startup_files")

    venv_customize = [
        f.relative_to(venv_dir).as_posix()
        for pat in ("*sitecustomize*", "*usercustomize*")
        for f in sorted(venv_dir.rglob(pat))
        if f.is_file()
    ]
    if venv_customize:
        failed.append("static.venv.unexpected_customize_files")

    # 5 runtime files on disk (read-only, zero imports!)
    rt_results: dict[str, dict[str, Any]] = {}
    for rel, want_sha in sorted(pins["runtime_5_sha256"].items()):
        fp = venv_dir / "Lib" / "site-packages" / rel
        if not fp.is_file():
            rt_results[rel] = {"matched": False, "state": "absent"}
            failed.append(f"static.runtime.{rel}")
        else:
            rsha, rsz = win.file_sha256(fp, on_chunk=guard_tick)
            ok = rsha == want_sha
            rt_results[rel] = {"matched": ok, "sha256": rsha, "bytes": rsz}
            if not ok:
                failed.append(f"static.runtime.{rel}")

    # 18 model files
    model_results: dict[str, dict[str, Any]] = {}
    for fname, want in sorted(pins["model_18_files"].items()):
        fp = model_dir / fname
        if not fp.is_file():
            model_results[fname] = {"matched": False, "state": "absent"}
            failed.append(f"static.model.{fname}")
        else:
            msha, msz = win.file_sha256(fp, on_chunk=guard_tick)
            ok = msha == want["sha256"] and msz == want["bytes"]
            model_results[fname] = {"matched": ok, "sha256": msha, "bytes": msz}
            if not ok:
                failed.append(f"static.model.{fname}")

    # 32 wheels
    wheel_results: dict[str, dict[str, Any]] = {}
    for wname, want in sorted(pins["wheelhouse_32_wheels"].items()):
        fp = wh_dir / wname
        if not fp.is_file():
            wheel_results[wname] = {"matched": False, "state": "absent"}
            failed.append(f"static.wheelhouse.{wname}")
        else:
            wsha, wsz = win.file_sha256(fp, on_chunk=guard_tick)
            ok = wsha == want["sha256"] and wsz == want["size"]
            wheel_results[wname] = {"matched": ok, "sha256": wsha, "bytes": wsz}
            if not ok:
                failed.append(f"static.wheelhouse.{wname}")

    # 6 WP-0043 local closure files (read-only hash only, NOT imported!)
    closure_results: dict[str, dict[str, Any]] = {}
    for mfile, want in sorted(pins["wp0043_local_closure_6"].items()):
        fp = repo_file(want["repo_path"])
        if not fp.is_file():
            closure_results[mfile] = {"matched": False, "state": "absent"}
            failed.append(f"static.local_closure.{mfile}")
        else:
            csha, csz = win.file_sha256(fp, on_chunk=guard_tick)
            ok = csha == want["sha256"]
            closure_results[mfile] = {"matched": ok, "sha256": csha, "bytes": csz}
            if not ok:
                failed.append(f"static.local_closure.{mfile}")

    # 2 dev PDFs
    pdf_results: dict[str, dict[str, Any]] = {}
    for fam, want in sorted(pins["dev_inputs_2"].items()):
        fp = repo_file(want["path"])
        if not fp.is_file():
            pdf_results[fam] = {"matched": False, "state": "absent"}
            failed.append(f"static.input.{fam}")
        else:
            psha, psz = win.file_sha256(fp, on_chunk=guard_tick)
            ok = psha == want["sha256"]
            pdf_results[fam] = {"matched": ok, "sha256": psha, "bytes": psz}
            if not ok:
                failed.append(f"static.input.{fam}")

    rec = {
        "schema": "wp0047-stage1a-preflight/1",
        "completed_utc": _utc_now(),
        "elapsed_s": round(time.monotonic() - preflight_start, 4),
        "roots_manifest_sha256": roots_sha256,
        "guarded_sources": guarded_sources,
        "pinned_model_revision": pins["pinned_model_revision"],
        "python": {
            "base_exe_sha256": base_exe_sha,
            "base_exe_bytes": base_exe_sz,
            "venv_launcher_sha256": venv_exe_sha,
            "venv_launcher_bytes": venv_exe_sz,
            "venv_launcher_executed": False,
        },
        "venv_startup_files": {
            "pyvenv_cfg": {"sha256": cfg_sha, "bytes": cfg_sz},
            "venv_pth_files": venv_pth,
            "base_unexpected_startup_files": base_pth,
            "venv_customize_files": venv_customize,
        },
        "runtime_5_files": rt_results,
        "model_18_files_count": len(model_results),
        "model_18_files_matched": sum(1 for v in model_results.values() if v.get("matched")),
        "model_18_files": model_results,
        "wheelhouse_32_count": len(wheel_results),
        "wheelhouse_32_matched": sum(1 for v in wheel_results.values() if v.get("matched")),
        "wheelhouse_32_wheels": wheel_results,
        "wp0043_local_closure_6": closure_results,
        "dev_inputs_2": pdf_results,
        "failed_static_keys": failed,
        "all_static_pins_matched": len(failed) == 0,
    }
    win.check_public_hygiene(json.dumps(rec, sort_keys=True), "preflight")
    return rec


# =============================================================================
# Process 2: Per-Unit Direct Supervisor (_unit_supervisor)
# =============================================================================

def _run_unit_supervisor(arm_dir: Path, roots_path: Path, os_receipt_path: Path) -> int:
    """Process 2: ordinary-user direct supervisor launching Process 3 (stage1a_worker.py)."""
    startup_cut_ns = win.clock()
    token = win.ordinary()
    if not sys.flags.isolated or not sys.flags.no_site or "site" in sys.modules:
        raise RuntimeError("unit supervisor requires -I -S -B without site")

    arm_dir = arm_dir.resolve()
    roots = win.read_json(roots_path)["roots"]
    os_receipt = win.read_json(os_receipt_path)
    req = win.read_json(arm_dir / "unit-request.json")

    base_exe = Path(roots["@base"]).resolve() / "python.exe"
    venv_dir = Path(roots["@venv"]).resolve()
    worker_py = HERE / "stage1a_worker.py"

    # Build exact 33-key e_launch (32 child allowlist incl. SETUPTOOLS_USE_DISTUTILS=stdlib + __PYVENV_LAUNCHER__)
    e_launch, _ = scorer._expected_env_for_unit(arm_dir, roots, os_receipt)
    if len(e_launch) != 33:
        raise RuntimeError(f"expected 33 launch keys, got {len(e_launch)}")

    worker_argv = [str(base_exe), *req["worker_flags"], str(worker_py)]

    trace: dict[str, Any] = {}
    sup_held: dict[str, Any] = {}
    held_member_views: dict[str, int] = {}

    with ExitStack() as guard:
        # Hold pre-launch FILE_SHARE_READ guards on base exe, worker script, pyvenv.cfg, and distutils-precedence.pth
        for gpath in (
            base_exe,
            worker_py,
            venv_dir / "pyvenv.cfg",
            venv_dir / "Lib" / "site-packages" / "distutils-precedence.pth",
        ):
            gh = win.file_open(gpath, win.GENERIC_READ, win.FILE_SHARE_READ, win.OPEN_EXISTING)
            guard.callback(win.close_handle, gh)

        def on_worker_tick(child_handle: int, events: dict[str, Any]) -> None:
            if sup_held or not (arm_dir / "worker.json").is_file():
                return
            wmsg = win.read_json(arm_dir / "worker.json")
            c_inst = win.process_instance(child_handle)
            if wmsg["instance"] != c_inst or wmsg["instance"] != events["image"]["event_instance"]:
                raise ValueError("worker read-view transfer lacks creation instance join")
            pulled_members: dict[str, Any] = {}
            for mname, mrec in sorted(wmsg["members"].items()):
                vh = win.read_view(child_handle, int(mrec["view_handle"]))
                guard.callback(win.close_handle, vh)
                held_member_views[mname] = vh
                vmeta = win.identity_and_links(vh)
                pulled_members[mname] = {
                    "view_handle": vh,
                    "object": vmeta["object"],
                    "n_links": vmeta["n_links"],
                    "desired": win.GENERIC_READ,
                    "pulled_ns": win.clock(),
                }
            sup_held.update(
                schema="wp0047-stage1a-supervisor-held/1",
                from_instance=c_inst,
                pulled_ns=win.clock(),
                members=pulled_members,
            )
            win.publish_json_atomic(arm_dir / "supervisor-held.json", sup_held)

        try:
            win.launch(
                worker_argv,
                arm_dir,
                e_launch,
                on_worker_tick,
                trace,
                expected_base_exe=base_exe,
                job_commit_bytes=CEILINGS["job_commit_bytes"],
                timeout_s=50.0,
                require_ordinary=True,
            )
        finally:
            win.save_json_exclusive(arm_dir / "child-call.json", trace)

        if not sup_held:
            raise RuntimeError("missing worker cooperative handoff")

        # While STILL holding all pulled member read views, verify fresh FILE_SHARE_READ opens and HMAC-seal I_r
        sealed_members_info: dict[str, Any] = {}
        views_export: dict[str, Any] = {}
        for mname, vh in sorted(held_member_views.items()):
            fresh = win.fresh_read_exclusive(arm_dir / "members" / mname)
            vmeta = win.identity_and_links(vh)
            if fresh["object"] != vmeta["object"] or fresh["n_links"] != 1:
                raise RuntimeError(f"supervisor read-view/fresh-open mismatch on {mname}")
            sealed_members_info[mname] = {
                "object": fresh["object"],
                "n_links": fresh["n_links"],
                "size": fresh["size"],
                "sha256": fresh["sha256"],
                "filesystem": fresh["filesystem"],
            }
            views_export[mname] = {
                "view_handle": vh,
                "object": vmeta["object"],
                "n_links": vmeta["n_links"],
            }

        receipt = {
            "schema": "wp0047-stage1a-inventory-receipt/1",
            "unit_id": req["unit_id"],
            "nonce": secrets.token_hex(16),
            "supervisor_instance": win.current_instance(),
            "worker_instance": trace["returned_instance"],
            "sealed_keys": sorted(sealed_members_info.keys()),
            "members": sealed_members_info,
        }
        secret = secrets.token_bytes(32)
        with (arm_dir / "key.bin").open("xb") as kf:
            kf.write(secret)
        mac_hex = hmac.digest(secret, win.canonical_encode(receipt), "sha256").hex()

        sup_msg = {
            "schema": "wp0047-stage1a-supervisor-handoff/1",
            "unit_id": req["unit_id"],
            "instance": win.current_instance(),
            "token": token,
            "snapshot": {
                "startup_cut_ns": startup_cut_ns,
                "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site,
                "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "site_loaded": "site" in sys.modules,
            },
            "views": views_export,
            "receipt": receipt,
            "mac": mac_hex,
            "signed_ns": win.clock(),
        }
        win.publish_json_atomic(arm_dir / "supervisor.json", sup_msg)
        win.wait_for_file(arm_dir / "scorer-held.json", timeout_s=30.0)
    return 0


# =============================================================================
# Process 1: Outer Orchestrator, Recorder, and Scorer (run)
# =============================================================================

def _execute_one_unit(
    spec: dict[str, Any],
    *,
    out_dir: Path,
    roots_path: Path,
    roots: dict[str, str],
    os_receipt_path: Path,
    os_receipt: dict[str, Any],
    expected_schema: dict[str, Any],
    preflight: dict[str, Any],
    source_manifest: dict[str, Any],
    initial_image_obj: list[int],
    guarded_sources: dict[str, str],
    outer_token: dict[str, Any],
    start_mono: float,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    unit_id = spec["unit_id"]
    unit_start = time.monotonic()
    _check_runtime_ceilings(out_dir, start_mono)

    arm_dir = out_dir / unit_id
    arm_dir.mkdir(exist_ok=False)
    (arm_dir / "members").mkdir(exist_ok=False)
    # Create all 8 isolated per-unit subdirs OUTSIDE env_for() (fixes worker43.py L200 side effect)
    for sub in PER_UNIT_ISOLATED_SUBDIRS:
        (arm_dir / sub).mkdir(exist_ok=False)

    payload_hex = hashlib.sha256(f"wp0047-stage1a-inert-payload-{unit_id}".encode("ascii")).hexdigest()[:32]
    unit_req = {
        "schema": "wp0047-stage1a-unit-request/1",
        "unit_id": unit_id,
        "control_kind": spec["control_kind"],
        "worker_flags": spec["worker_flags"],
        "capture_sys_flags": spec["capture_sys_flags"],
        "omit_members": spec["omit_members"],
        "expected_members": list(expected_schema["expected_members_per_unit"]),
        "payload_hex": payload_hex,
        "run_root": str(out_dir.resolve()),
        "roots": roots,
    }
    win.save_json_exclusive(arm_dir / "unit-request.json", unit_req)

    base_exe = Path(roots["@base"]).resolve() / "python.exe"
    sup_argv = [
        str(base_exe),
        "-I",
        "-S",
        "-B",
        str((HERE / "stage1a_supervisor.py").resolve()),
        "_unit_supervisor",
        "--arm",
        str(arm_dir.resolve()),
        "--roots",
        str(roots_path.resolve()),
        "--os-receipt",
        str(os_receipt_path.resolve()),
    ]
    # Minimal closed -I -S -B environment for Process 2 (unit supervisor)
    sup_env = {k: v for k, v in os_receipt["os_passthrough_7"].items() if v is not None}
    sup_env.update(
        {
            "PATH": os_receipt["expanded_stage1a_path"],
            "TEMP": str((arm_dir / "tmp").resolve()),
            "TMP": str((arm_dir / "tmp").resolve()),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
    )

    outer_trace: dict[str, Any] = {}
    scorer_held: dict[str, Any] = {}
    scorer_rec: dict[str, Any] = {}

    with ExitStack() as held:
        def on_sup_tick(sup_handle: int, events: dict[str, Any]) -> None:
            if scorer_held or not (arm_dir / "supervisor.json").is_file():
                return
            smsg = win.read_json(arm_dir / "supervisor.json")
            s_inst = win.process_instance(sup_handle)
            if smsg["instance"] != s_inst or smsg["instance"] != events["image"]["event_instance"]:
                raise ValueError("supervisor read-view transfer lacks creation instance join")

            pulled_members: dict[str, Any] = {}
            pulled_handles: dict[str, int] = {}
            for mname, vrec in sorted(smsg["views"].items()):
                vh = win.read_view(sup_handle, int(vrec["view_handle"]))
                held.callback(win.close_handle, vh)
                pulled_handles[mname] = vh
                vmeta = win.identity_and_links(vh)
                pulled_members[mname] = {
                    "view_handle": vh,
                    "object": vmeta["object"],
                    "n_links": vmeta["n_links"],
                    "desired": win.GENERIC_READ,
                    "pulled_ns": win.clock(),
                }
            pulled_at = win.clock()

            # Verify HMAC-SHA256 seal
            key_bytes = (arm_dir / "key.bin").read_bytes()
            calc_mac = hmac.digest(key_bytes, win.canonical_encode(smsg["receipt"]), "sha256")
            authentic = hmac.compare_digest(calc_mac, bytes.fromhex(smsg["mac"]))
            verified_ns = win.clock()

            # Independently enumerate @arm/members/ and fresh-open EVERY file with FILE_SHARE_READ ONLY!
            actual_files = sorted(p.name for p in (arm_dir / "members").iterdir() if p.is_file())
            fresh_reads: dict[str, Any] = {}
            for fname in actual_files:
                fresh_reads[fname] = win.fresh_read_exclusive(arm_dir / "members" / fname)

            end_guards: dict[str, Any] = {}
            for mname, vh in sorted(pulled_handles.items()):
                em = win.identity_and_links(vh)
                end_guards[mname] = {"object": em["object"], "n_links": em["n_links"], "at": win.clock()}

            scorer_rec.update(
                authentic=authentic,
                verified_ns=verified_ns,
                read_keys=actual_files,
                fresh_reads=fresh_reads,
                end_guards=end_guards,
            )
            scorer_held.update(
                schema="wp0047-stage1a-scorer-held/1",
                from_instance=s_inst,
                pulled_ns=pulled_at,
                members=pulled_members,
            )
            win.publish_json_atomic(arm_dir / "scorer-held.json", scorer_held)

        remaining_wall = max(5.0, CEILINGS["wall_s"] - (time.monotonic() - start_mono))
        unit_timeout = min(CEILINGS["per_unit_s"], remaining_wall)
        try:
            win.launch(
                sup_argv,
                arm_dir,
                sup_env,
                on_sup_tick,
                outer_trace,
                expected_base_exe=base_exe,
                job_commit_bytes=CEILINGS["job_commit_bytes"],
                timeout_s=unit_timeout,
                require_ordinary=True,
            )
        finally:
            win.save_json_exclusive(arm_dir / "supervisor-call.json", outer_trace)

    # Normalize worker LOAD_DLL_DEBUG_EVENT paths for independent scoring
    child_call = win.read_json(arm_dir / "child-call.json")
    pairs = win.build_root_pairs(
        roots,
        arm_dir=arm_dir,
        run_root=out_dir,
        script_dir=HERE,
        system_root=os_receipt["os_passthrough_7"]["SystemRoot"],
    )
    dlls_norm = [
        win.normalize_path_str(p, pairs) if p else None for p in child_call.get("loaded_dll_paths", [])
    ]
    scorer_doc = {
        "schema": "wp0047-stage1a-scorer-capture/1",
        "unit_id": unit_id,
        "initial_image_object": initial_image_obj,
        "script_hashes": guarded_sources,
        "outer_token": outer_token,
        "worker_loaded_dlls_normalized": dlls_norm,
        **scorer_rec,
    }
    win.save_json_exclusive(arm_dir / "scorer.json", scorer_doc)

    # Commit all raw files in @arm BEFORE invoking independent case-blind scorer!
    raw_comm = {
        f.relative_to(arm_dir).as_posix(): win.file_sha256(f)[0]
        for f in sorted(arm_dir.rglob("*"))
        if f.is_file()
    }
    win.save_json_exclusive(arm_dir / "raw-commitments.json", raw_comm)

    unit_score, unit_witness = scorer.score_unit(
        arm_dir,
        roots=roots,
        expected_schema=expected_schema,
        preflight=preflight,
        os_receipt=os_receipt,
        source_manifest=source_manifest,
    )
    win.save_json_exclusive(arm_dir / "unit-score.json", unit_score)
    win.save_json_exclusive(arm_dir / "unit-witness.json", unit_witness)

    unit_timing = {
        "unit_id": unit_id,
        "elapsed_s": round(time.monotonic() - unit_start, 4),
        "verdict": unit_score["verdict"],
        "outer_peak_job_commit_bytes": outer_trace.get("peak_job_commit_bytes"),
        "worker_peak_job_commit_bytes": child_call.get("peak_job_commit_bytes"),
    }
    return unit_score, unit_witness, unit_timing


def _cmd_run(roots_path: Path, out_dir: Path) -> int:
    start_mono = time.monotonic()
    start_utc = _utc_now()

    # 1. Immediate privilege, interpreter flag, roots commitment, and disk checks BEFORE creating --out
    outer_token = win.ordinary()
    if not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode or "site" in sys.modules:
        raise RuntimeError("outer supervisor must be launched with base CPython -I -S -B")

    expected_schema = win.read_json(HERE / "expected-live-schema.json")
    source_manifest = win.read_json(HERE / "source-manifest.json")
    roots_doc, roots_sha256 = _verify_roots_and_out(roots_path, out_dir, expected_schema)
    roots = roots_doc["roots"]

    base_exe = Path(roots["@base"]).resolve() / "python.exe"
    if Path(sys.executable).resolve() != base_exe or sys.version_info[:3] != (3, 12, 10):
        raise RuntimeError("outer supervisor must run on pinned CPython 3.12.10 @base/python.exe")

    if win.disk_free_bytes(out_dir.parent) < CEILINGS["disk_free_initial_bytes"]:
        raise RuntimeError("initial free disk space below 2 GiB ceiling")

    out_dir = out_dir.resolve()
    errors: dict[str, str] = {}
    unit_timings: list[dict[str, Any]] = []
    preflight: dict[str, Any] | None = None
    os_public: dict[str, Any] | None = None

    with ExitStack() as held:
        # Hold base exe & frozen sources read-guarded for the entire run
        exe_h = win.file_open(base_exe, win.GENERIC_READ, win.FILE_SHARE_READ, win.OPEN_EXISTING)
        held.callback(win.close_handle, exe_h)
        initial_image_obj = win.identity_and_links(exe_h)["object"]
        guarded_sources = _guard_frozen_sources(held, source_manifest)

        # Create fresh exclusive output directory
        out_dir.mkdir(exist_ok=False)
        log_path = out_dir / "supervisor.log"

        def log_line(msg: str) -> None:
            line = f"[{_utc_now()}] {msg}\n"
            with log_path.open("ab") as lf:
                lf.write(line.encode("utf-8"))

        log_line(f"Stage 1a run started; roots_sha256={roots_sha256}; token={outer_token}")

        try:
            os_private, os_public = _build_os_passthrough_receipt(roots)
            os_receipt_path = out_dir / "os-passthrough-receipt.json"
            win.save_json_exclusive(os_receipt_path, os_private)

            log_line("Starting bounded read-only static preflight (240s ceiling)...")
            preflight = _run_static_preflight(roots, out_dir, expected_schema, start_mono, roots_sha256, guarded_sources)
            win.save_json_exclusive(out_dir / "preflight.json", preflight)
            log_line(
                f"Preflight finished in {preflight['elapsed_s']}s; all_static_pins_matched={preflight['all_static_pins_matched']}"
            )
            if not preflight["all_static_pins_matched"]:
                raise RuntimeError(f"static preflight failed on keys: {preflight['failed_static_keys']}")

            for spec in UNIT_SPECS:
                uid = spec["unit_id"]
                log_line(f"Starting cold unit {uid} ({spec['control_kind']})...")
                try:
                    u_score, _, u_time = _execute_one_unit(
                        spec,
                        out_dir=out_dir,
                        roots_path=roots_path,
                        roots=roots,
                        os_receipt_path=os_receipt_path,
                        os_receipt=os_private,
                        expected_schema=expected_schema,
                        preflight=preflight,
                        source_manifest=source_manifest,
                        initial_image_obj=initial_image_obj,
                        guarded_sources=guarded_sources,
                        outer_token=outer_token,
                        start_mono=start_mono,
                    )
                    unit_timings.append(u_time)
                    log_line(f"Completed unit {uid}: verdict={u_score['verdict']} elapsed={u_time['elapsed_s']}s")
                except BaseException:
                    errors[uid] = traceback.format_exc()
                    log_line(f"ERROR in unit {uid}: halting immediately (0 retries)")
                    break

            run_score = scorer.score_run(
                out_dir,
                roots=roots,
                expected_schema=expected_schema,
                source_manifest=source_manifest,
            )
            win.save_json_exclusive(out_dir / "results.json", run_score)

            public_summary = {
                "schema": "wp0047-stage1a-public-summary/1",
                "started_utc": start_utc,
                "completed_utc": _utc_now(),
                "roots_manifest_sha256": roots_sha256,
                "source_dir_matches_roots_source": HERE.resolve() == Path(roots["@source"]).resolve(),
                "guarded_sources": guarded_sources,
                "os_passthrough_public": os_public,
                "preflight_summary": {
                    "elapsed_s": preflight["elapsed_s"],
                    "all_static_pins_matched": preflight["all_static_pins_matched"],
                    "model_18_files_matched": preflight["model_18_files_matched"],
                    "wheelhouse_32_matched": preflight["wheelhouse_32_matched"],
                    "failed_static_keys": preflight["failed_static_keys"],
                },
                "scheduled_units": run_score["scheduled_units"],
                "completed_units": run_score["completed_units"],
                "unattempted_units": run_score["unattempted_units"],
                "verdict_counts": run_score["verdict_counts"],
                "expected_unit_verdicts": run_score["expected_unit_verdicts"],
                "observed_unit_verdicts": run_score["observed_unit_verdicts"],
                "per_unit_verdict_matches_expected": run_score["per_unit_verdict_matches_expected"],
                "distinct_supervisors": run_score["distinct_supervisors"],
                "distinct_workers": run_score["distinct_workers"],
                "distinct_protected_ntfs_objects": run_score["distinct_protected_ntfs_objects"],
                "cross_unit_conflicts": run_score["cross_unit_conflicts"],
                "route_qualified_stage1a": run_score["route_qualified_stage1a"],
                "unit_timings": unit_timings,
                "witnesses": run_score["witnesses"],
            }
            win.check_public_hygiene(json.dumps(public_summary, sort_keys=True), "public-summary.json")
            win.save_json_exclusive(out_dir / "public-summary.json", public_summary)
        except BaseException:
            errors["_top_level"] = traceback.format_exc()
            log_line("TOP-LEVEL FAILURE; fencing partial artifacts (0 retries)")
        finally:
            if not (out_dir / "errors.json").exists():
                win.save_json_exclusive(out_dir / "errors.json", errors)
            n_files, total_bytes, log_bytes = _inventory_dir(out_dir)
            elapsed_total = round(time.monotonic() - start_mono, 4)
            free_end = win.disk_free_bytes(out_dir)
            peak_job = max(
                [0]
                + [
                    int(x)
                    for ut in unit_timings
                    for x in (ut.get("outer_peak_job_commit_bytes"), ut.get("worker_peak_job_commit_bytes"))
                    if isinstance(x, int)
                ]
            )
            ceilings_ok = (
                elapsed_total <= CEILINGS["wall_s"]
                and (n_files + 2) <= CEILINGS["files"]
                and total_bytes <= CEILINGS["output_bytes"]
                and log_bytes <= CEILINGS["log_bytes"]
                and free_end >= CEILINGS["disk_free_during_bytes"]
                and peak_job <= CEILINGS["job_commit_bytes"]
            )
            cap = {
                "schema": "wp0047-stage1a-capacities/1",
                "started_utc": start_utc,
                "ended_utc": _utc_now(),
                "elapsed_wall_s": elapsed_total,
                "preflight_s": preflight["elapsed_s"] if preflight else None,
                "unit_timings": unit_timings,
                "files_before_cap_and_commitments": n_files,
                "files_final_including_cap_and_commitments": n_files + 2,
                "output_bytes_before_cap": total_bytes,
                "log_bytes": log_bytes,
                "disk_free_end_bytes": free_end,
                "peak_job_commit_bytes": peak_job,
                "ceilings": CEILINGS,
                "all_ceilings_satisfied": ceilings_ok,
                "error_keys": sorted(errors.keys()),
            }
            if not (out_dir / "capacities.json").exists():
                win.save_json_exclusive(out_dir / "capacities.json", cap)
            all_comm = {
                f.relative_to(out_dir).as_posix(): win.file_sha256(f)[0]
                for f in sorted(out_dir.rglob("*"))
                if f.is_file()
            }
            if not (out_dir / "private-commitments.json").exists():
                win.save_json_exclusive(out_dir / "private-commitments.json", all_comm)

    if errors or not ceilings_ok:
        return 1
    final_res = win.read_json(out_dir / "results.json")
    return 0 if final_res.get("route_qualified_stage1a") else 1


def _cmd_check_token() -> int:
    st = win.token_state()
    try:
        win.ordinary()
        out = {"ordinary_ok": True, "token": st}
        print(json.dumps(out, sort_keys=True))
        return 0
    except PermissionError as exc:
        out = {"ordinary_ok": False, "token": st, "refusal": str(exc)}
        print(json.dumps(out, sort_keys=True))
        return 3


def _cmd_verify_manifest(roots_path: Path) -> int:
    """Safe read-only static verification of source-manifest, roots commitment, ready-plan, and Q0 startup files.

    Launches ZERO child processes and touches ZERO Q0 runtime imports.
    """
    expected_schema = win.read_json(HERE / "expected-live-schema.json")
    source_manifest = win.read_json(HERE / "source-manifest.json")
    roots_doc, roots_sha = _verify_roots_and_out(roots_path, None, expected_schema)
    roots = roots_doc["roots"]

    with ExitStack() as held:
        guarded = _guard_frozen_sources(held, source_manifest)

    # Check static Q0 startup files read-only
    venv_dir = Path(roots["@venv"]).resolve()
    cfg_sha, cfg_sz = win.file_sha256(venv_dir / "pyvenv.cfg")
    pth_sha, pth_sz = win.file_sha256(venv_dir / "Lib" / "site-packages" / "distutils-precedence.pth")
    pins = expected_schema["static_pins"]
    if cfg_sha != pins["pyvenv_cfg"]["sha256"] or cfg_sz != pins["pyvenv_cfg"]["bytes"]:
        raise ValueError("pyvenv.cfg static commitment mismatch")
    want_pth = pins["venv_pth_inventory"]["Lib/site-packages/distutils-precedence.pth"]
    if pth_sha != want_pth["sha256"] or pth_sz != want_pth["bytes"]:
        raise ValueError("distutils-precedence.pth static commitment mismatch")

    # Check private ready-plan.json if present alongside roots.json
    rp_info = source_manifest.get("private_ready_plan", {})
    rp_path = roots_path.resolve().parent / rp_info.get("filename", "ready-plan.json")
    rp_verified = None
    if rp_path.is_file():
        rp_sha, _ = win.file_sha256(rp_path)
        rp_verified = rp_sha == rp_info.get("sha256")
        if not rp_verified:
            raise ValueError(f"ready-plan.json sha256 mismatch: {rp_sha} != {rp_info.get('sha256')}")

    # Check public hygiene across all files in docs/research/WP-0047
    hygiene_checked = 0
    for fp in sorted(HERE.rglob("*")):
        if fp.is_file() and fp.suffix in (".py", ".json", ".md", ".txt"):
            win.check_public_hygiene(fp.read_text(encoding="utf-8"), fp.name)
            hygiene_checked += 1

    print(
        json.dumps(
            {
                "verified": True,
                "roots_manifest_sha256": roots_sha,
                "frozen_source_files_verified": len(guarded),
                "pyvenv_cfg_sha256": cfg_sha,
                "distutils_precedence_pth_sha256": pth_sha,
                "private_ready_plan_verified": rp_verified,
                "public_hygiene_files_clean": hygiene_checked,
                "q0_children_launched": 0,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="WP-0047 Stage 1a pure-stdlib direct-stock supervisor.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Run decisive 5-unit Stage-1a CPU rehearsal (ordinary medium token required).")
    p_run.add_argument("--roots", type=Path, required=True, help="Private coordinator-issued roots.json path.")
    p_run.add_argument("--out", type=Path, required=True, help="Fresh non-existent output run directory under @speed_root.")

    p_us = sub.add_parser("_unit_supervisor", help=argparse.SUPPRESS)
    p_us.add_argument("--arm", type=Path, required=True)
    p_us.add_argument("--roots", type=Path, required=True)
    p_us.add_argument("--os-receipt", type=Path, required=True)

    sub.add_parser("check-token", help="Read-only check of current process Windows token against ordinary-user gate.")

    p_vm = sub.add_parser("verify-manifest", help="Read-only static verification of manifests, roots, and public hygiene (0 child launches).")
    p_vm.add_argument("--roots", type=Path, required=True)

    args = parser.parse_args()
    if args.cmd == "run":
        return _cmd_run(args.roots, args.out)
    if args.cmd == "_unit_supervisor":
        return _run_unit_supervisor(args.arm, args.roots, args.os_receipt)
    if args.cmd == "check-token":
        return _cmd_check_token()
    if args.cmd == "verify-manifest":
        return _cmd_verify_manifest(args.roots)
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BaseException:
        if len(sys.argv) >= 2 and sys.argv[1] == "_unit_supervisor":
            try:
                arm_idx = sys.argv.index("--arm") + 1
                err_p = Path(sys.argv[arm_idx]) / "error-supervisor.json"
                if not err_p.exists():
                    win.publish_json_atomic(err_p, {"error": traceback.format_exc(), "at_ns": win.clock()})
            except BaseException:
                pass
        raise
