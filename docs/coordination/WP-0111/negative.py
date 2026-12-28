"""Exercise corruption paths in memory. No writes or device access."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0111"))
import recount111 as r
from unittest.mock import patch

def reject(label,name,key,new,fn,*args):
    raw=r.read
    damaged=raw(name)
    ref=damaged
    for k in key[:-1]:
        ref=ref[k]
    ref[key[-1]]=new
    def fake(k):
        return damaged if k==name else raw(k)
    with patch.object(r,"read",fake):
        try:
            fn(*args)
        except (ValueError,RuntimeError) as e:
            print("rejected",label,"due to",e)
        else:
            raise AssertionError("accepted "+label)


def main():
    _,cases,_=r.measure_routes()
    key=next(k for k,v in cases.items() if len(v)==2)
    reject("archived worker missing","return",["supervisor_and_worker_absent"],False,r.custody)
    reject("truncated lease","terminal",["valid"],[],r.custody)
    reject("altered receipt","valid-14",["sha256"],"a"*64,r.measure_routes)
    reject("peak over limit","trial-9",["snapshot","ready","peak_reserved"],r.LIMIT+1,r.audit,cases)
    reject("missing layer","trial-21",["qualified"],[1,2,3],r.audit,cases)
    reject("one changed bit","trial-16",["cases",key,"split",1,4],1,r.audit,cases)
    reject("false recovery","trial-20",["recovery","large",5],False,r.audit,cases)
    reject("old grid recurrence","trial-10",["witnesses",0,"candidate"],-1,r.audit,cases)
    reject("stale expert call","trial-54",["experts","decode",0],0,r.document,2,"all")
    reject("lost router","trial-52",["projection","counts",0],1,r.document,1,"current")
    reject("missed disposal","trial-69",["projection","disposal"],[],r.document,2,"all")
    reject("old join","trial-37",["document","joined"],"0"*64,r.document,0,"stock")
    reject("setup excluded","trial-69",["document","start_ns"],
           r.read("trial-54")["window"]["start_ns"],r.document,2,"all")
    reject("short record","trial-117",["document","windows",7,"tokens"],0,r.document,5,"stock")
    print("14 corrupted controls rejected in memory, archives untouched")


if __name__=="__main__":
    main()
