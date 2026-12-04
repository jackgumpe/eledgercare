"""Fresh synthetic train/validation pages for WP-0049 (CPU only: PIL + tokenizer file, no model code).

Each page is an English synthetic transaction document with exactly one printed 'Reference' label
(4-digit literal, leading zeros possible) and one printed 'Amount' label (dollar literal, two decimals),
plus distractor label/value pairs whose labels never repeat either field label. Pages are grouped into
design families; a family fixes font, heading style, ruling, label suffix and field columns, and
belongs wholly to one split. The target is the native serialisation <PAGE><BLOCK>type[x1, y1, x2, y2]<FORK>text
with boxes floor(1000*px/size) and blocks joined by newline (convention observed in Q0 F01 output).
"""
import hashlib
import io
import json
import math
import random
from pathlib import Path

from common import FIELDS, FIXTURES, MODEL, canon, ensure_site, sha256_bytes, sha256_file, write_new

W, H = 2550, 3300                      # US Letter at 300 dpi
FONT_DIR = Path("C:/Windows/Fonts")
INK, RULE = (22, 22, 22), (150, 150, 150)
LAMBDA_FIELD, LAMBDA_BOX, LAMBDA_OTHER = 4.0, 0.0, 1.0
# v1 (manifest 25d92f1e...) was rendered first; one v1 train page image was displayed to the author's model
# provider during a visual render check. v1 is retained as an exposed render-check set and is not used.
# v2 changes only the seed namespace (same designs); its images, values and transcripts are never displayed.
GENERATOR = "wp49-fixtures/2"

# Public family designs. Train and validation families share no font, and no (ruling, suffix, field
# columns, heading alignment) combination, so validation measures transfer across design families.
FAMILIES = {
    "T1": dict(split="train", pages=4, font="arial.ttf", bold="arialbd.ttf", align="left", subtitle=True,
               ruled=False, suffix=":", cols={"Reference": "L", "Amount": "R"}, rows=4, xs=(200, 700, 1330, 1830)),
    "T2": dict(split="train", pages=4, font="verdana.ttf", bold="verdanab.ttf", align="center", subtitle=False,
               ruled=True, suffix="", cols={"Reference": "R", "Amount": "L"}, rows=4, xs=(200, 760, 1330, 1890)),
    "T3": dict(split="train", pages=4, font="tahoma.ttf", bold="tahomabd.ttf", align="left", subtitle=True,
               ruled=True, suffix=":", cols={"Reference": "L", "Amount": "L"}, rows=5, xs=(220, 720, 1350, 1850)),
    "T4": dict(split="train", pages=4, font="segoeui.ttf", bold="seguisb.ttf", align="center", subtitle=True,
               ruled=False, suffix="", cols={"Reference": "R", "Amount": "R"}, rows=5, xs=(200, 680, 1300, 1800)),
    "V1": dict(split="val", pages=3, font="calibri.ttf", bold="calibrib.ttf", align="left", subtitle=False,
               ruled=True, suffix=":", cols={"Reference": "L", "Amount": "R"}, rows=3, xs=(240, 740, 1360, 1860)),
    "V2": dict(split="val", pages=3, font="trebuc.ttf", bold="trebucbd.ttf", align="center", subtitle=True,
               ruled=False, suffix=":", cols={"Reference": "R", "Amount": "L"}, rows=4, xs=(210, 730, 1340, 1860)),
}
SIZES = dict(head=66, sub=46, body=46, foot=40)
PITCH, TOP_Y = 104, 470
NAMES1 = ["NORTHWIND", "HARBORLINE", "SUMMIT", "LAKESIDE", "GRANITE", "BRIGHTWATER", "PINECREST",
          "COPPERFIELD", "REDWOOD", "SILVERLINE", "EASTGATE", "FAIRMONT"]
