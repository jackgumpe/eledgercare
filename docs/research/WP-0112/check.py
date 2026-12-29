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


def storage():
    # Matrix lengths in 64 KiB units. Count whole aligned aliasable pages.
    def interiors(start,gran):
        return max(0,(start+35)//gran-((start+gran-1)//gran))
    swap=[(e&~3)+2*(e&1)+((e>>1)&1) for e in range(64)]
    identity=list(range(64))
    assert sorted(swap)==identity
    def fresh(mapping,phase):
        hits=sum(phase(e)==j%2 for e,j in enumerate(mapping))
        assert all(interiors(j*35,2)==17 for j in mapping)
        return Q(1120-17*hits,8)
    a,b=lambda e:(e//2)%2,lambda e:e%2
    assert fresh(identity,a)==72 and fresh(swap,a)==4==fresh(identity,b)
    assert 11*(2*fresh(swap,a)+fresh(swap,b))==880
    assert 11*(2*fresh(swap,a)+fresh(identity,b))==132
    assert 2*33*(70-sum(interiors(j*35,32) for j in identity))==4092
    print("Hypothetical fresh MiB, separate / common / coarse lower bound",132,880,4092)


def latency():
    def join(k,E=1,D=3,V=3):
        cpu=0
        gpu=6
        for j,cost in enumerate([3,4,5]):
            if j==k:
                cpu=max(cpu,D)+V
                drain=E+max(cpu,gpu)
            cpu+=3
            gpu=max(gpu,cpu)+cost
        if k==3:
            cpu=max(cpu,D)+V
            drain=E+max(cpu,gpu)
        return E+max(gpu,max(cpu,6)+1),drain
    pairs=[join(k) for k in range(4)]
    assert pairs==[(22,7),(19,10),(19,14),(19,19)]
    assert pairs[1][0]<join(0,0,6,1)[0]<join(1,5)[0]
    print("Join and drain ticks",pairs,"higher setup",join(1,5))


def occurrences():
    def certificate(ink,edges,claims):
        # For a tiny graph check that each nonempty support is connected.
        if any(not c or not c<=ink for c in claims):
            return False
        if not all(sum(v in c for c in claims)==1 for v in ink):
            return False
        if not all(any({a,b}<=c for c in claims) for a,b in edges):
            return False
        for c in claims:
            part={min(c)}
            for _ in c:
                for a,b in edges:
                    if {a,b}<=c and (a in part or b in part):
                        part.update((a,b))
            if c!=part:
                return False
        return True
    abc={1,3,5}
    assert certificate(abc,[],[{1},{3},{5}])
    assert not certificate(abc,[],[{1},{1},{5}])
    assert not certificate(abc,[],[{1,3},{5}])
    assert not certificate({1,5},[],[{1},{1},{5}])
    # The bridge makes two true items into a single observed component.
    assert certificate(abc,[(1,3)],[{1,3},{5}])
    assert not certificate(abc,[(1,3)],[{1},{3},{5}])
    print("Four claim examples and the joined-row failure passed")


PAGE=128827
EOS=1


def follower(prefix):
    # Match only committed positions. Overlap is legal if the follower is known.
    h=prefix[-1024:]
    for k in range(8,1,-1):
        choices={h[t] for t in range(k,len(h)) if h[t-k:t]==h[-k:]}
        if choices:
            return next(iter(choices)) if len(choices)==1 else None
    return None


def burst(ids,other):
    # A caller tests at most one burst per pair, on the first eligible prefix.
    # p and q are the emitted prefixes. The initial page marker is prefill.
    it,other_it=iter(ids+[EOS]),iter(other+[EOS])
    p,q=[next(it)],[next(other_it)]
    while p[-1]!=EOS and q[-1]!=EOS:
        if p.count(PAGE)==1 and q.count(PAGE)==3:
            break
        p.append(next(it))
        q.append(next(other_it))
    else:
        return None
    steps=[]
    start=len(p)
    for _ in range(2):
        g=follower(p)
        if g is None:
            steps.append("abstain")
            break
        actual=next(it)
        p.append(actual)
        if actual!=g:
            steps.append("stop" if actual==EOS else "miss")
            break
        steps.append("hit")
        second=next(it)
        p.append(second)
        if actual==PAGE or second in (EOS,PAGE):
            break
    return start,steps


def original_masks():
    def valid(row):
        mask=0
        for v in row:
            if not 0<=v<64 or mask & (1<<v):
                return False
            mask |= 1<<v
        return len(row)==6
    good=[5,3,7,8,9,63]
    bad=[*good[:-1],64]
    assert [min(63,max(v,0)) for v in bad]==good
    assert [all(valid(row) for row in pair) for pair in
            ((good,good),(good,bad),(good,good))]==[True,False,True]
    assert not valid([5,3,5,7,8,9]) and len(set(good+good))==6
    print("Signed per-row masks before clamping",["accept","reject","accept"])


def scheduling():
    def rounds(a,b,m,h):
        assert 0<=h<=m and m+h<=a
        return m+max(a-m-h,b)
    assert rounds(8,3,2,2)==6 and rounds(5,5,2,2)==7
    assert follower([9,8,7,9,8])==7 and follower([9,8,7,9,8,6,9,8]) is None
    stock=HERE.parent/"WP-0086/evidence"
    raw=(stock/"document-0.json").read_bytes()
    assert sha256(raw).hexdigest()=="3a766182741d85c86b79a61deb7d05ede2d594d74622df7ad5d387b5cd354396"
    windows=[]
    for j,h in enumerate(json.loads(raw)["outputs"],1):
        out=(stock/f"output-{j}.json").read_bytes()
        assert sha256(out).hexdigest()==h
        ids=json.loads(out)["token_ids"]
        assert ids.count(PAGE)==3 and ids[0]==PAGE and EOS not in ids
        windows.append(ids)
    assert len(windows)==16 and sum(map(len,windows))==6105
    h=windows[1][:170]
    assert [len({h[t] for t in range(k,len(h)) if h[t-k:t]==h[-k:]})
            for k in range(8,3,-1)]==[0,0,0,0,3]
    baseline=hybrid=paired=0
    for j in range(0,16,2):
        x,y=windows[j:j+2]
        ab=burst(x,y)
        ba=burst(y,x)
        assert ab is None or ba is None
        event=ab or ba
        m=h=0
        if event:
            start,steps=event
            m=sum(s!="abstain" for s in steps)
            h=steps.count("hit")
            print("First eligible window",j+(1 if ab else 2),"prefix",start,"choices",steps)
        a,b=(len(y),len(x)) if ba else (len(x),len(y))
        paired+=min(a,b)
        baseline+=max(a,b)
        hybrid+=rounds(a,b,m,h)
    assert paired==1716 and baseline==hybrid==4389
    print("Real pairs",paired,"remaining singletons",6105-2*paired)
    print("Adjacent real pairs and one-burst rule, unit rounds",baseline,hybrid)

    # FIFO refill. A free slot takes the next window in document order.
    slots=[0,0]
    for window in windows:
        which=slots.index(min(slots))
        slots[which]+=len(window)
    assert slots==[2974,3131] and sum(slots)==6105
    # Independently simulate one decision per busy slot with no issue stalls.
    queue=iter(map(len,windows))
    busy=[0,0]
    single=both=0
    while True:
        busy=[n or next(queue,0) for n in busy]
        if not any(busy):
            break
        both+=int(all(busy))
        single+=int(not all(busy))
        busy=[max(n-1,0) for n in busy]
    assert (both,single)==(min(slots),max(slots)-min(slots))==(2974,157)
    print("FIFO refill real pairs, singletons, unit rounds and ideal floor",
          both,single,both+single,(sum(slots)+1)//2)
    raw=(HERE.parents[1]/"coordination/WP-0110/summary.json").read_bytes()
    assert sha256(raw).hexdigest()=="c1b2b90b136266792d572b9d3626d9989b6099a981957fb404612f875b054b14"
    older=json.loads(raw)["timings"]
    us=older["w02-2"]["median_us"]
    assert (us["all-split"],us["all"])==(278.620,199.260)
    assert older["w02-1"]["median_us"]["all"]==127.044
    gap=us["all-split"]-us["all"]
    assert paired*11*gap/1e6 < 1.596 < both*11*gap/1e6
    print("Conditional layer-1 gap in us and adjacent / refill scales in s",
          "%.3f"%gap,"%.3f"%(paired*11*gap/1e6),"%.3f"%(both*11*gap/1e6))

if __name__=="__main__":
    overlap()
    scan()
    storage()
    latency()
    occurrences()
    original_masks()
    scheduling()
