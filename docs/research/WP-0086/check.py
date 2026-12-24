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
import series as s
import chronology as history
import grading
import fixture
from headings import visible_page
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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0086"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0086","paths")
    codes = dict(gen=gen,prepare=found["_uocr_build_inputs"])
    history.Clock(codes)
    starts = [i for _,i in dis.findlinestarts(codes["prepare"])]
    require(starts.count(540)==starts.count(580)==1,"build anchors")


def traces():
    scope = {}
    exec("def prepare():\n"+"\n"*538+"    a=2\n"+"\n"*39+"    return a",scope)
    exec("def gen(ids):\n"+"\n"*1174+"    for step,nxt in enumerate(ids):\n        a=nxt",scope)
    codes = {k:scope[k].__code__ for k in ("gen","prepare")}
    ids = [s.PAGE,2,3,4]*3
    for slot in range(1,s.SLOTS):
        case,arm = s.SCHEDULE[slot]
        with history.Clock(codes) as timer:
            scope["prepare"]()
            scope["gen"](ids+[1])
        n = len(ids)
        builds = s.refresh(827,n)
        layers = [dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),positions=builds,
                       block_vectors=n) for i in range(12)] if arm in "BR" else []
        t = dict(case=case,arm=arm,slot=slot,choices=timer.choices,prefill=timer.prefill,
                 reset=True,restored=True,native_prefill=True,skip=arm in "BE",layers=layers,
                 reuse=arm in "BR",binding=[arm,arm])
        s.check_trace(t,slot,ids)
        reject(s.check_trace,dict(t,skip=arm not in "BE"),slot,ids)
        reject(s.check_trace,dict(t,binding=["E","B"]),slot,ids)
        reject(s.check_trace,dict(t,reuse=arm not in "BR"),slot,ids)
        reject(s.check_trace,dict(t,choices=timer.choices[:-1]),slot,ids)
        reject(s.check_trace,dict(t,reset=False),slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")


def inputs():
    s.sources()
    rasters = read(s.PLAN/"rasters.json")
    pages = read(fixture.TRUTH)
    require(len({p["label"] for p in pages})==48 and len(pages)==48,"labels")
    all_rows = [r for c in s.CASES for r in rasters[c]]
    require(len({r["rgb_sha256"] for r in all_rows})==48,"identical pages")
    for i,(p,r) in enumerate(zip(pages,all_rows,strict=True)):
        require(r["source_sha256"]==s.PDF_HASH and p["case"]==s.CASES[i//3]
                and r["page"]==p["page"]==i+1 and r["points"]==[p["width"],p["height"]]
                and (r["width"],r["height"])==((2550,3301) if p["case"] not in fixture.LARGE else (3301,5100))
                and r["dpi"]==300 and len(p["lines"])==(46 if i//3==1 else 4 if p["case"] in fixture.LARGE else 3),"page layout")
    rows = [dict(source_page=p["page"],output=dict(text=" ".join(q[0] for q in p["lines"]))) for p in pages]
    doc = grading.assemble([rows[i:i+3] for i in range(0,48,3)],["seal"]*16)
    score = grading.accuracy(doc)
    require(score["edits"]==0 and score["exact_pages"]==48 and score["all_identified"] and
            all(t["ids_in_order"] and t["normalized_lines"]==t["source_lines"] for t in score["pages"]),
            "fixture scoring")
    reject(grading.assemble,[rows[:3]]*16,["seal"]*16)
    require(grading.coverage(score) and all(t["literal"] for t in score["pages"]),"truth")
    require(len(set(n for t in score["pages"] for n in t["expected_ids"]))==111,"order numbers")
    text = rows[3]["output"]["text"]
    for mutated in (text.replace("Order 200","Order 299"),text.replace(pages[3]["lines"][1][0],""),
                    text.replace(pages[3]["lines"][2][0],""),text.replace("Order 201","Order 200"),
                    text.replace("paper cups","paper bags"),text.replace("Boston","London"),
                    text.replace(pages[3]["lines"][1][0],pages[3]["lines"][3][0]),
                    "99 "+text):
        rows[3]["output"] = dict(text=mutated)
        check = grading.accuracy(doc)
        require(not grading.coverage(check) and check["edits"]>0,"altered order accepted")
    swapped = list(rows)
    swapped[1],swapped[3] = swapped[3],swapped[1]
    reject(grading.assemble,[swapped[i:i+3] for i in range(0,48,3)],["seal"]*16)
    scoring(score)
    rows[3]["output"] = rows[2]["output"]
    dup = grading.accuracy(doc)
    require(not dup["all_identified"] and not dup["pages"][3]["ids_in_order"] and dup["edits"]>0,"duplicate")
    rows[3]["output"] = dict(text="")
    require(not grading.accuracy(doc)["all_identified"],"empty")
    require(grading.distance(["ab","c"],["a","c","d"])==2,"word edits")
    print("48 independent pages,",score["words"],"reference words")


def scoring(good):
    docs = [dict(arm=a,ns=(400 if a!="B" else 375)*10**9) for a in s.DOCUMENTS]
    pages = [None]+[dict(mode=a,case=c,tokens=2100 if c==fixture.DENSE else 250,
                        elapsed_ns=(101 if a!="B" else 96)*10**9) for c,a in s.SCHEDULE[1:]]
    require(all(v["across_all"] for v in report.score(pages,docs,good)["contrasts"].values()),"sixteen windows")
    reject(report.score,pages[:-1],docs,good)
    reject(report.score,pages,docs[:-1],good)
    require(all(not v["document_pass"] for v in
                report.score(pages,docs,dict(good,edits=1))["contrasts"].values()),"truth failure")
    pages[1]["mode"]="E"
    reject(report.score,pages,docs,good)
    pages[1]["mode"]="A"
    for row in pages[2::16]:
        row["tokens"]=2099
    outcome=report.score(pages,docs,good)
    require(not outcome["targets"] and all(v["document_pass"] and not v["dense_pass"] and
            not v["across_all"] for v in outcome["contrasts"].values()),"missed length")
    pages[1]["elapsed_ns"]=361*10**9
    reject(report.score,pages,docs,good)


def headings():
    pts = [612,792]
    x = "<PAGE><BLOCK>title<LEVEL1>[1,2,30,40]<FORK>Lot 334 and LEVEL1"
    for level in ("<LEVEL1>","<LEVEL2>",""):
        r = visible_page(x.replace("<LEVEL1>",level),pts)
        require(r["text"]=="Lot 334 and LEVEL1" and len(r["spans"])==1,"customer digits")
    require(visible_page(x.replace("334","00334."),pts)["text"]=="Lot 00334. and LEVEL1","leading zeros")
    for y in (x.replace("LEVEL1","LEVELX"),x.replace(",30",""),x.replace("30","1001"),
              x+"<FORK>",x+"<LEVEL3>",x.replace("1,2,30","31,2,30"),x.replace("title","text"),
              x.split("<FORK>")[0]+"<FORK>",x+x,x.replace("title","title<LEVEL1>")):
        reject(visible_page,y,pts)
    # All historical title failures and their neighbors. Never use this to amend the primary.
    old = HERE.parent/"WP-0085"
    ref = read(old/"truth.json")
    for slot in range(1,65):
        row = read(old/"evidence"/f"output-{slot}.json")
        for raw,src in zip(row["raw"].split("<PAGE>")[1:],row["rasters"],strict=True):
            r = visible_page("<PAGE>"+raw,src["points"])
            require(r["text"]==" ".join(l[0] for l in ref[src["page"]-1]["lines"]),"title archive")
    warm = read(HERE.parent/"WP-0067/evidence/output-0.json")
    require(visible_page(warm["raw"],warm["raster"]["points"])==warm["page"],"warm")
    print("192 archived pages and warm control reproduced, malformed headings rejected")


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
    require(len(s.SCHEDULE)==769 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    def run(a,b):
        return s.decide(s.REQUEST,[int((a if arm=="A" else b)*1e9) for p in s.REQUEST for arm in p])
    require(run(400,380)["advance"] and run(380,400)["slowdown"] and not run(400,400)["advance"],
            "document time")
    require(run(140,136)["advance"] and run(60,61)["slowdown"] and not run(20,20)["advance"],
            "mixed windows")
    reject(s.decide,s.REQUEST,[1]*15)
    reject(s.decide,s.REQUEST,[22801*10**9]*16)
    page_lease.deadline(0,400*10**9,299*10**9)
    reject(page_lease.deadline,0,400*10**9,1)
    reject(page_lease.deadline,0,22801*10**9,4800*10**9)
    reject(page_lease.check_disk,14*2**30,0,True)
    reject(page_lease.check_disk,16*2**30,64*2**20+1,False)


def render():
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    import pypdfium2 as pdfium
    from contextlib import closing
    with pdfium.PdfDocument(fixture.DOC.read_bytes()) as doc:
        for i,p in enumerate(read(fixture.TRUTH)):
            with closing(doc[i]) as page, closing(page.get_textpage()) as text:
                require(grading.words(text.get_text_bounded())==grading.words(
                    " ".join(q[0] for q in p["lines"])),"PDF text")
                for j in range(text.count_chars()):
                    l,b,r,t = text.get_charbox(j)
                    require(l>=0 and b>=0 and r<=p["width"] and t<=p["height"],"clipped glyph")
    for k in s.FILES:
        images,rs = s.render(k)
        require(rs==read(s.PLAN/"rasters.json")[k],"renderer")
        for image in images:
            image.close()
    print("PDF text, bounds and 49 render hashes matched")


if __name__=="__main__":
    bodies()
    traces()
    headings()
    component_checks("--torch-cpu" in sys.argv)
    inputs()
    sampler()
    timings()
    print("768 timed slot fixtures, four arms, clock loss, duplicates and deadline tests passed")
    if "--render" in sys.argv:
        render()
