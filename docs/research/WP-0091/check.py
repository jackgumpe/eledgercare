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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0091"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0091","paths")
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
    prior=s.PIN
    for slot,(case,m) in enumerate(s.SCHEDULE):
        if m=="W":
            s.verify_output(read(prior/"output-0.json"),slot,inputs,ref)
            continue
        n=s.N[case]
        ids=ref[case]["token_ids"]
        source=read(prior/("trace-2.json" if case==s.CASE else "trace-1.json"))
        s.verify_output(ref[case],slot,inputs,ref)
        reject(s.verify_output,dict(ref[case],token_ids=ids[:-1]),slot,inputs,ref)
        bank,incoming,finish=s.lifecycle(slot)
        acquire=bank==slot
        start=source["choices"][0][0]+1
        end=source["choices"][-1][0]+1
        record=dict(bank=bank,side=1 if bank else None,pools=list(range(1,13)) if bank else [],
                    visits=n*12 if bank else 0,incoming=incoming,restored=True,
                    counts=[n+incoming]*12 if bank else [],remaining=12 if bank and not finish else 0,
                    capture=[[start+2*i,start+2*i+1] for i in range(12)] if acquire else [],
                    disposal=[end,end+1] if finish else [],
                    rechecked=(n-int(acquire))*12 if m=="D" else 0,
                    compared=n*12 if m=="D" else 0,digests=s.diagnostic(case) if m=="D" else [])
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


def metrics():
    import allocator
    from types import SimpleNamespace
    labels=allocator.Labels(SimpleNamespace(cuda_stream=0))
    def segment(n,a,b,k):
        return dict(stream=k,device=0,total_size=n,active_size=b,allocated_size=a,segment_pool_id=(k,0))
    cells=labels.collect([segment(20,9,12,0),segment(20,0,0,0),segment(20,3,3,1)])
    row=dict(cells=cells,ns=1,reserved=60,active=15,allocated=12,retries=0,
             peak_reserved=60,peak_allocated=12,peak_active=15)
    allocator.check(row)
    require(allocator.components(row)==[9,3,8,20,3,0,17,0],"disjoint partition")
    for bad in [dict(reserved=59),dict(active=14),dict(cells=cells*2),dict(peak_reserved=0)]:
        reject(allocator.check,dict(row,**bad))
    require(s.SLOTS==138 and [len(v) for v in s.GROUPS.values()]==[46]*3,"schedule")
    pages=[]
    for k in s.POLICIES:
        amount=100
        for j,i in enumerate(s.GROUPS[k]):
            case,mode=s.SCHEDULE[i]
            bank,_,finish=s.lifecycle(i)
            side=(j-3)%32+1 if k=="F" and mode==k else 1 if bank else None
            diff=58 if mode==k and (j==3 or k=="F" and j<35) else 0
            pages.append(dict(owner=k,case=case,mode=mode,slot=i,side=side,bank=bank,pools=[],
                         before=amount,after=amount+diff,delta=diff,peak_reserved_bytes=3000,
                         alive=0,alive_graphs=0,retries=0,elapsed_ns=10))
            amount+=diff
    reject(report.summarize,pages[:-1])
    result=report.summarize(pages)
    require(result["pattern"]=="distinct stream only" and result["stats"]["F"]["sum_bytes"]==1856,
            "distinct stream model")
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()) as out:
        report.brief(result)
    require("138 valid slots" in out.getvalue(),"brief")
    stats=result["stats"]
    for name,pattern,d in [("mix","stream plus capture",24),("same","capture only",58)]:
        for k in "FS":
            stats[k]["repeat"]=[d]*len(stats[k]["repeat"])
        require(report.infer(stats,True)==pattern,name)
    stats["S"]["repeat"][2]=19
    require(report.infer(stats,True)=="nonuniform","irregular")
    require(report.infer(stats,False)=="controls changed","controls")
    pages[49]["side"]=88
    reject(report.summarize,pages)
    page_lease.deadline(0,500*10**9,100*10**9,0)
    reject(page_lease.deadline,0,500*10**9,1,0)
    reject(page_lease.deadline,0,4801*10**9,4799*10**9,4700*10**9)
    reject(page_lease.deadline,0,605*10**9,None,0)
    reject(page_lease.check_disk,11*s.GIB-1,0,True)
    reject(page_lease.check_disk,11*s.GIB,96*2**20+1,False)
    print("Partition, recurrence, mixed effects, controls, brief and deadlines passed")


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
        def pool(self):return (1,0)
    class CUDA:
        CUDAGraph=Graph
        main=SimpleNamespace(cuda_stream=0)
        active=main
        def synchronize(self):pass
        def Stream(self):return SimpleNamespace(cuda_stream=1)
        def current_stream(self):return self.active
        @contextmanager
        def stream(self,side):
            self.active=side
            try:yield
            finally:self.active=self.main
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
    study.labels.sample=lambda t:{}
    for slot in (1,3,4,44,45,49,50,90,91,*range(95,135),135,136,137):
        case,mode=s.SCHEDULE[slot]
        bank,_,finish=s.lifecycle(slot)
        with study.bind(slot,routers):
            if mode!="E":
                for _ in range(s.N[case]):
                    for router in routers:
                        env["_router_qk"](router,h,pe)
        require(study.empty()==(finish or not bank) and env["_router_qk"] is original and
                len(study.projection["capture"])==(12 if slot==bank else 0),"bank lifetime")
    saved=study.original
    def broken(*args):
        raise RuntimeError("first capture failure")
    def first():
        study.original=ds._router_qk=env["_router_qk"]=broken
        with study.bind(3,routers):
            env["_router_qk"](routers[0],h,pe)
    reject(first)
    require(study.empty() and env["_router_qk"] is broken,"first failure")
    study.original=ds._router_qk=env["_router_qk"]=saved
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
    metrics()
    print("138 slots, dense-first diagnostics, restoration, allocator and lease tests passed")
    if "--render" in sys.argv:
        render()
