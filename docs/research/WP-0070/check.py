"""Offline tests. Only the optional coordinator mode imports torch, with GPUs hidden."""
from pathlib import Path
from types import CodeType, SimpleNamespace, FunctionType
import dis
import math
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import router_worker
import router_lease
import bench
import positions as sites
from audit import ROOT, read, require
from report import REFERENCE, totals, contrast
from collections import Counter


def reject(f,*args):
    try:
        f(*args)
    except RuntimeError:
        return
    raise AssertionError("negative fixture accepted")


def anchors():
    names = dict(gen="UnlimitedOCRForCausalLM._uocr_generate",dec="_dash_decode_forward",
                 indexer="_dash_indexer_rope",score="_block_scores_infer",attend="_decode_attend",
                 qk="_router_qk",select="_infer_route_select")
    found = {}
    def visit(code):
        found[code.co_qualname] = code
        for child in code.co_consts:
            if isinstance(child,CodeType):
                visit(child)
    for module in ("modeling_deepseekv2","modeling_unlimitedocr","dash_attention"):
        path = ROOT / f"research/astra/sources/hf-{module}.py.txt"
        visit(compile(path.read_bytes(),str(path),"exec"))
    codes = {name:found[func] for name,func in names.items()}
    for spec in (sites.BASE,sites.FINE,sites.CAPTURE):
        for name,lines in spec.items():
            starts = [line for _,line in dis.findlinestarts(codes[name])]
            for line in lines:
                require(starts.count(line)==1,f"missing or duplicate {name} anchor {line}")
    for slot in (1,2,9):
        sites.Probe(slot,codes)
    return found


def fixture():
    ids = read(REFERENCE/"output-1.json")["token_ids"]
    env = dict(ids=ids+[1],layers=[SimpleNamespace(layer_idx=i) for i in range(12)],
               stub=SimpleNamespace(stage0="head_cls",block_size=32,head_cls=0,q_chunk=1,local_blocks=4))
    def make(name,body):
        src = [""]*max(body)
        src[min(body)-2] = f"def {name}(self=None):"
        for line,stmt in body.items():
            src[line-1] = "    "+stmt
        exec(compile("\n".join(src),"<synthetic>","exec"),env)
    make("indexer",{132:"return 1"})
    make("qk",{367:"x = 1",372:"return x"})
    make("score",{410:"k_bar = chunk_valid = 1",411:"return k_bar"})
    make("select",{345:"block_scores = block_cand = 0; p = {}",346:"y = 0",353:"y += 1",354:"y += 1",355:"return y"})
    make("attend",{461:"q_pos = q = k_all = v_all = scale = block_size = local_window = topi = bias = valid = 0",
                   462:"return 3"})
    make("dec",{486:"router = stub",510:"indexer()",515:"qk()",516:"idx_q = idx_k = position_ids = nblk = 0",
                520:"score()",521:"select()",528:"attend()"})
    make("gen",{1175:"for step in range(364):",1176:"    nxt = ids[step]",1177:"    if step < 363:",
                1178:"        for l in layers:",1179:"            dec(l)"})
    codes = {key:env[key].__code__ for key in set(sites.BASE)|set(sites.FINE)|set(sites.CAPTURE)}
    summaries = {}
    for slot in (1,2,9):
        with sites.Probe(slot,codes) as probe:
            env["gen"]()
        trace = probe.record(ids)
        if slot!=9:
            summaries[slot] = totals(trace)
            trace["marks"]["479"].pop()
            reject(sites.validate,trace,slot,ids)
        else:
            require(all(r.output==3 and r.pos==i+sites.P for i,r in enumerate(probe.rows)), "capture")
    contrast({i:summaries[1 if sites.SCHEDULE[i]=="A" else 2] for i in range(1,9)})
    require(sys.monitoring.get_tool(sites.TOOL) is None,"tool retained")
    for j in range(4):
        require(Counter(o[j] for o in sites.ORDERS)==dict.fromkeys(sites.ARMS,2),"order")
    adj = Counter((a,b) for order in sites.ORDERS for a,b in zip(order,order[1:]))
    require(len(adj)==12 and set(adj.values())=={2},"carryover")
    reject(router_lease.deadline,0,601*10**9,None)
    reject(router_lease.deadline,0,620*10**9,1,19*10**9)
    reject(router_lease.deadline,0,2401*10**9,None,2400*10**9)
    reject(router_lease.deadline,0,361*10**9,0)
    print("Anchor, capture, partition, order, negative fixtures and clocks passed")


def cpu(found):
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","hide devices")
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(70)
    bench.torch = torch
    # Use only the indicated code objects with synthetic CPU fixtures. No model import or load.
    scope = dict(torch=torch,math=math,F=torch.nn.functional,_ACT_CLAMP=1e4,
                 _SCORE_NEG=-1e9,_MASK_NEG=-1e9,_ENTMAX_NEG=-1e4)
    for key in ("_make_ix_like","_entmax_threshold_and_support","_block_scores_infer",
                "_infer_route_select","_decode_attend"):
        scope[key] = FunctionType(found[key],scope)
    ent = FunctionType(found["_Entmax15.forward"],scope)
    scope["_entmax15"] = lambda x,dim:ent(SimpleNamespace(save_for_backward=lambda x:None),x,dim)
    ds = SimpleNamespace(**scope)
    keys = torch.randn(1,642,128)
    values = torch.randn(1,1,642,16)
    router = SimpleNamespace(stage0="head_cls",block_size=32,local_blocks=4,head_cls=torch.randn(128),q_chunk=128)
    params = dict(topm=16,K=12,floor=0.0001,idx_scale=11.31370849898476,sigma=1.)
    engines = [bench.Engine(ds,k) for k in sites.ARMS]
    for p in range(sites.P,sites.P+sites.N):
        width = p//32+1
        mask = torch.rand(1,1,width)>.5 if p%2 else None
        qp = torch.tensor([[p]])
        r = SimpleNamespace(router=router,iq=torch.randn(1,1,128),ik=keys[:,:p+1],qp=qp,width=width,
              cand=mask,params=params,att=(torch.randn(1,1,1,16),values[:,:,:p+1],-values[:,:,:p+1]),
              tail=(qp,32,128,.25))
        expected = engines[0].step(r)[0]
        for engine in engines[1:]:
            for actual,want in zip(engine.step(r)[0],expected,strict=True):
                bench.same(actual,want,f"position {p}")
        if p==479:
            r.score = expected[0]
            require(bench.edges(ds,r)==30,"edge count")
    require(engines[3].builds==13 and engines[2].ranges==21,"reuse counts")
    reject(bench.same,torch.tensor([0.]),torch.tensor([-0.]),"signed zero")
    require(not torch.cuda.is_initialized(),"device initialized")
    print("CPU 363 native steps, 3 treatments, 30 tied/fallback checks, signed zero and counts passed")


if __name__=="__main__":
    require(router_worker.RECORD.parts[-3]=="WP-0070" and router_worker.COORD.name=="WP-0066"
            and router_lease.COORD.name=="WP-0070", "packet")
    found = anchors()
    fixture()
    if sys.argv[1:]==["--torch-cpu"]:
        cpu(found)
    else:
        require(len(sys.argv)==1 and "torch" not in sys.modules,"unexpected arguments or torch")
        subprocess.run([sys.executable,"-I","-B",HERE.parent/"WP-0069/check.py"],check=True)
