"""Two single-pass branches. Route the pair at the first continuation of I."""
from contextlib import contextmanager
from math import inf
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[1]/"coordination/WP-0126"
LAST = HERE.parent/"WP-0123"
BASE = HERE.parent/"WP-0124"
PREDICTOR = HERE.parent/"WP-0125"
sys.path[:0] = [str(HERE), str(BASE), str(LAST), str(PREDICTOR)]
import probe123 as p
from probe123 import (read, digest, need, Pieces, Receipt, unwrap, exact_bytes, ROOT, OLD, PRIOR,
                      PAGE, EOS, KEYS, copy_scores)
import layout126
import probe124 as baseline
from predict125 import decide

MAX_EVENTS = 96
CASES = layout126.CASES + ("prior",)
ARMS = {c:"LIA" for c in CASES}
SCHEDULE = [[c,a] for c in CASES for a in ARMS[c]]
SLOTS, POLICIES, SUITE = len(SCHEDULE), "S", 1200
GROUPS = {"S":list(range(SLOTS))}


def completion():
    return dict(status="pass",completed=SLOTS,slots=GROUPS["S"],skipped=[])


def references():
    files = [HERE/"challenge.pdf", HERE/"truth.json", HERE/"layout126.py", BASE/"immediate124.py",
             BASE/"probe124.py", PREDICTOR/"predict125.py",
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
                    for i,c in enumerate(layout126.CASES)}
    source.FILES["prior"] = bind(OLD/"pair.pdf",6,[4,5,6])
    return source


def inputs():
    source = configure()
    data = read(PLAN/"rasters.json")
    pdf, rows = layout126.material()
    need(CASES==("y404","y424","y444","y464","offset","prior")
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


def instant(arm,h,raw,pieces,consumed,observed=None):
    """Identical candidate calculation. L always issues the first-mode decision."""
    need(arm in ("I","L"),"pair arm")
    result = baseline.instant(h,raw,pieces,consumed,observed)
    if arm=="L" and "comparison" in result:
        comp=result["comparison"]
        return dict(comp["first"],comparison=comp)
    return result


class Immediate(p.Capture):
    """Consume one eligible position, including an abstention. No replay or alarm path."""
    view = selection = left = None

    @contextmanager
    def install(self,scope):
        need(self.stage==0 and self.prior is None and self.arm in ("L","I"),"single pass")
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
                q=instant(self.arm,h,copy_scores(x,self.device),self.pieces,self.arm_at is not None)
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
                if self.arm_at is not None and len(h)==self.arm_at+1:
                    # Record while the second continuation is still undecoded.
                    need(self.view is None,"duplicate view")
                    self.view=view(h,self.events,self.arm_at)
                    if self.arm=="I":
                        self.selection=route(self.left,self.view)
            self.pending=False
            self.n+=1
            return y

        scope.update(zip(KEYS,(first,second)))
        try:
            yield
        finally:
            scope.update(zip(KEYS,(repeat,page)))


def Capture(arm,*args,**kwargs):
    need(arm in ("L","I","A"),"arm")
    return (Immediate if arm!="A" else p.Capture)(arm,*args,**kwargs)


def verify(row,out,trace,pieces=None):
    case,arm=row
    need(row in SCHEDULE and not trace["discarded"],"scheduled attempts")
    if arm=="A":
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
        record=instant(arm,h,unwrap(event["raw"]),pieces,at is not None,event)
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


def view(h,events,j):
    """Copy only the first j+1 IDs and events through the logits at j+1."""
    pair=[e for e in events if e["position"]<=j+1]
    need(len(h)>=j+1 and len(pair)>=2,"missing continuation")
    a,b=pair[-2:]
    need(a["position"]==j and b["position"]==j+1 and b["follow"] and
         a["prefix"]==p.b.prefix_hash(h[:j]) and a["decision"]["choice"]==h[j]
         and b["prefix"]==p.b.prefix_hash(h[:j+1]),"prefix linkage")
    return h[:j+1],pair


def continuation(h,e):
    """Rebuild the two native guards on the branch's own history."""
    d=e["decision"]
    force,denied=p.mandatory(h)
    if force is not None or d["blocked"] or d["choice"]!=d["native"]:
        return None
    raw=unwrap(e["raw"])
    masked=p.mask(raw,denied)
    need(digest(raw)==e["repeat"] and digest(masked)==e["page"]==e["issued"]
         and d["choice"]==d["free"]==p.b.winner(masked),"next masks")
    # Preserve the WP-0121 control barrier, except for the restart under test.
    if d["choice"] in (0,EOS,PAGE,128829):
        return None
    return p.scores(masked)


def route(left,right):
    """Called inside the second native guard. Neither text nor grades are inputs."""
    if left is None or right is None:
        need(left is right,"unpaired eligibility")
        return dict(j=None,pick="I",soft="I",reason="no_fork")
    (x,a),(y,b)=left,right
    l,i=a[-2],b[-2]
    j=l["position"]
    need(len(x)==len(y)==j+1 and x[:j]==y[:j] and a[:-2]==b[:-2]
         and p.agreement(l,i) and l["comparison"]==i["comparison"] and
         l["follow"]==i["follow"],"unpaired opportunity")
    first,other=(l["comparison"][k] for k in ("first","candidate"))
    selected=baseline.choose(first,other)
    need(l["decision"]==first["decision"] and i["decision"]==selected["decision"]
         and l["decision"]["choice"]==x[j] and i["decision"]["choice"]==y[j],"branch roles")
    def keep(reason):
        return dict(j=j,pick="I",soft="I",reason=reason)
    if x[j]==y[j]:
        return keep("same")
    piece=i["parts"][str(y[j])]
    if x[j]!=201 or l["parts"].get("201")!="\n" or not piece or piece.strip(" \t"):
        return keep("unsupported")
    u,v=continuation(x,a[-1]),continuation(y,b[-1])
    if u is None or v is None:
        return keep("protected")
    scores=p.scores(unwrap(first["raw"]))
    zl,zi=scores[x[j]],scores[y[j]]
    return dict(j=j,z_l=zl,z_i=zi,**decide(zl,zi,u,v))


def bind(selection,l,i):
    """Route each predicted output by the digest of one complete private return."""
    outputs=dict(L=l,I=i)
    return dict(selection,selected=outputs[selection["pick"]],soft_selected=outputs[selection["soft"]])
