"""Request-local decisions for an isolated native watch and horizontal retry. All arms use untouched native guards."""
from contextlib import contextmanager
from pathlib import Path
from math import inf,isfinite
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = ROOT/"docs/coordination/WP-0123"
OLD = HERE.parent/"WP-0118"
WIDE = HERE.parent/"WP-0119"
PREV = HERE.parent/"WP-0122"
sys.path[:0] = [str(HERE),str(PREV),str(WIDE),str(OLD)]
import probe118 as b
from probe118 import (digest, read, need, scores, unwrap, PAGE, EOS, N, KEYS,
                      PRIOR, matches, copy_scores, mask, mandatory)
from select123 import select
from watch123 import native as native_lf, watch, retry, success
import layout122
BLOCK = 128828
MAX_EVENTS = 80
CASES = ("prior",)+layout122.CASES
ARMS = {c:("FTGA" if c.endswith("near") else "FRA") for c in layout122.CASES}
SCHEDULE = [[c,a] for c,arms in ARMS.items() for a in arms]
SLOTS, POLICIES, SUITE = len(SCHEDULE),"S",1200
GROUPS = {"S":list(range(SLOTS))}


def completion():
    return dict(status="pass",completed=SLOTS,slots=GROUPS["S"],skipped=[])


def references():
    files = [PREV/"challenge.pdf",PREV/"truth.json",OLD/"pair.pdf",OLD/"truth.json",
             OLD/"policy118.py",OLD/"probe118.py",WIDE/"bytes119.py",PREV/"byte122.py",
             PREV/"layout122.py",HERE/"watch123.py",HERE/"select123.py",PLAN/"offline-inputs.sha256"]
    return {str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files}


def configure():
    sys.path.insert(0,str(PRIOR))
    from raw113 import source
    def details(folder,name,n,pages):
        pdf=folder/name
        return str(pdf.relative_to(ROOT)),digest(pdf.read_bytes()),n,pages
    source.PLAN = PLAN
    source.FILES = dict(prior=details(OLD,"pair.pdf",6,[4,5,6]))
    for i,c in enumerate(layout122.CASES):
        source.FILES[c]=details(PREV,"challenge.pdf",12,[3*i+j for j in (1,2,3)])
    return source


def inputs():
    source = configure()
    data = read(PLAN/"rasters.json")
    prev = read(ROOT/"docs/coordination/WP-0118/rasters.json")
    pdf,rows = layout122.material()
    need((PREV/"challenge.pdf").read_bytes()==pdf and read(PREV/"truth.json")==rows and
         data["prior"]==prev["moved"] and len(data)==len(set(CASES))==5 and
         set(CASES)==set(data) and len(rows)==12,"input bindings")
    for c in CASES:
        need(len(source.prompt(c))==827 and [r["page"] for r in data[c]]==source.FILES[c][3] and
             all(r["source"]==source.FILES[c][0] and r["source_sha256"]==source.FILES[c][1]
                 for r in data[c]),"input identity")
        if c!="prior":
            need(all(rows[i-1]["page"]==i and rows[i-1]["case"]==c for i in source.FILES[c][3]),
                 "page identity")
    return data


# Invert the pinned ByteLevel alphabet. Added tokens are never raw evidence.
DISPLAY = [*range(33,127),*range(161,173),*range(174,256)]
HIDDEN = [k for k in range(256) if k not in DISPLAY]
BYTE = {chr(k):k for k in DISPLAY} | {chr(256+j):k for j,k in enumerate(HIDDEN)}


def exact_bytes(part):
    if part is None:
        return None
    data=bytes(BYTE[c] for c in part)
    need(bool(data),"empty spelling")
    return data


class Pieces(b.Pieces):
    def __init__(self,path):
        super().__init__(path)
        self.added=set(self.tok.get_added_tokens_decoder())

    def spelling(self,k):
        if k in self.added:
            return None
        raw=self.tok.id_to_token(k)
        if raw is not None:
            need(self.tok.token_to_id(raw)==k and
                 exact_bytes(raw).decode(errors="replace")==self.decode([k]),"ByteLevel identity")
        return raw

    def certify(self,ids,decision,table):
        super().certify(ids,decision,table)
        if decision["choice"]!=decision["native"]:
            need(self.decode(ids).endswith(",") and "\ufffd" not in self.decode(ids),
                 "unaltered closed header")


