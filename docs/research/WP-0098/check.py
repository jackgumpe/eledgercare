"""Offline checks, synthetic line events, stoppage and real pinned CPU history writes."""
from pathlib import Path
from types import SimpleNamespace
from time import monotonic_ns as now
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import experiment as ex
from audit import read, require
import bridge, host, page_lease, report


def anchors():
    source=host.history.SOURCE.read_text().splitlines()
    for n, token in {1161:"S = ids.shape",1169:"logits = _uocr_no_repeat_ngram",
                     1177:"if t_first",1189:"if pos + 1 >= max_length"}.items():
        require(source[n-1].strip().startswith(token), "source location")
    # Exercise the real line observer without generating scores or calling a model.
    lines=[""]*1195
    for line, body in {
        539:"def prepare():",540:"    a = 1",580:"    return a",
        1159:"def run(sequence, max_new_tokens, max_length):",
        1160:"    gen = []",1161:"    S = 827",
        1166:"    for step in range(max_new_tokens):",
        1169:"        _uocr_no_repeat_ngram(Sink(), gen, 35, 1024, set())",
        1176:"        nxt = sequence[step]",1177:"        t = step",
        1179:"        if nxt == 1:",1180:"            break",
        1182:"        gen.append(nxt)",1188:"        pos = S + len(gen) - 1",
        1189:"        if pos + 1 >= max_length:",1190:"            break",
        1191:"        t += 1"}.items():
        lines[line-1]=body
    values=[]
    class Sink:
        def __setitem__(self, ids, value):
            require(value == -float("inf"), "issuer write")
            values.append(sorted(ids))
    original=host.history.reference()
    env=dict(Sink=Sink,_uocr_no_repeat_ngram=original)
    exec(compile("\n".join(lines),"<offline-observer-check>","exec"),env)
    codes=dict(gen=env["run"].__code__,prepare=env["prepare"].__code__)
    model=SimpleNamespace(_uocr_generate=env["run"])
    targets={original.__code__:object()}
    watch=SimpleNamespace(targets=dict(targets))
    for slot,kind in enumerate("RIHCN",1):
        for cap,context in [(38,131072),(36,131072),(38,863)]:
            t=bridge.Timeline(codes,kind)
            values.clear()
            phase=[now(),now()]
            with bridge.placed(model,watch,t,kind,slot),t:
                env["prepare"]()
                env["run"]([8]*37+[1],cap,context)
            phase.append(now())
            require(env["_uocr_no_repeat_ngram"] is original and watch.targets==targets,"restore")
            require(len(t.choices)==len(t.releases)==(38 if min(cap,context-827)>=38 else 36),
                    "stop or cap")
            require(values==[[8]]*(len(t.choices)-35),"nonempty writes")
            if len(t.choices)==38:
                h=bridge.record(t,slot)
                bridge.verify(h,slot,kind,[8]*37,t.choices,phase)
                if kind!="N":
                    c=report.counts(h)
                    require(c["eligible"]["nonempty"]==3,"positive decisions")
                    h["releases"][4][2]=9
                    try:
                        bridge.verify(h,slot,kind,[8]*37,t.choices,phase)
                    except RuntimeError:
                        pass
                    else:
                        raise ValueError("stale release")
    t=bridge.Timeline(codes,"H")
    try:
        with bridge.placed(model,watch,t,"H",70),t:
            env["run"]([],4,1000)
    except IndexError:
        pass
    else:
        raise ValueError("fault injection")
    require(env["_uocr_no_repeat_ngram"] is original and watch.targets==targets
            and t.scan.proc.returncode is not None,"fault cleanup")


def exact_scores():
    import torch
    from copy import deepcopy
    require(not torch.cuda.is_initialized(),"device")
    native=host.history.reference()
    code=host.history.SOURCE.read_text().splitlines()
    env={}
    exec(compile("\n".join(code[582:605]),"<page guard>","exec"),env)
    page=env["_uocr_page_count_guard"]
    for following in (2,3,7):
        for cap in (16,20000):
            # A 34-ID tail recurs, so the original continuation must be suppressed.
            ids=[8]*34+[following]+[8]*34
            before=torch.arange(12,dtype=torch.float32)
            a=native(before.clone(),ids,35,1024,set())
            b=bridge.apply(before.clone(),host.history.banned(ids))
            require(torch.equal(a,b) and torch.isneginf(a[following]).item(),"write")
            state=dict(marker_cum=0, scanned=0, page_len=0)
            left,right=deepcopy(state),deepcopy(state)
            require(torch.equal(page(a,ids,3,2,1,cap,left),page(b,ids,3,2,1,cap,right))
                    and left==right,"page collision")
    require(not torch.cuda.is_initialized(),"CPU only")


def main():
    ex.sources()
    ref=ex.reference()
    inputs=read(ex.PLAN/"rasters.json")
    require(inputs==ex.expected_inputs(),"rasters")
    for i,(case,mode) in enumerate(ex.SCHEDULE):
        p=ex.STOCK/f'output-{0 if i==0 else ex.CASES.index(case)+1}.json'
        ex.verify_output(read(p),i,inputs,ref)
        if i:
            require(ex.lifecycle(i)==(i,0,True) and mode=="P","capture and retire")
    require(ex.ARMS=="WRIHCNNCHIR" and sum(ex.N[c]+1 for c,_ in ex.SCHEDULE[1:])==15450,
            "finite schedule")
    page_lease.check_disk(10*ex.GIB+128*2**20,0,True)
    for f in (lambda:page_lease.check_disk(10*ex.GIB,0,True),
              lambda:page_lease.check_disk(10*ex.GIB,64*2**20+1,False),
              lambda:page_lease.deadline(0,421*10**9,0,0)):
        try:
            f()
        except RuntimeError:
            pass
        else:
            raise ValueError("guard did not fail")
    anchors()
    if "--torch-cpu" in sys.argv:
        exact_scores()
    print("PASS CPU observer, all five arms with stops, caps, restoration and failure, frozen schedule, disk and time guards")
    if "--torch-cpu" in sys.argv:
        print("PASS CPU tensors before and after the page guard including a forced banned marker")


if __name__=="__main__":
    main()
