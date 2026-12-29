"""Causal decision instrumentation and offline receipt replay. Never supply a reference to a selector."""
from contextlib import contextmanager
import json
from math import inf, isfinite
from pathlib import Path
from struct import pack, unpack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = ROOT/"docs/coordination/WP-0118"
OLD = HERE.parent/"WP-0114"
sys.path[:0] = [str(HERE),str(OLD)]
from rules114 import N, PAGE, EOS, PRIOR, digest, need, prefix_hash, wrap, unwrap
from policy118 import decide

CASES = ("w62","aligned","moved")
SCHEDULE = [[c,a] for c in CASES for a in "SAB"]
SLOTS, POLICIES, SUITE = len(SCHEDULE), "S", 1200
GROUPS = {"S":list(range(SLOTS))}
SOURCE = OLD/"evidence/output-w62.json"
FIRST = OLD/"evidence/scores-w62.json"
TOKENIZER = "c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"
KEYS = ("_uocr_no_repeat_ngram","_uocr_page_count_guard")
MAX_EVENTS = 48  # whole series, in addition to the byte and resource guards


def read(path):
    return json.loads(path.read_bytes())


def references():
    files = [SOURCE,FIRST,HERE/"pair.pdf",HERE/"truth.json",PLAN/"rasters.json"]
    return {str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files}


def configure():
    """Give the private reader its own three cases. Leave warm and long-register controls untouched."""
    sys.path.insert(0,str(PRIOR))
    from raw113 import source
    import register113 as reg
    from layout118 import material
    pdf, rows = material()
    need(pdf==(HERE/"pair.pdf").read_bytes() and rows==read(HERE/"truth.json"),"synthetic pair")
    metadata = (str((HERE/"pair.pdf").relative_to(ROOT)),digest(pdf),6)
    source.PLAN, source.FILES = PLAN, dict(w62=reg.reader.FILES["w62"],
        aligned=metadata+([1,2,3],), moved=metadata+([4,5,6],))
    return source


def inputs():
    import register113 as reg
    source = configure()
    data = read(PLAN/"rasters.json")
    need(data["w62"]==reg.validate(read(reg.PLAN/"rasters.json"))["w62"],"historical input")
    need(set(data)==set(CASES) and all(len(source.prompt(c))==827 for c in CASES),"cases")
    same = [a["rgb_sha256"]==b["rgb_sha256"]
            for a,b in zip(data["aligned"],data["moved"],strict=True)]
    need(same==[True,False,True],"paired raster contrast")
    return data


class Pieces:
    """Only accept stable, assigned ByteLevel append strings and explicit structure."""
    def __init__(self, path):
        from tokenizers import Tokenizer
        need(digest(path.read_bytes())==TOKENIZER and read(path)["decoder"]["type"]=="ByteLevel",
             "tokenizer")
        self.tok = Tokenizer.from_file(str(path))
        self.other = {k for k,v in self.tok.get_added_tokens_decoder().items() if v.special}
        self.other -= {PAGE,128828,128829}
        self.cache = {}

    def decode(self, ids):
        return self.tok.decode(ids,skip_special_tokens=False)

    def __call__(self, k):
        if k not in self.cache:
            part = self.decode([k])
            ok = k not in self.other and self.tok.id_to_token(k) is not None and part and "\ufffd" not in part
            self.cache[k] = part if ok else None
        return self.cache[k]

    def certify(self, ids, decision, table):
        if decision["choice"]==decision["native"]:
            return
        extension = [decision["choice"]]+decision["witness"]
        app = "".join(table[str(k)] for k in extension)
        need(self.decode(ids+extension)==self.decode(ids)+app,"contextual certificate")


def matches(ids):
    j = len(ids)
    key = ids[-34:]
    return [k for k in range(max(0,j-1024)+34,j) if ids[k-34:k]==key]


def mandatory(ids):
    pages = ids.count(PAGE)
    length = ids[::-1].index(PAGE) if pages else len(ids)
    if pages>3 or length>=20000:
        return (EOS if pages>=3 else PAGE), []
    return None, ([EOS] if pages<3 else [])


def mask(raw, banned, only=None):
    buf = bytearray(raw if only is None else pack("<f",-inf)*N)
    if only is not None:
        buf[4*only:4*only+4] = raw[4*only:4*only+4]
    for k in banned:
        buf[4*k:4*k+4] = pack("<f",-inf)
    return bytes(buf)


def scores(raw):
    return unpack(f"<{N}f",raw)


def winner(raw):
    vec = scores(raw)
    best = max(vec)
    need(isfinite(best),"empty score support")
    return vec.index(best)


def transition(arm, ids, raw, piece, used):
    """Reconstruct the stages independently of the policy's masking and ranking code."""
    values = scores(raw)
    need(all(map(isfinite,values)),"nonfinite raw score")
    seen = matches(ids)
    blocked = sorted({ids[k] for k in seen})
    only, denied = mandatory(ids)
    mid = mask(raw,blocked)
    native = mask(mid,denied,only)
    free = mask(raw,denied,only)
    table = {}

    def lookup(k):
        if str(k) not in table:
            table[str(k)] = piece(k)
        return table[str(k)]

    prior = used.copy()
    d = decide(arm,ids.copy(),values,lookup,used)
    need(d["blocked"]==blocked and d["native"]==winner(native) and d["free"]==winner(free),
         "guard reconstruction")
    choice = d["choice"]
    cut = []
    edited = native
    if choice!=d["native"]:
        need(only is None and d["free"]==223 and 223 in blocked and arm in ("A","B"),
             "unexpected edit")
        if arm=="A":
            key = tuple(ids[-34:])
            need(choice==223 and key not in prior,"restoration")
            prior.add(key)
            edited = mask(raw,(set(blocked)|set(denied))-{choice})
        else:
            need(choice not in blocked+denied,"banned replacement")
            cut = [k for k,x in enumerate(scores(native))
                   if x>values[choice] or (x==values[choice] and k<choice)]
            need(d["rank"]==len(cut)+1,"survivor rank")
            edited = mask(native,cut)
        for k in [choice]+d["witness"]:
            need(lookup(k) is not None,"uncertified fragment")
    need(used==prior and winner(edited)==choice,"issued score")
    return dict(position=len(ids),prefix=prefix_hash(ids),earlier=seen,decision=d,parts=table,
                repeat=digest(mid),page=digest(native),issued=digest(edited),cut=cut,
                displaced=d["free"] in blocked,raw=wrap(raw))


