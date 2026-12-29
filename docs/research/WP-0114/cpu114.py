"""Offline preflight of the exact worker bindings and CPU tensor snapshots."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker114 as worker
import lease114 as lease
import rules114 as r
import tap114 as tap
import check114 as check
import register113
from raw113 import source
from audit import read
import torch
from local_ocr import observer

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==r.HERE==HERE
assert worker.PLAN==r.PLAN and lease.SLOTS==4 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0114" and tap.TOOL!=observer.TOOL_ID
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
    history = check.ids(row)
    probe=tap.Capture(repeat,page,row,history,device="cpu")
    st=dict(marker_cum=0,scanned=0,page_len=0)
    buf=torch.frombuffer(bytearray(check.fake(row)),dtype=torch.float32)
    old=buf.clone()
    targets={fn.__code__:observer.TargetSpec(fn.__module__,fn.__qualname__,fn.__name__)
             for fn in (repeat,page)}
    with observer.InferenceMonitor(targets),probe.observe():
        for j in range(row[3]+1):
            buf.copy_(old)
            h=history[:j]
            repeat(buf,h,35,1024,set())
            page(buf,h,3,r.PAGE,r.EOS,20000,st)
    assert probe.record(row[3])["vectors"]==check.fixture(row,check.fake(row))["vectors"]
    assert int(torch.argmax(buf))==row[5]
    assert all(sys.monitoring.get_tool(k) is None for k in (tap.TOOL,observer.TOOL_ID))
assert not torch.cuda.is_initialized()
print("Four Stock records, twelve input rasters, simultaneous monitors and exact tensor copies passed")
