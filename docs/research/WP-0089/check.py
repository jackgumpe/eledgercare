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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0089"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0089","paths")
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
    s.sources()
    ids=ref["token_ids"]
    require([i for i,n in enumerate(ids) if n==s.scale.PAGE]==[0,70,141],"boundaries")
    source=read(HERE.parent/"WP-0088/evidence/trace-1.json")
    for slot,(case,m) in enumerate(s.SCHEDULE):
        if not slot:
            s.verify_output(read(s.previous.BASE/"evidence/output-0.json"),0,inputs,ref)
            continue
        s.verify_output(ref,slot,inputs,ref)
        reject(s.verify_output,dict(ref,token_ids=ids[:-1]),slot,inputs,ref)
        record=dict(graph=m in "VG",visits=s.SIZE if m!="E" else 0,saved=m in "CDV",restored=True)
        t=dict(source,slot=slot,mode=m,projection=record)
        s.check_trace(t,slot,ids)
        for changes in [dict(skip=False),dict(binding=["E","B"]),dict(layers=t["layers"][:-1]),
                        dict(reset=False),dict(choices=t["choices"][:-1]),
                        dict(projection=dict(record,visits=1)),
                        dict(projection=dict(record,graph=not record["graph"]))]:
            reject(s.check_trace,dict(t,**changes),slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")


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
    require(s.SLOTS==36 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    require(Counter(m for _,m in s.SCHEDULE)==Counter("WCDV"+"E"*24+"G"*8),"arm totals")
    for name in "RG":
        pairs=[p for p in s.PAIRS if p["test"]==name]
        require(tuple(p["order"] for p in pairs)==s.REQUEST and
                len(Counter((p["order"],p["first"]%4) for p in pairs))==4,"order rotation")
    rows=[dict(slot=i,mode=m,d=20 if m=="G" else 30) for i,(_,m) in enumerate(s.SCHEDULE)]
    require(s.full_decision(rows,"d")["decision"]=="faster" and
            s.full_decision(rows,"d",10)["decision"]=="unresolved" and
            s.full_decision(rows,"d",11)["decision"]=="slower","setup cost")
    contrast=s.full_decision(rows,"d")
    reject(s.full_decision,rows[:-1],"d")
    for p in s.PAIRS:
        if p["test"]=="R":
            rows[p["first"]+int(p["order"]=="AB")]["d"]=29
    require(s.full_decision(rows,"d")["veto"] and
            s.full_decision(rows,"d")["decision"]=="unresolved","repeat veto")
    runs=[]
    for i,(k,m) in enumerate(s.LOCAL):
        t=100*(i+1)
        runs.append(dict(endpoint=k,mode=m,start=t,issued=t+10,
                         end=t+(30 if m=="E" else 15),visits=s.SIZE))
    spec=[[1,1,128],"torch.bfloat16","cuda:0",[128,128,1]]
    result=dict(visits=s.SIZE,layers=[dict(layer=i,matched=True,sha256=["a"*64]*6) for i in range(12)])
    data=dict(captures=12,specs=[[spec]*3]*12,saved=s.SIZE,runs=runs,warm_passes=3,
              checks=dict.fromkeys(("eager","graph","revisit"),result),parity_end=50,
              setup=[3,40],peak=10*s.GIB,replays=18*s.SIZE)
    require(s.local_result(data)["advance"],"gate")
    reject(s.local_result,dict(data,runs=runs[:-1]))
    reject(s.local_result,dict(data,replays=1))
    reject(s.local_result,dict(data,checks=dict(data["checks"],graph=dict(result,visits=2))))
    reject(s.local_result,dict(data,setup=[40,3]))
    for r in runs:
        if r["endpoint"]=="append" and r["mode"]=="G":
            r["end"]=r["start"]+45
    require(not s.local_result(data)["advance"],"moved delay")
    from contextlib import redirect_stdout
    from io import StringIO
    for allow in (False,True):
        for r in runs:
            if r["endpoint"]=="append" and r["mode"]=="G":
                r["end"]=r["start"]+(15 if allow else 45)
        local=s.local_result(data)
        require(local["advance"] is allow,"local decision")
        out=StringIO()
        with redirect_stdout(out):
            report.brief(dict(pages=rows if allow else rows[:2],local=local,passed=allow,
                              contrasts={"elapsed_ns":contrast} if allow else {},
                              overhead_ns=5,recovery_ns=75 if allow else None))
        lines=out.getvalue().splitlines()
        require(lines[0]==("36" if allow else "2")+" valid slots"
                and lines[-2].startswith(f"append {allow} ")
                and lines[-1].endswith(f"passed {allow}"),"local summary")
        if allow:
            require(lines[1].startswith("elapsed_ns faster ") and
                    lines[2].startswith("R False False ") and
                    lines[3].startswith("G True False "),"contrast and arm summary")
        else:
            require(len(lines)==4,"withheld summary")
    print("Brief report covered both gate outcomes and separate contrast and arm decisions")
    page_lease.deadline(0,400*10**9,299*10**9)
    reject(page_lease.deadline,0,400*10**9,1)
    reject(page_lease.deadline,0,1801*10**9,1700*10**9)
    reject(page_lease.check_disk,13*2**30,0,True)
    reject(page_lease.check_disk,16*2**30,64*2**20+1,False)


def restoration(real):
    from types import SimpleNamespace
    def native(*args):
        return args
    def decode():
        pass
    ds=SimpleNamespace(_router_qk=native,_decode_attend=native,_dash_decode_forward=decode)
    env=decode.__globals__
    env.update(_router_qk=native,_decode_attend=native)
    study=replay.Study(SimpleNamespace(cuda=SimpleNamespace(current_stream=lambda:0)),ds,None)
    reject(study.bind("G").__enter__)
    study.advance=True
    for mode in "CDVEG":
        try:
            with study.bind(mode):
                require((env["_router_qk"] is native)==(mode=="E") and
                        (env["_decode_attend"] is not native)==(mode in "DV"),"scope")
                raise ArithmeticError
        except ArithmeticError:
            pass
        require(env["_router_qk"] is env["_decode_attend"] is native,"failed restore")
    if real:
        require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
        import torch
        class MockGraph:
            def replay(self):
                for out,x in zip(g.outputs,g.buffers[:2]):
                    out.copy_(x)
        router=object()
        x=torch.zeros(1,1,2)
        g=replay.Projection.__new__(replay.Projection)
        g.buffers=[x.clone() for _ in range(3)]
        g.outputs=[x.clone() for _ in range(2)]
        g.router,g.graph,g.spec,g.count=router,MockGraph(),replay.signature(g.buffers),0
        old=g.run(router,x,(x,x))
        y=x+1
        new=g.run(router,y,(y,y))
        require(g.count==2 and all(torch.equal(t,x) for t in old) and
                all(torch.equal(t,y) for t in new),"borrowed output")
        reject(g.run,object(),x,(x,x))
        reject(g.run,router,x.double(),(x,x))
        a,b=replay.Sample(),replay.Sample()
        for item in (a,b):
            item.calls=[(v,v,v,v,v) for v in [x]*12+[y]*(s.SIZE-12)]
            item.seeds=[x]*12
        replay.compare(torch,a,b)
        b.calls[0]=(x,x,x,x,-x)
        reject(replay.compare,torch,a,b)
        print("CPU copy, publication lifetime, type and signed-zero checks passed")


def render():
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    for k in s.FILES:
        images,rs = s.render(k)
        require(rs==read(s.PLAN/"rasters.json")[k],"renderer")
        for image in images:
            image.close()
    print("Warm page and three control rasters matched")


if __name__=="__main__":
    bodies()
    traces()
    restoration("--torch-cpu" in sys.argv)
    component_checks("--torch-cpu" in sys.argv)
    sampler()
    timings()
    print("36 slots, local/full gates, projection restoration, order, overhead and lease tests passed")
    if "--render" in sys.argv:
        render()
