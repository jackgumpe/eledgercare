"""Offline tests run with CPython 3.12 and no packages."""
from pathlib import Path
from itertools import product
from threading import enumerate as threads
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from guard import Rolling, Mailbox, load, need, PINS
from series import digest, reference, ORDERS, run, schedule, CASES
from report import audit, contrast


def reject(f,*args):
    try:
        f(*args)
    except ValueError:
        return
    raise AssertionError("bad fixture passed")


def check():
    fn,cases = load()
    before = threads()
    count = 0
    for k,w in [(2,3),(3,5),(4,4)]:
        for ids in product((1,2),repeat=9):
            index = Rolling(w,k)
            expected = reference(fn,ids,w,k)
            for n,x in enumerate(ids,1):
                actual = index.push(x)
                need(actual==expected[n] and len(index.fifo)==min(max(n-k+1,0),w-k+1)
                     and sum(sum(d.values()) for d in index.follow.values())==len(index.fifo),
                     "count or mask")
                count += 1
    for ids,tail in [([7]*34+[8]+[9]*59+[7]*35,[{8},{7}]),([7]*129,[{7},{7}])]:
        index = Rolling(128)
        need([index.push(x) for x in ids]==reference(fn,ids,128)[1:] and
             reference(fn,ids,128)[-2:]==tail,"expiry")
    expected = {k:reference(fn,*v) for k,v in cases.items()}
    s = expected["stress"]
    need((sum(map(bool,s)),sum(map(len,s)),max(map(len,s)))==(59,1274,28),"stress")
    for name,(ids,width) in cases.items():
        need(all(x not in ban for x,ban in zip(ids,expected[name][:-1],strict=True)),"banned input")
        for code in "IHQS":
            run(code,fn,ids,width,expected[name])
    wrong = expected["order"].copy()
    wrong[-1] = frozenset((-1,))
    reject(run,"H",fn,*cases["order"],wrong)
    reject(Rolling,34)
    box = Mailbox(128)
    try:
        reject(box.receive)
        box.send(1)
        reject(box.send,2)
        need(box.receive()==frozenset(),"first response")
    finally:
        box.close()
    reject(box.send,3)
    need(before==threads(),"leaked worker")
    need(len(set(a+b for order in ORDERS for a,b in zip(order,order[1:])))==12 and
         all(len(set(line))==4 for line in (*ORDERS,*zip(*ORDERS))),"balance")
    data = [dict(I=dict(i=2),H=dict(i=1)) for _ in range(12)]
    need(contrast(data,"I","H","i")["passes"],"positive fixture")
    data[0]["H"]["i"] = 5
    need(not contrast(data,"I","H","i")["passes"],"zero block")
    head = dict(pins=PINS,python="3.12.10",units="ns",warm="SIHQ",
                clock=dict(monotonic=True,adjustable=False))
    seals = {k:digest(v) for k,v in expected.items()}
    records = [dict(slot=i,block=b,case=c,order=j,mode=m,seal=seals[c],
                    setup=1,prep=1,collect=1,reset=1,removed=2,charge=4,wall=6)
               for i,(b,c,j,m) in enumerate(schedule())]
    need(tuple(audit([head]+records))==CASES,"synthetic replay")
    reject(audit,[head]+records[:-1])
    for kw in (dict(mode="Q"),dict(seal=""),dict(charge=5),dict(wall=4)):
        reject(audit,[head,dict(records[0],**kw)]+records[1:])
    print(count,"short prefix checks, 3 full streams x 4 modes, expiry, parity failures, cleanup and replay passed")


if __name__=="__main__":
    check()
