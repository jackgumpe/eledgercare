"""Run the unchanged WP-0118 treatments only after a native, whole-window test."""
from pathlib import Path
import re
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = ROOT/"docs/coordination/WP-0119"
OLD = HERE.parent/"WP-0118"
sys.path[:0] = [str(HERE),str(OLD)]
import probe118 as prev
from probe118 import (Capture, Pieces, digest, read, need, scores, unwrap, PAGE, EOS, N, KEYS,
                      MAX_EVENTS, PRIOR, matches, SOURCE)
from layout119 import material

CASES = ("aligned","moved")
SCHEDULE = [[c,"S"] for c in CASES]+[[c,a] for c in CASES for a in "AB"]
SLOTS, POLICIES, SUITE = len(SCHEDULE), "S", 1200
GROUPS = {"S":list(range(SLOTS))}


def references():
    files = [HERE/"pair.pdf",HERE/"truth.json",PLAN/"rasters.json",
             OLD/"policy118.py",OLD/"probe118.py",OLD/"layout118.py"]
    return {str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files}


def configure():
    sys.path.insert(0,str(PRIOR))
    from raw113 import source
    pdf, rows = material()
    need(pdf==(HERE/"pair.pdf").read_bytes() and rows==read(HERE/"truth.json"),"wider pair")
    meta = (str((HERE/"pair.pdf").relative_to(ROOT)),digest(pdf),6)
    source.PLAN,source.FILES = PLAN,dict(aligned=meta+([1,2,3],),moved=meta+([4,5,6],))
    return source


def inputs():
    source = configure()
    data = read(PLAN/"rasters.json")
    need(set(data)==set(CASES) and all(len(source.prompt(c))==827 for c in CASES),"cases")
    for c in CASES:
        need([r["page"] for r in data[c]]==source.FILES[c][3] and
             len({r["rgb_sha256"] for r in data[c]})==3,"page identity")
    need([a["rgb_sha256"]==b["rgb_sha256"] for a,b in
          zip(data["aligned"],data["moved"],strict=True)]==[True,False,True],"paired raster contrast")
    return data


def slots_for(gates):
    need(set(gates)==set(CASES) and all(type(gates[c]["eligible"]) is bool for c in CASES),"gates")
    return [i for i,(c,a) in enumerate(SCHEDULE) if a=="S" or gates[c]["eligible"]]


def completion(gates):
    slots = slots_for(gates)
    return dict(status="pass",completed=len(slots),slots=slots,
                skipped=[i for i in range(SLOTS) if i not in slots],gates=gates)


def chunks(ids,pieces):
    return {str(k):pieces.decode([k]) for k in sorted(set(ids))}


def anchor(ids,spelling,j,number,order):
    """Check only generated text up to the first comma of the block after order 701."""
    h = ids[:j]
    if h.count(PAGE)!=number or 128828 not in h:
        return False
    b = j-1-h[::-1].index(128828)
    def text(seq):
        return "".join(spelling[str(k)] for k in seq)
    if not re.fullmatch(r"<BLOCK>text\s*\[\s*\d+,",text(h[b:])):
        return False
    if 128829 not in h[:b]:
        return False
    f = b-1-h[:b][::-1].index(128829)
    return " ".join(text(h[f+1:b]).split())==order


def gate(out,trace,rows):
    need(trace["arm"]=="S","native only")
    ids,spelling = out["token_ids"],trace["spelling"]
    need(set(spelling)=={str(k) for k in ids},"spelling coverage")
    parts = [spelling[str(k)] for k in ids]
    if "".join(parts)!=out["raw"] or any("\ufffd" in q or not q for q in parts):
        return dict(eligible=False,reason="uncertain spelling")
    order = " ".join(line[0] for line in rows[0]["lines"][1:3])
    need(order==" ".join(line[0] for line in rows[1]["lines"][1:3]),"paired wording")
    hits = []
    for e in trace["events"]:
        j,d = e["position"],e["decision"]
        if d["free"]!=223 or 223 not in d["blocked"] or not anchor(ids,spelling,j,2,order):
            continue
        for k in matches(ids[:j]):
            if ids[k]==223 and anchor(ids,spelling,k,1,order):
                hits.append((k,j))
    if len(hits)!=1:
        return dict(eligible=False,reason="absent or ambiguous collision",hits=len(hits))
    k,j = hits[0]
    # The printed position is a diagnosis only. It cannot select eligibility or a token.
    numeral = re.match(r"(\d+),","".join(parts[k+1:]))
    top = int(numeral[1]) if numeral and len(numeral[1])<=3 else None
    printed = round(rows[1]["lines"][3][3]-.8*rows[1]["lines"][3][1],3)
    prior = round(1224*top/999,3) if top is not None and top<=998 else None
    return dict(eligible=True,reason="native conflict after 701",earlier=k,position=j,
                prior_top=top,prior_id=ids[k+1],single=top is not None and parts[k+1]==numeral[1],
                prior_pt=prior,printed_pt=printed,prior_in_band=prior is not None and
                abs(round(prior-printed,3))<=8)


def rows_for(case):
    return [r for r in read(HERE/"truth.json") if r["case"]==case]


def verify(row,out,trace,pieces=None):
    verdict = prev.verify(row,out,trace,pieces)
    if pieces is not None:
        need(trace["spelling"]==chunks(out["token_ids"],pieces),"context table")
    if row[1]=="S":
        verdict["gate"] = gate(out,trace,rows_for(row[0]))
    return verdict


def retain(directory,slot,row,out,tap,inputs):
    from raw113 import source
    from audit import publish
    try:
        out["parsed"] = source.parse(out["raw"],out["rasters"])
    except RuntimeError:
        out["parsed"] = None
    h = publish(directory/f"output-{slot}.json",out)
    trace = dict(tap.snapshot(),spelling=chunks(out["token_ids"],tap.pieces))
    obs = publish(directory/f"scores-{slot}.json",trace)
    source.validate(out,row[0],inputs)
    return h,obs,verify(row,out,trace,tap.pieces)
