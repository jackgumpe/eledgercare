"""Alter copies of observations in memory. All must be rejected before conclusions."""
from copy import deepcopy
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0114"))
import recount114 as study
import rules114 as r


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


damage("terminal","valid",[0,1,2])
damage("return","file_lock_reacquired_and_returned",False)
damage("exit-S","returncode",1)
damage("valid-2","sha256","0"*64)
damage("verified-S","weights",{})
for row in r.SCHEDULE:
    case=f"w{row[0]:02}"
    x=study.read("output-"+case)["token_ids"]
    original=study.read("scores-"+case)
    for k in ("before","repeat","page"):
        bad=deepcopy(original)
        changed=bytearray(r.unwrap(bad["vectors"][k]))
        changed[4*500]^=1
        bad["vectors"][k]=r.wrap(bytes(changed))
        reject(case+" "+k+" one bit",r.evaluate,row,x,bad)
    bad=deepcopy(original)
    bad["target"]["prefix"]="0"*64
    reject(case+" prefix",r.evaluate,row,x,bad)
    bad=deepcopy(original)
    bad["calls"][1]-=1
    reject(case+" missing terminal guard",r.evaluate,row,x,bad)
    ids=x.copy()
    ids[row[3]]=row[4]
    reject(case+" excluded emission",r.evaluate,row,ids,original)
print("29 damaged records rejected without changing the archive")
