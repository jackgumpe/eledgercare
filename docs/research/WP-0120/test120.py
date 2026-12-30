"""Offline regression and adversarial checks for the nine-decision exercise."""
import copy
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rank120 as m
import alternatives120 as alt


def item(i,k,t):
    return dict(rank=i,id=k,kind=t,witness=[] if t in ("digit","horizontal","break","break-digit") else None)


class Evidence(unittest.TestCase):
    def test_preserve_controls(self):
        for kind in ("control","unknown","uncertified"):
            r = [item(1,128828,"control"),item(2,8,kind),item(3,19,"digit")]
            self.assertEqual(m.select(r,"veto"),("stop",r[1]))
            self.assertEqual(m.select(r,"guard"),("stop",r[0]))
        r = [item(1,128827,"control"),item(2,19,"digit")]
        self.assertEqual(m.select(r,"veto"),("stop",r[0]))
        r[0]["id"] = 128828
        self.assertEqual(m.select(r,"veto"),("take",r[1]))

    def test_byte_variant(self):
        r = [item(1,227,"impossible-byte"),item(2,201,"break"),
             item(3,262,"horizontal"),item(4,19,"digit")]
        for n,mode in enumerate(("legacy","byte","horizontal","digit")):
            self.assertEqual(m.select(r,mode),("stop" if n==0 else "take",r[n]))
        self.assertEqual(m.select(r,"spacing"),("stop",r[0]))
        self.assertEqual(m.select(r[1:],"spacing"),("take",r[2]))
        r[1]["kind"] = "break-digit"
        self.assertEqual(m.select(r[1:],"spacing"),("take",r[2]))
        self.assertEqual(m.select(r,"horizontal"),("take",r[2]))
        self.assertEqual(m.select(r,"digit"),("take",r[1]))

    def test_budget_and_repetition(self):
        good = dict(page_left=2,total_left=17,reserve=16)
        self.assertTrue(m.budget_ok([128827],[262],good))
        for key in ("page_left","total_left"):
            self.assertFalse(m.budget_ok([128827],[262],good|{key:good[key]-1}))
        key = list(range(35,69))
        self.assertFalse(m.budget_ok([128827]+key+[262]+key,[262],good))

    def test_geometry(self):
        self.assertEqual(m.values("０"),set(range(999)))
        self.assertEqual(m.values(" １"),{1,*range(10,20),*range(100,200)})
        self.assertEqual(m.values(" １,"),{1})
        self.assertEqual(m.values(" \t171"),{171})
        self.assertIsNone(m.values("\n"))
        self.assertEqual(m.values("319"),{319})

    def test_projection_rejections(self):
        out,log = alt.history(119,3)
        actual = copy.deepcopy(out)
        self.assertIsNotNone(alt.projected(out,log))
        self.assertEqual(out,actual)
        for field in ("prefix","follow","spelling","replica","stop","raw"):
            a,b = copy.deepcopy(out),copy.deepcopy(log)
            if field=="prefix":
                b["events"][0]["prefix"] = "0"*64
            if field=="follow":
                b["events"][1]["follow"] = False
            if field=="spelling":
                b["spelling"]["2315"] = "\ufffd"
            if field=="replica":
                a["token_ids"][200] = 19
            if field=="stop":
                a["stop"] = "cutoff"
            if field=="raw":
                a["raw"] += " "
            self.assertIsNone(alt.projected(a,b),field)

    def test_issued_histories(self):
        rc = m.probe.read(m.C/"pieces.json")
        rows = [m.review(c,rc) for c in m.CASES]
        self.assertEqual([r["actual"] for r in rows],[201,201,128828,128828,10857,18862,262,32718,343])
        for i,n,b,f in ((0,44,345,676),(1,12,156,156),(6,2,52,52),(8,37,62,635)):
            path = rows[i]["paths"]
            self.assertEqual(path["horizontal"],dict(status="take",rank=n))
            self.assertEqual(rows[i]["trace"][n-1]["id"],262)
            if i==8:
                self.assertEqual(path["spacing"],dict(status="stop",rank=9))
                self.assertEqual(rows[i]["trace"][8]["id"],227)
                self.assertEqual(rows[i]["actual"],343)
            else:
                self.assertEqual(path["spacing"],path["horizontal"])
            self.assertEqual(path["digit"],dict(status="stop",rank=b))
            self.assertEqual(path["refined"],dict(status="stop",rank=f))
        for i in (2,3):
            self.assertEqual(rows[i]["paths"]["veto"],dict(status="stop",rank=3))
            self.assertEqual(rows[i]["trace"][2]["id"],128827)
        for i in (4,5,7):
            self.assertEqual(rows[i]["paths"]["guard"],dict(status="take",rank=1))
        for i in (1,3):
            self.assertFalse(rows[i]["trace"][-1]["geometry"]["in_band"])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    unittest.main(verbosity=2)
