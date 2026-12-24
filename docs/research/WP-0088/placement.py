"""Static, balanced topology design. All controls use the retained B intervention."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"WP-0087")]
import study as previous
from study import (CASE,N,FILES,SUITE,REQUEST,scale,reference,expected_inputs,render,parse,
                   check_fixtures,check_cutoff,prompt)
sys.path.insert(0,str(HERE))
sys.path.append(str(HERE.parent/"WP-0069"))
from audit import GIB,ROOT,read,require,sha

PLAN = ROOT/"docs/coordination/WP-0088"
BINARY = "2886a903a907a3a7fcc17e58a8ed6ca848cf886ad96ef5b3f360cae54d968fce"
CUPTI = "e2f9ed861fe27c492b8bb52b5e3220ef5120f3edcda36312e96b7fd8a186be3e"
HEADER = "4b497c907a116db81a0b6cb363193b069f55410bbda0b34c8ed4638aee5d8910"
ALL = list(range(12))
TOPOLOGY = dict(allowed=ALL, cores=[[i,i+6] for i in range(6)],
                l3=[[0,1,2,6,7,8],[3,4,5,9,10,11]])
ROUND = "UPST PTUS TSPU SUTP TSPU SUTP UPST PTUS".split()
ANCHORS = {"S":[0,3,10,7,4,1,6,9],"T":[4,10,6,0,9,3,1,7]}
HISTORY = HERE.parent/"WP-0083/evidence"
TRACE = "014fd9bedac0ab1f2dc13940dc29568f0a4175264311f620e025d3b08d7ffaa7"
WARM = 4
SCHEDULE = [["warm","W"],[CASE,"H"],[CASE,"F"],[CASE,"H"]]
MASKS = [ALL]*WARM
PAIRS = []


def masks(test,j):
    if test=="U":
        return ALL,ALL
    if test=="P":
        return ALL,[1]
    a = ANCHORS[test][j]
    within = sorted([a,a+(1 if a%3==0 else -1)])
    if test=="S":
        return sorted([a,(a+6)%12]),within
    return within,sorted([a,a+(3 if a%6<3 else -3)])


for j,row in enumerate(ROUND):
    for name in row:
        x,y=masks(name,j)
        i=len(SCHEDULE)
        order=REQUEST[j]
        pair=[i,i+1] if order=="AB" else [i+1,i]
        PAIRS.append(dict(test=name,reference=pair[0],candidate=pair[1],order=order))
        SCHEDULE.extend([[CASE,"H"],[CASE,"H"]])
        MASKS.extend([x,y] if order=="AB" else [y,x])
for mode in "HFHQQHQHHQHG":
    SCHEDULE.append([CASE,mode])
    MASKS.append(ALL)
SLOTS=len(SCHEDULE)
require(SLOTS==len(MASKS)==80 and len(PAIRS)==32,"population")


def sources():
    require(sha((HISTORY/"trace-20.json").read_bytes())==TRACE,"history")
    return dict(previous.sources(), history_trace=TRACE, topology=TOPOLOGY, masks=MASKS,
                reader=BINARY,cupti=CUPTI,header=HEADER)


def verify_output(row,slot,inputs,ref):
    previous.verify_output(row,int(bool(slot)),inputs,ref)


def check_trace(t,slot,ids):
    require(0<slot<SLOTS and slot==t["slot"] and [t["case"],t["mode"]]==SCHEDULE[slot],"slot")
    # Every measured mode, including H/Q/G, has the complete F witness and B path.
    previous.check_trace(dict(t,slot=1,mode="F"),1,ids)
    from topology import validate
    validate(t,slot)


if __name__=="__main__":
    import json
    sources()
    reference()
    result={}
    for case in FILES:
        images,result[case]=render(case)
        for image in images:
            image.close()
    require(result==expected_inputs(),"render mismatch")
    print(json.dumps(result,indent=2))
