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
from series import (P, N, DEPTH, GATES, REFRESH, SCHEDULE, method, work, PAIRS,
                    STAGES, check_trace, check_cutoff)
from updates import prepare_rows, exercise
from incremental import Append
from report import REFERENCE, contrast, decision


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
    for module in ("modeling_deepseekv2","modeling_unlimitedocr","dash_attention"):
        path = ROOT / f"research/astra/sources/hf-{module}.py.txt"
        visit(compile(path.read_bytes(),str(path),"exec"))
    gen = found["UnlimitedOCRForCausalLM._uocr_generate"]
    require([i for _,i in dis.findlinestarts(gen)].count(1177)==1,"choice anchor")
    decode = found["_dash_decode_forward"]
    require(not decode.co_freevars and "_block_scores_infer" in decode.co_names
            and "_dash_decode_forward" in found["_patched_forward"].co_names,"decode binding")
    require({"idx_k","idx_q","q_pos","k_bar","chunk_valid"}<=set(found["_block_scores_infer"].co_varnames),
            "score locals")
    require(TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0072"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0072","paths")
    return found


def synthetic():
    ids = read(REFERENCE/"output-1.json")["token_ids"]
    require(N==len(ids) and len(REFRESH)==13 and REFRESH[1:]==list(range(288,641,32)),
            "block crossings")
    require(sorted(k for pair in PAIRS for k in pair)==list(range(4,12))
            and [i<j for i,j in PAIRS]==[True,False,False,True]
            and all(SCHEDULE[i]=="A" and SCHEDULE[j]=="B" and abs(i-j)==1 for i,j in PAIRS),
            "pair order")
    trace = dict(slot=5,arm="B",choices=[[i+1,v,i] for i,v in enumerate(ids+[1])],
                 restored=True,reset=True,native_prefill=True,score_path="append",gate=None,
                 layers=[dict(layer=i,calls=N,builds=13,hits=350,positions=REFRESH,block_vectors=N,**work("append"))
                         for i in range(DEPTH)])
    check_trace(trace,5,ids)
    for key,value in (("reset",False),("restored",False),("native_prefill",False),("gate",{}),
                      ("score_path","native"),("choices",trace["choices"][1:])):
        reject(check_trace,dict(trace,**{key:value}),5,ids)
    for key,value in (("layer",0),("positions",[P]*13),("builds",12),("hits",349),("block_vectors",13)):
        invalid = deepcopy(trace)
        invalid["layers"][1][key] = value
        reject(check_trace,invalid,5,ids)
    gate = dict(stages=list(STAGES),per_layer=[N]*DEPTH,visits=N*DEPTH,prefix_extensions=(N-1)*DEPTH,
                compared=True,digests=["ab"*32]*DEPTH)
    good = dict(trace,slot=3,arm="append_gate",gate=gate)
    check_trace(good,3,ids)
    reject(check_trace,dict(good,gate=dict(gate,compared=False)),3,ids)
    reject(check_trace,dict(good,gate=dict(gate,visits=4355)),3,ids)
    reject(Parity().begin,2)
    reject(check_cutoff,dict(positions=[]))
    reject(page_lease.deadline,0,601*10**9,None)
    reject(page_lease.deadline,0,2401*10**9,2400*10**9)
    reject(page_lease.deadline,0,361*10**9,0)
    pages = [dict(t=t) for t in (1,2,3,4,100,87,92,104,89,102,104,94)]
    ok = contrast(pages,"t")
    require(ok["paired_reductions"]==[13,12,13,10] and ok["median_reduction"]==12.5
            and decision(ok,ok) and not decision(dict(ok,full_range=12.5),ok)
            and not decision(ok,dict(ok,wins=3)), "decision boundaries")
    reject(page_lease.deadline,0,800*10**9,600*10**9,150*10**9)
    require(sum(work("full")["reduced"])==195 and sum(work("append")["reduced"])==20,
            "column counts")
    for key,values in (("reduced",[8]+[1]*11),("allocations",[16]),("copied",[16])):
        invalid = deepcopy(trace)
        invalid["layers"][0][key] = values
        reject(check_trace,invalid,5,ids)
    print("Page pairing, guards, cutoff, lifecycle, gate, missing step and decision tests passed")


def growth(ds,router):
    # Extra CPU-only growth and no-growth boundaries, no dependence on final length.
    torch = bench.torch
    keys = torch.randn(1,2081,128)
    engine = Append(ds)
    for b in range(1,66):
        n = b+1
        p = 32*b
        r = SimpleNamespace(router=router,ik=keys[:,:p+1],width=n)
        result,_ = engine.build(r,1/math.sqrt(128))
        expected,_ = bench.Engine(ds,"fresh").build(r,1/math.sqrt(128))
        bench.same(result[:,:-1],expected[:,:-1],"incremental growth")
        require(not result[:,-1].any().item(),"active column")
        reject(engine.build,r,1/math.sqrt(128))
    require(engine.allocations==[2,4,8,16,32,64,128] and sum(engine.copied)<2*65
            and sum(engine.reduced)==65,"linear movement")
    print("65 completed blocks, repeated capacity changes and duplicate update rejection passed")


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
    keys = torch.randn(DEPTH,P+N,128)
    values = torch.randn(1,1,P+N,16)
    queries = torch.randn(N,DEPTH,128)
    gate = Parity()
    for slot in (1,2,3):
        clock = Clock(slot,codes,gate)
        with install(ds,watch,method(slot),native) as request:
            with watch,clock:
                for step in range(N):
                    p = step+P
                    width = p//32+1
                    pos = torch.tensor([[p]])
                    mask = torch.arange(width).view(1,1,-1)%3==step%3
                    for i,router in enumerate(routers):
                        ds._dash_decode_forward(router,queries[step:step+1,i:i+1],keys[i:i+1,:p+1],
                                                pos,width,mask,values[:,:,:p+1])
        gate.finish()
        require(ds._dash_decode_forward is native[0] and not watch.targets, "restored")
        if request:
            require(len(request.records())==DEPTH and not request.engines,"cleared")
    require(gate.passed and not gate.reference and sys.monitoring.get_tool(TOOL) is None,"gate")
    rows = prepare_rows(gate.samples,routers,"cpu")
    for mode in ("full","append"):
        result = exercise(ds,rows,mode,True,lambda:None)
        require(result["calls"]==156 and result["per_layer"]==work(mode),"update-only replay")
    growth(ds,routers[0])
    try:
        with install(ds,watch,"append",native) as retry:
            require(retry.calls==0 and all(e.table is None for e in retry.engines), "cold start")
            raise ValueError("injected")
    except ValueError:
        require(ds._dash_decode_forward is native[0] and not watch.targets and not retry.engines,
                "unwind")
    require(not torch.cuda.is_initialized(),"device initialized")
    print("Pinned function bodies on synthetic CPU inputs, 2 x 4356 matched visits, reset and restoration passed")


if __name__=="__main__":
    found = bodies()
    synthetic()
    if sys.argv[1:]==["--torch-cpu"]:
        cpu(found)
    else:
        require(len(sys.argv)==1 and "torch" not in sys.modules,"unexpected arguments or torch")
        subprocess.run([sys.executable,"-I","-B",HERE.parent/"WP-0071/check.py"],check=True)
