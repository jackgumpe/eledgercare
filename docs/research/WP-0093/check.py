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
import regions,replay,attention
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0093"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0093","paths")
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
    for slot,(case,m) in enumerate(s.SCHEDULE):
        if m=="W":
            s.verify_output(read(s.PIN/"output-0.json"),slot,inputs,ref)
            continue
        n=s.N[case]
        ids=ref["token_ids"]
        source=read(HERE.parent/"WP-0092/evidence/trace-9.json")
        s.verify_output(ref,slot,inputs,ref)
        reject(s.verify_output,dict(ref,token_ids=ids[:-1]),slot,inputs,ref)
        start=source["choices"][0][0]+1
        end=source["choices"][-1][0]+1
        def record(bank,incoming,finish):
            return dict(bank=bank,side=1 if bank else None,pools=list(range(1,13)) if bank else [],
                visits=n*12 if bank else 0,incoming=incoming,restored=True,
                counts=[n+incoming]*12 if bank else [],remaining=12 if bank and not finish else 0,
                capture=[[start+2*i,start+2*i+1] for i in range(12)] if bank==slot else [],
                disposal=[end,end+1] if finish else [],
                rechecked=(n-int(bank==slot))*12 if m=="D" and bank else 0,
                compared=n*12 if m=="D" and bank else 0,digests=s.prior_digest() if m=="D" else [])
        router=record(*s.lifecycle(slot))
        a=record(*s.main_life(slot))
        a.update(arm=s.ARMS[slot],calls=n*12 if a["bank"] or m=="D" else 0,
                 checked=n*12 if m=="D" else 0,coordinates=[s.coords(i) for i in range(n)] if m=="D" else [])
        t=dict(source,slot=slot,mode=m,projection=router,attention=a)
        s.check_trace(t,slot,ids)
        for change in (dict(skip=False),dict(binding=["E","B"]),dict(layers=t["layers"][:-1]),
                       dict(reset=False),dict(choices=t["choices"][:-1]),
                       dict(projection=dict(router,visits=1)),dict(projection=dict(router,incoming=-1)),
                       dict(projection=dict(router,compared=3)),dict(projection=dict(router,bank=99))):
            reject(s.check_trace,dict(t,**change),slot,ids)
        for bad in (dict(arm="X"),dict(bank=99),dict(remaining=1),dict(compared=1),
                    dict(rechecked=-1),dict(coordinates=[[123,0]]),dict(checked=2),
                    dict(capture=[[end,end+1]]*12),dict(disposal=[start,start+1]),dict(counts=[0])):
            reject(s.check_trace,dict(t,attention=dict(a,**bad)),slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")
    require(Path(replay.__file__).resolve()==s.ENGINE/"replay.py" and
            Path(report.allocator.__file__).resolve()==s.ENGINE/"allocator.py","engine binding")
    require([s.coords(k) for k in (0,69,70,140,141,209)]==
            [[274,1],[343,1],[274,2],[344,2],[274,3],[342,3]],"page transitions")
    s.sources()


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
    require(s.SLOTS==38 and len(s.GROUPS["S"])==38,"schedule")
    require(all(tuple(p["order"] for p in s.PAIRS if p["test"]==x)==s.REQUEST for x in "RG"),
            "balance")
    pages=[]
    current=1000000
    for i,(c,m) in enumerate(s.SCHEDULE):
        bank,prior,finish=s.lifecycle(i) if i else (None,0,False)
        main,incoming,drop=s.main_life(i)
        delta=24 if i and i in (bank,main) else 0
        n=s.N[c]
        ns=(90 if main else 100)*10**6
        pages.append(dict(slot=i,case=c,mode=m,side=1 if bank else None,bank=bank,arm=s.ARMS[i],
            pools=list(range(bank*12,bank*12+12)) if bank else [],before=current,after=current+delta,
            tagged_before=current,tagged_after=current+delta,delta=delta,retries=0,
            alive=72 if bank and not finish else 0,compared=n*12 if m=="D" else 0,
            rechecked=(n-int(bank==i))*12 if m=="D" else 0,
            main_bank=main,main_side=1 if main else None,main_alive=60 if main and not drop else 0,
            main_pools=list(range(main*12,main*12+12)) if main else [],
            main_compared=n*12 if main and m=="D" else 0,
            main_rechecked=(n-int(main==i))*12 if main and m=="D" else 0,main_digests=["a"*64]*12,
            checked=n*12 if m=="D" else 0,elapsed_ns=ns,decode_ns=ns-1000000,adjusted_ns=ns,
            first_step_ns=100000,rest_ns=ns-1100000))
        current+=delta
    reject(report.summarize,pages[:-1])
    result=report.summarize(pages)
    require(result["combined"] and result["net_ns"]==80000000,"positive")
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()) as out:
        report.brief(result)
    require("38 valid slots" in out.getvalue() and "combined True" in out.getvalue(),"brief")
    for d,sign in ((94,1),(100,0),(101,-1)):
        require(report.contrast([d if x=="B" else 100 for x in s.ARMS])["sign"]==sign,
                "paired decision")
    v=[90 if x=="B" else 100 for x in s.ARMS]
    for p in s.PAIRS:
        if p["test"]=="R":
            v[p["first"]+int(p["order"]=="AB")]=99
    require(report.contrast(v)["veto"] and report.contrast(v)["sign"]==0,"repeat veto")
    for i,change in ((3,dict(alive=0)),(36,dict(main_alive=0)),(37,dict(after=0)),
                     (5,dict(retries=1)),(37,dict(tagged_before=0))):
        bad=pages.copy()
        bad[i]=dict(pages[i],**change)
        require(not report.summarize(bad)["combined"],"missed lifetime violation")
    for change in (dict(main_pools=[]),dict(main_digests=[]),dict(main_compared=-1)):
        bad=pages.copy()
        bad[37]=dict(pages[37],**change)
        reject(report.memory,bad)
    page_lease.deadline(0,275*10**9,100*10**9,0)
    reject(page_lease.deadline,0,300*10**9,100*10**9,0)
    reject(page_lease.deadline,0,1801*10**9,1799*10**9,1790*10**9)
    reject(page_lease.deadline,0,605*10**9,None,0)
    reject(page_lease.check_disk,10*s.GIB+128*2**20-1,0,True)
    reject(page_lease.check_disk,11*s.GIB,64*2**20+1,False)
    print("Paired direction, controls, main lifetime, partitions and deadlines passed")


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
    # Exercise both router lifetimes. Fake tensor digests cannot equal live pins.
    for slot in range(1,s.SLOTS):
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
        with study.bind(1,routers):
            env["_router_qk"](routers[0],h,pe)
    reject(first)
    require(study.empty() and env["_router_qk"] is broken,"first failure")
    study.original=ds._router_qk=env["_router_qk"]=saved
    def fault(kind):
        with study.bind(1,routers):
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


        h=torch.zeros(1,1,1280,dtype=torch.bfloat16)
        layer=object()
        graph=attention.Graph.__new__(attention.Graph)
        class Update:
            def replay(self):
                for out in graph.out:
                    out.copy_(graph.buf)
        graph.layer,graph.graph,graph.calls=layer,Update(),0
        graph.stride=h.stride()
        graph.buf=h.clone()
        graph.out=tuple(h.clone() for _ in range(3))
        saved=graph.run(layer,h)
        new=graph.run(layer,h+1)
        attention.equal_bytes(torch,saved,(h,h,h))
        attention.equal_bytes(torch,new,(h+1,)*3)
        reject(attention.equal_bytes,torch,saved,(-h,h,h))
        reject(graph.run,object(),h)
        reject(graph.run,layer,h.float())


