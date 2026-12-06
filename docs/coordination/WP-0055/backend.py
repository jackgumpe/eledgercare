"""Identify the timing information actually exported for two small, owned CUDA operations."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

def main(out):
    import torch
    out.mkdir(parents=True, exist_ok=False)
    gpu = torch.device("cuda:0")
    a = torch.ones((32, 32), device=gpu)
    torch.cuda.synchronize()
    data = {"python": sys.version.split()[0], "torch": torch.__version__,
            "cuda": torch.version.cuda, "device": torch.cuda.get_device_name(0),
            "pid": os.getpid(), "supported": sorted(str(k) for k in torch.profiler.supported_activities())}
    start, stop = (torch.cuda.Event(enable_timing=True) for _ in range(2))
    start.record()
    a.add_(1)
    stop.record()
    stop.synchronize()
    data["stream_event_ms"] = start.elapsed_time(stop)
    try:
        with torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CPU, torch.profiler.ProfilerActivity.CUDA],
                                    record_shapes=False, with_stack=False, profile_memory=False) as prof:
            with torch.profiler.record_function("WP0055.window"):
                b = a + 3
                b.mul_(2)
                torch.cuda.synchronize()
        trace = out / "tiny.json"
        prof.export_chrome_trace(str(trace))
        events = json.loads(trace.read_bytes())["traceEvents"]
        spans = [e for e in events if e.get("ph")=="X"]
        keys = {e.get("cat","") for e in spans}
        def correlation(e):
            return (e.get("args") or {}).get("correlation")
        kernels = [e for e in spans if e.get("cat")=="kernel"]
        launches = [e for e in spans if e.get("cat") in ("cuda_runtime","cuda_driver") and correlation(e) is not None]
        launch_ids = {correlation(e) for e in launches}
        data.update(trace_categories=sorted(keys), kernels=len(kernels), runtime_correlations=len(launch_ids),
                    matched_kernels=sum(correlation(e) in launch_ids for e in kernels),
                    cpu_labels=sum(e.get("name")=="WP0055.window" for e in spans),
                    trace_bytes=trace.stat().st_size)
    except Exception as e:
        data["capture_error"] = type(e).__name__ + ": " + str(e)
    data["peak_reserved_bytes"] = torch.cuda.max_memory_reserved()
    data["native_ocr_calls"] = 0
    (out/"backend.json").write_text(json.dumps(data,indent=2),encoding="utf8")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    main(parser.parse_args().out)
