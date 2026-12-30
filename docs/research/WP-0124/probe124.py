"""Compare one immediate choice with the unmodified G and A decisions from WP-0123."""
from contextlib import contextmanager
from math import inf
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[1]/"coordination/WP-0124"
LAST = HERE.parent/"WP-0123"
sys.path[:0] = [str(HERE), str(LAST)]
import probe123 as p
from probe123 import (read, digest, need, Pieces, Receipt, unwrap, exact_bytes, ROOT, OLD, PRIOR,
                      PAGE, EOS, KEYS, copy_scores, check_attempt, check_partial, Rewind)
import layout124
from immediate124 import eligible, choose

MAX_EVENTS = 96
CASES = layout124.CASES + ("prior",)
ARMS = {c:"GIA" for c in CASES}
SCHEDULE = [[c,a] for c in CASES for a in ARMS[c]]
SLOTS, POLICIES, SUITE = len(SCHEDULE), "S", 1200
GROUPS = {"S":list(range(SLOTS))}


def completion():
    return dict(status="pass",completed=SLOTS,slots=GROUPS["S"],skipped=[])


def references():
    files = [HERE/"challenge.pdf", HERE/"truth.json", HERE/"layout124.py", HERE/"immediate124.py",
             OLD/"pair.pdf", OLD/"truth.json", OLD/"layout118.py", OLD/"policy118.py",
             OLD/"probe118.py", LAST/"watch123.py", LAST/"select123.py", LAST/"probe123.py",
             PLAN/"offline-inputs.sha256", PLAN/"plan.md"]
    return {str(f.relative_to(ROOT)):digest(f.read_bytes()) for f in files}


def configure():
    sys.path.insert(0,str(PRIOR))
    from raw113 import source
    def bind(file,count,numbers):
        return str(file.relative_to(ROOT)),digest(file.read_bytes()),count,numbers
    source.PLAN = PLAN
    source.FILES = {c:bind(HERE/"challenge.pdf",15,[i*3+k for k in (1,2,3)])
                    for i,c in enumerate(layout124.CASES)}
    source.FILES["prior"] = bind(OLD/"pair.pdf",6,[4,5,6])
    return source


def inputs():
    source = configure()
    data = read(PLAN/"rasters.json")
    pdf, rows = layout124.material()
    need(CASES==("near","far","inset_near","inset_far","offset","prior")
         and set(data)==set(CASES) and len(rows)==15 and rows==read(HERE/"truth.json")
         and pdf==(HERE/"challenge.pdf").read_bytes() and
         data["prior"]==read(PLAN.parent/"WP-0118/rasters.json")["moved"],"bound inputs")
    for c in CASES:
        name,sha,count,numbers = source.FILES[c]
        need(len(source.prompt(c))==827 and [r["page"] for r in data[c]]==numbers
             and all(r["source"]==name and r["source_sha256"]==sha for r in data[c]),"raster binding")
        if c!="prior":
            need(all(rows[n-1]["case"]==c and rows[n-1]["page"]==n for n in numbers),"truth binding")
    return data


def instant(h,raw,pieces,consumed,observed=None):
    """Recompute the first-mode decision even when only its alternative is issued."""
    def lookup(report):
        return pieces if pieces is not None else Receipt(report)
    saved = observed.get("comparison") if observed else None
    first = p.record("first",h,raw,lookup(saved["first"] if saved else observed),set())
    if pieces is not None:
        pieces.certify(h,first["decision"],first["parts"])
    if consumed or not eligible(first):
        return first
    candidate = p.alternative("G",h,first,lookup(saved["candidate"] if saved else None))
    if pieces is not None:
        pieces.certify(h,candidate["decision"],candidate["parts"])
    selected = choose(first,candidate)
    return dict(selected,comparison=dict(first=first,candidate=candidate))