def private_code():
    from types import FunctionType,ModuleType,SimpleNamespace
    ds=ModuleType("private_test")
    stock=attention.decoder_code()
    ds._dash_decode_forward=FunctionType(stock,{})
    old=ds._dash_decode_forward
    watch=SimpleNamespace(targets={stock:"decode"})
    import ast
    def tree(source):
        fn,=[n for n in ast.parse(source).body if getattr(n,"name","")=="_dash_decode_forward"]
        return fn
    original=tree(attention.decoder_source())
    def restore(source,diag):
        fn=tree(source)
        assignment,=[n for n in fn.body if isinstance(n,ast.Assign) and
                     ast.unparse(n.value)=="_main_three(self, hidden_states)"]
        require(ast.unparse(assignment.targets[0])=="(q, k, v)","triple ordering")
        offset=fn.body.index(assignment)
        del fn.body[offset]
        for i,name in enumerate("qkv"):
            start=fn.body[offset+i].value.func.value.func
            require(ast.unparse(start)==name+".view","projection view")
            start.value=ast.parse("self."+name+"_proj(hidden_states)",mode="eval").body
        if diag:
            hook,=[n for n in fn.body if isinstance(n,ast.Expr) and
                   ast.unparse(n)=="_after_cache(self, coords, q, k, v, k_all, v_all)"]
            fn.body.remove(hook)
        require(ast.dump(fn)==ast.dump(original),"decode changed beyond allowed sites")
    for diag in (True,False):
        code=attention.decoder_code(True,diag)
        restore(attention.decoder_source(True,diag),diag)
        ops=[i.argval for i in dis.get_instructions(code)]
        require(all(ops.count(k)==1 for k in ("_main_three","_main_rope_coords","update","_router_qk"))
                and ops.index("_main_three")<ops.index("_main_rope_coords")<ops.index("update")<
                ops.index("_router_qk") and not set(("q_proj","k_proj","v_proj"))&set(code.co_names),
                "decoder call order")
        for error in (False,True):
            try:
                with attention.substitute(ds,watch,code,object(),object()):
                    require(ds._dash_decode_forward.__code__ is code and code in watch.targets,"probe scope")
                    if error:
                        raise ArithmeticError()
            except ArithmeticError:
                require(error,"unexpected fault")
            require(ds._dash_decode_forward is old and not old.__globals__ and
                    watch.targets=={stock:"decode"},"private scope restoration")


