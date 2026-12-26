"""Only the three native main projections are captured. Position and KV writes stay eager."""
from contextlib import contextmanager
from hashlib import sha256
from time import monotonic_ns as now
from types import CodeType, FunctionType
import weakref

from experiment import (ARMS, DEPTH, N, CASE, PREFIX, NATIVE, MODEL_HASH, DIAGNOSTIC,
                        main_life, coords)
from audit import require, sha
from replay import signature


def decoder_source(treatment=False,diagnostic=False):
    # Extract only a function code object. Do not execute the source module.
    data=NATIVE.read_bytes()
    require(sha(data)==MODEL_HASH,"decoder source")
    src=data.decode()
    if treatment or diagnostic:
        group="""    q = self.q_proj(hidden_states).view(bsz, q_len, nh, hd).transpose(1, 2)
    k = self.k_proj(hidden_states).view(bsz, q_len, nkv, hd).transpose(1, 2)
    v = self.v_proj(hidden_states).view(bsz, q_len, nkv, hd).transpose(1, 2)"""
        require(src.count(group)==1,"decode projection sites")
        views=group
        for name in "qkv":
            views=views.replace(f"self.{name}_proj(hidden_states)",name)
        src=src.replace(group,"    q, k, v = _main_three(self, hidden_states)\n"+views)
    if diagnostic:
        anchor="    k_all, v_all = past_kv.update(k, v, self.layer_idx)\n"
        require(src.count(anchor)==1,"decode cache update site")
        src=src.replace(anchor,anchor+"    _after_cache(self, coords, q, k, v, k_all, v_all)\n")
    return src


def decoder_code(treatment=False,diagnostic=False):
    src=decoder_source(treatment,diagnostic)
    outer=compile(src,str(NATIVE),"exec",dont_inherit=True)
    code,=[x for x in outer.co_consts if isinstance(x,CodeType) and x.co_name=="_dash_decode_forward"]
    require(not code.co_freevars and ("_main_three" in code.co_names)==(treatment or diagnostic) and
            ("_after_cache" in code.co_names)==diagnostic,"projection code")
    return code


def native(layer,x):
    return layer.q_proj(x),layer.k_proj(x),layer.v_proj(x)


def equal_bytes(t,actual,expected):
    require(len(actual)==len(expected)==3 and signature(actual)==signature(expected),"main layout")
    for a,b in zip(actual,expected,strict=True):
        require(a.shape==(1,1,1280) and a.dtype==t.bfloat16 and
                t.equal(a.contiguous().view(t.uint8),b.contiguous().view(t.uint8)),"main output bytes")


class Graph:
    def __init__(self,t,layer,x):
        self.layer=layer
        self.buf=x.clone()
        self.stride=x.stride()
        self.calls=0
        for _ in range(3):
            native(layer,self.buf)
        t.cuda.synchronize()
        self.graph=t.cuda.CUDAGraph()
        self.graph.capture_begin()
        try:
            self.out=native(layer,self.buf)
        finally:
            self.graph.capture_end()
        self.graph.replay()
        t.cuda.synchronize()
        require(all(v.shape==(1,1,1280) and v.is_contiguous() and v.dtype==t.bfloat16
                    and v.device==x.device for v in self.out),"main output contract")

    def run(self,layer,x):
        require(layer is self.layer and x.shape==self.buf.shape and x.dtype==self.buf.dtype
                and x.device==self.buf.device and x.stride()==self.stride,"main input drift")
        self.buf.copy_(x)
        self.graph.replay()
        self.calls+=1
        q,k,v=self.out
        return q.clone(),k.clone(),v.clone()


