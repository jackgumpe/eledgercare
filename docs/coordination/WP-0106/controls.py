"""Additional controls from independent reviews /005 and /006. Synthetic CPU only."""
from pathlib import Path
from struct import pack, unpack
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0106"))
from check import panel, probes, tree, fold, word, f32, value


def digits(a):
    return tuple(1+((a>>i)&127) for i in (0,7,14,21))


def sweep():
    count=0
    for m,(N,K) in enumerate([(896,1280),(896,1280),(1280,896)]):
        # The column-5 error passes the tile endpoints and the dense alternating row.
        endpoints={k for k in range(K) if k%128 in (0,127)}
        assert not {5,7}&endpoints
        signed=[(-1)**i for i in range(K)]
        signed[0]*=2
        bad=signed.copy()
        bad[5]=signed[7]
        assert sum(bad)==sum(signed)==1
        base=((64*m+4)*N+71)*K
        assert all((digits(base+c)==digits(base+(7 if c==5 else c))) for c in endpoints)
        assert digits(base+5)!=digits(base+7)
        for e in (0,4,63):
            for n in (0,70,71,N-1):
                start=((64*m+e)*N+n)*K
                assert len({digits(start+k) for k in range(K)})==K
                count+=K
        print("Digit sweep per fixed route, projection",m,"passes",4*K)
    print("Sampled exact four-digit address tuples",count)


def trunc(f):
    return unpack(">I",pack(">f",f))[0]>>16


def cast():
    for k in (896,1280):
        for r in probes():
            terms=[r.get(j,0) for j in range(k)]
            y=tree([fold(terms[i::32]) for i in range(32)],True)
            assert word(y)==trunc(y),"Far32 counterexample"
    for sign in [1,-1]:
        words=[]
        for start in (1,1+2**-7):
            x=sign*(start+2**-8)
            assert f32(x)==x and value(word(start))==start
            words.append((word(x),trunc(x)))
        flag=0x8000 if sign<0 else 0
        assert words==[(flag+0x3f80,flag+0x3f80),(flag+0x3f82,flag+0x3f81)]
    print("Far32 has identical words for two conversions on the 12 probes at both widths")
    print("Positive and negative BF16 midpoints separate nearest-even from truncation")


def high_columns():
    # /006 asks for data beyond column 255 and across the two true half widths.
    # This is a challenge to identification, not the signature dictionary.
    for K in (896,1280):
        h=K//2
        def variants(items):
            terms=[items.get(i,0) for i in range(K)]
            return tuple(map(word, (
                tree(terms),
                tree([fold(terms[i::256]) for i in range(256)]),
                fold(tree(terms[i:i+256]) for i in range(0,K,256)),
                fold(terms),
                f32(fold(terms[:h])+fold(terms[h:])),
            )))
        for row in probes():
            a,b,c,d,e=variants(row)
            assert a==b==c and d==e
        extra=[(0,256,1),(512,0,768),(h,0,h+1)]
        results=[]
        for i,j,k in extra:
            words=variants({i:2**26,j:1,k:-2**26})
            results.append(tuple((0,0x3f80).index(w) for w in words))
        a,b,c,d,e=zip(*results)
        assert len({a,b,c})==3 and d!=e
        print("K",K,"Tree/S256/C256/L/two half-folds",["".join(map(str,v)) for v in (a,b,c,d,e)])


def rotate():
    sig=panel()
    # At this boundary no two tiles mimic a third listed model. They can
    # instead hide a real order change at the second tile.
    assert not any(sig[a][:9]+sig[b][9:]==sig[c] for a in sig for b in sig
                   for c in sig if len({a,b,c})==3)
    a,b="S16","Far32"
    assert sig[a][:9]+sig[b][9:]==sig[a]!=sig[b]
    print("Mixed outputs 71..79 and 80..82",a,b,"mimic",a)
    for width in (896,1280):
        for n in range(width):
            assert sorted((n+t)%12 for t in range(12))==list(range(12))
            seq=sig[a if n//16%2==0 else b]
            by_probe=[None]*12
            for t in range(12):
                j=(n+t)%12
                by_probe[j]=seq[j]
            assert ''.join(by_probe)==seq
    print("All 2,176 positions see all 12 probes. The rotation recovers each model by position.")


if __name__=='__main__':
    sweep()
    cast()
    rotate()
    high_columns()
