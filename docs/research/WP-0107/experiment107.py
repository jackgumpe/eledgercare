"""Frozen layer-1 comparison. All live calls are after window generation, on one stream."""
import gc
from hashlib import sha256
import json
from time import monotonic_ns as now

import torch
from torch.nn import functional as F
from protocol107 import (ARMS, MATRIX, HISTORY, BANK, BLOCKS, CROSS, stages, sequences,
                         timing_order, check)
import challenge105 as c
import resident
import slot
import transport107 as tr
import fit107

PROJECT = dict(gather=resident.project, packed=tr.packed, direct=tr.direct)


def unpack(layer):
    original = {name:tuple(getattr(e,name+"_proj").weight for e in layer.experts)
                for name in MATRIX}
    for name, weights in original.items():
        shape = (1280,896) if name=="down" else (896,1280)
        check(len(weights)==64 and all(t.shape==shape and t.is_contiguous()
              and t.dtype==torch.bfloat16 and t.is_cuda and not t.is_neg() for t in weights),
              "original weights")
    return original


def pack(original):
    return {key:torch.stack(t) for key,t in original.items()}


def cross_down(bank, ids, p0, p1, d00, d11):
    """Compare both paths on both products. Readback for the host oracle only."""
    d10 = slot._linear(bank["down"], p0, ids, True)
    flat = p1.view(-1,896)
    d01 = torch.cat([F.linear(flat[s:s+1], bank["down"][e])
                     for s,e in enumerate(ids.flatten().tolist())]).view_as(d00)
    comparisons = ((p0,p1),(d00,d11),(d00,d10),(d00,d01),(d01,d11),(d10,d11))
    return d10,torch.stack([(a.view(torch.int16)!=b.view(torch.int16)).sum()
                        for a,b in comparisons]).tolist()


def inspect_copy(name, bank, sources, cases):
    """Complement the expected bits first. Any omitted store must be detected."""
    copy = tr.copy_direct if name=="direct" else tr.copy_packed
    records = {}
    for tag, (args, _) in cases.items():
        if not tag.startswith("forced-"):
            continue
        ids = args[1]
        values = []
        for key in MATRIX:
            expected = bank[key].index_select(0, ids.flatten())
            ref = expected.view(torch.int16)
            out = (~ref).view(torch.bfloat16)
            copy(sources[key],ids,out)
            values.append(int((out.view(torch.int16)!=ref).sum().item()))
        records[tag] = values
    return records


def tagged(stream, cases):
    bank, x = c.markers(stream.device)
    original = {key:t.unbind() for key,t in bank.items()}
    entries = {}
    for name in ARMS:
        records = {}
        for n in (1,2):
            group = [(k,(x[:n],ids,w)) for k,((_,ids,w),_) in cases.items()
                     if k.startswith("forced-") and len(ids)==n]
            graph = c.Replay(PROJECT[name],original if name=="direct" else bank,stream,group[0][1])
            for key,args in group:
                actual = graph.run(args,True)
                want = c.marker_oracle(args[1])
                expected = (*want,c.combine(want[-1],args[2]))
                records[key] = [c.raw(a)==c.raw(b) for a,b in zip(actual,expected,strict=True)]
            stream.synchronize()
            del graph
        entries[name] = records
    return entries


def snapshot():
    torch.cuda.synchronize()
    return dict(allocated=torch.cuda.memory_allocated(), reserved=torch.cuda.memory_reserved(),
                peak_allocated=torch.cuda.max_memory_allocated(),
                peak_reserved=torch.cuda.max_memory_reserved())


