"""Resident worker for exactly one coordinator-owned, supervised series."""
from contextlib import nullcontext
import inspect
import os
from pathlib import Path
import resource
import sys
from time import monotonic_ns as now
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,74,77)]
from audit import COORD, GIB, publish, read
from prepare import (check_model, prepare, protocol, require, sha, snapshot, verify_runtime)
from paired_observer import weights, Witness, module_check
from local_ocr.worker import RealTorchRuntime
from page_lease import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check

from positions import modules as resolve
from series import SCHEDULE, check_trace, check_fixtures, sources
from reuse import cutoff
from isolate import variant, fixtures
from components import activate
from chronology import Clock
from grading import assemble, accuracy
from inputs import render, parse, prompt, validate
from series import PLAN, WIDTH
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


def read_page(rt, model, tokenizer, slot, inputs, ds, original, codes, ids, path):
    import torch
    case, arm = SCHEDULE[slot]
    kwargs = protocol.build_call_kwargs(len(inputs[case]))
    watch = Witness(model)
    timer = Clock(codes) if slot else None
    before = thread_us()
    torch.cuda.synchronize()
    phases = [now()]
    images, raster = render(case)
    require(raster == inputs[case], "raster before infer")
    phases.append(now())
    try:
        binding = []
        with activate(ds,watch,arm,path,original,len(prompt(case)),len(ids),binding) as request:
            with watch, (timer if timer is not None else nullcontext()):
                raw, count, infer_ms, memory = rt.run_infer_multi(model, tokenizer, images, kwargs)
    finally:
        for image in images:
            image.close()
    phases.append(now())
    require(len(raw.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES, "raw size")
    # Persist the exact return before parsing, path classification or any parity decision.
    publish(RECORD / f"raw-{slot}.json", dict(raw=raw, count=count, native=watch.native_results))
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
    validate(row, case, inputs)
    if timer:
        trace = dict(slot=slot, case=case, arm=arm, skip=bool(path and path.skip), restored=restored,
                     reuse=request is not None, binding=binding,
                     reset=request is None or not request.engines, native_prefill=ds._block_scores_infer is original[1],
                     layers=request.records() if request else [], choices=timer.choices,
                     prefill=timer.prefill)
        publish(RECORD / f"trace-{slot}.json",trace)
        check_trace(trace,slot,row["token_ids"])
    if arm == "W":
        prev = read(HERE.parent/"WP-0067/evidence/output-0.json")
        require(all(row[k] == prev[k] for k in ("token_ids","raw","stop","witness"))
                and row["parsed"][0]["output"] == prev["page"], "warm baseline")
    return digest, row["token_ids"], row["parsed"], phases[0]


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
    inputs = read(PLAN/"rasters.json")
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
        codes["prepare"] = inspect.unwrap(model.infer).__globals__["_uocr_build_inputs"].__code__
        paths = {arm:variant(ds,arm=="B") for arm in "AB"}
        refs,ids = {},{}
        groups,digests = [],[]
        binding = None
        for i, (case, arm) in enumerate(SCHEDULE):
            device(release, os.getpid(), False)
            volume()
            require(snapshot(MODEL, NOTICE) == original, "checkpoint before call")
            module_check(MODEL)
            begin = now()
            publish(RECORD / f"start-{i}.json", dict(slot=i, mono=begin))
            path = paths["B"] if arm in "BE" else None
            require(not path or case in ids, "stock reference missing")
            digest,tokens,pages,origin = read_page(rt,model,tokenizer,i,inputs,ds,native,codes,
                                                    ids.get(case,[]),path)
            if i == 0:
                with torch.no_grad():
                    example = cutoff(ds,"cuda:0")
                    tests = fixtures(ds,paths,"cuda:0")
                    check_fixtures(tests)
                    publish(RECORD/"fixtures.json",tests)
                torch.cuda.synchronize()
                require(torch.cuda.max_memory_reserved()<=12*GIB,"cutoff peak")
                publish(RECORD / "cutoff.json",example)
            elif case not in refs:
                require(arm=="A" and i<=WIDTH,"unexpected reference")
                refs[case],ids[case] = digest,tokens
            if i:
                require(refs[case]==digest and ids[case]==tokens,"stock mismatch")
                if not groups:
                    doc_start = origin
                groups.append(pages)
                digests.append(digest)
                if i%WIDTH==0:
                    doc = (i-1)//WIDTH
                    output = assemble(groups,digests)
                    seal = publish(RECORD/f"document-{doc}.json",output)
                    torch.cuda.synchronize()
                    finish = now()
                    if binding is None:
                        binding = seal
                        publish(RECORD/"first-stock.json",accuracy(output))
                    require(seal==binding,"document parity")
                    publish(RECORD/f"duration-{doc}.json",dict(doc=doc,arm=arm,begin=doc_start,
                            end=finish,ns=finish-doc_start,sha256=seal,peak_host_kib=
                            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
                    groups,digests = [],[]
            hashes = module_check(MODEL)
            require(snapshot(MODEL, NOTICE) == original, "checkpoint after call")
            require(now() - begin <= 360*10**9, "slot deadline")
            publish(RECORD / f"valid-{i}.json", dict(mono=now(), modules=hashes, path="triton",
                    sha256=digest, same_as_first=i==0 or digest==refs[case]))
        require(ds._dash_decode_forward is native[0] and sources()==release["sources"]
                and not groups and not digests and binding is not None,
                "series end")
    finally:
        check_model(MODEL, NOTICE)
        require(snapshot(MODEL, NOTICE) == original, "checkpoint after suite")
        if loaded is not None:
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
