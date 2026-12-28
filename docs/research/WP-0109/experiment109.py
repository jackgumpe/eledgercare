"""Compare five schedules on the exact same inputs, with native down throughout."""
from hashlib import sha256
import json
from time import monotonic_ns as now

import torch
from protocol109 import (ARMS, ALLOCATION_ORDER, HISTORY, HERE, BLOCKS, MATRIX, CUSTOM,
                         check, stages, sequences, timing_order, conforms)
import challenge105 as c
import experiment108 as predecessor
from experiment107 import pack, inspect_copy, snapshot, resident, tr
import witnesses109
import projections109

PROJECT = {**predecessor.PROJECT, "up":projections109.up, "both":projections109.both}
check(tuple(PROJECT)==ARMS, "five projection schedules")


def emitted(device):
    details = predecessor.emitted(device)
    frozen = json.loads((HERE.parents[1]/"coordination/WP-0109/compiled.json").read_bytes())
    details["passed"] = details["passed"] and conforms(frozen, details["arms"])
    return details


def witness(target, ids, ref, out, stage, arm):
    r,s,j = target["coordinate"]
    value = int(ref[r,s,j].view(torch.int16)) & 65535
    actual = int(out[r,s,j].view(torch.int16)) & 65535
    check(value==target["actual"][0] and value!=target["actual"][1] and
          int(ids[r,s])==target["expert"], "previous native word")
    return dict(case=target["case"], stage=stage, arm=arm, coordinate=[r,s,j],
                native=value, candidate=actual, previous_grid=target["actual"][1],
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


class Comparison(predecessor.Comparison):
    def __init__(self, model, windows, diagnostics):
        super().__init__(model, windows, diagnostics)
        if "gate" in self.failed:
            for arm in ("up","both"):
                self.failed[arm] = dict(case="diagnostic", results=diagnostics)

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
        targets = witnesses109.targets()
        witnesses = []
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
                    for stage in CUSTOM.get(key,()):
                        target = targets.get((tag,stage))
                        if target is not None:
                            i = 0 if stage=="gate" else 1
                            witnesses.append(witness(target,ids,ref[i],out[i],stage,key))
                    b = c.bits((*out,out[-1]+shared),n)
                    counts = c.difference(a,b)
                    record["variants"][key] = [sha256(b.tobytes()).hexdigest(),counts]
                    if any(counts):
                        self.failed.setdefault(key.removesuffix("-split"),c.example(a,b,tag))
                records[tag] = record
            self.stream.synchronize()
        covered = witnesses109.verify(witnesses)
        for row in witnesses:
            if row["native"]!=row["candidate"]:
                self.failed.setdefault(row["arm"],dict(case=row["case"],stage=row["stage"]))
        check(covered["passed"] is all(item["native"]==item["candidate"] for item in witnesses),
              "inconsistent witness summary")
        self.survivors = [name for name in ARMS if name not in self.failed]
        return dict(cases=records, witnesses=witnesses, covered=covered, markers=markers, copies=copies, rejected=rejects,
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
