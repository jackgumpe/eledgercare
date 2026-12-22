"""Offline CPython 3.12 tests. The chair can also run seeded CPU parity on hidden devices."""
from pathlib import Path
from types import CodeType, FunctionType, ModuleType, SimpleNamespace
from copy import deepcopy
import dis
import inspect
import math
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker
import page_lease
import bench
from audit import ROOT, require, read
from local_ocr import observer
from comparison import Clock, Parity, TOOL
from reuse import Request, install, cutoff
from series import (DEPTH, SCHEDULE, TREATED, STAGES, check_trace, slots, labels, SITES, sample, pairs, refresh)
from inputs import prompt, layout, candidates, FILES, CASES, PAGE, PLAN, sha, expected_rgb
from report import REFERENCE, contrast, decision, profile


def reject(f,*args):
    try:
        f(*args)
    except RuntimeError:
        return
    raise AssertionError("negative fixture accepted")


def bodies():
    found = {}
    def visit(code):
        found[code.co_qualname] = code
        for child in code.co_consts:
            if isinstance(child,CodeType):
                visit(child)
    for module in ("modeling_deepseekv2","modeling_unlimitedocr","dash_attention","_sparse_base_impl"):
        path = ROOT / f"research/astra/sources/hf-{module}.py.txt"
        visit(compile(path.read_bytes(),str(path),"exec"))
    gen = found["UnlimitedOCRForCausalLM._uocr_generate"]
    require([i for _,i in dis.findlinestarts(gen)].count(1177)==1,"choice anchor")
    decode = found["_dash_decode_forward"]
    require(not decode.co_freevars and "_block_scores_infer" in decode.co_names
            and "_dash_decode_forward" in found["_patched_forward"].co_names,"decode binding")
    require({"idx_k","idx_q","q_pos","k_bar","chunk_valid"}<=set(found["_block_scores_infer"].co_varnames),
            "score locals")
    require(TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0074"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0074","paths")
    for k,q in dict(dec="_dash_decode_forward",indexer="_dash_indexer_rope",qk="_router_qk",
                    select="_infer_route_select",attend="_decode_attend",route="DeepseekV2MoE.forward",
                    experts="DeepseekV2MoE.moe_infer").items():
        require(set(SITES[k])<={v for _,v in dis.findlinestarts(found[q])}, "profile code "+q)
    return found