def weight_hashes(model,model_dir):
    """Match the thirty-six additional parameters to their original on-disk tensors."""
    import json
    import torch
    from safetensors import safe_open
    index=json.loads((model_dir/"model.safetensors.index.json").read_bytes())["weight_map"]
    actual=dict(model.named_parameters())
    names={f"model.layers.{j}.self_attn.{name}_proj.weight" for j in range(DEPTH) for name in "qkv"}
    require(names<=index.keys() and names<=actual.keys(),"main weight keys")
    result={}
    for shard in sorted({index[k] for k in names}):
        with safe_open(model_dir/shard,framework="pt",device="cpu") as reader:
            for key in sorted(k for k in names if index[k]==shard):
                w=actual[key].detach().cpu().contiguous()
                ref=reader.get_tensor(key)
                require(w.shape==(1280,1280) and w.dtype==ref.dtype==torch.bfloat16 and
                        torch.equal(w.view(torch.uint8),ref.view(torch.uint8)),"main weights")
                result[key]=sha(w.view(torch.uint8).numpy().tobytes())
    return result


@contextmanager
def substitute(ds,watch,code,project,after):
    # This scope sits inside activate and Study.bind, with private router and score functions.
    old=ds._dash_decode_forward
    env=old.__globals__
    require(env is not vars(ds) and old.__code__ in watch.targets and code not in watch.targets
            and "_main_three" not in env and "_after_cache" not in env,"private main scope")
    new=FunctionType(code,env,old.__name__)
    try:
        env["_main_three"]=project
        env["_after_cache"]=after
        watch.targets[code]=watch.targets[old.__code__]
        ds._dash_decode_forward=new
        yield
        require(ds._dash_decode_forward is new and env["_main_three"] is project
                and env["_after_cache"] is after,"main binding changed")
    finally:
        ds._dash_decode_forward=old
        watch.targets.pop(code,None)
        env.pop("_main_three",None)
        env.pop("_after_cache",None)


