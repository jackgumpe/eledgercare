"""Check PDF streams, matched pairs and constructed predictions with the strict reader."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
# Archive number, PDF name and count of three-page windows.
PREVIOUS = ((118, "pair.pdf", 2), (119, "pair.pdf", 2), (122, "challenge.pdf", 4),
            (124, "challenge.pdf", 5), (125, "challenge.pdf", 5))
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0115")]
import layout126 as layout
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
        cls.archive = {}
        for number, name, _ in PREVIOUS:
            folder = HERE.parent / f"WP-{number:04}"
            rows = json.loads((folder / "truth.json").read_bytes())
            commands = streams((folder / name).read_bytes())
            cls.archive[number] = rows, commands

    def test_plan_and_text(self):
        self.assertEqual(layout.material(), (self.pdf, self.rows))
        self.assertEqual(layout.CASES, ("y404", "y424", "y444", "y464", "offset"))
        self.assertEqual(len(self.rows), 15)
        # Compare the entire record to each former inset window. Only two Maple
        # line positions may change, apart from the new case and page metadata.
        for i, row in enumerate(self.rows):
            case, page = divmod(i, 3)
            for base in (6, 9):
                original = self.archive[125][0][base+page]
                lines = [line[:] for line in original["lines"]]
                if page == 1:
                    x = 72 if case == 4 else 174
                    y = (404, 424, 444, 464, 424)[case]
                    lines[3][2:], lines[4][2:] = [x, y], [x, y+20]
                self.assertEqual(row, dict(original, page=i+1, case=layout.CASES[case], lines=lines))

    def test_matched_page_streams(self):
        current = streams(self.pdf)
        windows = {tuple(current[n:n+3]) for n in range(0, 15, 3)}
        self.assertEqual((len(windows), len(set(current))), (5, 7))
        archived = set()
        for number, _, count in PREVIOUS:
            rows, commands = self.archive[number]
            self.assertEqual((len(rows), len(commands)), (3*count, 3*count))
            for n in range(0, 3*count, 3):
                archived.add(tuple(commands[n:n+3]))
            overlap = {current[0], current[2]} if number == 125 else set()
            self.assertEqual(set(current).intersection(commands), overlap)
        self.assertEqual(len(archived), 18)
        self.assertTrue(windows.isdisjoint(archived))
        inset = self.archive[125][1]
        for cedar, maple, pine in windows:
            self.assertEqual(cedar, inset[6])
            self.assertEqual(cedar, inset[9])
            self.assertEqual(pine, inset[8])
            self.assertEqual(pine, inset[11])
            for old in (inset[7], inset[10]):
                pairs = zip(maple.splitlines(), old.splitlines(), strict=True)
                changed = [k for k, (a, b) in enumerate(pairs) if a != b]
                self.assertEqual(changed, [3, 4])

    def test_matched_differences(self):
        # Relative to y424, the control shifts only x and the challenges only y.
        for i, (dx, dy) in enumerate(((0, -20), (0, 0), (0, 20), (0, 40), (-102, 0))):
            reference = self.rows[3:6]
            for page, row in enumerate(self.rows[3*i:3*i+3]):
                for k, line in enumerate(row["lines"]):
                    text, size, x, y = reference[page]["lines"][k]
                    if page == 1 and k in (3, 4):
                        x, y = x+dx, y+dy
                    self.assertEqual(line, [text, size, x, y])

    def test_printed_commands_and_extents(self):
        self.assertEqual(self.pdf.count(b"/MediaBox [0 0 792 1224]"), 15)
        self.assertIn(b"/BaseFont /Helvetica >>", self.pdf)
        self.assertIn(b"/BaseFont /Helvetica-Bold >>", self.pdf)
        boxes = []
        for stream, row in zip(streams(self.pdf), self.rows, strict=True):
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
                         [48, 38.4, 631.334, 699.4])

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
        # Copy only the following box. Earlier fixtures have different footers.
        old = [r for rows, _ in self.archive.values() for r in rows]
        counts = defaultdict(int)
        for i, row in enumerate(self.rows + old):
            sources = self.rows + old if i < len(self.rows) else self.rows
            for source in sources:
                if source["label"] != row["label"]:
                    continue
                observed = spans(raw(row))
                observed[2] = spans(raw(source))[2]
                result = layout.assess(row, observed)
                x, y = row["lines"][3][2:]
                u, v = source["lines"][3][2:]
                same = (x, y) == (u, v)
                counts[same] += 1
                if not same:
                    self.assertGreater(max(abs(x-u), abs(y-v)), 16)
                self.assertTrue(result["text_exact"] and result["boxes_valid"])
                self.assertEqual([r["ok"] for r in result["rows"]], [True, True, same, True])
                self.assertEqual(result["ok"], same)
        self.assertEqual(counts, {True: 95, False: 520})

    def test_offset_same_top_wrong_column(self):
        for row, other in ((self.rows[4], self.rows[13]), (self.rows[13], self.rows[4])):
            payload = raw(other)
            self.assertTrue(prior.page_score(row, payload)["ok"])
            result = layout.assess(row, spans(payload))
            delta = result["rows"][2]["delta_pt"]
            self.assertLess(abs(delta[1]), 1)
            self.assertGreater(abs(delta[0]), 100)
            self.assertFalse(result["ok"])

    def test_silent_error_after_correct_top(self):
        # Same decimal after LF, valid syntax, wrong bottom. No block restart.
        row = self.rows[4]
        good = raw(row, separator="\n")
        self.assertIn(",\n335, ", good)
        bad = good.replace(", 365]<FORK>Order 703", ", 375]<FORK>Order 703")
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
        for page, edge, lo, hi in ((2, 0, 210, 229), (14, 0, 81, 100),
                                   (2, 1, 313, 325), (5, 1, 329, 341),
                                   (8, 1, 345, 357), (11, 1, 362, 374),
                                   (1, 1, 476, 488)):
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
