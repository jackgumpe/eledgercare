"""CPU-only mutation checks for the offline reader. Never write to evidence."""
from pathlib import Path
from unittest.mock import patch
import sys

HERE = Path(__file__).resolve().parents[2]/"research/WP-0105"
sys.path.insert(0,str(HERE))
import recount as r


def reject(fn, file, mutate, message):
    changed=r.read(file)
    mutate(changed)
    original=r.read
    with patch.object(r,"read",lambda key:changed if key==file else original(key)):
        try:
            fn()
        except RuntimeError as error:
            if str(error)!=message:
                raise
            print("Rejected",file,message)
            return
    raise RuntimeError("accepted a negative control")


if __name__=="__main__":
    r.custody()
    _,cases,labels = r.measure_routes()
    outcomes = r.audit(cases,labels)
    r.clocks(outcomes,cases,labels)

    reject(r.custody,"terminal",lambda t:t.update(released=False),"slots")
    reject(r.custody,"return",lambda t:t.update(file_lock_reacquired_and_returned=False),"retirement")
    reject(r.measure_routes,"trial-4",lambda t:t["retained"]["choices"].pop(),"reference")
    reject(r.measure_routes,"routes-w09",lambda t:t["ids"][0][0].clear(),"ID bounds")
    audit=lambda:r.audit(cases,labels)
    reject(audit,"trial-6",lambda a:a["rejected"].pop(),"rejections")
    reject(audit,"trial-6",lambda a:a["eligible"].append("grid"),"quarantine")
    reject(audit,"trial-6",lambda a:a["cases"]["w02-1"]["variants"]["gather"][1].__setitem__(6,1),
           "stage tally")
    reject(audit,"trial-6",lambda a:a["cases"]["w02-13"]["counts"].__setitem__(1,1),"counts")
    clocks=lambda:r.clocks(outcomes,cases,labels)
    reject(clocks,"trial-7",lambda t:t["blocks"]["w09-1"][0].reverse(),"balanced blocks")
    reject(clocks,"trial-7",lambda t:t["blocks"]["w02-1"].pop(),"balanced blocks")
    print("Original inputs accepted and ten isolated mutations rejected")
