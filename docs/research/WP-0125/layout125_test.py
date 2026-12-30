"""Check PDF streams, matched pairs and constructed predictions with the strict reader."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
PREVIOUS = (HERE.parent / "WP-0122", HERE.parent / "WP-0124")
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0115")]
import layout125 as layout
import recovery115 as prior


def streams(pdf):
    return re.findall(rb"\nstream\n(.*?)endstream", pdf, re.S)


def raw(row, split=False, separator=" "):
    """Represent each order as a single block or two complete line blocks."""
    lines = row["lines"]
    groups = [[s] for s in lines] if split else [lines[:1], lines[1:3], lines[3:5], lines[5:]]
    parts = ["<PAGE>"]
    for group in groups:
        tag = "title<LEVEL1>" if group[0] == lines[0] else "text"
        grid = [round(v*999/d) for v, d in zip(layout.reference(group), (792, 1224)*2, strict=True)]
        box = str(grid)
        if group[0] == lines[3]:
            box = box.replace(", ", "," + separator, 1)
        text = " ".join(line[0] for line in group)
        parts.append(f"<BLOCK>{tag}{box}<FORK>{text}\n")
    return "".join(parts)


def spans(payload):
    return prior.reader.visible_page(payload, (792, 1224))["spans"]


class Placements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pdf, cls.rows = layout.material()
        cls.old = [row for folder in PREVIOUS
                   for row in json.loads((folder / "truth.json").read_bytes())]

    def test_plan_and_text(self):
        self.assertEqual(layout.material(), (self.pdf, self.rows))
        self.assertEqual(layout.CASES, ("near", "far", "inset_near", "inset_far", "offset"))
        self.assertEqual(len(self.rows), 15)
        self.assertEqual(len(self.old), 27)
        # Derive each expected row independently from the first archived triplet.
        for i, row in enumerate(self.rows):
            case, page = divmod(i, 3)
            original = self.old[page]
            x = 174 if case in (2, 3) or i == 13 else 36
            y = (222, 628, 604, 224, 628)[case] if page == 1 else (604 if case in (2, 3) else 222)
            lines = [line[:] for line in original["lines"]]
            lines[3][2:], lines[4][2:] = [x, y], [x, y+20]
            self.assertEqual(row, dict(original, page=i+1, case=layout.CASES[case], lines=lines))

    def test_printed_extents_and_pairing(self):
        self.assertEqual(self.pdf.count(b"/MediaBox [0 0 792 1224]"), 15)
        self.assertIn(b"/BaseFont /Helvetica >>", self.pdf)
        self.assertIn(b"/BaseFont /Helvetica-Bold >>", self.pdf)
        groups = defaultdict(list)
        boxes = []
        for stream, row in zip(streams(self.pdf), self.rows, strict=True):
            groups[stream].append(row["page"])
            bottom = 0
            commands = stream.decode("ascii").splitlines()
            for cmd, line in zip(commands, row["lines"], strict=True):
                text, size, x, y = line
                face = "H" if size == 22 else "F"
                self.assertEqual(cmd, f"BT /{face} {size} Tf {x} {1224-y} Td ({text}) Tj ET")
                left, top, right, bottom2 = layout.reference([line])
                self.assertTrue(0 < left < right < 792 and bottom < top < bottom2 < 1224)
                boxes.append((left, top, right, bottom2))
                bottom = bottom2
        self.assertEqual([min(b[0] for b in boxes), min(b[1] for b in boxes),
                          max(b[2] for b in boxes), max(b[3] for b in boxes)],
                         [36, 38.4, 631.334, 699.4])
        self.assertEqual(list(groups.values()), [[1, 4, 13], [2], [3, 6, 15], [5],
                                                 [7, 10], [8], [9, 12], [11], [14]])
        for folder, counts in zip(PREVIOUS, ((12, 8), (15, 9)), strict=True):
            archived = streams((folder / "challenge.pdf").read_bytes())
            self.assertEqual((len(archived), len(set(archived))), counts)
            self.assertTrue(set(groups).isdisjoint(archived))

    def test_strict_registration_and_occurrences(self):
        for split in (False, True):
            for separator in ("\n", "  "):
                for start in range(0, 15, 3):
                    scores = []
                    for row in self.rows[start:start+3]:
                        payload = raw(row, split, separator)
                        score = prior.page_score(row, payload)
                        self.assertTrue(score["ok"])
                        self.assertEqual(len(score["ids"]["observed"]), 2)
                        self.assertEqual(len(score["lines"]["observed"]), 6)
                        scores.append(score)
                        registered = layout.assess(row, spans(payload))
                        self.assertTrue(registered["ok"])
                        self.assertEqual(registered["following_band"], "other")
                    copies = [start+1, start+2]
                    self.assertEqual(prior.duplicate_pairs(scores),
                                     {"701": dict(expected_pages=copies, retained_pages=copies)})

    def test_stale_placement(self):
        # All same-label pairs with at least one fresh row, in both directions.
        counts = defaultdict(int)
        for i, row in enumerate(self.rows + self.old):
            sources = self.rows + self.old if i < len(self.rows) else self.rows
            for source in sources:
                if source["label"] != row["label"]:
                    continue
                payload = raw(source)
                self.assertTrue(prior.page_score(row, payload)["ok"])
                result = layout.assess(row, spans(payload))
                same = source["lines"] == row["lines"]
                counts[same] += 1
                if not same:
                    x, y = row["lines"][3][2:]
                    u, v = source["lines"][3][2:]
                    self.assertGreater(max(abs(x-u), abs(y-v)), 16)
                self.assertTrue(result["text_exact"] and result["tops_increasing"])
                self.assertEqual([r["ok"] for r in result["rows"]], [True, True, same, True])
                self.assertEqual(result["ok"], same)
        self.assertEqual(counts, {True: 31, False: 314})

    def test_overlapping_tops(self):
        # Near and inset_far accept each other's top but require different columns.
        for row, other in ((self.rows[1], self.rows[10]), (self.rows[10], self.rows[1])):
            observed = spans(raw(row))
            copied = spans(raw(other))[2]["bbox"]
            observed[2]["bbox"][1] = copied[1]
            self.assertTrue(layout.assess(row, observed)["ok"])
            observed[2]["bbox"] = copied
            self.assertFalse(layout.assess(row, observed)["ok"])

    def test_silent_error_after_correct_top(self):
        # Same decimal after LF, valid syntax, wrong bottom. No block restart.
        row = self.rows[4]
        good = raw(row, separator="\n")
        self.assertIn(",\n501, ", good)
        bad = good.replace(", 532]<FORK>Order 703", ", 540]<FORK>Order 703")
        self.assertNotEqual(good, bad)
        self.assertTrue(prior.page_score(row, bad)["ok"])
        before = layout.assess(row, spans(good))
        after = layout.assess(row, spans(bad))
        self.assertTrue(before["ok"])
        self.assertFalse(after["ok"])
        self.assertEqual(before["rows"][2]["delta_pt"][:3], after["rows"][2]["delta_pt"][:3])
        self.assertGreater(after["rows"][2]["delta_pt"][3], 8)

    def test_grid_boundaries(self):
        # Vary only a single edge of a combined order, keeping all others fixed.
        for page, edge, lo, hi in ((2, 0, 36, 55), (14, 0, 210, 229),
                                   (2, 1, 164, 176), (5, 1, 495, 507),
                                   (8, 1, 476, 488), (11, 1, 166, 178)):
            row = self.rows[page-1]
            observed = spans(raw(row))
            accepted = []
            for value in range(1000):
                observed[2]["bbox"][edge] = round(value * (792, 1224)[edge] / 999, 3)
                if layout.assess(row, observed)["ok"]:
                    accepted.append(value)
            self.assertEqual(accepted, list(range(lo, hi+1)))

    def test_restart_and_merged_orders(self):
        for row in self.rows:
            restarted = re.sub(r"(\[\d+,\n)", r"\1<BLOCK>text\1", raw(row, separator="\n"), count=1)
            self.assertIsNotNone(prior.page_score(row, restarted)["failure"])
            merged = spans(raw(row))
            merged[1]["text"] += " " + merged.pop(2)["text"]
            result = layout.assess(row, merged)
            self.assertTrue(result["text_exact"])
            self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
