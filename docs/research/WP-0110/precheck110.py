"""CPU checks for the numerical panel, store population, down PTX and clock protocol."""
from pathlib import Path
import sys
import json
import re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protocol110 import HERE, ARMS, BLOCKS, stages, timing_order, screen
import probes110 as probes
import stores110 as stores
from emission110 import verified

def confirm():
    raw = json.loads((HERE.parents[1]/"coordination/WP-0110/compiled.json").read_bytes())
    code = raw["ptx"]
    assert verified(raw) and ".reqntid 32" in code
    assert "fma." not in code and code.count("mul.rn.f32")==28 and code.count("add.rn.f32")==32
    assert re.findall(r"shfl\.sync\.bfly\.b32 [^;]+?, (\d+), 31, 0xffffffff;",code)==["16","8","4","2","1"]
    assert code.count("cvt.rn.bf16.f32")==code.count("st.global.b16")==1
    assert all((q*43691)>>18==q//6 for q in range(12))
    print("sm_120 down, 28 products, 32 additions, descending shuffles, one BF16 store")
    panel = probes.precheck()
    assert panel["passed"] and panel["fresh"]==4096
    assert panel["old_panel"]==5 and 0<panel["old_triples"]<=4096
    print("896-input cancellation panel", panel)
    plan = list(stores._plan())
    assert {e for p in plan for g in p.ids for e in g}==set(range(64))
    assert all(len(set(p.scales))==6*len(p.ids) for p in plan)
    launches = sum(2*len(p.cols) for p in plan)
    words = sum(2*len(p.ids)*len(p.cols)*6*1280 for p in plan)
    assert (len(plan),launches,words)==(395,38534,471444480)
    print(len(plan),"store batches,",launches,"launches,",words,"output words")
    import witnesses110
    targets = witnesses110.targets()
    assert len(targets)==416 and len({k for k,_ in targets})==257
    assert targets["forced-one","gate"]["actual"]==[0xbd31,0xbd30]
    assert targets["forced-next","up"]["actual"]==[47142,47141]
    assert targets["forced-one","down"]["actual"]==[0x380d,0x380c]
    print("139 gate, 136 up and 141 down regressions")
    from protocol110 import conforms
    launch = [dict(rows=n,compiled=dict(raw),observed=[16256,-16512][:n],wrong=0) for n in (1,2)]
    assert conforms(raw,launch)
    for entry in launch:
        entry["compiled"]["cubin"]="f"*64
    assert not conforms(raw,launch)
    assert ARMS==("packed","direct","both","down","all") and BLOCKS==10
    for n in (1,2):
        keys = stages(ARMS,n)
        times = [timing_order(ARMS,n,b) for b in range(BLOCKS)]
        assert all(t==times[i+1][::-1] for i,t in enumerate(times) if not i%2)
        for k in keys:
            assert all(sum(t[j]==k for t in times)==BLOCKS//len(keys) for j in range(len(keys)))
        from collections import Counter
        for mode in ("","-split")[:n]:
            groups = [[k for k in t if (k.endswith("-split")==bool(mode))] for t in times]
            adj = Counter(pair for g in groups for pair in zip(g,g[1:]))
            assert adj=={(k+mode,j+mode):2 for k in ARMS for j in ARMS if k!=j}
    from protocol110 import interaction
    test = dict(zip(ARMS,([v]*10 for v in [220,240,190,195,170]),strict=True))
    assert interaction(test)["blocks_ns"]==[-5]*10
    assert screen([100]*10,[98]*10)["outcome"]=="faster"
    assert screen([100]*10,[98]*9+[96])["outcome"]=="unresolved"
    print("Balanced positions, directed neighbors, interaction and strict paired criterion passed")

if __name__=="__main__":
    confirm()
