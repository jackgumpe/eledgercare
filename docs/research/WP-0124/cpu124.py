"""Frozen-CPU integration using archived real scores. No inference."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker124 as worker
import lease124 as lease
import probe124 as p
import register113
from raw113 import source
from check114 import functions
from local_ocr import observer
import torch

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==p.HERE==HERE
assert worker.PLAN==p.PLAN and lease.SLOTS==18 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0124" and lease.sources() and len(p.references())==14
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
from check124 import check
from check123 import fork, EXPECTED
check(pieces)


def replay(arm,hist,archive,stop,first=None,stage=0):
    tap = p.Capture(arm,pieces,[p.MAX_EVENTS],first,stage,device="cpu")
    scope = dict(zip(p.KEYS,(repeat,page)))
    st = dict(marker_cum=0,scanned=0,page_len=0)
    buf = torch.zeros(p.p.N,dtype=torch.float32)
    targets = {fn.__code__:observer.TargetSpec(fn.__module__,fn.__qualname__,fn.__name__)
               for fn in (repeat,page)}
    try:
        with observer.InferenceMonitor(targets),tap.install(scope):
            for j in range(stop+1):
                if j in archive:
                    buf.copy_(torch.frombuffer(bytearray(archive[j]),dtype=torch.float32))
                h=hist[:j]
                scope[p.KEYS[0]](buf,h,35,1024,set())
                scope[p.KEYS[1]](buf,h,3,p.PAGE,p.EOS,20000,st)
                if j in archive:
                    assert int(torch.argmax(buf))==tap.events[-1]["decision"]["choice"]
    except p.Rewind:
        assert tap.canceled==hist[:stop] and stage<2
    assert list(scope.values())==[repeat,page] and tap.n==stop+1
    assert sys.monitoring.get_tool(observer.TOOL_ID) is None
    return dict(tap.snapshot(),ids=tap.canceled)


for case in EXPECTED:
    prefix,old=fork(case)
    j=old["position"]
    archive={j:p.unwrap(old["raw"])}
    near=case.endswith("near")
    for arm in p.ARMS[case]:
        first=262 if arm=="I" else 201 if near or arm!="A" else 223
        active=arm=="G"
        # These next vectors are constructed tests, never model evidence.
        for tok in (p.p.BLOCK,12326 if near else 24896,p.PAGE):
            z=torch.zeros(p.p.N,dtype=torch.float32)
            z[tok]=1
            test={**archive,j+1:z.numpy().tobytes()}
            trial=replay(arm,prefix+[first],test,j+1)
            assert trial["fork"]==(j if arm in "GI" else None)
            assert trial["events"][0]["decision"]["choice"]==first
            assert trial["events"][-1]["decision"]["choice"]==tok
            if active and tok==p.p.BLOCK:
                choice=262
                assert trial["alert"]["candidate"]["decision"]["choice"]==choice
                p.check_attempt(arm,trial["ids"],trial,None,pieces,True)
                second=replay(arm,prefix+[choice],test,j+1,trial,1)
                assert second["ids"]==prefix+[choice] and second["alert"]["cancel"]
                p.check_attempt(arm,second["ids"],second,trial,pieces,True)
                restored=replay(arm,prefix+[first],test,j+1,trial,2)
                assert restored["events"]==trial["events"] and restored["ids"] is None
                try:
                    replay(arm,[0]+prefix[1:],archive,j,trial,1)
                except RuntimeError as e:
                    assert "replay drift" in str(e)
                else:
                    raise AssertionError("missing drift check")
            else:
                assert trial["alert"] is None and trial["ids"] is None
                if arm=="I":
                    e=trial["events"][0]
                    assert e["comparison"]["first"]["decision"]["choice"]==201
                    assert e["decision"]==e["comparison"]["candidate"]["decision"]
                    assert e==dict(p.instant(prefix,archive[j],None,False,e),guard=e["guard"],follow=False)
                if tok==p.PAGE:
                    assert trial["events"][-1]["page"]==trial["events"][-1]["issued"]
# A mandatory page boundary defeats even a higher-scoring block marker.
h=[p.PAGE]+[7]*20000
z=torch.zeros(p.p.N,dtype=torch.float32)
z[p.p.BLOCK]=1
forced=p.instant(h,z.numpy().tobytes(),pieces,False)
assert "comparison" not in forced and forced["decision"]["choice"]==p.PAGE
assert forced["page"]==forced["issued"] and not p.p.restart(h,forced)
print("Constructed restart, native LF, valid continuation, page, double alarm and drift controls passed")
if sys.argv[1:]:
    assert len(sys.argv)==2
    folder = Path(sys.argv[1])
    for i in p.read(folder/"decision.json")["slots"]:
        row = p.SCHEDULE[i]
        p.verify(row,p.read(folder/f"output-{i}.json"),p.read(folder/f"scores-{i}.json"),pieces)
    print("All emitted IDs, full decoded bytes, event parts and contextual completions match")
assert not torch.cuda.is_initialized()
print("Eighteen rasters, exact stock and alternative score checks, monitoring and hook removal passed")
