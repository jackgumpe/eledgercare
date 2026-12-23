"""Offline CPython 3.12 tests. The chair can also run seeded CPU parity on hidden devices."""
from pathlib import Path
from types import CodeType, FunctionType, ModuleType, SimpleNamespace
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
from series import (DEPTH, SCHEDULE, TREATED, check_trace, slots, REQUEST, decide,
                    check_fixtures, STOCK, FILES, CASES, PLAN, contrast)
from inputs import prompt, candidates, sha, expected_rgb
from itertools import permutations
from dispatch import candidates as candidates_moe, six, selected, schedule
from probe import Comparison, TOOL as PROBE_TOOL
# Historical input helpers put their own directory first.
sys.path.insert(0,str(HERE))
import report
require(Path(report.__file__).parent == HERE, "report binding")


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
    require(TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0082"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0082","paths")
    require([i for _,i in dis.findlinestarts(found["_infer_route_select"])].count(354)==1,
            "index capture")
    require(threshold_code(False).co_code==found["_entmax_threshold_and_support"].co_code
            and "sort" not in threshold_code(True).co_names, "threshold substitution")
    for name,packet in (("dispatch",80),("probe",80),("inputs",77),("comparison",77),
                        ("isolate",77),("page_worker",82),("series",82),("page_lease",82)):
        require(Path(sys.modules[name].__file__).resolve().parent == HERE.parent/f"WP-{packet:04}",
                "module binding "+name)
    return found


