"""Check the exact preservation of the 22 admission and 256 comparison paths without a model."""
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import protocol127 as p, lease127 as lease, recount127 as q
from audit import GIB
import protocol113 as old
from raw113 import source
import grade127, spacing127
from hashlib import sha256

assert p.FIRST == 26 and p.SLOTS==282 and p.SUITE==9600
assert p.SCHEDULE[:22]+p.SCHEDULE[26:]==old.SCHEDULE
assert p.SCHEDULE[22:26]==[[w,"dense",None] for w in old.DENSE]
assert p.ORDER==("stock","all","all","stock") and len(p.CASES)==64
assert p.GROUPS==dict(S=list(range(282))) and p.MAX_EVENTS==160
assert p.LIMIT==12*GIB and lease.RUN_LIMIT==128*2**20
assert lease.COORD.name==lease.PRIVATE.name=="WP-0127" and lease.LOCK==lease.VENV.parents[1]/"eledgercare-gpu.lock"
assert source.PLAN==q.register113.PLAN
assert len(p.references())>=12 and q.register113.identity()["pages"]==192
def reject(fn):
    try:
        fn()
    except (RuntimeError,ValueError):
        return
    raise AssertionError("missed rejection")
lease.check_disk(10*GIB+lease.HEADROOM,lease.RUN_LIMIT,True)
reject(lambda:lease.check_disk(10*GIB+lease.HEADROOM-1,0,True))
reject(lambda:lease.check_disk(10*GIB,lease.RUN_LIMIT+1,False))
reject(lambda:lease.deadline(0,9600*10**9+1,9600*10**9,0))
reject(lambda:lease.deadline(0,420*10**9+1,0,0))
reject(lambda:lease.deadline(0,600*10**9+1,None,0))
refs=q.register113.validate(json.loads((source.PLAN/"rasters.json").read_bytes()))
archive=HERE.parent/"WP-0113/raw-evidence"
dense={c:(archive/f"output-0-{p.CASES.index(c)}.json").read_bytes() for c in p.DENSE}
assert not grade127.dense(dense,refs)["passed"]
assert not grade127.full(json.loads((archive/"document-0.json").read_bytes()),refs)["passed"]
assert not __import__("os").environ.get("CUDA_VISIBLE_DEVICES")
assert len(spacing127.KEYS)==2
# Use the previous real slots and clocks as a control for the new offset.
q.E=archive
q.FIRST=old.FIRST
q.SCHEDULE=old.SCHEDULE
q.SLOTS=old.SLOTS
routes,cases,_=q.measure_routes()
assert all(v["passed"] for v in q.diagnostics().values())
assert len(q.audit(cases)["layers"])==11
tokens=p.lengths(q.read("trial-85")["document"])
docs=[q.document(j,arm,refs,tokens)[0] for j,arm in enumerate(p.ORDER)]
clock=q.clocks113.verify(docs)
assert sum(tokens.values())==24565
assert clock["comparisons"]["all_vs_stock"]["total"]["outcome"]=="faster"
docs[1]["windows"][20]["output"]="0"*64
reject(lambda:q.clocks113.verify(docs))
print("22 admission slots, 4 gates, 256 measured windows, resource limits and archived loss controls passed")
