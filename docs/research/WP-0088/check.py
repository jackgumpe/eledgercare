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
import placement as s
import regions,measure,topology,timeline
from unittest.mock import patch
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0088"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0088","paths")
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
    from types import SimpleNamespace
    scope={}
    exec("def prepare():\n"+"\n"*538+"    a=2\n"+"\n"*39+"    return a",scope)
    exec("def experts():\n"+"\n"*788+"    x=2\n\n    return x",scope)
    exec("def gen(ids):\n"+"\n"*1170+"    for step,nxt in enumerate(ids):\n        if step:\n"+
         "            for j in range(11):\n                experts()\n        x=nxt\n        y=x",scope)
    codes={k:scope[k].__code__ for k in ("gen","prepare","experts")}
    mask=s.ALL
    def bind(tid,value):
        nonlocal mask
        require(tid==0,"only own calling thread")
        mask=list(value)
    def fake():
        return dict(mask=mask,begin=topology.now(),end=topology.now(),
                    values={"nr_migrations":0,"runqueue_ns":0})
    builds=s.scale.refresh(827,s.N)
    layers=[dict(layer=i,calls=s.N,builds=len(builds),hits=s.N-len(builds),positions=builds,
                 block_vectors=s.N) for i in range(12)]
    with patch.object(os,"sched_setaffinity",bind),patch.object(topology,"allowed",lambda:mask), \
         patch.object(topology,"CPU",lambda:mask[0]),patch.object(topology,"snapshot",fake), \
         patch.object(topology,"new_masks",lambda before:[]):
        for i,(case,mode) in enumerate(s.SCHEDULE):
            if not i:
                s.verify_output(read(s.previous.BASE/"evidence/output-0.json"),0,inputs,ref)
                continue
            s.verify_output(ref,i,inputs,ref)
            reject(s.verify_output,dict(ref,count=s.N-1),i,inputs,ref)
            activity=SimpleNamespace(start=lambda:None,stop=lambda:None,running=False,
                                     publish=lambda _:{"rows":1}) if mode=="G" else None
            stream=SimpleNamespace(query=lambda:True) if mode=="Q" else None
            with topology.Handoffs(i,codes,stream,activity) as timer:
                scope["prepare"]()
                scope["gen"](ids+[1])
            require(mask==s.ALL,"mask recovery")
            t=dict(slot=i,case=case,mode=mode,choices=timer.choices,prefill=timer.prefill,
                   marks=[],step=[],layers=layers,reset=True,restored=True,native_prefill=True,
                   skip=True,binding=["B","B"],reduced=False,**timer.export(None))
            s.check_trace(t,i,ids)
            stats=measure.handoffs(t)
            require(stats["mask"]==s.MASKS[i],"actual allowed set")
            if mode=="Q":
                require(stats["ready"]==[2310,210],"two query sites")
                reject(s.check_trace,dict(t,queries=[]),i,ids)
            reject(s.check_trace,dict(t,cpus=[99]*(s.N+1)),i,ids)
            reject(s.check_trace,dict(t,reset=False),i,ids)
            reject(s.check_trace,dict(t,policy=dict(t["policy"],new_threads=[[1]])),i,ids)
            if mode!="F":
                reject(s.check_trace,dict(t,events=t["events"][:-1]),i,ids)
        pin=s.MASKS.index([1])
        try:
            with topology.Handoffs(pin,codes,None,None):
                scope["gen"]([2,3])
                require(mask==[1],"pinned")
                raise ArithmeticError
        except ArithmeticError:
            pass
        require(mask==s.ALL and sys.monitoring.get_tool(history.TOOL) is None,"exceptional exit")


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
    require(s.SLOTS==80 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    require(len(Counter((x,p,k) for x,r in zip(s.REQUEST,s.ROUND) for p,k in enumerate(r)))==32,"positions")
    for k in "ST":
        for col in (0,1):
            masks=[s.masks(k,i)[col] for i in range(8)]
            for ii in ([0,1,2,3],[4,5,6,7],[0,3,4,7],[1,2,5,6]):
                require(sorted(cpu for j in ii for cpu in masks[j])==[0,1,3,4,6,7,9,10],"CPU balance")
            for a,b in masks:
                require((a%6==b%6)==(k=="S" and col==0) and
                        (a%6//3!=b%6//3)==(k=="T" and col==1),"domain")
    rows=[dict(slot=i,case=c,mode=m,mask=s.MASKS[i],ns=1000) for i,(c,m) in enumerate(s.SCHEDULE)]
    reject(measure.pairs,rows[:-1])
    groups=measure.pairs(rows)
    for (a,b),gap in zip(groups["U"],(1,-3,2,-4,7,-1,2,3)):
        a["ns"]+=gap
    for test,gap in zip("PST",(20,-20,4)):
        for a,b in groups[test]:
            b["ns"]-=gap
    x=measure.decision(groups,"ns")
    require(x["repeat"]==4 and [x["results"][k]["decision"] for k in "UPST"]==
            ["unresolved","faster","slower","unresolved"],"repeat and direction")
    for a,b in groups["U"]:
        a["ns"]=1001
    require(measure.decision(groups,"ns")["veto"],"placebo")
    page_lease.deadline(0,400*10**9,299*10**9)
    reject(page_lease.deadline,0,400*10**9,1)
    reject(page_lease.deadline,0,1801*10**9,1700*10**9)
    reject(page_lease.check_disk,13*2**30,0,True)
    reject(page_lease.check_disk,16*2**30,64*2**20+1,False)


def activity():
    require(topology.parse_list("0-2,6-8")==s.TOPOLOGY["l3"][0],"cpu list")
    require(timeline.split(2,5,7,9)==(3,2,2) and timeline.split(6,2,3,9)==(0,0,3)
            and timeline.split(6,2,12,9)==(0,3,0),"same stream gap")
    reject(timeline.split,9,2,4,7)
    require(timeline.read_parts(100,140,130,131,133,101,135)==[30,1,2,7] and
            timeline.read_parts(100,140,94,131,133,101,135)==[0,31,2,7],"two worlds")
    reject(timeline.read_parts,100,140,132,131,133,101,135)
    z=timeline.historical()
    require(z["kernels"]==24548 and z["queued"]==200 and z["count_ns"]==3527022
            and z["count_split_ns"]==[46451,1904250,28472,1547849] and z["prediction"]
            and sum(z["gaps_ns"])==506856238,"historic join")
    print("Prior eight steps",z["kernels"],"kernel correlations,",z["queued"],"early launches")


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
    activity()
    component_checks("--torch-cpu" in sys.argv)
    sampler()
    timings()
    print("All 80 schedules, synthetic bindings, clocks, queue partitions, pair decisions and guard checks passed")
    if "--render" in sys.argv:
        render()
