"""One-layer replay. References and prefix tensors live only inside the leased process."""
from hashlib import sha256
from math import sqrt
from time import monotonic_ns as now

from audit import GIB, publish, require
from positions import ARMS, LAYER, N, ORDERS, P


class Engine:
    """One consecutive, prevalidated request at a single layer and fixed device."""
    def __init__(self, ds, arm):
        self.ds = ds
        self.arm = arm
        self.table = self.indices = self.rank = None
        self.builds = 0
        self.ranges = 0

    def index(self, x, width, rank=False):
        prior = self.rank if rank else self.indices
        if self.arm == "vectors" and prior is not None and prior.numel() == width:
            return prior
        self.ranges += 1
        if rank:
            v = torch.arange(1, width+1, dtype=x.dtype, device=x.device).view(-1,1,1).transpose(0,-1)
            if self.arm == "vectors":
                self.rank = v
        else:
            v = torch.arange(width, device=x.device)
            if self.arm == "vectors":
                self.indices = v
        return v

    def build(self, row, scale):
        # Preserve the full padded reduction shape and operation order (native lines 392–408).
        k = row.ik
        b, s, d = k.shape
        n = row.width
        real = k.new_ones(b, s, dtype=torch.bool)
        pad = n*32-s
        if pad:
            k = torch.nn.functional.pad(k, (0,0,0,pad))
            real = torch.nn.functional.pad(real, (0,pad), value=False)
        else:
            k = k[:, :n*32]
        k = k.view(b,n,32,d)
        mask = real.view(b,n,32)
        h = row.router.head_cls.to(k.dtype).view(1,1,1,d)
        limit = self.ds._ACT_CLAMP
        a = ((k*h).sum(-1)*scale).clamp(-limit,limit)
        high = torch.where(mask,a,a.new_full((), torch.finfo(a.dtype).min)).amax(-1, keepdim=True)
        high = torch.where(mask.any(-1,keepdim=True),high,torch.zeros_like(high))
        e = torch.exp(a-high)*mask.to(a.dtype)
        weights = e/e.sum(-1, keepdim=True).clamp_min(1e-6)
        summary = torch.nan_to_num((weights.unsqueeze(-1)*k).sum(2),nan=0.,posinf=0.,neginf=0.)
        self.builds += 1
        return summary, mask.any(-1)

    def score(self, row):
        scale = 1.0/sqrt(row.ik.shape[-1])
        ids = self.index(row.ik,row.width)
        if self.arm != "summaries" or self.table is None or self.table[0].shape[1] != row.width:
            self.table = self.build(row,scale)
        summary, chunk = self.table
        limit = self.ds._ACT_CLAMP
        score = torch.matmul(row.iq[:,0:1],summary.transpose(-1,-2))*scale
        score = score.clamp(-limit,limit)
        block = row.qp[:,0:1]//32
        keep = (ids[None,None,:] <= block[:,:,None]-4) & chunk[:,None,:]
        return torch.cat([score.masked_fill(~keep,self.ds._SCORE_NEG)],dim=1)

    def entmax(self, x):
        # Inference-only reproduction of dash_attention.py lines 772–800.
        x = (x-x.max(dim=-1,keepdim=True)[0])/2
        y = torch.sort(x,descending=True,dim=-1)[0]
        rank = self.index(x,x.size(-1),True)
        mean = y.cumsum(-1)/rank
        second = (y**2).cumsum(-1)/rank
        ss = rank*(second-mean**2)
        tau = mean-torch.sqrt(torch.clamp((1-ss)/rank,0))
        count = (tau<=y).sum(-1).unsqueeze(-1).clamp(min=1)
        threshold = tau.gather(-1,count-1)
        return torch.clamp(x-threshold,min=0)**2

    def select(self, score, allow, p):
        remote = score > self.ds._SCORE_NEG*0.5
        valid = remote if allow is None else remote & allow
        valid = torch.where(~valid.any(-1,keepdim=True),remote,valid)
        neg = self.ds._ENTMAX_NEG
        x = torch.where(valid,score*p["idx_scale"],score.new_full((),neg))
        x = torch.nan_to_num(x,nan=neg,posinf=neg,neginf=neg)
        n, m = x.shape[-1], int(p["topm"])
        m = max(1,min(m,n)) if m>0 else n
        values, indices = x.topk(m,dim=-1)
        prior = self.entmax(values)
        ok = valid.gather(-1,indices)
        k = max(1,min(int(p["K"]),m))
        indices, prior, ok = indices[...,:k],prior[...,:k],ok[...,:k]
        logs = torch.log(prior.clamp_min(p["floor"]))
        count = ok.sum(-1,keepdim=True).clamp(min=1)
        mean = torch.where(ok,logs,torch.zeros_like(logs)).sum(-1,keepdim=True)/count
        bias = torch.where(ok,(logs-mean)*(1.0/p["sigma"]),torch.zeros_like(logs))
        return indices,bias.float(),ok

    def step(self, row):
        if self.arm == "native":
            score = self.ds._block_scores_infer(row.router,row.iq,row.ik,row.qp,row.width)
            chosen = self.ds._infer_route_select(score,row.cand,row.params)
        else:
            score = self.score(row)
            chosen = self.select(score,row.cand,row.params)
        output = self.ds._decode_attend(*row.att,*chosen,*row.tail)
        return (score,*chosen,output), self.table


