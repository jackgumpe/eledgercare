"""Frozen-CPU integration using archived real scores. No inference."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker122 as worker
import lease122 as lease
import probe122 as p
import register113
from raw113 import source
from check114 import functions
from local_ocr import observer
import torch

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==p.HERE==HERE
assert worker.PLAN==p.PLAN and lease.SLOTS==17 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0122" and lease.sources() and len(p.references())==10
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
assert pieces(p.N-1) is None
from check122 import archived,check
check(pieces)
remaining = [p.MAX_EVENTS]


def replay(arm,hist,archive,stop,first=None,stage=0):
    tap = p.Capture(arm,pieces,remaining,first,stage,device="cpu")
    scope = dict(zip(p.KEYS,(repeat,page)))
    st = dict(marker_cum=0,scanned=0,page_len=0)
    buf = torch.zeros(p.N,dtype=torch.float32)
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


out,obs=archived("B")
old=obs["events"][0]
j=old["position"]
prefix=out["token_ids"][:j]
archive={j:p.unwrap(old["raw"])}
for arm,choice in zip("BUFHA",(343,201,201,262,223)):
    result=replay(arm,prefix,archive,j)
    ev,=result["events"]
    assert ev["decision"]["choice"]==choice and result["ids"] is None
    assert result["fork"]==(196 if arm=="F" else None)

# Force only test scores here. These marker/number vectors are not observations.
for tok,alarm in ((p.BLOCK,True),(10925,False),(p.PAGE,False)):
    z=torch.zeros(p.N,dtype=torch.float32)
    z[tok]=1
    test={**archive,j+1:z.numpy().tobytes()}
    trial=replay("F",prefix+[201],test,j+1)
    assert alarm==(trial["ids"] is not None)
    if alarm:
        assert trial["alert"]["candidate"]["decision"]["choice"]==262
        p.check_attempt("F",trial["ids"],trial,None,pieces,True)
        second=replay("F",prefix+[262],test,j+1,trial,1)
        assert second["ids"]==prefix+[262] and second["alert"]["cancel"]
        p.check_attempt("F",second["ids"],second,trial,pieces,True)
        restored=replay("F",prefix+[201],test,j+1,trial,2)
        assert restored["events"]==trial["events"] and restored["ids"] is None
        try:
            replay("F",[0]+prefix[1:],archive,j,trial,1)
        except RuntimeError as e:
            assert "replay drift" in str(e)
        else:
            raise AssertionError("missing drift check")
    else:
        assert trial["alert"] is None and trial["events"][-1]["decision"]["choice"]==tok
print("Constructed immediate success, protected page transition and double alarm controls passed")
if sys.argv[1:]:
    assert len(sys.argv)==2
    folder = Path(sys.argv[1])
    for i in p.read(folder/"decision.json")["slots"]:
        row = p.SCHEDULE[i]
        p.verify(row,p.read(folder/f"output-{i}.json"),p.read(folder/f"scores-{i}.json"),pieces)
    print("All emitted IDs, full decoded bytes, event parts and contextual completions match")
assert not torch.cuda.is_initialized()
print("Fifteen rasters, exact stock and alternative score checks, monitoring and hook removal passed")
