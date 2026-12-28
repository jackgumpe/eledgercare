"""CPU checks for the numerical panel, store population, gate PTX and clock protocol."""
from pathlib import Path
import sys
import json
import re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protocol109 import HERE, ARMS, BLOCKS, stages, timing_order, screen
import probes108 as probes
import stores108 as stores
from emission108 import verified

def confirm():
    raw = json.loads((HERE.parents[1]/"coordination/WP-0109/compiled.json").read_bytes())
    code = raw["ptx"]
    assert verified(raw) and ".reqntid 32" in code
    assert "fma." not in code and code.count("mul.rn.f32")==40 and code.count("add.rn.f32")==44
    assert re.findall(r"shfl\.sync\.bfly\.b32 [^;]+?, (\d+), 31, 0xffffffff;",code)==["16","8","4","2","1"]
    assert code.count("cvt.rn.bf16.f32")==code.count("st.global.b16")==1
    assert all((q*43691)>>18==q//6 for q in range(12))
    print("sm_120 gate, 40 products, 44 additions, descending shuffles, one BF16 store")
    rows,token = probes._fixtures()
    old = [probes._predict(t,True) for t in rows]
    new = [probes._predict(t) for t in rows]
    dist = sum(new[i:i+3]!=old[i:i+3] for i in range(22,len(rows)-1,3))
    assert all(sorted(new[i:i+3])==[0,0,0x3f80] for i in range(22,len(rows)-1,3))
    assert len(rows)==22+3*4096+1 and dist==2678
    assert sum(x!=y for x,y in zip(new[:22],old[:22]))==4
    print("4096 unique fresh triples",token,"old order differs on",dist)
    plan = list(stores._plan())
    assert {e for p in plan for g in p.ids for e in g}==set(range(64))
    assert sum(2*len(p.cols) for p in plan)==33410
    assert sum(2*len(p.ids)*len(p.cols)*6*896 for p in plan)==296948736
    print(len(plan),"batches, 33410 launches, 296948736 output words, 2138240 guards")
    import witnesses109
    targets = witnesses109.targets()
    assert len(targets)==275
    assert targets["forced-one","gate"]["actual"]==[0xbd31,0xbd30]
    assert targets["forced-next","up"]["actual"]==[47142,47141]
    print("139 gate and 136 up regressions")
    from protocol109 import conforms
    launch = [dict(rows=n,compiled=dict(raw),observed=[16256,-16512][:n],wrong=0) for n in (1,2)]
    assert conforms(raw,launch)
    for entry in launch:
        entry["compiled"]["cubin"]="f"*64
    assert not conforms(raw,launch)
    assert ARMS==("packed","direct","gate","up","both") and BLOCKS==10
    for n in (1,2):
        keys = stages(ARMS,n)
        times = [timing_order(ARMS,n,b) for b in range(BLOCKS)]
        assert all(t==times[i+1][::-1] for i,t in enumerate(times) if not i%2)
        for k in keys:
            assert all(sum(t[j]==k for t in times)==BLOCKS//len(keys) for j in range(len(keys)))
    assert screen([100]*10,[98]*10)["outcome"]=="faster"
    assert screen([100]*10,[98]*9+[96])["outcome"]=="unresolved"
    print("Complete rotations and strict paired criterion passed")

if __name__=="__main__":
    confirm()
