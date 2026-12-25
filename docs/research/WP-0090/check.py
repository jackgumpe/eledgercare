"""Offline 3.12 checks, including the optional pinned CPU rendering check."""
from pathlib import Path
from types import CodeType
import dis
import os
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker
import page_lease
from audit import ROOT, require, read
from local_ocr import observer
import experiment as s
import regions,replay
from collections import Counter
import chronology as history
import fixture
from components import activate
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0090"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0090","paths")
    codes = dict(gen=gen,prepare=found["_uocr_build_inputs"])
    history.Clock(codes)
    starts = [i for _,i in dis.findlinestarts(codes["prepare"])]
    require(starts.count(540)==starts.count(580)==1,"build anchors")


    codes.update(dec=decode, indexer=found["_dash_indexer_rope"], qk=found["_router_qk"],
                 select=found["_infer_route_select"],attend=found["_decode_attend"],
                 route=found["DeepseekV2MoE.forward"],experts=found["DeepseekV2MoE.moe_infer"])
    regions.Regions(codes)
    reject(regions.Regions,dict(codes,route=gen))
    for name,labels in regions.SITES.items():
        starts=[n for _,n in dis.findlinestarts(codes[name])]
        require(all(starts.count(z)==1 for z in labels),"duplicate anchors "+name)