class Receipt:
    def __init__(self,e):
        self.event=e

    def __call__(self,k):
        return self.event["parts"][str(k)]

    def spelling(self,k):
        return self.event["spellings"][str(k)]


def record(mode,h,raw,piece,used):
    if mode in ("A","B"):
        return dict(b.transition(mode,h,raw,piece,used),spellings={})
    vec = scores(raw)
    need(all(map(isfinite,vec)),"nonfinite")
    seen = matches(h)
    blocked = sorted({h[i] for i in seen})
    force,denied = mandatory(h)
    mid = mask(raw,blocked)
    native = mask(mid,denied,force)
    parts = {}
    def lookup(k):
        if str(k) not in parts:
            parts[str(k)] = piece(k)
        return parts[str(k)]
    spellings={}
    def exact(k):
        if str(k) not in spellings:
            spellings[str(k)]=piece.spelling(k)
        data=exact_bytes(spellings[str(k)])
        if data is not None:
            decoded=data.decode(errors="replace")
            need((None if "\ufffd" in decoded else decoded)==lookup(k),"piece and bytes")
        return data
    d = select(mode,h.copy(),vec,lookup,exact)
    need(d["free"]==b.winner(mask(raw,denied,force)) and d["native"]==b.winner(native)
         and d["blocked"]==blocked,"native argmax and guard")
    choice = d["choice"]
    cut = []
    if choice!=d["native"]:
        need(force is None and d["free"] in blocked and d["free"]==223 and
             choice not in blocked+denied,"unbanned")
        cut = [k for k,v in enumerate(scores(native)) if v>vec[choice] or v==vec[choice] and k<choice]
        need(len(cut)+1==d["rank"] and all(lookup(k) is not None for k in [choice]+d["witness"]),
             "survivor certificate")
    issued = mask(native,cut)
    need(b.winner(issued)==choice,"selection")
    return dict(position=len(h),prefix=b.prefix_hash(h),earlier=seen,decision=d,parts=parts,
                repeat=digest(mid),page=digest(native),issued=digest(issued),cut=cut,
                displaced=d["free"] in blocked,raw=b.wrap(raw),spellings=spellings)


def restart(h,e):
    d=e["decision"]
    return (mandatory(h)[0] is None and not d["blocked"] and
            d["free"]==d["native"]==d["choice"]==BLOCK)


def mode_for(arm,stage,j,fork):
    if arm=="A":
        return arm
    need(arm in ("F","T","G","R") and stage in (0,1,2),"stage")
    return retry(arm) if stage==1 and j==fork else "first"


def agreement(branch,prior):
    return all(branch[k]==prior[k] for k in ("prefix","raw","repeat","page","guard","earlier"))


def alternative(arm,h,first,pieces):
    # Reuse only the unedited fork vector and the actual prefix.
    q = record(retry(arm),h,unwrap(first["raw"]),pieces,set())
    need(all(q[k]==first[k] for k in ("prefix","raw","repeat","page")),"candidate source")
    return q


def distinct(arm,candidate,first):
    # A leading horizontal choice may already satisfy a horizontal retry.
    return success(arm,candidate) and candidate["decision"]["choice"]!=first["decision"]["choice"]


class Rewind(Exception):
    """Caught only by the enclosing private request, after the native cleanup."""