def main_lifetime():
    """Inject acquisition failures into private binding and retire partial sets."""
    from types import ModuleType, FunctionType, SimpleNamespace
    ds=ModuleType("fault_injection")
    stock=attention.decoder_code()
    ds._dash_decode_forward=FunctionType(stock,{})
    old=ds._dash_decode_forward
    layers=[object() for _ in range(12)]
    watch=SimpleNamespace(layers=layers,targets={stock:"decode"})
    state=attention.Attention.__new__(attention.Attention)
    state.ds=ds
    state.t=SimpleNamespace(cuda=SimpleNamespace(current_stream=lambda:0,synchronize=lambda:None))
    state.study=SimpleNamespace(stream=0,reusable=1)
    state.modules=None
    state.identity=lambda:None
    state.layers=tuple(layers)
    state.held={}
    state.bank=None
    state.graphs=[]
    state.codes={False:attention.decoder_code(True)}
    reset=[]
    def broken(slot,i,layer,x):
        state.bank=slot
        state.graphs.append(SimpleNamespace(graph=SimpleNamespace(reset=lambda:reset.append(i))))
        raise RuntimeError("interrupt after allocation")
    state.capture=broken
    def invoke():
        with state.bind(3,watch):
            ds._dash_decode_forward.__globals__["_main_three"](layers[0],object())
    reject(invoke)
    require(reset==[0] and state.empty() and ds._dash_decode_forward is old and
            not old.__globals__ and watch.targets=={stock:"decode"},"partial capture restoration")


def state_oracle():
    """Execute the pinned native coordinate transition on CPU for every emitted ID."""
    from types import SimpleNamespace, FunctionType
    import torch
    def walk(code):
        for child in code.co_consts:
            if isinstance(child,CodeType):
                yield child
                yield from walk(child)
    parent=compile(s.BASE.read_bytes(),str(s.BASE),"exec",dont_inherit=True)
    code,=[c for c in walk(parent) if c.co_name=="_main_rope_coords"]
    advance=FunctionType(code,{"torch":torch})
    a=SimpleNamespace(layer_idx=0,indexer=SimpleNamespace(page_token_id=s.scale.PAGE))
    prompt=s.prompt(s.CASE)
    counts=[0]*4
    page=0
    for value in prompt[:-4]:
        page+=int(value==s.scale.PAGE)
        counts[page]+=1
    require(counts==[1,274,274,274],"prompt counts")
    st=dict(page=torch.tensor([0]),tok=torch.tensor([4]),pf_cnt=torch.tensor([counts]),n_pg=4)
    cache=SimpleNamespace(_page_rope_state={0:st})
    for i,value in enumerate(s.reference()["token_ids"]):
        a._sparse_source_input_ids=torch.tensor([[value]])
        pair=[int(t.item()) for t in advance(a,1,cache)]
        require(pair==s.coords(i),"coordinate oracle")
    require(not torch.cuda.is_initialized(),"unexpected device initialization")
    print("Native page coordinate recurrence passed 210 steps on CPU")


def render():
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    for k in s.FILES:
        images,rs = s.render(k)
        require(rs==read(s.PLAN/"rasters.json")[k],"renderer")
        for image in images:
            image.close()
    print("Warm page and pages 25–27 matched")


if __name__=="__main__":
    bodies()
    traces()
    private_code()
    main_lifetime()
    restoration("--torch-cpu" in sys.argv)
    component_checks("--torch-cpu" in sys.argv)
    sampler()
    metrics()
    print("38 slots, attention diagnostics, restoration, allocator and lease tests passed")
    if "--torch-cpu" in sys.argv:
        state_oracle()
    if "--render" in sys.argv:
        render()
