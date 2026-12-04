"""Coordinator lease admission, child environment and parent supervision for WP-0049 GPU phases.

No device phase runs unless the coordinator has published, on refs/heads/coordination/bootstrap at
docs/coordination/WP-0049/device-release.json, a release whose plan digest equals this candidate's
plan for the exact phase/arguments, whose candidate tree equals HEAD's docs/research/WP-0049 tree,
whose UUID is the pinned device and whose UTC interval contains now. The child repeats the check.
"""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from common import (DIR, GIB, MIB, RELEASE_PATH, RELEASE_REF, REPO, RUNS, SMI, UUID, VENV_PYTHON, digest,
                    git, tree_of)

# Per-phase bounded jobs. passes = page-level native passes (free-running decodes + teacher-forced passes),
# warm-ups included. Packet ceilings: 120 passes, 4 h device time, 10 GiB disk growth.
PHASES = {
    "qualify-stock": {"passes": 9, "wall_s": 1800, "output_bytes": 256 * MIB},
    "qualify-depth": {"passes": 10, "wall_s": 1800, "output_bytes": 256 * MIB},
    "fit": {"passes": 41, "wall_s": 5400, "output_bytes": 1024 * MIB},
    "predict": {"passes": 37, "wall_s": 3600, "output_bytes": 256 * MIB},
}
LIMITS = {"allocator_bytes": 10 * GIB, "device_free_initial": 12 * GIB, "device_free_during": 2 * GIB,
          "disk_free_initial": 4 * GIB, "disk_free_during": 2 * GIB, "host_rss_bytes": 15 * GIB,
          "load_s": 900, "call_s": 300, "poll_s": 2, "smi_every_s": 10, "max_attempts": 3}


def run_dir(phase, attempt):
    return RUNS / f"{phase}-{attempt:02d}"


def release_for(phase, plan_sha):
    raw = json.loads(git("show", f"{RELEASE_REF}:{RELEASE_PATH}"))
    items = raw.get("releases", [raw]) if isinstance(raw, dict) else raw
    for r in items:
        if r.get("phase") == phase and r.get("plan_sha256") == plan_sha:
            return r
    raise RuntimeError(f"no coordinator release for phase {phase} plan {plan_sha}")


def admit(phase, plan_obj):
    plan_sha = digest(plan_obj)
    try:
        rel = release_for(phase, plan_sha)
    except subprocess.CalledProcessError:
        raise RuntimeError("coordinator device release absent")
    if rel.get("owner") != "eld-coordinator" or rel.get("packet") != "WP-0049" or rel.get("uuid") != UUID:
        raise RuntimeError("release owner/packet/device")
    if tree_of(rel["candidate"]) != tree_of("HEAD"):
        raise RuntimeError("candidate tree differs from admitted tree")
    if git("status", "--porcelain", "--", str(DIR)):
        raise RuntimeError("dirty candidate")
    now = dt.datetime.now(dt.timezone.utc)
    if not dt.datetime.fromisoformat(rel["start_utc"]) <= now < dt.datetime.fromisoformat(rel["end_utc"]):
        raise RuntimeError("lease outside current interval")
    if not rel.get("observed_ownership") or not isinstance(rel.get("allowed_resident_pids"), list):
        raise RuntimeError("observed ownership and resident process list required")
    if Path(sys.executable).resolve() != VENV_PYTHON.resolve():
        raise RuntimeError("device phases require the pinned Q0 venv interpreter")
    return rel


