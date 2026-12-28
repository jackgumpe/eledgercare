"""CPU integration with synthetic tensors only. The device remains hidden."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import page_worker as worker
import page_lease as lease
import challenge105 as c
from protocol105 import WIDTH
from types import SimpleNamespace
import torch

assert not torch.cuda.is_initialized()
assert lease.HERE==worker.HERE==HERE and Path(c.fixtures.__file__).resolve()==HERE/"fixtures.py"
assert worker.SCHEDULE[:3]==[[a,b,0] for a,b,i in lease.SCHEDULE[:3]]
assert lease.SLOTS==8 and len(worker.SCHEDULE)==32 and lease.PRIVATE.name=="WP-0105"
assert worker.reference()["w02"] == worker.pinned("w02")
assert len(lease.sources())>0
worker.audit_binding(torch.nn.Identity())
torch.set_num_threads(1)


def fake(bank, x, ids):
    assert ((ids>=0)&(ids<64)).all()
    z = (x[:,None,:]+ids[:,:,None]).to(torch.bfloat16)
    return (z[:,:,:896].contiguous(),)*4+(z.contiguous(),)


layer = SimpleNamespace(experts=[lambda x,i=i: x+i for i in range(64)])
x = torch.arange(2560).view(2,1280).remainder(17).to(torch.bfloat16)
w = torch.arange(12,dtype=torch.float32).view(2,6)/17
bank,marker_x = c.markers("cpu")
for rows in c.fixtures.cases().values():
    ids = torch.tensor(rows)
    expected = c.marker_oracle(ids)
    got = c.resident.reference(bank,marker_x[:len(rows)],ids)
    assert all(c.raw(a)==c.raw(b) for a,b in zip(expected,got,strict=True))
    assert torch.equal(expected[0][:,:,0].long(),ids+1+64*torch.arange(len(ids))[:,None])
del bank
print("Tagged bank and independent integer code check passed")
for wanted, group in [(True,c.fixtures.cases()),(False,c.fixtures.invalid())]:
    for rows in group.values():
        n = len(rows)
        args = x[:n],torch.tensor(rows),w[:n]
        ok,stages,combined = c.guarded(fake,None,*args)
        assert ok.item()==wanted
        if not wanted:
            continue
        value = c.paired_counts(layer,args)
        assert c.raw(combined)==c.raw(value)
        a = c.bits((*stages,combined,value),n)
        assert c.difference(a,a)==[0]*7
        for j, name in enumerate(c.STAGES):
            b = a.copy()
            b[-1,sum(WIDTH[:j])+1] ^= 1
            assert c.difference(a,b)==[int(i==j) for i in range(7)]
            item = c.example(a,b,"flip")
            assert item["row"]==n-1 and item["stage"]==name and item["offset"]==1
assert not torch.cuda.is_initialized()
print("Verified worker imports, synthetic gather/reorder/weights, invalid routes, seven bit flips and no CUDA")
