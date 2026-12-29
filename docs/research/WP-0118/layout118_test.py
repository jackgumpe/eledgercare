"""CPU controls using the real strict reader. No generated OCR or rendering."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0115")]
import layout118 as layout
import recovery115 as prior


def spans(page, split=False):
    lines = page["lines"]
    groups = [[line] for line in lines] if split else [lines[:1], lines[1:3], lines[3:5], lines[5:]]
    return [dict(text=" ".join(line[0] for line in g), bbox=layout.reference(g), flagged=False)
            for g in groups]


def raw(page, split=False):
    parts = ["<PAGE>"]
    for i, item in enumerate(spans(page, split)):
        tag = "text" if i else "title<LEVEL1>"
        grid = [round(v*999/s) for v, s in zip(item["bbox"], [792, 1224]*2, strict=True)]
        parts.append(f"<BLOCK>{tag}{grid}<FORK>{item['text']}\n")
    return "".join(parts)


class Layout(unittest.TestCase):
    def setUp(self):
        self.pdf, self.pages = layout.material()

    def test_pairs_and_orders(self):
        self.assertEqual(layout.material(), (self.pdf, self.pages))
        self.assertEqual([p["page"] for p in self.pages], list(range(1, 7)))
        self.assertEqual([p["case"] for p in self.pages], ["aligned"]*3 + ["moved"]*3)
        for a, b in zip(self.pages[:3], self.pages[3:], strict=True):
            self.assertEqual(a["label"], b["label"])
            for i, (x, y) in enumerate(zip(a["lines"], b["lines"], strict=True)):
                self.assertEqual(x[:3], y[:3])
                self.assertEqual(y[3]-x[3], 180 if a["page"] == 2 and i in (3, 4) else 0)
        truth = json.loads((HERE.parent / "WP-0113/truth.json").read_bytes())
        repeated = [line[0] for line in truth[185]["lines"][1:3]]
        self.assertTrue(repeated[0].startswith("Order 701 "))
        for n in (1, 2, 4, 5):
            self.assertEqual([l[0] for l in self.pages[n-1]["lines"][1:3]], repeated)
        self.assertEqual([p["lines"][1][3] for p in self.pages], [96,126,96]*2)
        self.assertEqual([p["lines"][3][3] for p in self.pages], [176]*4 + [356,176])

    def test_printed_streams(self):
        streams = re.findall(rb"\nstream\n(.*?)endstream", self.pdf, re.S)
        self.assertEqual(len(streams), 6)
        self.assertEqual((streams[0], streams[2]), (streams[3], streams[5]))
        self.assertNotEqual(streams[1], streams[4])
        for stream, p in zip(streams, self.pages, strict=True):
            self.assertEqual((p["width"], p["height"], len(p["lines"])), (792, 1224, 6))
            bottom = 0
            for line, command in zip(p["lines"], stream.decode("ascii").splitlines(), strict=True):
                text, size, x, y = line
                face = "H" if size == 22 else "F"
                self.assertEqual(command, f"BT /{face} {size} Tf {x} {1224-y} Td ({text}) Tj ET")
                l, t, r, b = layout.reference([line])
                self.assertTrue(0 < l < r < 792 and bottom < t < b < 1224)
                bottom = b
        print("PDF SHA-256", sha256(self.pdf).hexdigest())

    def test_strict_projection_and_occurrences(self):
        for split in (False, True):
            for start in (0, 3):
                scores = []
                for page in self.pages[start:start+3]:
                    payload = raw(page, split)
                    score = prior.page_score(page, payload)
                    self.assertTrue(score["ok"])
                    self.assertEqual(len(score["lines"]["observed"]), 6)
                    self.assertEqual(len(score["ids"]["observed"]), 2)
                    scores.append(score)
                    observed = prior.reader.visible_page(payload, (792, 1224))["spans"]
                    q = layout.assess(page, observed)
                    self.assertTrue(q["ok"])
                    self.assertEqual(q["following_band"], "moved" if page["page"] == 5 else "aligned")
                    self.assertEqual(len(q["rows"][1]["parts"]), 2 if split else 0)
                locations = [start+1, start+2]
                self.assertEqual(prior.duplicate_pairs(scores),
                                 {"701": dict(expected_pages=locations, retained_pages=locations)})

    def test_valid_wrong_placement_both_directions(self):
        for target, source, band in ((5, 2, "aligned"), (2, 5, "moved")):
            page = self.pages[target-1]
            payload = raw(self.pages[source-1])
            self.assertTrue(prior.page_score(page, payload)["ok"])
            observed = prior.reader.visible_page(payload, (792, 1224))["spans"]
            q = layout.assess(page, observed)
            self.assertTrue(q["text_exact"] and q["tops_increasing"] and q["boxes_valid"])
            self.assertFalse(q["ok"] or q["registered"])
            self.assertEqual(q["following_band"], band)
            self.assertGreater(abs(q["rows"][2]["delta_pt"][1]), 179)

    def test_tolerances_and_input_integrity(self):
        page = self.pages[4]
        self.assertEqual(layout.reference(page["lines"][3:5])[1::2], [342.4, 379.4])
        for dy, accept in ((1.225, True), (8, True), (-8, True), (8.001, False), (-8.001, False)):
            observed = spans(page)
            for edge in (1, 3):
                observed[2]["bbox"][edge] += dy
            saved = deepcopy((page, observed))
            q = layout.assess(page, observed)
            self.assertEqual(saved, (page, observed))
            self.assertEqual(q["ok"], accept)
            self.assertEqual(q["rows"][2]["delta_pt"], [0, dy, 0, dy])
            self.assertEqual(json.loads(json.dumps(q, allow_nan=False)), q)
        for edge in (0, 2):
            observed = spans(page)
            observed[1]["bbox"][edge] += 25
            self.assertFalse(layout.assess(page, observed)["ok"])

    def test_hidden_split_error_and_box_order(self):
        page = self.pages[0]
        observed = spans(page, True)
        observed[1]["bbox"][3] += 15  # unchanged overall envelope
        q = layout.assess(page, observed)
        self.assertEqual(q["rows"][1]["delta_pt"], [0]*4)
        self.assertFalse(q["ok"])
        observed = spans(page)
        observed[1]["bbox"], observed[2]["bbox"] = observed[2]["bbox"], observed[1]["bbox"]
        q = layout.assess(page, observed)
        self.assertTrue(q["text_exact"] and q["boxes_valid"])
        self.assertFalse(q["ok"] or q["tops_increasing"])

    def test_missing_duplicate_merged_and_permuted(self):
        page = self.pages[1]
        a, b, c, d = spans(page)
        merged = dict(text=b["text"]+" "+c["text"], bbox=[48,110,560,202])
        for observed in ([], [a,b,d], [a,b,b,d], [a,b,c,c,d], [a,c,b,d], [a,merged,d]):
            self.assertFalse(layout.assess(page, observed)["ok"])
        self.assertTrue(layout.assess(page, [a,merged,d])["text_exact"])

    def test_invalid_geometry(self):
        page = self.pages[2]
        for box in ([0,0,1,0], [-1,1,2,3], [1,2,793,4], [1,2,3,None], [float("nan")], None,
                    [True,1,3,4], [float("inf"),1,3,4], [float("nan"),1,3,4]):
            observed = spans(page)
            observed[1]["bbox"] = box
            q = layout.assess(page, observed)
            self.assertFalse(q["ok"] or q["boxes_valid"])
            json.dumps(q, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
