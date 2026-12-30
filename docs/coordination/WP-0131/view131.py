"""Offline evidence viewer. No forward pass, fitting, external fonts or network."""
from base64 import b64encode
from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "research/WP-0131"
sys.path.insert(0, str(DATA))
from diagnose131 import primary, cuts, report
from fit131 import controls, reader, require
from experiment130 import inputs, pdfium, raster


def image(crop):
    from PIL import Image
    x = reader.prepare(crop)
    pixels = (255 * (1 - x[0])).round().byte().numpy()
    buf = BytesIO()
    Image.fromarray(pixels).save(buf, format="PNG", optimize=True)
    return b64encode(buf.getvalue()).decode("ascii")


def build():
    source = (DATA / "diagnosis.json").read_bytes()
    require(sha256(source).hexdigest() ==
            "b2fecb482a0afb8ac2b28171d7f38978ca1f6f852ef8ce1240c3307d933d2206", "diagnostic")
    saved = json.loads(source)
    require(report(saved["records"]) == saved["totals"], "scores")
    _, records = controls()
    pdf, _, stamps, _ = inputs()
    with pdfium.PdfDocument(pdf) as doc:
        prev = 0
        for row, (p, i, _, target, got) in zip(saved["records"], primary(), strict=True):
            if p != prev:
                gray = raster(doc, stamps[p-1])
                prev = p
            source_line = gray.crop(records[p-1]["refs"][i-1][0])
            fields, size = cuts(source_line)
            require(all(row[k] == v for k, v in size.items()), "geometry")
            row.update(target=target, got=got, images=[image(field) for field in fields[2:]])
    text = json.dumps(saved["records"], separators=(",", ":")).replace("<", r"\u003c")
    template = (HERE / "view131.html").read_text()
    require(template.count("@RECORDS@") == 1, "template")
    return template.replace("@RECORDS@", text)


if __name__ == "__main__":
    sys.stdout.write(build())
