"""Check the exact study design against the archived controls on the CPU."""
from pathlib import Path
import sys
import json
import hashlib
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import protocol111 as p
import clocks111 as c
import observe111
import precheck110


def reject(fn,*args):
    try:
        fn(*args)
    except (ValueError, RuntimeError):
        return
    raise AssertionError("bad control accepted")


def confirm():
    precheck110.confirm()
    assert p.SLOTS==118 and p.FIRST==22 and p.SCHEDULE[10:21]==[
        ["gpu","layer-"+str(i),None] for i in p.LAYERS]
    assert p.ORDER==c.ORDER and p.CASES==c.CASES and p.TOKENS==c.N
    assert p.counts(16)==dict(prompt=[16]*11,decode=[6105]*11)
    assert sum(p.WIDTH)*6325*11==2208588800
    assert 11*p.BANK==4620*2**20
    for case,n in (("w09",246),("w02",3223)):
        old=json.loads((p.HISTORY/f"routes-{case}.json").read_bytes())
        layers=[{k:old[k] for k in ("x","y","weights")}]
        layers.extend([dict.fromkeys(layers[0],"0"*64) for _ in range(10)])
        ledger=dict(old,layers=layers,layers_sha256=observe111._digest(layers))
        assert observe111.verify(ledger,old,n)["rows"]==n
        reject(observe111.verify,dict(ledger,layers=layers[:-1]),old,n)
        reject(observe111.verify,dict(ledger,x="1"*64),old,n)
    print("Prior histories and synthetic layer metadata passed, missing layer and drift rejected")
    def snap(a):
        return dict(allocated=a,reserved=a,peak_allocated=a,peak_reserved=a)
    b=snap(6*p.GIB)
    h=snap(6*p.GIB+11*p.BANK)
    rec=dict(layers=11,widths=[1,2],checked_tensors=33,checked_matrices=2112,graph_count=22,
             bank_bytes=p.BANK*11,before=b,packed=h,ready=h,last=h,after=b)
    p.bank_check(rec,(1,2),True)
    for k,v in (("graph_count",21),("after",h),("packed",b),("ready",snap(p.LIMIT+1))):
        reject(p.bank_check,dict(rec,**{k:v}),(1,2),True)
    docs=[]
    for d,arm in enumerate(p.ORDER):
        start=d*10**9
        ws=[]
        for j,case in enumerate(p.CASES):
            raw=(p.HERE.parent/f"WP-0086/evidence/output-{j+1}.json").read_bytes()
            assert len(json.loads(raw)["token_ids"])==p.TOKENS[case]
            ws.append(dict(case=case,tokens=p.TOKENS[case],output=hashlib.sha256(raw).hexdigest(),
                           start_ns=start+2*j+1,end_ns=start+2*j+2))
        docs.append(dict(arm=arm,start_ns=start,end_ns=start+100,windows=ws,joined=c.JOIN_HASH))
    panel=c.verify(docs)
    assert all(v["total"]["outcome"]=="unresolved" for v in panel["comparisons"].values())
    changed=deepcopy(docs)
    changed[-1]["windows"][1]["tokens"]-=1
    reject(c.verify,changed)
    print("Verified 118 slots, bank guard failures, six synthetic clocks and 16 stock outputs")


if __name__=="__main__":
    confirm()
