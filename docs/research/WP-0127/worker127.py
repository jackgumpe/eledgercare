"""Resident worker for exactly one coordinator-owned, supervised series."""
from contextlib import ExitStack
import gc
import os
from pathlib import Path
import sys
from time import monotonic_ns as now, sleep
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from lease127 import PRIVATE, RECORD, LOCK, RUN, device, volume, release_check
from experiment import render, reference, expected_inputs, sources
import protocol127 as cap
sys.path.insert(0,str(HERE.parent/"WP-0111"))
sys.path.insert(0,str(HERE.parent/"WP-0103"))
from design import SCHEDULE, MAX_STEPS, SAMPLE, digest as hash_json, reference as pinned
from lease127 import COORD as PLAN
from judgment import judge, visits
from replay import Study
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


def trial(rt, model, tokenizer, slot, inputs, ds, original, ref, path):
    import torch
    from probe import run
    case, arm, light = SCHEDULE[slot]
    torch.cuda.synchronize()
    opened = now()
    images, raster = render(case)
    witness = Witness(model)
    binding = []
    try:
        kwargs = protocol.build_call_kwargs(len(images))
        require(raster == inputs[case] and kwargs == ref["kwargs"], "fresh window")
        def generate():
            return rt.run_infer_multi(model, tokenizer, images, kwargs)

        with activate(ds, witness, "B", path, original, 827, MAX_STEPS+1, binding) as req:
            with witness:
                result = run(model, req, ds, Study(torch, ds), generate, arm,
                             () if light else SAMPLE[case], ref["witness"]["prompt_ids"])
    finally:
        for image in images:
            image.close()
    torch.cuda.synchronize()
    closed = now()
    result.update(opened=opened, closed=closed, design=SCHEDULE[slot])
    require(binding == ["B", "B"] and req.calls == len(result["retained"]["streamed"])*12 and not req.engines
            and (ds._dash_decode_forward, ds._block_scores_infer, ds._infer_route_select,
                 ds._decode_attend) == original, "restored binding")
    state = witness.finish()
    native, = witness.native_results
    a = result["retained"]
    require(native["token_ids"] == a["streamed"] and native["finish_reason"] == "stop"
            and native["expected_pages"] == native["num_pages_out"] == 3
            and native["prompt_len"] == 827 and sha(native["text"].encode()) == a["text"],
            "native callbacks")
    for key in ("ngram", "page", "bail", "returned", "tripwire", "prompt_ids", "router",
                "prefill_layout", "prefill_ids", "prefill_ok", "eos", "triton", "triton_ok",
                "triton_none", "handled", "dense"):
        require(state[key] == ref["witness"][key], "native observer "+key)
    physical = list(visits(result["rounds"]))
    require(len(witness.decoding) == len(physical), "visit count")
    values = torch.stack([q.reshape(()) for _, _, q in witness.decoding]).tolist()
    require(all(i == layer and pos == actual == length-1
                for (i, length, _), actual, (layer, pos) in
                zip(witness.decoding, values, physical, strict=True)), "physical positions")
    n = len(physical)//12
    require(state["layout"] == n+1 and all(v == [n+int(k not in ("attend","decode"))]*12
            for k,v in state["layers"].items()), "native path")
    result.update(observed_positions=len(physical), singleton_forwards=state["forwards"],
                  positions_sha256=hash_json([[layer,pos] for (layer,_,_),pos in
                                             zip(witness.decoding,values,strict=True)]))
    return result


