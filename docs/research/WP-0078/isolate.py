"""Private decode paths for the single sort contrast. No modification of model modules."""
from contextlib import contextmanager
import inspect
from time import monotonic_ns as now
from types import CodeType, FunctionType, SimpleNamespace

from audit import GIB, ROOT, publish, require, sha
import bench
import reuse
from series import LOCAL, VISITS, verify_local, widths

SOURCE = ROOT/"research/astra/sources/hf-dash_attention.py.txt"
DIGEST = "960b460acd816df8e561e73dccd5683acb95445eddc723c4f0d6ed1f462b2f77"
LINE = "    Xsrt, _ = torch.sort(X, descending=True, dim=dim)"


def threshold_code(skip):
    data = SOURCE.read_bytes()
    require(sha(data)==DIGEST, "weighting source drift")
    source = data.decode()
    require(source.count(LINE)==1, "sort site")
    if skip:
        source = source.replace(LINE, "    Xsrt = X")
    # Extract a code object only. The module is never executed.
    module = compile(source, str(SOURCE), "exec", dont_inherit=True)
    code, = [c for c in module.co_consts if isinstance(c, CodeType)
             and c.co_name=="_entmax_threshold_and_support"]
    require(("sort" in code.co_names) == (not skip), "sort path")
    return code


def variant(ds, skip):
    torch = bench.torch
    selector = inspect.unwrap(ds._infer_route_select)
    ent = ds._entmax15
    native = ent.__globals__
    cls = native["_Entmax15"]
    require(selector.__globals__["_entmax15"] is ent and native["torch"] is torch
            and cls.forward.__globals__ is native, "native binding")
    original = native["_entmax_threshold_and_support"]
    control = threshold_code(False)
    require((control.co_code,control.co_names,control.co_consts) ==
            (original.__code__.co_code,original.__code__.co_names,original.__code__.co_consts),
            "different native threshold")
    scope = dict(native)
    threshold = FunctionType(threshold_code(skip), scope, original.__name__, original.__defaults__)
    scope["_entmax_threshold_and_support"] = threshold
    fwd = FunctionType(cls.forward.__code__, scope)
    scope["_Entmax15"] = type("PrivateEntmax15", (torch.autograd.Function,),
                              dict(forward=staticmethod(fwd), backward=staticmethod(cls.backward)))
    # Distinct code objects keep diagnostic return probes off the stock prefill path.
    weight = FunctionType(ent.__code__.replace(co_name="private_weight"), scope,
                          ent.__name__, ent.__defaults__)
    select = FunctionType(selector.__code__.replace(co_name="private_select"),
                          dict(selector.__globals__, _entmax15=weight))
    return SimpleNamespace(select=torch.no_grad()(select), weight=weight,
                           threshold=threshold, skip=skip)


@contextmanager
def install(ds, watch, path, original, start, length):
    # WP-0074 creates and restores a private globals table for the cached decode.
    with reuse.install(ds,watch,path is not None,original,start,length) as request:
        if path is not None:
            private = ds._dash_decode_forward.__globals__
            require(private is not vars(ds) and private["_infer_route_select"] is original[2],
                    "private selection")
            private["_infer_route_select"] = path.select
        yield request
        require(ds._infer_route_select is original[2] and
                (path is None or private["_infer_route_select"] is path.select), "routing changed")


