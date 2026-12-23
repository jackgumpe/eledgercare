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
    require(history.TOOL!=observer.TOOL_ID and page_worker.RECORD.parts[-3]=="WP-0085"
            and page_worker.COORD.name=="WP-0066" and page_lease.COORD.name=="WP-0085","paths")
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
    for slot in range(1,65):
        case,arm = s.SCHEDULE[slot]
        with history.Clock(codes) as timer:
            scope["prepare"]()
            scope["gen"](ids+[1])
        n = len(ids)
        builds = s.refresh(827,n)
        layers = [dict(layer=i,calls=n,builds=len(builds),hits=n-len(builds),positions=builds,
                       block_vectors=n) for i in range(12)] if arm=="B" else []
        t = dict(case=case,arm=arm,slot=slot,choices=timer.choices,prefill=timer.prefill,
                 reset=True,restored=True,native_prefill=True,skip=arm=="B",layers=layers)
        s.check_trace(t,slot,ids)
        reject(s.check_trace,dict(t,skip=arm!="B"),slot,ids)
        reject(s.check_trace,dict(t,choices=timer.choices[:-1]),slot,ids)
        reject(s.check_trace,dict(t,reset=False),slot,ids)
    require(sys.monitoring.get_tool(history.TOOL) is None,"clock leak")


def inputs():
    s.sources()
    rasters = read(s.PLAN/"rasters.json")
    pages = read(fixture.TRUTH)
    require(len({p["label"] for p in pages})==12 and len(pages)==12,"labels")
    all_rows = [r for c in s.CASES for r in rasters[c]]
    require(len({r["rgb_sha256"] for r in all_rows})==12,"identical pages")
    for i,(p,r) in enumerate(zip(pages,all_rows,strict=True)):
        require(r["source_sha256"]==s.PDF_HASH and p["case"]==s.CASES[i//3]
                and r["page"]==p["page"]==i+1 and r["points"]==[p["width"],p["height"]]
                and (r["width"],r["height"])==((2550,3301) if i<6 else (3301,5100))
                and r["dpi"]==300 and len(p["lines"])==(4 if i//3%2==0 else 24),"page layout")
    rows = [dict(source_page=p["page"],output=dict(text=" ".join(q[0] for q in p["lines"]))) for p in pages]
    doc = grading.assemble([rows[i:i+3] for i in range(0,12,3)],["seal"]*4)
    score = grading.accuracy(doc)
    require(score["edits"]==0 and score["exact_pages"]==12 and score["all_identified"] and
            all(t["ids_in_order"] and t["normalized_lines"]==t["source_lines"] for t in score["pages"]),
            "fixture scoring")
    reject(grading.assemble,[rows[:3]]*4,["seal"]*4)
    rows[3]["output"] = rows[2]["output"]
    dup = grading.accuracy(doc)
    require(not dup["all_identified"] and not dup["pages"][3]["ids_in_order"] and dup["edits"]>0,"duplicate")
    rows[3]["output"] = dict(text="")
    require(not grading.accuracy(doc)["all_identified"],"empty")
    require(grading.distance(["ab","c"],["a","c","d"])==2,"word edits")
    print("12 independent pages,",score["words"],"reference words")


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
    require(len(s.SCHEDULE)==65 and s.REQUEST==("AB","BA","BA","AB")*2,"schedule")
    def run(a,b):
        return s.decide(s.REQUEST,[int((a if arm=="A" else b)*1e9) for p in s.REQUEST for arm in p])
    require(run(400,380)["advance"] and run(380,400)["slowdown"] and not run(400,400)["advance"],
            "document time")
    require(run(140,136)["advance"] and run(60,61)["slowdown"] and not run(20,20)["advance"],
            "mixed windows")
    reject(s.decide,s.REQUEST,[1]*15)
    reject(s.decide,s.REQUEST,[4801*10**9]*16)
    page_lease.deadline(0,400*10**9,299*10**9)
    reject(page_lease.deadline,0,400*10**9,1)
    reject(page_lease.deadline,0,4801*10**9,4800*10**9)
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
    print("PDF text, bounds and 13 render hashes matched")


if __name__=="__main__":
    bodies()
    traces()
    inputs()
    sampler()
    timings()
    print("64 timed slot fixtures, both arms, clock loss, duplicates and deadline tests passed")
    if sys.argv[1:]==["--render"]:
        render()