def traces():
    inputs=s.expected_inputs()
    require(read(s.PLAN/"rasters.json")==inputs,"inputs")
    ref=s.reference()
    prior=s.previous.BASE/"evidence"
    s.verify_output(read(prior/"output-0.json"),0,inputs,ref)
    for slot,(case,m) in enumerate(s.SCHEDULE[1:],1):
        n=s.N[case]
        ids=ref[case]["token_ids"]
        source=read(prior/("trace-18.json" if case==s.CASE else "trace-25.json"))
        s.verify_output(ref[case],slot,inputs,ref)
        reject(s.verify_output,dict(ref[case],token_ids=ids[:-1]),slot,inputs,ref)
        acquire=slot==1 or m=="G"
        start=source["choices"][0][0]+1
        end=source["choices"][-1][0]+1
        incoming={2:210,3:3088}.get(slot,0)
        record=dict(bank=1 if m=="D" else slot if m=="G" else None,
                    visits=n*12 if m!="E" else 0,incoming=incoming,restored=True,
                    counts=[n+incoming]*12 if m!="E" else [],remaining=12 if slot in (1,2) else 0,
                    capture=[[start+2*i,start+2*i+1] for i in range(12)] if acquire else [],
                    disposal=[end,end+1] if slot==3 or m=="G" else [],
                    rechecked=(n-int(slot==1))*12 if m=="D" else 0,
                    compared=n*12 if m=="D" else 0,digests=["a"*64]*12 if m=="D" else [])
        t=dict(source,slot=slot,mode=m,projection=record)
        s.check_trace(t,slot,ids)
        for changes in [dict(skip=False),dict(binding=["E","B"]),dict(layers=t["layers"][:-1]),
                        dict(reset=False),dict(choices=t["choices"][:-1]),
                        dict(projection=dict(record,visits=1)),dict(projection=dict(record,incoming=-1)),
                        dict(projection=dict(record,compared=3)),dict(projection=dict(record,bank=99)),
                        dict(projection=dict(record,capture=[[end,end+1]]*12)),
                        dict(projection=dict(record,disposal=[start,start+1]))]:
            reject(s.check_trace,dict(t,**changes),slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")
    a=(HERE/"replay.py").read_text().split("def signature(")[1].split("def checked_bytes(")[0]
    b=s.PRIOR_FILE.read_text().split("def signature(")[1].split("class Sample:")[0]
    require(a==b,"projection changed")


def component_checks(with_torch):
    from types import ModuleType, SimpleNamespace, FunctionType
    from functools import wraps
    import bench, isolate
    ds = ModuleType("test_decode")
    exec("""def decode():
    return _block_scores_infer, _infer_route_select
def scores(): pass
def select(): return _entmax15
def weight(): return _Entmax15
class _Entmax15:
    @staticmethod
    def forward(ctx): pass
    @staticmethod
    def backward(ctx): pass
""",vars(ds))
    ds._entmax15 = ds.weight
    ds._entmax_threshold_and_support = FunctionType(isolate.threshold_code(False),vars(ds))
    if with_torch:
        require(os.environ.get("CUDA_VISIBLE_DEVICES")=="", "CPU only")
        import torch
        bench.torch = torch
    else:
        def wrap(fn):
            @wraps(fn)
            def alt(*args):
                return fn(*args)
            return alt
        bench.torch = SimpleNamespace(no_grad=lambda:wrap,autograd=SimpleNamespace(Function=object))
    ds.torch = bench.torch
    original = ds.decode,ds.scores,ds.select,ds.weight
    ds._dash_decode_forward,ds._block_scores_infer,ds._infer_route_select,ds._decode_attend = original
    path = isolate.variant(ds,True)
    watch = SimpleNamespace(layers=[SimpleNamespace(dash_router=SimpleNamespace(head_cls=i))
                                    for i in range(12)],targets={})
    def cross():
        with activate(ds,watch,"R",path,original,827,2100,[]):
            raise AssertionError("wrong selector admitted")
    reject(cross)
    for arm in "WAREB":
        for error in (False,True):
            binding=[]
            try:
                with activate(ds,watch,arm,path if arm in "BE" else None,original,827,2100,binding) as req:
                    scorer,selector = ds._dash_decode_forward()
                    require((req is not None)==(arm in "BR")== (scorer is not ds.scores)
                            and (selector is path.select)==(arm in "BE"),"crossed treatment")
                    if error:
                        raise ArithmeticError()
            except ArithmeticError:
                require(error,"unexpected fault")
            require(binding==["A" if arm=="W" else arm]*(1 if error else 2)
                    and not watch.targets and (req is None or not req.engines)
                    and ds._dash_decode_forward is ds.decode, "arm restoration")
    print("Five arm bindings and exceptional exits passed, real torch decorator",with_torch)


def sampler():
    # Use synthetic paths, without touching the private directory.
    class Missing:
        parent = page_lease.RECORD
        suffix = ".pending"

        def lstat(self):
            raise FileNotFoundError

    p = Missing()
    require(page_lease.sampled_size(p)==0,"published while sampling")
    require(page_lease.sampled_size(fixture.DOC)==len(fixture.DOC.read_bytes()),"real file")
    for p.parent,p.suffix in ((page_lease.RECORD,".json"),(page_lease.RUN,".pending")):
        try:
            page_lease.sampled_size(p)
        except FileNotFoundError:
            continue
        raise AssertionError("ordinary loss ignored")


def timings():
    from contextlib import redirect_stdout
    from io import StringIO
    require(s.SLOTS==36 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    require(Counter(m for _,m in s.SCHEDULE)==Counter("WDDD"+"E"*24+"G"*8),"arm totals")
    for name in "RG":
        pairs=[p for p in s.PAIRS if p["test"]==name]
        require(tuple(p["order"] for p in pairs)==s.REQUEST and
                len(Counter((p["order"],p["first"]%4) for p in pairs))==4,"order rotation")
    for a,b in s.WINDOWS.values():
        require(b-a==512 and [i-a for i in range(a,b) if (i+s.PREFIX)%32==0]==list(range(7,512,32))
                and not set(range(a,b))&set(s.MARKERS[s.CASE]),"phase match")
    rows=[dict(slot=i,mode=m,case=c,setup_ns=int(m=="G"),disposal_ns=int(m=="G"),
               **{k:20 if m=="G" else 30 for k in ("elapsed_ns","decode_ns",*s.WINDOWS)})
          for i,(c,m) in enumerate(s.SCHEDULE)]
    reject(report.summarize,rows[:-1])
    for late,decision,claim in [(20,"unresolved",True),(15,"growth",True),(28,"erosion",True),
                                (30,"erosion",False),(31,"erosion",False)]:
        for x in rows:
            if x["mode"]=="G":
                x["late_ns"]=late
        t=report.summarize(rows)
        require(t["combined"] is claim and t["passed"] and t["late_passed"] is claim and
                t["change"]["decision"]==decision,"late inference")
        with redirect_stdout(StringIO()) as out:
            report.brief(t)
        require("36 valid slots" in out.getvalue() and "elapsed_ns faster" in out.getvalue()
                and "change "+decision in out.getvalue(),"brief reader")
    for p in s.PAIRS:
        if p["test"]=="R":
            rows[p["first"]+int(p["order"]=="AB")]["elapsed_ns"]=29
    require(not report.summarize(rows)["passed"],"placebo veto")
    page_lease.deadline(0,500*10**9,100*10**9)
    reject(page_lease.deadline,0,500*10**9,1)
    reject(page_lease.deadline,0,7201*10**9,7199*10**9)
    reject(page_lease.check_disk,11*s.GIB-1,0,True)
    reject(page_lease.check_disk,11*s.GIB,64*2**20+1,False)
    print("Matched windows, paired decisions, signed erosion, repeat veto and brief report passed")


def restoration(real):
    from types import SimpleNamespace
    from contextlib import contextmanager
    class Tensor:
        device="cuda:0"
        is_cuda=True
        def __init__(self,width=128,dtype=0,x=0):
            self.shape=(1,1,width)
            self.dtype=dtype
            self.x=x
        def is_contiguous(self):return True
        def contiguous(self):return self
        def stride(self):return (self.shape[-1],self.shape[-1],1)
        def view(self,t):return self
        def cpu(self):return self
        def numpy(self):return self
        def tobytes(self):return bytes([self.x])
        def clone(self):return Tensor(self.shape[2],self.dtype,self.x)
        def copy_(self,x):self.x=x.x
    class Graph:
        def capture_begin(self):pass
        def capture_end(self):pass
        def replay(self):pass
        def reset(self):pass
    class CUDA:
        CUDAGraph=Graph
        active=0
        def synchronize(self):pass
        def Stream(self):return 1
        def current_stream(self):return self.active
        @contextmanager
        def stream(self,side):
            self.active=side
            try:yield
            finally:self.active=0
    def original(router,h,pe):
        return Tensor(dtype=1),Tensor(dtype=1)
    def decode():pass
    env=decode.__globals__
    env["_router_qk"]=original
    ds=SimpleNamespace(_router_qk=original,_dash_decode_forward=decode)
    t=SimpleNamespace(cuda=CUDA(),is_grad_enabled=lambda:False,is_autocast_enabled=lambda _:False,
                      bfloat16=0,float32=1,uint8=2,equal=lambda a,b:a.x==b.x)
    study=replay.Study(t,ds)
    routers=[object() for _ in range(12)]
    h=Tensor(1280)
    pe=(Tensor(),Tensor())
    for slot in (1,2,3,4,7):
        case,mode=s.SCHEDULE[slot]
        with study.bind(slot,routers):
            if mode!="E":
                for _ in range(s.N[case]):
                    for router in routers:
                        env["_router_qk"](router,h,pe)
        require(study.empty()==(slot>=3) and env["_router_qk"] is original and
                len(study.projection["capture"])==(12 if slot in (1,7) else 0),"bank lifetime")
    def fault(kind):
        with study.bind(7,routers):
            env["_router_qk"](routers[0],h,pe)
            if kind:
                env["_router_qk"](routers[0],h,pe)
    for kind in (True,False):
        reject(fault,kind)
        require(study.empty() and env["_router_qk"] is original,"failed restoration")
    if real:
        require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
        import torch
        x=torch.zeros(1,1,128)
        replay.checked_bytes(torch,(x,x),(x,x))
        reject(replay.checked_bytes,torch,(x,x),(x,-x))
        reject(replay.checked_bytes,torch,(x,x),(x,x.double()))
        class MockGraph:
            def replay(self):
                for out,b in zip(g.outputs,g.buffers[:2]):
                    out.copy_(b)
        r=object()
        g=replay.Projection.__new__(replay.Projection)
        g.buffers=[x.clone() for _ in range(3)]
        g.outputs=[x.clone() for _ in range(2)]
        g.router,g.graph,g.spec,g.count=r,MockGraph(),replay.signature(g.buffers),0
        old=g.run(r,x,(x,x))
        y=x+1
        new=g.run(r,y,(y,y))
        replay.checked_bytes(torch,old,(x,x))
        replay.checked_bytes(torch,new,(y,y))
        reject(g.run,object(),x,(x,x))
        reject(g.run,r,x.double(),(x,x))
        print("CPU copy, publication lifetime, type and signed-zero checks passed")


def render():
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    for k in s.FILES:
        images,rs = s.render(k)
        require(rs==read(s.PLAN/"rasters.json")[k],"renderer")
        for image in images:
            image.close()
    print("Warm page and six control rasters matched")


if __name__=="__main__":
    bodies()
    traces()
    restoration("--torch-cpu" in sys.argv)
    component_checks("--torch-cpu" in sys.argv)
    sampler()
    timings()
    print("36 slots, first use, diagnostic transitions, restoration, signed contrasts and lease tests passed")
    if "--render" in sys.argv:
        render()
