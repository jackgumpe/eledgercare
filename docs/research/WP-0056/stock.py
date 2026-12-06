# Six stock calls through the unchanged WP-0055 A entry point.
from pathlib import Path
import argparse
import ctypes
import inspect
import os
import sys
import threading
from types import SimpleNamespace

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "WP-0055/harness"))
import wp55 as stock

def cpu_times():
    # GetThreadTimes returns cumulative kernel and user times in 100 ns units.
    from ctypes import wintypes
    counters = [wintypes.FILETIME() for _ in range(4)]
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentThread.restype = wintypes.HANDLE
    ok = kernel.GetThreadTimes(wintypes.HANDLE(kernel.GetCurrentThread()), *[ctypes.byref(x) for x in counters])
    process = os.times()
    def seconds(x):
        return ((x.dwHighDateTime << 32) + x.dwLowDateTime) * 1e-7
    return dict(process_user_s=process.user, process_kernel_s=process.system,
                thread_user_s=seconds(counters[3]) if ok else None,
                thread_kernel_s=seconds(counters[2]) if ok else None)

def main():
    parser = argparse.ArgumentParser()
    for key in ("out", "source", "ref"):
        parser.add_argument("--"+key, required=True, type=Path)
    args = parser.parse_args()
    args.warmup = stock.DEFAULT_WARMUP
    out = args.out
    rows = out / "rows"
    rows.mkdir()
    marks = out / "progress"
    marks.mkdir()
    progress = stock.Progress(marks)
    progress.mark("preflight","start")
    pre = stock.preflight(args, out)
    stock.publish(out / "suite-preflight.json", pre)
    progress.mark("preflight","end")
    rt = stock.worker.RealTorchRuntime()
    lock, _ = stock.verify_runtime.load_json_checked(stock.protocol.DEPENDENCY_LOCK_PATH,stock.LOCK_SHA,"lock")
    renderer = stock.verify_renderer_identity(rt.import_pdfium(),rt.dist_version,lock)
    progress.mark("load","start")
    start = stock.clock()
    from wp55_observe import ObservedNative, verify_teardown
    eng = ObservedNative(out)
    stock.publish(out / "load.json", dict(elapsed_s=(stock.clock()-start)/1e9, **eng.info))
    progress.mark("load","end")
    try:
        attention = eng.model.model.layers[0].self_attn
        state = SimpleNamespace(dsv2=sys.modules[inspect.unwrap(type(attention).forward).__module__])
        assert verify_teardown(eng.model,state.dsv2)["ok"]
        for i in range(7):
            name = f"{i:02d}-A{i}" if i else "00-warmup"
            arm = "A" if i else "warmup"
            tid = threading.get_native_id()
            progress.mark(name,"start",tid=tid,limit_s=120)
            before = cpu_times()
            call = stock.run_row(name,arm,False,args,eng,renderer,rows,state,args.ref)
            after = cpu_times()
            stock.publish(rows/(name+".cpu.json"),dict(pid=os.getpid(),tid=tid,before=before,after=after))
            progress.mark(name,"end",tid=tid,outer_s=call["clocks"]["outer_sync_s"])
            if call["status"] != "completed" or not all(call["gates"][k] for k in ("time_ok","vram_ok")):
                raise RuntimeError("Required completion or resource gate failed: "+name)
        assert verify_teardown(eng.model,state.dsv2)["ok"]
        progress.mark("suite","end")
    finally:
        eng.close()

if __name__ == "__main__":
    main()
