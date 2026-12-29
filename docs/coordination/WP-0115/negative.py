"""Alter copies of observations in memory. All must be rejected before conclusions."""
from copy import deepcopy
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"research/WP-0115"))
import recount115 as study
import rules115 as r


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
    for idx in range(len(original["observations"])):
        for k in ("before","repeat","page"):
            bad=deepcopy(original)
            v=bad["observations"][idx]["vectors"]
            changed=bytearray(r.unwrap(v[k]))
            changed[4*500]^=1
            v[k]=r.wrap(bytes(changed))
            reject(f"{case} decision {idx} {k} one bit",r.evaluate,row,x,bad)
    bad=deepcopy(original)
    bad["observations"][0]["target"]["prefix"]="0"*64
    reject(case+" prefix",r.evaluate,row,x,bad)
    bad=deepcopy(original)
    bad["calls"][1]-=1
    reject(case+" missing terminal guard",r.evaluate,row,x,bad)
    bad=deepcopy(original)
    bad["exceptions"].append(row[3]+1)
    reject(case+" extra exemption",r.evaluate,row,x,bad)
    ids=x.copy()
    ids[row[3]]=row[4] if row[0]==2 else row[5]
    reject(case+" wrong emission",r.evaluate,row,ids,original)
print("42 damaged records rejected without changing the archive")
