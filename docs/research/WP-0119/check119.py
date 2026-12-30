"""CPU-only checks of conditional release, real archived abstentions and receipt failures."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe119 as p
import grade119 as grade

def fake():
    row = p.rows_for("aligned")[0]
    order = " ".join(t[0] for t in row["lines"][1:3])
    parts = {p.PAGE:"<PAGE>",128828:"<BLOCK>",128829:"<FORK>",10:"text[56,",11:"213,",
             12:"174",13:", 642, 206]<FORK>",14:"x",15:"text[55, 19, 70, 60]",223:" "}
    # Repeated one-ID words are avoided so there is only one 34-ID collision here.
    parts.update({k+100:order[k] for k in range(30)})
    parts[130] = order[30:]
    key = [128829,*range(100,131),128828,10]
    first = [p.PAGE,128828,15,*key]
    second = [*first,223,12,13,p.PAGE,128828,15,*key]
    k,j = len(first),len(second)
    ids = [*second,14]
    out = dict(token_ids=ids,raw="".join(parts[i] for i in ids))
    assert p.matches(second)==[k]
    e = dict(position=j,decision=dict(free=223,blocked=[223]))
    table = {str(k):parts[k] for k in set(ids)}
    return out,dict(arm="S",events=[e],spelling=table)


class Cases(unittest.TestCase):
    def test_gates(self):
        out,t = fake()
        a = p.gate(out,t,p.rows_for("aligned"))
        m = p.gate(out,t,p.rows_for("moved"))
        self.assertTrue(a["eligible"] and m["eligible"] and a["single"])
        self.assertEqual(a["prior_top"],174)
        self.assertTrue(a["prior_in_band"] and not m["prior_in_band"])
        self.assertEqual((a["printed_pt"],m["printed_pt"]),(212.4,392.4))
        t["events"][0]["decision"]["free"]=14
        self.assertFalse(p.gate(out,t,p.rows_for("aligned"))["eligible"])

    def test_unobserved(self):
        out,t = fake()
        for k in ("missing","ambiguous","unstable","wrong text","wrong field","no space ban"):
            v,u = deepcopy(out),deepcopy(t)
            if k=="missing":
                u["events"].clear()
            if k=="ambiguous":
                u["events"]*=2
            if k=="unstable":
                v["raw"]+="x"
            if k in ("wrong text","wrong field"):
                u["spelling"]["100" if k=="wrong text" else "10"]="?"
                v["raw"]="".join(u["spelling"][str(i)] for i in v["token_ids"])
            if k=="no space ban":
                u["events"][0]["decision"]["blocked"]=[]
            self.assertFalse(p.gate(v,u,p.rows_for("aligned"))["eligible"],k)
        with self.assertRaises(RuntimeError):
            p.gate(out,dict(t,arm="A"),p.rows_for("aligned"))

    def test_schedule(self):
        for a,m,expected in [(0,0,[0,1]),(1,0,[0,1,2,3]),(0,1,[0,1,4,5]),(1,1,list(range(6)))]:
            g = dict(aligned=dict(eligible=bool(a)),moved=dict(eligible=bool(m)))
            info = p.completion(g)
            self.assertEqual(info["slots"],expected)
            self.assertEqual(sorted(info["skipped"]+info["slots"]),list(range(6)))
        for bad in (dict(),dict(aligned=dict(eligible=True),moved=dict(eligible=1))):
            with self.assertRaises(RuntimeError):
                p.completion(bad)

    def test_archived_paths(self):
        val = []
        for i in (6,7,8):
            out = p.read(p.OLD/f"evidence/output-{i}.json")
            trace = p.read(p.OLD/f"evidence/scores-{i}.json")
            val.append((out,trace))
            v = p.prev.verify(["moved","SAB"[i-6]],out,trace)
            self.assertEqual(v["changes"],[196] if i==7 else [])
        s,a,b = val
        g = dict(position=196,prior_id=9049)
        def compare(o,t,i):
            return grade.paired(i,s[0],o,s[1],t,g)
        f = compare(*a,4)
        self.assertTrue(f["linked"] and f["target_shared"])
        self.assertEqual(f["next"]["blocked"],[9049])
        self.assertFalse(f["next"]["old_won_before_ban"])
        self.assertTrue(compare(*b,5)["same_output"])
        broken = deepcopy(a[1])
        broken["events"][0]["prefix"]="0"*64
        self.assertFalse(compare(a[0],broken,4)["linked"])
        with self.assertRaises(RuntimeError):
            p.prev.verify(["moved","A"],a[0],broken)

    def test_fixture(self):
        pdf,rows = p.material()
        self.assertEqual([row["page"] for row in rows],list(range(1,7)))
        self.assertEqual([r["lines"][3][3] for r in rows],[226,226,226,226,406,226])
        self.assertEqual([r["lines"] for r in rows[:1]+rows[2:3]],[rows[3]["lines"],rows[5]["lines"]])
        self.assertEqual([v[0] for v in rows[1]["lines"]],[v[0] for v in rows[4]["lines"]])
        self.assertEqual(p.SCHEDULE,[["aligned","S"],["moved","S"],["aligned","A"],
                                    ["aligned","B"],["moved","A"],["moved","B"]])


if __name__=="__main__":
    unittest.main(verbosity=2)
