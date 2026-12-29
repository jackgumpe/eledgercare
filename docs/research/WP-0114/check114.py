"""Reproduce guard transitions offline on deliberately constructed scores."""
import ast
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from struct import pack

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rules114 as r
import tap114 as t

SRC = HERE.parents[2]/"research/astra/sources/hf-modeling_unlimitedocr.py.txt"
PIN = "f6df813cef23cc28b1daca40fd8cb20740d05a238e7b9dfa2334531fdcf39f1f"


def functions():
    assert r.digest(SRC.read_bytes())==PIN
    names = ("_uocr_no_repeat_ngram","_uocr_page_count_guard")
    nodes = [n for n in ast.parse(SRC.read_bytes()).body
             if isinstance(n,ast.FunctionDef) and n.name in names]
    ns = {}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(SRC),"exec"),ns)
    return tuple(ns[name] for name in names)


def ids(row):
    return json.loads(r.reference_path(row).read_bytes())["token_ids"]


def fake(row,b=9.,y=4.,eos=7.):
    scores = bytearray(pack("<f",-3.)*r.N)
    for i,x in ((row[4],b),(row[5],y),(r.EOS,eos)):
        scores[4*i:4*i+4] = pack("<f",x)
    return bytes(scores)


def fixture(row,data):
    tokens = ids(row)
    mid = r.suppress(data,row[4])
    final = r.suppress(mid,r.EOS)
    return dict(target=r.expected(row,tokens),calls=[len(tokens)+1]*2,
                vectors=dict(before=r.wrap(data),repeat=r.wrap(mid),page=r.wrap(final)))


class Test(unittest.TestCase):
    def test_archive(self):
        self.assertEqual(r.SLOTS,4)
        hits = json.loads((r.PLAN/"mechanism.json").read_bytes())["conflicts"]
        self.assertEqual(r.SCHEDULE,[[x[k] for k in ("window","page","earlier","position","excluded_id","emitted_id")]
                                      for x in hits])
        self.assertEqual(sum(len(ids(x)) for x in r.SCHEDULE),11562)
        for row in r.SCHEDULE:
            r.expected(row,ids(row))
            for d in range(4):
                self.assertEqual(r.reference_path(row).read_bytes(),
                    (r.PRIOR/f"raw-evidence/output-{d}-{row[0]-1}.json").read_bytes())

    def test_effect(self):
        for row in r.SCHEDULE:
            a = r.evaluate(row,ids(row),fixture(row,fake(row)))
            self.assertEqual((a["outcome"],a["gap"],a["changed"]),("unique change",5.,True))

    def test_page_only(self):
        row = r.SCHEDULE[1]
        a = r.evaluate(row,ids(row),fixture(row,fake(row,b=2.,y=7.,eos=8.)))
        self.assertEqual((a["before"]["token"],a["page_only"]["token"],a["outcome"]),
                         (r.EOS,row[5],"already preferred"))

    def test_ties(self):
        for row in r.SCHEDULE[:2]:
            a = r.evaluate(row,ids(row),fixture(row,fake(row,b=4.,y=4.,eos=-1.)))
            self.assertEqual(a["page_only"]["ties"],2)
            self.assertEqual(a["changed"],row[4]<row[5])

    def test_damage(self):
        row = r.SCHEDULE[1]
        trace = fixture(row,fake(row))
        wrong = deepcopy(trace)
        wrong["target"]["position"]+=1
        with self.assertRaises(RuntimeError):
            r.evaluate(row,ids(row),wrong)
        for stage in trace["vectors"]:
            wrong = deepcopy(trace)
            wrong["vectors"][stage]=r.wrap(fake(row,y=21.))
            with self.assertRaises(RuntimeError):
                r.evaluate(row,ids(row),wrong)
        wrong = deepcopy(trace)
        wrong["calls"][0]-=1
        with self.assertRaises(RuntimeError):
            r.evaluate(row,ids(row),wrong)
        for data in (fake(row,b=float("nan")),fake(row,y=-10.),fake(row,eos=float("inf"))):
            with self.assertRaises(RuntimeError):
                r.evaluate(row,ids(row),fixture(row,data))

    def test_monitor(self):
        # Exercise the actual two native Python functions and the interpreter callbacks.
        repeat,page = functions()
        for row in r.SCHEDULE:
            history = ids(row)
            probe = t.Capture(repeat,page,row,history)
            st = dict(marker_cum=0,scanned=0,page_len=0)
            class Scores:
                def __init__(self):
                    self.data = fake(row)
                def __setitem__(self,index,value):
                    assert value==float("-inf")
                    for k in index if isinstance(index,list) else [index]:
                        self.data = r.suppress(self.data,k)
            scores = Scores()
            with patch.object(t,"copy_scores",lambda x,device:x.data),probe.observe():
                for j in range(row[3]+1):
                    h = history[:j]
                    scores.data = fake(row)
                    repeat(scores,h,35,1024,set())
                    page(scores,h,3,r.PAGE,r.EOS,20000,st)
            trace = probe.record(row[3])
            self.assertEqual(trace["vectors"],fixture(row,fake(row))["vectors"])
            self.assertIsNone(sys.monitoring.get_tool(t.TOOL))

    def test_cleanup(self):
        repeat,page = functions()
        row = r.SCHEDULE[0]
        probe = t.Capture(repeat,page,row,ids(row))
        with self.assertRaises(RuntimeError),probe.observe():
            repeat([],ids(row)[:4],35,1024,set())
        self.assertIsNone(sys.monitoring.get_tool(t.TOOL))


if __name__=="__main__":
    unittest.main(verbosity=2)
