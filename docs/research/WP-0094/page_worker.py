"""Resident worker for exactly one coordinator-owned, supervised series."""
from contextlib import nullcontext
import inspect
import os
from pathlib import Path
import resource
import sys
from time import monotonic_ns as now, sleep
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from page_lease import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check
from experiment import (SCHEDULE, GROUPS, PLAN, DIAGNOSTIC, N, check_trace, check_fixtures, check_cutoff,
                   sources, reference, verify_output, parse, render, prompt, expected_inputs)
from chronology import Clock
from replay import Study
from attention import weight_hashes
from sweeps import Collection
from experiment import main_weights
from audit import COORD, GIB, publish, read
from prepare import (check_model, prepare, protocol, require, sha, snapshot, verify_runtime)
from paired_observer import weights, Witness, module_check
from local_ocr.worker import RealTorchRuntime
from positions import modules as resolve
from reuse import cutoff
from isolate import variant, fixtures
from components import activate
import bench

MODEL = PRIVATE.parents[1] / "models/Unlimited_OCR_2_04809669"
NOTICE = PRIVATE.parents[1] / ("models/notices/Unlimited-OCR-2_" + protocol.MODEL_REVISION)


def thread_us():
    u = resource.getrusage(resource.RUSAGE_THREAD)
    return [round(t*1e6) for t in (u.ru_utime, u.ru_stime)]


def setup(pre, uid, owner):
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
    require(torch.cuda.get_allocator_backend()=="native","non-native allocator")
    publish(RECORD / f"platform-{owner}.json", platform)
    return rt


