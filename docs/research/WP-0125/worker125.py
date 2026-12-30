"""Resident worker for exactly one coordinator-owned, supervised series."""
import inspect
import os
from pathlib import Path
import sys
from time import monotonic_ns as now, sleep
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from lease125 import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check
from experiment import render, reference, expected_inputs, sources
import probe125 as cap
from probe125 import Capture, retain
sys.path.insert(0,str(cap.PRIOR))
import protocol113
sys.path.insert(0,str(HERE.parent/"WP-0111"))
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import SAMPLE, reference as pinned
from probe125 import PLAN
from audit import COORD, GIB, publish, read
from prepare import (check_model, prepare, protocol, require, sha, snapshot, verify_runtime)
from paired_observer import weights, Witness, module_check
from local_ocr.worker import RealTorchRuntime
from positions import modules as resolve
from isolate import variant
from components import activate
import bench

MODEL = PRIVATE.parents[1] / "models/Unlimited_OCR_2_04809669"
NOTICE = PRIVATE.parents[1] / ("models/notices/Unlimited-OCR-2_" + protocol.MODEL_REVISION)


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


def audit_binding(model):
    import torch
    from transformers import cache_utils
    require(sha(Path(cache_utils.__file__).read_bytes()) ==
            "948b63ada8229fa46cc0d6eb28bf9a4f2e0a4721c1eb1b1d19b967019d96e4ac", "cache binding")
    hooks = torch.nn.modules.module
    require(not hooks._global_forward_pre_hooks and not hooks._global_forward_hooks and
            all(not m._forward_hooks and not m._forward_pre_hooks for m in model.modules()),
            "unexpected model hook")


