"""Exercise corruption paths in memory. No writes or device access."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0113"))
import recount113 as r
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
    with patch.object(r,"E",r.HERE/"evidence"):
        reject("erased strict error","failure",["reason"],"ok",r.custody,True)
        reject("invented strict receipt","terminal",["valid"],list(range(45)),r.custody,True)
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
    inputs=r.json.loads((r.C/"rasters.json").read_bytes())
    tokens=r.lengths(r.read("trial-85")["document"])
    def test_doc(d,arm):
        r.document(d,arm,inputs,tokens)
    reject("stale expert call","trial-150",["experts","decode",0],0,test_doc,2,"all")
    reject("lost router","trial-86",["projection","counts",0],1,test_doc,1,"all")
    reject("missed disposal","trial-213",["projection","disposal"],[],test_doc,2,"all")
    reject("old join","trial-85",["document","joined"],"0"*64,test_doc,0,"stock")
    reject("setup excluded","trial-213",["document","start_ns"],
           r.read("trial-150")["window"]["start_ns"],test_doc,2,"all")
    reject("short record","trial-277",["document","windows",7,"tokens"],0,test_doc,3,"stock")
    print("16 corrupted controls rejected in memory, archives untouched")


if __name__=="__main__":
    main()
