"""Display the reviewed run intervals on actual synthetic threshold masks, no recognition."""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path
import sys
from PIL import Image

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1] / "research"
WP = RESEARCH / "WP-0132"
sys.path[:0] = [str(WP), str(RESEARCH / "WP-0130")]
from compare132 import VARIANTS, load, transform, proposals, require
from experiment130 import DARK, SYN, pdfium, pinned, raster
from extract132 import project
from lines130 import detect

PICKS = [(4,36), (4,20), (5,42), (142,2), (186,38), (1,2)]
METHODS = ("fixed", "relative", "first_local", "local", "primary", "pool", "two")


def diagram(src, strip, variant):
    runs, h, words, goal = transform(src, variant)
    pairs = proposals(runs, h)
    pairs["two"] = pairs["primary"] | pairs["local"]
    order = list(range(len(runs)))
    if variant == "move":
        split = src[4][1]
        order = order[split:] + order[:split]
    binary = strip.point([0]*128 + [255]*128, mode="1")
    view = Image.new("1", (runs[-1][2], h), 1)
    for index, b in zip(order, runs, strict=True):
        piece = binary.crop(src[3][index])
        if variant == "double":
            piece = piece.resize((piece.width*2, piece.height*2), Image.Resampling.NEAREST)
        view.paste(piece, b)
    require(project(view.convert("L")) == list(runs), "rendered geometry")
    factor = 2 if variant == "double" else 1
    start, end = goal
    left = max(0, runs[start][0]-215*factor)
    right = min(view.width, runs[end-1][2]+285*factor)
    buf = BytesIO()
    view.crop((left, 0, right, h)).save(buf, format="PNG")
    def rect(edge):
        a, b = edge
        return [(runs[a][0]-left)/factor, min(r[1] for r in runs[a:b])/factor,
                (runs[b-1][2]-left)/factor, max(r[3] for r in runs[a:b])/factor]
    def gap(i):
        return runs[i][0] - runs[i-1][2] if i < len(runs) else None
    visible = {}
    for key in METHODS:
        chosen = [r for r in sorted(pairs[key]) if r[0] < end and r[1] > start]
        visible[key] = dict(hit=goal in chosen, boxes=[rect(k) for k in chosen])
    return dict(image=b64encode(buf.getvalue()).decode("ascii"), w=(right-left)/factor,
                h=h/factor, bounds=rect(goal), read=visible,
                spaces=[gap(start), [gap(i) for i in range(start+1,end)], gap(end)])


def build():
    lines, _ = load()
    samples = {tuple(row[:2]): row for row in lines}
    pdf = pinned(SYN/"register.pdf", "2ace6c5af45f7e310326172c8431c3ac243e6f11d2a330957426c15e72edeb18")
    stamps = json.loads(pinned(HERE.parents[2]/"docs/coordination/WP-0113/rasters.json",
        "fc2973f8b31070724c65111c2cb781c882ff36612e7d63fb52789a505c87331a"))
    by_page = sum((stamps[k] for k in sorted(stamps)), [])
    cases = []
    with pdfium.PdfDocument(pdf) as doc:
        for p, i in PICKS:
            row = samples[p, i]
            im = raster(doc, by_page[p-1])
            strip = im.crop(detect(im)[i-1])
            require(project(strip) == list(map(tuple, row[3])), "line pin")
            cases.append(dict(page=p, line=i, code=row[-1],
                              views={v: diagram(row, strip, v) for v in VARIANTS}))
    table = json.loads((WP/"results.json").read_bytes())
    extra = json.loads((WP/"disagreement.json").read_bytes())
    for name in table:
        table[name]["two"] = extra[name]
    data = json.dumps(dict(cases=cases, table=table), separators=(",", ":"))
    template = (HERE/"view132.html").read_text()
    require(template.count("@RESULTS@") == 1, "template")
    return template.replace("@RESULTS@", data)


if __name__ == "__main__":
    sys.stdout.write(build())
