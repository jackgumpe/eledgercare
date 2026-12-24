"""Frozen controls. Reuse WP-0086 stock references and the approved B code exactly."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
BASE = HERE.parent/"WP-0086"
sys.path[:0] = [str(HERE),str(BASE)]
import series as scale
sys.path.insert(0,str(HERE))
from audit import GIB, ROOT, encode, read, require, sha
from inputs import render, parse, validate, prompt
from fixture import TRUTH

PLAN = ROOT/"docs/coordination/WP-0087"
CASE = "w09"
CANDIDATE = BASE/"evidence/output-9.json"
STOCK = "65eb197540e447953620eaaa90c3b485741be1fa5fc6554f3a0e881ed394cabf"
HISTORICAL = "0fd2d094987abc1a10d90109fe73156b935f782ed6ec3667a4148370cb7c35e4"
N = 210
SUITE = 1800
REQUEST = scale.REQUEST
ARMS = "FNLD"
WARM = 5
# Each position twice per contrast, once in either direction.
ORDERS = "FNDL NLFD LDNF DFLN LDNF DFLN FNDL NLFD".split()
PAIRS = ["F"+x if order=="AB" else x+"F"
         for order,row in zip(REQUEST,ORDERS,strict=True) for x in row]
SCHEDULE = [["warm","W"]]+[[CASE,m] for m in ARMS+"".join(PAIRS)]
SLOTS = len(SCHEDULE)
FILES = {k:scale.FILES[k] for k in ("warm",CASE)}
DETAIL_FIELDS = frozenset(("layers","router","prefill_ids","prefill_ok",
                           "decode_positions_checked","decode_positions_ok"))
check_cutoff,check_fixtures = scale.check_cutoff,scale.check_fixtures


def sources():
    pins = scale.sources()
    require(sha(CANDIDATE.read_bytes())==STOCK and
            sha((scale.PLAN/"summary.json").read_bytes())==HISTORICAL,"reference drift")
    return dict(pins,stock=STOCK,history=HISTORICAL)


def expected_inputs():
    old = read(scale.PLAN/"rasters.json")
    return {c:old[c] for c in FILES}


def reference():
    row = read(CANDIDATE)
    require(sha(encode(row))==STOCK and row["count"]==N and
            [p["source_page"] for p in row["parsed"]]==[25,26,27],"stock bytes")
    validate(row,CASE,expected_inputs())
    for p,t in zip(row["parsed"],read(TRUTH)[24:27],strict=True):
        require(p["output"]["text"]==" ".join(l[0] for l in t["lines"]),"source truth")
    return row


def verify_output(row,slot,inputs,ref):
    case,arm = SCHEDULE[slot]
    if not slot:
        validate(row,case,inputs)
        warm = read(HERE.parent/"WP-0067/evidence/output-0.json")
        require(all(row[k]==warm[k] for k in ("token_ids","raw","stop","witness"))
                and row["parsed"][0]["output"]==warm["page"],"warm control")
        return
    target = ref
    if arm=="L":
        reduced = {k:v for k,v in ref["witness"].items() if k not in DETAIL_FIELDS}
        target = dict(ref,witness=reduced)
    else:
        validate(row,case,inputs)
    require(row["rasters"]==inputs[case] and encode(row)==encode(target),"stock projection")


def check_trace(t,slot,ids):
    case,arm = SCHEDULE[slot]
    require(slot>0 and t["mode"]==arm and t["slot"]==slot and t["case"]==CASE and
            t["binding"]==["B","B"] and t["skip"] and t["restored"] and t["reset"]
            and t["native_prefill"] and t["reduced"]==(arm=="L"),"trace arm")
    require(len(ids)==N and len(prompt(case))==827,"trace size")
    builds = scale.refresh(827,N)
    expected = [dict(layer=i,calls=N,builds=len(builds),hits=N-len(builds),
                     positions=builds,block_vectors=N) for i in range(12)]
    require(t["layers"]==expected,"cache lifetime")
    edges,pre = t["choices"],t["prefill"]
    if arm=="N":
        require(edges==pre==[],"unexpected clock")
    else:
        require(len(edges)==N+1 and [x[1] for x in edges]==ids+[1] and
                [x[2] for x in edges]==list(range(N+1)) and all(0<a[0]<b[0] for a,b in zip(edges,edges[1:]))
                and len(pre)==2 and 0<pre[0]<pre[1]<edges[0][0],"choice clocks")
    from regions import validate_stamps
    validate_stamps(t)


if __name__=="__main__":
    import json
    sources()
    reference()
    result = {}
    for c in FILES:
        images,result[c] = render(c)
        for image in images:
            image.close()
    require(result==expected_inputs(),"render mismatch")
    print(json.dumps(result,indent=2))
