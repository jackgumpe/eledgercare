"""Alter copies of observations in memory. All must be rejected before conclusions."""
from copy import deepcopy
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0116"))
import recount116 as study
import probe116 as r


def reject(name,fn,*args):
    try:
        fn(*args)
    except RuntimeError as exc:
        print("Rejected",name,"by",str(exc))
    else:
        raise AssertionError(name)


def damage(file,key,value):
    read=study.read
    fake=deepcopy(read(file))
    fake[key]=value
    with patch.object(study,"read",lambda k:fake if k==file else read(k)):
        reject(file+" "+key,study.custody)


damage("terminal","valid",[])
damage("return","file_lock_reacquired_and_returned",False)
damage("exit-S","returncode",1)
damage("valid-0","sha256","0"*64)
damage("verified-S","weights",{})
ids=study.read("output-w62")["token_ids"]
trace=study.read("scores-w62")
for idx in range(3):
    for k in ("before","repeat","page"):
        bad=deepcopy(trace)
        v=bad["observations"][idx]["vectors"]
        b=bytearray(r.unwrap(v[k]))
        b[4*500]^=1
        v[k]=r.wrap(bytes(b))
        reject(f"capture {idx} {k} bit",r.evaluate,r.ROW,ids,bad)
for key,value in (("prefix","0"*64),("position",2003),("excluded",14),("state",{})):
    bad=deepcopy(trace)
    bad["observations"][2]["target"][key]=value
    reject(key,r.evaluate,r.ROW,ids,bad)
for k,v in (("exceptions",[864,1995]),("calls",[2888]*2)):
    reject(k,r.evaluate,r.ROW,ids,dict(trace,**{k:v}))
for pos in (864,1907,1995,2887):
    bad=ids.copy()
    bad[pos]+=1
    reject(f"ID {pos}",r.evaluate,r.ROW,bad,trace)
print("24 deliberate faults rejected")