def smi(args):
    p = subprocess.run([str(SMI), "--id=" + UUID, *args, "--format=csv,noheader,nounits"], text=True,
                       capture_output=True, timeout=15, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    return p.stdout.strip()


def device_census(rel, owned=(), floor=LIMITS["device_free_during"]):
    fields = [x.strip() for x in smi(["--query-gpu=uuid,driver_version,memory.free,memory.total"]).split(",")]
    if fields[0] != UUID:
        raise RuntimeError("device identity")
    if rel.get("driver_version") and fields[1] != rel["driver_version"]:
        raise RuntimeError("driver differs from release")
    free = int(fields[2]) * MIB
    if free < floor:
        raise RuntimeError(f"device free {free} below floor {floor}")
    pids = {int(x) for x in smi(["--query-compute-apps=pid"]).splitlines() if x.strip().isdigit()}
    if pids - set(owned) - set(rel["allowed_resident_pids"]):
        raise RuntimeError(f"unbound device process {sorted(pids)}")
    return {"free_bytes": free, "total_bytes": int(fields[3]) * MIB, "driver": fields[1], "pids": sorted(pids)}


def child_env(out):
    keep = ("SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
            "PATHEXT", "SystemDrive", "ProgramData", "ALLUSERSPROFILE")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env["PATHEXT"] = os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD")
    priv = {n: out / n for n in ("tmp", "home", "hf", "modules", "cuda", "torch", "inductor", "xdg", "triton")}
    for p in priv.values():
        p.mkdir(parents=True, exist_ok=False)
    env.update(PATH=str(VENV_PYTHON.parent) + ";C:\\Windows\\System32;C:\\Windows",
               TEMP=str(priv["tmp"]), TMP=str(priv["tmp"]), HOME=str(priv["home"]), USERPROFILE=str(priv["home"]),
               HF_HOME=str(priv["hf"]), HF_MODULES_CACHE=str(priv["modules"]), HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", HF_HUB_DISABLE_XET="1",
               CUDA_DEVICE_ORDER="PCI_BUS_ID", CUDA_VISIBLE_DEVICES=UUID, CUDA_CACHE_PATH=str(priv["cuda"]),
               TORCH_HOME=str(priv["torch"]), TORCHINDUCTOR_CACHE_DIR=str(priv["inductor"]),
               TRITON_CACHE_DIR=str(priv["triton"]), XDG_CACHE_HOME=str(priv["xdg"]), PIP_NO_INDEX="1",
               PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", PYTHONHASHSEED="0", PYTHONUTF8="1",
               PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    return env


def tree_bytes(path):
    return sum(p.stat().st_size for p in Path(path).rglob("*") if p.is_file())


def supervise(phase, plan_obj, worker_argv, out):
    """Parent: admit, create the exclusive run dir, launch the worker and enforce wall/disk/device/RSS."""
    import psutil
    rel = admit(phase, plan_obj)
    if out.exists() or shutil.disk_usage(out.parent if out.parent.exists() else RUNS.parent).free < LIMITS["disk_free_initial"]:
        raise RuntimeError("fresh run directory and initial disk headroom required")
    initial = device_census(rel, floor=LIMITS["device_free_initial"])
    out.mkdir(parents=True)
    env = child_env(out)
    receipt = {"phase": phase, "plan_sha256": digest(plan_obj), "release": rel, "initial_device": initial,
               "parent_pid": os.getpid(), "argv": worker_argv, "env_keys": sorted(env), "pathext": env["PATHEXT"],
               "start_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    (out / "plan.json").write_text(json.dumps(plan_obj, indent=1, sort_keys=True), encoding="utf8")
    lim, phase_lim = LIMITS, PHASES[phase]
    start = time.monotonic()
    last_smi = 0.0
    with open(out / "worker.stdout.log", "xb") as so, open(out / "worker.stderr.log", "xb") as se:
        proc = subprocess.Popen(worker_argv, cwd=str(REPO), env=env, stdin=subprocess.PIPE, stdout=so, stderr=se,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        reason = None
        try:
            proc.stdin.write((json.dumps({"parent": os.getpid(), "lease": rel["lease_id"]}) + "\n").encode())
            proc.stdin.close()
            while proc.poll() is None:
                elapsed = time.monotonic() - start
                end = dt.datetime.fromisoformat(rel["end_utc"])
                if elapsed > phase_lim["wall_s"] or dt.datetime.now(dt.timezone.utc) >= end:
                    reason = "wall/lease deadline"
                    break
                if shutil.disk_usage(out).free < lim["disk_free_during"] or tree_bytes(out) > phase_lim["output_bytes"]:
                    reason = "disk/output ceiling"
                    break
                try:
                    if psutil.Process(proc.pid).memory_info().rss > lim["host_rss_bytes"]:
                        reason = "host RSS ceiling"
                        break
                except psutil.NoSuchProcess:
                    break
                if time.monotonic() - last_smi >= lim["smi_every_s"]:
                    last_smi = time.monotonic()
                    try:
                        device_census(rel, owned=(proc.pid,))
                    except RuntimeError as exc:
                        reason = str(exc)
                        break
                try:
                    proc.wait(timeout=lim["poll_s"])
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=30)
    receipt.update(exit_code=proc.returncode, stop_reason=reason, elapsed_s=time.monotonic() - start,
                   end_utc=dt.datetime.now(dt.timezone.utc).isoformat(), output_bytes=tree_bytes(out))
    with open(out / "supervisor.json", "x", encoding="utf8") as f:
        json.dump(receipt, f, indent=1, sort_keys=True)
    if reason or proc.returncode:
        raise SystemExit(f"{phase} stopped: {reason or 'worker exit ' + str(proc.returncode)}")
    return receipt