def read_page(rt, model, tokenizer, slot, inputs, ds, original, codes, ref, path, study, main_graphs):
    import torch
    case, mode = SCHEDULE[slot]
    measured = mode!="W"
    arm = "B" if measured else "W"
    kwargs = protocol.build_call_kwargs(len(inputs[case]))
    watch = Witness(model)
    timer = Clock(codes) if measured else None
    before = thread_us()
    torch.cuda.synchronize()
    phases = [now()]
    images, raster = render(case)
    require(raster == inputs[case], "raster before infer")
    phases.append(now())
    try:
        binding = []
        with activate(ds,watch,arm,path,original,len(prompt(case)),N[case],binding) as request:
            with study.bind(slot,[layer.dash_router for layer in watch.layers]) if measured else nullcontext():
                with main_graphs.bind(slot,watch) if measured else nullcontext():
                    with watch, (timer if measured else nullcontext()):
                        raw, count, infer_ms, memory = rt.run_infer_multi(model, tokenizer, images, kwargs)
                    publish(RECORD / f"raw-{slot}.json", dict(raw=raw, count=count, native=watch.native_results))
    finally:
        for image in images:
            image.close()
    phases.append(now())
    require(len(raw.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES, "raw size")
    restored = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)==original
    require(restored and (request is None or not request.engines),"exit state")
    native, = watch.native_results
    row = dict(case=case, raw=raw, raw_sha256=sha(raw.encode()), count=count, rasters=raster,
               prompt=protocol.PROMPT, kwargs=kwargs, parsed=parse(raw, raster),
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
                   worker_infer_ms=infer_ms, thread_user_system_us=cpu,
                   peak_host_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    publish(RECORD / f"time-{slot}.json", receipt)
    require(memory["cuda_max_reserved_bytes"] <= 12*GIB, "torch peak")
    verify_output(row,slot,inputs,ref)
    if measured:
        trace = dict(slot=slot, case=case, mode=mode, skip=path.skip, restored=restored,
                     reduced=False, binding=binding, reset=not request.engines,
                     native_prefill=ds._block_scores_infer is original[1],
                     layers=request.records(), choices=timer.choices if timer else [],
                     prefill=timer.prefill if timer else [],
                     projection=study.projection, attention=main_graphs.record)
        publish(RECORD / f"trace-{slot}.json",trace)
        check_trace(trace,slot,row["token_ids"])
    return digest


def main(fd,owner):
    start = now()
    require(os.getpid() == os.getpgrp() and os.path.samestat(os.fstat(fd), LOCK.stat())
            and Path.cwd() == RUN and read(RECORD / "opening.json")["supervisor"] == os.getppid(),
            "supervisor")
    while not (RECORD/f"begin-{owner}.json").exists() and now()-start<5*10**9:
        sleep(.01)
    require(owner in GROUPS and read(RECORD/f"begin-{owner}.json")["pid"]==os.getpid(), "worker binding")
    release = release_check(opening=False)
    uid = os.environ["CUDA_VISIBLE_DEVICES"]
    require(not any(key.startswith("DASH_") for key in os.environ) and
            os.environ["HF_HUB_OFFLINE"] == os.environ["TRANSFORMERS_OFFLINE"] == "1", "environment")
    pre = read(COORD / "preflight.json")
    inputs = read(PLAN/"rasters.json")
    ref = reference()
    require(inputs==expected_inputs(), "pinned rasters")
    original = snapshot(MODEL, NOTICE)
    require(prepare(MODEL, NOTICE) == pre, "preflight mismatch")
    require(device(release, None, True)[0] == uid, "device identity")
    rt = setup(pre, uid, owner)
    import torch
    t = now()
    device(release, os.getpid(), False)
    require(snapshot(MODEL, NOTICE) == original, "checkpoint before load")
    tokenizer, model, load_ms = rt.load_model(MODEL)
    loaded = None
    try:
        loaded = dict(modules=module_check(MODEL), weights=weights(model, MODEL),
                      main_weights=weight_hashes(model, MODEL))
        require(tokenizer.eos_token_id == 1 and torch.cuda.max_memory_reserved() <= 12*GIB, "load settings")
        loaded.update(start_ns=start, load_start_ns=t, ready_ns=now(), load_ms=load_ms,
                      reserved=torch.cuda.max_memory_reserved())
        publish(RECORD / f"loaded-{owner}.json", loaded)
        ds, codes = resolve(model)
        bench.torch = torch
        native = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)
        codes["prepare"] = inspect.unwrap(model.infer).__globals__["_uocr_build_inputs"].__code__
        paths = {arm:variant(ds,arm=="B") for arm in "AB"}
        study = Study(torch,ds)
        main_graphs=Collection(study,[layer.self_attn for layer in model.model.layers])
        require(loaded["main_weights"]==main_weights(),"main checkpoint drift")
        for i in GROUPS[owner]:
            case,mode=SCHEDULE[i]
            device(release, os.getpid(), False)
            volume()
            require(snapshot(MODEL, NOTICE) == original, "checkpoint before call")
            module_check(MODEL)
            begin = now()
            publish(RECORD / f"start-{i}.json", dict(slot=i, mono=begin))
            before=study.labels.sample(torch)
            digest = read_page(rt,model,tokenizer,i,inputs,ds,native,codes,ref,paths["B"] if mode!="W" else None,study,main_graphs)
            after=study.labels.sample(torch)
            publish(RECORD / f"memory-{i}.json",dict(before=before,after=after,
                    live=study.live if mode!="W" else None,
                    released=study.released if mode!="W" else None,
                    references=len(study.refs),alive=sum(ref() is not None for ref in study.refs),
                    main_live=main_graphs.live if mode!="W" else None,
                    main_released=main_graphs.released if mode!="W" else None,
                    main_refs=len(main_graphs.refs),
                    main_alive=sum(ref() is not None for ref in main_graphs.refs)))
            if mode=="W":
                with torch.no_grad():
                    example = cutoff(ds,"cuda:0")
                    tests = fixtures(ds,paths,"cuda:0")
                    check_fixtures(tests)
                    publish(RECORD/f"fixtures-{owner}.json",tests)
                torch.cuda.synchronize()
                require(torch.cuda.max_memory_reserved()<=12*GIB,"cutoff peak")
                publish(RECORD / f"cutoff-{owner}.json",example)
            elif i in DIAGNOSTIC:
                require(study.empty() and not any(ref() is not None for ref in study.refs),
                        "router still active")
                with torch.no_grad(), torch.autocast(device_type="cuda",enabled=False):
                    main_graphs.local(RECORD)
            require(torch.cuda.max_memory_reserved()<=12*GIB,"post-request peak")
            hashes = module_check(MODEL)
            require(snapshot(MODEL, NOTICE) == original, "checkpoint after call")
            require(now() - begin <= 180*10**9, "slot deadline")
            publish(RECORD / f"valid-{i}.json", dict(mono=now(), modules=hashes, path="triton",
                    sha256=digest, stock_checked=True))
        require(main_graphs.empty() and not hasattr(main_graphs,"sample"),"attention retirement")
        require(study.empty() and ds._router_qk is study.original and
                ds._dash_decode_forward is native[0] and sources()==release["sources"],
                "series end")
    finally:
        check_model(MODEL, NOTICE)
        require(snapshot(MODEL, NOTICE) == original, "checkpoint after suite")
        if loaded is not None:
            final = dict(modules=module_check(MODEL), weights=weights(model, MODEL),
                      main_weights=weight_hashes(model, MODEL))
            require(final["weights"] == loaded["weights"] and
                    final["main_weights"]==loaded["main_weights"], "changed projection")
            publish(RECORD / f"verified-{owner}.json", dict(final, mono=now()))


if __name__ == "__main__":
    try:
        main(int(sys.argv[1]),sys.argv[2])
    except BaseException as err:
        publish(RECORD / "failure.json", dict(kind=type(err).__name__, mono=now(),
                reason=str(err)[:140] if type(err) == RuntimeError else None))
        raise
