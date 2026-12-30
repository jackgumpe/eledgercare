"""WP-0120. Inspect existing choices on their own histories. No new model scores."""
import base64
import json
from functools import cache
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
C = HERE.parents[1] / "coordination/WP-0120"
R = HERE.parent
sys.path[:0] = [str(R / ("WP-0%d" % n)) for n in (118,119)]
import probe118 as probe
import policy118 as rule
from bytes119 import classify

# packet, slot, position, role of this observation
CASES = ((119,3,196,"first"), (119,5,196,"first"),
         (119,3,197,"restart"), (119,5,197,"restart"),
         (119,2,197,"control"), (119,4,197,"control"),
         (118,2,864,"first"), (118,2,865,"control"), (118,8,196,"first"))
END = (19,14,8834,63,128829,27)
SPECIAL = {0,1,128827,128828,128829}
PIN = probe.TOKENIZER


def table():
    retained = [*range(33,127),*range(161,173),*range(174,256)]
    omitted = [i for i in range(256) if i not in retained]
    return {chr(b):b for b in retained} | {chr(256+i):b for i,b in enumerate(omitted)}


INV = table()


def observation(case):
    packet,slot,j,mode = case
    p = R/f"WP-0{packet}/evidence"
    out,log = (probe.read(p/f"{name}-{slot}.json") for name in ("output","scores"))
    h = out["token_ids"][:j]
    e, = [e for e in log["events"] if e["position"]==j]
    raw = probe.unwrap(e["raw"])
    scores = probe.scores(raw)
    # Replay the issued policy with its precise lazy lookups, including the historical fallback.
    check = probe.transition(log["arm"],h,raw,lambda k: e["parts"][str(k)],set())
    assert check == {k:e[k] for k in check} and out["token_ids"][j]==e["decision"]["choice"]
    d = e["decision"]
    only,deny = probe.mandatory(h)
    assert only is None and deny==[1]
    blocked = set(d["blocked"]+deny)
    allowed = (k for k in range(len(scores)) if k not in blocked)
    ranked = sorted(allowed,key=lambda k:(-scores[k],k))
    assert ranked[0]==d["native"] and d["budget"]["total_left"]==24000-j
    if mode=="first":
        assert not e["follow"] and log["arm"]=="B" and d["free"] in d["blocked"]==[223]
        assert d["reason"] in ("legal_survivor","unknown_candidate") and h[-1]==14
    else:
        prev, = [a for a in log["events"] if a["position"]==j-1]
        last = prev["decision"]
        assert e["follow"] and h[-1]==last["choice"] and last["reason"] in ("restore_space","legal_survivor")
        if mode=="restart":
            assert log["arm"]=="B" and h[-1]==201 and ranked[0]==128828 and not d["blocked"]
    return h,e,scores,ranked


def state(ids,part):
    start = len(ids)-1-ids[::-1].index(128828)
    assert start>len(ids)-1-ids[::-1].index(128827)
    text = "".join(part(k) for k in ids[start:])
    m = re.fullmatch(r"<BLOCK>text\s*\[\s*(\d+),(\s*)",text)
    assert m and int(m[1])<999
    return int(m[1]),m[2],text


def budget_ok(ids,tail,budget):
    # tail includes the candidate and the entire concrete spelling through FORK.
    if len(tail)+1>budget["page_left"] or len(tail)+budget["reserve"]>budget["total_left"]:
        return False
    for i,k in enumerate(tail):
        here = ids+tail[:i]
        forced,bad = probe.mandatory(here)
        if forced is not None or k in bad or k in rule._bans(here):
            return False
    return True


def classify_id(k,part,record,left,h,budget):
    if k in SPECIAL:
        return "control",None
    piece = part(k)
    if piece is None:
        if record["kind"]=="ordinary":
            data = bytes(INV[c] for c in record["raw"])
            if classify(data,True)=="impossible":
                return "impossible-byte",None
        return "unknown",None
    tail = rule._completion(left,piece)
    if tail is None:
        return "dead",None
    if tail is rule.UNKNOWN:
        return "unknown",None
    witness = rule._spell(tail,part)
    if witness is None or not budget_ok(h,[k]+witness,budget):
        return "uncertified",None
    assert "".join(part(i) for i in witness)==tail
    if piece.isspace():
        return ("horizontal" if not piece.strip(" \t") else "break"),witness
    m = re.match(r"(\s*)\d+",piece)
    assert m
    return ("digit" if not m[1].strip(" \t") else "break-digit"),witness


