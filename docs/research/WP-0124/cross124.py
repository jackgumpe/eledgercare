"""Post-run, narrow cross-check. No imports from the implementation or scorer.
Only covers the actual whitespace conflicts. Stop on any other viable candidate.
"""
from pathlib import Path
from base64 import b64decode
from hashlib import sha256
from math import isfinite,inf
from struct import pack,unpack
from zlib import decompress
import re
import json
import sys
import codecs

HERE=Path(__file__).resolve().parent
DOC=HERE.parents[1]
E=HERE/"evidence"
PAGE,BLOCK,FORK=128827,128828,128829
N=129280


def read(f):
    return json.loads(f.read_bytes())


def sha(x):
    return sha256(x).hexdigest()


def mask(vec,deny):
    v=bytearray(vec)
    for k in deny:
        v[4*k:4*k+4]=pack("<f",-inf)
    return sha(v)


def blocked(h):
    banned=set()
    # Enumerate repeated 35-grams ending on a hypothetical next token.
    left=h[-1024:]
    for t in range(len(left)-34):
        if left[t:t+34]==left[-34:]:
            banned.add(left[t+34])
    return banned


def irreparable(k,spelling,h):
    # Independent ByteLevel inverse. Let the strict incremental decoder decide.
    visible=[x for x in range(256) if 33<=x<=126 or 161<=x<=172 or 174<=x<=255]
    inverse=dict(zip(visible,visible))
    inverse.update(enumerate([x for x in range(256) if x not in visible],256))
    def ordinary(j):
        s=spelling.get(str(j))
        return None if s is None else bytes(inverse[ord(u)] for u in s)
    s=ordinary(k)
    if ordinary(h[-1])!=b"," or not s:
        return False
    try:
        codecs.getincrementaldecoder("utf8")(errors="strict").decode(s,final=False)
    except UnicodeDecodeError:
        assert b"]" not in s
        return True
    return False


def fork(h,rank,role,stage,part,e):
    suffix=h[len(h)-h[::-1].index(BLOCK):]
    header="".join(part[k] for k in suffix)
    assert re.fullmatch(r"text\s*\[\s*\d+,",header) and int(header.split("[")[1][:-1])<999
    assert part[223]==" "
    lead=part[rank[0]]
    if lead and lead.isspace():
        assert rank[0]==201 and lead=="\n"
        if stage!=1:
            assert e["decision"]["reason"]=="viable_native"
            return rank[0],1,None
        assert role in ("I","G")
    else:
        assert lead and lead.lstrip() and not lead.lstrip()[0].isdecimal()
    seen=0
    for index,k in enumerate([223] if role=="A" else rank,1):
        assert k not in {0,1,PAGE,BLOCK,FORK}
        piece=part[k]
        if piece is None:
            if role in "IG" and part[h[-1]]=="," and irreparable(k,e["spellings"],h):
                continue
            return rank[0],1,(k,index)
        assert piece
        rest=piece.lstrip()
        if rest:
            # A digit-leading survivor would need a separate whole-fragment test.
            assert not rest[0].isdecimal()
            continue
        tail=[19,14,8834,14,8834,63,FORK]
        assert "".join(part[x] for x in tail)=="1,999,999]<FORK>"
        assert 20000-h[::-1].index(PAGE)>=2+len(tail)
        assert 24000-len(h)>=1+len(tail)+2+14*(3-h.count(PAGE))
        if role=="A":
            return 223,None,None
        if stage!=1:
            return k,index,None
        trial=h.copy()
        for t in [k]+tail:
            assert t not in blocked(trial)
            trial.append(t)
        seen+=1
        if role in ("I","G"):
            if set(piece)-set(" \t"):
                continue
            assert seen>1
        elif seen!=2:
            continue
        if seen>=2:
            return k,index,None
    raise AssertionError("no observed candidate")


def inspect(row,q,stage,hist,discarded,part):
    case,role=row
    decisions=[]
    used=set()
    for e in q["events"]:
        j=e["position"]
        h=hist[:j]
        assert len(h)==j and h.count(PAGE) in (1,2,3) and h[::-1].index(PAGE)<20000
        assert sha(pack(f"<{j}I",*h))==e["prefix"]
        original=decompress(b64decode(e["raw"]["zlib_b64"],validate=True))
        assert sha(original)==e["raw"]["sha256"]
        s=unpack("<129280f",original)
        assert all(map(isfinite,s))
        denied=blocked(h)
        assert mask(original,denied)==e["repeat"]
        pageban={1} if h.count(PAGE)<3 else set()
        assert mask(original,denied|pageban)==e["page"]
        ranked=sorted((x for x in range(N) if x not in pageban),key=lambda x:-s[x])
        free=ranked[0]
        keep=[x for x in ranked if x not in denied]
        stop=None
        if free==223 and free in denied:
            assert denied=={223} and tuple(h[-34:]) not in used
            horizontal=stage==1 or (role=="I" and "comparison" in e)
            chosen,idx,stop=fork(h,keep,role,int(horizontal),part,e)
            if role=="A":
                used.add(tuple(h[-34:]))
        elif free in denied:
            assert part[free]!=" " and free not in (0,1,PAGE,BLOCK,FORK)
            chosen,idx=keep[0],1
        else:
            chosen,idx=free,1
        edits=denied|pageban
        if chosen==223 and free in denied:
            edits.remove(223)
        elif idx>1:
            edits.update(keep[:idx-1])
        assert mask(original,edits)==e["issued"]
        d=e["decision"]
        assert (d["choice"],d["rank"],d["native"],d["free"])==(chosen,idx,keep[0],free)
        if stop:
            assert d["reason"]=="unknown_candidate"
        if j<len(hist):
            assert chosen==hist[j]
        else:
            assert discarded and role=="G" and stage<2 and chosen==BLOCK and not denied
        decisions.append((j,chosen,idx,stop))
    return decisions


def main():
    parts=read(DOC/"coordination/WP-0124/parts.json")
    part={int(k):v["part"] for k,v in parts.items()}
    schedule=[(c,a) for c in ("near","far","inset_near","inset_far","offset","prior") for a in "GIA"]
    count=0
    for i,row in enumerate(schedule):
        out,trace=(read(E/f"{k}-{i}.json") for k in ("output","scores"))
        assert (out["case"],trace["arm"])==row
        attempts=trace["discarded"]+[trace]
        results=[]
        for stage,q in enumerate(attempts):
            canceled=stage<len(attempts)-1
            hist=q["ids"] if canceled else out["token_ids"]
            for e in q["events"]:
                assert all(parts[k]["raw"]==v for k,v in e["spellings"].items())
                assert all(parts[k]["part"]==v for k,v in e["parts"].items())
            decisions=inspect(row,q,stage,hist,canceled,part)
            results.append(decisions)
            count+=len(decisions)
            if canceled:
                j=decisions[0][0]
                assert hist[:j]==out["token_ids"][:j] and len(hist)==j+1
                assert q["events"][0]["raw"]==trace["events"][0]["raw"]
                assert decisions[1][1]==BLOCK
        print(i,*row,results)
    print(count,"decisions with independently reproduced raw, repeat, page, choice and issued masks")


if __name__=="__main__":
    main()