def synthetic():
    require(len(SCHEDULE)==49 and len(TREATED)==27, "schedule")
    rasters = read(PLAN/"rasters.json")
    for case,(src,digest,_,numbers) in FILES.items():
        require(sha((ROOT/src).read_bytes())==digest
                and [r["rgb_sha256"] for r in rasters[case]]==expected_rgb(case)
                and [r["page"] for r in rasters[case]]==numbers, "inputs")
    for case in CASES:
        match = pairs(case)
        require(len(match)==6 and len(slots(case,"D"))==2 and sum(i<j for i,j in match)==3
                and all(abs(i-j)==1 and SCHEDULE[i]==[case,"A"] and SCHEDULE[j]==[case,"B"]
                        for i,j in match), "order")
        pages = [dict(t=100 if a=="A" else 90) for _,a in SCHEDULE]
        ok = contrast(pages,"t",match)
        require(decision(ok,ok) and not decision(dict(ok,stock_range=10),ok)
                and not decision(ok,dict(ok,wins=5)) and ok["lower_median_bound"]==10, "decision")
        p = len(prompt(case))
        ids = ([PAGE]+[55]*39)*len(FILES[case][3])
        n = len(ids)
        masks = list(candidates(case,ids))
        require(len(masks)==n and p==(827 if case=="boundary" else 279)
                and all(len(m)==(p+i)//32+1 and any(m) for i,m in enumerate(masks)), "positions")
        if case=="boundary":
            require(layout(case)["bmax"][0][8]==1 and layout(case)["bmin"][0][8]==0 and
                    [k for k,v in enumerate(masks[40]) if v]==list(range(8,18)) and
                    [k for k,v in enumerate(masks[80]) if v]==list(range(17,26)), "crossing")
        prof = slots(case,"D")[0]
        updates = refresh(p,n)
        trace = dict(slot=prof,case=case,arm="D",choices=[[1000*(i+1),v,i] for i,v in enumerate(ids+[1])],
                     restored=True,reset=True,native_prefill=True,score_path="reuse",gate=None,
                     layers=[dict(layer=i,calls=n,builds=len(updates),hits=n-len(updates),
                                  positions=updates,block_vectors=n) for i in range(DEPTH)],
                     marks={str(i):[[1000*(i+1)+k,tag] for k,tag in enumerate(labels(),1)]
                            for i in sample(case,ids)})
        check_trace(trace,prof,ids)
        require(profile(trace,[trace]*6)["shift_ns"]==0, "profile transfer")
        require(all(i+p not in updates for i in sample(case,ids)), "hit samples")
        for key,value in (("reset",False),("restored",False),("native_prefill",False),("marks",{}),
                          ("score_path","native"),("choices",trace["choices"][1:])):
            reject(check_trace,dict(trace,**{key:value}),prof,ids)
        bad = deepcopy(trace)
        bad["layers"][3]["positions"] = []
        reject(check_trace,bad,prof,ids)
        mutated = deepcopy(trace)
        next(iter(mutated["marks"].values()))[0][1] = "other"
        reject(check_trace,mutated,prof,ids)
        h = slots(case,"H")[0]
        gate = dict(stages=list(STAGES),per_layer=[n]*DEPTH,visits=n*DEPTH,prefix_extensions=(n-1)*DEPTH,
                    compared=True,digests=["ab"*32]*DEPTH)
        checked = dict(trace,slot=h,arm="H",marks={},gate=gate)
        check_trace(checked,h,ids)
        reject(check_trace,dict(checked,gate=dict(gate,compared=False)),h,ids)
        reject(Parity(case).begin,h)
    reject(page_lease.deadline,0,361*10**9,0)
    # The old 11th slot is over 360 seconds old when the final request finishes.
    seconds = 10**9
    def stamp(path):
        i = int(path.stem.split("-")[-1])
        return dict(slot=i, mono=i*12*seconds)
    complete = page_lease.completion_deadline
    complete(0, 600*seconds, len(SCHEDULE), stamp)
    reject(complete, 0, (48*12+361)*seconds, len(SCHEDULE), stamp)
    reject(complete, 0, 600*seconds, len(SCHEDULE), lambda _: dict(slot=10, mono=599*seconds))
    reject(complete, 0, 2401*seconds, len(SCHEDULE), lambda _: dict(slot=48, mono=2399*seconds))
    print("PASS. Final request deadline, inputs, 49 slots, masks, anchors, paired gates, clocks and negative fixtures.")


def cpu(found):
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","hide devices")
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(71)
    bench.torch = torch
    ds = ModuleType("synthetic_cpu")
    scope = vars(ds)
    scope.update(__builtins__=vars(__import__("builtins")),torch=torch,math=math,F=torch.nn.functional,_ACT_CLAMP=1e4,_SCORE_NEG=-1e9,
                 _MASK_NEG=-1e9,_ENTMAX_NEG=-1e4)
    for key in ("_make_ix_like","_entmax_threshold_and_support","_block_scores_infer",
                "_infer_route_select","_decode_attend"):
        fn = FunctionType(found[key],scope)
        scope[key] = torch.no_grad()(fn) if key in ("_block_scores_infer","_infer_route_select",
                                                  "_decode_attend") else fn
    ent = FunctionType(found["_Entmax15.forward"],scope)
    scope["_entmax15"] = lambda x,dim:ent(SimpleNamespace(save_for_backward=lambda x:None),x,dim)
    print(cutoff(ds,"cpu"))
    exec("""def _dash_decode_forward(router,q,k,pos,n,allow,v):
        score = _block_scores_infer(router,q,k,pos,n)
        selected = _infer_route_select(score,allow,router._infer_params)
        return _decode_attend(q[:,:,None,:16],v,v,*selected,pos,32,128,.25)
""",scope)
    native = (ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend)
    codes = dict(zip(("gen","score","select","attend"),[inspect.unwrap(f).__code__ for f in native]))
    # The fake invocation has no generator line events. Real choice clocks have separate fixtures.
    params = dict(topm=16,K=12,floor=.0001,idx_scale=128/math.sqrt(128),sigma=1.)
    routers = [SimpleNamespace(stage0="head_cls",block_size=32,index_dim=128,local_blocks=4,
                    head_cls=torch.randn(128),q_chunk=128,_infer_params=params) for _ in range(DEPTH)]
    layers = [SimpleNamespace(dash_router=r) for r in routers]
    watch = observer.InferenceMonitor({})
    watch.layers = layers
    case = "boundary"
    ids = ([PAGE]+[99]*19)*3
    P,N = len(prompt(case)), len(ids)
    masks = list(candidates(case,ids))
    keys = torch.randn(DEPTH,P+N,128)
    values = torch.randn(1,1,P+N,16)
    queries = torch.randn(N,DEPTH,128)
    gate = Parity(case)
    for slot in slots(case,"GH"):
        clock = Clock(slot,codes,gate,ids)
        with install(ds,watch,slot in TREATED,native,P,N) as request:
            with watch,clock:
                for step in range(N):
                    p = step+P
                    width = p//32+1
                    pos = torch.tensor([[p]])
                    mask = torch.tensor(masks[step]).view(1,1,-1)
                    for i,router in enumerate(routers):
                        ds._dash_decode_forward(router,queries[step:step+1,i:i+1],keys[i:i+1,:p+1],
                                                pos,width,mask,values[:,:,:p+1])
        gate.finish(ids)
        require(ds._dash_decode_forward is native[0] and not watch.targets, "restored")
        if request:
            require(len(request.records())==DEPTH and not request.engines,"cleared")
    require(gate.passed and not gate.reference and sys.monitoring.get_tool(TOOL) is None,"gate")
    try:
        with install(ds,watch,True,native,P,N) as retry:
            require(retry.calls==0 and all(e.table is None for e in retry.engines), "cold start")
            raise ValueError("injected")
    except ValueError:
        require(ds._dash_decode_forward is native[0] and not watch.targets and not retry.engines,
                "unwind")
    require(not torch.cuda.is_initialized(),"device initialized")
    print("Pinned function bodies on synthetic CPU inputs, 720 matched visits and live allowance comparisons, reset and restoration passed")


if __name__=="__main__":
    found = bodies()
    synthetic()
    if sys.argv[1:]==["--torch-cpu"]:
        cpu(found)
    else:
        require(len(sys.argv)==1 and "torch" not in sys.modules,"unexpected arguments or torch")
