"""Reproduce the pixel geometry. Reference cuts are used by the scorer only."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "WP-0130"))
from experiment130 import DARK, SYN, pdfium, pinned, raster, require
from lines130 import detect


def project(im):
    ink = im.point(DARK)
    spans = []
    start = None
    for x, active in enumerate(ink.getprojection()[0] + [0]):
        if active and start is None:
            start = x
        elif not active and start is not None:
            _, y, _, b = ink.crop((start, 0, x, ink.height)).getbbox()
            spans.append((start, y, x, b))
            start = None
    require(spans[0][0] == 0 and spans[-1][2] == im.width, "non-tight line")
    return spans


def label(spans, cuts):
    ends = []
    for x in cuts:
        slots = [i for i in range(1, len(spans)) if spans[i-1][2] <= x < spans[i][0]]
        require(len(slots) == 1 and (not ends or slots[0] > ends[-1]), "space assignment")
        ends.extend(slots)
    return ends + [len(spans)]


def extract():
    pdf = pinned(SYN / "register.pdf", "2ace6c5af45f7e310326172c8431c3ac243e6f11d2a330957426c15e72edeb18")
    truth = json.loads(pinned(SYN / "truth.json",
        "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae"))
    stamps = json.loads(pinned(ROOT / "docs/coordination/WP-0113/rasters.json",
        "fc2973f8b31070724c65111c2cb781c882ff36612e7d63fb52789a505c87331a"))
    by_page = sum((stamps[k] for k in sorted(stamps)), [])
    prior = json.loads(pinned(HERE.parent / "WP-0130" / "evidence.json",
        "d24ba2d8a84472d714e11906644236310a31b9132d613663e479fbfc709e2c15"))["records"]
    count = words = ids = 0
    with pdfium.PdfDocument(pdf) as doc:
        for p, (src, mark, prev) in enumerate(zip(truth, by_page, prior, strict=True), 1):
            require(p == src["page"] == mark["page"] == prev["number"], "page")
            gray = raster(doc, mark)
            boxes = detect(gray)
            require([list(b) for b in boxes] == [b for b, *_ in prev["page"]], "line geometry")
            with closing(doc[p-1]) as page, closing(page.get_textpage()) as text:
                string = "\r\n".join(l[0] for l in src["lines"])
                require(text.get_text_range() == string and len(string) == text.count_chars(), "text")
                offset = 0
                for j, ((literal, *_), box) in enumerate(zip(src["lines"], boxes, strict=True), 1):
                    im = gray.crop(box)
                    spans = project(im)
                    cuts = []
                    for i, ch in enumerate(literal):
                        if ch == " ":
                            left, _, right, _ = text.get_charbox(offset + i, loose=True)
                            cuts.append(int((left + right) * gray.width / (2 * src["width"])) - box[0])
                    offset += len(literal) + 2
                    ends = label(spans, cuts)
                    code = literal.split()[1] if literal.startswith("Order ") else None
                    if code:
                        require(len(code) == 3 and code.isdigit() and
                                label(spans, [190, 325])[:2] == ends[:2], "prior ID association")
                        ids += 1
                    count += 1
                    words += len(ends)
                    yield [p, j, im.height, spans, ends, code]
    require((count, words, ids) == (1116, 9680, 444), (count, words, ids))


def serialize():
    return "".join(json.dumps(line, separators=(",", ":")) + "\n" for line in extract()).encode()


if __name__ == "__main__":
    mode, = sys.argv[1:]
    data = serialize()
    if mode == "capture":
        sys.stdout.buffer.write(data)
    elif mode == "verify":
        require(data == (HERE / "runs.jsonl").read_bytes(), "geometry mismatch")
        print("All 192 pages agree", hashlib.sha256(data).hexdigest())
    else:
        raise ValueError("mode")
