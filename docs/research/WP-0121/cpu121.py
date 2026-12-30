"""Frozen-CPU integration using archived real scores. No inference."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker121 as worker
import lease121 as lease
import probe121 as p
import register113
from raw113 import source
from check114 import functions
from local_ocr import observer
import torch

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==p.HERE==HERE
assert worker.PLAN==p.PLAN and lease.SLOTS==12 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0121" and lease.sources() and len(p.references())==8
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
from check121 import archived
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


for case in p.CASES:
    out,obs=archived(case)
    h=out["token_ids"]
    archive={e["position"]:p.unwrap(e["raw"]) for e in obs["events"]}
    j=min(archive)
    q=replay("F",h,archive,max(archive))
    if case in ("aligned","moved"):
        assert q["ids"]==h[:197] and q["alert"]["candidate"]["decision"]["choice"]==262
        p.check_attempt("F",q["ids"],q,None,pieces,True)
        assert replay("H",h,archive,j)["events"][0]["decision"]["choice"]==262
        # Construct a second alarm. This is a deliberately artificial vector after 262.
        marker=torch.zeros(p.N,dtype=torch.float32)
        marker[p.BLOCK]=1
        test={j:archive[j],j+1:marker.numpy().tobytes()}
        second=replay("F",h[:j]+[262],test,j+1,q,1)
        assert second["ids"][-1]==262 and second["alert"]["cancel"]
        p.check_attempt("F",second["ids"],second,q,pieces,True)
        restored=replay("F",h,archive,j+1,q,2)
        assert restored["events"]==q["events"] and restored["ids"] is None
        try:
            replay("F",[0]+h[1:],archive,j,q,1)
        except RuntimeError as e:
            assert "replay drift" in str(e)
        else:
            raise AssertionError("replay drift missed")
    else:
        assert q["ids"] is None and q["alert"] is None
        p.check_attempt("F",h,dict(q,calls=len(h)+1),None,pieces,False)
    a=replay("A",h,archive,j)
    assert a["events"][0]["decision"]["choice"]==223
    print(case,j,"abort",q["ids"] is not None)
if sys.argv[1:]:
    assert len(sys.argv)==2
    folder = Path(sys.argv[1])
    for i in p.read(folder/"decision.json")["slots"]:
        row = p.SCHEDULE[i]
        p.verify(row,p.read(folder/f"output-{i}.json"),p.read(folder/f"scores-{i}.json"),pieces)
    print("All emitted IDs, full decoded bytes, event parts and contextual completions match")
assert not torch.cuda.is_initialized()
print("Twelve rasters, exact stock and alternative score checks, monitoring and hook removal passed")
