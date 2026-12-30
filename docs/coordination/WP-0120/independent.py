"""Another derivation from the original scores and the CPU vocabulary receipt.

Optional tokenizer path independently verifies all token classes (standard library).
No selector, proposal, grader, tokenizer library or inference imports.
"""
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
import zlib

HERE = Path(__file__).resolve().parent
FILES = HERE.parents[1]/"research"
N = 129280


def read(p):
    return json.loads(p.read_bytes())


def digest(b):
    return hashlib.sha256(b).hexdigest()


def inverse():
    a = list(range(33,127))+list(range(161,173))+list(range(174,256))
    rest = sorted(set(range(256))-set(a))
    return dict(zip(map(chr,a+list(range(256,256+len(rest)))),a+rest,strict=True))


def parts(path=None):
    m = read(HERE/"pieces.json")
    assert m["tokenizer"]=="c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589"
    neg = base64.b64decode(m["dead"],validate=True)
    other = {k for k in range(N) if neg[k//8] & 1<<(k%8)}
    tab = {int(k):v for k,v in m["records"].items()}
    assert not other.intersection(tab)
    inv = inverse()
    for k,item in tab.items():
        if item["kind"]=="ordinary":
            actual = bytes(inv[c] for c in item["raw"]).decode("utf-8","replace")
            assert item["part"]==(actual if actual and "\ufffd" not in actual else None)
    if path is not None:
        assert digest(path.read_bytes())==m["tokenizer"]
        src = read(path)
        assert src["decoder"]["type"]=="ByteLevel"
        raw = {v:k for k,v in src["model"]["vocab"].items()}
        added = {v["id"]:v for v in src["added_tokens"]}
        for k in other:
            assert k not in added
            s = bytes(inv[c] for c in raw[k]).decode()
            assert "\ufffd" not in s and re.match(r"\s*[^\s\d]",s)
        for k,record in tab.items():
            if k in added:
                assert record["raw"]==added[k]["content"] and record["kind"]=="added"
                if added[k]["special"] and k not in (128827,128828,128829):
                    assert record["part"] is None
                else:
                    assert record["part"]==record["raw"]
            elif k in raw:
                assert record["raw"]==raw[k] and record["kind"]=="ordinary"
            else:
                assert record["kind"]=="unknown"
        print("JSON source checked directly",len(tab),"records and",len(other),"negative IDs")
    return tab,other


def bans(ids):
    # A window holds 1,024 IDs. Each possible earlier 35-tuple carries a next ID.
    w = ids[-1024:]
    return {w[i+34] for i in range(len(w)-34) if w[i:i+34]==w[-34:]}


def check(p,i,j,stops,first,number,tab,other):
    d = FILES/f"WP-0{p}/evidence"
    seq = read(d/f"output-{i}.json")["token_ids"]
    h = seq[:j]
    event, = [e for e in read(d/f"scores-{i}.json")["events"] if e["position"]==j]
    assert digest(struct.pack(f"<{j}I",*h))==event["prefix"]
    raw = zlib.decompress(base64.b64decode(event["raw"]["zlib_b64"],validate=True))
    assert digest(raw)==event["raw"]["sha256"]
    scores = list(struct.unpack(f"<{N}f",raw))
    assert all(map(math.isfinite,scores)) and 0<h.count(128827)<3 and len(h)<20000
    for k in bans(h):
        scores[k]=-math.inf
    assert digest(struct.pack(f"<{N}f",*scores))==event["repeat"]
    scores[1]=-math.inf
    assert digest(struct.pack(f"<{N}f",*scores))==event["page"]
    order = [k for k in sorted(range(N),key=scores.__getitem__,reverse=True) if math.isfinite(scores[k])]
    # Compute exact one-based ranks without relying on a particular sorting implementation.
    for rank,k in stops+[(first,number)]:
        assert rank==1+sum(x>scores[k] or (x==scores[k] and idx<k) for idx,x in enumerate(scores))
        assert order[rank-1]==k
    visible = [(n,k,tab[k]["part"]) for n,k in enumerate(order[:first],1) if k not in other]
    assert all(k in tab for k in order[:min(first,1024)])
    # In these particular ranked prefixes, no mixed digit piece needs a grammar solver.
    digit = [(n,k,s) for n,k,s in visible if s and re.match(r"\s*\d",s)]
    assert len(digit)==1 and digit[0][:2]==(first,number) and digit[0][2].isdecimal()
    assert int(digit[0][2])<999
    if j in (196,864):
        spaces = [(n,k) for n,k,s in visible if s and s.isspace()]
        early = next((n,k) for n,k,s in visible if s and re.fullmatch(r"[ \t]+",s))
        assert early in stops and early[1]==262 and tab[262]["part"]=="  "
        unknown = [(n,k) for n,k,s in visible if n<=early[0] and not s]
        assert unknown==([(9,227)] if (p,i)==(118,8) else [])
        assert all(k not in (0,1,128827,128828,128829) for k in order[:early[0]])
        if p==119:
            assert spaces[:2]==stops[:2]
        if i==8:
            assert bytes(inverse()[c] for c in tab[227]["raw"])==b"\x82"
        extra = [262,19,14,8834,14,8834,63,128829]
        assert "".join(tab[k]["part"] for k in extra)=="  1,999,999]<FORK>"
        for ix,k in enumerate(extra):
            assert k not in bans(h+extra[:ix])
        assert h[::-1].index(128827)+len(extra)+1<=20000
        assert j+len(extra)+2+14*(3-h.count(128827))<=24000
    elif seq[j]==128828:
        assert not bans(h) and seq[j-1]==201 and order[2]==128827
        assert tab[order[1]]["part"] and re.match(r"\s*[^\d\s]",tab[order[1]]["part"])
    else:
        assert first==1 and number==seq[j]
    print(p,i,j,"order checks",stops,"first complete digit",first,ascii(digit[0][2]))


def inspect_views():
    for i,y in ((3,212.4),(5,392.4)):
        p = FILES/"WP-0119/evidence"
        out = read(p/f"output-{i}.json")
        ids = out["token_ids"]
        spell = read(p/f"scores-{i}.json")["spelling"]
        prefix = "<BLOCK>text[55,"
        duplicate = prefix+"\n"+prefix
        assert out["raw"].count(duplicate)==1
        view = out["raw"].replace(duplicate,prefix+"\n")
        assert view.count("Order 701 ")==2 and view.count("Order 703 ")==1
        assert ids[191:196]==ids[197:202] and ids[196]==201
        shorter = ids[:197]+ids[202:]
        assert "".join(spell[str(k)] for k in shorter)==view
        assert all(k not in bans(shorter[:q]) for q,k in enumerate(shorter))
        top, = re.findall(r"<BLOCK>text\[55,\n (\d+), \d+, \d+\]<FORK>Order 703 ",view)
        pt = round(1224*int(top)/999,3)
        assert abs(pt-y)<=8
        print("auxiliary view",i,"length",len(shorter),"top",top,"points",pt,"delta",round(pt-y,3))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    tab,other = parts(Path(sys.argv[1]) if len(sys.argv)==2 else None)
    rows = [(119,3,196,[(21,201),(44,262),(345,2522),(676,174)],3906,10857),
            (119,5,196,[(2,201),(12,262),(156,174)],19616,14771),
            (119,3,197,[(1,128828),(3,128827)],22,19),
            (119,5,197,[(1,128828),(3,128827)],15,19),
            (119,2,197,[],1,10857),(119,4,197,[],1,18862),
            (118,2,864,[(2,262),(52,128819)],37877,28212),(118,2,865,[],1,32718),
            (118,8,196,[(9,227),(10,201),(37,262),(62,1869),(635,8751)],13947,18085)]
    for row in rows:
        check(*row,tab,other)
    inspect_views()
