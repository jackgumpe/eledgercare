"""Resident worker for exactly one coordinator-owned, supervised series."""
from contextlib import nullcontext
import os
from pathlib import Path
import resource
import sys
from time import monotonic_ns as now
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]+[str(HERE.parent/f"WP-{i:04}") for i in (70,67,66,77,74,80)]
from audit import COORD, GIB, publish, read
from prepare import (check_model, prepare, protocol, require, sha, snapshot, verify_runtime)
from paired_observer import weights, Witness, module_check
from local_ocr.worker import RealTorchRuntime
from page_lease import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check

from positions import modules as resolve
from series import SCHEDULE, GATES, TREATED, STOCK, slots, check_trace, check_fixtures
from reuse import cutoff
from isolate import variant, install, fixtures
from dispatch import candidates, schedule
from probe import Comparison
from comparison import Parity, Clock
from inputs import render, parse, prompt, validate
from series import PLAN, CASES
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


def read_page(rt, model, tokenizer, slot, inputs, ds, original, codes, parity, ids, path, modules, proof):
    import torch
    case, arm = SCHEDULE[slot]
    kwargs = protocol.build_call_kwargs(len(inputs[case]))
    watch = Witness(model)
    timer = Clock(slot,codes,parity,path) if slot else None
    treated = slot in TREATED
    before = thread_us()
    torch.cuda.synchronize()
    phases = [now()]
    which = "B" if arm in "HbB" else "A"
    gate_probe = proof if slot in GATES else None
    diagnostic = gate_probe.observe(modules, which, steps=len(ids)) if gate_probe else nullcontext()
    dispatch = (schedule(modules, which, torch.device("cuda:0"), gate_probe,
                         prompt=len(prompt(case)), steps=len(ids)) if slot else nullcontext())
    images, raster = render(case)
    require(raster == inputs[case], "raster before infer")
    phases.append(now())
    try:
        with install(ds,watch,path,original,len(prompt(case)),len(ids)) as request:
            with diagnostic, dispatch as changes, watch, (timer if timer is not None else nullcontext()):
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
                   worker_infer_ms=infer_ms, thread_user_system_us=cpu)
    publish(RECORD / f"time-{slot}.json", receipt)
    require(memory["cuda_max_reserved_bytes"] <= 12*GIB, "torch peak")
    validate(row, case, inputs)
    if timer:
        gate = parity.finish(row["token_ids"]) if slot in GATES else None
        trace = dict(slot=slot, case=case, arm=arm, choices=timer.edges, skip=path.skip, restored=restored,
                     reset=request is None or not request.engines, score_path="reuse" if treated else "native",
                     native_prefill=ds._block_scores_infer is original[1],
                     layers=request.records() if request else [],gate=gate,
                     dispatch=changes, expert_gate=gate_probe.receipt if gate_probe else None)
        publish(RECORD / f"trace-{slot}.json",trace)
        check_trace(trace,slot,row["token_ids"])
    if arm == "W":
        prev = read(HERE.parent/"WP-0067/evidence/output-0.json")
        require(all(row[k] == prev[k] for k in ("token_ids","raw","stop","witness"))
                and row["parsed"][0]["output"] == prev["page"], "warm baseline")
    return digest, row["token_ids"]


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
        modules = candidates(model.model.layers,torch.device("cuda:0"))
        proof = Comparison()
        gates = {c:Parity(c) for c in CASES}
        paths = {arm:variant(ds,arm=="B") for arm in "AB"}
        refs = {}
        refs74 = {c:HERE.parent/f"WP-0074/evidence/output-{STOCK[c]}.json" for c in CASES}
        ids = {c:read(p)["token_ids"] for c,p in refs74.items()}
        for i, (case, arm) in enumerate(SCHEDULE):
            if arm in "abAB":
                g = gates[case]
                require(g.passed and not g.reference and proof.passed
                        and not proof.reference, "incomplete gate")
            device(release, os.getpid(), False)
            volume()
            require(snapshot(MODEL, NOTICE) == original, "checkpoint before call")
            module_check(MODEL)
            begin = now()
            publish(RECORD / f"start-{i}.json", dict(slot=i, mono=begin))
            path = None if arm=="W" else paths["B"]
            digest, tokens = read_page(rt,model,tokenizer,i,inputs,ds,native,codes,
                                       gates.get(case),ids.get(case,[]),path,modules,proof)
            if i == 0:
                with torch.no_grad():
                    example = cutoff(ds,"cuda:0")
                    tests = fixtures(ds,paths,"cuda:0")
                    check_fixtures(tests)
                    publish(RECORD/"fixtures.json",tests)
                torch.cuda.synchronize()
                require(torch.cuda.max_memory_reserved()<=12*GIB,"cutoff peak")
                publish(RECORD / "cutoff.json",example)
            if case in CASES:
                require(digest == sha(refs74[case].read_bytes()), "archived stock output")
            if arm in "WG":
                refs[case], ids[case] = digest, tokens
            require(refs[case] == digest and ids[case] == tokens, "stock mismatch")
            hashes = module_check(MODEL)
            require(snapshot(MODEL, NOTICE) == original, "checkpoint after call")
            require(now() - begin <= 360*10**9, "slot deadline")
            publish(RECORD / f"valid-{i}.json", dict(mono=now(), modules=hashes, path="triton",
                    sha256=digest, same_as_first=digest == refs[case]))
            if arm == "H":
                g = gates[case]
                require(g.passed and not g.reference and proof.passed, "diagnostic comparison")
                g.rows.clear()
                g.expected.clear()
        require(proof.passed and all(g.passed for g in gates.values())
                and ds._dash_decode_forward is native[0],"series end")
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
