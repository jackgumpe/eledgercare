"""Four CPU modes. No inference and no application import."""
from pathlib import Path
from time import perf_counter_ns as clock
from hashlib import sha256
import json
import os
import platform
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from guard import Rolling, Mailbox, K, Capture, load, need, PINS

ORDERS = ("SIQH","IHSQ","HQIS","QSHI")
CASES = ("order","inspection","stress")
PLAN = HERE.parents[1]/"coordination/WP-0084"


def schedule():
    return [(block,case,i,mode) for block in range(3)
            for case in CASES[block:]+CASES[:block] for i,order in enumerate(ORDERS) for mode in order]


def reference(fn,ids,width,k=K):
    return [fn(Capture(),ids[:i],k,width,set()).value for i in range(len(ids)+1)]


def digest(seq):
    return sha256(json.dumps([sorted(s) for s in seq],separators=(",",":")).encode()).hexdigest()


def run(mode,fn,ids,width,expected):
    need(mode in tuple("SIHQ") and len(expected)==len(ids)+1,"run settings")
    initial = min(K-1,len(ids))
    results = [frozenset()]*(initial+1)
    remaining = ids[initial:]
    prep = collect = removed = 0
    mailbox = local = history = None
    start = clock()
    if mode=="S":
        history = ids[:initial]
    elif mode=="I":
        local = Rolling(width,seed=ids[:initial])
    else:
        mailbox = Mailbox(width,seed=ids[:initial])
    setup = clock()-start
    try:
        for x in remaining:
            a = clock()
            if mode=="S":
                history.append(x)
            elif mode=="I":
                value = local.push(x)
            else:
                mailbox.send(x)
            b = clock()
            if mode=="Q":
                need(mailbox.ready.wait(5),"helper timeout")
            c = clock()
            if mode=="S":
                value = fn(Capture(),history,K,width,set()).value
            elif mode!="I":
                value = mailbox.receive()
            d = clock()
            prep += b-a
            removed += c-b
            collect += d-c
            results.append(value)
    finally:
        end = clock()
        if mailbox is not None:
            mailbox.close()
        mailbox = local = history = None
        reset = clock()-end
    wall = clock()-start
    need(results==expected,"prefix mismatch")
    return dict(setup=setup,prep=prep,collect=collect,reset=reset,removed=removed,wall=wall,
                charge=setup+prep+collect+reset,seal=digest(results))


def main():
    need(os.getenv("CUDA_VISIBLE_DEVICES")=="" and sys.version_info[:3]==(3,12,10),"chair runtime")
    fn,cases = load()
    expected = {k:reference(fn,*v) for k,v in cases.items()}
    for mode in "SIHQ":
        run(mode,fn,*cases["order"],expected["order"])
    print(json.dumps(dict(python=platform.python_version(),pins=PINS,warm="SIHQ",units="ns",
                          switch_s=sys.getswitchinterval(),clock=vars(__import__("time").get_clock_info("perf_counter")))),
          flush=True)
    for slot,(block,case,i,mode) in enumerate(schedule()):
        print(json.dumps(dict(slot=slot,block=block,case=case,order=i,mode=mode,
                              **run(mode,fn,*cases[case],expected[case]))),flush=True)


if __name__=="__main__":
    main()
