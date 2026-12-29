"""Replay every native guard call on recorded IDs. Expose eight matched order pairs."""
import json
from pathlib import Path
import sys

C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
sys.path.insert(0,str(R/"WP-0114"))
from check114 import functions
guard,_=functions()
read=lambda path:json.loads(path.read_bytes())
parts=read(C/"pieces.json")["parts"]
pairs=read(C/"recovery.json")["candidate"]["duplicates"]
rows={}


class Mask:
    def __init__(self):
        self.banned=set()

    def __setitem__(self,keys,value):
        assert value==float("-inf")
        self.banned.update(keys)


def banned(history,allow=()):
    return sorted(guard(Mask(),history,35,1024,set(allow)).banned)


def stream(data,exceptions):
    seq=data["token_ids"]
    assert "".join(parts[str(x)] for x in seq)==data["raw"]
    hits={}
    prior={}
    for j,token in enumerate(seq+[1]):
        key=tuple(seq[max(0,j-34):j])
        same=[i for i in prior.get(key,[]) if i-34>=j-1024]
        if j>=34:
            prior.setdefault(key,[]).append(j)
        deny=sorted({seq[i] for i in same})
        actual=banned(seq[:j],[223] if j in exceptions else [])
        assert actual==([] if j in exceptions else deny) and token not in actual
        if deny:
            assert len(same)==1
            hits[j]=[same[0],deny[0],token]
    return hits


def inspect(data,c,pages,exceptions,hits):
    ids=data["token_ids"]
    tokens=[parts[str(x)] for x in ids]
    # In all 16 pairs the token sequence begins with ]<FORK>Order, space, number.
    # Start at ] and look 34 generated IDs ahead. Verify the markup and line boundaries.
    i,j=[k+30 for k,v in enumerate(tokens) if v==c and tokens[k-2:k]==["Order"," "]]
    for z,p in zip([i,j],pages,strict=True):
        assert tokens[z-34:z-29]==["]","<FORK>","Order"," ",c]
        assert tokens[:z].count("<PAGE>")+3*(int(data["case"][1:])-1)==p
    n=tokens.index("<BLOCK>",i-29)-(i-32)
    assert n in (26,27) and tokens.index("<BLOCK>",j-29)-(j-32)==n
    d=3 if n==26 else 2
    left1,left2=tokens[i-d],tokens[j-d]
    diff=[k for k in range(1,35) if ids[i-k]!=ids[j-k]]
    assert diff==([] if left1==left2 else [d])
    assert (j in hits)==(not diff)
    assert (ids[i]==223 if n==27 else tokens[i].isdigit())
    if not diff:
        assert hits[j]==[i,ids[i],ids[j]]
    earlier="".join(tokens[i-34:i])
    current="".join(tokens[j-34:j])
    return dict(earlier=i,position=j,first=earlier,second=current,left=[left1,left2],
                content=n,matched=34-len(diff),exempt=j in exceptions,
                conflict=tokens[i] if not diff else None,emitted=tokens[j],
                header="".join(tokens[j-10:j+16]).split("<BLOCK>")[1].split("<FORK>")[0].strip())


for name,folder in (("stock","WP-0114"),("candidate","WP-0115")):
    table={}
    total=0
    for w in (2,23,42,62):
        root=R/folder/"evidence"
        out=read(root/f"output-w{w:02}.json")
        exc=read(root/f"scores-w{w:02}.json").get("exceptions",[])
        hits=stream(out,exc)
        total+=out["count"]+1
        table[w]=hits
        for code,pair in pairs.items():
            pages=pair["expected_pages"]
            if (pages[0]-1)//3+1!=w:
                continue
            entry=rows.setdefault(code,dict(order=code,pages=pages,window=w))
            entry[name]=inspect(out,code,pages,exc,hits)
        if w==62 and name=="candidate":
            # Freeze the recorded sequence and alter one footer ID only in an offline copy.
            seq=out["token_ids"]
            variants=[int(k) for k,v in parts.items() if v=="58"]
            assert len(variants)==1
            assert rows["701"][name]["position"]==1995 and parts[str(seq[1907])]=="56"
            old=read(R/"WP-0114/evidence/output-w62.json")["token_ids"]
            assert old[:864]==seq[:864] and old[864]!=seq[864]
            assert seq[1924:1995]==old[1932:2003] and seq[1924]==128827
            assert seq[:1995].count(128827)==3 and seq[1995]==14 and old[2003]==223
            prefix=seq[:1995]
            assert banned(prefix)==[223]
            prefix[1907]=variants[0]
            assert banned(prefix)==[]
    assert len(rows)==8
    print(name,total,"calls",sum(map(len,table.values())),"collisions",table,file=sys.stderr)
print(json.dumps(list(rows.values()),indent=2))
