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
import study as s
import regions,measure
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0087"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0087","paths")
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
    witness={k:v for k,v in ref["witness"].items() if k not in s.DETAIL_FIELDS}
    require(len(witness)==len(ref["witness"])-6,"projected fields")
    scope = {}
    exec("def prepare():\n"+"\n"*538+"    a=2\n"+"\n"*39+"    return a",scope)
    exec("def gen(ids):\n"+"\n"*1164+"    for step,nxt in enumerate(ids):\n        a=nxt\n"+"\n"*8+
         "        b=a\n        c=a",scope)
    codes = {k:scope[k].__code__ for k in ("gen","prepare")}
    for name,labels in regions.SITES.items():
        if name in codes:
            continue
        lines=[""]*max(labels)
        lines[0]=f"def {name}():"
        for n in labels:
            lines[n-1]="    a=2"
        exec("\n".join(lines),scope)
        codes[name]=scope[name].__code__
    with regions.Regions(codes) as timer:
        scope["prepare"]()
        scope["gen"]([2,1])
    require(len(timer.prefill)==len(timer.choices)==2 and
            [l for _,l in timer.marks]==["head_and_guards","argmax"],"live hooks")
    reject(timer.stamps)
    width=len(regions.STEP)
    require(width==403 and regions.STEP.count("pack")==11 and regions.STEP.count("mask")==12
            and regions.STEP.count("expert")==66,"partition structure")
    builds=s.scale.refresh(827,s.N)
    layers=[dict(layer=i,calls=s.N,builds=len(builds),hits=s.N-len(builds),positions=builds,
                 block_vectors=s.N) for i in range(12)]
    for slot,(case,m) in enumerate(s.SCHEDULE):
        if not slot:
            s.verify_output(read(s.BASE/"evidence/output-0.json"),0,inputs,ref)
            continue
        actual=dict(ref,witness=witness) if m=="L" else ref
        s.verify_output(actual,slot,inputs,ref)
        reject(s.verify_output,dict(actual,token_ids=ids[:-1]),slot,inputs,ref)
        if m=="L":
            reject(s.verify_output,ref,slot,inputs,ref)
        with history.Clock(codes) as timer:
            scope["prepare"]()
            scope["gen"](ids+[1])
        edges=timer.choices
        pre=timer.prefill
        marks=step=[]
        if m=="D":
            probe=regions.Regions(codes)
            step=list(regions.STEP)
            edges=[[1000+i*(width+1),x,i] for i,x in enumerate(ids+[1])]
            pre=[1,2]
            probe.choices=edges
            probe.marks=[(a[0]+j+1,label) for a in edges[:-1] for j,label in enumerate(step)]
            marks=probe.stamps()
            probe.marks[0]=(1,"other")
            reject(probe.stamps)
        if m=="N":
            edges=pre=[]
        t=dict(case=case,mode=m,slot=slot,choices=edges,prefill=pre,marks=marks,step=step,
               reduced=m=="L",reset=True,restored=True,native_prefill=True,skip=True,layers=layers,binding=["B","B"])
        s.check_trace(t,slot,ids)
        for changes in [dict(skip=False),dict(binding=["E","B"]),dict(layers=layers[:-1]),
                        dict(reset=False),dict(reduced=m!="L"),dict(choices=edges[:-1] or [[0,0,0]])]:
            reject(s.check_trace,dict(t,**changes),slot,ids)
        if m=="D":
            reject(s.check_trace,dict(t,marks=marks[:-1]),slot,ids)
            reject(s.check_trace,dict(t,marks=[1000]+marks[1:]),slot,ids)
            reject(s.check_trace,dict(t,step=step[::-1]),slot,ids)
            require(measure.partition(t)==Counter((step+["other"])*s.N),"full coverage")
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")


def light():
    from types import SimpleNamespace
    class Watch:
        def __enter__(self): return self
        def __exit__(self,*args): pass
    w=Watch()
    roles=[*regions.EXTRA,"_block_scores_infer","tripwire","_uocr_no_repeat_ngram"]
    targets=w.targets={i:SimpleNamespace(role=r) for i,r in enumerate(roles)}
    for reduced in (False,True):
        try:
            with regions.watch_mode(w,reduced):
                require([t.role for t in w.targets.values()]==(roles[-2:] if reduced else roles),"filter")
                raise ArithmeticError
        except ArithmeticError:
            pass
        require(w.targets is targets,"target restoration")
    w.active=w.pending=None
    w.counts=dict(decoding=[0]*12)
    w.prefill=w.decoding=[]
    w.layout=w.num={}
    w.forward_progress=w.tripwire_hits=w.prompt_ids=w.eos=None
    w.triton_starts=w.triton_none_returns=w.triton_handled_exceptions=w.dense_starts=None
    require(not s.DETAIL_FIELDS.intersection(regions.finish(w,True)),"missing evidence substituted")
    w.counts["decoding"][0]=1
    reject(regions.finish,w,True)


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
    require(s.SLOTS==69 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    transitions=Counter((a,b) for row in s.ORDERS for a,b in zip(row,row[1:]))
    require(len(transitions)==12 and set(transitions.values())=={2},"adjacent contrasts")
    positions=Counter((order,p,x) for order,row in zip(s.REQUEST,s.ORDERS) for p,x in enumerate(row))
    require(len(positions)==32,"position balance")
    rows=[dict(slot=i,case=c,mode=m,elapsed_ns={"W":15,"F":30,"L":29,"D":37,"N":20}[m],
               decode_ns=25,regions={k:100 if k=="expert" else 10 for k in regions.STEP})
          for i,(c,m) in enumerate(s.SCHEDULE)]
    reject(measure.pairs,rows[:-1])
    grouped=measure.pairs(rows)
    for (a,b),gap in zip(grouped["F"],(1,-3,2,-4,7,-1,2,3)):
        a["elapsed_ns"]+=gap
    test=measure.comparisons(rows)
    require(test["elapsed"]["repeat"]==4 and test["regions"]["individual_lead"],"repeat margin")
    results=test["elapsed"]["by_mode"]
    require([results[k]["result"] for k in "FNLD"]==["unresolved","faster","unresolved","slower"],"directions")
    grouped["D"][0][1]["decode_ns"]+=90
    require(not measure.host(grouped,1)["individual_lead"],"single disqualifying shift")
    for a,b in grouped["F"]:
        a["elapsed_ns"]=b["elapsed_ns"]+4
    t=measure.comparisons(rows)["elapsed"]
    require(t["placebo"] and all(v["result"]=="unresolved" for v in t["by_mode"].values()),"placebo veto")
    page_lease.deadline(0,400*10**9,299*10**9)
    reject(page_lease.deadline,0,400*10**9,1)
    reject(page_lease.deadline,0,1801*10**9,1700*10**9)
    reject(page_lease.check_disk,13*2**30,0,True)
    reject(page_lease.check_disk,16*2**30,64*2**20+1,False)
    print("Historical decode ns/ID",measure.prior_drift()["group_medians"]["decode_per_id"])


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
    light()
    component_checks("--torch-cpu" in sys.argv)
    sampler()
    timings()
    print("All 69 controls, host partition, overhead, balance and lease tests passed")
    if "--render" in sys.argv:
        render()
