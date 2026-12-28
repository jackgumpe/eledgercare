"""Synthetic intervals over the frozen 16 stock identities. Standard library only."""

import ast
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clocks111 as c

SECOND = 10**9


def fixture(dense=(100,) * 6, other=(100,) * 6, gap=0):
    """Durations in ns. Include an optional gap before each window and after the last."""
    docs = []
    t = 0
    for i, arm in enumerate(("stock", "current", "all", "all", "current", "stock")):
        start = t
        windows = []
        for case in c.CASES:
            t += gap
            duration = dense[i] if case == "w02" else other[i]
            windows.append(dict(case=case, start_ns=t, end_ns=t + duration,
                                tokens=c.N[case], output=c.OUTPUTS[case]))
            t += duration
        t += gap
        docs.append(dict(arm=arm, start_ns=start, end_ns=t, windows=windows, joined=c.JOIN_HASH))
    return docs


class Timing(unittest.TestCase):
    def test_pins(self):
        stock = (HERE.parent / "WP-0086/evidence/document-0.json").read_bytes()
        self.assertEqual(hashlib.sha256(stock).hexdigest(), c.JOIN_HASH)
        self.assertEqual(c.CASES, tuple(f"w{i:02d}" for i in range(1, 17)))
        self.assertEqual([c.OUTPUTS[k] for k in c.CASES], json.loads(stock)["outputs"])
        program = ast.parse((HERE.parent / "WP-0092/experiment.py").read_text())
        node = next(n for n in program.body if isinstance(n, ast.Assign)
                    and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "N")
        lengths = ast.literal_eval(node.value.args[0].args[1])
        self.assertEqual(c.N, dict(zip(c.CASES, lengths, strict=True)))
        self.assertEqual(sum(c.N.values()), 6105)
        with patch.object(Path, "read_bytes", return_value=stock + b" "), self.assertRaises(ValueError):
            c._reference()

    def test_neutral(self):
        result = c.verify(fixture())
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(set(result["arms"]), {"stock", "current", "all"})
        self.assertEqual(set(result["comparisons"]), {"all_vs_stock", "current_vs_stock", "all_vs_current"})
        for table in result["comparisons"].values():
            self.assertEqual(set(table), {"total", "dense", "other", *c.CASES})
            for row in table.values():
                self.assertEqual(row, dict(delta_ns=[0, 0], mean_delta_ns=0, span_ns=0,
                                           reduction_pct=0, outcome="unresolved"))

    def test_units_order_and_gaps(self):
        data = fixture(dense=[n * SECOND for n in (9, 5, 3, 2, 4, 7)],
                       other=[SECOND] * 6, gap=SECOND)
        result = c.verify(data)
        stock = result["arms"]["stock"]
        self.assertEqual(stock["total"], dict(elapsed_ns=[41 * SECOND, 39 * SECOND],
                         mean_ns=40 * SECOND, span_ns=2 * SECOND, mean_s=40,
                         seconds_per_page=40 / 48, pages_per_minute=72))
        self.assertEqual(stock["w02"], stock["dense"])
        self.assertEqual(stock["dense"]["pages_per_minute"], 22.5)
        self.assertEqual(stock["other"]["mean_s"], 15)
        self.assertEqual(stock["other"]["seconds_per_page"], 1 / 3)
        self.assertEqual(stock["w16"]["pages_per_minute"], 180)
        tests = result["comparisons"]
        self.assertEqual(tests["all_vs_stock"]["total"],
                         dict(delta_ns=[6 * SECOND, 5 * SECOND], mean_delta_ns=5.5 * SECOND,
                              span_ns=2 * SECOND, reduction_pct=13.75, outcome="faster"))
        self.assertEqual(tests["current_vs_stock"]["dense"]["delta_ns"], [4 * SECOND, 3 * SECOND])
        self.assertEqual(tests["all_vs_current"]["w02"]["delta_ns"], [2 * SECOND] * 2)
        self.assertEqual(tests["all_vs_stock"]["other"]["outcome"], "unresolved")

    def test_strict_decisions(self):
        for pair, outcome in (((99, 97), "unresolved"), ((98, 97), "faster"),
                              ((101, 103), "unresolved"), ((102, 103), "slower"),
                              ((99, 101), "unresolved"), ((100, 99), "unresolved")):
            with self.subTest(pair=pair):
                values = [100, 100, *pair, 100, 100]
                tables = c.verify(fixture(values, values))["comparisons"]["all_vs_stock"]
                for metric in tables.values():
                    self.assertEqual(metric["outcome"], outcome)
        # A larger control span can veto an apparent win. Half-ns margins count.
        table = c.verify(fixture([100, 100, 99, 99, 100, 102]))["comparisons"]
        self.assertEqual(table["all_vs_stock"]["dense"]["outcome"], "unresolved")
        row = c.verify(fixture([100, 100, 99, 98, 100, 100]))["comparisons"]["all_vs_stock"]["dense"]
        self.assertEqual((row["mean_delta_ns"], row["outcome"]), (1.5, "faster"))

    def test_document_rejections(self):
        docs = fixture()
        for wrong in (None, tuple(docs), docs[:-1], docs + docs[:1], docs[1:] + docs[:1]):
            with self.assertRaises(ValueError):
                c.verify(wrong)
        for change in (dict(arm="all"), dict(extra=1), dict(joined="0" * 64),
                       dict(start_ns=-1), dict(start_ns=False), dict(end_ns=1600.0),
                       dict(end_ns=0), dict(end_ns=1599), dict(windows=docs[0]["windows"][1:]),
                       dict(windows=tuple(docs[0]["windows"]))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.verify([dict(docs[0], **change)] + docs[1:])
        docs[1]["start_ns"] -= 1
        with self.assertRaises(ValueError):
            c.verify(docs)

    def test_window_rejections(self):
        for change in (dict(extra=1), dict(case="w01"), dict(tokens=2878.0), dict(tokens=2879),
                       dict(output=c.OUTPUTS["w01"]), dict(output="f" * 64), dict(start_ns=99),
                       dict(end_ns=100), dict(end_ns=201), dict(start_ns=100.0)):
            docs = fixture()
            docs[-1]["windows"][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.verify(docs)
        docs = fixture()
        docs[0]["windows"][0]["start_ns"] = -1
        with self.assertRaises(ValueError):
            c.verify(docs)
        docs = fixture()
        del docs[4]["windows"][15]["output"]
        with self.assertRaises(ValueError):
            c.verify(docs)


if __name__ == "__main__":
    unittest.main()