class Capture:
    def __init__(self,arm,pieces,remaining,prior=None,stage=0,device="cuda:0"):
        self.arm,self.pieces,self.remaining,self.device=arm,pieces,remaining,device
        self.prior,self.stage=prior,stage
        self.fork = prior["fork"] if prior is not None else None
        self.last,self.used,self.events = {},set(),[]
        self.n = 0
        self.pending=self.next=False
        self.arm_at=None
        self.alert=None
        self.canceled=None

    @contextmanager
    def install(self,scope):
        repeat,page = (scope[k] for k in KEYS)
        def first(x,h,n,w,allow):
            need(not self.pending and len(h)==self.n and (n,w,allow)==(35,1024,set()),"guard order")
            self.pending=True
            j = len(h)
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
            if self.prior is not None and j<=self.fork:
                need(h==self.prior["ids"][:j],"replay drift")
            self.event=None
            if found or self.next:
                need(self.remaining[0]>0,"event budget")
                self.remaining[0]-=1
                q = record(mode_for(self.arm,self.stage,j,self.fork),h,copy_scores(x,self.device),
                           self.pieces,self.used)
                self.pieces.certify(h,q["decision"],q["parts"])
                self.event=dict(q,follow=self.next)
            self.next=False
            self.pair=x,h
            y=repeat(x,h,n,w,allow)
            need(y is x,"repeat identity")
            if self.event is not None:
                need(digest(copy_scores(y,self.device))==self.event["repeat"],"repeat guard")
            return y

        def second(x,h,p,m,e,t,state):
            need(self.pending and self.pair[0] is x and self.pair[1] is h and
                 (p,m,e,t)==(3,PAGE,EOS,20000),"page order")
            self.pair=None
            y=page(x,h,p,m,e,t,state)
            need(y is x,"page identity")
            ev=self.event
            abort=False
            if ev is not None:
                need(digest(copy_scores(y,self.device))==ev["page"],"page guard")
                j=len(h)
                ev["guard"]=dict(state)
                d=ev["decision"]
                if self.prior is not None and j<=self.fork:
                    expected=self.prior["events"][len(self.events)]
                    need(agreement(ev,expected),"replayed event")
                    if j==self.fork and self.stage==1:
                        need(success(self.arm,ev) and
                             d==self.prior["alert"]["candidate"]["decision"],"retry candidate")
                    else:
                        need(ev==expected,"replay path")
                if self.arm!="A" and self.stage<2 and self.arm_at is None:
                    if (self.stage==0 and watch(self.arm,ev)) or (self.stage==1 and j==self.fork):
                        self.arm_at=j
                if self.arm_at is not None and j==self.arm_at+1 and restart(h,ev):
                    candidate=None
                    if self.stage==0:
                        candidate=alternative(self.arm,h[:-1],self.events[-1],self.pieces)
                        self.pieces.certify(h[:-1],candidate["decision"],candidate["parts"])
                    abort=self.stage==1 or distinct(self.arm,candidate,self.events[-1])
                    self.alert=dict(at=j,candidate=candidate,cancel=abort)
                # Passive observation does not change masks or authorize a retry.
                self.next=d["native"]!=d["choice"] or native_lf(ev)
                if d["native"]!=d["choice"]:
                    if self.arm=="A":
                        y[223]=scores(unwrap(ev["raw"]))[223]
                    else:
                        y[ev["cut"]]=-inf
                need(digest(copy_scores(y,self.device))==ev["issued"],"actual edit")
                self.events.append(ev)
            self.pending=False
            self.n+=1
            if abort:
                self.canceled=h.copy()
                raise Rewind()
            return y
        scope.update(zip(KEYS,(first,second)))
        try:
            yield
        finally:
            scope.update(zip(KEYS,(repeat,page)))

    def snapshot(self):
        need(not self.pending,"unfinished guard")
        return dict(stage=self.stage,events=self.events,calls=self.n,fork=self.arm_at,alert=self.alert)

def check_partial(q,case):
    from raw113 import source
    w = q["witness"]
    n = len(q["ids"])
    need(w["returned"]==0 and w["eos"]==1 and not w["tripwire"] and w["bail"]==0
         and all(w[k]==n+1 for k in ("forwards","ngram","page","layout"))
         and w["prompt_ids"]==source.prompt(case) and w["prefill_layout"]==source.layout(case)
         and w["prefill_ids"]==list(range(12)) and w["prefill_ok"] and w["decode_positions_ok"]
         and w["decode_positions_checked"]==12*n and source.path_of(w)=="triton"
         and w["layers"]==dict(decode=[n]*12,coords=[n+1]*12,indexer=[n+1]*12,
                               scores=[n+1]*12,attend=[n]*12),"discarded call witness")