NAMES2 = ["SUPPLY", "TRADING", "LOGISTICS", "SERVICES", "OUTFITTERS", "HOLDINGS", "PARTNERS", "DISTRIBUTION"]
NAMES3 = ["CO.", "LLC", "INC.", "GROUP"]
SUBTITLES = ["Transaction Record", "Payment Transaction Summary", "Transaction Detail", "Settlement Record"]
FOOTERS = ["Retain this record for your files.", "Questions? Contact the accounts desk.",
           "Generated for internal reconciliation.", "Keep a copy with your monthly statement."]
DISTRACTORS = ["Date", "Account", "Batch", "Terminal", "Branch", "Status", "Method", "Operator",
               "Ticket", "Region", "Channel", "Fee", "Posted", "Approval", "Store", "Clerk"]


def _page_rng(page_id):
    return random.Random(int.from_bytes(hashlib.sha256(f"{GENERATOR}/{page_id}".encode()).digest()[:8], "big"))


def _reference(rng):
    return ("0" + f"{rng.randrange(0, 1000):03d}") if rng.random() < 0.4 else str(rng.randrange(1000, 10000))


def _amount(rng):
    tier = rng.choice((1, 2, 3))
    dollars = rng.randrange(1, 100) if tier == 1 else rng.randrange(100, 1000) if tier == 2 else rng.randrange(1000, 10000)
    return f"${dollars:,}.{rng.randrange(0, 100):02d}"


def _distractor_value(rng, label):
    if label in ("Date", "Posted"):
        return f"2026-{rng.randrange(1, 13):02d}-{rng.randrange(1, 29):02d}"
    if label in ("Batch", "Ticket", "Approval", "Store"):           # 4-digit codes, same shape as Reference
        return f"{rng.randrange(0, 10000):04d}"
    if label == "Fee":                                               # dollar literal, same shape as Amount
        return f"${rng.randrange(1, 60)}.{rng.randrange(0, 100):02d}"
    if label == "Account":
        return f"ACCT-{rng.randrange(0, 100000):05d}"
    if label == "Terminal":
        return f"T-{rng.randrange(1, 40):02d}"
    if label == "Status":
        return rng.choice(["Settled", "Pending", "Cleared"])
    if label == "Method":
        return rng.choice(["Wire", "Card", "ACH", "Check"])
    if label == "Channel":
        return rng.choice(["Online", "Counter", "Mobile"])
    if label == "Region":
        return rng.choice(["North", "South", "Central", "West"])
    return rng.choice(["A. Moreno", "J. Patel", "K. Osei", "L. Brandt", "R. Kim", "S. Novak"])


def norm_box(box):
    x1, y1, x2, y2 = box
    f = lambda v, s: min(999, max(0, math.floor(1000 * v / s)))
    return [f(x1, W), f(y1, H), f(x2, W), f(y2, H)]


def page_spec(page_id, family):
    """Deterministic content for one page (no rendering)."""
    fam = FAMILIES[family]
    rng = _page_rng(page_id)
    heading = f"{rng.choice(NAMES1)} {rng.choice(NAMES2)} {rng.choice(NAMES3)}"
    truth = {"Reference": _reference(rng), "Amount": _amount(rng)}
    rows = fam["rows"]
    slots = {(c, r): None for c in "LR" for r in range(rows)}
    for field in FIELDS:
        free = [r for r in range(rows) if slots[(fam["cols"][field], r)] is None]
        slots[(fam["cols"][field], rng.choice(free))] = field
    labels = rng.sample(DISTRACTORS, sum(v is None for v in slots.values()))
    pairs = {}
    for key in sorted(slots):
        field = slots[key]
        if field:
            pairs[key] = (field, field, truth[field])
        else:
            label = labels.pop()
            value = _distractor_value(rng, label)
            while value in truth.values():
                value = _distractor_value(rng, label)
            pairs[key] = (None, label, value)
    return {"page_id": page_id, "family": family, "heading": heading,
            "subtitle": rng.choice(SUBTITLES) if fam["subtitle"] else None,
            "footer": rng.choice(FOOTERS), "truth": truth,
            "pairs": [[c, r, f, l, v] for (c, r), (f, l, v) in sorted(pairs.items())]}


