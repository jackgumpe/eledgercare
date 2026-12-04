"""Coordinator lease admission, owned-process identity, child environment and parent supervision.

No device phase runs unless the coordinator has published, on refs/heads/coordination/bootstrap at
docs/coordination/WP-0049/device-release.json, a release whose plan digest equals this candidate's plan
for the exact phase/arguments, whose candidate tree equals HEAD's docs/research/WP-0049 tree, whose UUID
is the pinned device and whose UTC interval contains now. The child repeats the check.

Ownership (successor amendment 1). The Q0 venv's Scripts/python.exe is a launcher: the coordinator observed
supervisor 14348 -> launcher 25840 -> actual interpreter 16368. The launcher PID returned by Popen is
therefore not the process that loads the model. The owned set is the launcher plus every descendant that
(a) appears in psutil's recursive child list of the launcher, (b) was created no earlier than the launcher,
and (c) runs exactly the pinned base interpreter (path from pyvenv.cfg 'home', SHA-256 from the WP-0041
receipt) or the venv launcher itself. The worker writes its own identity receipt; the supervisor admits
it only if pid, create time and executable agree with an observed owned descendant. No process is admitted
by name. This module takes no device lock: the coordinator's outer supervisor holds the common device
mutex and attaches the whole child job; children are not created with job breakaway.
"""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from common import (BASE, DIR, GIB, MIB, Q0, RELEASE_PATH, RELEASE_REF, REPO, RUNS, SMI, SOURCE_RECEIPT, UUID,
                    VENV_PYTHON, digest, git, read_json, sha256_file, tree_of)

# Per-run ceilings. passes = page-level native passes (free-running decodes and teacher-forced passes,
# warm-ups included). predict/recheck pass counts are computed by the plan from the admitted schedule and
# never exceed these ceilings. Packet totals (120 passes, 4 h) are enforced cumulatively by within_packet
# over every run directory, charging a run its full ceiling when its receipts are absent. 'fit' completed
# at c016e92c and is refused by the plan; its row stays so the ledger can read the historical run.
PHASES = {
    "smoke": {"passes": 2, "wall_s": 600, "output_bytes": 64 * MIB},
    "smoke-depth": {"passes": 2, "wall_s": 600, "output_bytes": 64 * MIB},
    "qualify-stock": {"passes": 9, "wall_s": 1800, "output_bytes": 256 * MIB},
    "qualify-depth": {"passes": 10, "wall_s": 1500, "output_bytes": 256 * MIB},
    "fit": {"passes": 41, "wall_s": 4800, "output_bytes": 1024 * MIB},
    "qualify-fitted-depth": {"passes": 9, "wall_s": 1500, "output_bytes": 256 * MIB},
    "predict": {"passes": 37, "wall_s": 3600, "output_bytes": 256 * MIB},
    "recheck": {"passes": 7, "wall_s": 600, "output_bytes": 64 * MIB},
}
PACKET_CAPS = {"passes": 120, "wall_s": 4 * 3600}
# Until a primary predict run has finished, development phases may start only if the packet can still
# afford the primary paired stock block (theta0 + fitted stock on six pages + warm-up = 13 passes) under
# its planned ceiling, so depth work can never consume the stock-depth comparison.
PRIMARY_RESERVE = {"passes": 13, "wall_s": 1800}
RESERVE_BEFORE = ("smoke", "smoke-depth", "qualify-stock", "qualify-depth", "qualify-fitted-depth")


def blind_wall(passes, phase):
    """Planned wall ceiling of a blind run: 600 s fixed (load, hashing, warm-up) + 90 s per pass, capped."""
    return min(PHASES[phase]["wall_s"], 600 + 90 * passes)
LIMITS = {"allocator_bytes": 10 * GIB, "device_free_initial": 12 * GIB, "device_free_during": 2 * GIB,
          "disk_free_initial": 4 * GIB, "disk_free_during": 2 * GIB, "host_rss_bytes": 15 * GIB,
          "load_s": 900, "call_s": 300, "poll_s": 2, "smi_every_s": 10, "max_attempts": 3,
          "identity_wait_s": 120}