def fixtures(ds, paths, device):
    """Compare both branches to native, including masks and actual finite padding."""
    torch = bench.torch
    params = dict(topm=16, K=12, idx_scale=128/(128**.5), sigma=1., floor=1e-4)
    counts = dict(routes=0, rows=0, zero_orders=0, zero_sort_changes=0)
    def row(v):
        return torch.tensor(v,dtype=torch.float32,device=device).reshape(1,1,-1)
    def check_values(x):
        require(bool((x[...,1:] <= x[...,:-1]).all()), "ordered fixture")
        z = (x-x.max(dim=-1,keepdim=True).values)/2
        a,b = (paths[k].threshold(z, -1) for k in "AB")
        bench.same(a[0], b[0], "fixture threshold")
        bench.same(a[1], b[1], "fixture support")
        prior = ds._entmax15(x,dim=-1)
        for path in paths.values():
            bench.same(prior,path.weight(x,dim=-1),"fixture full prior")
        counts["rows"] += 1
    for zeros in ([0.,-0.],[-0.,0.]):
        v = row(zeros)
        z = (v-v.max(dim=-1,keepdim=True).values)/2
        sorted_z = torch.sort(z,descending=True,dim=-1).values
        counts["zero_sort_changes"] += int(not torch.equal(z.view(torch.uint8),sorted_z.view(torch.uint8)))
        counts["zero_orders"] += 1
        check_values(v)
    for near in (-1.9999999,-2.,-2.0000002):
        check_values(row([0.,near]))
    for n in (1,2,9,12,13,15,16,17,26,33):
        check_values(row([1.]+[0.]*(n-1)) if n<=16 else row([1.]+[0.]*15))
        j = torch.arange(n,device=device).reshape(1,1,n)
        for v in ([0.]*n, [-1e9]*n, [-884.]+[1.]*(n-1),
                  [float("nan"),float("inf"),-float("inf")][:n]+[0.]*max(0,n-3),
                  [1.,-1.,-1.000001][:n]+[-1e4]*max(0,n-3)):
            scores = row(v)
            for mask in (None, j<0, j==0, j%2==1):
                native = ds._infer_route_select(scores,mask,params)
                for path in paths.values():
                    for ref,actual in zip(native,path.select(scores,mask,params),strict=True):
                        bench.same(ref,actual,"fixture index, bias or validity")
                counts["routes"] += 1
    return counts


def flatten(case, rows, device):
    """Only for verification. The timed function always receives a single original row."""
    torch = bench.torch
    require(len(rows)==VISITS[case] and all(
            x.shape==(1,1,m) and x.dtype==torch.float32 and x.device==device and x.is_contiguous()
            for x,m in zip(rows,widths(case),strict=True)), "row geometry")
    return torch.cat(rows,dim=-1)


def replay(case, rows, expected, paths, folder, capture):
    """Replay exactly one page. Widths and raw row bytes together identify the ordered input."""
    torch = bench.torch
    folder = folder/case
    folder.mkdir()
    start = now()
    publish(folder/"replay-start.json", dict(mono=start))
    device = torch.device("cuda:0")
    inputs = flatten(case,rows,device)
    ref = flatten(case,expected,device)
    require(torch.isfinite(inputs).all().item() and torch.isfinite(ref).all().item()
            and torch.cat([x[...,1:]<=x[...,:-1] for x in rows],dim=-1).all().item(),
            "finite ordered replay")
    seal = lambda x: sha(x.contiguous().view(torch.uint8).cpu().numpy().tobytes())
    header = dict(case=case,inputs=seal(inputs),priors=seal(ref),rows=len(rows),
                  widths=[x.size(-1) for x in rows],start=start)
    require(capture=={k:header[k] for k in ("inputs","priors")}, "replay capture")
    elapsed = []
    for j,arm in enumerate("AB"+"".join(LOCAL)):
        fn = paths[arm].weight
        publish(folder/f"attempt-{j}.json",dict(arm=arm,sequence=j,mono=now()))
        torch.cuda.synchronize()
        t = now()
        out = [fn(x, dim=-1) for x in rows]
        torch.cuda.synchronize()
        end = now()
        # No tensor snapshots or host comparisons in the measured window.
        result = flatten(case,out,device)
        receipt = dict(case=case,sequence=j,arm=arm,skip=paths[arm].skip,begin=t,end=end,ns=end-t,
                       priors=seal(result),peak=torch.cuda.max_memory_reserved())
        publish(folder/f"sequence-{j}.json",receipt)
        bench.same(result,ref,"replayed priors")
        require(receipt["peak"]<=12*GIB and now()-start<360*10**9,"replay guard")
        elapsed.append(receipt)
        del out, result
    header["end"] = now()
    header["result"] = verify_local(case,header,elapsed)
    publish(folder/"replay.json",header)
    return header["result"]["advance"]
