"""Offline pixel experiment. The detector only receives a gray image and optional regions."""
import hashlib
import json
import math
import sys
from contextlib import closing
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
SYN = HERE.parent / "WP-0113"
PREV = HERE.parent / "WP-0127"
sys.path[:0] = [str(HERE), str(SYN), str(PREV)]
import fixture113

SCALE = 300 / 72
DARK = [255] * 128 + [0] * 128


def require(value, message):
    if not value:
        raise ValueError(message)


def pinned(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, path.name)
    return data


def inputs():
    import grade127
    pdf = pinned(SYN / "register.pdf", "2ace6c5af45f7e310326172c8431c3ac243e6f11d2a330957426c15e72edeb18")
    truth = pinned(SYN / "truth.json", "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae")
    require(fixture113.material() == (pdf, truth), "regenerated fixture")
    saved = pinned(PREV / "evidence/document-0.json",
                   "90ee15e461b34d66e89461a775233cc52dfd044e60ac6d784b92668dc4c29615")
    rasters = grade127._RASTERS  # verifies fc2973f8... at import
    parsed, rejected = grade127.raw113.strict_doc(json.loads(saved), rasters)
    boxes = [[s["bbox"] for s in p["output"]["spans"]] for p in parsed["pages"]]
    require(not rejected and sum(map(len, boxes)) == 828 and
            [p["source_page"] for p in parsed["pages"]] == list(range(1, 193)), "archive")
    return pdf, json.loads(truth), sum((rasters[k] for k in sorted(rasters)), []), boxes


def raster(doc, stamp):
    with closing(doc[stamp["page"] - 1]) as page, closing(page.render(scale=SCALE)) as bm:
        rgb = bm.to_pil().convert("RGB")
    require(rgb.size == (stamp["width"], stamp["height"]) and
            str(pdfium.version.PDFIUM_INFO) == stamp["renderer"] and
            hashlib.sha256(rgb.tobytes()).hexdigest() == stamp["rgb_sha256"], "RGB pin")
    return rgb.convert("L")


def isolated(truth, dark):
    """Render each source line alone with the full raster transform, cropping blank rows."""
    union = Image.new("L", dark.size)
    records = []
    strips = [dict(truth, lines=[row]) for row in truth["lines"]]
    with pdfium.PdfDocument(fixture113._pdf(strips)) as doc:
        for i, (text, size, _, y) in enumerate(truth["lines"]):
            top = max(0, y - 2 * size)
            bottom = max(0, truth["height"] - y - 2 * size)
            with closing(doc[i]) as page, closing(page.render(
                    scale=SCALE, crop=(0, bottom, 0, 0))) as bm:
                ink = bm.to_pil().crop((0, math.ceil(top * SCALE), bm.width, bm.height)).convert("L").point(DARK)
            x0, a, x1, b = ink.getbbox()
            require(0 < a < b < ink.height, "ink touches isolation boundary")
            offset = math.ceil(top * SCALE)
            box = (x0, a + offset, x1, b + offset)
            require(not records or records[-1][0][3] <= box[1], "overlapping bands")
            union.paste(ink.crop((x0, a, x1, b)), box)
            records.append((box, ink.histogram()[255], text))
    require(not ImageChops.difference(dark, union).getbbox(), "isolated masks != page")
    return records


def regions(boxes, size, pad):
    w, h = size
    return [(max(0, math.floor((x - pad) * SCALE)), max(0, math.floor((y - pad) * SCALE)),
             min(w, math.ceil((u + pad) * SCALE)), min(h, math.ceil((v + pad) * SCALE)))
            for x, y, u, v in boxes]


def hits(mask, box, refs):
    x, y, u, v = box
    result = []
    for i, ((l, t, r, b), n, _) in enumerate(refs):
        rect = max(x, l), max(y, t), min(u, r), min(v, b)
        if rect[0] < rect[2] and rect[1] < rect[3]:
            amount = mask.crop(rect).histogram()[255]
            if amount:
                require(amount <= n, "invalid contact")
                result.append([i, amount])
    require(sum(a for _, a in result) == mask.crop(box).histogram()[255], "lost ink")
    return result


def measure(doc, truth, stamp, boxes):
    from lines130 import detect
    from reader130 import minimum, prepare
    gray = raster(doc, stamp)
    proposed = {"page": detect(gray)}
    for name, pad in (("saved", 0), ("pad1", 1)):
        proposed[name] = detect(gray, regions=regions(boxes, gray.size, pad))
    mask = gray.point(DARK)
    refs = isolated(truth, mask)

    def frames(box):
        tensor = prepare(gray.crop(box))
        require(tensor.shape[:2] == (1, 32) and tensor.shape[2] % 4 == 0, "shape")
        return tensor.shape[2] // 4

    return dict(number=stamp["page"], size=gray.size, regions=len(boxes),
                refs=[[b, n, frames(b), minimum(s)] for b, n, s in refs],
                **{arm: [[b, frames(b), hits(mask, b, refs)] for b in output]
                   for arm, output in proposed.items()})


def run():
    import torch
    from score130 import summary
    pdf, truth, stamps, boxes = inputs()
    records = []
    with pdfium.PdfDocument(pdf) as doc:
        for i, (p, stamp, bounds) in enumerate(zip(truth, stamps, boxes, strict=True), 1):
            require(stamp["page"] == p["page"] == i, "page")
            records.append(measure(doc, p, stamp, bounds))
    require(not torch.cuda.is_initialized(), "device")
    return dict(totals=summary(records), records=records)


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":"), allow_nan=False))
