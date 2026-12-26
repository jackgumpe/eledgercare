"""Offline checks. No live model or GPU is needed."""
from pathlib import Path
from types import SimpleNamespace as Obj
from copy import deepcopy
import sys
import os
from time import monotonic_ns as now

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import page_worker, page_lease
import experiment as s
import attention, sweeps, replay
from audit import require,read
sys.path.insert(0,str(HERE))
import report


def reject(fn,*args):
    try:
        fn(*args)
    except RuntimeError:
        return
    raise AssertionError("bad record accepted")


def bindings():
    require(Path(report.__file__).parent==HERE and Path(page_worker.__file__).parent==HERE and
            Path(attention.__file__)==s.PRIOR/"attention.py" and
            Path(replay.__file__)==s.ENGINE/"replay.py" and
            page_worker.RECORD.parts[-3]=="WP-0094" and page_lease.COORD==s.PLAN and
            page_worker.COORD.name=="WP-0066" and page_worker.Collection is sweeps.Collection,
            "source binding")
    inputs=s.expected_inputs()
    ref=s.reference()
    require(read(s.PLAN/"rasters.json")==inputs and len(s.main_weights())==36,"source pins")
    require(s.GROUPS=={"S":[0,1]} and s.SCHEDULE==[["warm","W"],["w09","D"]] and
            s.lifecycle(1)==(1,0,True) and s.main_life(1)==(None,0,False),"collection schedule")
    s.verify_output(read(s.PRIOR/"evidence/output-0.json"),0,inputs,ref)
    s.verify_output(ref,1,inputs,ref)
    ids=ref["token_ids"]
    reject(s.verify_output,dict(ref,token_ids=ids[:-1]),1,inputs,ref)
    trace=read(s.PRIOR/"evidence/trace-35.json")
    end=trace["choices"][-1][0]
    trace["slot"]=1
    trace["projection"].update(bank=1,remaining=0,disposal=[end+10,end+20])
    s.check_trace(trace,1,ids)
    for key in ("attention","projection"):
        altered=deepcopy(trace)
        altered[key]["digests"][0]="a"*64
        reject(s.check_trace,altered,1,ids)
    for k,v in (("checked",1),("coordinates",[]),("arm","B"),("calls",s.SIZE-1)):
        reject(s.check_trace,dict(trace,attention=dict(trace["attention"],**{k:v})),1,ids)
    reject(s.check_trace,dict(trace,skip=False),1,ids)
    reject(s.check_trace,dict(trace,layers=[]),1,ids)
    page_lease.check_disk(10*s.GIB+128*2**20,64*2**20,True)
    reject(page_lease.check_disk,10*s.GIB,0,True)
    reject(page_lease.check_disk,12*s.GIB,64*2**20+1,False)
    for x,start in ((601,None),(181,0),(1801,1800)):
        reject(page_lease.deadline,0,x*10**9,None if start is None else start*10**9,0)
    print("Source, collection oracle, page and cache digests, disk and time checks passed")


def clocks():
    # Expected order is literal and independent of the generator.
    order="ABAA BAAA BAAA AAAB AAAB AABA AABA ABAA".replace(" ","")
    require("".join(s.SWEEPS)==order,"sweep labels")
    ms=10**6
    def example(change,drain,repeat):
        rows=[]
        for j,arm in enumerate(order):
            issued=100-(change if arm=="B" else 0)
            rows.append(dict(arm=arm,clock=[j*1000+10,j*1000+10+issued,
                j*1000+10+issued+(drain if arm=="B" else 1)],
                visits=2520,project_calls=2520 if arm=="B" else 0,
                delta=[210 if arm=="B" else 0]*12))
        for j in (3,6,10,13,17,20,24,31):
            rows[j]["clock"][2]+=repeat
        for row in rows:
            row["clock"]=[x*ms for x in row["clock"]]
        return rows
    def read_clocks(rows):
        return report.clock_rows(rows,s.SWEEPS,0,33000*ms)
    def decide(*args):
        return report.summarize(read_clocks(example(*args)),6*ms,ms)
    fast=decide(6,1,0)
    require(fast["faster"] and fast["recovered"] and fast["paid_ns"]==41*ms,"positive")
    loss=decide(6,8,0)
    require(loss["tests"]["issue_ns"]["sign"]==1 and loss["tests"]["total_ns"]["sign"]==-1
            and loss["net_ns"]==-8*ms and not loss["faster"],"issue vs completion")
    require(decide(0,1,0)["tests"]["total_ns"]["sign"]==0,"tie")
    floor=decide(6,1,6)["tests"]["total_ns"]
    require(floor["floor"]==6*ms and floor["sign"]==0 and floor["veto"],"repeat gate")
    rows=example(6,8,0)
    reject(read_clocks,rows[:-1])
    for key,v in (("clock",[1,3,2]),("clock",[1,2,3]),("visits",0),("arm","A"),
                  ("delta",[0]*12),("project_calls",1),("compared",2520)):
        bad=deepcopy(rows)
        bad[1][key]=v
        reject(read_clocks,bad)
    require(not report.summarize(fast["runs"],47*ms,ms)["recovered"],"strict setup recovery")
    print("32 sweeps, issuance reversal at drain, tie, cost and control checks passed")


