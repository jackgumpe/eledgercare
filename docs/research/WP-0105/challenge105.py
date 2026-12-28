"""Disposable route capture and shadow execution. No generation method is modified here."""
from contextlib import contextmanager, ExitStack
from hashlib import sha256
from time import monotonic_ns as now

import numpy as np
import torch
import resident
import slot
import fixtures
from protocol105 import ARMS, STAGES, WIDTH, BLOCKS, REPEATS, check, index_rounds, legal, order


def raw(t):
    return t.contiguous().view(torch.uint8).cpu().numpy().tobytes()


def stamp(t):
    return sha256(raw(t)).hexdigest()


class Observer:
    def __init__(self, model):
        self.layers = [layer.mlp for layer in model.model.layers[1:]]
        check(len(self.layers)==11 and all(len(m.experts)==64 and m.ep_size==1
              and not m.training and m.num_experts_per_tok==6 for m in self.layers), "layer contract")
        self.routes = [[] for _ in self.layers]
        self.inputs, self.outputs, self.weights = [], [], []
        self.prompts = [0]*12

    @contextmanager
    def listen(self, enabled):
        def gate(i):
            def observe(module, args, result):
                ids, weights, aux = result
                if ids.shape == (827,6):
                    self.prompts[i] += 1
                    return
                check(ids.shape==weights.shape==(1,6) and ids.dtype==torch.int64
                      and weights.dtype==torch.float32 and aux is None, "decode gate")
                self.routes[i].append(ids.detach().clone())
                if i == 0:
                    self.weights.append(weights.detach().clone())
            return observe

        def boundary(module, args, y):
            x, = args
            if x.shape == (1,827,1280):
                self.prompts[-1] += 1
                return
            check(x.shape==y.shape==(1,1,1280) and x.dtype==y.dtype==torch.bfloat16, "MLP boundary")
            self.inputs.append(x.detach().clone())
            self.outputs.append(y.detach().clone())

        with ExitStack() as stack:
            if enabled:
                for i, layer in enumerate(self.layers):
                    stack.enter_context(layer.gate.register_forward_hook(gate(i)))
                stack.enter_context(self.layers[0].register_forward_hook(boundary))
            yield

    def finish(self, record):
        n = record["graph_calls"][0]
        check(self.prompts == [1]*12 and all(len(q)==n for q in
              [*self.routes, self.inputs, self.outputs, self.weights]), "capture coverage")
        routes = [torch.cat(group) for group in self.routes]
        ids = [g.tolist() for g in routes]
        check(all(legal([row]) for group in ids for row in group), "captured route")
        x = torch.cat(self.inputs).view(n,1280)
        y = torch.cat(self.outputs).view(n,1280)
        w = torch.cat(self.weights)
        check(all(torch.isfinite(t).all().item() for t in (x,y,w)), "finite boundaries")
        return (list(index_rounds(record)), x, routes[0], w, y), dict(
            ids=ids, x=stamp(x), y=stamp(y), weights=stamp(w), prompts=self.prompts)


def combine(down, weights):
    # Match the checkpoint's width-one reduction shape and cast order separately.
    return torch.cat([d[None].type(weights.dtype).mul_(w[None,:,None]).sum(dim=1).type(down.dtype)
                      for d,w in zip(down,weights,strict=True)])


def guarded(project, bank, x, ids, weights):
    ordered = torch.sort(ids, dim=1).values
    valid = ((ids>=0) & (ids<64)).all() & (ordered[:,1:]!=ordered[:,:-1]).all()
    stages = project(bank, x, ids.clamp(0,63))
    return valid, stages, combine(stages[-1], weights)


class Replay:
    """No shape-dependent host decisions beyond the graph width. No ID readback."""
    def __init__(self, project, bank, stream, seed):
        self.args = tuple(t.clone() for t in seed)
        for _ in range(3):
            guarded(project, bank, *self.args)
        stream.synchronize()
        self.graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(self.graph, stream=stream):
            self.valid, self.stages, self.value = guarded(project, bank, *self.args)
        stream.synchronize()

    def run(self, args, audit=False, accept=True):
        for buf,t in zip(self.args, args, strict=True):
            check(t.shape==buf.shape and t.device==buf.device and t.dtype==buf.dtype, "graph input")
            buf.copy_(t)
        self.graph.replay()
        ok = self.valid.item()
        check(ok is accept, "route acceptance")
        if not ok:
            return None
        if audit:
            return tuple(v.clone() for v in (*self.stages,self.value))
        return self.value.clone()


def single_rows(args):
    for i in range(len(args[0])):
        yield tuple(t[i:i+1] for t in args)


def native(mlp, args):
    return torch.cat([mlp.moe_infer(x,ids,w) for x,ids,w in single_rows(args)])