def render(spec):
    from PIL import Image, ImageDraw, ImageFont
    fam = FAMILIES[spec["family"]]
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    font = lambda name, size: ImageFont.truetype(str(FONT_DIR / name), size)
    f_head, f_sub = font(fam["bold"], SIZES["head"]), font(fam["font"], SIZES["sub"])
    f_body, f_foot = font(fam["font"], SIZES["body"]), font(fam["font"], SIZES["foot"])
    blocks = []

    def put(xy, text, f, btype, role, field=None):
        draw.text(xy, text, font=f, fill=INK)
        box = list(draw.textbbox(xy, text, font=f))
        blocks.append({"type": btype, "text": text, "bbox_px": box, "bbox_norm": norm_box(box),
                       "role": role, "field": field})

    width = draw.textlength(spec["heading"], font=f_head)
    hx = 200 if fam["align"] == "left" else round((W - width) / 2)
    put((hx, 180), spec["heading"], f_head, "title", "heading")
    if spec["subtitle"]:
        put((hx if fam["align"] == "left" else round((W - draw.textlength(spec["subtitle"], font=f_sub)) / 2), 290),
            spec["subtitle"], f_sub, "text", "subtitle")
    xl, xv, xl2, xv2 = fam["xs"]
    ordered = sorted(spec["pairs"], key=lambda p: (p[0], p[1]))         # left column top-down, then right
    for col, row, field, label, value in ordered:
        y = TOP_Y + row * PITCH
        lx, vx = (xl, xv) if col == "L" else (xl2, xv2)
        put((lx, y), label + fam["suffix"], f_body, "text", "label", field)
        put((vx, y), value, f_body, "text", "value", field)
        if fam["ruled"]:
            draw.line([(lx, y + 78), (lx + 1000, y + 78)], fill=RULE, width=3)
    put((200, TOP_Y + fam["rows"] * PITCH + 160), spec["footer"], f_foot, "text", "footer")
    return img, blocks


def transcript(blocks):
    """Native serialisation plus character spans of box coordinates and assigned field values."""
    text, boxes, values = "<PAGE>", [], []
    for i, b in enumerate(blocks):
        if i:
            text += "\n"
        text += "<BLOCK>" + b["type"]
        start = len(text)
        text += "[" + ", ".join(str(v) for v in b["bbox_norm"]) + "]"
        boxes.append([start, len(text)])
        text += "<FORK>"
        start = len(text)
        text += b["text"]
        if b["role"] == "value" and b["field"]:
            values.append([start, len(text), b["field"]])
    return text, boxes, values


def tokenizer():
    ensure_site()
    from tokenizers import Tokenizer
    return Tokenizer.from_file(str(MODEL / "tokenizer.json"))


def targets(tok, text, boxes, values):
    enc = tok.encode(text, add_special_tokens=False)
    ids, weights, kinds = list(enc.ids), [], []
    for (a, b) in enc.offsets:
        kind = "other"
        if any(a < e and s < b for s, e in boxes):
            kind = "box"
        if any(a < e and s < b for s, e, _ in values):
            kind = "field"
        kinds.append(kind)
        weights.append({"box": LAMBDA_BOX, "field": LAMBDA_FIELD, "other": LAMBDA_OTHER}[kind])
    if tok.decode(ids, skip_special_tokens=False) != text:
        raise ValueError("tokenizer round trip")
    return {"ids": ids + [1], "weights": weights + [LAMBDA_OTHER], "kinds": kinds + ["eos"]}


def page_ids():
    out = []
    for family, fam in FAMILIES.items():
        out += [(f"{family}-p{i}", family, fam["split"]) for i in range(fam["pages"])]
    return out


def png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=6)
    return buf.getvalue()


