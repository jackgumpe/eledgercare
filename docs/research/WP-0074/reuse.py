"""Scoped decode-only substitution in the isolated worker. The original prefill stays live."""
from contextlib import contextmanager
from types import FunctionType, SimpleNamespace

from audit import require
from series import DEPTH, refresh, check_cutoff
from local_ocr.observer import TargetSpec
import bench


class Request:
    def __init__(self, ds, routers, start, n):
        self.start, self.n = start, n
        require(len(routers)==DEPTH and len({id(r) for r in routers})==DEPTH, "router mapping")
        self.index = {id(r):i for i,r in enumerate(routers)}
        self.heads = [r.head_cls for r in routers]
        self.engines = [bench.Engine(ds,"summaries") for _ in routers]
        self.refresh = [[] for _ in routers]
        self.calls = 0

    def score(self,router,idx_q,idx_k,q_pos,nblk):
        # Same five arguments and one score role in the stock observer.
        step,i = divmod(self.calls,DEPTH)
        p = self.start+step
        require(step<self.n and self.index[id(router)]==i and router.head_cls is self.heads[i]
                and router.stage0=="head_cls" and router.block_size==32 and router.local_blocks==4
                and router.index_dim==128 and router.q_chunk>0
                and idx_k.shape==(1,p+1,128) and idx_q.shape==(1,1,128) and nblk==p//32+1
                and idx_k.dtype==idx_q.dtype==bench.torch.float32 and q_pos.shape==(1,1)
                and idx_k.device==idx_q.device==q_pos.device==router.head_cls.device, "decode contract")
        engine = self.engines[i]
        previous = engine.builds
        result = engine.score(SimpleNamespace(iq=idx_q,ik=idx_k,qp=q_pos,width=nblk,router=router))
        if engine.builds!=previous:
            self.refresh[i].append(p)
        self.calls += 1
        return result

    def records(self):
        N = self.n
        REFRESH = refresh(self.start, N)
        require(self.calls==N*DEPTH, "decode length")
        records = []
        for i,(builds,ranges,uncached) in enumerate(self.stats):
            require(self.refresh[i]==REFRESH and builds==len(REFRESH)
                    and ranges==N and uncached, "reuse scope")
            records.append(dict(layer=i,calls=N,builds=builds,hits=N-builds,
                                positions=self.refresh[i],block_vectors=ranges))
        return records

    def clear(self):
        self.stats = [(e.builds,e.ranges,e.indices is e.rank is None) for e in self.engines]
        require(len(self.stats)==DEPTH, "missing engines")
        for engine in self.engines:
            engine.table = None
        self.engines.clear()
        self.index.clear()
        self.heads.clear()


@contextmanager
def install(ds, watch, treated, original, start, n):
    """Copy the decode function's globals, replacing just its score dependency for one call."""
    stock, scores, select, attend = original
    require(ds._dash_decode_forward is stock and ds._block_scores_infer is scores
            and ds._infer_route_select is select and ds._decode_attend is attend, "dirty entry")
    if not treated:
        yield None
        return
    request = Request(ds,[layer.dash_router for layer in watch.layers], start, n)
    code = Request.score.__code__
    require(code not in watch.targets and stock.__globals__ is vars(ds)
            and stock.__closure__ is None and stock.__defaults__ is None, "private decode")
    # The stock prefill keeps its normal event. Charge one observer visit for each cached score.
    watch.targets[code] = TargetSpec(__name__,Request.score.__qualname__,"_block_scores_infer")
    private = dict(vars(ds),_block_scores_infer=bench.torch.no_grad()(request.score))
    alternate = FunctionType(stock.__code__,private,stock.__name__)
    try:
        ds._dash_decode_forward = alternate
        yield request
        require(ds._dash_decode_forward is alternate and ds._block_scores_infer is scores,
                "substitution changed")
    finally:
        ds._dash_decode_forward = stock
        request.clear()
        private.clear()
        # Witness.__exit__ must have run while this target was still registered.
        del watch.targets[code]


def cutoff(ds, device):
    """Force a tie straddling top-16, new eligibility and a changing masked summary."""
    torch = bench.torch
    cfg = SimpleNamespace(block_size=32,local_blocks=4,stage0="head_cls",q_chunk=128,
                          head_cls=torch.zeros(128,device=device))
    params = dict(K=12,topm=16,sigma=1.,idx_scale=128/(128**.5),floor=.0001)
    keys = torch.zeros((1,642,128),device=device)
    keys[:,641,0] = 2.
    query = torch.ones((1,1,128),device=device)
    engine = bench.Engine(ds,"summaries")
    widths,counts = [],[]
    trials = stale = 0
    for p in (639,640,641):
        n = p//32+1
        widths.append(n)
        row = SimpleNamespace(router=cfg,iq=query,ik=keys[:,:p+1],qp=torch.tensor([[p]],device=device),width=n)
        expected = ds._block_scores_infer(cfg,query,row.ik,row.qp,n)
        actual = engine.score(row)
        bench.same(expected,actual,"cutoff score")
        counts.append(int((actual>ds._SCORE_NEG*.5).sum().item()))
        if p==641:
            fresh = bench.Engine(ds,"fresh")
            fresh.score(row)
            require(fresh.table[0][0,-1,0].item()==1. and engine.table[0][0,-1,0].item()==0.,
                    "stale column example")
            stale += 1
        none = torch.zeros_like(actual,dtype=torch.bool)
        first,last = none.clone(),none.clone()
        first[...,0] = True
        last[...,16] = True
        for mask in (None,none,~none,first,last):
            native = ds._infer_route_select(expected,mask,params)
            treated = ds._infer_route_select(actual,mask,params)
            for a,b in zip(native,treated,strict=True):
                bench.same(a,b,"cutoff decision")
            if mask is last and p>=640:
                require(treated[2].sum().item()==1 and treated[0][treated[2]].item()==16,
                        "changed candidate")
            if mask is none or (mask is last and p==639):
                require(treated[2].sum().item()==12,"empty intersection fallback")
            trials += 1
    result = dict(positions=[639,640,641],widths=widths,eligible=counts,builds=engine.builds,
                  mask_cases=trials,stale_masked=stale)
    check_cutoff(result)
    return result