def paired_counts(mlp, args):
    """Keep two independent sorted singleton loops. Return both count vectors at once."""
    x,ids,w = args
    counts = ids.new_zeros((len(x),64))
    counts.scatter_(1,ids,1)
    lookups = [row.argsort() for row in ids]
    xs = [x[i:i+1][idx//6] for i,idx in enumerate(lookups)]
    counts = counts.cpu().numpy()
    out = []
    for row, idx, tokens in zip(counts,lookups,xs,strict=True):
        pieces = []
        start = 0
        for e,n in enumerate(row):
            if n:
                pieces.append(mlp.experts[e](tokens[start:start+n]))
                start += n
        ordered = torch.cat(pieces)
        restored = torch.empty_like(ordered)
        restored[idx] = ordered
        out.append(restored)
    return combine(torch.stack(out),w)


def baseline(mlp, bank, args, observed):
    x,ids,w = args
    if observed is not None:
        for a,b,c in single_rows(args):
            picked, scales, _ = mlp.gate(a.view(1,1,1280))
            check(raw(picked)==raw(b) and raw(scales)==raw(c), "gate replay")
    ref = resident.reference(bank,x,ids)
    routed = native(mlp,args)
    check(raw(combine(ref[-1],w))==raw(routed), "bank oracle")
    shared = torch.cat([mlp.shared_experts(a.view(1,1,1280)).view(1,-1) for a,_,_ in single_rows(args)])
    final = routed + shared
    if observed is not None:
        check(raw(final)==raw(observed), "real MLP replay")
    return (*ref,routed,final), shared


def bits(stages, n):
    check(len(stages)==len(STAGES), "stage count")
    for i,(v,width) in enumerate(zip(stages,WIDTH,strict=True)):
        expected = (n,6,width//6) if i<5 else (n,width)
        check(v.dtype==torch.bfloat16 and v.shape==expected and v.is_contiguous(), "stage layout")
    packed = torch.cat([v.reshape(n,-1) for v in stages],dim=1)
    return packed.view(torch.int16).cpu().numpy()


def difference(left, right):
    bad = left!=right
    return [int(t.sum()) for t in np.split(bad,np.cumsum(WIDTH)[:-1],axis=1)]


def example(left, right, key):
    row, k = np.argwhere(left!=right)[0].tolist()
    at = k
    for name, size in zip(STAGES,WIDTH,strict=True):
        if at < size:
            return dict(case=key, row=row, stage=name, offset=at,
                        expected=int(left[row,k]) & 65535, actual=int(right[row,k]) & 65535)
        at -= size
    raise RuntimeError("offset")


def suite(windows):
    real = {}
    timing = []
    seed = None
    for case,(indices,x,ids,w,y) in windows.items():
        seen = set()
        for i,n,t,v in indices:
            tag = case+"-"+str(t)
            args = (x[i:i+n],ids[i:i+n],w[i:i+n])
            real[tag] = (args,y[i:i+n])
            if n==2 and seed is None:
                seed = args
            if v in ("single","hit","miss") and v not in seen:
                timing.append(tag)
                seen.add(v)
    x,_,w = seed
    made = {}
    selected = set()
    for name,rows in fixtures.cases().items():
        n = len(rows)
        check(legal(rows), "forced case")
        key = "forced-"+name
        made[key] = ((x[:n],torch.tensor(rows,device=x.device),w[:n]),None)
        if n==2:
            common = len(set(rows[0]) & set(rows[1]))
            if common in (0,2,6) and common not in selected:
                timing.append(key)
                selected.add(common)
    check(selected=={0,2,6} and len(timing)==9, "timing matrix")
    invalid = {}
    for name,rows in fixtures.invalid().items():
        n = len(rows)
        check(not legal(rows) and n in (1,2) and all(len(r)==6 for r in rows), "negative case")
        invalid[name] = (x[:n],torch.tensor(rows,device=x.device),w[:n])
    return {**made,**real}, invalid, timing


def markers(device):
    """A separate tagged arena. Live weights are never overwritten or aliased."""
    e = torch.arange(1,65,device=device,dtype=torch.float32).to(torch.bfloat16)
    bank = {p:torch.zeros((64,896,1280) if p!="down" else (64,1280,896),
                          device=device,dtype=torch.bfloat16) for p in ("gate","up","down")}
    for a in bank.values():
        a[:,:,0] = e[:,None]
    bank["gate"][:,:,1] = 64
    x = torch.zeros(2,1280,device=device,dtype=torch.bfloat16)
    x[:,0] = 1
    x[1,1] = 1
    return bank,x


def marker_oracle(ids):
    # Every output coordinate has at most two nonzero terms. No matrix library here.
    row = torch.arange(len(ids),device=ids.device)[:,None]
    expand = lambda v,n: v.to(torch.bfloat16)[:,:,None].expand(-1,-1,n).contiguous()
    g = expand(ids+1+64*row,896)
    u = expand(ids+1,896)
    h = torch.nn.functional.silu(g)
    p = h*u
    d = p[:,:,:1]*expand(ids+1,1280)
    return g,u,h,p,d


def check_markers(stream, cases):
    bank,x = markers(stream.device)
    out = {}
    forced = [(key,(x[:len(ids)],ids,w)) for key,((_,ids,w),_) in cases.items()
              if key.startswith("forced-")]
    for name,project in zip(ARMS,(resident.project,slot.project),strict=True):
        results = {}
        for width in (1,2):
            group = [(k,a) for k,a in forced if len(a[0])==width]
            runner = Replay(project,bank,stream,group[0][1])
            for key,args in group:
                got = runner.run(args,True)
                want = marker_oracle(args[1])
                expected = (*want,combine(want[-1],args[2]))
                checks = [raw(a)==raw(b) for a,b in zip(got,expected,strict=True)]
                results[key] = checks
            stream.synchronize()
            del runner
        out[name] = results
    return out


def variants(arms,n):
    return ["native"] + (["counts"] if n==2 else []) + [
        name+suffix for name in arms for suffix in (["-split",""] if n==2 else [""])]


class Challenge:
    def __init__(self, model, windows):
        self.layer = model.model.layers[1].mlp
        torch.cuda.synchronize()
        start = now()
        self.bank = {key:torch.stack([getattr(e,key+"_proj").weight for e in self.layer.experts])
                     for key in ("gate","up","down")}
        torch.cuda.synchronize()
        self.pack_ns = now()-start
        self.cases, self.invalid, self.timing = suite(windows)
        self.stream = torch.cuda.Stream()
        self.stream.wait_stream(torch.cuda.current_stream())
        self.replays = {}
        self.survivors = []
        self.expected = {}

    def calc(self, name, args, auditing):
        if name=="native":
            return native(self.layer,args)
        if name=="counts":
            return paired_counts(self.layer,args)
        if name.endswith("-split"):
            one = self.replays[name[:-6]][1]
            both = [one.run(row,auditing) for row in single_rows(args)]
            if auditing:
                return tuple(torch.cat(pair) for pair in zip(*both,strict=True))
            return torch.cat(both)
        return self.replays[name][len(args[0])].run(args,auditing)

    def audit(self):
        setup = {}
        first = {}
        results = {}
        with torch.cuda.stream(self.stream):
            tagged = check_markers(self.stream,self.cases)
            for name,tests in tagged.items():
                for key,ok in tests.items():
                    if not all(ok):
                        first.setdefault(name,dict(case=key,stage="marker "+STAGES[ok.index(False)]))
            for name,project in zip(ARMS,(resident.project,slot.project),strict=True):
                start = now()
                tables = {}
                for n in (1,2):
                    seed = next(args for args,_ in self.cases.values() if len(args[0])==n)
                    tables[n] = Replay(project,self.bank,self.stream,seed)
                self.replays[name] = tables
                setup[name] = now()-start
            rejected = []
            for key,args in self.invalid.items():
                for name in ARMS:
                    check(self.replays[name][len(args[0])].run(args,accept=False) is None,"negative test")
                    rejected.append([name,key])
            for key,(args,y) in self.cases.items():
                n = len(args[0])
                ref, shared = baseline(self.layer,self.bank,args,y)
                a = bits(ref,n)
                check(not np.any((a & 0x7f80)==0x7f80), "nonfinite reference")
                record = dict(rows=n, reference=sha256(a.tobytes()).hexdigest(),
                              routed=stamp(ref[-2]), variants={})
                for name in variants(ARMS,n)[1:]:
                    out = self.calc(name,args,True)
                    if name=="counts":
                        # The paired host control only claims the reduced routed output.
                        bad = int(np.count_nonzero(ref[-2].view(torch.int16).cpu().numpy()!=
                                                  out.view(torch.int16).cpu().numpy()))
                        record["counts"] = [stamp(out),bad]
                        if bad:
                            first.setdefault(name,dict(case=key,stage="routed",bad=bad))
                        continue
                    b = bits((*out,out[-1]+shared),n)
                    counts = difference(a,b)
                    if any(counts) and name not in first:
                        first[name] = example(a,b,key)
                    record["variants"][name] = [sha256(b.tobytes()).hexdigest(),counts]
                results[key] = record
                if key in self.timing:
                    self.expected[key] = raw(ref[-2])
            self.stream.synchronize()
        self.survivors = [name for name in ARMS if name not in first and name+"-split" not in first]
        self.counts_ok = "counts" not in first
        return dict(cases=results, markers=tagged, rejected=rejected, first=first, eligible=self.survivors,
                    counts_ok=self.counts_ok, pack_ns=self.pack_ns, setup_ns=setup,
                    bank_bytes=sum(t.numel()*t.element_size() for t in self.bank.values()),
                    timing=self.timing)

    def measure(self):
        times = {}
        with torch.cuda.stream(self.stream):
            for tag in self.timing:
                args,_ = self.cases[tag]
                keys = variants(self.survivors,len(args[0]))
                if "counts" in keys and not self.counts_ok:
                    keys.remove("counts")
                runs = []
                # Identical streams and arguments. Recheck every timed output outside its block.
                for block in range(-1,BLOCKS):
                    one = []
                    for name in order(keys,max(0,block)):
                        self.stream.synchronize()
                        start = now()
                        samples = [self.calc(name,args,False) for _ in range(REPEATS)]
                        self.stream.synchronize()
                        elapsed = now()-start
                        check(all(raw(y)==self.expected[tag] for y in samples), "timed divergence")
                        del samples
                        one.append([name,elapsed])
                    if block>=0:
                        runs.append(one)
                times[tag] = runs
        return dict(blocks=times,repeats=REPEATS)