class Comparison:
    def __init__(self, model, windows, trees):
        self.trees = trees
        self.layer = model.model.layers[1].mlp
        self.original = unpack(self.layer)
        self.cases, self.invalid, _ = c.suite(windows)
        self.stream = torch.cuda.Stream()
        self.stream.wait_stream(torch.cuda.current_stream())
        self.seeds = {n:next(args for args,_ in self.cases.values() if len(args[0])==n)
                      for n in (1,2)}
        self.graphs = {}
        self.expected = {}
        self.failed = {}
        self.survivors = []

    def source(self, name):
        return self.original if name=="direct" else self.bank

    def make(self, name, src):
        return {n:c.Replay(PROJECT[name],src,self.stream,seed) for n,seed in self.seeds.items()}

    def isolate(self, name):
        """No reference stack for direct. Measure complete dual-width graph lifetimes."""
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        start = snapshot()
        t = now()
        src = self.original if name=="direct" else pack(self.original)
        self.stream.synchronize()
        made = now()
        storage = snapshot()
        graphs = self.make(name,src)
        self.stream.synchronize()
        captured = now()
        payload = {n:c.stamp(graphs[n].run(seed)) for n,seed in self.seeds.items()}
        live = snapshot()
        before = now()
        del graphs, src
        self.stream.synchronize()
        drop = now()
        gc.collect()
        torch.cuda.empty_cache()
        end = snapshot()
        return dict(start=start, after_source=storage, live=live, end=end,
                    source_ns=made-t, capture_ns=captured-made, drop_ns=drop-before,
                    payload=payload, bank_bytes=0 if name=="direct" else BANK)

    def resources(self):
        before = snapshot()
        with torch.cuda.stream(self.stream):
            # Initialize the library and both JIT paths before the allocator comparison.
            warm = [self.isolate(name) for name in ("direct","gather","packed")]
            rows = {name:self.isolate(name) for name in ("direct","gather","packed")}
            for name,first in zip(("direct","gather","packed"),warm,strict=True):
                expected = {n:c.stamp(c.native(self.layer,seed)) for n,seed in self.seeds.items()}
                if first["payload"]!=expected or rows[name]["payload"]!=expected:
                    self.failed.setdefault(name,{"case":"isolation"})
        return dict(before=before, warm=warm, runs=rows, oracle=expected)

    def run(self, key, args, audit):
        if key.endswith("-split"):
            graph = self.graphs[key[:-6]][1]
            both = [graph.run(row,audit) for row in c.single_rows(args)]
            return tuple(torch.cat(pair) for pair in zip(*both,strict=True)) if audit else torch.cat(both)
        return self.graphs[key][len(args[0])].run(args,audit)

    def audit(self):
        prior = json.loads((HISTORY/"trial-6.json").read_bytes())["cases"]
        check(self.cases.keys()==prior.keys(),"same natural and forced cases")
        records, rejects, recovery, challenges = {}, [], {}, {}
        with torch.cuda.stream(self.stream):
            markers = tagged(self.stream, self.cases)
            self.bank = pack(self.original)
            check(all(torch.equal(self.bank[k][i].view(torch.int16),v.view(torch.int16))
                      for k in MATRIX for i,v in enumerate(self.original[k])), "bank bytes")
            copies = {name:inspect_copy(name,self.bank,self.source(name),self.cases)
                      for name in ("packed","direct")}
            for name in ARMS:
                if not all(all(row) for row in markers[name].values()):
                    self.failed.setdefault(name,{"case":"markers"})
                if any(any(row) for row in copies.get(name,{}).values()):
                    self.failed.setdefault(name,{"case":"copy"})
                self.graphs[name] = self.make(name,self.source(name))
                recovery[name] = {}
                for tag,args in self.invalid.items():
                    n = len(args[0])
                    graph = self.graphs[name][n]
                    check(graph.run(args,accept=False) is None, "invalid accepted")
                    rejects.append([name,tag])
                    seed = self.seeds[n]
                    want = resident.reference(self.bank,*seed[:2])
                    ok = [c.raw(a)==c.raw(b) for a,b in
                          zip(graph.run(seed,True),(*want,c.combine(want[-1],seed[2])),strict=True)]
                    recovery[name][tag] = ok
                    if not all(ok):
                        self.failed.setdefault(name,{"case":"recovery "+tag})
            for tag,(args,y) in self.cases.items():
                x,ids,w = args
                n = len(x)
                ref, shared = c.baseline(self.layer,self.bank,args,y)
                a = c.bits(ref,n)
                expected = sha256(a.tobytes()).hexdigest()
                check(expected==prior[tag]["reference"] and c.stamp(ref[-2])==prior[tag]["routed"],
                      "changed native output")
                self.expected[tag] = c.raw(ref[-2])
                grid = slot.project(self.bank,x,ids)
                routed = c.combine(grid[-1],w)
                b = c.bits((*grid,routed,routed+shared),n)
                replay = [sha256(b.tobytes()).hexdigest(),c.difference(a,b)]
                d10,diff = cross_down(self.bank,ids,ref[3],grid[3],ref[4],grid[4])
                check((diff[0],diff[1])==(replay[1][3],replay[1][4]),"cross diagonal")
                fit107.challenge(challenges,self.trees,tag,x,ids,self.bank,ref,grid,d10,
                                 (replay[1][0],replay[1][1],diff[2]))
                record = dict(reference=expected, grid=replay, cross=diff, variants={})
                for key in stages(ARMS,n):
                    out = self.run(key,args,True)
                    b = c.bits((*out,out[-1]+shared),n)
                    counts = c.difference(a,b)
                    record["variants"][key] = [sha256(b.tobytes()).hexdigest(),counts]
                    if any(counts):
                        self.failed.setdefault(key.removesuffix("-split"), c.example(a,b,tag))
                records[tag] = record
            self.stream.synchronize()
        self.survivors = [name for name in ARMS if name not in self.failed]
        return dict(cases=records, predictions=challenges, cross_fields=CROSS, markers=markers, copies=copies,
                    rejected=rejects, recovery=recovery, first=self.failed, eligible=self.survivors)

    def measure(self):
        eligible = self.survivors
        if "gather" not in eligible or len(eligible)<2:
            return dict(arms=eligible, blocks={}, reason="no valid comparison")
        subjects = sequences({tag:len(args[0]) for tag,(args,_) in self.cases.items()})
        blocks = {}
        with torch.cuda.stream(self.stream):
            for label,tags in subjects.items():
                data = [self.cases[tag][0] for tag in tags]
                width = len(data[0][0])
                expected = b"".join(self.expected[tag] for tag in tags)
                digest = sha256(expected).hexdigest()
                times = []
                for block in range(-1,BLOCKS):
                    row = []
                    for name in timing_order(eligible,width,max(block,0)):
                        self.stream.synchronize()
                        t = now()
                        out = [self.run(name,args,False) for args in data]
                        self.stream.synchronize()
                        elapsed = now()-t
                        check(c.raw(torch.cat(out))==expected,"timed divergence")
                        del out
                        row.append([name,elapsed])
                    if block>=0:
                        times.append(row)
                blocks[label] = dict(tags=tags, sha256=digest, times=times)
            self.stream.synchronize()
            self.graphs.clear()
            del self.bank
            self.stream.synchronize()
        return dict(arms=eligible, blocks=blocks)