def check_attempt(arm,hist,q,first,pieces,canceled):
    stage=q["stage"]
    need(q["calls"]==len(hist)+1,"all calls")
    cursor=0
    armed=alert=None
    used=set()
    follow=False
    pivot=first["fork"] if first else None
    for j in range(len(hist)+1):
        h = hist[:j]
        if not (follow or matches(h)):
            continue
        ev = q["events"][cursor]
        lookup = pieces if pieces is not None else Receipt(ev)
        mode=mode_for(arm,stage,j,pivot)
        check=record(mode,h,unwrap(ev["raw"]),lookup,used)
        guard = dict(marker_cum=h.count(PAGE),scanned=j,
                     page_len=h[::-1].index(PAGE) if PAGE in h else j)
        need(ev==dict(check,follow=follow,guard=guard),"actual decision")
        if pieces is not None:
            pieces.certify(h,ev["decision"],ev["parts"])
        if first is not None and j<=pivot:
            orig=first["events"][cursor]
            need(agreement(ev,orig),"same decision evidence")
            if stage==1 and j==pivot:
                need(ev["decision"]==first["alert"]["candidate"]["decision"]
                     and success(arm,ev),"second choice mismatch")
            else:
                need(ev==orig,"replay disagreement")
        d=ev["decision"]
        if arm!="A" and stage<2 and armed is None:
            if (stage==0 and watch(arm,ev)) or (stage==1 and j==pivot):
                armed=j
        if armed is not None and j==armed+1 and restart(h,ev):
            candidate=None
            if stage==0:
                lookup=pieces if pieces is not None else Receipt(q["alert"]["candidate"])
                candidate=alternative(arm,h[:-1],q["events"][cursor-1],lookup)
                if pieces is not None:
                    pieces.certify(h[:-1],candidate["decision"],candidate["parts"])
            cancel=stage==1 or distinct(arm,candidate,q["events"][cursor-1])
            alert=dict(at=j,candidate=candidate,cancel=cancel)
            need(not cancel or j==len(hist),"late cancellation")
        observed = hist[j] if j<len(hist) else BLOCK if canceled else EOS
        need(d["choice"]==observed,"wrong emitted or stopped ID")
        cursor+=1
        follow=d["choice"]!=d["native"] or native_lf(ev)
    need(cursor==len(q["events"]) and armed==q["fork"] and q["alert"]==alert and
         bool(alert and alert["cancel"])==canceled,"alarm audit")
    if first:
        need(hist[:pivot]==first["ids"][:pivot] and len(hist)>pivot,"replayed history")
        if stage==2:
            need(hist[:pivot+2]==first["ids"]+[BLOCK] and
                 q["events"][:len(first["events"])]==first["events"],"fallback drift")


def verify(row,out,trace,pieces=None):
    case,arm=row
    ids=out["token_ids"]
    need(out["case"]==case and trace["arm"]==arm and trace["calls"]==len(ids)+1,"case/arm")
    if pieces is not None:
        need(pieces.decode(ids)==out["raw"],"decode")
    discarded=trace["discarded"]
    need(len(discarded)<=2 and (arm in ("F","T","G","R") or not discarded),"attempt limit")
    for i,q in enumerate(discarded+[trace]):
        canceled=i<len(discarded)
        need(q["stage"]==i and 0<q["peak"]<=12*2**30,"attempt linkage")
        h=q["ids"] if canceled else ids
        check_attempt(arm,h,q,discarded[0] if i else None,pieces,canceled)
        if canceled:
            check_partial(q,case)
            need(q["witness"]["router"]==out["witness"]["router"] and q["rasters"]==out["rasters"],
                 "request mismatch")
    return dict(discarded=len(discarded),positions=[e["position"] for e in trace["events"]],
                events=sum(len(q["events"]) for q in discarded+[trace]),
                extra_prefills=len(discarded),extra_decode=sum(len(q["ids"]) for q in discarded))


def retain(directory,slot,row,out,trace,inputs,pieces):
    from raw113 import source
    from audit import publish
    try:
        out["parsed"] = source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"] = None
    h=publish(directory/f"output-{slot}.json",out)
    obs=publish(directory/f"scores-{slot}.json",trace)
    source.validate(out,row[0],inputs)
    return h,obs,verify(row,out,trace,pieces)
