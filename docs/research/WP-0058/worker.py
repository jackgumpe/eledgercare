"""WP-0058. One inert control or one native page per owned process."""
import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

clock = time.perf_counter_ns
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "WP-0055/harness"))


def record(path, obj):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj), encoding="utf8")
    temp.replace(path)


def begin(out):
    record(out / "known.json", dict(pid=os.getpid(), tid=threading.get_native_id(), request_ns=clock()))
    deadline = time.monotonic() + 20
    while not (out / "recording").exists():
        if time.monotonic() > deadline:
            raise TimeoutError("External recorder did not acknowledge this worker")
        time.sleep(0.02)


def marker(torch, data, name):
    scope = torch.autograd.profiler.record_function("wp58/" + name)
    a = clock()
    scope.__enter__()
    b = clock()
    c = clock()
    scope.__exit__(None, None, None)
    data[name] = [a, b, c, clock()]


def control(out):
    import torch
    torch.set_num_threads(1)
    x = torch.ones((3072, 3072), device="cuda")
    y = torch.empty_like(x)
    torch.mm(x, x, out=y)
    torch.cuda.synchronize()
    begin(out)
    data = {}
    activities = [torch.profiler.ProfilerActivity.CPU, torch.profiler.ProfilerActivity.CUDA]
    with torch.profiler.profile(activities=activities) as prof:
        marker(torch, data, "begin")
        with torch.autograd.profiler.record_function("wp58/staged"):
            for _ in range(12):
                torch.mm(x, x, out=y)
        torch.cuda.synchronize()
        with torch.autograd.profiler.record_function("wp58/intentional"):
            time.sleep(0.035)
            y.add_(1)
        torch.cuda.synchronize()
        # Tight host/device clock constraints for this worker, independently of QPC markers.
        for _ in range(8):
            y.add_(1)
            torch.cuda.synchronize()
        marker(torch, data, "end")
    record(out / "markers.json", data)
    record(out / "window-ended.json", {"qpc_ns": clock()})
    prof.export_chrome_trace(str(out / "control.json"))


def page(args):
    import wp55 as stock
    import wp55_observe as instrumentation
    from unittest.mock import patch
    from wp55_observe import WindowObserver, ObservedNative, verify_teardown
    out = args.out
    args.warmup = stock.DEFAULT_WARMUP  # Archived file is hashed/raster-checked only.
    rows = out / "rows"
    rows.mkdir()
    progress_dir = out / "progress"
    progress_dir.mkdir()
    progress = stock.Progress(progress_dir)
    stock.publish(out / "preflight.json", stock.preflight(args, out))
    runtime = stock.worker.RealTorchRuntime()
    lock, _ = stock.verify_runtime.load_json_checked(stock.protocol.DEPENDENCY_LOCK_PATH, stock.LOCK_SHA, "lock")
    renderer = stock.verify_renderer_identity(runtime.import_pdfium(), runtime.dist_version, lock)
    marks = {}

    class TimedWindow(WindowObserver):
        def _start_window(self, d):
            begin(out)
            super()._start_window(d)
            for i in range(4):
                marker(self.torch, marks, f"begin{i}")

        def _stop_window(self, reason):
            self.torch.cuda.synchronize()  # Observation barrier, after the two sampled forwards.
            for i in range(4):
                marker(self.torch, marks, f"end{i}")
            super()._stop_window(reason)
            record(out / "markers.json", marks)
            record(out / "window-ended.json", {"qpc_ns": clock()})

    start = clock()
    eng = ObservedNative(out)
    stock.publish(out / "load.json", dict(seconds=(clock()-start)/1e9, **eng.info))
    try:
        observer = TimedWindow(eng.model, "kineto-cuda")
        stock.publish(out / "plan.json", observer.plan(stock.REF_PROMPT))
        assert verify_teardown(eng.model, observer.dsv2)["ok"]
        progress.mark("page", "start", limit_s=120)
        # run_row constructs its own observer from this instrumentation module.
        args.backend = "kineto-cuda"
        with patch.object(instrumentation, "WindowObserver", TimedWindow):
            call = stock.run_row("page", "B", True, args, eng, renderer, rows, observer, args.ref)
        progress.mark("page", "end")
        stock.publish(out / "teardown.json", verify_teardown(eng.model, observer.dsv2))
        if not (call["status"] == "completed" and call["parity"]["exact"] and call["gates"]["time_ok"] and call["gates"]["vram_ok"]):
            raise RuntimeError("Page parity/completion/resource gate failed")
    finally:
        eng.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("unit", choices=("control", "page"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--ref", type=Path)
    args = parser.parse_args()
    if args.unit == "control":
        control(args.out)
    else:
        page(args)
