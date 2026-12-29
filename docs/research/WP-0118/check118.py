"""Standard library checks on the old native receipts. No treatment continuations."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe118 as p
import grade118 as g
import register113
from check114 import functions


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = p.inputs()
        cls.old = p.read(p.SOURCE)
        cls.late = p.read(HERE.parent/"WP-0116/evidence/output-w62.json")
        table = p.read(p.PLAN.parent/"WP-0115/pieces.json")["parts"]
        cls.event = p.transition("S",cls.old["token_ids"][:864],
            p.unwrap(p.read(p.FIRST)["vectors"]["before"]),lambda k: table.get(str(k)),set())
        cls.trace = dict(arm="S",calls=cls.old["count"]+1,events=[dict(cls.event,follow=False)])

    def test_control(self):
        self.assertEqual(p.SCHEDULE[:3],[["w62",a] for a in "SAB"])
        self.assertEqual((p.SLOTS,p.GROUPS),(9,{"S":list(range(9))}))
        self.assertEqual(p.verify(p.SCHEDULE[0],self.old,self.trace),dict(changes=[],positions=[864]))
        self.assertEqual(self.event["earlier"],[822])
        self.assertEqual(self.event["decision"]["native"],59799)
        self.assertEqual(self.event["decision"]["free"],223)

    def test_detection(self):
        for k,v in [("decision",{}),("page","f"*64),("prefix",""),("position",865),("follow",True)]:
            broken = deepcopy(self.trace)
            broken["events"][0][k] = v
            with self.assertRaises(RuntimeError):
                p.verify(p.SCHEDULE[0],self.old,broken)
        for o in [dict(self.trace,events=[]),dict(self.trace,calls=1)]:
            with self.assertRaises(RuntimeError):
                p.verify(p.SCHEDULE[0],self.old,o)

    def test_native_score(self):
        result = g.score(p.SCHEDULE[0],self.old,self.trace,self.inputs)
        self.assertFalse(result["passed"])
        self.assertEqual([q["passed"] for q in result["pages"]],[False,True,True])
        self.assertEqual(result["totals"]["lines"]["matched"],92)
        self.assertEqual(result["totals"]["ids"]["matched"],44)
        self.assertEqual(set(result["pairs"]),{"677","701"})
        second = g.score(p.SCHEDULE[1],self.late,dict(events=[]),self.inputs)
        self.assertEqual([q["passed"] for q in second["pages"]],[True,True,False])
        self.assertTrue(g.against(result,second)[2]["lost_pass"])
        self.assertIsNotNone(g.prev.token_loop([9,2,9,2,9,2]))

    def test_wrong_coordinate(self):
        raw = self.late["parsed"][0]["raw"]
        row = g.prev.TRUTH[183]
        good = g.one("w62",row,raw)
        self.assertTrue(good["passed"])
        bad = g.one("w62",row,raw.replace("56, 66,","56, 52,",1))
        self.assertTrue(bad["ok"])
        self.assertFalse(bad["passed"])

    def test_guard_boundaries(self):
        self.assertEqual(p.mandatory([]),(None,[1]))
        self.assertEqual(p.mandatory([p.PAGE]*3),(None,[]))
        self.assertEqual(p.mandatory([p.PAGE]*4),(1,[]))
        self.assertEqual(p.mandatory([p.PAGE]+[12]*20000),(p.PAGE,[]))
        self.assertEqual(p.mandatory([p.PAGE]*3+[12]*20000),(1,[]))
        h = list(range(34))+[101]*956+list(range(34))
        self.assertEqual(p.matches(h),[34])
        self.assertFalse(p.matches(h[:35]+[101]+h[35:]))
        with self.assertRaises(RuntimeError):
            p.winner(p.mask(bytes(4*p.N),[1],1))

    def test_restore_on_failure(self):
        scope = dict(zip(p.KEYS,functions()))
        orig = scope.copy()
        tap = p.Capture("A",None,[0],"cpu")
        with self.assertRaisesRegex(RuntimeError,"event budget"),tap.install(scope):
            tap.n = 35
            tap.last[(4,)*34] = 34
            scope[p.KEYS[0]](None,[4]*35,35,1024,set())
        self.assertEqual(scope,orig)


if __name__=="__main__":
    unittest.main(verbosity=2)
