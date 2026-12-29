"""Generated page and OCR records only. Run with python3 -I -B quality113_test.py."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quality113 import accuracy


def records():
    """A small vocabulary with 444 occurrences and 429 distinct order codes."""
    pages, truth = [], []
    code = 100
    for i in range(192):
        w, pos = divmod(i, 3)
        dense = w+1 in (2, 23, 42, 62)
        label = "QA" + chr(97+i//26) + chr(97+i%26)
        ids = list(range(code, code + (22 if dense else 1)))
        code += len(ids)
        if dense and pos == 0:
            ids[1] = ids[0]
        elif dense and pos == 1:
            ids[0] = ids[0] - 20  # third order from the previous page
        elif pos == 0 and w in (3, 16, 19, 32, 35, 48, 51):
            ids[0] -= 1
        sentences = [f"Delivery {label}", *(f"Order {n} opened." for n in ids), f"End {label}"]
        lines = [[s, 12, 20, 20 + j*20] for j, s in enumerate(sentences)]
        truth.append(dict(page=i+1, case=f"w{w+1:02d}", label=label, width=612, height=792, lines=lines))
        pages.append(dict(source_page=i+1, output=dict(text=" ".join(sentences), spans=[])))
    return dict(outputs=[f"{i:064x}" for i in range(64)], pages=pages), truth


class Score(unittest.TestCase):
    def setUp(self):
        self.doc, self.truth = records()
        self.out = [p["output"] for p in self.doc["pages"]]

    def score(self):
        return accuracy(self.doc, self.truth)

    def test_exact_and_pure(self):
        self.out[0].update(spans=[dict(text=self.out[0]["text"], bbox=[0, 0, 100, 100], flagged=False)],
                           tables=[])
        before = deepcopy((self.doc, self.truth))
        q = self.score()
        self.assertEqual(before, (self.doc, self.truth))
        self.assertEqual(json.loads(json.dumps(q, allow_nan=False)), q)
        self.assertEqual((q["words"], q["observed"], q["edits"], q["word_error_pct"]), (2100, 2100, 0, 0))
        self.assertTrue(q["all_identified"])
        for key in ("page_count", "exact_pages", "literal_pages", "anchor_pages", "ids_in_order_pages"):
            self.assertEqual(q[key], 192)
        self.assertEqual([r["expected_ids"] for r in q["quarters"]], [111]*4)
        for batch, n, ids in (("dense", 12, 264), ("expanded", 24, 24), ("ordinary", 156, 156)):
            r = q["density"][batch]
            self.assertEqual((r["page_count"], r["expected_ids"]), (n, ids))
        self.assertEqual((q["matched_ids"], q["repeated_expected_ids"], len(q["occurrences"])), (444, 30, 429))
        for k, n in (("within_page", 4), ("across_pages", 4), ("across_windows", 7)):
            rep = q["repetition"][k]
            self.assertEqual((len(rep["ids"]), rep["actual_ids"], rep["missing_ids"]), (n, 2*n, 0))

    def test_repeated_drops_once_per_location(self):
        for i in (3, 4, 9):
            line = self.truth[i]["lines"][1][0]
            self.out[i]["text"] = self.out[i]["text"].replace(line, "", 1)
        q = self.score()
        self.assertEqual(q["mismatch_pages"], [4, 5, 10])
        self.assertEqual((q["edits"], q["matched_ids"], q["missing_ids"], q["extra_ids"]), (9, 441, 3, 0))
        self.assertEqual(q["repeated_missing_ids"], 3)
        self.assertEqual(q["quarters"][0]["missing_ids"], 3)
        self.assertEqual(q["occurrences"]["103"]["expected"], [4, 4])
        self.assertEqual(q["occurrences"]["103"]["missing"], [4])
        self.assertEqual(q["occurrences"]["105"]["missing"], [5])
        for bucket in q["repetition"].values():
            self.assertEqual(bucket["missing_ids"], 1)

    def test_move_across_quarters(self):
        line = self.truth[48]["lines"][1][0]
        self.out[48]["text"] = self.out[48]["text"].replace(line, "")
        self.out[47]["text"] += " " + line
        q = self.score()
        self.assertEqual((q["global_missing_ids"], q["global_extra_ids"]), (0, 0))
        self.assertEqual((q["repeated_missing_ids"], q["repeated_extra_ids"]), (1, 1))
        self.assertEqual((q["quarters"][0]["extra_ids"], q["quarters"][1]["missing_ids"]), (1, 1))
        self.assertEqual(q["repetition"]["across_windows"]["extra_ids"], 1)

    def test_order_and_page_swaps(self):
        for i, old, new in ((0, "100", "101"), (1, "101", "100")):
            self.out[i]["text"] = self.out[i]["text"].replace(old, new)
        a, b = [line[0] for line in self.truth[3]["lines"][3:5]]
        self.out[3]["text"] = self.out[3]["text"].replace(a+" "+b, b+" "+a)
        q = self.score()
        self.assertEqual((q["ids_in_order_pages"], q["missing_ids"], q["extra_ids"]), (189, 2, 2))
        self.assertEqual((q["global_missing_ids"], q["global_extra_ids"]), (0, 0))
        self.assertEqual(q["pages"][3]["missing_ids"], [])
        self.assertEqual(q["pages"][3]["extra_ids"], [])

    def test_lexical_boundaries(self):
        self.out[0]["text"] = self.out[0]["text"].replace("Order 100", "ORDER...#100!")
        self.out[1]["text"] = self.out[1]["text"].replace(" ", " \n ")
        self.out[2]["text"] = self.out[2]["text"].replace("102 opened.", "102...closed!")
        q = self.score()
        self.assertEqual((q["literal_pages"], q["exact_pages"], q["edits"]), (190, 191, 1))
        self.assertEqual(q["ids_in_order_pages"], 192)
        self.assertEqual(q["mismatch_pages"], [1, 3])
        self.assertEqual(q["pages"][0]["first_difference"]["offset"], 15)
        self.assertAlmostEqual(q["word_error_pct"], 100/2100)

    def test_invented_numbers_and_missing_words(self):
        self.out[0]["text"] = self.out[0]["text"].replace("Order 100 opened.", "Order100! 10,007...007")
        q = self.score()
        self.assertEqual(q["pages"][0]["missing_ids"], ["100"])
        self.assertEqual(q["pages"][0]["extra_ids"], ["10", "007", "007"])
        self.assertEqual((q["missing_ids"], q["extra_ids"], q["edits"]), (1, 3, 4))
        self.assertEqual(q["occurrences"]["007"]["extra"], [1, 1])

    def test_empty_ocr_and_foreign_anchor(self):
        self.out[0]["text"] = ""
        self.out[1]["text"] += " " + self.truth[0]["label"]
        q = self.score()
        self.assertFalse(q["all_identified"])
        self.assertEqual((q["anchor_pages"], q["missing_ids"], q["edits"]), (190, 1, 8))
        self.assertEqual(q["pages"][1]["anchors"], ["qaaa", "qaab"])

    def test_malformed_records(self):
        for corrupt in (
            lambda d, t: d["outputs"].pop(),
            lambda d, t: d["outputs"].__setitem__(0, "G"*64),
            lambda d, t: d["pages"].reverse(),
            lambda d, t: d["pages"][0].update(source_page=True),
            lambda d, t: d["pages"][0]["output"].update(text=None),
            lambda d, t: d["pages"][0]["output"].update(spans=[{}]),
            lambda d, t: t.pop(),
            lambda d, t: t[0].update(case="w02"),
            lambda d, t: t[0].update(label=t[1]["label"]),
            lambda d, t: t[0]["lines"][1].pop(),
            lambda d, t: t[0]["lines"][1].__setitem__(2, float("nan")),
            lambda d, t: t[0]["lines"][1].__setitem__(0, "Order 1000."),
            lambda d, t: t[3]["lines"][1].__setitem__(0, "Order 103 changed."),
        ):
            with self.subTest(line=corrupt.__code__.co_firstlineno):
                d, t = records()
                corrupt(d, t)
                with self.assertRaises(ValueError):
                    accuracy(d, t)


if __name__ == "__main__":
    unittest.main()
