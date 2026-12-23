"""Offline 3.12 checks, with an optional CPU-only Torch layout exercise."""
from pathlib import Path
from types import CodeType, SimpleNamespace
import dis
import os
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker
import page_lease
import bench
from audit import ROOT, require, read
from local_ocr import observer
import series as s
import history
import measure as m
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0083"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0083","paths")
    codes = dict(dec=decode,attend=found["_decode_attend"],experts=found["DeepseekV2MoE.moe_infer"],gen=gen)
    for k,sites in s.SITES.items():
        lines = [i for _,i in dis.findlinestarts(codes[k])]
        require(all(lines.count(n)==1+(n==510) for n in sites),"anchor multiplicity")
    for slot in (1,3,4):
        history.Monitor(slot,codes,None)


def historical():
    folder = HERE.parent/"WP-0069/evidence"
    old = read(folder/"trace-6.json")
    names = dict(main_append="main",index_append="index",count_read="count",casts="casts")
    trace = dict(activity=old["activity"],tid=old["tid"],choices=[None]*194+old["decisions"][198:207],
                 marks={str(p+544):[(t,names.get(tag,"other")) for t,_,tag,*_ in old["sites"][str(p)]]
                        for p in range(477,485)})
    raw = list(m.unpack(folder,trace))
    device = m.join(trace,raw)
    casts = device["regions"]["casts"]
    require(device["kernel_count"]==26816 and casts["after_host"]==99 and
            casts["after_read_start"]==0 and device["copy_read_overlap_ns"]==0, "historical trace")
    reject(m.join,trace,[r for r in raw if r[0]!=2])
    reject(m.join,trace,[r for r in raw if r[0]!=1])
    reject(m.join,dict(trace,tid=-1),raw)
    require(m.union_ns([(1,4),(3,6),(2,4),(7,9)])==7,"overlap")


class MockActivity:
    running = False

    def start(self):
        self.running = True

    def stop(self):
        self.running = False

    def publish(self,folder):
        return dict(rows=1)


def monitoring():
    scope = {}
    def build(name,body):
        lines = ["def "+name+"(ids=None):"]+[""]*(max(body)-1)
        for n,line in body.items():
            lines[n-1] = "    "+line
        exec("\n".join(lines),scope)
        return scope[name].__code__
    codes = dict(attend=build("attend",{462:"x=0",475:"x=1",477:"x=2"}),
                 dec=build("dec",{509:"x=1",510:"x=min(1,",511:"2)",516:"x=3",517:"x=4",
                                  520:"x=5",521:"x=6",528:"attend()",530:"x=7"}),
                 experts=build("experts",{790:"x=1",792:"x=2"}),
                 gen=build("gen",{1175:"experts()",1176:"for step,nxt in enumerate(ids):",
                         1177:"    x=nxt",1178:"    if step+1==len(ids): break",
                         1179:"    dec()",1180:"    for _ in range(11): dec(); experts()"}))
    for slot in (4,3,4,20):
        case,arm = s.SCHEDULE[slot]
        ids = read(HERE.parent/f"WP-0074/evidence/output-{s.STOCK[case]}.json")["token_ids"]
        with history.Monitor(slot,codes,None,MockActivity() if slot==20 else None) as timer:
            scope["gen"](ids+[1])
        n = len(ids)
        builds = s.refresh(len(s.prompt(case)),n)
        layers = [dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),positions=builds,
                       block_vectors=n) for i in range(12)]
        t = dict(case=case,slot=slot,arm=arm,layers=layers,reset=True,restored=True,skip=True,
                 native_prefill=True,**timer.receipt(None))
        s.check_trace(t,slot,ids)
        reject(s.check_trace,dict(t,reset=False),slot,ids)
        reject(s.check_trace,dict(t,choices=t["choices"][1:]),slot,ids)
        if t["marks"]:
            for c in s.CENTERS[case]:
                m.host(t,c)
            next(iter(t["marks"].values())).pop()
            reject(s.check_trace,t,slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"monitor still active")


def sensitivity():
    for case in s.CASES:
        require(sum(s.positions(case))=={s.O:9228,s.B:22284}[case], "window sum")
        for gap in (4,5):
            rows = []
            for order,d in zip(("LH","HL","LH","HL"),(1,-2,3,-4),strict=True):
                values = dict.fromkeys(s.REGIONS,1)
                values["main"] += gap
                rows.append(dict(case=case,order=order,windows=[
                    dict(light=80,detailed=80+d,regions=values,delta=d) for _ in range(3)]))
            require(all(x["separated"]==(gap>4) for x in m.summary(rows,case)), "gap threshold")


def tensors():
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    page_lease.dependencies()
    import torch
    from transformers.cache_utils import DynamicCache
    bench.torch = torch
    torch.set_num_threads(1)
    torch.manual_seed(83)
    for case in s.CASES:
        p = len(s.prompt(case))
        check = history.Layout(case,torch.device("cpu"))
        cache = DynamicCache()
        cache._dash_idx_k = {}
        def kv(n):
            return torch.randn((1,10,n,128),dtype=torch.bfloat16)
        for i in range(12):
            cache.update(kv(p),kv(p),i)
            cache._dash_idx_k[i] = torch.randn((1,p,128))
        for pos in range(p,p+s.LENGTH[case]):
            for i in range(12):
                loc = dict(self=SimpleNamespace(layer_idx=i),past_kv=cache,k=kv(1),v=kv(1),
                           idx_k_new=torch.randn((1,1,128)),H=10,S=pos+1)
                check.observe("prior",loc,pos)
                k,v = cache.update(loc["k"],loc["v"],i)
                cache._dash_idx_k[i] = torch.cat((cache._dash_idx_k[i],loc["idx_k_new"]),1)
                loc.update(k_all=k,v_all=v,idx_k=cache._dash_idx_k[i])
                if i==0 and pos==p:
                    reject(check.observe,"append",dict(loc,k=-loc["k"]),pos)
                check.observe("append",loc,pos)
                loc.update(kk=k.float(),vv=v.float())
                if i==0 and pos==p:
                    reject(check.observe,"cast",dict(loc,kk=-loc["kk"]),pos)
                check.observe("cast",loc,pos)
        print(case,check.finish()["logical"])
    require(not torch.cuda.is_initialized(),"device initialization")


if __name__=="__main__":
    bodies()
    monitoring()
    historical()
    sensitivity()
    print("Anchors, both schedules, negative cases, historical 26816 launches and threshold passed")
    if sys.argv[1:]==["--torch-cpu"]:
        tensors()
