"""Frozen-CPU integration using archived real scores. No inference."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker126 as worker
import lease126 as lease
import probe126 as p
import register113
from raw113 import source
from check114 import functions
from local_ocr import observer
import torch

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==p.HERE==HERE
assert worker.PLAN==p.PLAN and lease.SLOTS==18 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0126" and lease.sources() and len(p.references())==16
assert worker.reference()["w02"]==worker.pinned("w02")
worker.audit_binding(torch.nn.Identity())
inputs = p.inputs()
assert source.FILES is not register113.reader.FILES and len(worker.render.__globals__["FILES"])==17
assert set(inputs)==set(p.CASES)
for case in p.CASES:
    images,rasters = source.render(case)
    assert rasters==inputs[case]
    for image in images:
        image.close()
repeat,page = functions()
torch.set_num_threads(1)
pieces = p.Pieces(worker.MODEL/"tokenizer.json")
assert pieces(p.p.N-1) is None
from check126 import check, fork, CASES, logits
check(pieces)


def replay(arm,hist,archive,stop,left=None):
    tap = p.Capture(arm,pieces,[p.MAX_EVENTS],device="cpu")
    tap.left=left
    scope = dict(zip(p.KEYS,(repeat,page)))
    st = dict(marker_cum=0,scanned=0,page_len=0)
    buf = torch.zeros(p.p.N,dtype=torch.float32)
    targets = {fn.__code__:observer.TargetSpec(fn.__module__,fn.__qualname__,fn.__name__)
               for fn in (repeat,page)}
    with observer.InferenceMonitor(targets),tap.install(scope):
        for j in range(stop+1):
            if j in archive:
                buf.copy_(torch.frombuffer(bytearray(archive[j]),dtype=torch.float32))
            h=hist[:j]
            scope[p.KEYS[0]](buf,h,35,1024,set())
            scope[p.KEYS[1]](buf,h,3,p.PAGE,p.EOS,20000,st)
            if j in archive:
                assert int(torch.argmax(buf))==tap.events[-1]["decision"]["choice"]
    assert list(scope.values())==[repeat,page] and tap.n==stop+1
    assert sys.monitoring.get_tool(observer.TOOL_ID) is None
    assert tap.alert is tap.canceled is None
    return tap


for slot in CASES:
    left,right,out=fork(slot)
    j=left["fork"]
    h=left["ids"][:j]
    raw=p.unwrap(left["events"][0]["raw"])
    z=p.unwrap(right["events"][1]["raw"])
    for l,i,expect in ((logits(p.p.BLOCK),z,"I"),(z,logits(p.p.BLOCK),"L"),
                       (logits(p.PAGE),z,"I"),(logits(p.p.BLOCK),logits(p.p.BLOCK),"I")):
        a=replay("L",h+[201],{j:raw,j+1:l},j+1)
        b=replay("I",h+[262],{j:raw,j+1:i},j+1,a.view)
        assert a.view[0]==h+[201] and b.view[0]==h+[262]
        assert a.selection is None and b.selection["pick"]==expect
    ref=replay("A",h,{j:raw},j)
    assert ref.arm_at is None and ref.alert is None
    try:
        replay("I",h+[262],{j:raw,j+1:z},j+1)
    except RuntimeError as e:
        assert "unpaired eligibility" in str(e)
    else:
        raise AssertionError("unpaired history accepted")
    assert sys.monitoring.get_tool(observer.TOOL_ID) is None
# A mandatory page boundary defeats even a higher-scoring block marker.
h=[p.PAGE]+[7]*20000
z=torch.zeros(p.p.N,dtype=torch.float32)
z[p.p.BLOCK]=1
forced=p.instant("I",h,z.numpy().tobytes(),pieces,False)
assert "comparison" not in forced and forced["decision"]["choice"]==p.PAGE
assert forced["page"]==forced["issued"] and not p.p.restart(h,forced)
print("Both predictive choices, protected and mandatory page, dual restart and drift checks passed")
if sys.argv[1:]:
    assert len(sys.argv)==2
    folder = Path(sys.argv[1])
    for i in p.read(folder/"decision.json")["slots"]:
        row = p.SCHEDULE[i]
        p.verify(row,p.read(folder/f"output-{i}.json"),p.read(folder/f"scores-{i}.json"),pieces)
    print("All emitted IDs, full decoded bytes, event parts and contextual completions match")
assert not torch.cuda.is_initialized()
print("Eighteen rasters, exact stock and alternative score checks, monitoring and hook removal passed")
