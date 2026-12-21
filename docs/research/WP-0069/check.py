"""Device-free checks, including real PEP 669 events on synthetic code, never importing a model."""
from pathlib import Path
import dis
import json
import subprocess
import sys
from types import CodeType, SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import diagnostic
import timing_lease
from local_ocr import observer
from audit import ROOT, require, read
from timing import SITES, LO, HI, PROMPT, TOOL, Timer, validate_trace
from replay import Coverage, breakdown, device_coverage, REFERENCE


def reject(f,*args):
    try:
        f(*args)
    except RuntimeError:
        return
    raise AssertionError("bad input accepted")


def anchors():
    names = dict(generator="UnlimitedOCRForCausalLM._uocr_generate", decode="_dash_decode_forward",
                 indexer="_dash_indexer_rope", scores="_block_scores_infer", attend="_decode_attend",
                 route="DeepseekV2MoE.forward", experts="DeepseekV2MoE.moe_infer")
    found = {}
    def visit(c):
        if c.co_qualname in names.values():
            found[c.co_qualname] = c
        for child in c.co_consts:
            if isinstance(child,CodeType):
                visit(child)
    for module in ("modeling_deepseekv2", "modeling_unlimitedocr", "_sparse_base_impl"):
        src = ROOT / f"research/astra/sources/hf-{module}.py.txt"
        visit(compile(src.read_bytes(),str(src),"exec"))
    for name,sites in SITES.items():
        starts = [i for _,i in dis.findlinestarts(found[names[name]])]
        require(all(starts.count(i)==1 for i in sites), "missing or duplicate anchor")
    require([j for _,j in dis.findlinestarts(found[names["decode"]])].count(510)>1,
            "regression fixture changed")
    return len(found)


def fixture(ids):
    scope = {"ids":ids+[1],"layers":[SimpleNamespace(layer_idx=i) for i in range(12)]}
    def make(key, start, body):
        source = [""]*(max(body)+1)
        source[start] = f"def {key}(self=None):"
        for i,line in body.items():
            source[i] = "    "+line
        exec(compile("\n".join(source[1:]), "<synthetic>", "exec"), scope)
    make("indexer",131,{132:"return 1"})
    make("scores",410,{411:"return 2"})
    make("attend",461,{462:"x = 1",475:"x += 1",477:"return x"})
    make("decode",485,{486:"a = 1",509:"indexer()",516:"b = 2",520:"scores()",521:"attend()",
                      530:"x = 3",531:"return x"})
    make("experts",751,{752:"a = 1",790:"b = 1",792:"c = 1",794:"for i in range(6):",
                       800:"    a += i",801:"    b += i",804:"return a+b"})
    make("route",728,{729:"experts()",746:"x = 1",748:"return x"})
    make("generator",1165,{1166:"for step in range(364):",1167:"    x = 1",1176:"    nxt = ids[step]",
                          1177:"    if 196 <= step < 208:",1178:"        for l in layers:",
                          1179:"            decode(l)",1180:"            if l.layer_idx: route()"})
    return scope, {key:scope[key].__code__ for key in SITES}


class Dummy:
    running = False
    def start(self):
        self.running = True
    def stop(self):
        self.running = False


def clocks():
    ids = read(REFERENCE/"output-1.json")["token_ids"]
    scope,codes = fixture(ids)
    for slot in (2,3,5,6):
        fake = Dummy() if slot == 6 else None
        timer = Timer(slot,codes,fake)
        witness = observer.InferenceMonitor({codes["generator"]:observer.TargetSpec("s","g","dummy")})
        with witness,timer:
            scope["generator"]()
        require(sys.monitoring.get_tool(TOOL) is None and not witness._installed,"uninstall")
        trace = dict(slot=slot,mode=diagnostic.Timer.__module__, decisions=timer.edges, tid=timer.tid,
                     sites=timer.sites, activity_span=timer.span)
        reject(validate_trace,trace,slot,ids)
        trace["mode"] = {2:"light",3:"light",5:"host",6:"activity"}[slot]
        validate_trace(trace,slot,ids)
        reject(validate_trace,trace,slot,ids[::-1])
    t = trace["sites"][str(LO)]
    t.insert(1,t[0])
    reject(validate_trace,trace,6,ids)
    t.pop(1)
    e = timer.edges
    times = [e[p-PROMPT][0] for p in range(LO-1,HI+2)]
    rows = []
    for a,b in zip(times,times[1:]):
        rows.extend([(1,a,b,0,0,1,0), (4,a+1,b,timer.tid,131,1,0),
                     (5,a+2,b,timer.tid,0,1,0), (2,a+1,b,0,8,1,2)])
        rows.extend([(2,a+1,b,0,512,1,2)]*11)
    cov,_ = device_coverage(rows,trace)
    detail = breakdown(trace,cov)
    span = e[HI-PROMPT][0]-e[LO-PROMPT][0]
    require(sum(detail["gpu_overlap_ns"].values())==sum(detail["wall_ns"].values())==span
            and sum(detail["neither_ns"].values())==0,"conservation")
    reject(device_coverage,rows[:20]+rows[21:],trace)
    reject(device_coverage,rows[15:],trace)
    return len(t), len(ids)


if __name__ == "__main__":
    require(diagnostic.Witness.__module__=="paired_observer" and diagnostic.RECORD.parent==timing_lease.RUN
            and diagnostic.RECORD.parts[-3]=="WP-0069" and diagnostic.COORD.name=="WP-0066"
            and timing_lease.COORD.name=="WP-0069","worker imports")
    c = Coverage([(2,8),(5,9),(8,10),(12,13)])
    require(c.measure(1,14)==9 and c.measure(8,12)==2 and c.measure(10,12)==0, "union")
    reject(Coverage,[(10,9)])
    reject(timing_lease.deadline,0,601*10**9,None)
    n = anchors()
    boundaries,tokens = clocks()
    subprocess.run([sys.executable,"-I","-B",HERE.parent/"WP-0067/check.py"],check=True)
    require("torch" not in sys.modules, "unexpected torch")
    print(json.dumps(dict(functions=n, steps=tokens, markers_per_step=boundaries,
                          coverage="pass", duplicate_and_missing_rows="rejected")))
