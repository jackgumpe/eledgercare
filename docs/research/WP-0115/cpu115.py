"""Offline preflight of the exact worker bindings and CPU tensor snapshots."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker115 as worker
import lease115 as lease
import rules115 as r
import tap115 as tap
import check115 as check
import register113
from raw113 import source
from audit import read
import torch
from local_ocr import observer

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==r.HERE==HERE
assert worker.PLAN==r.PLAN and lease.SLOTS==4 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0115" and tap.TOOL!=observer.TOOL_ID
assert lease.sources() and worker.reference()["w02"]==worker.pinned("w02")
worker.audit_binding(torch.nn.Identity())
inputs=register113.validate(read(r.PLAN/"rasters.json"))
assert source.FILES is register113.reader.FILES and len(worker.render.__globals__["FILES"])==17
repeat,page = check.functions()
torch.set_num_threads(1)
for row in r.SCHEDULE:
    case=f"w{row[0]:02}"
    source.validate(read(r.reference_path(row)),case,inputs)
    images,rasters=source.render(case)
    assert rasters==inputs[case]
    for image in images:
        image.close()
    original,history,images = check.sample(row)
    probe=tap.Capture(repeat,page,row,original,device="cpu")
    st=dict(marker_cum=0,scanned=0,page_len=0)
    buf=torch.zeros(r.N,dtype=torch.float32)
    targets={fn.__code__:observer.TargetSpec(fn.__module__,fn.__qualname__,fn.__name__)
             for fn in (repeat,page)}
    scope={r.KEY:repeat}
    with observer.InferenceMonitor(targets),probe.observe(),r.intervene(scope,row,original):
        for j in range(len(history)+1):
            if j in images:
                buf.copy_(torch.frombuffer(bytearray(images[j]),dtype=torch.float32))
            h=history[:j]
            scope[r.KEY](buf,h,35,1024,set())
            page(buf,h,3,r.PAGE,r.EOS,20000,st)
            if j in images:
                assert int(torch.argmax(buf))==history[j]
    assert scope[r.KEY] is repeat
    r.evaluate(row,history,probe.record(len(history)))
    if row[0]==2:
        from tempfile import TemporaryDirectory
        from record115 import retain
        with TemporaryDirectory() as scratch:
            out = read(r.reference_path(row))
            del out["parsed"]
            h,obs,verdict = retain(Path(scratch),row,out,probe,inputs)
            assert h==r.references()[0] and verdict["window"]==2
    assert all(sys.monitoring.get_tool(k) is None for k in (tap.TOOL,observer.TOOL_ID))
assert not torch.cuda.is_initialized()
print("Four Stock records, twelve input rasters, simultaneous monitors and exact tensor copies passed")