def same(a,b,where):
    require(a.shape==b.shape and a.dtype==b.dtype and a.device==b.device and
            torch.equal(a.contiguous().view(torch.uint8),b.contiguous().view(torch.uint8)),where)


def reference(r):
    return (r.score,*r.decision,r.output)


def inspect_rows(rows):
    require(len(rows)==N, "prefix length")
    digest = sha256()
    for i,r in enumerate(rows):
        p = i+P
        require(r.pos==p==r.qp.item() and r.router.stage0=="head_cls"
                and r.router.block_size==r.tail[1]==32 and r.router.local_blocks==4
                and r.router.head_cls is rows[0].router.head_cls and r.router.q_chunk>0
                and r.iq.shape==(1,1,128) and r.ik.shape==(1,p+1,128)
                and r.iq.dtype==r.ik.dtype==torch.float32 and r.width==p//32+1
                and r.att[1].shape[2]==r.att[2].shape[2]==p+1 and r.tail[2]==128
                and r.params==rows[0].params and r.score.shape==(1,1,r.width)
                and (r.cand is None or r.cand.shape==r.score.shape), "prefix contract")
        if i:
            same(r.ik[:,:-1],rows[i-1].ik,"history changed")
        for x in reference(r):
            digest.update(x.contiguous().view(torch.uint8).cpu().numpy().tobytes())
    return digest.hexdigest()


def edges(ds, row):
    # Force ties, fallback, changed page eligibility, and an entirely empty remote set.
    x = torch.zeros_like(row.score)
    masks = [None,torch.zeros_like(x,dtype=torch.bool),torch.ones_like(x,dtype=torch.bool)]
    for start in (0,1):
        mask = torch.zeros_like(x,dtype=torch.bool)
        mask[...,start] = True
        masks.append(mask)
    trials = 0
    for arm in ARMS[1:]:
        trial = Engine(ds,arm)
        for score in (x,torch.full_like(x,ds._SCORE_NEG)):
            for mask in masks:
                expected = ds._infer_route_select(score,mask,row.params)
                for a,b in zip(trial.select(score,mask,row.params),expected,strict=True):
                    same(a,b,"selector edge")
                trials += 1
    return trials


def sequence(ds,rows,arm):
    torch.cuda.synchronize()
    begin = now()
    engine = Engine(ds,arm)
    results = [engine.step(r) for r in rows]
    torch.cuda.synchronize()
    end = now()
    for r,(actual,table) in zip(rows,results,strict=True):
        for kind,a,b in zip(("score","index","bias","valid","attention"),actual,reference(r),strict=True):
            same(a,b,f"{arm} position {r.pos} {kind}")
        if table is not None:
            same(table[0][:,:-1],r.summary[:,:-1],f"{arm} completed summaries {r.pos}")
            same(table[1],r.chunk,f"{arm} presence {r.pos}")
    require(engine.builds==dict(native=0,fresh=N,vectors=N,summaries=13)[arm],"rebuild count")
    require(engine.ranges==dict(native=0,fresh=N*2,vectors=21,summaries=N*2)[arm],"range count")
    peak = torch.cuda.max_memory_reserved()
    require(peak<=12*GIB,"replay peak")
    return dict(arm=arm, begin=begin, end=end, checked=now(), verified_rows=N,
                research_builds=engine.builds, research_vectors=engine.ranges, peak=peak)


def run(ds,rows,folder):
    global torch
    import torch
    begin = now()
    publish(folder/"bench-start.json",dict(mono=begin,layer=LAYER))
    with torch.no_grad(), torch.autocast(device_type="cuda",enabled=False):
        digest = inspect_rows(rows)
        count = edges(ds,rows[0])
        for i,order in enumerate((ARMS,*ORDERS)):
            attempts = []
            for arm in order:
                publish(folder/f"attempt-{i}-{arm}.json",dict(mono=now(),arm=arm,block=i))
                result = sequence(ds,rows,arm)
                publish(folder/f"pass-{i}-{arm}.json",result)
                attempts.append(result)
            publish(folder/f"bench-{i:02d}.json",dict(block=i,results=attempts,
                    reference_sha256=digest, edge_trials=count))
    require(now()-begin<=600*10**9,"replay timeout")
