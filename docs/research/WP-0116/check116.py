"""CPU checks. The late scores below are deliberately synthetic."""
from copy import deepcopy
import json
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe116 as p
from check114 import functions,ids
from check115 import Buffer
sys.path.insert(0,str(p.PRIOR))
import raw113


def body(space=5.,comma=4.,eos=1.):
    buf=bytearray(4*p.N)
    for k,v in ((p.SPACE,space),(p.COMMA,comma),(p.EOS,eos)):
        buf[k*4:k*4+4]=pack("<f",v)
    return bytes(buf)


def fixture(**kw):
    x=body(**kw)
    y=p.suppress(x,p.SPACE)
    return dict(before=p.wrap(x),repeat=p.wrap(y),page=p.wrap(y))


def sample(row):
    ctrl=json.loads(p.SCORES.read_bytes())
    images={v["target"]["position"]:p.unwrap(v["vectors"]["before"])
            for v in ctrl["observations"]}
    images[p.LATE]=body()
    return ids(row),p.history(),images


def simulate(leak=False,drift=False):
    repeat,page=functions()
    original,history,images=sample(p.ROW)
    probe=p.Capture(repeat,page,p.ROW,original)
    scope={p.KEY:repeat}
    st=dict(marker_cum=0,scanned=0,page_len=0)
    buf=Buffer()
    if drift:
        history[1907]+=1
    with patch.object(p.tap115,"copy_scores",lambda x,d:x.data),probe.observe(),p.intervene(scope,p.ROW,original):
        for j in range(len(history)+1):
            h=history[:j]
            buf.data=images.get(j,b"")
            allow={p.SPACE} if leak and j==p.LATE else set()
            scope[p.KEY](buf,h,35,1024,allow)
            if j>=864:
                assert scope[p.KEY] is repeat
            page(buf,h,3,p.PAGE,p.EOS,20000,st)
    assert scope[p.KEY] is repeat
    return probe


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.probe=simulate()
        cls.trace=cls.probe.record(2888)
        cls.inputs=json.loads((p.PLAN/"rasters.json").read_bytes())

    def tearDown(self):
        self.assertIsNone(sys.monitoring.get_tool(p.tap115.TOOL))

    def test_archive(self):
        self.assertEqual(p.SCHEDULE,[p.parent.SCHEDULE[-1]])
        self.assertEqual((p.SLOTS,p.GROUPS,p.POLICIES),(1,{"S":[0]},"S"))
        self.assertEqual(self.trace["exceptions"],[864])
        self.assertEqual(self.trace["calls"],[2889,2889])
        self.assertEqual([d["target"]["position"] for d in self.trace["observations"]],[864,865,1995])
        self.assertEqual(self.trace["observations"][-1]["vectors"],fixture())
        self.assertEqual(p.evaluate(p.ROW,p.history(),self.trace)["gap"],1.)

    def test_discriminator(self):
        for space,switched in ((3.,False),(4.,False),(5.,True)):
            result=p.compare(fixture(space=space))
            self.assertEqual(result["changed"],switched)
            self.assertEqual(result["gap"],space-4.)
        for opts in (dict(eos=9.),dict(space=float("nan")),dict(comma=float("inf"))):
            with self.assertRaises(RuntimeError):
                p.compare(fixture(**opts))

    def test_masks(self):
        for k in ("before","repeat","page"):
            x=fixture()
            v=bytearray(p.unwrap(x[k]))
            v[4*p.EOS]^=1
            x[k]=p.wrap(bytes(v))
            with self.assertRaises(RuntimeError):
                p.compare(x)

    def test_binding(self):
        for loc,key,value in (("trace","exceptions",[864,1995]),("trace","calls",[2888]*2),
                              ("target","earlier",1910),("target","prefix","0"*64),
                              ("target","state",{}),("prior","page",p.wrap(body()))):
            damaged=deepcopy(self.trace)
            {"trace":damaged,"target":damaged["observations"][2]["target"],
             "prior":damaged["observations"][1]["vectors"]}[loc][key]=value
            with self.assertRaises(RuntimeError):
                p.evaluate(p.ROW,p.history(),damaged)
        for k in (0,1907,1995,-1):
            shifted=p.history()
            shifted[k]+=1
            with self.assertRaises(RuntimeError):
                p.evaluate(p.ROW,shifted,self.trace)

    def test_observer(self):
        with self.assertRaisesRegex(RuntimeError,"repeat settings"):
            simulate(leak=True)
        with self.assertRaisesRegex(RuntimeError,"observed prefix"):
            simulate(drift=True)

    def test_failure_retention(self):
        for case in ("pages","length","byte"):
            out=json.loads(p.OUTPUT.read_bytes())
            if case=="pages":
                out["raw"]=out["raw"].replace("<PAGE>","",1)
                out["raw_sha256"]=p.digest(out["raw"].encode())
            elif case=="length":
                out["stop"]="length"
            else:
                out["unrecorded"]=True
            with TemporaryDirectory() as tmp:
                where=Path(tmp)
                with self.assertRaises(RuntimeError):
                    p.retain(where,p.ROW,out,self.probe,self.inputs)
                self.assertEqual(json.loads((where/"output-w62.json").read_bytes()),out)
                self.assertEqual(json.loads((where/"scores-w62.json").read_bytes()),self.trace)


if __name__=="__main__":
    unittest.main(verbosity=2)
