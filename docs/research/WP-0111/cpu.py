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
assert lease.HERE==worker.HERE==HERE and Path(c.fixtures.__file__).resolve()==HERE.parent/"WP-0105/fixtures.py"
assert worker.SCHEDULE[:3]==[[a,b,0] for a,b,i in lease.SCHEDULE[:3]]
assert lease.SLOTS==118 and len(worker.SCHEDULE)==32 and lease.PRIVATE.name=="WP-0111"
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

from protocol110 import timing_order, ARMS, stages, BLOCKS, screen
import experiment110 as study
import gate108, down110, probes110, stores110
import emission110
import json
from unittest.mock import patch

assert c.slot.__file__==str(HERE.parent/"WP-0105/slot.py")
assert worker.cap.SCHEDULE==lease.SCHEDULE and len(worker.cap.SCHEDULE)==118
assert study.tr.__file__==str(HERE.parent/"WP-0107/transport107.py")
assert set(study.PROJECT)==set(ARMS)
assert all((q*43691) >> 18 == q//6 for q in range(12))
for n in (1,2):
    appearances = {name:[] for name in stages(ARMS,n)}
    for block in range(BLOCKS):
        keys = timing_order(ARMS,n,block)
        if not block%2:
            assert keys == timing_order(ARMS,n,block+1)[::-1]
        assert sorted(keys)==sorted(stages(ARMS,n))
        for i,k in enumerate(keys):
            appearances[k].append(i)
    for indexes in appearances.values():
        assert all(indexes.count(i)==BLOCKS//len(appearances)
                   for i in range(len(appearances)))
assert screen([101]*10,[100]*10)["outcome"]=="faster"
assert screen([101]*10,[102]*10)["outcome"]=="slower"
assert screen([101]*10,[99]*9+[101])["outcome"]=="unresolved"
assert screen([101]*10,[99]*9+[97])["outcome"]=="unresolved"
print("Verified balanced clocks, strict range comparison and all row-index quotients")
# Exercise the candidate's retained CPU stages on a real layout. Emulate only the
# three CUDA calls using a one-row reference, never in a timed or device run.
bank, x = c.markers("cpu")
def emulate(W,x,ids):
    return torch.stack([torch.cat([torch.nn.functional.linear(x[r:r+1],W[e])
                         for e in row]) for r,row in enumerate(ids.tolist())])
def emulate_down(W,x,ids):
    return torch.stack([torch.stack([torch.nn.functional.linear(x[r,s],W[e])
                         for s,e in enumerate(row)]) for r,row in enumerate(ids.tolist())])
def copy(source, ids, out):
    out.copy_(source.index_select(0,ids.flatten()))
with torch.inference_mode(), patch.object(gate108,"gate",emulate), \
        patch.object(down110,"down",emulate_down), patch.object(study.tr,"copy_packed",copy):
    for rows in c.fixtures.cases().values():
        ids = torch.tensor(rows)
        expected=c.marker_oracle(ids)
        for name in ("packed","both","down","all"):
            result=study.PROJECT[name](bank,x[:len(rows)],ids)
            assert all(c.raw(a)==c.raw(b) for a,b in zip(result,expected,strict=True)),name
print("Checked retained stages for all 16 tagged cases with CPU adapters")
del bank
targets = study.witnesses110.targets()
rows = []
for (tag,stage),target in targets.items():
    r,s,j = target["coordinate"]
    ids = torch.zeros((2,6),dtype=torch.int64)
    ids[r,s] = target["expert"]
    ref = torch.zeros((2,6,1280 if stage=='down' else 896),dtype=torch.bfloat16)
    ref.view(torch.int16)[r,s,j] = (target["actual"][0]+32768)%65536 - 32768
    for name in ("down" if stage=="down" else "both","all"):
        rows.append(study.witness(target,ids,ref,ref,stage,name))
assert len(rows)==832 and study.witnesses110.verify(rows)["passed"]
from copy import deepcopy
def invalid(records):
    try:
        study.witnesses110.verify(records)
    except ValueError:
        return
    raise AssertionError("malformed witness accepted")
invalid(rows[1:])
invalid(rows[:-1]+[rows[0]])
for key,v in (("candidate",True),("candidate",65536),("arm","unknown"),("expert",64),
              ("native",-1),("coordinate",[0,1,1280]),("coordinate",[0,6,0])):
    bad = deepcopy(rows)
    bad[-1][key] = v
    invalid(bad)
bad = deepcopy(rows)
bad[-1]["candidate"] ^= 1
observed = study.witnesses110.verify(bad)
assert not observed["passed"] and observed["matched"]==831 and observed["differences"]==bad[-1:]
code = json.loads((HERE.parents[1]/"coordination/WP-0110/compiled.json").read_bytes())
assert emission110.verified(code)
spec = [dict(rows=i+1,compiled=code,observed=[16256,-16512][:i+1],wrong=0) for i in range(2)]
assert study.conforms(code,spec)
spec[1]["wrong"]=1
assert not study.conforms(code,spec)
assert not torch.cuda.is_initialized()
print("All three sets of witnesses, emitted-code comparison controls and no CUDA verified")

import document111 as doc
import qualify111
import banks111
import clocks111 as clocks
import observe111
from contextlib import nullcontext
import replay

assert doc.HERE==HERE and doc.TOKENS==clocks.N
assert doc.source.JOIN_HASH==clocks.JOIN_HASH
router = doc.router_code()
assert replay.SCHEDULE==doc.source.SCHEDULE and router.SCHEDULE is not replay.SCHEDULE
assert router.Study.bind.__wrapped__.__globals__ is vars(router)
assert router.DEPTH==12 and router.lifecycle(15)==(0,5852,True)
assert router.lifecycle(0)==(0,0,False)
assert router.Study.bind.__wrapped__.__code__.co_filename==str(HERE.parent/"WP-0091/replay.py")
print("Checked private persistent router schedule, restoration and layer depth")

# Exercise every document window, using only the exact archived stock replies.
ref=doc.source.reference()
inputs=doc.source.expected_inputs()
ds=SimpleNamespace(_dash_decode_forward=1,_block_scores_infer=2,_infer_route_select=3,_decode_attend=4)
def stock(*args):
    args[-1].extend(["A","A"])
    return nullcontext()

def store(path,row):
    return doc.sha(doc.encode(row))

for j,case in enumerate(doc.CASES):
    value=ref[case]
    native=dict(token_ids=value["token_ids"],text=value["raw"],prompt_len=827,
                num_pages_out=3,expected_pages=3,finish_reason=value["stop"])
    class Observed(nullcontext):
        native_results=[native]
        prompt_ids=value["witness"]["prompt_ids"]
        def finish(self):
            return value["witness"]
    def replay_output(model,tok,pages,kwargs):
        assert len(pages)==3 and kwargs==value["kwargs"]
        return value["raw"],value["count"],None,dict(cuda_max_reserved_bytes=1)
    with patch.object(doc,"activate",stock),patch.object(doc,"Witness",Observed), \
         patch.object(doc,"publish",store),patch.object(torch.cuda,"synchronize",lambda:None):
        p,pages,metadata=doc.window(SimpleNamespace(run_infer_multi=replay_output),None,None,
                                     inputs,ds,(1,2,3,4),None,ref,None,None,0,j)
        assert p["output"]==clocks.OUTPUTS[case] and pages==value["parsed"]
        assert metadata["experts"] is None and metadata["projection"] is None
assert not torch.cuda.is_initialized()
print("Re-rendered all 48 synthetic pages and rebuilt 16 stock records with CPU-only adapters")
