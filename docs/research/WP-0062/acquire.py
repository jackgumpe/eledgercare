"""WP-0062 acquisition. A failed exporter cannot truncate the separate counter journal."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inventory import frequency, inventory, tick

PRIVATE = Path.home() / "eLedgerCare-Speed/WP-0062"
WPR = Path(os.environ["SystemRoot"]) / "System32/wpr.exe"
PYTHONW = Path(os.environ["LOCALAPPDATA"]) / "Programs/Python/Python312/pythonw.exe"
SOURCES = ("acquire.py", "inventory.py", "telemetry.py", "profiles/on.wprp", "worker.py", "limited.ps1")
SYSTEM = "WPR System Collector"
MARKERS = "ELD060Markers"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def durable(path, obj):
    data = (json.dumps(obj, indent=2) + "\n").encode("utf8")
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    actual = digest(path)
    if actual != hashlib.sha256(data).hexdigest():
        raise IOError("journal readback")
    return dict(file=path.name, sha256=actual, after_close_and_readback=tick())


def command(argv, log, timeout):
    with log.open("xb") as stream:
        return subprocess.run(list(map(str, argv)), stdout=stream, stderr=subprocess.STDOUT, timeout=timeout).returncode


def identity(row):
    return row["session_id"], row["guid"]


def run(arm):
    if arm not in ("normal", "timeout") or os.environ.get("CODEX_THREAD_ID") != "01a20a53-eec1-72c1-864c-9f8be8f4aff5":
        raise RuntimeError("unbound arm or coordinator")
    gate = json.loads((PRIVATE / "gate.json").read_bytes())
    for name in SOURCES:
        if digest(HERE / name) != gate["source"][name]:
            raise ValueError("source pin " + name)
    if digest(WPR) != gate["wpr"] or digest(PYTHONW) != gate["pythonw"]:
        raise ValueError("binary binding")
    unit = PRIVATE / "native" / arm
    unit.mkdir(parents=True, exist_ok=False)
    journal = unit / "journal"
    components = unit / "retained"
    scratch = unit / "wpr-temp"
    for directory in (journal, components, scratch):
        directory.mkdir()
    name = "eld062-" + uuid.uuid4().hex
    expected = {"WPR_initiated_" + name + "_" + suffix for suffix in (SYSTEM, MARKERS)}
    before = inventory(name)
    if before["rows"] or before["foreign_wpr"] or shutil.disk_usage(unit).free < 1500 * 2**20:
        raise RuntimeError("recorder ownership or space gate")
    hz = frequency()
    lifecycle = dict(arm=arm, instance=name, frequency=hz, utc_ns=time.time_ns(), before=before,
                     expected=sorted(expected), snapshot_receipts=[], reservation=gate["reservation"],
                     candidate=gate["candidate"])
    halt = threading.Event()
    progress = threading.Event()
    watch_export = threading.Event()
    triggers = []
    samples, errors, link_errors = [], [], set()
    watcher = None
    owned = False
    proc = None

    def monitor():
        while True:
            try:
                sample = inventory(name)
                samples.append(sample)
                if watch_export.is_set() and sample["lo"] > lifecycle["export_after_spawn"] and not progress.is_set():
                    missing = sorted(expected - set(sample["rows"]))
                    merged_exists = (unit / "capture.etl").exists()
                    if missing or merged_exists:
                        triggers.append(dict(observed=tick(), absent=missing, merged_path_present=merged_exists, sample_lo=sample["lo"], sample_hi=sample["hi"]))
                        progress.set()
            except OSError as exc:
                errors.append(dict(qpc=tick(), error=str(exc)))
            # Preserve an additional directory entry to each observed original in our unique instance.
            for location in (scratch, Path(tempfile.gettempdir())):
                for original in location.glob("WPR_initiated_" + name + "_*.etl"):
                    dest = components / original.name
                    if not dest.exists():
                        try:
                            os.link(original, dest)
                        except OSError as exc:
                            link_errors.add((original.name, exc.winerror))
            if halt.wait(0.020):
                return

    try:
        lifecycle["start_before"] = tick()
        lifecycle["start_rc"] = command([WPR, "-start", str(HERE / "profiles/on.wprp") + "!Fixed.Verbose",
                                         "-recordtempto", scratch, "-instancename", name], unit / "start.log", 25)
        started = inventory(name)
        owned = bool(started["rows"]) or lifecycle["start_rc"] == 0
        lifecycle["started"] = started
        if lifecycle["start_rc"] or set(started["rows"]) != expected:
            raise RuntimeError("expected two fresh named loggers")
        lifecycle["worker_rc"] = command(["pwsh", "-NoProfile", "-File", HERE / "limited.ps1", PYTHONW,
                                          HERE / "worker.py", unit / "worker.json", name], unit / "worker.log", 65)
        worker = json.loads((unit / "worker.json").read_bytes())
        if (lifecycle["worker_rc"] or worker.get("warm") != [0x1f97d299]*8
            or [r["sum"] for r in worker["phases"]] != [0x97d29900,0,0x97d29900,0]
            or [r["calls"] for r in worker["phases"]] != [256,0,256,0] or worker["freq"] != hz
            or not worker["medium"] or worker["priority_class"] != 32):
            raise RuntimeError("workload qualification")
        lifecycle["worker_sha256"] = digest(unit / "worker.json")
        for k in ("before_anchor", "after_anchor"):
            obs = inventory(name)
            if set(obs["rows"]) != expected or any(identity(obs["rows"][n]) != identity(started["rows"][n]) for n in expected):
                raise RuntimeError("counter identity changed")
            receipt = durable(journal / (k + ".json"), dict(instance=name, arm=arm, frequency=hz, observation=obs))
            lifecycle["snapshot_receipts"].append(receipt)
            if k == "before_anchor":
                lifecycle["anchor"] = tick()
        lifecycle["pre_manifest_receipt"] = durable(journal / "pre-export.json", lifecycle)
        lifecycle["pre_manifest_readback"] = digest(journal / "pre-export.json")
        watcher = threading.Thread(target=monitor, daemon=True)
        watcher.start()
        with (unit / "stop.log").open("xb") as stream:
            lifecycle["export_before_spawn"] = tick()
            proc = subprocess.Popen([str(WPR), "-stop", str(unit / "capture.etl"), "-skipPdbGen",
                                     "-instancename", name], stdout=stream, stderr=subprocess.STDOUT)
            lifecycle["export_pid"] = proc.pid
            lifecycle["export_after_spawn"] = tick()
            watch_export.set()
            if arm == "timeout":
                # Wait for a post-spawn state change, or use the fixed two-second fallback.
                lifecycle["transition_triggered"] = progress.wait(2.0)
            deadline = 0.001 if arm == "timeout" else 90.0
            lifecycle["wait_begin"] = tick()
            lifecycle["wait_seconds"] = deadline
            try:
                lifecycle["stop_rc"] = proc.wait(timeout=deadline)
                lifecycle["wait_outcome"] = "completed"
            except subprocess.TimeoutExpired:
                lifecycle["timeout_observed"] = tick()
                lifecycle["wait_outcome"] = "TimeoutExpired"
                lifecycle["poll_before_termination"] = proc.poll()
                durable(journal / "timeout.json", {k:lifecycle[k] for k in
                        ("instance","export_pid","wait_begin","wait_seconds","timeout_observed",
                         "wait_outcome","poll_before_termination")})
                if proc.poll() is None:
                    proc.terminate()
                lifecycle["exporter_exit"] = proc.wait(timeout=10)
        lifecycle["after_exporter"] = inventory(name)
    except Exception as exc:
        lifecycle["error"] = type(exc).__name__ + ": " + str(exc)
    finally:
        cleanup_errors = []
        def inspect(label):
            try:
                return inventory(name)
            except Exception as exc:
                cleanup_errors.append([label, type(exc).__name__, getattr(exc, "winerror", None)])
                return None
        try:
            if proc is not None and proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=10)
                except (OSError, subprocess.TimeoutExpired) as exc:
                    cleanup_errors.append(["export-client", type(exc).__name__])
            present = inspect("before-cleanup")
            lifecycle["before_cleanup"] = present
            # The pre-start census passed and the name belongs exclusively to this invocation.
            # Even a failed census cannot suppress cleanup of that exact name.
            if present is None or present["rows"] or (owned and
                    (lifecycle.get("wait_outcome") != "completed" or lifecycle.get("stop_rc") != 0)):
                try:
                    lifecycle["cancel_rc"] = command([WPR, "-cancel", "-instancename", name], unit / "cancel.log", 35)
                except (subprocess.TimeoutExpired, OSError) as exc:
                    cleanup_errors.append(["cancel", type(exc).__name__])
        finally:
            lifecycle["returned"] = inspect("after-cleanup")
            halt.set()
            if watcher:
                watcher.join(timeout=5)
                if watcher.is_alive():
                    cleanup_errors.append(["watcher", "join deadline"])
        lifecycle["cleanup_errors"] = cleanup_errors
        lifecycle["trigger_observations"] = triggers
        lifecycle["monitor_errors"] = errors
        lifecycle["link_errors"] = sorted(link_errors)
        try:
            lifecycle["presence_receipt"] = durable(journal / "presence.json", samples)
        except OSError as exc:
            cleanup_errors.append(["presence-file", type(exc).__name__, exc.winerror])
        lifecycle["artifacts"] = []
        try:
            files = sorted(set(components.glob("*.etl")) | set(scratch.glob("*.etl")) | set(unit.glob("*.etl")))
            for p in files:
                lifecycle["artifacts"].append(dict(relative=p.relative_to(unit).as_posix(), bytes=p.stat().st_size, sha256=digest(p)))
        except OSError as exc:
            cleanup_errors.append(["artifact-readback", type(exc).__name__, exc.winerror])
        lifecycle["end_utc_ns"] = time.time_ns()
        durable(journal / "lifecycle.json", lifecycle)
    returned = lifecycle["returned"]
    print(arm, lifecycle.get("wait_outcome"), lifecycle.get("error"), "remaining", len(returned["rows"]) if returned else "unknown")
    return int(bool(lifecycle.get("error") or cleanup_errors or returned is None or returned["rows"]))


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1]))
