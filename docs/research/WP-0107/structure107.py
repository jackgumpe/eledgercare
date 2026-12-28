"""Structural comparisons of inferred trees. Operates on CPU after the live series."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import base64
import zlib
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from triple107 import reconstruct, paths, classify

def topology(k, edges):
    # Use canonical leaf sets to compare trees, ignoring orientation and node numbering.
    pool = [1<<i for i in range(k)]
    for a,b in edges:
        assert 0<=a<len(pool) and 0<=b<len(pool) and not (pool[a]&pool[b])
        pool.append(pool[a]|pool[b])
    assert pool[-1]==(1<<k)-1 and len(pool)==2*k-1
    return set(pool[k:])


def mimic(k, form):
    edge = []
    def join(a,b):
        if a is None:
            return b
        if b is None:
            return a
        edge.append([a,b])
        return k+len(edge)-1
    def fold(xs):
        y = None
        for x in xs:
            y = join(y,x)
        return y
    def tree(xs,far=False):
        z = list(xs)
        z += [None]*((1<<(len(z)-1).bit_length())-len(z))
        while len(z)>1:
            h=len(z)//2
            a,b=(z[:h],z[h:]) if far else (z[::2],z[1::2])
            z=[join(u,v) for u,v in zip(a,b)]
        return z[0]
    xs=list(range(k))
    if form=="L":
        fold(xs)
    elif form=="Rev":
        fold(xs[::-1])
    elif form=="Tree":
        tree(xs)
    elif form=="Half":
        join(fold(xs[:k//2]),fold(xs[k//2:]))
    elif form=="Grouped128":
        lanes = [fold(xs[j::128]) for j in range(128)]
        tree([fold(lanes[j:j+8]) for j in range(0,128,8)],True)
    elif form[0]=="C":
        n = int(form[1:])
        fold(tree(xs[i:i+n]) for i in range(0,k,n))
    else:
        n = int(form.removeprefix("Far").removeprefix("S"))
        tree([fold(xs[i::n]) for i in range(n)],form.startswith("Far"))
    return edge


def compare(k, edges):
    actual = topology(k, edges)
    return {form:len(actual & topology(k,mimic(k,form))) for form in
            ("L","Rev","Tree","C16","C32","S16","S32","Far32","S64","S128","S256","C256","Half","Grouped128")}


def implied(k, edges, terms):
    # Synthetic probes here use powers of two and exact multiples only.
    buf = [float(terms.get(i,0)) for i in range(k)]
    for a,b in edges:
        buf.append(struct.unpack(">f",struct.pack(">f",buf[a]+buf[b]))[0])
    u = struct.unpack(">I",struct.pack(">f",buf[-1]))[0]
    return (u+32767+((u>>16)&1))>>16


def summary(k, edges):
    full = topology(k,edges)
    equivalence = compare(k,edges)
    by_size = {}
    for group in full:
        n = group.bit_count()
        by_size[n] = by_size.get(n,0)+1
    # Follow leaf 0 towards the root. Print distinct merge gaps and cluster sizes.
    chain = [1]+sorted([v for v in full if v&1],key=int.bit_count)
    increments = [((b^a)&-(b^a)).bit_length()-1 for a,b in zip(chain,chain[1:])]
    ident = sha256(b"".join(v.to_bytes((k+7)//8,"little") for v in sorted(full))).hexdigest()
    return dict(id=ident, matches=[f for f,v in equivalence.items() if v==k-1],
                common=equivalence, sizes=by_size,
                path0=[x.bit_count() for x in chain], joins0=increments)


def predicted_panel(k, name, edges, raw):
    # Independent sparse witnesses at both matrix sizes.
    t, a, b = -3*2**-31,-11/256,-2**-13
    samples = [{0:a,1:b,h:t,h+1:t} for h in (2,32,128)]
    samples += [{0:t,1:t,2:a,3:b},{0:a,1:b,47:t,48:t}]
    for i,j,l in ((0,128,1),(0,33,32),(95,15,127),(1,0,2),(16,0,17),
                  (63,255,128),(32,0,48),(0,256,1),(512,0,768),(k//2,0,k//2+1)):
        samples.append({i:2**26,j:1,l:-2**26})
    samples += [{0:v*sign,1:2**-8*sign} for sign in (1,-1) for v in (1,129/128)]
    samples += [{0:1,128:-2**-27,256:-1,384:-11/256,512:-2**-13},{k-1:1},{k-1:-1}]
    words = [implied(k,edges,v) for v in samples]
    n = 896 if k==1280 else 1280
    expected = b"".join(struct.pack("<H",w)*(6*n) for w in words)*2
    offset = 0 if name=="native" else len(expected)
    assert len(raw)==2*len(expected)
    assert raw[offset:offset+len(expected)]==expected
    return len(expected)//2


def verify():
    root = Path(__file__).resolve().parent
    data = json.loads((root/"evidence/trial-8.json").read_bytes())["trees"]
    panel = json.loads((root/"evidence/trial-7.json").read_bytes())["widths"]
    result = {}
    for key,row in data.items():
        k = int(key)
        raw = zlib.decompress(base64.b64decode(panel[key]["words"]))
        result[key+"-forward-fixture"] = reconstruct(k,lambda batch:[t.index(max(t)) for t in batch])["status"]
        for name,s in row.items():
            if s["status"]=="survived":
                report = summary(k,s["edges"])
                model, = report["matches"]
                branch = mimic(k,model)
                trail = paths(k,branch)
                # Compare every measured outlier label, including the held-out batch.
                answer = iter(s["answers"])
                def replay(batch):
                    predicted = classify(trail,batch)
                    assert next(answer)=="".join(map(str,predicted))
                    return predicted
                inferred = reconstruct(k,replay)
                assert next(answer,None) is None and inferred["edges"]==s["edges"]
                report["panel_words_matched"] = predicted_panel(k,name,branch,raw)
                result[key+"-"+name] = report
        if all(s["status"]=="survived" for s in row.values()):
            trees = [topology(k,row[x]["edges"]) for x in ("native","grid")]
            result[key+"-shared"] = len(trees[0] & trees[1])
    return result


if __name__=="__main__":
    print(json.dumps(verify(),sort_keys=True,indent=2))