class Immediate(p.Capture):
    """Consume one eligible position, including an abstention. No replay or alarm path."""
    @contextmanager
    def install(self,scope):
        need(self.stage==0 and self.prior is None and self.arm=="I","single pass")
        repeat,page = (scope[k] for k in KEYS)

        def first(x,h,n,w,allow):
            need(not self.pending and len(h)==self.n and (n,w,allow)==(35,1024,set()),"guard order")
            self.pending=True
            j=len(h)
            if j==0 and self.device=="cuda:0":
                caller=sys._getframe(1)
                need(caller.f_code.co_name=="_uocr_generate" and caller.f_locals["gen"] is h,
                     "native prompt observation")
                self.prompt_ids=list(caller.f_locals["prompt_ids"])
                del caller
            key=tuple(h[-34:])
            found = j>=34 and j-self.last.get(key,-1024)<=990
            if j>=34:
                self.last[key]=j
            self.event=None
            if found or self.next:
                need(self.remaining[0]>0,"event budget")
                self.remaining[0]-=1
                q=instant(h,copy_scores(x,self.device),self.pieces,self.arm_at is not None)
                if "comparison" in q:
                    self.arm_at=j
                self.event=dict(q,follow=self.next)
            self.next=False
            self.pair=x,h
            y=repeat(x,h,n,w,allow)
            need(y is x,"repeat identity")
            if self.event is not None:
                need(digest(copy_scores(y,self.device))==self.event["repeat"],"repeat guard")
            return y

        def second(x,h,num,m,e,t,state):
            need(self.pending and self.pair[0] is x and self.pair[1] is h and
                 (num,m,e,t)==(3,PAGE,EOS,20000),"page order")
            self.pair=None
            y=page(x,h,num,m,e,t,state)
            need(y is x,"page identity")
            ev=self.event
            if ev is not None:
                need(digest(copy_scores(y,self.device))==ev["page"],"page guard")
                ev["guard"]=dict(state)
                d=ev["decision"]
                self.next=d["native"]!=d["choice"] or p.native_lf(ev)
                if d["native"]!=d["choice"]:
                    y[ev["cut"]]=-inf
                need(digest(copy_scores(y,self.device))==ev["issued"],"issued vector")
                self.events.append(ev)
            self.pending=False
            self.n+=1
            return y

        scope.update(zip(KEYS,(first,second)))
        try:
            yield
        finally:
            scope.update(zip(KEYS,(repeat,page)))


def Capture(arm,*args,**kwargs):
    need(arm in ("G","I","A"),"arm")
    return (Immediate if arm=="I" else p.Capture)(arm,*args,**kwargs)


def verify(row,out,trace,pieces=None):
    case,arm=row
    need(row in SCHEDULE and (not trace["discarded"] or arm=="G"),"scheduled attempts")
    if arm!="I":
        return p.verify(row,out,trace,pieces)
    ids=out["token_ids"]
    need(out["case"]==case and trace["arm"]==arm and trace["calls"]==len(ids)+1 and
         trace["stage"]==0 and trace["alert"] is None and 0<trace["peak"]<=12*2**30,"single pass")
    if pieces is not None:
        need(pieces.decode(ids)==out["raw"],"decode")
    cursor,at,follow=0,None,False
    for j,choice in enumerate(ids+[EOS]):
        h=ids[:j]
        if not (follow or p.matches(h)):
            continue
        event=trace["events"][cursor]
        record=instant(h,unwrap(event["raw"]),pieces,at is not None,event)
        guard=dict(marker_cum=h.count(PAGE),scanned=j,page_len=h[::-1].index(PAGE) if PAGE in h else j)
        need(event==dict(record,follow=follow,guard=guard),"immediate decision")
        if "comparison" in record:
            at=j
        d=record["decision"]
        need(choice==d["choice"],"emission")
        follow=d["choice"]!=d["native"] or p.native_lf(record)
        cursor+=1
    need(at==trace["fork"] and cursor==len(trace["events"]),"first opportunity")
    return dict(discarded=0,positions=[e["position"] for e in trace["events"]],events=cursor,
                extra_prefills=0,extra_decode=0)


def retain(directory,slot,row,out,trace,inputs,pieces):
    from raw113 import source
    from audit import publish
    try:
        out["parsed"]=source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"]=None
    h=publish(directory/f"output-{slot}.json",out)
    obs=publish(directory/f"scores-{slot}.json",trace)
    source.validate(out,row[0],inputs)
    return h,obs,verify(row,out,trace,pieces)
