"""Offline competing-kernel models. Python 3.12 standard library. No model or device."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, isfinite
from pathlib import Path
import json
import struct

HERE = Path(__file__).resolve().parent
E = HERE.parent / 'WP-0105/evidence'
PINS = {
    "trial-6":"86ab9076988c5ad239360b88586f5d922934c3438bb89d5f16539d11bbcb32d7",
    "trial-7":"7673876b8d5bc8d58cdf737a0dcc4adbc09b6e667d424603e6d7c0f50115f6f6",
    "trial-2":"e77abf6f50e249179c7505246fb5d4ab5836f6c4d40e49ca3363940f8b8183f7",
    "trial-5":"d3190a05c613457ea450734cd0ac45cdcea80a0be109936837a6fdbbc187bbe0",
    "routes-w09":"617dfbb967f2b4e7ebc8598afe1e49f3cdb21d9486618278d0ee5e63995ae9a8",
    "routes-w02":"030377ad450bc7b2b6473a2ba69ab1ef0f720705759d74a121594bd1363b8c42",
}


def load(key):
    raw = (E/(key+'.json')).read_bytes()
    assert sha256(raw).hexdigest()==PINS[key]
    return json.loads(raw)


def f32(x):
    return struct.unpack('>f',struct.pack('>f',x))[0]


def word(x):
    assert isfinite(x) and f32(x)==x
    u = struct.unpack('>I',struct.pack('>f',x))[0]
    return (u+32767+((u>>16)&1))>>16


def value(x):
    return struct.unpack('>f',struct.pack('>I',x<<16))[0]


def fold(xs):
    out = 0.0
    for x in xs:
        out = f32(out+x)
    return out


def tree(xs, far=False):
    xs = list(xs)
    xs += [0.] * ((1<<(len(xs)-1).bit_length())-len(xs))
    while len(xs)>1:
        n = len(xs)//2
        a,b = (xs[:n],xs[n:]) if far else (xs[::2],xs[1::2])
        xs = [f32(l+r) for l,r in zip(a,b,strict=True)]
    return xs[0]


def models(xs):
    # All probes are small finite dyadics whose exact sums and pair additions
    # fit binary64. Do not use this as a generic round-to-BF16 emulator.
    assert all(value(word(x))==x for x in xs)
    out = {'L':fold(xs),'Rev':fold(reversed(xs)),'Tree':tree(xs)}
    for n in (16,32):
        out['C'+str(n)] = fold(tree(xs[j:j+n]) for j in range(0,len(xs),n))
    for n in (16,32,64,128):
        lanes=[fold(xs[i::n]) for i in range(n)]
        out['S'+str(n)] = tree(lanes)
        if n==32:
            out['Far32'] = tree(lanes,True)
    # Verify the exact rational sum and direct nearest BF16 independently.
    s = sum(Fraction(x) for x in xs if x)
    assert Fraction(fsum(xs))==s
    # Direct rounding on these probes. A tiny addend can move a midpoint.
    near = word(f32(float(s)))
    candidates = [i for i in (near-1,near,near+1) if 0<=i<65536]
    exact = min(candidates,key=lambda i:(abs(Fraction(value(i))-s),i%2))
    return {k:word(v) for k,v in out.items()} | {'Exact':exact}


CANCEL = [(0,128,1),(0,33,32),(95,15,127),(1,0,2),(16,0,17),(63,255,128),(32,0,48)]


def probes():
    a,b,t = -11/256,-2**-13,-3*2**-31
    mid = [{0:a,1:b,h:t,h+1:t} for h in (2,32,128)]
    mid += [{0:t,1:t,2:a,3:b},{0:a,1:b,47:t,48:t}]
    cancel = [{i:2**26,j:1,k:-2**26} for i,j,k in CANCEL]
    return mid+cancel


def signatures(K):
    codes={}
    for i,items in enumerate(probes()):
        row = [items.get(j,0) for j in range(K)]
        expected = [0xbd30,0xbd31] if i<5 else [0,0x3f80]
        for key,w in models(row).items():
            codes[key] = codes.get(key,"")+str(expected.index(w))
    return codes


def distance(s,t):
    return sum(a!=b for a,b in zip(s,t,strict=True))


def panel():
    a,b=signatures(896),signatures(1280)
    assert a==b
    for name,s in a.items():
        print(f"{name:6} {s[:5]} {s[5:8]} {s[8:]}")
    print("Minimum Hamming distance",min(distance(i,j) for i,j in combinations(a.values(),2)))
    core = ['L','Tree','C16','S16','S32','S64','S128','Exact']
    assert len({a[name][5:8] for name in core})==8
    assert a['Rev'][5:8]==a['S128'][5:8] and a['Rev'][8:]!=a['S128'][8:]
    assert [a[key][:5] for key in ('S32','S128','Far32','L','C16','C32')]==[
        "10010","11011","00000","00010","11110","11111"]
    return a

def discriminate(codes):
    assert len(set(codes.values()))==len(codes)==11
    assert min(distance(s,t) for s,t in combinations(codes.values(),2))==2
    for indices in combinations(range(12),4):
        assert len({tuple(row[j] for j in indices) for row in codes.values()})<11
    valid = [cols for cols in combinations(range(12),5)
             if len({tuple(row[j] for j in cols) for row in codes.values()})==11]
    assert len(valid)==18 and valid[0]==(0,4,5,7,8)
    print("First of 18 separating five-probe subsets (one-based)",[j+1 for j in valid[0]])
    for s in codes.values():
        for i in range(12):
            assert s[:i]+str(1-int(s[i]))+s[i+1:] not in codes.values()


def controls():
    # An exact sum and two possible FP32 trees on the same dyadic inputs.
    for v,expected in [([1,2**-8,2**-24,2**-24],[0x3f80,0x3f81,0x3f81]),
                       ([1,2**-24,2**-8,2**-24],[0x3f80,0x3f80,0x3f81])]:
        pred=models(v+[0]*892)
        assert [pred[k] for k in ('L','Tree','Exact')]==expected
    long_row=[1.,2**-8]+[2**-24]*1278
    assert models(long_row)['Exact']==0x3f81 and word(fold(long_row))==0x3f80
    # Depth-only uncertainty and correlated failures are separate questions.
    u=Fraction(1,2**24)
    gamma=1279*u/(1-1279*u)
    ratio=1278*u/(gamma*sum(map(Fraction,long_row)))
    assert Fraction(994,1000)<ratio<Fraction(996,1000)
    same=Fraction(1,50)
    assert same < 1-(1-same)**896 < 1
    print("Long witness relative margin",round(float(ratio),7),"joint fallback on equal events",float(same))
    mid=Fraction(-353,8192)
    same=[1.,-2**-27,-1.,-176/4096,-1/8192]
    reorder=[same[j] for j in (0,2,1,3,4)]
    wrong=[same[j] for j in (0,2,3,4)]
    assert Fraction(fold(same))==mid and Fraction(fold(reorder))==mid-Fraction(1,2**27)
    assert [word(fold(v)) for v in (same,reorder,wrong)]==[0xbd30,0xbd31,0xbd30]
    def digits(m,e,n,k):
        N,K = (1280,896) if m==2 else (896,1280)
        a=((64*m+e)*N+n)*K+k
        z=[(a//128**h)%128+1 for h in range(4)]
        assert sum((d-1)*128**i for i,d in enumerate(z))==a
        return z
    assert digits(0,4,71,128)==[1,72,30,3]
    assert digits(0,4,71,129)==[2,72,30,3]
    assert digits(0,4,70,128)[1]==62
    assert 3*64*896*1280<128**4
    values=[d*256**u for d in range(1,129) for u in range(12)]
    assert len(set(values))==1536 and all(value(word(v))==v for v in values)
    print("Two midpoint counterexamples, two indistinguishable faults, four digits and 1,536 exact scales passed")


def counts():
    z=load("trial-6")
    assert z["eligible"]==["gather"] and z["counts_ok"] and z["first"]["grid"]==dict(
        case="forced-one",row=0,stage="gate",offset=1863,expected=48433,actual=48432)
    assert not any(name.startswith("grid") for blocks in load("trial-7")["blocks"].values()
                   for block in blocks for name,_ in block)
    total=Counter()
    regular={}
    for key,slot in [('w09',2),('w02',5)]:
        visits=load("trial-"+str(slot))
        layers=load("routes-"+key)["ids"]
        stats=Counter()
        cache={}
        cursor=0
        for t,_,_,d in visits["rounds"]:
            name=key+'-'+str(t)
            n=1+int(d is not None)
            regular[name]=n
            row=z["cases"][name]
            assert row["rows"]==n
            arms=row["variants"]
            assert arms["gather"]==[row["reference"],[0]*7]
            if n==2:
                assert all(arms[a]==arms[a+"-split"] for a in ("grid","gather"))
            ref,v=arms["grid"]
            assert (ref==row["reference"])==(not any(v))
            stats["rounds"]+=1
            stats["bad"]+=int(any(v))
            stats["gate_rounds"]+=int(bool(v[0]))
            stats["gate_words"]+=v[0]
            stats["late"]+=int(v[-1]>0)
            stats["gate_or_up"]+=int(bool(v[0] or v[1]))
            if not any(v[:4]):
                stats["four_clean"]+=1
                stats["down_first"]+=int(v[4]>0)
                stats["down_first_final"]+=int(v[4]>0 and v[6]>0)
            if v[3]==0:
                stats["product_clean"]+=1
                stats["down_changed"]+=int(v[4]>0)
                stats["down_words"]+=v[4]
                stats["single_down"]+=int(n==1 and v[4]>0)
            layers1=layers[0][cursor:cursor+n]
            kind="pair" if n==2 else "one"
            stats[kind+"_visits"]+=6*n
            stats[kind+"_bad"]+=int(any(v))
            for pos,new in enumerate(layers1):
                old=cache.get((n,pos),())
                stats[kind+"_same"]+=sum(x==y for x,y in zip(old,new))
                stats[kind+"_retained"]+=len(set(old)&set(new))
                cache[n,pos]=new
            if n==2:
                for layer,ids in enumerate(layers):
                    a,b=ids[cursor:cursor+2]
                    assert len(set(a))==len(set(b))==6
                    shared=set(a)&set(b)
                    # Row zero owns the selected tile and both outputs when shared.
                    owners=[[(0,j)]+([(1,b.index(e))] if e in shared else []) for j,e in enumerate(a)]
                    owners += [[(1,j)] for j,e in enumerate(b) if e not in shared]
                    assert len(owners)==12-len(shared)
                    assert sorted(pair for group in owners for pair in group)==[(i,j) for i in range(2) for j in range(6)]
                    stats["pairs"]+=1
                    stats["overlap"]+=len(shared)
                    stats["disjoint"]+=int(not shared)
                    if layer==0:
                        stats["layer1_overlap"]+=len(shared)
                        stats["layer1_apart"]+=int(not shared)
            cursor+=n
        assert len(layers)==11 and all(len(v)==cursor for v in layers)
        assert stats["gate_or_up"]+stats["down_first"]==stats["bad"]
        print(key,json.dumps(dict(stats),sort_keys=True))
        total.update(stats)
    assert (stats["gate_rounds"],stats["gate_words"])==(1041,1552)
    assert len(regular)==2070 and sum(regular.values())==3469
    assert len(z["cases"])==len(regular)+16 and all(k in regular or k.startswith("forced-") for k in z["cases"])
    assert [total[k] for k in ("bad","late","gate_or_up","four_clean","down_first","down_first_final",
            "product_clean","down_changed","down_words","single_down","pairs","overlap","disjoint")]==[
                1951,451,1661,409,290,16,471,331,623,145,15389,9939,9630]
    print("all",json.dumps(dict(total),sort_keys=True))
    assert [total[k] for k in ("one_same","one_retained","pair_same","pair_retained")]==[100,240,765,2257]
    print("Whole-round correction. Fraction of equal-cost reference work left for the custom attempt")
    for k in ("one","pair"):
        n=total[k+"_visits"]//(6 if k=="one" else 12)
        print(k,n,total[k+"_bad"],round(1-total[k+"_bad"]/n,6))
    print("Layer 1 ideal common weight-set fraction",total["layer1_overlap"]/(12*1399))


if __name__=="__main__":
    discriminate(panel())
    controls()
    counts()