def startup(rt, model, tokenizer, inputs, ds, native, ref, paths, entered, release):
    """Restore the WP-0098 stock warm-up and device fixtures before the native controls."""
    import torch
    from experiment import parse, prompt, verify_output, check_fixtures
    from reuse import cutoff
    from isolate import fixtures

    device(release, os.getpid(), False)
    volume()
    start = now()
    publish(RECORD/"warm-start.json", dict(mono=start))
    case = "warm"
    kwargs = protocol.build_call_kwargs(len(inputs[case]))
    witness = Witness(model)
    binding = []
    images, raster = render(case)
    try:
        require(raster == inputs[case], "warm raster")
        with activate(ds, witness, "W", None, native, len(prompt(case)), 0, binding) as req:
            with witness:
                raw, count, _, memory = rt.run_infer_multi(model, tokenizer, images, kwargs)
    finally:
        for image in images:
            image.close()
    one, = witness.native_results
    require(req is None and binding == ["A","A"] and len(raw.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES
            and memory["cuda_max_reserved_bytes"] <= 12*GIB, "warm stock path")
    row = dict(case=case, raw=raw, raw_sha256=sha(raw.encode()), count=count, rasters=raster,
               prompt=protocol.PROMPT, kwargs=kwargs, parsed=parse(raw, raster),
               token_ids=one["token_ids"], native_match=(raw == one["text"] and
               count == len(one["token_ids"]) and one["prompt_len"] == len(witness.prompt_ids)),
               pages=one["num_pages_out"], expected=one["expected_pages"],
               stop=one["finish_reason"], witness=witness.finish())
    digest = publish(RECORD/"warm-output.json",row)
    verify_output(row,0,inputs,ref)
    require(digest == release["warm_sha256"], "stock warm-up mismatch")
    with torch.no_grad():
        example = cutoff(ds,"cuda:0")
        tests = fixtures(ds,paths,"cuda:0")
        check_fixtures(tests)
    torch.cuda.synchronize()
    peak = torch.cuda.max_memory_reserved()
    require(peak <= 12*GIB and now()-start<=420*10**9 and now()-entered<=600*10**9, "warm bounds")
    publish(RECORD/"warm-verified.json",dict(mono=now(), sha256=digest, peak=peak,
                                              cutoff=example, fixtures=tests))


def window(rt, model, tokenizer, ds, native, row, inputs, slot, pieces, remaining, left):
    import torch
    from raw113 import source
    import io
    from contextlib import redirect_stdout
    case, arm = row
    watch = Witness(model)
    scope = inspect.unwrap(model._uocr_generate).__globals__
    repeat, page = (scope[k] for k in cap.KEYS)
    tap = Capture(arm,pieces,remaining)
    if arm=="I":
        tap.left=left
    require(all(fn.__code__ in watch.targets for fn in (repeat,page)),"native observer targets")
    kwargs = protocol.build_call_kwargs(3)
    binding = []
    images,rasters = source.render(case)
    try:
        require(rasters==inputs[case], "fresh stock input")
        with activate(ds,watch,"A",None,native,827,0,binding) as req:
            with watch,tap.install(scope),redirect_stdout(io.StringIO()):
                raw,n,_,gpu = rt.run_infer_multi(model,tokenizer,images,kwargs)
    finally:
        for image in images:
            image.close()
    require((ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,
            ds._decode_attend)==native and binding==["A","A"] and req is None and
            tuple(scope[k] for k in cap.KEYS)==(repeat,page),"stock restoration")
    torch.cuda.synchronize()
    this_peak = torch.cuda.max_memory_reserved()
    peak = this_peak
    require(peak<=12*GIB and tap.prompt_ids==source.prompt(case),"prompt or cap")
    snap = dict(tap.snapshot(),peak=this_peak)
    result, = watch.native_results
    out = dict(case=case,raw=raw,raw_sha256=sha(raw.encode()),count=n,rasters=rasters,
               prompt=protocol.PROMPT,kwargs=kwargs,
               token_ids=result["token_ids"],native_match=(raw==result["text"] and
               n==len(result["token_ids"]) and result["prompt_len"]==len(watch.prompt_ids)),
               pages=result["num_pages_out"],expected=result["expected_pages"],
               stop=result["finish_reason"],witness=watch.finish())
    trace = dict(snap,arm=arm,discarded=[])
    h,obs,verdict = retain(RECORD,slot,row,out,trace,inputs,pieces)
    require(gpu["cuda_max_reserved_bytes"]<=12*GIB,"inference cap")
    record=dict(target=row,output=h,scores=obs,verdict=verdict,peak=peak)
    if arm=="I":
        choice=tap.selection if tap.view is not None else cap.route(left,None)
        # Bind the actual selected output after native return. Neither grade nor
        # case, decoded text, suffix IDs or trial digest entered the decision.
        l=read(RECORD/f"trial-{slot-1}.json")
        require(l["target"]==[case,"L"],"paired slot")
        if choice["reason"] in ("no_fork","same"):
            require(h==l["output"],"drift without an intervention")
        record["selection"]=cap.bind(choice,l["output"],h)
    return record,tap.view if arm=="L" else None


def main(fd,owner):
    start = now()
    require(os.getpid() == os.getpgrp() and os.path.samestat(os.fstat(fd), LOCK.stat())
            and Path.cwd() == RUN and read(RECORD / "opening.json")["supervisor"] == os.getppid(),
            "supervisor")
    while not (RECORD/f"begin-{owner}.json").exists() and now()-start<5*10**9:
        sleep(.01)
    require(owner in cap.GROUPS and read(RECORD/f"begin-{owner}.json")["pid"]==os.getpid(), "worker binding")
    release = release_check(opening=False)
    uid = os.environ["CUDA_VISIBLE_DEVICES"]
    require(not any(key.startswith("DASH_") for key in os.environ) and
            os.environ["HF_HUB_OFFLINE"] == os.environ["TRANSFORMERS_OFFLINE"] == "1", "environment")
    pre = read(COORD / "preflight.json")
    inputs = expected_inputs()
    import register113
    register = cap.inputs()
    pieces = cap.Pieces(MODEL/"tokenizer.json")
    remaining = [cap.MAX_EVENTS]
    ref = reference()
    require(all(ref[c] == pinned(c) for c in SAMPLE), "prior complete references")
    require(register113.identity()==release["register"],"register changed")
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
        loaded = dict(modules=module_check(MODEL), weights=weights(model, MODEL))
        require(tokenizer.eos_token_id == 1 and torch.cuda.max_memory_reserved() <= 12*GIB, "load settings")
        loaded.update(start_ns=start, load_start_ns=t, ready_ns=now(), load_ms=load_ms,
                      reserved=torch.cuda.max_memory_reserved())
        publish(RECORD / f"loaded-{owner}.json", loaded)
        ds, _ = resolve(model)
        bench.torch = torch
        native = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)
        paths = {arm:variant(ds,arm=="B") for arm in "AB"}
        startup(rt, model, tokenizer, inputs, ds, native, ref, paths,
                read(RECORD/f"begin-{owner}.json")["mono"], release)
        audit_binding(model)
        left=None
        for i,row in enumerate(cap.SCHEDULE):
            device(release,os.getpid(),False)
            volume()
            begin = now()
            publish(RECORD/f"start-{i}.json",dict(slot=i,mono=begin))
            record,left = window(rt,model,tokenizer,ds,native,row,register,i,pieces,remaining,left)
            digest = publish(RECORD/f"trial-{i}.json",record)
            module_check(MODEL)
            audit_binding(model)
            require(snapshot(MODEL,NOTICE)==original and record["peak"]<=12*GIB and
                    now()-begin<420*10**9, "trial limits")
            publish(RECORD/f"valid-{i}.json",dict(slot=i,mono=now(),sha256=digest))
        require(ds._dash_decode_forward is native[0] and sources()==release["sources"]
                and cap.references()==release["references"],"end state")
        publish(RECORD/"decision.json",cap.completion())
    finally:
        check_model(MODEL, NOTICE)
        require(snapshot(MODEL, NOTICE) == original, "checkpoint after suite")
        if loaded is not None:
            final = dict(modules=module_check(MODEL), weights=weights(model, MODEL))
            require(final["weights"] == loaded["weights"], "changed router")
            publish(RECORD / f"verified-{owner}.json", dict(final, mono=now()))


if __name__ == "__main__":
    try:
        main(int(sys.argv[1]),sys.argv[2])
    except BaseException as err:
        publish(RECORD / "failure.json", dict(kind=type(err).__name__, mono=now(),
                reason=str(err)[:140] if type(err) == RuntimeError else None))
        raise
