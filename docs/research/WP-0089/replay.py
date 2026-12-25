"""One private graph per router. No references to growing history during capture."""
from contextlib import contextmanager
import hashlib
import sys
from time import monotonic_ns as now

from experiment import DEPTH, GIB, LOCAL, N, PREFIX, SIZE, check_bytes, local_result
from audit import encode, require, sha, publish, read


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


class Sample:
    def __init__(self):
        self.calls=[]
        self.seeds=[]

    def save(self,i,args,values,caller):
        if len(self.calls)<DEPTH:
            seed=caller.f_locals["past_kv"]._dash_idx_k[i]
            require(tuple(seed.shape)==(1,PREFIX,128),"prefill index shape")
            self.seeds.append(seed.clone())
        copies=tuple(x.clone() for x in args+values)
        require(signature(copies)==signature(args+values),"sample strides")
        self.calls.append(copies)


def compare(torch,sample,other):
    # Compare full contiguous integer views. Hashing only records a portable receipt.
    require(len(sample.calls)==len(other.calls)==SIZE and
            len(sample.seeds)==len(other.seeds)==DEPTH,"comparison length")
    def pack(data,i):
        rows=data.calls[i::DEPTH]
        require(len(rows)==N and all(len(r)==5 for r in rows),"sample width")
        return (data.seeds[i],*(torch.cat(col,dim=1) for col in zip(*rows,strict=True)))
    layers=[]
    for i in range(DEPTH):
        a0,a1=sample.calls[i],sample.calls[i+DEPTH]
        require(not torch.equal(a0[0],a1[0]) and not torch.equal(a0[4],a1[4]),"changing inputs")
        receipts=[]
        for j,(x,y) in enumerate(zip(pack(sample,i),pack(other,i),strict=True)):
            require(x.shape==y.shape and x.dtype==y.dtype and x.device==y.device,"type change")
            a=x.contiguous().view(torch.uint8)
            b=y.contiguous().view(torch.uint8)
            require(torch.equal(a,b),f"byte mismatch layer {i} field {j}")
            receipts.append(sha(a.cpu().numpy().tobytes()))
        layers.append(dict(layer=i,matched=True,sha256=receipts))
    result=dict(visits=SIZE,layers=layers)
    check_bytes(result)
    return result


