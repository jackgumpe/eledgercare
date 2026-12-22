"""Isolate just the 156 boundary updates, after all matched page requests."""
from math import sqrt
from time import monotonic_ns as now
from types import SimpleNamespace

from audit import GIB, publish, require
from series import DEPTH, REFRESH, REPLAY, work
from incremental import create
import bench


def prepare_rows(samples,routers,device):
    require([(i,p) for i,p,_,_ in samples]==[(i,p) for p in REFRESH for i in range(DEPTH)],
            "refresh sample order")
    rows = []
    for i,p,keys,reference in samples:
        require(keys.shape==(1,p+1,128) and reference.shape==(1,p//32,128)
                and keys.dtype==reference.dtype==bench.torch.float32, "refresh shape")
        rows.append((i,SimpleNamespace(ik=keys.to(device),width=p//32+1,router=routers[i]),
                     reference.to(device)))
    return rows


def exercise(ds,rows,mode,warm,synchronize):
    scale = 1./sqrt(128)
    synchronize()
    start = now()
    engines = [create(ds,mode) for _ in range(DEPTH)]
    for i,row,reference in rows:
        engine = engines[i]
        engine.table = engine.build(row,scale)
        if warm:
            bench.same(engine.table[0][:,:-1],reference,"warm completed means")
            require(engine.table[1].all().item(),"warm presence")
    synchronize()
    stop = now()
    for engine,(_,_,ref) in zip(engines,rows[-DEPTH:],strict=True):
        require(engine.builds==len(REFRESH) and engine.work()==work(mode),"refresh work")
        bench.same(engine.table[0][:,:-1],ref,"last completed means")
        require(engine.table[1].all().item(),"last presence")
    return dict(mode=mode,begin=start,end=stop,checked=now(),calls=len(rows),
                per_layer=engines[0].work(),layers=len(engines),all_columns_checked=warm)


def replay(ds,model,samples,folder):
    torch = bench.torch
    begin = now()
    publish(folder/"updates-start.json",dict(mono=begin,samples=len(samples)))
    routers = [layer.self_attn.dash_router for layer in model.model.layers]
    rows = prepare_rows(samples,routers,"cuda:0")
    samples.clear()
    for j,order in enumerate(REPLAY):
        results = []
        for arm in order:
            mode = {"A":"full","B":"append"}[arm]
            publish(folder/f"attempt-{j}-{arm}.json",dict(mono=now(),pair=j,arm=arm))
            result = exercise(ds,rows,mode,j==0,torch.cuda.synchronize)
            result["peak"] = torch.cuda.max_memory_reserved()
            require(result["peak"]<=12*GIB,"replay peak")
            publish(folder/f"pass-{j}-{arm}.json",result)
            results.append(result)
        publish(folder/f"updates-{j}.json",dict(pair=j,order=order,results=results))
    require(now()-begin<=600*10**9,"update deadline")
