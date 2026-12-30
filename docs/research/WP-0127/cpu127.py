"""CPU integration with synthetic tensors only. The device remains hidden."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker127 as worker
import lease127 as lease
import challenge105 as c
from protocol105 import WIDTH
from types import SimpleNamespace
import torch

assert not torch.cuda.is_initialized()
assert lease.HERE==worker.HERE==HERE and Path(c.fixtures.__file__).resolve()==HERE.parent/"WP-0105/fixtures.py"
assert worker.SCHEDULE[:3]==[[a,b,0] for a,b,i in lease.SCHEDULE[:3]]
assert lease.SLOTS==282 and len(worker.SCHEDULE)==32 and lease.PRIVATE.name=="WP-0127"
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
assert worker.cap.SCHEDULE==lease.SCHEDULE and len(worker.cap.SCHEDULE)==282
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

import document127 as doc
import register113
import qualify111, observe111, banks111
import clocks113 as clocks
from contextlib import nullcontext
import replay
import tempfile
import protocol127 as p

assert doc.HERE==HERE and p.ORDER==clocks.ORDER and p.CASES==clocks.CASES
assert register113.reader.FILES is not worker.render.__globals__["FILES"]
assert len(worker.render.__globals__["FILES"])==17
assert worker.cap.counts(0,{})==dict(prompt=[0]*11,decode=[0]*11)
assert lease.SUITE==9600 and lease.SLOTS==282
assert torch.cuda.is_initialized() is False
from audit import read
inputs=register113.validate(read(lease.COORD.parent/"WP-0113/rasters.json"))
references=list(worker.reference().values())
assert len(references)==16
# Exercise same-byte comparison, including its first-pass special case, using
# historical replies only as control data. No path into the supervised worker.
ds=SimpleNamespace(_dash_decode_forward=1,_block_scores_infer=2,_infer_route_select=3,
                   _decode_attend=4,_router_qk=5)
def stock(*args):
    args[-1].extend(["A","A"])
    return nullcontext()
def replay_reply(rt,model,tokenizer,images,kwargs,watch,case,pieces,remaining):
    return rt.run_infer_multi(model,tokenizer,images,kwargs),dict(cpu_fixture=True)
def replies(model,tok,pages,kwargs):
    assert len(pages)==3 and kwargs==v["kwargs"]
    return v["raw"],v["count"],None,dict(cuda_max_reserved_bytes=1)
with tempfile.TemporaryDirectory() as tmp, patch.object(doc,"RECORD",Path(tmp)), \
     patch.object(doc,"activate",stock), patch.object(torch.cuda,"synchronize",lambda:None), \
     patch.object(torch.cuda,"empty_cache",lambda:None), patch.object(torch.cuda,"max_memory_reserved",lambda:1), \
     patch.object(torch.cuda,"reset_peak_memory_stats",lambda:None):
    first=None
    for d in (0,3):
        with doc.Document(d,None,ds,first,None,None) as active:
            for j,case in enumerate(p.CASES):
                v=references[j%16]
                native=dict(token_ids=v["token_ids"],text=v["raw"],prompt_len=827,
                            num_pages_out=3,expected_pages=3,finish_reason=v["stop"])
                class Observed(nullcontext):
                    native_results=[native]
                    prompt_ids=v["witness"]["prompt_ids"]
                    def finish(self):
                        return v["witness"]
                with patch.object(doc,"Witness",Observed),patch.object(doc,"emit",replay_reply):
                    out=active.visit(j,SimpleNamespace(run_infer_multi=replies),None,inputs,(1,2,3,4),None)
                assert out["window"]["tokens"]==v["count"]
                assert out["experts"] is None and out["projection"] is None
            if first is None:
                first=out["document"]
            else:
                assert out["document"]["joined"]==first["joined"]
    tokens=p.lengths(first)
    router=doc.router_code(tokens)
    assert replay.SCHEDULE is not router.SCHEDULE
    assert router.Study.bind.__wrapped__.__globals__ is vars(router)
    assert router.DEPTH==12 and router.lifecycle(63)==(0,sum(tokens.values())-tokens["w64"],True)
    assert router.lifecycle(0)==(0,0,False)
    assert router.Study.bind.__wrapped__.__code__.co_filename==str(HERE.parent/"WP-0091/replay.py")
assert not torch.cuda.is_initialized()
print("Two CPU adapter passes rendered all 192 pages twice and checked the original router binding")

import spacing127,grade127
import inspect
assert not torch.cuda.is_initialized() and worker.cap.MAX_EVENTS==160
assert p.ADMIT==22 and p.FIRST==26 and p.SLOTS==282
assert doc.source.FILES is not worker.render.__globals__["FILES"]
assert spacing127.Pieces(worker.MODEL/"tokenizer.json")(262)=="  "
print("Verified 22 admissions, dense gate, 256 windows, integrated imports and tokenizer")
if len(sys.argv)>1:
    from replay127 import verify_traces
    print("Installed tokenizer replay",verify_traces(Path(sys.argv[1]),spacing127.Pieces(worker.MODEL/"tokenizer.json")))
assert not torch.cuda.is_initialized()