def startup(rt, model, tokenizer, inputs, ds, native, ref, paths, entered, release):
    """Restore the WP-0098 stock warm-up and device fixtures before the first w09."""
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
    register=register113.validate(read(PLAN.parent/"WP-0113/rasters.json"))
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
    lifetime = ExitStack()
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
        path = paths["B"]
        startup(rt, model, tokenizer, inputs, ds, native, ref, paths,
                read(RECORD/f"begin-{owner}.json")["mono"], release)
        sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0105")]
        import challenge105 as challenge
        import experiment110 as study
        import down110, probes110, stores110
        diagnostics = {}
        controls, windows = {}, {}
        import observe111, qualify111, banks111, clocks113
        from document127 import Document, window as read_window
        import spacing127 as spacing
        import grade127
        sys.path.insert(0,str(HERE.parent/"WP-0115"))
        from recovery115 import token_loop
        pieces=spacing.Pieces(MODEL/"tokenizer.json")
        remaining=[cap.MAX_EVENTS]
        dense_rows={}
        require(cap.ORDER==clocks113.ORDER and cap.CASES==clocks113.CASES and
                cap.DENSE==clocks113.DENSE and cap.EXPANDED==clocks113.EXPANDED,"register bindings")
        qualified=[]
        allowed=False
        docs=[]
        for i in cap.GROUPS[owner]:
            device(release, os.getpid(), False)
            volume()
            require(snapshot(MODEL, NOTICE) == original, "checkpoint before trial")
            module_check(MODEL)
            audit_binding(model)
            begin = now()
            publish(RECORD / f"start-{i}.json", dict(slot=i, mono=begin))
            case, arm, slot = cap.SCHEDULE[i]
            issue = None
            if slot is not None:
                require(SCHEDULE[slot] == [case, arm, 0], "audit binding")
                obs = observe111.Observer(model)
                with obs.listen(arm == "P"):
                    record = trial(rt, model, tokenizer, slot, inputs, ds, native, ref[case], path)
                issue = judge(slot, record, controls.get(case), ref[case])
                previous = read(HERE.parent/f"WP-0103/evidence/trial-{slot}.json")
                for key in ("retained","rounds","verdicts","staged","positions_sha256"):
                    if record[key]!=previous[key]:
                        issue = issue or "prior "+key
                if slot in (0,4):
                    controls[case] = record["retained"]
                if not issue and arm == "P":
                    with torch.inference_mode():
                        window, ledger = obs.finish(record)
                    windows[case] = window
                    record["ledger"] = publish(RECORD/f"routes-{case}.json", ledger)
                    record["capture"] = observe111.verify(ledger, read(cap.HISTORY/f"routes-{case}.json"),
                                                         record["graph_calls"][0])
                    del window, ledger
                del obs
            elif i<9:
                with torch.inference_mode():
                    target = torch.device("cuda:0")
                    if arm=="emitted":
                        details = study.emitted(target)
                        diagnostics[arm] = details["passed"]
                        record = dict(result=details)
                    elif arm in ("probes", "stores"):
                        probe = probes110 if arm=="probes" else stores110
                        details = probe.run(target,down110.launch)
                        observed = probe.verify(details)
                        require(type(observed["passed"]) is bool and
                                observed["passed"] is details["passed"], "diagnostic summary")
                        if arm=="stores":
                            if observed["guards"]:
                                publish(RECORD/"safety-stores.json",details)
                            require(observed["guards"] == 0, "store guard changed")
                        diagnostics[arm] = observed["passed"]
                        record = dict(result=details)
                if not diagnostics[arm]:
                    issue="diagnostic "+arm
            elif i==9:
                require(set(diagnostics)=={"emitted","probes","stores"} and
                        all(diagnostics.values()) and set(windows)==set(SAMPLE),"diagnostic gate")
                gc.collect()
                torch.cuda.synchronize()
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                lifetime.enter_context(torch.no_grad())
                live=lifetime.enter_context(banks111.resident_set(model,(1,2)))
                cap.bank_check(live.memory,(1,2),False)
                record=dict(snapshot=live.memory)
            elif i<21:
                layer=i-9
                record=qualify111.audit(model,live,windows,layer)
                if record["passed"]:
                    qualified.append(layer)
                else:
                    issue=f"layer {layer} divergence"
            elif i==21:
                require(qualified==list(cap.LAYERS) and live.counts()==cap.counts(0,{}),"layer gate")
                lifetime.close()
                cap.bank_check(live.memory,(1,2),True)
                record=dict(snapshot=live.memory,qualified=qualified)
                del live
                windows.clear()
                gc.collect()
                torch.cuda.synchronize()
                torch.cuda.empty_cache()
                allowed=True
            elif i<cap.FIRST:
                require(allowed and qualified==list(cap.LAYERS) and not windows and
                        arm=="dense" and case==cap.DENSE[i-cap.ADMIT],"dense order")
                j=cap.CASES.index(case)
                row,_,record=read_window(rt,model,tokenizer,register,ds,native,path,
                                          None,{},None,None,0,j,pieces,remaining,True)
                data=(RECORD/f"output-D-{j}.json").read_bytes()
                require(sha(data)==row["output"],"dense link")
                dense_rows[case]=data
                record["window"]=row
                record["replay"]=spacing.verify(case,read(RECORD/f"output-D-{j}.json"),
                                                read(RECORD/f"scores-D-{j}.json"),pieces)
                if i==cap.FIRST-1:
                    gate=grade127.dense(dense_rows,register)
                    record["gate"]=publish(RECORD/"dense.json",gate)
                    if gate["passed"] is not True:
                        issue="dense grade"
            else:
                require(allowed and qualified==list(cap.LAYERS) and not windows,"unqualified generation")
                d,j=divmod(i-cap.FIRST,len(cap.CASES))
                require(case==cap.CASES[j] and arm==cap.ORDER[d] and len(docs)==d,"document order")
                if j==0:
                    require(not any("moe_infer" in m.mlp.__dict__ for m in model.model.layers[1:]),
                            "instance override")
                    document=lifetime.enter_context(Document(d,model,ds,docs[0] if docs else None,pieces,remaining))
                record=document.visit(j,rt,tokenizer,register,native,path)
                require(not any("moe_infer" in m.mlp.__dict__ for m in model.model.layers[1:]),
                        "expert restoration")
                if j==len(cap.CASES)-1:
                    lifetime.close()
                    docs.append(record["document"])
                    del document
                    if d==0:
                        gate=grade127.full(read(RECORD/"document-0.json"),register)
                        loops=[]
                        for k,c in enumerate(cap.CASES):
                            file=RECORD/f"output-0-{k}.json"
                            if c in dense_rows:
                                require(file.read_bytes()==dense_rows[c],"dense repeat drift")
                            if token_loop(read(file)["token_ids"]) is not None:
                                loops.append(c)
                        record["gate"]=publish(RECORD/"full.json",dict(grade=gate,loops=loops))
                        if gate["passed"] is not True or loops:
                            issue="full grade"
                    if len(docs)==len(cap.ORDER):
                        clocks113.verify(docs)
            if slot is None:
                torch.cuda.synchronize()
                record.update(peak=torch.cuda.max_memory_reserved(), design=cap.SCHEDULE[i])
            digest = publish(RECORD/f"trial-{i}.json", record)
            module_check(MODEL)
            audit_binding(model)
            require(snapshot(MODEL, NOTICE) == original and record["peak"] <= 12*GIB and
                    now()-begin < 420*10**9, "trial limits")
            publish(RECORD/f"valid-{i}.json", dict(slot=i, mono=now(), sha256=digest, difference=issue))
            if issue:
                break
        if not issue:
            require(allowed and len(docs)==len(cap.ORDER) and i==cap.SLOTS-1,"incomplete documents")
        publish(RECORD/"decision.json", dict(completed=i+1,
                status="inconclusive" if issue else "pass", difference=issue))
        require(ds._dash_decode_forward is native[0] and cap.references()==release["references"] and sources()==release["sources"], "end state")
    finally:
        lifetime.close()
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
