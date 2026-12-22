"""Offline CPython 3.12 tests. The chair can also run seeded CPU parity on hidden devices."""
from pathlib import Path
from types import CodeType, FunctionType, ModuleType, SimpleNamespace
from copy import deepcopy
import dis
import inspect
import math
import os
from collections import Counter
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker
import page_lease
import bench
from audit import ROOT, require, read
from local_ocr import observer
from clocks import Clock, Parity, TOOL
from reuse import Request, install, cutoff
from series import (DEPTH, SCHEDULE, TREATED, STAGES, check_trace, slots, labels, SITES, STEPS, BLOCKS, sample, refresh)
from inputs import prompt, layout, candidates, FILES, CASES, PAGE, PLAN, sha, expected_rgb
from report import measure, rank, summarize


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
    require(TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0076"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0076","paths")
    for k,q in dict(dec="_dash_decode_forward",indexer="_dash_indexer_rope",qk="_router_qk",
                    select="_infer_route_select",attend="_decode_attend").items():
        require(set(SITES[k])<={v for _,v in dis.findlinestarts(found[q])}, "profile code "+q)
    return found


def shadow_clock():
    # Exercise the actual sys.monitoring lifecycle with small functions at the pinned lines.
    scope = {}
    def at(line, source):
        exec(compile("\n"*(line-1)+source, "clock_fixture", "exec"), scope)
    at(131, "def indexer():\n    x = 1")
    at(366, "def qk():\n    x = 1\n    x += 1\n\n\n\n    return x")
    at(353, "def select():\n    x = 1\n    return x")
    at(461, "def attend():\n    x = 1")
    at(513, """def dec():
    indexer()
    qk()
    x = 1
    x += 1



    select()
    attend()
""")
    at(1175, """def gen(ids):
    for step, nxt in enumerate(ids+[1]):
        if nxt == 1:
            break
        for _ in range(12):
            dec()
""")
    codes = {k:scope[k].__code__ for k in ["gen", *SITES]}
    ids = read(HERE.parent/"WP-0074/evidence/output-5.json")["token_ids"]
    require(len(ids)==210 and sample("boundary",ids)==STEPS, "pinned hits")
    updates = refresh(827,len(ids))
    for slot in (3,4,5,6,7,8):
        case,arm = SCHEDULE[slot]
        with Clock(slot,codes,None,ids) as timer:
            scope["gen"](ids)
        require(sys.monitoring.get_tool(TOOL) is None, "tool exit")
        trace = dict(slot=slot,case=case,arm=arm,choices=timer.edges,callbacks=timer.stats,
                     restored=True,reset=True,native_prefill=True,score_path="reuse",gate=None,
                     layers=[dict(layer=i,calls=210,builds=len(updates),hits=210-len(updates),
                                  positions=updates,block_vectors=210) for i in range(DEPTH)],
                     marks=timer.marks)
        check_trace(trace,slot,ids)
        row = measure(trace)
        require(row["tagged"]==dict(A=0,B=768,C=1536)[arm], "coverage")
        for key,value in (("restored",False),("reset",False),("native_prefill",False),
                          ("choices",timer.edges[:-1]),("score_path","native")):
            reject(check_trace,dict(trace,**{key:value}),slot,ids)
        reject(check_trace,dict(trace,callbacks=dict(timer.stats,outside=1)),slot,ids)
        if arm in "BC":
            reject(check_trace,dict(trace,marks={}),slot,ids)
            reject(check_trace,dict(trace,callbacks=dict(timer.stats,switches=[])),slot,ids)
            bad = deepcopy(trace)
            bad["marks"]["71"][0][1] = "wrong"
            reject(check_trace,bad,slot,ids)
            bad = deepcopy(trace)
            bad["marks"]["209"][1][0] = timer.edges[210][0]
            reject(check_trace,bad,slot,ids)
    try:
        with Clock(5,codes,None,ids) as clock:
            clock.change(1,True)
            raise ValueError("timing exception")
    except ValueError:
        require(sys.monitoring.get_tool(TOOL) is None and
                all(sys.monitoring.get_local_events(TOOL,c)==0 for c in codes.values()), "unwind")


def synthetic():
    require(len(SCHEDULE)==21 and len(TREATED)==19 and slots("boundary","GH")==[1,2], "schedule")
    require(all(Counter(col)==dict(A=2,B=2,C=2) for col in zip(*BLOCKS)), "position balance")
    require(Counter(o[i:i+2] for o in BLOCKS for i in (0,1)) ==
            dict.fromkeys("AB BA AC CA BC CB".split(),2), "transition balance")
    rasters = read(PLAN/"rasters.json")
    for case,(src,digest,_,numbers) in FILES.items():
        require(sha((ROOT/src).read_bytes())==digest
                and [r["rgb_sha256"] for r in rasters[case]]==expected_rgb(case)
                and [r["page"] for r in rasters[case]]==numbers, "inputs")
    ids = read(HERE.parent/"WP-0074/evidence/output-5.json")["token_ids"]
    masks = list(candidates("boundary",ids))
    require([k for k,v in enumerate(masks[71]) if v]==list(range(8,18)) and
            [k for k,v in enumerate(masks[209]) if v]==list(range(17,26)), "page changes")
    require(all((i+827)%32 for i in STEPS), "hits")
    reject(Parity("boundary").begin,2)
    shadow_clock()
    def example(b,c):
        blocks = [dict(A=dict(T=800),B=dict(T=801,gap=x),
                       C=dict(T=802 if i<5 else 880,gap=y))
                  for i,(x,y) in enumerate(zip(b,c,strict=True))]
        return summarize(blocks)
    b, c = [5,6]*3, [6,7]*3
    d = example(b,c)
    require(d["direction"]=="selection" and d["hurdle"]==1 and d["sensitivity_D"]==80
            and d["original_screen"]=="unresolved" and d["sensitivity_blocks"]==[6], "drift example")
    require(example([-x for x in b],[-x for x in c])["direction"]=="preparation"
            and example(b,[x+5 for x in b])["direction"]=="unresolved"
            and example([1]*5+[4],[1]*5+[4])["direction"]=="unresolved"
            and rank([-1,3],0)=="unresolved", "sign, tie and range")
    reject(summarize,[{}]*5)
    reject(page_lease.deadline,0,361*10**9,0)
    seconds = 10**9
    def stamp(path):
        i = int(path.stem.split("-")[-1])
        return dict(slot=i, mono=i*12*seconds)
    complete = page_lease.completion_deadline
    complete(0, 500*seconds, len(SCHEDULE), stamp)
    reject(complete, 0, (20*12+361)*seconds, len(SCHEDULE), stamp)
    reject(complete, 0, 500*seconds, len(SCHEDULE), lambda _: dict(slot=10, mono=499*seconds))
    reject(complete, 0, 2401*seconds, len(SCHEDULE), lambda _: dict(slot=20, mono=2399*seconds))
    print("PASS. 21 slots, balanced blocks, real monitoring lifecycle, 16 hits, marker counts, "
          "masks, arithmetic, negative controls and deadlines.")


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
