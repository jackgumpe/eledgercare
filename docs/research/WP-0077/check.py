"""Offline CPython 3.12 tests. The chair can also run seeded CPU parity on hidden devices."""
from pathlib import Path
from types import CodeType, FunctionType, ModuleType, SimpleNamespace
from copy import deepcopy
import dis
import inspect
import math
import os
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker
import page_lease
import bench
from audit import ROOT, require, read
from local_ocr import observer
from comparison import Clock, Parity, TOOL
from reuse import cutoff
from isolate import variant, fixtures, install, threshold_code
from series import (DEPTH, SCHEDULE, TREATED, STAGES, check_trace, slots, LOCAL,
                    REQUEST, decide, check_fixtures, verify_local, refresh)
from inputs import prompt, layout, candidates, FILES, CASES, PAGE, PLAN, sha, expected_rgb
import report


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
    require(TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0077"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0077","paths")
    require([i for _,i in dis.findlinestarts(found["_infer_route_select"])].count(354)==1,
            "index capture")
    require(threshold_code(False).co_code==found["_entmax_threshold_and_support"].co_code
            and "sort" not in threshold_code(True).co_names, "threshold substitution")
    return found


def rules():
    def test(blocks, direction):
        order = LOCAL if len(blocks)==6 else REQUEST
        durations = []
        for i,arm in enumerate(order):
            d = blocks[i//2][arm=="BA"]
            a,b = 1000,1000-d
            durations.extend([a,b] if arm=="AB" else [b,a])
        value = decide(order,durations)
        require((value["advance"],value["slowdown"])==(direction==1,direction==-1), "timing rule")
        return value
    for q in ((19,20,21)*2,(9,10,10,11)):
        x = test([(t-2,t+2) for t in q],1)
        require(x["m"]==q[1] and x["O"]==2 and x["V"]==(1 if len(q)==6 else .5), "example")
        test([(-t+2,-t-2) for t in q],-1)
    test([(1,5)]*6,0)
    test([(10,10)]*3+[(30,30)]*3,0)
    test([(10,10)]*3+[(-10,10)],0)
    test([(10,10)]*4+[(0,10)]*2,0)
    test([(10,10)]*2+[(0,10),(10,0)],0)
    test([(10,10)]*4+[(0,10),(10,0)],1)
    test([(10,10)]*3+[(0,10)],1)
    reject(decide,LOCAL,[1,1]*11)
    reject(decide,REQUEST,[1,0]*8)
    header = dict(start=100,end=30000,rows=2520,inputs="cc"*32,priors="dd"*32)
    records = []
    for j,arm in enumerate("AB"+"".join(LOCAL)):
        begin = 100+j*1000
        duration = 200 if arm=="A" else 195
        records.append(dict(sequence=j,arm=arm,skip=arm=="B",begin=begin,end=begin+duration,
                            ns=duration,priors=header["priors"],peak=512))
    require(verify_local(header,records)["advance"], "replay")
    for key,value in (("ns",1),("arm","B"),("skip",True),("priors","ee"*32),("peak",0)):
        reject(verify_local,header,[dict(records[0],**{key:value})]+records[1:])
    reject(verify_local,dict(header,rows=2519),records)
    reject(verify_local,dict(header,end=361*10**9),records)


def synthetic():
    require(len(SCHEDULE)==19 and len(TREATED)==18
            and "".join(arm for _,arm in SCHEDULE)=="WGH"+"ABBABAAB"*2, "schedule")
    rasters = read(PLAN/"rasters.json")
    for case,(src,digest,_,numbers) in FILES.items():
        require(sha((ROOT/src).read_bytes())==digest
                and [r["rgb_sha256"] for r in rasters[case]]==expected_rgb(case)
                and [r["page"] for r in rasters[case]]==numbers, "inputs")
    case = "boundary"
    ids = read(HERE.parent/"WP-0074/evidence/output-5.json")["token_ids"]
    p,n = len(prompt(case)),len(ids)
    masks = list(candidates(case,ids))
    require(len(masks)==n==210 and p==827 and len(refresh(p,n))==8
            and all(len(m)==(p+i)//32+1 and any(m) for i,m in enumerate(masks)), "positions")
    require(layout(case)["bmax"][0][8]==1 and layout(case)["bmin"][0][8]==0 and
            [k for k,v in enumerate(masks[71]) if v]==list(range(8,18)) and
            [k for k,v in enumerate(masks[209]) if v]==list(range(17,26)), "crossing")
    updates = refresh(p,n)
    trace = dict(slot=3,case=case,arm="A",skip=False,choices=[[1000*(i+1),v,i] for i,v in enumerate(ids+[1])],
                 restored=True,reset=True,native_prefill=True,score_path="reuse",gate=None,
                 layers=[dict(layer=i,calls=n,builds=len(updates),hits=n-len(updates),
                              positions=updates,block_vectors=n) for i in range(DEPTH)])
    check_trace(trace,3,ids)
    for key,value in (("skip",True),("reset",False),("restored",False),("native_prefill",False),
                      ("score_path","native"),("choices",trace["choices"][1:])):
        reject(check_trace,dict(trace,**{key:value}),3,ids)
    bad = deepcopy(trace)
    bad["layers"][3]["positions"] = []
    reject(check_trace,bad,3,ids)
    gate = dict(stages=list(STAGES),per_layer=[n]*DEPTH,visits=n*DEPTH,prefix_extensions=(n-1)*DEPTH,
                compared=True,digests=["ab"*32]*DEPTH,zero_permutations=0,
                capture=dict(inputs="bc"*32,priors="de"*32))
    checked = dict(trace,slot=2,arm="H",skip=True,gate=gate)
    check_trace(checked,2,ids)
    reject(check_trace,dict(checked,gate=dict(gate,compared=False)),2,ids)
    reject(check_trace,dict(checked,gate=dict(gate,zero_permutations=1)),2,ids)
    reject(Parity(case).begin,2)
    rules()
    seconds = 10**9
    reject(page_lease.deadline,0,361*seconds,0)
    def stamp(path):
        if path.name=="replay-start.json":
            return dict(mono=35*seconds)
        i = int(path.stem.split("-")[-1])
        return dict(slot=i, mono=i*12*seconds)
    complete = page_lease.completion_deadline
    complete(0, 360*seconds, len(SCHEDULE), stamp)
    complete(0, 395*seconds, 3, stamp)
    reject(complete, 0, 396*seconds, 3, stamp)
    reject(complete, 0, (18*12+361)*seconds, len(SCHEDULE), stamp)
    reject(complete, 0, 600*seconds, len(SCHEDULE), lambda _: dict(slot=10, mono=599*seconds))
    reject(complete, 0, 2401*seconds, len(SCHEDULE), lambda _: dict(slot=18, mono=2399*seconds))
    print("PASS. Selection, private sort paths, inputs, masks, replay, both timing rules and deadlines.")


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
    backward = FunctionType(found["_Entmax15.backward"],scope)
    scope["_Entmax15"] = type("NativeEntmax",(torch.autograd.Function,),
                              dict(forward=staticmethod(ent),backward=staticmethod(backward)))
    scope["_entmax15"] = FunctionType(found["entmax15"],scope,argdefs=(-1,))
    paths = {arm:variant(ds,arm=="B") for arm in "AB"}
    with torch.no_grad():
        tests = fixtures(ds,paths,"cpu")
        check_fixtures(tests)
        print(tests)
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
        path = paths['A' if slot==1 else 'B']
        clock = Clock(slot,codes,gate,path)
        with install(ds,watch,path,native,P,N) as request:
            with watch,clock:
                for step in range(N):
                    p = step+P
                    width = p//32+1
                    pos = torch.tensor([[p]])
                    mask = torch.tensor(masks[step]).view(1,1,-1)
                    for i,router in enumerate(routers):
                        ds._dash_decode_forward(router,queries[step:step+1,i:i+1],keys[i:i+1,:p+1],
                                                pos,width,mask,values[:,:,:p+1])
        receipt = gate.finish(ids)
        for name,captured in (("inputs",gate.rows),("priors",gate.expected)):
            data = torch.stack(captured).contiguous().view(torch.uint8).numpy().tobytes()
            require(sha(data)==receipt["capture"][name],"capture")
        require(ds._dash_decode_forward is native[0] and not watch.targets, "restored")
        if request:
            require(len(request.records())==DEPTH and not request.engines,"cleared")
    require(gate.passed and not gate.reference and sys.monitoring.get_tool(TOOL) is None,"gate")
    try:
        with install(ds,watch,paths["B"],native,P,N) as retry:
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
