"""Two offline questions. One uses archived IDs. One uses exact rational toy cells."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0111" / "evidence"
PINS = {
    "routes-w09": "2b54c65ad31628dba1a61f5094beeaa770a7efc19107c75b033352cca7c3f540",
    "routes-w02": "a2e1e66b845ebfe50c94b2392a0bf09b9ac6c7d2404051769eeab73046797384",
    "trial-2": "05760befcc612da90a67cd5a54b5abcf025bcf99d39625ddf9fb6587f812f554",
    "trial-5": "7556e43957af8b7ca3fb2c3c19998fbb5e7b6f9c68e87570eb5f14ce4827431c",
}


def load(name):
    raw=(OLD / (name+".json")).read_bytes()
    assert sha256(raw).hexdigest()==PINS[name]
    return json.loads(raw)


def trace(case,slot,physical,n):
    """Retain the first row of each round and the second only on a hit."""
    trial=load(f"trial-{slot}")
    assert trial["design"][:2]==[case,"P"]
    assert trial["ledger"]==PINS["routes-"+case]
    routes=load("routes-"+case)["ids"]
    ids=trial["retained"]["streamed"]
    assert len(ids)==n and trial["graph_calls"]==[physical]*12 and len(routes)==11
    assert all(len(group)==physical for group in routes)
    keep=[]
    r=0
    for (t,_,_,guess),outcome in zip(trial["rounds"],trial["verdicts"],strict=True):
        assert t==len(keep)+1
        want=("single" if guess is None else "first-stop" if t==n
              else "hit" if ids[t]==guess else "miss")
        assert want==outcome
        keep.append(r)
        if outcome=="hit":
            keep.append(r+1)
        r+=1+int(guess is not None)
    assert (r,len(keep))==(physical,n)
    def mask(i):
        bits=0
        for layer,group in enumerate(routes):
            row=group[i]
            assert len(set(row))==len(row)==6
            for expert in row:
                assert type(expert) is int and 0<=expert<64
                bits |= 1 << (64*layer+expert)
        assert bits.bit_count()==66
        return bits
    return [mask(i) for i in keep]


def align(a,b):
    prev=[0]*(len(b)+1)
    for x in a:
        curr=[0]
        for j,y in enumerate(b,1):
            curr.append(max(curr[-1],prev[j],prev[j-1]+(x&y).bit_count()))
        prev=curr
    return prev[-1]


def brute(a,b):
    return max(sum((x&y).bit_count() for x,y in zip(i,j,strict=True))
               for n in range(min(len(a),len(b))+1)
               for i in combinations(a,n) for j in combinations(b,n))


def overlap():
    patterns=[i for n in range(4) for i in product([1,2,3],repeat=n)]
    for a,b in product(patterns,repeat=2):
        assert align(a,b)==brute(a,b)
    a=trace("w09",2,246,210)
    b=trace("w02",5,3223,2878)
    start=sum((x&y).bit_count() for x,y in zip(a,b))
    best=align(a,b)
    unconstrained=sum(max((x&y).bit_count() for y in b) for x in a)
    baseline=(len(a)+len(b))*66
    assert start<=best<=unconstrained<=66*len(a)
    print("Ordered matching vs brute force",len(patterns)**2,"tiny pairs")
    print("Retained decisions",len(a),len(b),"layer-specific expert uses",baseline)
    for name,num in [("Lockstep",start),("Ordered hindsight",best),
                     ("Independent maxima with reuse",unconstrained)]:
        print(name,num,"out of",baseline,"%.4f%%"%(100*num/baseline))


def dot(a,b):
    return sum((x*y for x,y in zip(a,b,strict=True)),Q(0))


def envelope(incoming,base,w):
    """Compare the affine path minimum with exhaustive enumeration."""
    states=[[base]]
    lower=[dot(w,base)]
    for edges in incoming:
        paths=[]
        for u,a,b in edges:
            assert 0<=a<=1
            for h in states[u]:
                paths.append(tuple(a*x+y for x,y in zip(h,b,strict=True)))
        states.append(paths)
        lower.append(min(a*lower[u]+dot(w,b) for u,a,b in edges))
        assert lower[-1]==min(dot(w,h) for h in paths)
    return lower[-1],[dot(w,h) for h in states[-1]]


def scan():
    half=Q(1,2)
    # Row-major nodes 0,1,2 / 3,4,5. Right, down only.
    def cell(t):
        return [[(0,half,(0,))],[(1,half,(0,))],[(0,half,(0,))],
                [(1,half,(t,)),(3,half,(2,))],[(2,half,(1,)),(4,half,(0,))]]
    for t in (-2,0,2):
        lower,values=envelope(cell(t),(0,),(1,))
        assert values==[1,Q(t,2),1] and lower==Q(t,2)
        print("Middle edge",t,"route margins",list(map(str,values)),"strict certificate",lower>0)
    # Two correlated features. The box includes the unreachable corner (0,1).
    edges=[[(0,half,(0,0))],[(0,half,(0,0))],
           [(1,half,(0,0)),(2,half,(1,1))]]
    assert envelope(edges,(0,0),(1,-1))==(0,[0,0])
    assert Q(1,2)+0>0>Q(1,2)+0-1
    trials=0
    for x in product((-2,0,2),repeat=7):
        for a in (Q(1,4),Q(3,4)):
            it=iter(x)
            grid=[[(u,a,(next(it),)) for u,_,_ in row] for row in cell(0)]
            for w in ((1,),(-1,)):
                envelope(grid,(0,),w)
                trials+=1
    print("Correlated-feature check and",trials,"rational path minima passed")


if __name__=="__main__":
    overlap()
    scan()