def copy_scores(tensor, device):
    import torch
    need(tensor.dtype==torch.float32 and tuple(tensor.shape)==(N,) and
         str(tensor.device)==device and sys.byteorder=="little", "native logits")
    return tensor.detach().cpu().contiguous().numpy().tobytes()


class Capture:
    def __init__(self, arm, pieces, remaining, device="cuda:0"):
        self.arm, self.pieces, self.remaining, self.device = arm, pieces, remaining, device
        self.events, self.used, self.last = [], set(), {}
        self.n = 0
        self.pending = self.next = False

    @contextmanager
    def install(self, scope):
        repeat, page = (scope[k] for k in KEYS)

        def first(x,h,n,w,allow):
            need(not self.pending and len(h)==self.n and (n,w,allow)==(35,1024,set()),"repeat order")
            self.pending = True
            key = tuple(h[-34:])
            found = len(h)>=34 and len(h)-self.last.get(key,-1024)<=990
            if len(h)>=34:
                self.last[key] = len(h)
            self.event = None
            if found or self.next:
                need(self.remaining[0]>0,"event budget")
                self.remaining[0] -= 1
                record = transition(self.arm,h,copy_scores(x,self.device),self.pieces,self.used)
                self.pieces.certify(h,record["decision"],record["parts"])
                self.event = dict(record,follow=self.next)
            self.next = False
            y = repeat(x,h,n,w,allow)
            need(y is x,"repeat identity")
            if self.event is not None:
                need(digest(copy_scores(y,self.device))==self.event["repeat"],"native repeat")
            self.pair = (x,h)
            return y

        def second(x,h,p,m,e,t,state):
            need(self.pending and self.pair[0] is x and self.pair[1] is h and
                 (p,m,e,t)==(3,PAGE,EOS,20000),"page order")
            self.pair = None
            y = page(x,h,p,m,e,t,state)
            need(y is x,"page identity")
            if self.event is not None:
                event = self.event
                need(digest(copy_scores(y,self.device))==event["page"],"native page")
                d = event["decision"]
                self.next = d["choice"]!=d["native"]
                if self.next:
                    if self.arm=="A":
                        y[223] = scores(unwrap(event["raw"]))[223]
                    else:
                        y[event["cut"]] = -inf
                need(digest(copy_scores(y,self.device))==event["issued"],"edited tensor")
                self.events.append(event)
            self.pending = False
            self.n += 1
            return y

        scope.update(zip(KEYS,(first,second)))
        try:
            yield
        finally:
            scope.update(zip(KEYS,(repeat,page)))

    def snapshot(self):
        return dict(arm=self.arm,calls=self.n,events=self.events)


def verify(row, out, trace, pieces=None):
    case, arm = row
    ids = out["token_ids"]
    need(trace["arm"]==arm and out["case"]==case and trace["calls"]==len(ids)+1,"calls")
    if pieces is not None:
        need(pieces.decode(ids)==out["raw"],"native bytes")
    by_pos = {v["position"]:v for v in trace["events"]}
    used = set()
    changes, found = [], []
    # A second implementation enumerates all earlier continuations, including across pages.
    for j,actual in enumerate(ids+[EOS]):
        h = ids[:j]
        follow = j-1 in changes
        if not matches(h) and not follow:
            continue
        found.append(j)
        need(j in by_pos,"missing observation")
        saved = by_pos[j]
        lookup = pieces if pieces is not None else lambda k: saved["parts"][str(k)]
        raw = unwrap(saved["raw"])
        reproduced = transition(arm,h,raw,lookup,used)
        reproduced["raw"] = saved["raw"]
        need(saved==dict(reproduced,follow=follow),"decision mismatch")
        d = saved["decision"]
        if pieces is not None:
            pieces.certify(h,d,saved["parts"])
        need(actual==d["choice"],"emitted ID")
        if actual!=d["native"]:
            changes.append(j)
    need(found==[v["position"] for v in trace["events"]],"extra observation")
    if case=="w62":
        ref = read(SOURCE)
        need(ids[:864]==ref["token_ids"][:864] and found[0]==864,"common prefix")
        v = read(FIRST)["vectors"]
        first = by_pos[864]
        need(unwrap(first["raw"])==unwrap(v["before"]) and
             all(first[k]==digest(unwrap(v[k])) for k in ("repeat","page")),"first vectors")
        if arm=="S":
            need(out==ref,"stock mismatch")
    return dict(changes=changes,positions=found)


def retain(directory,slot,row,out,tap,inputs):
    from raw113 import source
    from audit import publish, encode
    try:
        out["parsed"] = source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"] = None
    h = publish(directory/f"output-{slot}.json",out)
    trace = tap.snapshot()
    obs = publish(directory/f"scores-{slot}.json",trace)
    # Save both records before validating stops, monitor counts, scores or treatment.
    source.validate(out,row[0],inputs)
    if row==["w62","S"]:
        need(encode(out)==SOURCE.read_bytes(),"native byte drift")
    return h,obs,verify(row,out,trace,tap.pieces)
