"""In-memory source, geometry and negative controls for all twelve pages."""
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0015/astra")]
import layout122 as layout
from formats import BLOCK


def projected(row, split=False):
    lines = row["lines"]
    groups = [[s] for s in lines] if split else [lines[:1], lines[1:3], lines[3:5], lines[5:]]
    spans = []
    for group in groups:
        dims = (792, 1224)*2
        grid = [round(c*999/d) for c, d in zip(layout.reference(group), dims, strict=True)]
        spans.append(dict(text=" ".join(line[0] for line in group),
                          bbox=[round(c*d/999, 3) for c, d in zip(grid, dims, strict=True)]))
    return spans


class NewlineCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pdf, cls.rows = layout.material()

    def test_truth_and_positions(self):
        self.assertEqual(layout.material(), (self.pdf, self.rows))
        self.assertEqual(layout.CASES, ("near", "far", "inset_near", "inset_far"))
        self.assertEqual(len(self.rows), 12)
        for old in ("WP-0118", "WP-0119"):
            prior = json.loads((HERE.parent / old / "truth.json").read_bytes())
            for i, row in enumerate(self.rows):
                case, page = divmod(i, 3)
                original = prior[page]
                lines = [line[:] for line in original["lines"]]
                x = 108 if case >= 2 else 48
                y = 576 if case % 2 and page == 1 else 276
                lines[3][2:], lines[4][2:] = [x, y], [x, y+20]
                lines[5][3] = 696
                self.assertEqual(row, dict(original, page=i+1, case=layout.CASES[case], lines=lines))
                self.assertTrue(all(lines != p["lines"] for p in prior))
        for base in range(0, 12, 3):
            self.assertEqual(self.rows[base]["lines"][1][0], self.rows[base+1]["lines"][1][0])
            self.assertEqual(self.rows[base]["lines"][2][0], self.rows[base+1]["lines"][2][0])

    def test_pdf_matches_truth(self):
        self.assertEqual(self.pdf.count(b"/MediaBox [0 0 792 1224]"), 12)
        streams = re.findall(rb"\nstream\n(.*?)endstream", self.pdf, re.S)
        self.assertEqual(len(set(streams)), 8)
        for i in (0, 2, 6, 8):
            self.assertEqual(streams[i], streams[i+3])
        for stream, row in zip(streams, self.rows, strict=True):
            bottom = 0
            for cmd, line in zip(stream.decode("ascii").splitlines(), row["lines"], strict=True):
                text, size, x, y = line
                face = "H" if size == 22 else "F"
                self.assertEqual(cmd, f"BT /{face} {size} Tf {x} {1224-y} Td ({text}) Tj ET")
                l, t, r, b = layout.reference([line])
                self.assertTrue(0 < l < r < 792 and bottom < t < b < 1224)
                bottom = b

    def test_registration_and_stale_copies(self):
        for i, row in enumerate(self.rows):
            for split in (False, True):
                result = layout.assess(row, projected(row, split))
                self.assertTrue(result["ok"])
                self.assertEqual(result["following_band"], "other")
            # Same text in a different column, and on Maple also a different baseline.
            others = [(i+6) % 12]
            if row["label"] == "Maple":
                others.append(i-3 if (i//3) % 2 else i+3)
            for j in others:
                result = layout.assess(row, projected(self.rows[j]))
                self.assertTrue(result["text_exact"] and result["tops_increasing"])
                self.assertFalse(result["ok"])
            spans = projected(row)
            spans[1]["text"] += " " + spans.pop(2)["text"]
            merged = layout.assess(row, spans)
            self.assertTrue(merged["text_exact"])
            self.assertFalse(merged["ok"])

    def test_top_bands_and_separator(self):
        for i, lo, hi in ((1, 208, 220), (4, 453, 465), (7, 208, 220), (10, 453, 465)):
            row = self.rows[i]
            spans = projected(row)
            accepted = []
            for top in range(999):
                spans[2]["bbox"][1] = round(1224*top/999, 3)
                if layout.assess(row, spans)["ok"]:
                    accepted.append(top)
            self.assertEqual(accepted, list(range(lo, hi+1)))
        for sep in ("\n", "  "):
            self.assertIsNotNone(BLOCK.fullmatch(f"<BLOCK>text[61,{sep}214,606,244]<FORK>"))
        self.assertIsNone(BLOCK.fullmatch("<BLOCK>text[61,\n<BLOCK>text[61,214,606,244]<FORK>"))


if __name__ == "__main__":
    unittest.main()
