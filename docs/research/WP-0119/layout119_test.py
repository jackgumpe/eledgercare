"""CPU-only controls, including the real WP-0118 native Maple merger."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0118"
sys.path[:0] = [str(HERE), str(OLD), str(HERE.parent / "WP-0115")]
import layout119 as layout
import layout118 as earlier
import recovery115 as strict


def fields(row, split=False):
    lines = row["lines"]
    groups = [[s] for s in lines] if split else [lines[:1], lines[1:3], lines[3:5], lines[5:]]
    return [dict(text=" ".join(s[0] for s in g), flagged=False, bbox=layout.reference(g))
            for g in groups]


def as_raw(spans):
    pieces = ["<PAGE>"]
    for index, span in enumerate(spans):
        tag = "text" if index else "title<LEVEL1>"
        grid = [round(c*999/d) for c,d in zip(span["bbox"], (792,1224)*2, strict=True)]
        pieces.append(f"<BLOCK>{tag}{grid}<FORK>{span['text']}\n")
    return "".join(pieces)


def parse(raw):
    return strict.reader.visible_page(raw, (792, 1224))["spans"]


class WiderPair(unittest.TestCase):
    def setUp(self):
        self.pdf, self.pages = layout.material()

    def test_reference_identity_and_only_planned_changes(self):
        self.assertEqual(layout.material(), (self.pdf, self.pages))
        old = json.loads((OLD / "truth.json").read_bytes())
        self.assertEqual(earlier.material(), ((OLD / "pair.pdf").read_bytes(), old))
        self.assertEqual(len(self.pages), 6)
        for n, (row, expected) in enumerate(zip(self.pages, old, strict=True), 1):
            self.assertEqual(row["page"], n)
            for line, change in zip(expected["lines"], (0,0,0,50,50,100), strict=True):
                line[3] += change
            self.assertEqual(row, expected)
            self.assertEqual(row["lines"][1][3], 126 if n in (2,5) else 96)
            self.assertEqual([s[3] for s in row["lines"][3:]],
                             [406,426,526] if n == 5 else [226,246,526])
            for line in row["lines"]:
                self.assertEqual(layout.reference([line]), earlier.reference([line]))
        for a, b in zip(self.pages[:3], self.pages[3:], strict=True):
            for j, (u, v) in enumerate(zip(a["lines"], b["lines"], strict=True)):
                self.assertEqual(u[:3], v[:3])
                self.assertEqual(v[3]-u[3], 180 if b["page"] == 5 and j in (3,4) else 0)
        self.assertEqual(layout.TOLERANCE, (8,8,17,8))

    def test_pdf_commands(self):
        streams = re.findall(rb"\nstream\n(.*?)endstream", self.pdf, re.S)
        self.assertEqual((streams[0], streams[2]), (streams[3], streams[5]))
        self.assertNotEqual(streams[1], streams[4])
        for stream, page in zip(streams, self.pages, strict=True):
            end = 0
            for command, line in zip(stream.decode("ascii").splitlines(), page["lines"], strict=True):
                text, size, x, y = line
                face = "H" if size == 22 else "F"
                self.assertEqual(command, f"BT /{face} {size} Tf {x} {1224-y} Td ({text}) Tj ET")
                l,t,r,b = layout.reference([line])
                self.assertTrue(0 < l < r < 792 and end < t < b < 1224)
                end = b
        print("PDF SHA-256", sha256(self.pdf).hexdigest())

    def test_actual_native_merger(self):
        data = (OLD / "evidence/output-3.json").read_bytes()
        self.assertEqual(sha256(data).hexdigest(),
                         "566807437bf46190e5d4f3eca31f559945db54004f60a0630b24ced355afb013")
        page = json.loads(data)["parsed"][1]
        self.assertEqual(page["source_page"], 2)
        old = json.loads((OLD / "truth.json").read_bytes())[1]
        self.assertTrue(strict.page_score(old, page["raw"])["ok"])
        spans = parse(page["raw"])
        self.assertEqual(len(spans), 3)
        self.assertEqual(strict.codes(spans[1]["text"]), ["701", "703"])
        # Test the unmodified return against its own printed reference first.
        # Then isolate the missing row boundary on the wider nominal layout.
        wide = self.pages[1]
        a,b,c,d = fields(wide)
        merged = dict(spans[1], bbox=[b["bbox"][0], b["bbox"][1],
                                      max(b["bbox"][2], c["bbox"][2]), c["bbox"][3]])
        for row, obs in ((old, spans), (wide, [a, merged, d])):
            q = layout.assess(row, obs)
            self.assertTrue(q["text_exact"] and q["tops_increasing"] and q["boxes_valid"])
            self.assertFalse(q["ok"] or q["registered"])
            self.assertEqual(q["following_band"], "unmatched")
            self.assertEqual([r["ok"] for r in q["rows"]], [True,False,False,True])

    def test_combined_and_split_with_strict_reader(self):
        for split in (False, True):
            for start in (0,3):
                scores = []
                for row in self.pages[start:start+3]:
                    raw = as_raw(fields(row, split))
                    scores.append(strict.page_score(row, raw))
                    self.assertTrue(scores[-1]["ok"])
                    spans = parse(raw)
                    q = layout.assess(row, spans)
                    self.assertTrue(q["ok"])
                    self.assertEqual(q["following_band"], "moved" if row["page"] == 5 else "aligned")
                    self.assertEqual(len(q["rows"][2]["parts"]), 2 if split else 0)
                    previous = earlier.assess(row, spans)
                    previous["following_band"] = q["following_band"]
                    self.assertEqual(q, previous)
                both = [start+1,start+2]
                self.assertEqual(strict.duplicate_pairs(scores),
                                 {"701": dict(expected_pages=both, retained_pages=both)})

    def test_copied_top_without_moving_other_edges(self):
        # The same earlier Cedar top is correct on aligned Maple, stale on moved Maple.
        for index, accept in ((1,True),(4,False)):
            page = self.pages[index]
            obs = fields(page)
            obs[2]["bbox"][1] = fields(self.pages[index-1])[2]["bbox"][1]
            raw = as_raw(obs)
            self.assertTrue(strict.page_score(page, raw)["ok"])
            q = layout.assess(page, parse(raw))
            self.assertEqual(q["ok"], accept)
            self.assertEqual(q["following_band"], "aligned")
            self.assertEqual(q["rows"][2]["ok"], accept)
        for target, source, band in ((4,1,"aligned"),(1,4,"moved")):
            q = layout.assess(self.pages[target], fields(self.pages[source]))
            self.assertFalse(q["ok"])
            self.assertTrue(q["text_exact"] and q["tops_increasing"] and q["boxes_valid"])
            self.assertEqual(q["following_band"], band)
            self.assertEqual(abs(q["rows"][2]["delta_pt"][1]), 180)

    def test_all_four_edge_boundaries(self):
        for n, top, band in ((2,212.4,"aligned"),(5,392.4,"moved")):
            row = self.pages[n-1]
            self.assertEqual(layout.reference(row["lines"][3:5])[1], top)
            for edge, limit in enumerate((8,8,17,8)):
                for sign in (-1,1):
                    for delta, ok in ((1.225, True), (limit, True), (limit+0.001, False)):
                        obs = fields(row)
                        obs[2]["bbox"][edge] += sign*delta
                        saved = deepcopy((row, obs))
                        q = layout.assess(row, obs)
                        self.assertEqual(q["ok"], ok)
                        self.assertEqual(q["following_band"], "other" if edge==1 and not ok else band)
                        self.assertEqual(q["rows"][2]["delta_pt"][edge], sign*delta)
                        self.assertEqual((row, obs), saved)
                        self.assertEqual(json.loads(json.dumps(q, allow_nan=False)), q)

    def test_break_split_line_without_moving_envelope(self):
        row = self.pages[4]
        obs = fields(row, True)
        obs[3]["bbox"][3] += 9
        q = layout.assess(row, obs)
        self.assertEqual(q["rows"][2]["delta_pt"], [0]*4)
        self.assertFalse(q["ok"] or q["rows"][2]["parts"][0]["ok"])
        a,b,c,d = fields(row)
        for bad in ([], [a,b,b,d], [a,c,b,d], [a,b,d], [a,b,dict(c, bbox=None),d]):
            self.assertFalse(layout.assess(row, bad)["ok"])


if __name__ == "__main__":
    unittest.main()
