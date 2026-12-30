"""Archived eligibility and constructed alarm controls. No model, tokenizer or device."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0122")]
from watch123 import native, retry, success, watch
import probe122 as old

EVIDENCE = old.HERE / "evidence"


def scores(slot):
    return old.read(EVIDENCE / f"scores-{slot}.json")


def watching(event):
    return {arm for arm in "AFTRG" if watch(arm, event)}


def follow(winner=old.BLOCK, blocked=()):
    return dict(decision=dict(free=winner, native=winner, choice=winner, blocked=list(blocked)))


def attempts(arm, first, next_event, candidate, retry_event):
    """Symbolic attempt order under the inherited restart rule, without decoding."""
    a = first["decision"]["choice"]
    history = [old.PAGE, old.BLOCK, 2067, 61, 2315, 14]
    if not watch(arm, first) or not old.restart(history + [a], next_event):
        return [a]
    if not success(arm, candidate):
        return [a]
    b = candidate["decision"]["choice"]
    if b == a:
        return [a]
    return [a, b, a] if old.restart(history + [b], retry_event) else [a, b]


class Watch(unittest.TestCase):
    def test_original_whitespace(self):
        for i in range(old.SLOTS):
            record = scores(i)
            for attempt in record["discarded"] + [record]:
                for e in attempt["events"]:
                    before = deepcopy(e)
                    self.assertEqual(watch("F", e), old.whitespace(e))
                    self.assertEqual(watch("R", e), old.whitespace(e))
                    self.assertFalse(watch("A", e))
                    self.assertEqual(e, before)
        for part in ("\n", "\n\n", "\t", "  ", "\u2003", " 458", "\n1"):
            e = dict(decision=dict(reason="legal_survivor", native=14, choice=9),
                     parts={"9": part})
            self.assertEqual(watching(e), set("FTRG") if part.isspace() else set())
            e["decision"]["native"] = 9
            self.assertFalse(watching(e))

    def test_near_including_reference(self):
        for slot in (5, 6, 7, 11, 12, 13):
            q = scores(slot)
            e, = q["events"]
            self.assertIsNone(q["fork"])
            self.assertTrue(native(e))
            self.assertEqual(watching(e), set("TG"))
            out = old.read(EVIDENCE / f"output-{slot}.json")
            self.assertEqual(e["position"], 196)
            self.assertEqual(out["token_ids"][196:198], [201, old.BLOCK])
            # No follow vector here. A BLOCK ID alone cannot certify the alarm.

    def test_native_requires_all_evidence(self):
        e = scores(5)["events"][0]
        for field, wrong in (("reason", "winner_unchanged"), ("free", 202), ("blocked", []),
                             ("blocked", [201,223]), ("native", 14), ("choice", 271),
                             ("rank", 2), ("rank", True)):
            self.assertFalse(watching(dict(e, decision=dict(e["decision"], **{field: wrong}))))
        self.assertFalse(watching(dict(e, displaced=False)))
        for field, wrong in (("223", "  "), ("201", "\n\n"), ("201", "\r"), ("201", None)):
            self.assertFalse(watching(dict(e, parts={**e["parts"], field: wrong})))
        self.assertFalse(watching(dict(e, parts={})))
        self.assertTrue(native(dict(e, decision=dict(e["decision"], blocked=[42,223]))))

    def test_far_fork_and_candidates(self):
        for slot, ranks in ((8, (10,24,44)), (14, (8,23,50))):
            final = scores(slot)
            first, = final["discarded"]
            fork, restart = first["events"]
            self.assertFalse(native(fork))
            self.assertEqual(watching(fork), set("FTRG"))
            self.assertTrue(old.restart(first["ids"], restart))
            second = first["alert"]["candidate"]
            horizontal = scores(slot+1)["events"][0]
            self.assertEqual(second["decision"], final["events"][0]["decision"])
            for name in ("prefix", "raw", "repeat", "page"):
                self.assertEqual(fork[name], horizontal[name])
                self.assertEqual(fork[name], second[name])
            choices = [e["decision"] for e in (fork, second, horizontal)]
            self.assertEqual([d["choice"] for d in choices], [201,271,262])
            self.assertEqual(tuple(d["rank"] for d in choices), ranks)
            self.assertFalse(old.restart(first["ids"][:-1]+[271], final["events"][1]))
            for arm in "FTRG":
                self.assertEqual(success(arm, second), arm in "FT")
                self.assertEqual(success(arm, horizontal), arm in "RG")
                self.assertFalse(success(arm, fork))  # second search retained the first
                self.assertFalse(success(arm, None))
                candidate = second if arm in "FT" else horizontal
                d = candidate["decision"]
                self.assertFalse(success(arm, dict(candidate, decision=dict(d, choice=d["native"]))))

    def test_constructed_alarm_and_fallback(self):
        e = scores(5)["events"][0]
        block, digit = follow(), follow(24896)
        for arm, mode in (("T","second"), ("G","horizontal")):
            self.assertEqual(retry(arm), mode)
            candidate = dict(decision=dict(reason=mode+"_survivor", native=201, choice=262))
            self.assertEqual(attempts(arm, e, block, candidate, digit), [201,262])
            self.assertEqual(attempts(arm, e, block, candidate, block), [201,262,201])
            self.assertEqual(attempts(arm, e, block, e, block), [201])
            self.assertEqual(attempts(arm, e, block, None, block), [201])
            for quiet in (digit, follow(old.PAGE), follow(old.EOS), follow(14073),
                          follow(blocked=(42,))):
                self.assertEqual(attempts(arm, e, quiet, candidate, block), [201])
        self.assertFalse(old.restart([old.PAGE]*4, block))
        self.assertFalse(old.restart([old.PAGE]+[42]*20000, block))
        self.assertFalse(success("A", candidate))
        self.assertEqual(retry("F"), "second")
        self.assertEqual(retry("R"), "horizontal")
        for invalid in ("A", "H"):
            with self.assertRaises(ValueError):
                retry(invalid)
        with self.assertRaises(ValueError):
            watch("X", e)


if __name__ == "__main__":
    unittest.main()
