"""Resident worker for exactly one coordinator-owned, supervised series."""
from contextlib import nullcontext
import os
from pathlib import Path
import resource
import sys
from time import monotonic_ns as now
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0070"), str(HERE.parent / "WP-0067"), str(HERE.parent / "WP-0066")]
from audit import COORD, GIB, SOURCES, native_page, publish, read, validate
from prepare import (check_model, prepare, protocol, render, require, sha, snapshot, verify_runtime)
from paired_observer import weights, Witness, module_check
from local_ocr.worker import RealTorchRuntime
from page_lease import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check

from positions import modules as resolve
from series import SCHEDULE, GATES, method, check_trace
from reuse import install, cutoff
from comparison import Parity, Clock
from updates import replay
import bench

MODEL = PRIVATE.parents[1] / "models/Unlimited_OCR_2_04809669"
NOTICE = PRIVATE.parents[1] / ("models/notices/Unlimited-OCR-2_" + protocol.MODEL_REVISION)


def thread_us():
    u = resource.getrusage(resource.RUSAGE_THREAD)
    return [round(t*1e6) for t in (u.ru_utime, u.ru_stime)]


def setup(pre, uid):
    rt = RealTorchRuntime()
    platform = rt.query_platform()
    import torch
    lock = dict(platform=dict(os="Linux", machine="x86_64", python="3.12.10"),
                cuda=dict(torch_cuda_version_expected="13.0", device_capability=[12, 0],
                          required_arch="sm_120"))
    verify_runtime.verify_platform_and_gpu(lock, platform, uid)
    require(platform["torch"] == pre["runtime"]["packages"]["torch"]
            and torch.cuda.is_bf16_supported(including_emulation=False), "GPU build")
    platform["device_uuid"] = sha(uid.encode())
    platform.update(bf16=True, float32_matmul=torch.get_float32_matmul_precision(),
                    deterministic=torch.are_deterministic_algorithms_enabled(),
                    cudnn=torch.backends.cudnn.version(), benchmark=torch.backends.cudnn.benchmark,
                    cudnn_tf32=torch.backends.cudnn.allow_tf32, matmul_tf32=torch.backends.cuda.matmul.allow_tf32)
    total = torch.cuda.get_device_properties(0).total_memory
    torch.cuda.memory.set_per_process_memory_fraction(12*GIB/total, 0)
    publish(RECORD / "platform.json", platform)
    return rt


def read_page(rt, model, tokenizer, slot, pre, ds, original, codes, parity):
    import torch
    src = SOURCES[int(slot>0)]
    kwargs = protocol.build_call_kwargs(1)
    watch = Witness(model)
    timer = Clock(slot,codes,parity) if slot else None
    mode = method(slot)
    before = thread_us()
    torch.cuda.synchronize()
    phases = [now()]
    image, raster = render(src)
    require(raster == pre["rasters"][src], "raster before infer")
    phases.append(now())
    try:
        with install(ds,watch,mode,original) as request:
            with watch, (timer if timer is not None else nullcontext()):
                raw, count, infer_ms, memory = rt.run_infer_multi(model, tokenizer, [image], kwargs)
    finally:
        image.close()
    phases.append(now())
    require(len(raw.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES, "raw size")
    # Persist the exact return before parsing, path classification or any parity decision.
    publish(RECORD / f"raw-{slot}.json", dict(raw=raw, count=count, native=watch.native_results))
    restored = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)==original
    require(restored and (request is None or not request.engines),"exit state")
    native, = watch.native_results
    row = dict(raw=raw, raw_sha256=sha(raw.encode()), count=count, raster=raster,
               prompt=protocol.PROMPT, kwargs=kwargs, page=native_page(raw, raster["points"]),
               token_ids=native["token_ids"], native_match=(raw == native["text"] and
               count == len(native["token_ids"]) and native["prompt_len"] == len(watch.prompt_ids)),
               pages=native["num_pages_out"], expected=native["expected_pages"],
               stop=native["finish_reason"], witness=watch.finish())
    phases.append(now())
    digest = publish(RECORD / f"output-{slot}.json", row)
    torch.cuda.synchronize()
    phases.append(now())
    cpu = [b-a for a,b in zip(before, thread_us())]
    receipt = dict(memory, sha256=digest, phase_ns=phases, elapsed_ns=phases[-1]-phases[0],
                   worker_infer_ms=infer_ms, thread_user_system_us=cpu)
    publish(RECORD / f"time-{slot}.json", receipt)
    require(memory["cuda_max_reserved_bytes"] <= 12*GIB, "torch peak")
    path = validate(row, pre, int(slot>0))
    if timer:
        gate = parity.finish() if slot in GATES else None
        trace = dict(slot=slot, arm=SCHEDULE[slot], choices=timer.edges, restored=restored,
                     reset=request is None or not request.engines, score_path=mode,
                     native_prefill=ds._block_scores_infer is original[1],
                     layers=request.records() if request else [],gate=gate)
        publish(RECORD / f"trace-{slot}.json",trace)
        check_trace(trace,slot,row["token_ids"])
    reference = HERE.parent / "WP-0067/evidence" / f"output-{int(slot > 0)}.json"
    require(path == "triton" and sha(reference.read_bytes()) == digest, "stock parity")
    return path, digest