class Study:
    def __init__(self,torch,ds,record):
        self.torch,self.ds,self.record=torch,ds,record
        self.original=ds._router_qk
        self.routers=[]
        self.graphs=[]
        self.sample=None
        self.stream=torch.cuda.current_stream()
        self.advance=False
        self.attend=ds._decode_attend

    def capture(self):
        t=self.torch
        t.cuda.synchronize()
        begin=now()
        side=t.cuda.Stream()
        require(side!=self.stream,"capture stream")
        with t.cuda.stream(side):
            for i,router in enumerate(self.routers):
                xs=self.sample.calls[i][:3]
                require(all(x.is_cuda and x.is_contiguous() for x in xs),"capture sample")
                self.graphs.append(Projection(t,router,self.original,xs))
        t.cuda.synchronize()
        end=now()
        require(len(self.graphs)==DEPTH and self.stream==t.cuda.current_stream(),"capture count")
        return [begin,end]

    def sweep(self,append,replay,save=False):
        t=self.torch
        history=list(self.sample.seeds)
        result=Sample() if save else None
        if save:
            result.seeds=list(history)
        calls=self.sample.calls
        routers=self.routers
        project=self.original
        t.cuda.synchronize()
        begin=now()
        for n,(h,c,s,_,_) in enumerate(calls):
            i=n%DEPTH
            if replay:
                q,k=self.graphs[i].run(routers[i],h,(c,s))
            else:
                q,k=project(routers[i],h,(c,s))
            if append:
                history[i]=t.cat([history[i],k],dim=1)
            if save:
                # Retain the *returned* tensors across every subsequent replay.
                result.calls.append((h,c,s,q,k))
        issued=now()
        t.cuda.synchronize()
        end=now()
        if append:
            require(all(tuple(kv.shape)==(1,PREFIX+N,128) for kv in history),"append shape")
        if save:
            for i,x in enumerate(history):
                y=t.cat([self.sample.seeds[i]]+[r[4] for r in calls[i::DEPTH]],dim=1)
                require(t.equal(x.contiguous().view(t.uint8),y.contiguous().view(t.uint8)),
                        "complete index history")
            return compare(t,self.sample,result)
        return dict(start=begin,issued=issued,end=end,visits=len(calls))

    def total(self):
        return sum(g.count for g in self.graphs)

    def local(self):
        t=self.torch
        require(len(self.routers)==DEPTH and len({id(x) for x in self.routers})==DEPTH,
                "layer identity")
        with t.no_grad(), t.autocast(device_type="cuda",enabled=False):
            setup=self.capture()
            checks=dict(eager=self.sweep(True,False,True),graph=self.sweep(True,True,True),
                        revisit=self.sweep(True,True,True))
            parity_end=now()
            publish(self.record/"parity.json",checks)
            runs=[]
            for endpoint,mode in LOCAL:
                result=self.sweep(endpoint=="append",mode=="G")
                runs.append(dict(result,endpoint=endpoint,mode=mode))
            r=dict(setup=setup,checks=checks,parity_end=parity_end,runs=runs,
                   replays=self.total(),peak=t.cuda.max_memory_reserved(),saved=len(self.sample.calls),
                   captures=len(self.graphs),specs=[g.spec for g in self.graphs],warm_passes=3)
            publish(self.record/"local.json",r)
            verdict=local_result(r)
            publish(self.record/"gate.json",verdict)
            self.advance=verdict["advance"]

    @contextmanager
    def bind(self,mode):
        require(self.original is self.ds._router_qk and mode in "CDVEG","binding entry")
        env=self.ds._dash_decode_forward.__globals__
        require(env is not vars(self.ds) and env["_router_qk"] is self.original,"private globals")
        graph=mode in "VG"
        save=mode in "CDV"
        require(mode=="C" or self.advance,"graph gate")
        saved=Sample() if save else None
        before=self.total()
        visits=0
        def wrapped(router,h,pe):
            nonlocal visits
            i=visits%DEPTH
            if mode=="C" and visits<DEPTH:
                self.routers.append(router)
            require(visits<SIZE and router is self.routers[i] and h.shape[:2]==(1,1)
                    and h.shape[-1]==router.q_proj.weight.shape[1] and len(pe)==2,
                    "decode visit")
            if graph:
                require(self.torch.cuda.current_stream()==self.stream,"replay stream")
                out=self.graphs[i].run(router,h,pe)
            else:
                out=self.original(router,h,pe)
            if save:
                require(all(x.is_contiguous() and x.is_cuda for x in (h,*pe)) and
                        all(tuple(x.shape)==(1,1,128) and x.dtype==self.torch.float32
                            and x.device==h.device for x in out),"input or output contract")
                saved.save(i,(h,*pe),out,sys._getframe(1))
            visits+=1
            return out
        chain=hashlib.sha256()
        seen=0
        def inspect_attention(*args):
            nonlocal seen
            loc=sys._getframe(1).f_locals
            step,i=divmod(seen,DEPTH)
            require(loc["router"] is self.routers[i] and visits==seen+1 and
                    loc["idx_k"].shape[1]==PREFIX+step+1,"history order")
            value=self.attend(*args)
            for x in (loc["idx_k"],loc["sc"],loc["cand"],*args[3:6],value):
                if x is None:
                    chain.update(b"absent")
                else:
                    chain.update(encode(signature([x])))
                    chain.update(x.contiguous().view(self.torch.uint8).cpu().numpy().tobytes())
            seen+=1
            return value
        require(env["_decode_attend"] is self.attend,"attention entry")
        if mode in "DV":
            env["_decode_attend"]=inspect_attention
        chosen=self.original if mode=="E" else wrapped
        env["_router_qk"]=chosen
        try:
            yield
            require(env["_router_qk"] is chosen and self.ds._router_qk is self.original
                    and self.total()-before==(SIZE if graph else 0),"replay count")
        finally:
            env["_router_qk"]=self.original
            env["_decode_attend"]=self.attend
        if mode=="C":
            self.sample=saved
        if mode in "DV":
            check=compare(self.torch,self.sample,saved)
            require(seen==SIZE,"missing attention")
            live=dict(tensors=check,downstream=chain.hexdigest(),visits=seen)
            publish(self.record/f"live-{mode}.json",live)
            require(check==read(self.record/"parity.json")["eager"] and
                    live==read(self.record/"live-D.json"),"live replay changed downstream")
            if mode=="V":
                self.sample=None
        self.projection=dict(graph=graph,visits=visits,saved=save,restored=env["_router_qk"] is self.original)

    def close(self):
        self.torch.cuda.synchronize()
        start=now()
        counts=[g.count for g in self.graphs]
        for graph in self.graphs:
            graph.graph.reset()
        del graph
        self.graphs.clear()
        self.routers.clear()
        self.sample=None
        self.torch.cuda.synchronize()
        end=now()
        peak=self.torch.cuda.max_memory_reserved()
        require(0<peak<=12*GIB and self.ds._router_qk is self.original and
                self.ds._decode_attend is self.attend and self.torch.cuda.current_stream()==self.stream,
                "original projection")
        require(counts==[N*(18+(9 if self.advance else 0))]*DEPTH,"per-layer replay total")
        publish(self.record/"reset.json",dict(interval=[start,end],per_layer=counts,peak=peak,
                released=not self.graphs and not self.routers and self.sample is None))
