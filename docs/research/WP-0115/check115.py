"""Exercise intervention, target binding, restoration and replayed score receipts offline."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rules115 as r
import tap115 as t
from check114 import functions, ids, fake


def sample(row):
    original = ids(row)
    j = row[3]
    before = json.loads((r.PREV/f"evidence/scores-w{row[0]:02}.json").read_bytes())
    data = {j:r.unwrap(before["vectors"]["before"])}
    history = original.copy()
    if row[0]!=2:
        history[j:j+2] = [r.SPACE,row[5]]
        # Fabricated next logits. Prefer the previous coordinate. The guard must remove it.
        deny = original[row[2]+1]
        data[j+1] = fake(row[:4]+[deny,row[5]])
    return original,history,data


class Buffer:
    def __setitem__(self,index,value):
        assert value==float("-inf")
        for k in index if isinstance(index,list) else [index]:
            self.data = r.suppress(self.data,k)


def exercise(row,leak=False):
    repeat,page = functions()
    scope = {r.KEY:repeat}
    original,history,images = sample(row)
    tap = t.Capture(repeat,page,row,original)
    st = dict(marker_cum=0,scanned=0,page_len=0)
    buf = Buffer()
    with patch.object(t,"copy_scores",lambda x,device:x.data),tap.observe(),r.intervene(scope,row,original):
        for j in range(len(history)+1):
            h = history[:j]
            buf.data = images.get(j,b"")
            allowed = {r.SPACE} if leak and j==row[3]+1 else set()
            scope[r.KEY](buf,h,35,1024,allowed)
            if row[0]==2 or j>=row[3]:
                assert scope[r.KEY] is repeat
            page(buf,h,3,r.PAGE,r.EOS,20000,st)
    return history,tap.record(len(history))


class Check(unittest.TestCase):
    def tearDown(self):
        self.assertIsNone(sys.monitoring.get_tool(t.TOOL))

    def test_all(self):
        for row in r.SCHEDULE:
            history,trace = exercise(row)
            verdict = r.evaluate(row,history,trace)
            self.assertEqual(verdict["decisions"][-1]["issued"]["token"],row[5])
            self.assertEqual(len(verdict["decisions"]),1+(row[0]!=2))

    def test_restore(self):
        row = r.SCHEDULE[1]
        original = ids(row)
        repeat,_ = functions()
        scope = {r.KEY:repeat}
        for fault in ("prefix","size","input","second","abort"):
            with self.assertRaises(RuntimeError),r.intervene(scope,row,original):
                h = original[:row[3]]
                if fault=="prefix":
                    h[2] += 1
                wrapper = scope[r.KEY]
                empty = set()
                wrapper(Buffer(),h,36 if fault=="size" else 35,1024,{1} if fault=="input" else empty)
                self.assertFalse(empty)
                if fault=="second":
                    wrapper(Buffer(),h,35,1024,set())
                if fault=="abort":
                    raise RuntimeError("decoder error")
            self.assertIs(scope[r.KEY],repeat)

    def test_early(self):
        row = r.SCHEDULE[1]
        original = ids(row)
        repeat,page = functions()
        scope = {r.KEY:repeat}
        probe = t.Capture(repeat,page,row,original)
        with r.intervene(scope,row,original):
            pass
        self.assertIs(scope[r.KEY],repeat)
        self.assertEqual(probe.snapshot()["observations"],[])
        with self.assertRaises(RuntimeError):
            probe.verify(0)

    def test_returns(self):
        from tempfile import TemporaryDirectory
        from record115 import retain
        sys.path.insert(0,str(r.PRIOR))
        import raw113
        from audit import encode
        row = r.SCHEDULE[1]
        case = "w23"
        inputs = json.loads((r.PLAN/"rasters.json").read_bytes())
        original = ids(row)
        history,trace = exercise(row)
        for fault in ("pages","length"):
            out = json.loads(r.reference_path(row).read_bytes())
            repeat,page = functions()
            tap = t.Capture(repeat,page,row,original)
            tap.calls = trace["calls"].copy()
            tap.exceptions = trace["exceptions"]
            tap.images = {x["target"]["position"]:{k:r.unwrap(v) for k,v in x["vectors"].items()}
                          for x in trace["observations"]}
            if fault=="pages":
                out["pages"] = 2
                out["raw"] = out["raw"].replace("<PAGE>","",1)
                out["raw_sha256"] = r.digest(out["raw"].encode())
            else:
                out["stop"] = "length"
                tap.calls = [out["count"]]*2
            tap.sequence = sum(tap.calls)
            with TemporaryDirectory() as directory:
                dst = Path(directory)
                with self.assertRaisesRegex(RuntimeError,"native output"):
                    retain(dst,row,out,tap,inputs)
                self.assertEqual((dst/"output-w23.json").read_bytes(),encode(out))
                self.assertEqual((dst/"scores-w23.json").read_bytes(),encode(tap.snapshot()))
                self.assertEqual(out["parsed"] is None,fault=="pages")
                self.assertEqual(len(tap.snapshot()["observations"]),2)
                if fault=="length":
                    with self.assertRaises(RuntimeError):
                        tap.verify(out["count"])

    def test_leak(self):
        with self.assertRaisesRegex(RuntimeError,"repeat settings"):
            exercise(r.SCHEDULE[1],True)

    def test_evidence(self):
        row = r.SCHEDULE[2]
        h,trace = exercise(row)
        for index in (0,1):
            for key in ("before","repeat","page"):
                wrong = deepcopy(trace)
                wrong["observations"][index]["vectors"][key] = r.wrap(fake(row,y=17.))
                with self.assertRaises(RuntimeError):
                    r.evaluate(row,h,wrong)
        for index in (1,row[3],row[3]+1):
            wrong = h.copy()
            wrong[index] += 1
            with self.assertRaises(RuntimeError):
                r.evaluate(row,wrong,trace)
        trace["exceptions"].append(row[3]+1)
        with self.assertRaises(RuntimeError):
            r.evaluate(row,h,trace)


if __name__=="__main__":
    unittest.main(verbosity=2)