def main(fd):
    start = now()
    require(os.getpid() == os.getpgrp() and os.path.samestat(os.fstat(fd), LOCK.stat())
            and Path.cwd() == RUN and read(RECORD / "opening.json")["supervisor"] == os.getppid(),
            "supervisor")
    release = release_check()
    uid = os.environ["CUDA_VISIBLE_DEVICES"]
    require(not any(key.startswith("DASH_") for key in os.environ) and
            os.environ["HF_HUB_OFFLINE"] == os.environ["TRANSFORMERS_OFFLINE"] == "1", "environment")
    pre = read(COORD / "preflight.json")
    original = snapshot(MODEL, NOTICE)
    require(prepare(MODEL, NOTICE) == pre, "preflight mismatch")
    require(device(release, None, True)[0] == uid, "device identity")
    rt = setup(pre, uid)
    import torch
    t = now()
    device(release, os.getpid(), False)
    require(snapshot(MODEL, NOTICE) == original, "checkpoint before load")
    tokenizer, model, load_ms = rt.load_model(MODEL)
    loaded = None
    try:
        loaded = dict(modules=module_check(MODEL), weights=weights(model, MODEL))
        require(tokenizer.eos_token_id == 1 and torch.cuda.max_memory_reserved() <= 12*GIB, "load settings")
        loaded.update(start_ns=start, load_start_ns=t, ready_ns=now(), load_ms=load_ms,
                      reserved=torch.cuda.max_memory_reserved())
        publish(RECORD / "loaded.json", loaded)
        ds, codes = resolve(model)
        bench.torch = torch
        native = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)
        parity = Parity()
        first_path = reference = None
        for i in range(len(SCHEDULE)):
            device(release, os.getpid(), False)
            volume()
            require(snapshot(MODEL, NOTICE) == original, "checkpoint before call")
            module_check(MODEL)
            begin = now()
            publish(RECORD / f"start-{i}.json", dict(slot=i, mono=begin))
            if i>3:
                require(parity.passed and not parity.reference,"gate incomplete")
            path,digest = read_page(rt,model,tokenizer,i,pre,ds,native,codes,parity)
            if i == 0:
                first_path = path
                with torch.no_grad():
                    example = cutoff(ds,"cuda:0")
                torch.cuda.synchronize()
                require(torch.cuda.max_memory_reserved()<=12*GIB,"cutoff peak")
                publish(RECORD / "cutoff.json",example)
            if i == 1:
                reference = digest
            require(first_path == path, "prefill path changed")
            modules = module_check(MODEL)
            require(snapshot(MODEL, NOTICE) == original, "checkpoint after call")
            require(now() - begin <= 360*10**9, "slot deadline")
            publish(RECORD / f"valid-{i}.json", dict(mono=now(), modules=modules, path=path,
                    sha256=digest, same_as_first=None if i == 0 else digest == reference))
        require(parity.passed and ds._dash_decode_forward is native[0],"series end")
        device(release,os.getpid(),False)
        volume()
        with torch.no_grad(),torch.autocast(device_type="cuda",enabled=False):
            replay(ds,model,parity.samples,RECORD)
    finally:
        check_model(MODEL, NOTICE)
        require(snapshot(MODEL, NOTICE) == original, "checkpoint after suite")
        require(loaded is not None, "post-load verification failed")
        final = dict(modules=module_check(MODEL), weights=weights(model, MODEL))
        require(final["weights"] == loaded["weights"], "changed router")
        publish(RECORD / "verified.json", dict(final, mono=now()))


if __name__ == "__main__":
    try:
        main(int(sys.argv[1]))
    except BaseException as err:
        publish(RECORD / "failure.json", dict(kind=type(err).__name__, mono=now(),
                reason=str(err)[:140] if type(err) == RuntimeError else None))
        raise
