"""The gate alone reads the packed matrix bank in place. Everything else is held fixed."""
from pathlib import Path
from hashlib import sha256
import json
from time import monotonic_ns as now

import torch
import torch.nn.functional as F
from protocol108 import (ARMS, ALLOCATION_ORDER, HISTORY, OLDER, HERE, BLOCKS, MATRIX,
                         check, stages, sequences, timing_order)
import challenge105 as c
import experiment107 as prior
from experiment107 import pack, inspect_copy, snapshot, resident, tr
import gate108
from emission108 import describe, conforms


def project(bank, x, ids):
    n = len(x)
    gate = gate108.gate(bank["gate"], x, ids)
    # Preserve native one-row calls, ordering, and BF16 stage boundaries.
    inputs = tuple(x[r:r+1] for r in range(n) for _ in range(6))
    act = tuple(F.silu(g) for g in gate.view(-1,896).split(1))
    up = tr._linear(tr.copy_packed, bank["up"], ids, inputs, (896,1280))
    product = tuple(a*u for a,u in zip(act,up,strict=True))
    down = tr._linear(tr.copy_packed, bank["down"], ids, product, (1280,896))
    return (gate, *(torch.cat(stage).view(n,6,-1) for stage in (up,act,product,down)))


PROJECT = dict(packed=tr.packed, direct=tr.direct, gate=project)


def emitted(device):
    """Capture the live specialization for both grids, and a hand-checkable test."""
    offline = json.loads((HERE.parents[1]/"coordination/WP-0108/compiled.json").read_bytes())
    bank = torch.zeros((64,896,1280),dtype=torch.bfloat16,device=device)
    bank[:,:,0] = 2**26
    bank[:,:,32] = -(2**26)
    bank[:,:,33] = 1
    x = torch.ones((2,1280),device=device,dtype=torch.bfloat16)
    x[1].neg_()
    ids = torch.tensor([[3,63,4,1,0,2],[2,0,1,4,63,3]],device=device)
    arms = []
    for n in (1,2):
        out = torch.full((n,6,896),float("nan"),dtype=torch.bfloat16,device=device)
        compiled = gate108.launch(bank,x[:n],ids[:n],out)
        expected = x[:n,33,None,None].expand_as(out)
        wrong = int((out.view(torch.int16)!=expected.view(torch.int16)).sum().item())
        arms.append(dict(rows=n,compiled=describe(compiled),wrong=wrong,
                         observed=out[:,2,71].view(torch.int16).tolist()))
    return dict(arms=arms,passed=conforms(offline,arms))


def witness_map():
    # Every available WP-0107 gate prediction, with its recorded native and old grid words.
    records = json.loads((OLDER/"evidence/trial-10.json").read_bytes())["predictions"]
    return {row["case"]:row for key, group in records.items() if key.endswith("-gate")
            for row in group}


def witness(record, target, ids, native, candidate):
    r,s,j = target["coordinate"]
    value = int(native[r,s,j].view(torch.int16)) & 65535
    check(value==target["actual"][0] and value!=target["actual"][1] and
          int(ids[r,s])==target["expert"], "old native witness")
    record["witness"] = dict(native=value, gate=int(candidate[r,s,j].view(torch.int16)) & 65535,
                             previous_grid=target["actual"][1], coordinate=[r,s,j],
                             expert=target["expert"])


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


class Comparison(prior.Comparison):
    # Inherit only the working input/stream setup, graph dispatch, ownership and isolation.
    def __init__(self, model, windows, diagnostics):
        super().__init__(model,windows,None)
        check(set(diagnostics)=={"emitted","probes","stores"},"diagnostic coverage")
        if not all(diagnostics.values()):
            self.failed["gate"] = dict(case="diagnostic",results=diagnostics)

    def make(self, name, src):
        return {n:c.Replay(PROJECT[name],src,self.stream,seed) for n,seed in self.seeds.items()}

    def resources(self):
        before = snapshot()
        with torch.cuda.stream(self.stream):
            # Initialize the library and both JIT paths before the allocator comparison.
            warm = [self.isolate(name) for name in ALLOCATION_ORDER]
            rows = {name:self.isolate(name) for name in ALLOCATION_ORDER}
            for name,first in zip(ALLOCATION_ORDER,warm,strict=True):
                expected = {n:c.stamp(c.native(self.layer,seed)) for n,seed in self.seeds.items()}
                if first["payload"]!=expected or rows[name]["payload"]!=expected:
                    self.failed.setdefault(name,{"case":"isolation"})
        return dict(before=before, warm=warm, runs=rows, oracle=expected)

    def audit(self):
        prior = json.loads((HISTORY/"trial-6.json").read_bytes())["cases"]
        check(self.cases.keys()==prior.keys(),"same natural and forced cases")
        records, rejects, recovery = {}, [], {}
        witnesses = witness_map()
        check(len(witnesses)==139 and 'forced-one' in witnesses,'gate targets')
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
                record = dict(reference=expected,variants={})
                for key in stages(ARMS,n):
                    out = self.run(key,args,True)
                    if key=="gate" and tag in witnesses:
                        witness(record,witnesses[tag],ids,ref[0],out[0])
                    b = c.bits((*out,out[-1]+shared),n)
                    counts = c.difference(a,b)
                    record["variants"][key] = [sha256(b.tobytes()).hexdigest(),counts]
                    if any(counts):
                        self.failed.setdefault(key.removesuffix("-split"),c.example(a,b,tag))
                records[tag] = record
            self.stream.synchronize()
        self.survivors = [name for name in ARMS if name not in self.failed]
        return dict(cases=records, markers=markers, copies=copies, rejected=rejects,
                    recovery=recovery, first=self.failed, eligible=self.survivors)

    def measure(self):
        eligible = self.survivors
        if eligible!=list(ARMS):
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
