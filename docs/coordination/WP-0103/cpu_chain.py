"""Extra CPU-only integration exercise of probe.run using artificial layers and scripted choices."""
import sys
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import torch
from transformers.cache_utils import DynamicCache
sys.path.insert(0, "docs/research/WP-0103")
import probe, oracle, checked
from transaction import set_inputs, check
from judgment import decisions

torch.set_num_threads(1)
assert not torch.cuda.is_initialized()
class Clock:
    def __init__(self,args):
        self.choices = []
    def __enter__(self):
        global clock
        clock = self
    def __exit__(self,*args):
        pass

sys.modules['chronology'] = NS(Clock=Clock)
def _dash_decode_forward(): pass
def _uocr_generate(): pass
def _uocr_build_inputs(): pass
def _uocr_no_repeat_ngram(logits,h): return logits
def _uocr_page_count_guard(logits,h,st): return logits
def _infer_route_select(scores,candidate,p): return (candidate,scores)
def _uocr_dash_decode_allow(i,ids,c):
    c._uocr_pg['mcum'] = c._uocr_pg['mcum'] + int(ids.item()==7)
    return torch.ones(1,(c.get_seq_length()//32+1),dtype=torch.bool)

class TextStreamer:
    def put(self,x): pass
    def end(self): pass

class Graph:
    def __init__(self): self.count=0
    def run(self,router,h,pe):
        self.count += 1
        return h[:,:,:1],h[:,:,:1].clone()

class Bank:
    stream=None
    def __init__(self): self.graphs=[]
    def capture(self,i,*args):
        assert i==len(self.graphs)
        self.graphs.append(Graph())
    def dispose(self): self.graphs.clear()
    def empty(self): return not self.graphs

class Req:
    def __init__(self,layers):
        self.index={id(x.self_attn):i for i,x in enumerate(layers)}
        self.calls=0
        self.refresh=[[] for _ in layers]
        self.engines=[NS(builds=0) for _ in layers]
    def score(self,r,q,k,pos,width):
        i=self.index[id(r)]
        assert self.calls==12*(pos.item()-827)+i
        self.calls+=1
        e=self.engines[i]
        e.table=(q,k[:,-1:])
        e.builds+=1
        self.refresh[i].append(pos.item())
        return q

class Att:
    def __init__(self,i): self.i=i; self.indexer=None
    def __call__(self, hidden_states, position_ids, past_key_value, **kw):
        i=self.i; c=past_key_value
        assert c.get_seq_length(i)==position_ids.item()
        h=hidden_states
        k=h[:,:,:1].unsqueeze(1)
        c.update(k,k+1,i)
        rot=c._page_rope_state[i]
        pg=self._sparse_source_input_ids.item()==7
        rot['page']=rot['page']+int(pg)
        rot['tok']=torch.tensor([0]) if pg else rot['tok']+1
        q,key=_router_qk(self,h,(h[:,:,:128],h[:,:,:128]))
        c._dash_idx_k[i]=torch.cat([c._dash_idx_k[i],key],dim=1)
        scores=_block_scores_infer(self,q,c._dash_idx_k[i],position_ids,self._dash_dec_allow.shape[1])
        _infer_route_select(scores,self._dash_dec_allow,0)
        return h*.25,None,c,None

def norm(h):return h*.5

class Body:
    def __init__(self):
        self.layers=[NS(input_layernorm=norm,post_attention_layernorm=norm,self_attn=Att(i),mlp=norm) for i in range(12)]
        self.norm=norm
    def get_input_embeddings(self):
        return lambda ids: ids.unsqueeze(-1).expand(1,ids.shape[1],1280).to(torch.bfloat16)
    def forward(self,input_ids,position_ids,past_key_values):
        ids,c=input_ids,past_key_values
        if ids.numel()>1:
            z=torch.zeros(1,1,827,1,dtype=torch.bfloat16)
            c._uocr_pg=dict(bmin=1,bmax=1,pp=3,mcum=torch.tensor([3]))
            c._dash_idx_k={};c._page_rope_state={}
            for i in range(12):
                c.update(z,z,i)
                c._dash_idx_k[i]=z[:,0]
                c._page_rope_state[i]=dict(page=torch.tensor([0]),tok=torch.tensor([0]),pf_cnt=0,n_pg=3)
            return NS(past_key_values=c)
        mask=_uocr_dash_decode_allow(None,ids,c)
        x=self.get_input_embeddings()(ids)
        for l in self.layers:
            set_inputs(l.self_attn,ids,mask)
            x=x+l.self_attn(norm(x),position_ids,c)[0]
            x=x+l.mlp(norm(x))
        return NS(last_hidden_state=self.norm(x),past_key_values=c)


def run(ids,arm,audit):
    k = int(arm != 'A')
    b=Body();m=NS(model=b,_uocr_generate=_uocr_generate);r=Req(b.layers)
    def drive():
        stream=TextStreamer()
        cache=DynamicCache()
        pred=[0]*827
        h=[]
        for t,nxt in enumerate(ids+[1]):
            out=b.forward(input_ids=torch.tensor([pred]),position_ids=torch.tensor([[826+t]]),past_key_values=cache)
            cache=out.past_key_values
            scores=_uocr_no_repeat_ngram(torch.tensor([nxt]),h)
            _uocr_page_count_guard(scores,h,dict(scanned=t))
            clock.choices.append((0,nxt,t))
            if nxt==1:break
            stream.put(torch.tensor([nxt]))
            pred=[nxt]
            h.append(nxt)
        stream.end()
        return "test",len(h),0,dict(cuda_max_reserved_bytes=0)
    with patch.object(torch.cuda,"current_stream",return_value=None):
        result=probe.run(m,r,NS(_dash_decode_forward=_dash_decode_forward),Bank(),drive,arm,
                         tuple(range(1,len(ids)+1)) if audit else (),[0]*827)
    assert 'forward' not in vars(b) and not torch.cuda.is_initialized()
    if k:
        assert result["rounds"]==oracle.rounds(ids,k)
        assert result["verdicts"]==decisions(ids,result["rounds"])
    expected = [[826+t]*25 for t,_,_,d in result["rounds"] if d is not None] if arm=="C" and audit else []
    assert result["position_checks"] == expected
    return result['retained']

for audit in [True,False]:
    for ids in [[7]*4, [7]*15, [2,3,9,3,4,5,2,3,4,5], [7,2,3,7,2,3,4,7,2,3,7]*2]:
        base=run(ids,"A",audit)
        for arm in ("P","C"):
            assert run(ids,arm,audit)==base
print("24 scripted CPU traversals match, including consecutive guesses, rejections, two stop locations and both observation modes")

# Mutate only during a single snapshot, including after the very last layer, then restore.
# Keep faults out of actual inference. The same capture function runs in the candidate.
original = checked.capture
for bad in range(25):
    seen = []
    def inject(samples, pos):
        site = len(samples)
        if site == bad:
            pos.add_(1)
        try:
            original(samples, pos)
            assert samples[-1].data_ptr() != pos.data_ptr()
        finally:
            if site == bad:
                pos.sub_(1)
        seen.append(site)
    with patch.object(checked, "capture", inject):
        try:
            run([7]*4, "C", True)
        except RuntimeError as exc:
            assert str(exc)=="position changed inside pair", exc
            assert seen==list(range(25))
        else:
            raise RuntimeError("invisible fault")
with patch.object(checked, "capture", side_effect=RuntimeError("timing captured values")):
    assert run([7]*15,"P",False)==run([7]*15,"C",False)
assert not torch.cuda.is_initialized()
print("All 25 transient faults caught by the checked pair on CPU, no snapshots on the timed path")