def build(root=FIXTURES, write=True):
    ensure_site()
    tok = tokenizer()
    fonts = sorted({FAMILIES[f][k] for f in FAMILIES for k in ("font", "bold")})
    manifest = {"schema": "wp49-fixtures-manifest/1", "generator": GENERATOR, "size": [W, H],
                "lambda": {"field": LAMBDA_FIELD, "box": LAMBDA_BOX, "other": LAMBDA_OTHER},
                "families": FAMILIES, "fonts": {f: sha256_file(FONT_DIR / f) for f in fonts},
                "tokenizer_sha256": sha256_file(MODEL / "tokenizer.json"), "pages": []}
    splits = {}
    if write:
        root = Path(root)
        for sub in ("train", "val", "truth", "targets"):
            (root / sub).mkdir(parents=True, exist_ok=False)
    for page_id, family, split in page_ids():
        spec = page_spec(page_id, family)
        img, blocks = render(spec)
        text, boxes, values = transcript(blocks)
        tgt = targets(tok, text, boxes, values)
        png = png_bytes(img)
        truth = {"schema": "wp49-truth/1", "page_id": page_id, "family": family, "split": split,
                 "image": page_id + ".png", "image_sha256": sha256_bytes(png),
                 "rgb_sha256": sha256_bytes(img.tobytes()), "size": [W, H],
                 "fields": {f: {"value": spec["truth"][f],
                                "label_bbox_px": next(b["bbox_px"] for b in blocks if b["role"] == "label" and b["field"] == f),
                                "value_bbox_px": next(b["bbox_px"] for b in blocks if b["role"] == "value" and b["field"] == f)}
                            for f in FIELDS},
                 "blocks": blocks, "transcript": text}
        target = {"schema": "wp49-target/1", "page_id": page_id, "transcript_sha256": sha256_bytes(text.encode()),
                  **tgt, "n_tokens": len(tgt["ids"]), "n_field": tgt["kinds"].count("field"),
                  "n_box": tgt["kinds"].count("box")}
        row = {"page_id": page_id, "family": family, "split": split, "image_sha256": truth["image_sha256"],
               "rgb_sha256": truth["rgb_sha256"], "truth_sha256": sha256_bytes(canon(truth)),
               "target_sha256": sha256_bytes(canon(target)), "n_target_tokens": target["n_tokens"],
               "n_field_tokens": target["n_field"], "n_box_tokens": target["n_box"], "png_bytes": len(png)}
        manifest["pages"].append(row)
        splits.setdefault(split, []).append({"id": page_id, "image": page_id + ".png"})
        if write:
            (root / split / (page_id + ".png")).write_bytes(png)
            write_new(root / "truth" / (page_id + ".json"), truth)
            write_new(root / "targets" / (page_id + ".json"), target)
    if write:
        for split, pages in splits.items():
            write_new(root / split / "pages.json", {"pages": pages})
        manifest["pages_json_sha256"] = {s: sha256_file(root / s / "pages.json") for s in splits}
        write_new(root / "manifest.json", manifest)
    else:
        manifest["pages_json_sha256"] = {s: sha256_bytes(canon({"pages": p})) for s, p in splits.items()}
    return manifest


def public_commitment(manifest, manifest_sha):
    """Hashes and designs only; no literal values, transcripts or images."""
    return {"schema": "wp49-fixtures-commitment/1", "manifest_sha256": manifest_sha,
            "generator": manifest["generator"], "size": manifest["size"], "lambda": manifest["lambda"],
            "families": manifest["families"], "fonts_sha256": manifest["fonts"],
            "tokenizer_sha256": manifest["tokenizer_sha256"], "pages_json_sha256": manifest["pages_json_sha256"],
            "pages": [{k: p[k] for k in ("page_id", "family", "split", "image_sha256", "rgb_sha256", "truth_sha256",
                                         "target_sha256", "n_target_tokens", "n_field_tokens", "n_box_tokens")}
                      for p in manifest["pages"]]}
