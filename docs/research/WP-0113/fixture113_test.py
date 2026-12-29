"""Offline checks of the committed register, with an optional PDFium glyph audit."""

from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixture113


class RegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pdf = (HERE / "register.pdf").read_bytes()
        cls.truth = (HERE / "truth.json").read_bytes()
        cls.pages = json.loads(cls.truth)

    def test_reproduce(self):
        for _ in range(2):
            self.assertEqual(fixture113.material(), (self.pdf, self.truth))
        print("PDF", sha256(self.pdf).hexdigest(), "truth", sha256(self.truth).hexdigest())

    def test_anchors_and_independence(self):
        prior = json.loads((HERE.parent / "WP-0086/truth.json").read_bytes())
        old_text = {line[0] for page in prior for line in page["lines"]}
        old_ids = set(re.findall(r"[0-9]+", " ".join(old_text)))
        anchors = {p["label"].lower() for p in self.pages}
        self.assertEqual(len(anchors), 192)
        self.assertTrue(anchors.isdisjoint(p["label"].lower() for p in prior))
        for page in self.pages:
            label = page["label"]
            self.assertRegex(label, r"^[A-Z][a-z]{2,7}$")
            lines = [line[0] for line in page["lines"]]
            self.assertTrue(old_text.isdisjoint(lines))
            words = re.findall("[a-z]+", " ".join(lines).lower())
            self.assertEqual([w for w in words if w in anchors], [label.lower()]*2)
            self.assertTrue(old_ids.isdisjoint(re.findall(r"[0-9]+", " ".join(lines))))

    def test_orders_and_positions(self):
        self.assertEqual(len(self.pages), 192)
        records = defaultdict(list)
        wording = {}
        pages_by_type = Counter()
        for n, p in enumerate(self.pages, 1):
            window = (n+2)//3
            dense = window in (2, 23, 42, 62)
            expanded = window in (1, 16, 17, 32, 33, 48, 49, 64)
            large = dense or expanded
            pages_by_type["dense" if dense else "expanded" if expanded else "ordinary"] += 1
            self.assertEqual(set(p), {"page", "case", "label", "width", "height", "lines"})
            self.assertEqual((p["page"], p["case"]), (n, f"w{window:02d}"))
            self.assertEqual((p["width"], p["height"]), (792, 1224) if large else (612, 792))
            lines = p["lines"]
            self.assertEqual(lines[0], [f"Delivery note {p['label']}", 22, 48, 56])
            self.assertEqual(lines[-1], [f"End of delivery {p['label']}", 17, 48,
                                         1196 if dense else 146 if expanded else 136])
            count, stride = 22 if dense else 1, 2 if large else 1
            self.assertEqual(len(lines), 2 + count*stride)
            for k in range(count):
                group = lines[1+stride*k:1+stride*(k+1)]
                for j, line in enumerate(group):
                    self.assertEqual(line[1:], [17, 48, 96 + 50*k + 20*j])
                match = re.fullmatch(r"Order ([0-9]{3}) ([A-Za-z ]+\.)", group[0][0])
                self.assertIsNotNone(match)
                code, sentence = match.groups()
                records[code].append((n, k+1))
                self.assertEqual(wording.setdefault(sentence, code), code)
                if large:
                    self.assertRegex(group[1][0], r"^[A-Za-z ]+\.$")
                    self.assertEqual(wording.setdefault(group[1][0], code), code)
        self.assertEqual(pages_by_type, dict(dense=12, expanded=24, ordinary=156))
        self.assertEqual(list(records), [str(i) for i in range(300, 729)])
        self.assertEqual(Counter(map(len, records.values())), {1: 414, 2: 15})
        expected = set()
        for first, pos in ((4, 4), (67, 9), (124, 14), (184, 19)):
            expected.add(((first, pos), (first, pos+1)))
            expected.add(((first+1, 22), (first+2, 1)))
        for end in (15, 48, 63, 96, 111, 144, 159):
            expected.add(((end, 1), (end+1, 1)))
        self.assertEqual({tuple(group) for group in records.values() if len(group) > 1}, expected)

        def body(page, order):
            lines = self.pages[page-1]["lines"]
            stride = 1 if len(lines) == 3 else 2
            return [line[0] for line in lines[1+(order-1)*stride:1+order*stride]]

        for source, repeat in expected:
            self.assertEqual(body(*source), body(*repeat))
        self.assertEqual(sum(map(len, records.values())), 444)
        print("Repeated IDs", {k: v for k, v in records.items() if len(v) == 2})

    def test_pdf_objects(self):
        data = self.pdf
        offset = int(data.split(b"startxref\n")[1].splitlines()[0])
        xref = data[offset:].splitlines()
        self.assertEqual(xref[:3], [b"xref", b"0 389", b"0000000000 65535 f "])
        for number in range(1, 389):
            start = int(xref[number+2].split()[0])
            self.assertTrue(data[start:].startswith(f"{number} 0 obj\n".encode()))
        streams = re.findall(rb"\nstream\n(.*?)endstream", data, re.S)
        self.assertEqual(len(streams), 192)
        for page, stream in zip(self.pages, streams, strict=True):
            lines = []
            for command in stream.decode("ascii").splitlines():
                face, size, x, y, text = re.fullmatch(
                    r"BT /([FH]) ([0-9]+) Tf ([0-9]+) ([0-9]+) Td \(([^()]*)\) Tj ET", command).groups()
                self.assertEqual(face, "H" if not lines else "F")
                lines.append([text, int(size), int(x), page["height"]-int(y)])
            self.assertEqual(lines, page["lines"])

    @unittest.skipUnless(find_spec("pypdfium2"), "use WP-0066 for actual glyph boxes")
    def test_pdfium(self):
        import pypdfium2 as pdfium
        margin = gap = float("inf")
        glyphs = orders = 0
        with pdfium.PdfDocument(self.pdf) as doc:
            self.assertEqual(len(doc), 192)
            for i, ref in enumerate(self.pages):
                with closing(doc[i]) as page, closing(page.get_textpage()) as text:
                    width, height = page.get_size()
                    self.assertEqual((width, height), (ref["width"], ref["height"]))
                    raw = text.get_text_range()
                    self.assertEqual(len(raw), text.count_chars())
                    self.assertEqual(raw.splitlines(), [line[0] for line in ref["lines"]])
                    orders += len(re.findall(r"Order [0-9]{3} ", raw))
                    cursor, previous = 0, height
                    for line in raw.splitlines(keepends=True):
                        boxes = [text.get_charbox(cursor+j) for j, c in enumerate(line) if not c.isspace()]
                        cursor += len(line)
                        glyphs += len(boxes)
                        gap = min(gap, previous - max(box[3] for box in boxes))
                        previous = min(box[1] for box in boxes)
                        for left, bottom, right, top in boxes:
                            margin = min(margin, left, bottom, width-right, height-top)
                    self.assertEqual(cursor, len(raw))
        self.assertEqual(orders, 444)
        self.assertGreater(margin, 12)
        self.assertGreater(gap, 0)
        print("PDFium", pdfium.version.PDFIUM_INFO, "glyphs", glyphs,
              "minimum margin and interline gap in points", margin, gap)


if __name__ == "__main__":
    unittest.main(verbosity=2)
