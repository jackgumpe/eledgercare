"""Portable regression tests, including the real isolated Linux command."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lla
import witness
import policy


def example(name):
    return json.loads((HERE / "examples" / (name + ".json")).read_bytes())


def run(case, version="v1", command="check"):
    return lla.evaluate(command, case, version)


def receipt(case, role, verdict="support"):
    return dict(seat=role, session=case["ticket"]["panel"][role]["session"],
                binding=run(case)["binding"], verdict=verdict, evidence="c" * 64,
                check="recreated case from state" if role == "runtime" else "counted all events")


class Routing(unittest.TestCase):
    def test_plan(self):
        p = example("plan")
        for n in range(1, 5):
            suggestion = policy.plan(dict(p, spent=n))
            self.assertEqual(4 - n, len(suggestion["suggestions"]))
            self.assertEqual(0, suggestion["remaining_if_started"])
        for n in [0, -1, True, 1.0, 5, 7]:
            with self.assertRaises(ValueError):
                policy.plan(dict(p, spent=n))
        for gaps, num in [(["work", "ownership"], 1), (["work", "impossibility"], 1),
                          (["work", "measurement"], 0), (["measurement", "transition"], 1), ([], 0)]:
            self.assertEqual(num, len(policy.plan(dict(p, gaps=gaps, covered=[]))["suggestions"]))
        for gaps in [["target", "target"], ["other"]]:
            with self.assertRaises(ValueError):
                policy.plan(dict(p, gaps=gaps, covered=[]))

    def test_independence(self):
        for k in ("session", "principal"):
            for src in ("runtime", "author"):
                c = example("work")
                panel = c["ticket"]["panel"]
                source = panel[src] if src in panel else c["ticket"]["authors"][0]
                panel["math"][k] = source[k].upper()
                with self.assertRaises(ValueError):
                    run(c)

    def test_async(self):
        c = example("work")
        first, second = receipt(c, "math"), receipt(c, "runtime")
        a = run(dict(c, returns=[first, second]))
        self.assertEqual(a, run(dict(c, returns=[second, first, first])))
        self.assertEqual("return to chair", a["state"])
        self.assertEqual([], a["effects"])
        self.assertEqual(["math"], run(dict(c, returns=[second]))["awaiting"])
        for verdict in ("unknown", "challenge"):
            other = dict(second, verdict=verdict)
            obj = run(dict(c, returns=[first, other]))
            self.assertEqual("hold for reconciliation", obj["state"])
            self.assertIn("runtime", obj["objections"])
            self.assertNotEqual(a["record_id"], obj["record_id"])
            with self.assertRaises(ValueError):
                run(dict(c, returns=[second, other]))

    def test_drift_and_wrong_dispatch(self):
        c = example("work")
        c["returns"].append(receipt(c, "math"))
        for k, value in [("packet", "elsewhere"), ("generation", 2), ("spent", 2),
                         ("revision", "1" * 40)]:
            self.assertEqual(1, run(dict(c, ticket=dict(c["ticket"], **{k: value})))["quarantined"])
        with self.assertRaises(ValueError):
            run(dict(c, ticket=dict(c["ticket"], module="games")))
        self.assertEqual(1, run(c, "next")["quarantined"])
        for path, key, value in [("study", "inputs", "2" * 64), ("study", "question", "edited"),
                                 ("study", "parent", "c" * 64), ("study", "falsifier", "changed")]:
            d = deepcopy(c)
            d["ticket"][path][key] = value
            if key == "parent":
                with self.assertRaises(ValueError):
                    run(d)
            else:
                self.assertEqual(1, run(d)["quarantined"])
        for name, v in [("seat", "chair"), ("session", "r1")]:
            returned = [dict(c["returns"][0], **{name: v}), receipt(c, "runtime", "challenge")]
            result = run(dict(c, returns=returned))
            self.assertEqual(1, result["quarantined"])
            self.assertIn("runtime", result["objections"])
            self.assertEqual("hold for quarantined returns", result["state"])
        with self.assertRaises(ValueError):
            run(dict(c, returns=[dict(c["returns"][0], verdict="approved")]))

    def test_unknown_fields_and_inputs(self):
        for value in [None, 123, True, {}, [], "foo", dict(example("work"), device=True)]:
            with self.assertRaises(ValueError):
                run(value)
        for key, value in [("packet", "../other"), ("revision", "bad"), ("spent", 5),
                           ("panel", {}), ("authors", []), ("grant", "GPU")]:
            c = example("work")
            c["ticket"][key] = value
            with self.assertRaises(ValueError):
                run(c)

    def test_preserve_failure(self):
        c, d = example("exact"), example("redesign")
        c["returns"].append(receipt(c, "math", "challenge"))
        other = d["ticket"]
        other.update(packet=c["ticket"]["packet"], generation=2, spent=3)
        other["study"]["parent"] = run(c)["record_id"]
        pair = dict(original=c, child=d)
        verdict = run(pair, command="lineage")
        self.assertEqual("counterexample", verdict["original"]["finding"]["result"])
        self.assertIn("math", verdict["original"]["objections"])
        self.assertEqual("park", verdict["child"]["finding"]["screen"])
        other["spent"] = 1
        with self.assertRaises(ValueError):
            run(pair, command="lineage")
        other["spent"] = 3
        c["returns"].clear()
        with self.assertRaises(ValueError):
            run(pair, command="lineage")

    def test_inherited_authorship(self):
        c, d = example("exact"), example("redesign")
        new = d["ticket"]
        new.update(packet=c["ticket"]["packet"], generation=2, spent=3)
        new["study"]["parent"] = run(c)["record_id"]
        new["spent"] = 4
        new["authors"][0].update(principal="successor", session="a2")
        pair = dict(original=c, child=d)
        self.assertEqual("park", run(pair, command="lineage")["child"]["finding"]["screen"])
        with self.assertRaises(ValueError):
            run(d)
        for key in ("principal", "session"):
            altered = deepcopy(pair)
            panel = altered["child"]["ticket"]["panel"]
            panel["math"][key] = c["ticket"]["authors"][0][key].upper()
            with self.assertRaisesRegex(ValueError, "original author"):
                run(altered, command="lineage")

    def test_joint_budget(self):
        for spent in range(1, 5):
            for returned in range(3):
                a = example("exact")
                a["ticket"]["spent"] = spent
                for role in ("runtime", "math")[:returned]:
                    a["returns"].append(receipt(a, role))
                for extra in (0, 1):
                    for charge in range(1, 5):
                        b = example("redesign")
                        b["ticket"].update(packet=a["ticket"]["packet"], generation=2, spent=charge)
                        if extra:
                            b["ticket"]["authors"][0].update(session="new")
                        b["ticket"]["study"]["parent"] = run(a)["record_id"]
                        pair = dict(original=a, child=b)
                        # Both panels cost two turns, even before any replies.
                        if charge < spent + 2 + extra:
                            with self.assertRaisesRegex(ValueError, "omitted prior"):
                                run(pair, command="lineage")
                        else:
                            result = run(pair, command="lineage")
                            self.assertLessEqual(spent + 4 + extra, result["committed"])
                            self.assertEqual(6, result["committed"] + result["child"]["unreserved_turns"])


class Research(unittest.TestCase):
    def test_work(self):
        c = example("work")
        self.assertEqual(dict(simulated_calls=4477, evaluated_rows=6922, latency="unmeasured"),
                         run(c)["finding"])
        for n in range(1, 13):
            for attempts in range(n + 2):
                for hits in range(attempts + 2):
                    c["ticket"]["study"]["observation"] = dict(decisions=n, attempts=attempts,
                                                               hits=hits)
                    singleton = n - attempts - hits
                    if singleton < 0 or hits > attempts:
                        with self.assertRaises(ValueError):
                            run(c)
                    else:
                        r = run(c)["finding"]
                        self.assertEqual(singleton + attempts, r["simulated_calls"])
                        self.assertEqual(singleton + 2 * attempts, r["evaluated_rows"])

    def test_readiness(self):
        c = example("readiness")
        self.assertEqual("unresolved", run(c)["finding"]["speed"])
        obs = c["ticket"]["study"]["observation"]
        obs["failed"] = 1
        with self.assertRaises(ValueError):
            run(c)
        obs["ready"] -= 3
        self.assertEqual(2, run(c)["finding"]["late"])

    def test_conjecture(self):
        c = example("exact")
        s = c["ticket"]["study"]
        s.update(mode="conjecture", observation=dict(assumptions="positive factor", counterexample=None))
        panel = c["ticket"]["panel"]
        c["ticket"]["panel"] = {}
        self.assertEqual("exploration only", run(c)["state"])
        s["observation"]["counterexample"] = "factor two"
        c["ticket"]["panel"] = panel
        self.assertEqual("reported counterexample", run(c)["finding"])

    def test_exact(self):
        c = example("exact")
        obs = c["ticket"]["study"]["observation"]
        self.assertEqual(["rollback"], run(c)["finding"]["mismatched"])
        obs["controls_stable"] = False
        self.assertEqual("inconclusive", run(c)["finding"]["result"])
        obs.update(controls_stable=True, rows={})
        self.assertEqual("incomplete", run(c)["finding"]["result"])
        obs["rows"]["rollback"] = dict(proposed=None)
        self.assertEqual("incomplete", run(c)["finding"]["result"])
        obs["rows"]["rollback"]["proposed"] = obs["planned"]["rollback"]
        self.assertEqual("finite agreement", run(c)["finding"]["result"])
        obs["rows"]["unplanned"] = dict(proposed=None)
        with self.assertRaises(ValueError):
            run(c)

    def test_redesign(self):
        c = example("redesign")
        self.assertEqual(["genuine"], run(c)["finding"]["losses"])
        obs = c["ticket"]["study"]["observation"]
        obs["rows"]["genuine"]["proposed"] = obs["planned"]["genuine"]
        verdict = run(c)["finding"]
        self.assertEqual(("promising", 1, 2), (verdict["screen"], verdict["baseline_correct"],
                                               verdict["proposed_correct"]))
        obs["rows"]["genuine"]["proposed"] = None
        self.assertEqual("park", run(c)["finding"]["screen"])

    def test_quality_failures(self):
        c = example("redesign")
        rows = c["ticket"]["study"]["observation"]["rows"]
        rows["genuine"].update(baseline=None, proposed="abstain")
        rows["duplicate"].update(baseline="abstain", proposed=None)
        result = run(c)["finding"]
        self.assertEqual(["genuine"], result["baseline_failures"])
        self.assertEqual(["duplicate"], result["baseline_abstentions"])
        self.assertEqual(["duplicate"], result["proposed_failures"])
        self.assertEqual(["genuine"], result["proposed_abstentions"])
        self.assertEqual("park", result["screen"])
        e = example("exact")
        e["ticket"]["study"]["observation"]["rows"]["rollback"]["proposed"] = "abstain"
        self.assertEqual("incomplete", run(e)["finding"]["result"])

    def test_missing_loss(self):
        c = example("redesign")
        obs = c["ticket"]["study"]["observation"]
        del obs["rows"]["genuine"]
        verdict = run(c)["finding"]
        self.assertEqual((2, 1, ["genuine"], "incomplete"),
                         (verdict["planned"], verdict["observed"], verdict["missing"], verdict["screen"]))
        obs["rows"]["different"] = obs["rows"]["duplicate"]
        with self.assertRaises(ValueError):
            run(c)

    def test_trace(self):
        # Literal expectations, including accepted states after a miss and first-row stop.
        for name, answer in {"69": [(1, 28, False), (1, 29, False)],
                             "70": [(1, 29, False), (2, 29, False)],
                             "71": [(2, 29, False), (2, 29, False)],
                             "141": [(2, 31, False), (3, 31, True)],
                             "209": [(3, 33, True), (3, 33, True)],
                             "210": [(3, 33, True)], "69-miss": [(1, 28, False)]}.items():
            self.assertEqual(answer, witness.trace(witness.CASES[name]))
        self.assertEqual(["last-only", "leaked-draft"], witness.survivors(witness.ORIGINAL))
        self.assertEqual(["leaked-draft"], witness.survivors(witness.ORIGINAL + ("71",)))
        self.assertFalse(witness.survivors(witness.CASES))


class Process(unittest.TestCase):
    def invoke(self, command, data=b"", status=0):
        child = subprocess.run([sys.executable, "-I", "-B", str(HERE / "lla.py"), command],
                               input=data, capture_output=True, timeout=8)
        self.assertEqual(status, child.returncode, child.stderr)
        if not status:
            return json.loads(child.stdout)
        self.assertEqual(b"", child.stdout)

    def test_denials(self):
        self.assertEqual(["open", "socket", "directory", "pipe"], self.invoke("probe")["denied"])
        self.invoke("start", status=2)
        for raw in (b"", b"{", b"[]", b"[" * 1200, b"x" * 65537, b"NaN", b'{"a":1,"a":1}'):
            self.invoke("check", raw, 2)

    def test_demo(self):
        demo = self.invoke("demo")
        for mode in ("sketch", "plan", "work", "readiness", "redesign", "exact"):
            raw = json.dumps(example(mode)).encode()
            self.assertEqual(demo[mode], self.invoke(mode if mode in ("sketch", "plan") else "check", raw))


if __name__ == "__main__":
    unittest.main(verbosity=2)
