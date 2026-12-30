"""CPU replay using archived bytes only. No tensor library or tokenizer."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
before = sys.path.copy()
spec = spec_from_file_location("spacing127", HERE / "spacing127.py")
s = module_from_spec(spec)
spec.loader.exec_module(s)
p = sys.modules["probe124"]


def snapshot(out, events, fork=None):
    # Constructed metadata, including a sentinel peak. No memory measurement.
    return dict(stage=0, events=events, calls=len(out["token_ids"])+1, fork=fork, alert=None, peak=1)


def w62():
    # WP-0118 B retained both raw vectors and the necessary piece tables.
    folder = HERE.parent / "WP-0118/evidence"
    out = p.read(folder / "output-2.json")
    events = []
    for old in p.read(folder / "scores-2.json")["events"]:
        j = old["position"]
        h = out["token_ids"][:j]
        lookup = dict(comparison=dict(first=old, candidate=old))
        event = p.instant(h, p.unwrap(old["raw"]), None, bool(events), lookup)
        event.update(follow=bool(events), guard=dict(marker_cum=1, scanned=j, page_len=j-1))
        if any(event[k] != v for k, v in old.items()):
            raise AssertionError("archived w62 event drift")
        events.append(event)
    return out, snapshot(out, events, 864)


class Spacing(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(sys.path, before)
        self.assertIs(s.KEYS, p.KEYS)
        self.assertIs(s.Pieces, p.Pieces)
        self.assertIs(s._verify.__code__, p.verify.__code__)
        self.assertEqual(p.SCHEDULE, [[c, a] for c in p.CASES for a in "GIA"])
        self.assertIsNot(s._verify.__globals__, vars(p))
        self.assertNotIn("torch", sys.modules)
        self.assertNotIn("tokenizers", sys.modules)

    def test_install(self):
        # No conflict, so neither guard needs a score vector. Exercise the
        # prompt observer with the frame and object identity expected by I.
        def guard(x, *args):
            return x

        def _uocr_generate(prompt_ids):
            gen, x = [], object()
            scope[s.KEYS[0]](x, gen, 35, 1024, set())
            scope[s.KEYS[1]](x, gen, 3, p.PAGE, p.EOS, 20000, {})

        remaining = [160]
        tap = s.capture(None, remaining)
        self.assertIs(type(tap), p.Immediate)
        self.assertIs(tap.remaining, remaining)
        scope = dict.fromkeys(s.KEYS, guard)
        with tap.install(scope):
            _uocr_generate([8, 9])
        self.assertEqual(tap.prompt_ids, [8, 9])
        self.assertEqual(tap.snapshot(), dict(stage=0, calls=1, fork=None, events=[], alert=None))
        self.assertEqual(scope, dict.fromkeys(s.KEYS, guard))
        self.assertEqual(remaining, [160])
        tap = s.capture(None, [0], device="cpu")
        with self.assertRaisesRegex(RuntimeError, "event budget"), tap.install(scope):
            for j in range(36):
                h, x = [7]*j, object()
                scope[s.KEYS[0]](x, h, 35, 1024, set())
                scope[s.KEYS[1]](x, h, 3, p.PAGE, p.EOS, 20000, {})
        self.assertEqual(scope, dict.fromkeys(s.KEYS, guard))

    def test_original_I(self):
        # Keep original case names throughout. These are not register trials.
        for slot in (1, 4, 7, 10, 13, 16):
            out = p.read(p.HERE / f"evidence/output-{slot}.json")
            trace = p.read(p.HERE / f"evidence/scores-{slot}.json")
            verdict = p.verify(p.SCHEDULE[slot], out, trace)
            self.assertEqual(verdict["positions"], [] if slot == 13 else [196, 197])
            if slot != 13:
                self.assertEqual(out["token_ids"][196], 262)
                self.assertEqual(trace["events"][0]["comparison"]["first"]["decision"]["choice"], 201)
            with self.assertRaisesRegex(RuntimeError, "scheduled attempts"):
                s.verify(out["case"], out, snapshot(out, trace["events"], trace["fork"]))

    def test_all_register_names(self):
        for index in range(64):
            out = p.read(HERE.parent / f"WP-0113/raw-evidence/output-0-{index}.json")
            case = f"w{index+1:02d}"
            self.assertEqual(out["case"], case)
            trace = snapshot(out, [])
            if case in ("w02", "w23", "w42", "w62"):
                with self.assertRaises(IndexError):  # Original verifier requires a receipt.
                    s.verify(case, out, trace)
            else:
                self.assertEqual(s.verify(case, out, trace),
                                 dict(discarded=0, events=0, positions=[], extra_prefills=0, extra_decode=0))

    def test_w02(self):
        folder = HERE.parent / "WP-0114/evidence"
        out = p.read(folder / "output-w02.json")
        record = p.read(folder / "scores-w02.json")
        event = p.instant(out["token_ids"][:236], p.unwrap(record["vectors"]["before"]), None, False)
        self.assertEqual(event["decision"]["choice"], 17508)
        event.update(follow=False, guard=record["target"]["state"])
        self.assertEqual(s.verify("w02", out, snapshot(out, [event]))["positions"], [236])

    def test_w62(self):
        out, trace = w62()
        original = deepcopy((out, trace))
        event = trace["events"][0]
        self.assertEqual(event["decision"]["choice"], 262)
        self.assertEqual(event["comparison"]["candidate"]["decision"]["choice"], 262)
        self.assertEqual(event["decision"]["reason"], "legal_survivor")
        self.assertEqual(s.verify("w62", out, trace),
                         dict(discarded=0, events=2, positions=[864, 865], extra_prefills=0, extra_decode=0))
        self.assertEqual((out, trace), original)

    def test_rejections(self):
        out, trace = w62()
        for case in ("w00", "w1", "w65", "W62", "prior"):
            with self.assertRaisesRegex(RuntimeError, "scheduled attempts"):
                s.verify(case, dict(out, case=case), trace)
        with self.assertRaisesRegex(RuntimeError, "single pass"):
            s.verify("w61", out, trace)
        for change in (dict(peak=0), dict(peak=True), dict(peak=12*2**30+1), dict(stage=1),
                       dict(arm="G"), dict(discarded=[]), dict(alert={}), dict(calls=1),
                       dict(fork=None), dict(events=trace["events"]*2)):
            with self.subTest(keys=list(change)), self.assertRaises(RuntimeError):
                s.verify("w62", out, dict(trace, **change))
        for key in ("issued", "prefix", "comparison"):
            bad = deepcopy(trace)
            if key == "comparison":
                bad["events"][0][key]["candidate"]["issued"] = "changed"
            else:
                bad["events"][0][key] = "changed"
            with self.assertRaises((RuntimeError, KeyError)):
                s.verify("w62", out, bad)
        out["token_ids"][864] = 223
        with self.assertRaisesRegex(RuntimeError, "emission"):
            s.verify("w62", out, trace)


if __name__ == "__main__":
    unittest.main(verbosity=2)
