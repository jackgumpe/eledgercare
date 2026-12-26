"""One private graph per router. No references to growing history during capture."""
from contextlib import contextmanager
import hashlib
import weakref
from time import monotonic_ns as now

from experiment import DEPTH, N, SCHEDULE, lifecycle, OWNER
from allocator import Labels
from audit import require


def signature(xs):
    return [[list(t.shape),str(t.dtype),str(t.device),list(t.stride())] for t in xs]


class Projection:
    def __init__(self,torch,router,original,xs):
        self.router=router
        self.spec=signature(xs)
        self.buffers=tuple(t.clone() for t in xs)
        h,c,s=self.buffers
        for _ in range(3):
            original(router,h,(c,s))
        torch.cuda.synchronize()
        self.graph=torch.cuda.CUDAGraph()
        self.graph.capture_begin()
        try:
            self.outputs=original(router,h,(c,s))
        finally:
            self.graph.capture_end()
        self.count=0
        # Include the first device launch in setup. Validate independently on fresh data.
        self.graph.replay()
        torch.cuda.synchronize()

    def run(self,router,h,pe):
        xs=(h,*pe)
        require(self.router is router and signature(xs)==self.spec,"router or layout drift")
        for buf,x in zip(self.buffers,xs,strict=True):
            buf.copy_(x)
        self.graph.replay()
        self.count+=1
        q,k=self.outputs
        return q.clone(),k.clone()


def checked_bytes(torch,actual,expected):
    require(signature(actual)==signature(expected) and len(actual)==2,"projection type")
    for a,b in zip(actual,expected):
        require(a.shape==(1,1,128) and a.dtype==torch.float32 and
                torch.equal(a.contiguous().view(torch.uint8),b.contiguous().view(torch.uint8)),
                "projection bytes")


class Study:
    """Only the graph and stream lifetimes vary. Request histories are always new."""
    def __init__(self,torch,ds):
        self.torch,self.ds=torch,ds
        self.original=ds._router_qk
        self.stream=torch.cuda.current_stream()
        self.graphs=[]
        self.side=None
        self.bank=None
        self.held={}
        self.labels=Labels(self.stream)
        self.reusable=None
        self.refs=[]

    def capture(self,i,router,xs,slot):
        t=self.torch
        start=now()
        require(i==len(self.graphs) and i<DEPTH and
                all(x.is_cuda and x.is_contiguous() for x in xs) and
                not t.is_grad_enabled() and not t.is_autocast_enabled("cuda"),"capture contract")
        # The live producer is on the original stream. Drain before any side-stream read.
        t.cuda.synchronize()
        if i==0:
            require(self.bank is None and self.side is None,"bank present")
            self.bank=slot
            if OWNER[slot]=="S":
                if self.reusable is None:
                    self.reusable=t.cuda.Stream()
                self.side=self.reusable
            else:
                self.side=t.cuda.Stream()
            require(self.side!=self.stream,"side stream")
        with t.cuda.stream(self.side):
            self.graphs.append(Projection(t,router,self.original,xs))
        require(t.cuda.current_stream()==self.stream,"stream not restored")
        return [start,now()]

    def dispose(self):
        start=now()
        self.torch.cuda.synchronize()
        self.held.clear()
        while self.graphs:
            g=self.graphs.pop()
            g.graph.reset()
            del g
        self.side=None
        self.bank=None
        self.torch.cuda.synchronize()
        return [start,now()]

    def empty(self):
        return not self.graphs and not self.held and self.side is self.bank is None

    @contextmanager
    def bind(self,slot,routers):
        case,mode=SCHEDULE[slot]
        require(mode in "DEFSP" and self.original is self.ds._router_qk and
                len(routers)==len({id(r) for r in routers})==DEPTH,"bind router identity")
        bank,expected,finish=lifecycle(slot)
        if expected:
            require(self.bank==bank and len(self.graphs)==DEPTH and
                    len(self.held)==(DEPTH if mode=="D" else 0),"bank continuity")
        else:
            require(self.empty(),"unreleased prior bank")
        env=self.ds._dash_decode_forward.__globals__
        require(env is not vars(self.ds) and env["_router_qk"] is self.original,"private decoder")
        graph=mode!="E"
        diag=mode=="D"
        n=N[case]
        visits=compared=rechecked=0
        before=self.graphs[0].count if self.graphs else 0
        require(before==expected and all(g.count==before for g in self.graphs),"incoming counts")
        spans=[]
        digests=[hashlib.sha256() for _ in range(DEPTH)] if diag else []

        def wrapped(router,h,pe):
            nonlocal visits,compared,rechecked
            step,i=divmod(visits,DEPTH)
            require(step<n and router is routers[i] and h.shape==(1,1,1280) and len(pe)==2 and
                    h.dtype==self.torch.bfloat16 and all(x.shape==(1,1,128) and
                    x.dtype==h.dtype and x.device==h.device for x in pe) and h.is_cuda and
                    self.torch.cuda.current_stream()==self.stream,"dense decode visit")
            if step==0 and before==0:
                spans.append(self.capture(i,router,(h,*pe),slot))
            output=self.graphs[i].run(router,h,pe)
            if diag:
                reference=self.original(router,h,pe)
                checked_bytes(self.torch,output,reference)
                compared+=1
                if i in self.held:
                    checked_bytes(self.torch,*self.held[i])
                    rechecked+=1
                self.held[i]=(output,reference)
                for x in output:
                    digests[i].update(x.contiguous().view(self.torch.uint8).cpu().numpy().tobytes())
            visits+=1
            return output

        chosen=wrapped if graph else self.original
        env["_router_qk"]=chosen
        ok=False
        try:
            yield
            require(env["_router_qk"] is chosen and self.ds._router_qk is self.original and
                    self.stream==self.torch.cuda.current_stream(),"projection binding")
            counts=[g.count for g in self.graphs]
            require(counts==([before+n]*DEPTH if graph else []) and
                    visits==(n*DEPTH if graph else 0),"all layer visits")
            hashes=[h.hexdigest() for h in digests]
            side=self.labels.side(self.side)
            pools=[self.labels.pool(g.graph.pool()) for g in self.graphs]
            # Weak references never keep graph inputs, outputs or graph objects alive.
            self.refs=[weakref.ref(x) for g in self.graphs for x in (g.graph,*g.buffers,*g.outputs)]
            live=self.labels.sample(self.torch)
            ok=True
        finally:
            env["_router_qk"]=self.original
            bank=self.bank
            disposal=self.dispose() if self.bank is not None and (finish or not ok) else []
        self.live=live
        self.released=self.labels.sample(self.torch)
        self.projection=dict(visits=visits,capture=spans,counts=counts,bank=bank,side=side,pools=pools,
            incoming=before,disposal=disposal,remaining=len(self.graphs),compared=compared,
            rechecked=rechecked,digests=hashes,restored=env["_router_qk"] is self.original)