def run_dir(phase, attempt):
    return RUNS / f"{phase}-{attempt:02d}"


# --- interpreter identity -------------------------------------------------------------------------------
def base_interpreter():
    """Pinned base interpreter of the Q0 venv: pyvenv.cfg 'home' + python.exe, hash from the WP-0041 receipt."""
    cfg = {}
    for line in (Q0 / "venv/pyvenv.cfg").read_text(encoding="utf8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    exe = Path(cfg["home"]) / "python.exe"
    want = json.loads(git("show", f"{BASE}:{SOURCE_RECEIPT}"))["python_sha256"]
    return {"path": str(exe), "sha256": want, "venv_launcher": str(VENV_PYTHON), "pyvenv_version": cfg.get("version")}


def norm_path(p):
    return os.path.normcase(str(Path(p).resolve())) if p else None


def classify(root, descendants, interp):
    """Pure ownership rule. root/descendants: dicts {pid, ppid, exe, create_time, cmdline}.
    Returns (owned list, rejected list). A descendant is owned iff created no earlier than root and its exe is
    exactly the pinned base interpreter or the venv launcher. Root (the launcher Popen returned) is owned."""
    allowed = {norm_path(interp["path"]), norm_path(interp["venv_launcher"])}
    owned, rejected = [root], []
    for d in descendants:
        ok = d["create_time"] >= root["create_time"] and norm_path(d["exe"]) in allowed
        (owned if ok else rejected).append(d)
    return owned, rejected


def snapshot_tree(pid):
    import psutil
    def ident(p):
        with p.oneshot():
            return {"pid": p.pid, "ppid": p.ppid(), "exe": p.exe(), "create_time": p.create_time(),
                    "cmdline": p.cmdline()}
    root = psutil.Process(pid)
    desc = []
    for c in root.children(recursive=True):
        try:
            desc.append(ident(c))
        except psutil.NoSuchProcess:
            pass
    return ident(root), desc


def verify_worker_identity(receipt, owned, interp, supervisor_pid=None):
    """The worker's self-reported identity must equal an observed owned process (pid, create time, exe),
    its interpreter must be the pinned base interpreter or the venv interpreter, and its parent must be
    owned (launcher relation) or, when the worker is the launched root itself, this supervisor."""
    if owned and receipt.get("pid") == owned[0]["pid"]:
        o = owned[0]
        if abs(o["create_time"] - receipt["create_time"]) > 1e-3 or norm_path(o["exe"]) != norm_path(receipt["exe"]):
            return False, "worker create time or executable differs from observation"
        if norm_path(receipt["exe"]) != norm_path(interp["venv_launcher"]) or receipt["ppid"] != supervisor_pid:
            return False, "root worker is not the venv interpreter launched by this supervisor"
        return True, "ok (direct venv interpreter)"
    match = [o for o in owned if o["pid"] == receipt["pid"]]
    if len(match) != 1:
        return False, "worker pid not an observed owned descendant"
    o = match[0]
    if abs(o["create_time"] - receipt["create_time"]) > 1e-3 or norm_path(o["exe"]) != norm_path(receipt["exe"]):
        return False, "worker create time or executable differs from observation"
    if norm_path(receipt["exe"]) not in {norm_path(interp["path"]), norm_path(interp["venv_launcher"])}:
        return False, "worker interpreter not pinned"
    if receipt["ppid"] not in {x["pid"] for x in owned}:
        return False, "worker parent not owned"
    return True, "ok"


# --- release ----------------------------------------------------------------------------------------------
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


# --- packet budget ------------------------------------------------------------------------------------------
def packet_usage(runs=RUNS):
    """Conservative ledger over all prior run directories: a run without a finished supervisor receipt is
    charged its full phase caps."""
    used = {"passes": 0, "wall_s": 0.0, "runs": []}
    if not Path(runs).exists():
        return used
    for d in sorted(Path(runs).iterdir()):
        if not (d / "plan.json").exists():
            continue
        plan = read_json(d / "plan.json")
        cap = plan["phase_limits"]
        sup = read_json(d / "supervisor.json") if (d / "supervisor.json").exists() else None
        wrk = read_json(d / "worker.json") if (d / "worker.json").exists() else None
        passes = wrk["passes"] if wrk and isinstance(wrk.get("passes"), int) else cap["passes"]
        wall = sup["elapsed_s"] if sup and isinstance(sup.get("elapsed_s"), (int, float)) else cap["wall_s"]
        used["passes"] += passes
        used["wall_s"] += wall
        used["runs"].append({"run": d.name, "phase": plan.get("phase"), "passes": passes, "wall_s": wall,
                             "charged_cap": sup is None or wrk is None,
                             "finished": bool(wrk and wrk.get("status") == "finished")})
    return used


def within_packet(plan_obj, runs=RUNS):
    used = packet_usage(runs)
    cap = plan_obj["phase_limits"]
    primary_done = any(r["phase"] == "predict" and r["finished"] for r in used["runs"])
    res = PRIMARY_RESERVE if plan_obj["phase"] in RESERVE_BEFORE and not primary_done else {"passes": 0, "wall_s": 0}
    ok = (used["passes"] + cap["passes"] + res["passes"] <= PACKET_CAPS["passes"] and
          used["wall_s"] + cap["wall_s"] + res["wall_s"] <= PACKET_CAPS["wall_s"])
    used["reserve_applied"] = res
    return ok, used


# --- device -------------------------------------------------------------------------------------------------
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
        raise RuntimeError(f"unbound device process {sorted(pids - set(owned))}")
    return {"free_bytes": free, "total_bytes": int(fields[3]) * MIB, "driver": fields[1], "pids": sorted(pids)}


def child_env(out):
    keep = ("SystemRoot", "windir", "OS", "ComSpec", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
            "PATHEXT", "SystemDrive", "ProgramData", "ALLUSERSPROFILE")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env["PATHEXT"] = os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD")
    priv = {n: out / n for n in ("tmp", "home", "hf", "modules", "cuda", "torch", "inductor", "xdg", "triton")}
    for p in priv.values():
        p.mkdir(parents=True, exist_ok=False)
    env.update(PATH=os.pathsep.join((str(VENV_PYTHON.parent), sys.base_prefix, "C:/Windows/System32", "C:/Windows")),
               CUBLAS_WORKSPACE_CONFIG=":4096:8", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", TOKENIZERS_PARALLELISM="false",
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


def supervise(phase, plan_obj, worker_argv, out, ledger=None):
    """Parent: admit, check packet budget, create the exclusive run dir, launch the worker and enforce
    wall/disk/device/RSS on the verified owned process set."""
    import psutil
    rel = admit(phase, plan_obj)
    ok, used = (ledger or within_packet)(plan_obj)
    if not ok:
        raise RuntimeError(f"packet ceiling: used {used['passes']} passes / {used['wall_s']:.0f} s")
    if out.exists() or shutil.disk_usage(RUNS.parent).free < LIMITS["disk_free_initial"]:
        raise RuntimeError("fresh run directory and initial disk headroom required")
    interp = base_interpreter()
    if sha256_file(interp["path"]) != interp["sha256"]:
        raise RuntimeError("base interpreter hash")
    initial = device_census(rel, floor=LIMITS["device_free_initial"])
    out.mkdir(parents=True)
    env = child_env(out)
    (out / "plan.json").write_text(json.dumps(plan_obj, indent=1, sort_keys=True), encoding="utf8")
    receipt = {"phase": phase, "plan_sha256": digest(plan_obj), "release": rel, "initial_device": initial,
               "packet_usage_before": used, "interpreter": interp,
               "supervisor": {"pid": os.getpid(), "exe": psutil.Process().exe(), "sys_executable": sys.executable},
               "argv": worker_argv, "env_keys": sorted(env), "pathext": env["PATHEXT"],
               "start_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "observations": []}
    phase_lim = plan_obj["phase_limits"]
    start = time.monotonic()
    last_smi, worker_ok, owned, last_rejected = 0.0, False, [], None
    with open(out / "worker.stdout.log", "xb") as so, open(out / "worker.stderr.log", "xb") as se:
        proc = subprocess.Popen(worker_argv, cwd=str(REPO), env=env, stdin=subprocess.PIPE, stdout=so, stderr=se,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        reason = None
        try:
            proc.stdin.write((json.dumps({"parent": os.getpid(), "lease": rel["lease_id"]}) + "\n").encode())
            proc.stdin.close()
            while proc.poll() is None:
                elapsed = time.monotonic() - start
                if elapsed > phase_lim["wall_s"] or dt.datetime.now(dt.timezone.utc) >= dt.datetime.fromisoformat(rel["end_utc"]):
                    reason = "wall/lease deadline"
                    break
                if shutil.disk_usage(out).free < LIMITS["disk_free_during"] or tree_bytes(out) > phase_lim["output_bytes"]:
                    reason = "disk/output ceiling"
                    break
                try:
                    root, desc = snapshot_tree(proc.pid)
                except psutil.NoSuchProcess:
                    break
                owned, rejected = classify(root, desc, interp)
                seen = sorted((d["pid"], d["exe"]) for d in rejected)
                if rejected and seen != last_rejected:      # record each distinct unowned set once
                    receipt["observations"].append({"t": elapsed, "unowned_descendants": rejected})
                last_rejected = seen
                ident_file = out / "worker-identity.json"
                if not worker_ok and ident_file.exists():
                    try:
                        ident = read_json(ident_file)
                    except (ValueError, OSError):          # partially written; read again next poll
                        ident = None
                    if ident is None:
                        time.sleep(0.2)
                        continue
                    worker_ok, why = verify_worker_identity(ident, owned, interp, os.getpid())
                    receipt["worker_identity"] = {"verified": worker_ok, "why": why, "owned": owned}
                    if not worker_ok:
                        reason = "worker identity: " + why
                        break
                if not worker_ok and elapsed > LIMITS["identity_wait_s"]:
                    reason = "worker identity receipt absent"
                    break
                rss = 0
                for o in owned:
                    try:
                        rss += psutil.Process(o["pid"]).memory_info().rss
                    except psutil.NoSuchProcess:
                        pass
                if rss > LIMITS["host_rss_bytes"]:
                    reason = "host RSS ceiling"
                    break
                if time.monotonic() - last_smi >= LIMITS["smi_every_s"]:
                    last_smi = time.monotonic()
                    try:
                        receipt["last_device"] = device_census(rel, owned=[o["pid"] for o in owned])
                    except RuntimeError as exc:
                        reason = str(exc)
                        break
                try:
                    proc.wait(timeout=LIMITS["poll_s"])
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                for o in reversed(owned[1:]):           # stop only verified owned descendants, then the launcher
                    try:
                        psutil.Process(o["pid"]).kill()
                    except psutil.NoSuchProcess:
                        pass
                proc.kill()
            proc.wait(timeout=30)
    receipt.update(exit_code=proc.returncode, stop_reason=reason, elapsed_s=time.monotonic() - start,
                   end_utc=dt.datetime.now(dt.timezone.utc).isoformat(), output_bytes=tree_bytes(out))
    with open(out / "supervisor.json", "x", encoding="utf8") as f:
        json.dump(receipt, f, indent=1, sort_keys=True)
    if reason or proc.returncode:
        raise SystemExit(f"{phase} stopped: {reason or 'worker exit ' + str(proc.returncode)}")
    return receipt