def rules():
    for x,y,direction in ((10,8,1),(-10,-8,-1),(6,2,0),(1,5,0),(0,0,0)):
        rows = []
        for i, k in enumerate(REQUEST):
            d = x if k=="AB" else y
            for arm in k:
                save = d if arm=="B" else 0
                rows.append(dict(mode=arm, elapsed_ns=500-save, first_choice_ns=100,
                                 post_first_ns=300-save, tail_ns=100))
        result = contrast(rows)
        require((result["advance"], result["slowdown"],result["supported"]) ==
                (direction==1,direction==-1,direction==1), "timing sign and boundary")
    reject(contrast,rows[:-1])
    reject(contrast, [dict(rows[0],mode="A")]+rows[1:])
    reject(contrast, [dict(rows[0],tail_ns=50)]+rows[1:])
    for i,row in enumerate(rows):
        if row["mode"]=="B":
            saving = (-10,-10,12,12)[i//4]
            row.update(elapsed_ns=400,post_first_ns=300-saving,tail_ns=10,
                       first_choice_ns=90+saving)
    x = contrast(rows)
    require(x["supported"] and x["post_first_ns"]["block_median"]==1 and
            x["post_first_ns"]["wins"]==4, "attribution boundary")
    for row in rows:
        if row["mode"]=="B":
            row.update(post_first_ns=300,first_choice_ns=90)
    require(contrast(rows)["advance"] and not contrast(rows)["supported"], "decode rule")
    # Distinct measurements detect reversal of an arm, pair, block or phase.
    samples = []
    for j, order in enumerate(REQUEST, start=1):
        for mode in order:
            delta = j if mode=="B" else 0
            samples.append(dict(mode=mode, elapsed_ns=500+10*j-delta, first_choice_ns=100,
                                post_first_ns=300+10*j-delta, tail_ns=100))
    x = contrast(samples)
    for j,p in enumerate(x["pairs"],start=1):
        require((p["A"],p["B"],p["d"],p["order"],p["phases"]["post_first_ns"]) ==
                (500+10*j,500+9*j,j,REQUEST[j-1],j), "pair chronology")
    require([b["q"] for b in x["blocks"]] == [1.5,3.5,5.5,7.5]
            and [b["r"] for b in x["blocks"]] == [.5,-.5,.5,-.5], "block ordering")
    reject(decide,("AB","BA","BA","AB")*2,[1,1]*8)
    reject(decide,REQUEST,[1,1]*7)
    reject(decide,REQUEST,[1,0]*8)
    for bad in ((7,7,1,2,3,4),(-1,1,2,3,4,5),(1,2,3,4,5,64),(3,2)):
        reject(selected,bad)
    ids = (0,1,4,7,30,63)
    for p in permutations(ids):
        require(selected(p)==list(ids), "ID scan")
    # A withheld signature, missing transfer, fallback or changed timing schedule must fail.
    tokens=read(HERE.parent/"WP-0074/evidence/output-5.json")["token_ids"]
    trace=read(HERE.parent/"WP-0077/evidence/trace-2.json")
    trace.update(slot=2,dispatch=dict(arm="B",prefill=11,visits=2310,restored=True),
                 expert_gate=dict(visits=2310,experts=13860,shared=2310,host_reads=2310,
                                  bytes_per_read=48,scalar_reads=0,digests=["00"*32]*11,compared=True))
    check_trace(trace,2,tokens)
    for cut in (71,209):
        altered = tokens.copy()
        altered[cut] = 2
        choices = [e.copy() for e in trace["choices"]]
        choices[cut][1] = 2
        reject(check_trace,dict(trace,choices=choices),2,altered)
    for k,v in (("host_reads",2309),("scalar_reads",1),("bytes_per_read",512),("compared",False)):
        reject(check_trace,dict(trace,expert_gate=dict(trace["expert_gate"],**{k:v})),2,tokens)
    for k,v in (("arm","A"),("visits",2309),("restored",False)):
        reject(check_trace,dict(trace,dispatch=dict(trace["dispatch"],**{k:v})),2,tokens)
    timed = dict(trace,slot=6,arm="A",dispatch=dict(trace["dispatch"],arm="A"),
                 expert_gate=None,gate=None)
    check_trace(timed,6,tokens)
    reject(check_trace,timed,5,tokens)
    for k,v in (("skip",False),("gate",trace["gate"]),("reset",False),
                ("expert_gate",trace["expert_gate"]),("choices",trace["choices"][1:])):
        reject(check_trace,dict(timed,**{k:v}),6,tokens)


def window_checks():
    def fake(arm,default,mid):
        edges = [[1,0,0]]
        for j in range(210):
            gap = (mid[j-101] if 101<=j<165 else default)*10**6
            edges.append([edges[-1][0]+gap,0,j+1])
        return report.windows(dict(arm=arm,slot=6 if arm=="A" else 5,choices=edges))
    for sign in (1,-1):
        def event(default,mid):
            base = fake("A" if sign==1 else "B",45,[45]*64)
            test = fake("B" if sign==1 else "A",default,mid)
            return report.episode(base,test) if sign==1 else report.episode(test,base)
        exact=event(45,[108]*8+[107]*8+[45]*48)
        require(exact["adjusted_ns"]==sign*10**9 and exact["extra_slow"]==sign*16
                and exact["flagged"]==("B" if sign==1 else "A"), "interval equality")
        for default,mid in ((45,[108]*7+[107]*9+[45]*48), (65,[65]*64),
                            (45,[120]*15+[60]*49), (45,[2045]+[45]*63)):
            require(event(default,mid)["flagged"] is None, "interval counterexample")
    reject(report.windows,dict(choices=[[1]]*211))
    old = {j:read(HERE.parent/f"WP-0081/evidence/trace-{j}.json") for j in range(5,21)}
    orders = ("AB","BA","BA","AB")*2
    reject(report.locations,old,REQUEST)
    result = report.locations(old,orders)
    require([x for x in result["pairs"] if x["flagged"]] ==
            [dict(A=11,B=12,middle_ns=1789366138,adjusted_ns=1600865646,
                  extra_slow=30,flagged="B")], "prior diagnostic")


def synthetic():
    require(len(SCHEDULE)==21 and len(TREATED)==20 and len(prompt("boundary"))==827
            and "".join(arm for _,arm in SCHEDULE)=="WGHab"+"BAABABBA"*2,"schedule")
    rasters = read(PLAN/"rasters.json")
    for case,(src,digest,_,numbers) in FILES.items():
        require(sha((ROOT/src).read_bytes())==digest
                and [r["rgb_sha256"] for r in rasters[case]]==expected_rgb(case)
                and [r["page"] for r in rasters[case]]==numbers, "inputs")
    # Check page-specific eligibility on every append, including both shared blocks.
    ids = read(HERE.parent/"WP-0074/evidence/output-5.json")["token_ids"]
    masks = list(candidates("boundary",ids))
    require(len(ids)==len(masks)==210, "three-page length")
    for j,mask in enumerate(masks):
        lo,hi = (0,8) if j<71 else (8,17) if j<209 else (17,25)
        require(len(mask)==(827+j)//32+1 and
                [k for k,bit in enumerate(mask) if bit]==list(range(lo,hi+1)), "page mask")
    require((HERE/"page_worker.py").read_bytes()==(HERE.parent/"WP-0081/page_worker.py").read_bytes(),
            "unchanged inference worker")
    disk = page_lease.check_disk
    floor, extra, cap = 14*2**30, 512*2**20, 64*2**20
    disk(floor+extra, cap, True)
    disk(floor, cap, False)
    reject(disk, floor+extra-1, 0, True)
    reject(disk, floor-1, 0, False)
    reject(disk, floor+extra, cap+1, True)
    rules()
    window_checks()
    seconds = 10**9
    reject(page_lease.deadline,0,361*seconds,0)
    reject(page_lease.deadline,0,601*seconds,None)
    complete = page_lease.completion_deadline
    stamp = lambda path:dict(slot=20,mono=260*seconds)
    complete(0,620*seconds,[20],stamp)
    reject(complete,0,621*seconds,[20],stamp)
    reject(complete,0,2401*seconds,[20],lambda _:dict(slot=20,mono=2399*seconds))
    print("PASS. Source bindings, 720 schedules, guards, 21 slots, deadlines, timing, reversed order and interval checks.")


def experts(torch,found):
    """Use native wrapper and inference code with deterministic CPU experts."""
    class Expert(torch.nn.Module):
        def __init__(self,i):
            super().__init__()
            self.factor=i+1

        def forward(self,x):
            return x * self.factor

    class Gate(torch.nn.Module):
        topk_method = "greedy"
        top_k = 6
        scoring_func = "softmax"
        weight = torch.zeros(64,1280)
        ids = (7,1,63,4,30,11)

        def forward(self,x):
            rows = x.numel()//1280
            return (torch.tensor(self.ids).repeat(rows,1),
                    torch.tensor([.0625,.125,.25,.125,.1875,.25]).repeat(rows,1),None)

    scope = dict(torch=torch)
    class Mixture(torch.nn.Module):
        ep_size,ep_rank,experts_per_rank=1,0,64
        config = SimpleNamespace(n_shared_experts=2)
        forward = FunctionType(found["DeepseekV2MoE.forward"],scope)
        moe_infer = torch.no_grad()(FunctionType(found["DeepseekV2MoE.moe_infer"],scope))

        def __init__(self):
            super().__init__()
            self.experts = torch.nn.ModuleList(Expert(i) for i in range(64))
            self.shared_experts = Expert(2)
            self.gate = Gate()

    layers = [SimpleNamespace(mlp=Expert(1))]+[SimpleNamespace(mlp=Mixture().eval()) for _ in range(11)]
    device = torch.device("cpu")
    modules = candidates_moe(layers,device)
    modules[0].ep_size=2
    reject(candidates_moe,layers,device)
    modules[0].ep_size=1
    one = torch.randn(1,1,1280,dtype=torch.bfloat16)
    two = torch.randn(1,2,1280,dtype=torch.bfloat16)
    native_prefill = [m(two) for m in modules]
    # Freeze a tied selection once, retaining its original slots.
    tied = tuple(torch.ones(64).topk(6,sorted=False).indices.tolist())
    orders = (Gate.ids,tied,tuple(reversed(Gate.ids)))
    pair = Comparison()

    def run(proof,arm):
        with proof.observe(modules,arm,len(orders)):
            with schedule(modules,arm,device,proof,prompt=2,steps=len(orders)) as receipt:
                for module,ref in zip(modules,native_prefill,strict=True):
                    module.gate.ids = Gate.ids
                    bench.same(ref,module(two),"native prefill")
                for ids in orders:
                    for module in modules:
                        module.gate.ids = ids
                        module(one)
        require(receipt["restored"] and receipt["visits"]==33, "fixture count")
    run(pair,"A")
    run(pair,"B")
    require(pair.passed and not pair.reference and pair.receipt["host_reads"]==33,"schedule gate")
    changed = Comparison()
    run(changed,"A")
    modules[0].experts[1].factor+=1
    reject(run,changed,"B")
    modules[0].experts[1].factor-=1
    require(sys.monitoring.get_tool(PROBE_TOOL) is None and
            all("moe_infer" not in vars(m) for m in modules), "failure cleanup")
    for order in permutations(Gate.ids):
        ids = torch.tensor([order])
        weights = torch.tensor([[.125,.25,.125,.0625,.25,.1875]])
        args = one.view(1,-1),ids,weights
        bench.same(modules[0].moe_infer(*args),six(modules[0],*args),"permutation")
    print("PASS. 720 CPU tensor orders, 33 paired dispatches, tied IDs, native prefill, injected error cleanup.")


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
    with torch.no_grad():
        experts(torch,found)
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
    for case in CASES:
        cpu_page(torch,case,paths,watch,ds,native,codes,routers)
    require(not torch.cuda.is_initialized(),"device initialized")
    print("PASS. 2,520 synthetic CPU visits at width 16 with page transitions, capture bytes, reset and restoration.")


def cpu_page(torch,case,paths,watch,ds,native,codes,routers):
    ids = read(HERE.parent/f"WP-0074/evidence/output-{STOCK[case]}.json")["token_ids"]
    P,N = len(prompt(case)), len(ids)
    masks = list(candidates(case,ids))
    keys = torch.randn(DEPTH,P+N,128)
    values = torch.randn(1,1,P+N,16)
    queries = torch.randn(N,DEPTH,128)
    gate = Parity(case)
    for slot in slots(case,"GH"):
        path = paths["B"]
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
        require(receipt["visits"] == 2520, "actual visits")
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


if __name__=="__main__":
    found = bodies()
    synthetic()
    if sys.argv[1:]==["--torch-cpu"]:
        cpu(found)
    else:
        require(len(sys.argv)==1 and "torch" not in sys.modules,"unexpected arguments or torch")
