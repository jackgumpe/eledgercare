"""Fixed synthetic cancellation tests and CPU predictions. Never writes to model weights."""
import numpy as np
import torch
from torch.nn.functional import linear

from protocol107 import check
import slot
from triple107 import reconstruct, Unresolved

ROUTE = (3,63,4,1,0,2)


def matrix(triples, k):
    """For positions a,b,c score the pair excluding a, excluding b, then excluding c."""
    indices = np.array(triples, dtype=np.int64)
    mat = np.zeros((len(indices),3,k),dtype=np.float32)
    for i in range(3):
        for j,v in enumerate((1.,2.**26,-2.**26)):
            mat[np.arange(len(indices)),i,indices[:,(i+j)%3]] = v
    return mat.reshape(-1,k)


def decode(words):
    # Two placements and six slots by number of scalar probes.
    reference = words[0,0].reshape(-1,3)
    same = (words==words[:1,:1]).all((0,1)).reshape(-1,3).all(1)
    binary = ((reference==0)|(reference==0x3f80)).all(1)
    valid = binary & same & ((reference==0x3f80).sum(1)==1)
    if not valid.all():
        i = int(np.flatnonzero(~valid)[0])
        return None,dict(index=i,bad=int((~valid).sum()),changed=int((~same).sum()),
                         words=words[:,:,3*i:3*i+3].tolist())
    return np.argmax(reference,axis=1).tolist(),None


def scan(k, device):
    """A single input-width arena. Synthetic matrices only. No runtime invocation from CPU tests."""
    n = 896 if k==1280 else 1280
    down = k==896
    ids = torch.tensor([ROUTE],device=device)
    bank = torch.zeros((64,n,k),device=device,dtype=torch.bfloat16)
    x = torch.ones((1,6,k) if down else (1,k),device=device,dtype=torch.bfloat16)

    def execute(arm, mat):
        for e in ROUTE:
            bank[e].copy_(mat)
        if arm=="grid":
            return slot._linear(bank,x,ids,down)[0]
        return torch.cat([linear(x[0,i:i+1] if down else x,bank[e])
                          for i,e in enumerate(ROUTE)])

    def infer(arm):
        observed = []
        def query(triples):
            # At most one output matrix on device, shift every probe by half a matrix on repeat.
            pieces = []
            chunk = n//3
            for i in range(0,len(triples),chunk):
                data = matrix(triples[i:i+chunk],k)
                mat = torch.zeros((n,k),device=device,dtype=torch.bfloat16)
                mat[:len(data)].copy_(torch.from_numpy(data))
                first = execute(arm,mat)
                second = execute(arm,mat.roll(n//2,0)).roll(-(n//2),1)
                pieces.append(torch.stack((first,second))[:,:,:len(data)])
            words = torch.cat(pieces,dim=2).view(torch.int16).cpu().numpy().view(np.uint16)
            labels,failure = decode(words)
            if failure:
                observed.append(failure)
                raise Unresolved("unstable or nonbinary triples")
            observed.append("".join(map(str,labels)))
            return labels
        learned = reconstruct(k,query)
        learned["answers"] = observed
        return learned
    return {name:infer(name) for name in ("native","grid")}


def simulate(edges, terms):
    """One FP32 rounding per internal node, one nearest-even BF16 conversion at output."""
    k = len(terms)
    buf = np.empty(2*k-1,dtype=np.float32)
    buf[:k] = terms
    for i,(a,b) in enumerate(edges):
        buf[k+i] = buf[a]+buf[b]
    u = int(buf.view(np.uint32)[-1])
    check(u&0x7f800000 != 0x7f800000,"prediction overflow")
    return (u+0x7fff+((u>>16)&1))>>16


def challenge(acc, trees, tag, x, ids, bank, ref, grid, d10, diag):
    """First unequal coordinate for up to 64 contrasting rounds per window and projection."""
    window = tag.split("-")[0]
    for i,name in enumerate(("gate","up","down")):
        a = ref[4] if i==2 else ref[i]
        b = d10 if i==2 else grid[i]
        group = acc.setdefault(window+"-"+name,[])
        if not diag[i] or len(group)>=64:
            continue
        table = trees[str(896 if i==2 else 1280)]
        if not any(v["status"]=="survived" for v in table.values()):
            continue
        pos = torch.nonzero(a.view(torch.int16)!=b.view(torch.int16))[0].tolist()
        r,s,j = pos
        e = int(ids[r,s])
        terms = ((ref[3][r,s] if i==2 else x[r]).float().cpu().numpy()
                 * bank[name][e,j].float().cpu().numpy())
        obs = [int(t[r,s,j].view(torch.int16))&65535 for t in (a,b)]
        estimate = {arm:simulate(v["edges"],terms) for arm,v in table.items()
                    if v["status"]=="survived"}
        group.append(dict(case=tag,coordinate=pos,expert=e,actual=obs,predicted=estimate))