def extract(path):
    """Optional local CPU step. Store only the ranked pieces needed for the comparisons."""
    import tokenizers
    tok = probe.Pieces(path)
    added = tok.tok.get_added_tokens_decoder()
    records,proofs = {},{}
    retain = set(END)
    def keep(k):
        if str(k) not in records:
            raw = tok.tok.id_to_token(k)
            kind = "unknown" if raw is None else "added" if k in added else "ordinary"
            part = tok(k)
            if kind=="ordinary":
                data = bytes(INV[c] for c in raw)
                assert data.decode(errors="replace")==tok.decode([k])
                if part is not None:
                    assert data.decode()==part
            records[str(k)] = dict(kind=kind,raw=raw,part=part)
        return records[str(k)]["part"]
    for k in END:
        keep(k)
    for case in CASES:
        h,e,_,ranked = observation(case)
        left,_,text = state(h,keep)
        retain.update(h[len(h)-1-h[::-1].index(128828):])
        retain.update(map(int,e["parts"]))
        before = tok.decode(h)
        assert before.endswith(text) and "\ufffd" not in before
        for key,piece in e["parts"].items():
            assert keep(int(key))==piece
        extensions = {}
        for rank,k in enumerate(ranked,1):
            t = keep(k)
            if rank<=1024:
                retain.add(k)
            if t is not None:
                assert tok.decode(h+[k])==before+t
            kind,witness = classify_id(k,keep,records[str(k)],left,h,e["decision"]["budget"])
            if witness is not None:
                app = "".join(keep(i) for i in [k]+witness)
                assert tok.decode(h+[k]+witness)==before+app
                extensions[str(k)] = app
            if kind=="digit":
                break
        proofs[name(case)] = dict(prefix=e["prefix"],header=text,checked_rank=ranked.index(k)+1,
                                  extensions=extensions)
    # Do not redistribute a large vocabulary for an incidental deep diagnostic.
    # Losslessly retain all actual choices and barriers. Encode only a negative
    # predicate for distant, stable, unambiguously non-numeric continuations.
    negative = bytearray(rule.VOCAB//8)
    for key,record in list(records.items()):
        k,t = int(key),record["part"]
        if (k not in retain and k not in SPECIAL and record["kind"]=="ordinary"
                and t and t.lstrip() and not t.lstrip()[0].isdecimal()):
            assert rule._completion(55,t) is None
            negative[k//8] |= 1<<(k%8)
            del records[key]
    print(json.dumps(dict(tokenizer=PIN,version=tokenizers.__version__,decoder="ByteLevel",
                          dead=base64.b64encode(negative).decode(),records=records,proofs=proofs),sort_keys=True,ensure_ascii=True,indent=1))


def name(case):
    return "%s/%s/%s" % case[:3]

def from_record(record):
    p = record["part"]
    if record["kind"]=="ordinary":
        t = bytes(INV[c] for c in record["raw"]).decode(errors="replace")
        assert p==(t if t and "\ufffd" not in t else None)
    elif record["kind"]=="added":
        assert p is None or p==record["raw"]
    else:
        assert record==dict(kind="unknown",raw=None,part=None)
    return p


def select(trace,mode):
    # Each record is ranked after both guards. No choice may jump an unknown.
    for row in trace:
        kind = row["kind"]
        if kind=="dead" or (kind=="impossible-byte" and mode not in ("legacy","spacing")):
            continue
        if kind=="control" and mode=="veto" and row["rank"]==1 and row["id"]==128828:
            continue
        if row["witness"] is None:
            return "stop",row
        if kind=="digit" or mode in ("legacy","byte"):
            return "take",row
        if mode in ("horizontal","spacing") and kind=="horizontal":
            return "take",row
        if mode not in ("horizontal","spacing") and kind=="break-digit":
            return "take",row
    raise ValueError("insufficient receipt")


def values(piece):
    m = re.match(r"\s*(\d+)(.*)",piece,flags=re.S)
    if not m:
        return None
    v = int(m[1])
    if m[2]:
        assert m[2].startswith(",")
        return {v}
    return {n for k in range(4) for n in range(v*10**k,min((v+1)*10**k,999))}


def contrast(case,record):
    # Separate post-choice calculation. No printed information is visible to select().
    tops = values(record["piece"]) if record["witness"] is not None else None
    if tops is None or case[0]!=119:
        return None
    ref = 212.4 if case[1] in (2,3) else 392.4
    band = sorted(t for t in tops if abs(round(t*1224/999,3)-ref)<=8)
    return dict(count=len(tops),in_band=band)


@cache
def scalar_map():
    import runpy
    prog = runpy.run_path(str(HERE/"progress120.py"))
    return prog["partial"],prog["scalar_index"]()[1]


def refined(trace,rec):
    # Secondary, after inspection, independent of the four original contrasts.
    # Refuse a partial scalar unless the additional grammar proof rules it out.
    partial,legal = scalar_map()
    for row in trace:
        if row["kind"]=="unknown":
            piece = rec[str(row["id"])]
            if piece["kind"]=="ordinary":
                data = bytes(INV[c] for c in piece["raw"])
                if partial(data,True,legal)=="dead":
                    continue
        if row["kind"] not in ("digit","break-digit","unknown","control","uncertified"):
            continue
        return ("take" if row["witness"] is not None else "stop"),row
    raise ValueError("missing scalar barrier")


def review(case,receipt):
    h,e,s,ranked = observation(case)
    rec = receipt["records"]
    parts = {int(k):from_record(v) for k,v in rec.items()}
    part = parts.__getitem__
    for k,v in e["parts"].items():
        assert part(int(k))==v
    left,ws,text = state(h,part)
    proof = receipt["proofs"][name(case)]
    assert proof["prefix"]==e["prefix"] and proof["header"]==text
    trace,extensions = [],{}
    negative = base64.b64decode(receipt["dead"],validate=True)
    assert len(negative)*8==len(s)
    for i,k in enumerate(ranked,1):
        if negative[k//8] & (1<<(k%8)):
            assert i>1024 and k not in parts and k not in SPECIAL
            continue
        kind,tail = classify_id(k,part,rec[str(k)],left,h,e["decision"]["budget"])
        if tail is not None:
            extensions[str(k)] = "".join(part(q) for q in [k]+tail)
        trace.append(dict(rank=i,id=k,piece=part(k),kind=kind,witness=tail,score=s[k],gap=s[ranked[0]]-s[k]))
        if kind=="digit":
            break
    assert extensions==proof["extensions"] and trace[-1]["rank"]==proof["checked_rank"]
    mode = case[3]
    if mode=="first":
        assert ws==""
        # "horizontal" is the frozen combination with the byte proof.
        # Follow-up after /001 isolates spacing with B's original uncertainty stop.
        modes = ["legacy","byte","horizontal","spacing","digit","refined"]
    elif mode=="restart":
        assert ws=="\n" and trace[0]["id"]==128828
        modes = ["guard","veto"]
    else:
        assert ws and trace[0]["id"]==e["decision"]["choice"]
        modes = ["guard"]
    paths = {}
    for strategy in modes:
        status,r = refined(trace,rec) if strategy=="refined" else select(trace,strategy)
        # The deep diagnostic bitset never contributes to a policy decision.
        assert r["rank"]<=1024
        paths[strategy] = dict(status=status,rank=r["rank"])
        if strategy=="legacy":
            assert (r["id"] if status=="take" else ranked[0])==e["decision"]["choice"]
    # Any lower certificate is evidence about a score, never a skip over unresolved alternatives.
    for row in trace:
        row["geometry"] = contrast(case,row)
    return dict(key=name(case),header=text,mode=mode,actual=e["decision"]["choice"],paths=paths,trace=trace)


def print_summary(rows):
    for item in rows:
        print(item["key"],ascii(item["header"]),"issued",item["actual"])
        used = {a["rank"] for a in item["paths"].values()}
        for r in item["trace"]:
            if r["rank"] not in used and r is not item["trace"][-1]:
                continue
            print(" ",r["rank"],r["id"],ascii(r["piece"]),r["kind"],r["score"],"gap",r["gap"],
                  "extra",len(r["witness"]) if r["witness"] is not None else "-",
                  "placement",r["geometry"])
        print(" "," ".join(f"{k}={v['status']}@{v['rank']}" for k,v in item["paths"].items()))


def main():
    if not __debug__:
        raise RuntimeError("run with assertions")
    if len(sys.argv)==3 and sys.argv[1]=="--extract":
        return extract(Path(sys.argv[2]))
    receipt = probe.read(C/"pieces.json")
    assert receipt["tokenizer"]==PIN and receipt["decoder"]=="ByteLevel"
    rows = [review(case,receipt) for case in CASES]
    if sys.argv[1:]==["--json"]:
        print(json.dumps(rows,sort_keys=True,separators=(",",":")))
    else:
        assert not sys.argv[1:]
        print_summary(rows)


if __name__=="__main__":
    main()