class Attention:
    def __init__(self,study,layers):
        self.study=study
        self.t=study.torch
        self.ds=study.ds
        self.layers=tuple(layers)
        code=decoder_code()
        real=self.ds._dash_decode_forward.__code__
        require((code.co_code,code.co_names,code.co_consts,code.co_varnames)==
                (real.co_code,real.co_names,real.co_consts,real.co_varnames),"different decode source")
        self.codes={False:decoder_code(True),True:decoder_code(True,True)}
        self.graphs=[]
        self.bank=None
        self.held={}
        self.refs=[]
        self.modules=self.identity()

    def identity(self):
        out=[]
        for i,layer in enumerate(self.layers):
            require(layer.layer_idx==i and layer.head_dim==128 and layer.config.num_attention_heads==
                    layer.config.num_key_value_heads==10 and layer.main_rope_mode=="page2d",
                    "main attention configuration")
            for p in (layer.q_proj,layer.k_proj,layer.v_proj):
                require(type(p) is self.t.nn.Linear and not p.training and p.bias is None and
                        p.weight.shape==(1280,1280) and p.weight.dtype==self.t.bfloat16 and p.weight.is_cuda
                        and not p._forward_hooks and not p._forward_pre_hooks,"projection contract")
                out.append((id(p),id(p.weight),p.weight.data_ptr()))
        require(len(self.layers)==DEPTH and len(set(out))==3*DEPTH,"main modules")
        return out  # Worker private. Never serialized.

    def capture(self,slot,i,layer,x):
        t=self.t
        t0=now()
        side=self.study.reusable
        require(i==len(self.graphs) and side is not None and side!=self.study.stream and
                x.shape==(1,1,1280) and x.dtype==t.bfloat16 and x.is_contiguous() and x.is_cuda and
                not t.is_grad_enabled() and not t.is_autocast_enabled("cuda"),"main capture contract")
        t.cuda.synchronize()
        if i==0:
            self.bank=slot
        with t.cuda.stream(side):
            self.graphs.append(Graph(t,layer,x))
        require(t.cuda.current_stream()==self.study.stream,"stream restoration")
        return [t0,now()]

    def dispose(self):
        t0=now()
        self.t.cuda.synchronize()
        self.held.clear()
        while self.graphs:
            item=self.graphs.pop()
            item.graph.reset()
            del item
        self.bank=None
        self.t.cuda.synchronize()
        return [t0,now()]

    def empty(self):
        return self.bank is None and not self.graphs and not self.held

    @contextmanager
    def bind(self,slot,watch):
        t=self.t
        old=self.ds._dash_decode_forward
        arm=ARMS[slot]
        active=arm=="B"
        diag=slot in DIAGNOSTIC
        first,prior,finish=main_life(slot)
        require(tuple(watch.layers)==self.layers and self.identity()==self.modules,"bound modules")
        if prior:
            require(self.bank==first and len(self.held)==DEPTH and
                    [g.calls for g in self.graphs]==[prior]*DEPTH,"main continuity")
        else:
            require(self.empty(),"main graphs still held")
        spans=[]
        calls=compared=rechecked=checked=0
        positions=[]
        hashes=[sha256() for _ in self.layers] if diag else []
        def add(i,tensors):
            for v in tensors:
                hashes[i].update(v.contiguous().view(t.uint8).cpu().numpy().tobytes())

        def project(layer,x):
            nonlocal calls,compared,rechecked
            step,i=divmod(calls,DEPTH)
            require(step<N[CASE] and self.layers[i] is layer and
                    t.cuda.current_stream()==self.study.stream,"main call order")
            if active:
                if not step and not prior:
                    spans.append(self.capture(slot,i,layer,x))
                result=self.graphs[i].run(layer,x)
                if diag:
                    ref=native(layer,x)
                    equal_bytes(t,result,ref)
                    compared+=1
                    if i in self.held:
                        equal_bytes(t,*self.held[i])
                        rechecked+=1
                    self.held[i]=(result,ref)
            else:
                result=native(layer,x)
            if diag:
                add(i,result)
            calls+=1
            return result

        def after_cache(layer,position,q,k,v,keys,values):
            nonlocal checked
            step,i=divmod(checked,DEPTH)
            require(checked+1==calls and self.layers[i] is layer and position is not None,
                    "cache update order")
            pair=[int(z.item()) for z in position]
            if not i:
                positions.append(pair)
            require(pair==positions[step]==coords(step),"one coordinate advance")
            require(keys.shape==values.shape==(1,10,PREFIX+step+1,128),"KV length")
            for full,last in ((keys,k),(values,v)):
                require(full.dtype==last.dtype and
                        t.equal(full[:,:,-1:,:].contiguous().view(t.uint8),
                                last.contiguous().view(t.uint8)),"KV append")
            add(i,(*position,q,k,v))
            if step==N[CASE]-1:
                add(i,(keys,values))
            checked+=1

        ok=False
        try:
            if active or diag:
                with substitute(self.ds,watch,self.codes[diag],project,after_cache):
                    yield
            else:
                yield
            require(self.ds._dash_decode_forward is old and self.identity()==self.modules and
                    self.t.cuda.current_stream()==self.study.stream,"main restoration")
            counts=[g.calls for g in self.graphs]
            require(counts==([prior+N[CASE]]*DEPTH if active else []) and self.bank==first,
                    "main layer coverage")
            pools=[self.study.labels.pool(g.graph.pool()) for g in self.graphs]
            side=self.study.labels.side(self.study.reusable) if active else None
            self.refs=[weakref.ref(x) for g in self.graphs for x in (g.graph,g.buf,*g.out)]
            self.live=self.study.labels.sample(t)
            ok=True
        finally:
            disposal=self.dispose() if self.bank is not None and (finish or not ok) else []
        self.released=self.study.labels.sample(t)
        self.record=dict(arm=arm,bank=first,incoming=prior,side=side,pools=pools,counts=counts,
            capture=spans,disposal=disposal,remaining=len(self.graphs),calls=calls,restored=True,
            checked=checked,coordinates=positions,compared=compared,rechecked=rechecked,
            digests=[h.hexdigest() for h in hashes])
