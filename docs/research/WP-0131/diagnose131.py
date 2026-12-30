"""Post-result paired field diagnostic, frozen CPU weights, no changes to primary results."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score131 import order, edits, require

ARMS = ("prefix", "prefix_tight", "digits", "centered", "tight")


def primary():
    data = (HERE / "predictions.json").read_bytes()
    require(sha256(data).hexdigest() ==
            "3ec63ff86ad6c24e5e8d6a691fa2a89b6bd8533c9e96e79a4b94b5d793438396", "primary")
    raw = (HERE.parent / "WP-0113" / "truth.json").read_bytes()
    require(sha256(raw).hexdigest() ==
            "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae", "truth")
    truth = json.loads(raw)
    for p, i, g, *_ in json.loads(data)["register"]:
        target = truth[p-1]["lines"][i-1][0]
        if code := order(target):
            yield p, i, code, target, g


def report(rows):
    baseline = list(primary())
    counts = Counter(c for _, _, c, *_ in baseline)
    require(len(baseline) == len(rows) == 444 and len(counts) == 429, "orders")
    totals = {k: Counter(exact=0, repeat=0, empty=0, edits=0) for k in ARMS}
    paired = {k: Counter(gained=0, lost=0) for k in
              ("prefix_to_tight", "digits_to_center", "digits_to_tight", "center_to_tight")}
    line = Counter(exact=0, repeat=0, no_digit=0, outside=0, same_digits=0)
    for (p, i, c, target, got), row in zip(baseline, rows, strict=True):
        require(row["at"] == [p, i] and row["code"] == c, "association")
        repeated = counts[c] > 1
        digits = "".join(ch for ch in got if ch.isdigit())
        line.update(exact=int(order(got) == c), repeat=int(repeated and order(got) == c),
                    no_digit=int(not digits), same_digits=int(digits == c),
                    outside=int(got.startswith("Order ") and got.endswith(target[9:])))
        ok = {}
        for name in ARMS:
            want = "Order " + c if name.startswith("prefix") else c
            value = row[name]
            ok[name] = value == want
            totals[name].update(exact=int(ok[name]), repeat=int(ok[name] and repeated),
                                empty=int(not value), edits=edits(want, value))
        for k, (a, b) in zip(paired, (("prefix", "prefix_tight"), ("digits", "centered"),
                                      ("digits", "tight"), ("centered", "tight")), strict=True):
            paired[k].update(gained=int(not ok[a] and ok[b]), lost=int(ok[a] and not ok[b]))
    return dict(full=line, arms=totals, paired=paired,
                heights={n: sorted({r[n] for r in rows}) for n in ("h", "d", "top")})


def cuts(im):
    from PIL import Image
    ink = im.point([255]*128 + [0]*128)
    columns = ink.getprojection()[0]
    for x in (190, 325):
        lo = max(i for i in range(x) if columns[i]) + 1
        hi = next(i for i in range(x, len(columns)) if columns[i])
        require(hi - lo >= 15 and lo <= x-1 and x+2 <= hi, "field gap")
    prefix = im.crop((0, 0, 325, im.height))
    prefix_box = ink.crop((0, 0, 325, im.height)).getbbox()
    field = im.crop((190, 0, 325, im.height))
    x, y, u, v = ink.crop((190, 0, 325, im.height)).getbbox()
    tight = field.crop((x, y, u, v))
    digits = field.crop((x, 0, u, im.height))
    centered = Image.new("L", digits.size, 255)
    centered.paste(tight, (0, (digits.height - tight.height) // 2))
    return (prefix.crop((0, 0, prefix_box[2], im.height)), prefix.crop(prefix_box),
            digits, centered, tight), dict(h=im.height, d=tight.height, top=y)


def run():
    from read131 import load, predict, setup, controls, FIT
    from experiment130 import inputs, raster, pdfium
    import torch
    net = setup()
    meta = (HERE / "fit.json").read_bytes()
    require((FIT / "fit.json").read_bytes() == meta, "fit")
    load(net, json.loads(meta))
    _, records = controls()
    pdf, _, stamps, _ = inputs()
    rows = []
    with pdfium.PdfDocument(pdf) as doc:
        prev = 0
        for p, i, code, _, _ in primary():
            if p != prev:
                gray = raster(doc, stamps[p-1])
                prev = p
            im = gray.crop(records[p-1]["refs"][i-1][0])
            fields, size = cuts(im)
            values = {k: predict(net, crop) for k, crop in zip(ARMS, fields, strict=True)}
            rows.append(dict(at=[p, i], code=code, **size, **values))
    require(not torch.cuda.is_initialized(), "device")
    return dict(totals=report(rows), records=rows)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    require(mode in ("capture", "check", "replay"), "mode")
    if mode == "check":
        saved = json.loads((HERE / "diagnosis.json").read_bytes())
        totals = report(saved["records"])
        require(totals == saved["totals"], "recount")
        print(json.dumps(totals, indent=2))
    else:
        raw = json.dumps(run(), separators=(",", ":")) + "\n"
        if mode == "capture":
            print(raw, end="")
        else:
            require(raw.encode() == (HERE / "diagnosis.json").read_bytes(), "diagnostic replay")
            print("444 order fields replay exactly")
