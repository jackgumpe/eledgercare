"""Frozen-CPU integration using archived real scores. No inference."""
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
assert os.environ["CUDA_VISIBLE_DEVICES"]==""
import worker119 as worker
import lease119 as lease
import probe119 as p
import register113
from raw113 import source
from check114 import functions
from local_ocr import observer
import torch

assert not torch.cuda.is_initialized() and lease.HERE==worker.HERE==p.HERE==HERE
assert worker.PLAN==p.PLAN and lease.SLOTS==6 and worker.RECORD==lease.RECORD
assert lease.PRIVATE.name=="WP-0119" and lease.sources() and len(p.references())==6
assert worker.reference()["w02"]==worker.pinned("w02")
worker.audit_binding(torch.nn.Identity())
inputs = p.inputs()
assert source.FILES is not register113.reader.FILES and len(worker.render.__globals__["FILES"])==17
assert set(inputs)=={"aligned","moved"}
for case in p.CASES:
    images,rasters = source.render(case)
    assert rasters==inputs[case]
    for image in images:
        image.close()
repeat,page = functions()
torch.set_num_threads(1)
pieces = p.Pieces(worker.MODEL/"tokenizer.json")
assert pieces(p.N-1) is None
late = p.HERE.parent/"WP-0116/evidence"
prior = p.read(late/"output-w62.json")["token_ids"]
archives = {e["target"]["position"]:p.unwrap(e["vectors"]["before"])
            for e in p.read(late/"scores-w62.json")["observations"]}
assert sorted(archives)==[864,865,1995]
for arm in "SAB":
    tap = p.Capture(arm,pieces,[p.MAX_EVENTS],"cpu")
    scope = dict(zip(p.KEYS,(repeat,page)))
    history = p.read(p.SOURCE)["token_ids"] if arm=="S" else prior
    st = dict(marker_cum=0,scanned=0,page_len=0)
    buf = torch.zeros(p.N,dtype=torch.float32)
    targets = {fn.__code__:observer.TargetSpec(fn.__module__,fn.__qualname__,fn.__name__)
               for fn in (repeat,page)}
    end = {"S":len(history),"A":1995,"B":864}[arm]
    with observer.InferenceMonitor(targets),tap.install(scope):
        for j in range(end+1):
            if j in archives:
                buf.copy_(torch.frombuffer(bytearray(archives[j]),dtype=torch.float32))
            h = history[:j]
            scope[p.KEYS[0]](buf,h,35,1024,set())
            scope[p.KEYS[1]](buf,h,3,p.PAGE,p.EOS,20000,st)
            if j in archives and tap.events and tap.events[-1]["position"]==j:
                expected = 223 if j==1995 else 262 if arm=="B" else history[j]
                assert int(torch.argmax(buf))==expected
    assert list(scope.values())==[repeat,page] and tap.n==end+1
    if arm=="S":
        assert p.prev.verify(["w62","S"],p.read(p.SOURCE),tap.snapshot(),pieces)["changes"]==[]
    assert [e["position"] for e in tap.events]==([864,865,1995] if arm=="A" else [864])
    assert sys.monitoring.get_tool(observer.TOOL_ID) is None
    print(arm,[(e["position"],e["decision"]["choice"]) for e in tap.events])
for i in (3,6):
    # The old merging and conflicting controls exercise both sides of the eligibility test.
    out=p.read(p.OLD/f"evidence/output-{i}.json")
    tr=p.read(p.OLD/f"evidence/scores-{i}.json")
    tr["spelling"]=p.chunks(out["token_ids"],pieces)
    gate=p.verify([out["case"],"S"],out,tr,pieces)["gate"]
    assert gate["eligible"]==(i==6)
    if i==6:
        assert gate["position"]==196 and gate["earlier"]==70 and gate["prior_top"]==131
    print("Previous input",out["case"],"eligible",gate["eligible"])
if sys.argv[1:]:
    assert len(sys.argv)==2
    folder = Path(sys.argv[1])
    for i in p.read(folder/"decision.json")["slots"]:
        row = p.SCHEDULE[i]
        p.verify(row,p.read(folder/f"output-{i}.json"),p.read(folder/f"scores-{i}.json"),pieces)
    print("All emitted IDs, full decoded bytes, event parts and contextual completions match")
assert not torch.cuda.is_initialized()
print("Six rasters, exact stock and alternative score checks, monitoring and hook removal passed")