def guards():
    # No torch import. Exercise the original nested project code and its counter.
    class Layer:
        def q_proj(self,x):return x
        def k_proj(self,x):return x+1
        def v_proj(self,x):return x+2
    class Fake:
        calls=0
        def run(self,layer,x):
            self.calls+=1
            return x,x+1,x+2
    state=sweeps.Collection.__new__(sweeps.Collection)
    state.t=Obj(cuda=Obj(current_stream=lambda:1,synchronize=lambda:None))
    state.study=Obj(stream=1)
    state.layers=tuple(Layer() for _ in range(12))
    state.graphs=[Fake() for _ in range(12)]
    rows=tuple((state.layers[i%12],i) for i in range(2520))
    for arm in "ABBA":
        r,saved=state.run(rows,arm,True)
        require(saved==[(i,i+1,i+2) for i in range(2520)],"projection order")
        require(r["delta"]==[210*(arm=="B")]*12,"per-layer deltas")
    reject(state.run,rows[::-1],"B",False)
    state.study.stream=0
    reject(sweeps.resident(state)[0],state.layers[0],0)
    state.study.stream=1
    project,counter=sweeps.resident(state)
    for layer,x in rows:
        project(layer,x)
    reject(project,state.layers[0],0)
    require(counter.cell_contents==2520,"order guard")
    print("Resident closure, inline path, stream, wrong layer and excess visit checks passed")


def tensor_test():
    """Real CPU BF16 copies, stand-in stream and graph, original dispatch and reader."""
    require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
    import torch
    class Layer:
        def q_proj(self,x):return x.clone()
        def k_proj(self,x):return -x
        def v_proj(self,x):return x+1
    class Replay:
        def replay(self):
            for out,v in zip(self.out,(self.buf,-self.buf,self.buf+1),strict=True):
                out.copy_(v)
        def reset(self):self.closed=True
        def pool(self):return self.i
    class Labels:
        def pool(self,key):return key
        def side(self,x):return 1
        def sample(self,t):
            return dict(ns=now(),allocated=12,active=12,reserved=12,peak_allocated=12,
                        peak_active=12,peak_reserved=12,retries=0,
                        cells=[[1,i+13,1,0,0,0,1] for i in range(12)])
    state=sweeps.Collection.__new__(sweeps.Collection)
    state.layers=tuple(Layer() for _ in range(12))
    state.t=Obj(cuda=Obj(current_stream=lambda:0,synchronize=lambda:None),
                is_grad_enabled=torch.is_grad_enabled,is_autocast_enabled=torch.is_autocast_enabled,
                cat=torch.cat,uint8=torch.uint8,bfloat16=torch.bfloat16,equal=torch.equal)
    state.study=Obj(stream=0,reusable=1,labels=Labels(),empty=lambda:True)
    state.modules=None
    state.identity=lambda:None
    state.held={}
    state.graphs=[]
    state.bank=None
    def capture(slot,i,layer,x):
        start=now()
        g=attention.Graph.__new__(attention.Graph)
        state.graphs.append(g)
        state.bank=slot
        g.layer,g.stride,g.calls=layer,x.stride(),0
        g.buf=x.clone()
        g.out=tuple(x.clone() for _ in range(3))
        g.graph=Replay()
        g.graph.i=i+13
        g.graph.out,g.graph.buf=g.out,g.buf
        return [start,now()]
    state.capture=capture
    def sample(i):
        x=torch.full((1,1,1280),i//12,dtype=torch.bfloat16)
        return (x,*attention.native(state.layers[i%12],x))
    state.sample=[sample(i) for i in range(s.SIZE)]
    x=state.sample[0][0]
    reject(sweeps.unique_storage,[(x,x)])
    reject(attention.equal_bytes,torch,(x,x,x),(-x,x,x))
    triples=[r[1:] for r in state.sample]
    triples[0],triples[12]=triples[12],triples[0]
    reject(sweeps.verify,torch,triples,state.sample)
    outputs={}
    old=sweeps.publish
    start=now()
    try:
        sweeps.publish=lambda p,r: outputs.setdefault(p.name,r)
        with torch.no_grad():
            state.local(HERE)
    finally:
        sweeps.publish=old
    require(not torch.cuda.is_initialized() and state.empty(),"GPU initialization or graph leak")
    snap=outputs["sweeps.json"]
    parity=outputs["parity.json"]
    page=dict(slot=1,arm="A",alive=0,main_alive=0,visits=2520,checked=2520,retries=0,
              compared=2520,rechecked=2508,side=1,pools=list(range(1,13)),finish=start,valid_ns=now())
    runs,setup,disposal=report.check_local(snap,parity,page,start)
    report.summarize(runs,setup,disposal)
    for key,v in (("final",[]),("remaining",1),("counts",[2099]*12),("pools",page["pools"]),
                  ("captures",[]),("runs",snap["runs"][1:])):
        reject(report.check_local,dict(snap,**{key:v}),parity,page,start)
    for key,v in (("boundary",12),("rechecked",2519),("distinct",0)):
        reject(report.check_local,snap,dict(parity,**{key:v}),page,start)
    def broken(slot,i,layer,x):
        capture(slot,i,layer,x)
        raise RuntimeError("partial capture")
    state.capture=broken
    state.sample=[sample(i) for i in range(s.SIZE)]
    try:
        sweeps.publish=lambda p,r: outputs.setdefault(p.name,r)
        with torch.no_grad():
            reject(state.local,HERE)
    finally:
        sweeps.publish=old
    require(outputs["partial.json"]["counts"]==[0] and state.empty(),"failed acquisition cleanup")
    print("CPU BF16 parity, alias, overwrite, 32 sweeps, retirement and partial failure passed")


if __name__=="__main__":
    bindings()
    clocks()
    guards()
    if "--torch-cpu" in sys.argv:
        tensor_test()
    if "--render" in sys.argv:
        require(os.environ.get("CUDA_VISIBLE_DEVICES")=="","CPU only")
        for case in s.FILES:
            images,rasters=s.render(case)
            require(rasters==s.expected_inputs()[case],"raster drift")
            for im in images:
                im.close()
        print("Warm and selected pages matched")
