"""WP-0050 located-reading, termination and field-ownership analysis (author implementation; CPU, offline).

Standard library only, except check-truth --images (Pillow + NumPy, imported lazily). The frozen end-to-end
selector is WP-0049 scorer.bind (author v2), imported in place; it never sees truth. Truth is used only to
score. Readings, raw text and page ids appear only in the private detail output; --public writes a
redacted summary (codes and counts, units named U1..Un by frozen order).

Conventions (pinned before any fresh output exists)
  * Truth boxes: half-open source pixels [x0, y0, x1, y1), origin top-left, x right, y down.
  * Native boxes: integers on the native 0..999 scale. Primary transform (the native draw_bounding_boxes
    rule of the pinned modeling_unlimitedocr.py): x = v * W / 999, y = v * H / 999 (W, H source pixels).
    Sensitivity transform 'letterbox' maps through the ImageOps.pad 1024 canvas the encoder actually saw;
    analyses report it separately and never mix the two.
  * A native element e "covers" a truth item i when o(i, e) = |b_i n m_e| / |b_i| >= TAU (0.5).
  * Literal exactness = string equality after strip(); table cells are HTML-unescaped by the frozen parser.
"""
import argparse
import html
import json
from pathlib import Path
import re
import sys

import w50

w50.wp49(check_tree=False)
import scorer  # noqa: E402  (WP-0049, pinned tree verified by tests and the CLI)

TAU = 0.5
ROLES = ("label", "value", "distractor", "content")
FIELDS = w50.FIELDS
OBSERVED = ("exact", "wrong")
CONTRASTS = (  # (name, control (checkpoint, arm), treatment)
    ("theta0_stock__fitted_stock", ("theta0", "stock"), ("fitted", "stock")),
    ("theta0_stock__theta0_duplicate", ("theta0", "stock"), ("theta0", "duplicate")),
    ("fitted_stock__fitted_duplicate", ("fitted", "stock"), ("fitted", "duplicate")),
    ("theta0_duplicate__theta0_repeat", ("theta0", "duplicate"), ("theta0", "repeat")),
    ("fitted_duplicate__fitted_repeat", ("fitted", "duplicate"), ("fitted", "repeat")),
    ("theta0_stock__fitted_repeat", ("theta0", "stock"), ("fitted", "repeat")),
)
CK = {"theta0-stock": "theta0", "theta0": "theta0", "fitted": "fitted"}


# --- truth integrity ---------------------------------------------------------------------------------------
def _box_ok(b, w, h):
    return (isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)
            and 0 <= b[0] < b[2] <= w and 0 <= b[1] < b[3] <= h)


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def inter(a, b):
    return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def check_truth(truth, images=None, ink=160, line_px=2):
    """Structural (and optionally raster) integrity. Returns {page_id: [error codes]} plus counts; never text."""
    out = {"pages": {}, "ok": True}
    pages = truth.get("pages")
    if not isinstance(pages, dict) or not pages:
        return {"pages": {}, "ok": False, "errors": ["no pages"]}
    for pid, p in pages.items():
        err = []
        w, h = p.get("width"), p.get("height")
        items = p.get("items") or []
        ids = [i.get("id") for i in items]
        if not (isinstance(w, int) and isinstance(h, int) and w > 0 and h > 0):
            err.append("size")
        if len(set(ids)) != len(ids) or not items:
            err.append("item_ids")
        by = {i.get("id"): i for i in items}
        for i in items:
            if i.get("role") not in ROLES:
                err.append("role:" + str(i.get("id")))
            if i.get("owner") not in (*FIELDS, None):
                err.append("owner:" + str(i.get("id")))
            if i.get("role") in ("label", "value") and i.get("owner") not in FIELDS:
                err.append("target_owner:" + str(i.get("id")))
            if not isinstance(i.get("text"), str) or not i["text"].strip() or i["text"] != i["text"].strip():
                err.append("text:" + str(i.get("id")))
            if not _box_ok(i.get("box"), w or 0, h or 0):
                err.append("box:" + str(i.get("id")))
        for f in FIELDS:
            spec = (p.get("fields") or {}).get(f) or {}
            lab, val = by.get(spec.get("label_id")), by.get(spec.get("value_id"))
            if lab is None or lab.get("role") != "label" or lab.get("owner") != f:
                err.append("field_label:" + f)
            if val is None or val.get("role") != "value" or val.get("owner") != f:
                err.append("field_value:" + f)
            if lab and val and _box_ok(lab.get("box"), w or 0, h or 0) and _box_ok(val.get("box"), w or 0, h or 0) \
                    and inter(lab["box"], val["box"]) > 0:
                err.append("label_value_overlap:" + f)
        counts = {r: sum(i.get("role") == r for i in items) for r in ROLES}
        rec = {"errors": err, "counts": counts, "stratum": p.get("stratum"), "family": p.get("family")}
        if images is not None and not err:
            rec["raster"] = raster_check(p, Path(images), pid, ink, line_px)
            err += rec["raster"]["errors"]
        out["pages"][pid] = rec
        out["ok"] = out["ok"] and not err
    return out


def raster_check(p, images, pid, ink=160, line_px=2):
    """Independent raster grounding: every declared box contains ink; no text-like ink component lies
    outside all boxes (completeness) or crosses a box edge (clipping). Components thinner than line_px
    in either dimension are treated as rules and reported separately. Counts only."""
    w50.ensure_site()
    import numpy as np
    from PIL import Image
    spec = w50.read_json(images / "pages.json")
    entry = next((e for e in spec["pages"] if e["id"] == pid), None)
    if entry is None:
        return {"errors": ["image_missing"]}
    data = (images / entry["image"]).read_bytes()
    err = []
    if w50.sha256_bytes(data) != entry.get("sha256"):
        err.append("image_sha256")
    im = Image.open(images / entry["image"])
    if im.format != "PNG" or im.mode != "RGB":
        err.append("not_rgb_png")
    if im.size != (p["width"], p["height"]):
        err.append("image_size")
        return {"errors": err}
    a = np.asarray(im.convert("RGB"), dtype=np.int32)
    lum = (299 * a[..., 0] + 587 * a[..., 1] + 114 * a[..., 2]) // 1000
    mask = lum < ink
    cover = np.zeros(mask.shape, dtype=bool)
    empty = []
    for i in p["items"]:
        x0, y0, x1, y1 = i["box"]
        cover[y0:y1, x0:x1] = True
        if not mask[y0:y1, x0:x1].any():
            empty.append(i["id"])
    comps = components(mask)
    outside = clipped = rules = 0
    boxes = [i["box"] for i in p["items"]]
    for (cx0, cy0, cx1, cy1), pix in comps:
        line = (cx1 - cx0) <= line_px or (cy1 - cy0) <= line_px
        inside = [b for b in boxes if b[0] <= cx0 and b[1] <= cy0 and cx1 <= b[2] and cy1 <= b[3]]
        touching = any(cx0 < b[2] and b[0] < cx1 and cy0 < b[3] and b[1] < cy1 for b in boxes)
        if inside:
            continue
        if line:
            rules += 1
        elif touching:
            clipped += 1
        else:
            outside += 1
    if empty:
        err.append("box_without_ink")
    if outside:
        err.append("undeclared_ink_component")
    if clipped:
        err.append("clipped_component")
    return {"errors": err, "empty_boxes": len(empty), "components": len(comps), "outside": outside,
            "clipped": clipped, "rule_like": rules, "ink_pixels": int(mask.sum()),
            "uncovered_ink_fraction": float((mask & ~cover).sum() / max(1, mask.sum()))}


def components(mask):
    """8-connected ink components as ([x0, y0, x1, y1) half-open, pixel count). Iterative, no SciPy."""
    w50.ensure_site()
    import numpy as np
    seen = np.zeros(mask.shape, dtype=bool)
    H, W = mask.shape
    out = []
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if seen[y, x]:
            continue
        stack, seen[y, x] = [(y, x)], True
        x0, y0, x1, y1, n = x, y, x + 1, y + 1, 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            x0, y0, x1, y1 = min(x0, cx), min(y0, cy), max(x1, cx + 1), max(y1, cy + 1)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        out.append(([x0, y0, x1, y1], n))
    return out


# --- native output parsing and geometry ------------------------------------------------------------------
HEAD_RE = re.compile(r"^(?P<type>[^\[<]*?)\s*(?:<LEVEL(?P<level>\d+)>)?\s*(?:<BBOX>)?\s*\[(?P<box>[^\]]*)\]\s*(?:</BBOX>)?$")
DET_RE = re.compile(r"<\|ref\|>(.*?)<\|/ref\|><\|det\|>\s*\[\[?([^\]]*)\]\]?\s*<\|/det\|>", re.S)


def parse_box(s):
    try:
        v = [int(x) for x in s.split(",")]
    except ValueError:
        return None, "box_unparsed"
    if len(v) != 4:
        return None, "box_arity"
    if not (all(0 <= x <= 999 for x in v) and v[0] < v[2] and v[1] < v[3]):
        return None, "box_invalid"
    return v, None


def elements(raw):
    """Native elements: {idx, type, level, box (0..999) or None, flag, units (stripped lines or cells),
    table: bool, syntax}. Handles <PAGE>, <BLOCK>type<LEVELn>[box]<FORK>body (optionally <BBOX>-wrapped),
    the <|ref|>..<|det|> grounding form, and plain non-spatial text."""
    out = []
    if raw is None:
        return out
    if "<|det|>" in raw and "<BLOCK>" not in raw:
        for m in DET_RE.finditer(raw):
            box, flag = parse_box(m.group(2))
            out.append({"type": "ref", "level": None, "box": box, "flag": flag, "units": [m.group(1).strip()],
                        "table": False, "syntax": "det"})
    else:
        for page in raw.split("<PAGE>"):
            if "<BLOCK>" not in page:
                out += [{"type": "line", "level": None, "box": None, "flag": "nonspatial", "units": [ln.strip()],
                         "table": False, "syntax": "plain"} for ln in page.split("\n") if ln.strip()]
                continue
            for chunk in page.split("<BLOCK>"):
                if not chunk.strip():
                    continue
                head, sep, body = chunk.partition("<FORK>")
                if not sep:
                    head, body = "", chunk
                m = HEAD_RE.match(head.strip())
                box, flag = parse_box(m.group("box")) if m else (None, "head_unparsed")
                if "<table" in body:
                    rows = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in scorer.CELL_RE.findall(r)]
                            for r in scorer.ROW_RE.findall(body)]
                    units, table = [c for r in rows for c in r if c], True
                else:
                    units, table = [ln.strip() for ln in body.split("\n") if ln.strip()], False
                out.append({"type": (m.group("type").strip() if m else head.strip()) or "unknown",
                            "level": int(m.group("level")) if m and m.group("level") else None,
                            "box": box, "flag": flag, "units": units, "table": table, "syntax": "block"})
    for i, e in enumerate(out):
        e["idx"] = i
    return out


def to_px(box, W, H, convention="native-draw"):
    """Native 0..999 box -> source-pixel float box."""
    if box is None:
        return None
    if convention == "native-draw":
        return [box[0] * W / 999, box[1] * H / 999, box[2] * W / 999, box[3] * H / 999]
    if convention == "letterbox":   # PIL ImageOps.pad(image, (1024, 1024)) with centering 0.5
        if W / H > 1:
            nw, nh = 1024, round(H / W * 1024)
        else:
            nw, nh = round(W / H * 1024), 1024
        ox, oy, s = round((1024 - nw) * 0.5), round((1024 - nh) * 0.5), nw / W
        return [((v * 1024 / 999) - (ox if j % 2 == 0 else oy)) / s for j, v in enumerate(box)]
    raise ValueError(convention)


def cover(item_box, elem_px):
    a = area(item_box)
    return inter(item_box, elem_px) / a if a and elem_px is not None else 0.0


# --- located reading -------------------------------------------------------------------------------------
def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def label_core(text):
    return text.strip().rstrip(":").strip()


def anchored(units, label_text):
    """Readings attributable by the truth label's own anchor inside one element (scoring only):
    inline 'LABEL[:] value' (value ends at 2+ spaces, a tab or ' | ', as the frozen B1 rule), or a
    label-only unit followed by the next unit. Returns the list of anchored readings."""
    core = re.escape(label_core(label_text))
    found = []
    for j, u in enumerate(units):
        if re.fullmatch(rf"\s*{core}\s*:?\s*", u, re.I):
            if j + 1 < len(units):
                found.append(units[j + 1].strip())
            continue
        m = re.fullmatch(rf"\s*{core}(?:\s*:\s*|\s+)(\S.*?)\s*", u, re.I | re.S)
        if m:
            found.append(re.split(r"\s{2,}|\t|\s\|\s", m.group(1))[0].strip())
    return found


def token_count(hay, needle):
    return len(re.findall(rf"(?<![\w]){re.escape(needle)}(?![\w])", hay))


def read_target(target, page, elems, px, last_idx=None):
    """Located reading of one truth item. Returns {cls, reading, kind, flags, geom, n_aligned}.
    cls: exact | wrong | exact_merged | unobservable_merged | empty | ambiguous | partial | missing |
    missing_unboxed | nonspatial (| truncated_prefix in diagnostics)."""
    items = page["items"]
    label = next((i for i in items if i["role"] == "label" and i["owner"] == target["owner"]), None)
    boxed = [e for e in elems if px[e["idx"]] is not None]
    flags = []
    if not boxed:
        return {"cls": "nonspatial" if elems else "missing", "reading": None, "kind": None, "flags": flags,
                "geom": "nonspatial" if elems else "absent", "n_aligned": 0}
    cov = {e["idx"]: cover(target["box"], px[e["idx"]]) for e in boxed}
    best = max(cov.values())
    aligned = [e for e in boxed if cov[e["idx"]] >= TAU]
    geom = "total" if aligned else "partial" if best > 0 else "absent"
    if not aligned:
        cls = "partial" if best > 0 else ("missing_unboxed" if len(boxed) < len(elems) else "missing")
        return {"cls": cls, "reading": None, "kind": None, "flags": flags, "geom": geom, "n_aligned": 0}
    obs = []
    for e in aligned:
        members = {i["id"] for i in items if cover(i["box"], px[e["idx"]]) >= TAU}
        others = members - {target["id"]} - ({label["id"]} if label else set())
        if members == {target["id"]}:
            kind = "isolated"
            reading = e["units"][0] if len(e["units"]) == 1 else ("\n".join(e["units"]) if e["units"] else "")
            if len(e["units"]) > 1:
                flags.append("multiunit")
        else:
            got = anchored(e["units"], label["text"]) if label else []
            if len(got) == 1:
                kind, reading = ("anchored" if not others else "anchored_merged"), got[0]
            elif len(got) > 1:
                kind, reading = "anchor_tie", None
            else:
                text = "\n".join(e["units"])
                kind = "merged"
                reading = target["text"] if token_count(text, target["text"]) == 1 else None
        if others:
            flags.append("merged:%d" % len(others))
        if last_idx is not None and e["idx"] == last_idx:
            flags.append("final_element")
        obs.append((e, kind, reading))
    observed = [(e, k, r) for e, k, r in obs if k in ("isolated", "anchored", "anchored_merged") and r is not None]
    res = {"geom": geom, "n_aligned": len(aligned), "flags": sorted(set(flags))}
    if len(observed) > 1:
        if len({r for _, _, r in observed}) > 1:
            return {**res, "cls": "ambiguous", "reading": None, "kind": "spatial_tie"}
        res["flags"] = sorted(set(flags) | {"repeated_location"})
    if observed:
        e, kind, reading = observed[0]
        if reading == "":
            return {**res, "cls": "empty", "reading": "", "kind": kind}
        if reading == target["text"]:
            return {**res, "cls": "exact", "reading": reading, "kind": kind}
        if "final_element" in res["flags"] and target["text"].startswith(reading):
            return {**res, "cls": "truncated_prefix", "reading": reading, "kind": kind}
        return {**res, "cls": "wrong", "reading": reading, "kind": kind,
                "wrong_kind": wrong_kind(reading, target, items)}
    if any(k == "anchor_tie" for _, k, _ in obs):
        return {**res, "cls": "ambiguous", "reading": None, "kind": "anchor_tie"}
    if any(k == "merged" and r is not None for _, k, r in obs):
        return {**res, "cls": "exact_merged", "reading": target["text"], "kind": "merged"}
    return {**res, "cls": "unobservable_merged", "reading": None, "kind": "merged"}


def wrong_kind(reading, target, items):
    if any(i["text"] == reading for i in items if i["id"] != target["id"]):
        return "other_item"
    t = target["text"]
    return "glyph" if levenshtein(reading, t) <= max(1, int(0.34 * len(t))) else "whole"


# --- end-to-end selection and provenance ------------------------------------------------------------------
def evidence_block(raw, label, binding):
    """The frozen parser's block that supplied a posted binding (blind; no truth). Returns (block, how)."""
    blocks = scorer.parse_blocks(raw)
    text_blocks = [b for b in blocks if b["rows"] is None]
    rule = binding["rules"][0] if binding.get("rules") else None
    cands = []
    for i, b in enumerate(blocks):
        if rule == "B1":
            units = [c for r in b["rows"] for c in r] if b["rows"] is not None else b["text"].split("\n")
            if any(scorer.inline_value(u, label) is not None for u in units):
                cands.append((b, "B1"))
        elif rule in ("B3", "B4") and b["rows"] is not None:
            if any(scorer.is_label(c, label) for r in b["rows"] for c in r):
                cands.append((b, rule))
        elif rule == "B5" and b["rows"] is None:
            lines = b["text"].split("\n")
            if len(lines) > 1 and any(scorer.is_label(ln, label) for ln in lines):
                cands.append((b, "B5"))
        elif rule == "B2" and b["rows"] is None and "\n" not in b["text"] and scorer.is_label(b["text"], label):
            if b["box"] is None:
                nxt = next((c for c in blocks[i + 1:] if c["page"] == b["page"]), None)
                cands.append((nxt, "B2-next"))
            else:
                cands.append((scorer._right_or_below(b, text_blocks), "B2-geom"))
    cands = [c for c in cands if c[0] is not None]
    if len(cands) != 1:
        return None, "provenance_%d" % len(cands)
    return cands[0]


def region_class(field, region_px, page):
    if region_px is None:
        return "nonspatial"
    m = [i for i in page["items"] if cover(i["box"], region_px) >= TAU]
    own = any(i["role"] == "value" and i["owner"] == field for i in m)
    other_val = any(i["role"] == "value" and i["owner"] != field for i in m)
    distr = any(i["role"] == "distractor" for i in m)
    if own and (other_val or distr):
        return "merged_multi"
    if own:
        return "own_value"
    if other_val:
        return "wrong_owner"
    if distr:
        return "distractor"
    if any(i["role"] == "label" for i in m):
        return "label_only"
    return "content_only" if m else "unlocated"


def end_to_end(raw, page, field, W, H, convention):
    b = scorer.bind(raw)[field]
    if b["status"] != "posted":
        return {"code": "A", "why": b["status"], "value": None, "region": None, "how": None}
    blk, how = evidence_block(raw, field, b)
    region = to_px(blk["box"], W, H, convention) if blk is not None else None
    rc = region_class(field, region, page) if blk is not None else how
    truth = next(i for i in page["items"] if i["id"] == page["fields"][field]["value_id"])["text"]
    code = "C" if b["value"] == truth else "X"
    return {"code": code, "why": "+".join(b["rules"]), "value": b["value"], "region": rc, "how": how,
            "strict": code == "C" and rc == "own_value"}


# --- per-row analysis --------------------------------------------------------------------------------------
def termination(row):
    if row is None:
        return "missing_row"
    if row.get("status") == "ok" and row.get("finish_reason") == "stop":
        return "stop"
    return {"length": "cap", "halted": "halted"}.get(row.get("status"), "error")


def analyse_text(raw, page, convention):
    W, H = page["width"], page["height"]
    el = elements(raw)
    px = {e["idx"]: to_px(e["box"], W, H, convention) for e in el}
    items = page["items"]
    cov_total = [i for i in items if any(cover(i["box"], p) >= TAU for p in px.values() if p is not None)]
    cov_part = [i for i in items if i not in cov_total and any(cover(i["box"], p) > 0 for p in px.values() if p is not None)]
    unaligned = sum(1 for e in el if px[e["idx"]] is not None
                    and not any(cover(i["box"], px[e["idx"]]) > 0 for i in items))
    fields = {}
    for f in FIELDS:
        v = next(i for i in items if i["id"] == page["fields"][f]["value_id"])
        lab = next(i for i in items if i["id"] == page["fields"][f]["label_id"])
        fields[f] = {"value": read_target(v, page, el, px, last_idx=len(el) - 1 if el else None),
                     "label_geom": read_target(lab, page, el, px)["geom"],
                     "e2e": end_to_end(raw, page, f, W, H, convention)}
    return {"elements": len(el), "boxed": sum(p is not None for p in px.values()),
            "items": len(items), "covered_total": len(cov_total), "covered_partial": len(cov_part),
            "unaligned_elements": unaligned, "fields": fields}


def analyse_row(row, page, convention="native-draw"):
    term = termination(row)
    rec = {"termination": term, "n_tokens": (row or {}).get("n_tokens"), "wall_s": (row or {}).get("wall_s"),
           "final_block_calls": (row or {}).get("final_block_calls"),
           "extra_block_calls": None if row is None or row.get("final_block_calls") is None
           or row.get("model_forward_calls") is None else row["final_block_calls"] - row["model_forward_calls"],
           "bookkeeping_s": ((row or {}).get("depth") or {}).get("bookkeeping_s"),
           "token_ids_sha256": (row or {}).get("token_ids_sha256"),
           "committed_state_sha256": ((row or {}).get("depth") or {}).get("committed_state_sha256")}
    if term == "stop":
        rec["authoritative"] = analyse_text(row["raw_text"], page, convention)
    else:
        rec["authoritative"] = None
        if row is not None and row.get("raw_text"):
            rec["diagnostic_prefix"] = analyse_text(row["raw_text"], page, convention)
    return rec


def field_view(rec, f):
    """(located cls, e2e code, region, wrong_kind) authoritative; F for failed rows."""
    a = rec["authoritative"]
    if a is None:
        return {"cls": "F", "code": "F", "region": None, "reading": None, "strict": False, "abstain": None,
                "kind": None, "unique": False, "wrong_kind": None}
    v, e = a["fields"][f]["value"], a["fields"][f]["e2e"]
    return {"cls": v["cls"], "code": e["code"], "region": e["region"], "reading": v.get("reading"),
            "wrong_kind": v.get("wrong_kind"), "strict": bool(e.get("strict")), "abstain": e["why"] if e["code"] == "A" else None,
            "kind": v.get("kind"), "unique": "repeated_location" not in v.get("flags", ())}


# --- loading -----------------------------------------------------------------------------------------------
def load_rows(paths, label):
    """Measured rows with the given label from raw.jsonl files or unit dirs. A (page, checkpoint, arm) seen
    twice is refused (no silent overwrite); warm-ups are counted and excluded."""
    rows, warm = {}, 0
    for p in paths:
        p = Path(p)
        files = [p] if p.is_file() else sorted(p.rglob("raw.jsonl"))
        for fpath in files:
            for line in fpath.read_text(encoding="utf8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                if r.get("schema") != "wp49-raw/2":
                    raise ValueError("row schema")
                if r.get("label") == "warmup":
                    warm += 1
                    continue
                if r.get("label") != label:
                    continue
                key = (r["page_id"], CK[r["checkpoint"]], r["arm"])
                if key in rows:
                    raise ValueError("duplicate measured row " + "|".join(key))
                rows[key] = r
    return rows, warm


# --- contrasts ---------------------------------------------------------------------------------------------
LOST = ("missing", "missing_unboxed", "partial", "nonspatial", "unobservable_merged", "empty", "exact_merged",
        "ambiguous", "truncated_prefix")


def pair_events(c, t, crec, trec, f):
    """Co-occurring event tags for one field between control c and treatment t (field_view dicts)."""
    ev = set()
    stopped = crec["termination"] == "stop" and trec["termination"] == "stop"
    if crec["termination"] != "stop" and trec["termination"] == "stop":
        ev.add("recovered_termination")
        pre = (crec.get("diagnostic_prefix") or {}).get("fields", {}).get(f, {}).get("value", {}).get("cls")
        if t["cls"] == "exact":
            ev.add("exact_after_truncation_prefix_had_exact" if pre == "exact" else "added_after_truncation")
    if crec["termination"] == "stop" and trec["termination"] != "stop":
        ev.add("lost_termination")
    if stopped:
        if c["cls"] == "wrong" and t["cls"] == "exact":
            ev.add("corrected_misread")
            if c["unique"] and t["unique"]:
                ev.add("corrected_misread_unique")
        if c["cls"] in LOST and t["cls"] == "exact":
            ev.add("newly_present")
        if c["cls"] == "exact" and t["cls"] == "wrong":
            ev.add("new_misread")
        if c["cls"] == "exact" and t["cls"] in LOST:
            ev.add("lost_reading")
        if c["cls"] == "wrong" and t["cls"] == "wrong" and c["reading"] != t["reading"]:
            ev.add("changed_misread")
        if (c["cls"] == "ambiguous") != (t["cls"] == "ambiguous"):
            ev.add("pairing_ambiguity_change")
    if c["code"] != "C" and t["code"] == "C":
        ev.add("e2e_recovered")
    if c["code"] == "C" and t["code"] != "C":
        ev.add("e2e_damaged")
    if t["code"] == "X" and c["code"] != "X":
        ev.add("new_wrong_binding")
    if t["region"] in ("wrong_owner", "distractor") and c["region"] not in ("wrong_owner", "distractor"):
        ev.add("new_wrong_owner_or_distractor")
    if c["code"] in "CX" and t["code"] in "CX" and c["region"] != t["region"]:
        ev.add("changed_region")
    if c["code"] in "CX" and t["code"] == "A":
        ev.add("new_abstention")
    if c["code"] == "A" and t["code"] == "A" and c["abstain"] != t["abstain"]:
        ev.add("changed_abstention")
    return ev


def contrast(recs, pages, order, control, treatment):
    tab = {"located": {}, "e2e": {}, "termination": {}}
    events, fam, multi = {}, {}, 0
    for pid in order:
        cr, tr = recs.get((pid,) + control), recs.get((pid,) + treatment)
        key = f"{cr['termination']}>{tr['termination']}"
        tab["termination"][key] = tab["termination"].get(key, 0) + 1
        dl = de = 0
        for f in FIELDS:
            c, t = field_view(cr, f), field_view(tr, f)
            for name, a, b in (("located", c["cls"], t["cls"]), ("e2e", c["code"], t["code"])):
                k = f"{a}>{b}"
                tab[name][k] = tab[name].get(k, 0) + 1
            ev = pair_events(c, t, cr, tr, f)
            multi += len(ev) > 1
            for e in ev:
                events[e] = events.get(e, 0) + 1
            dl += (t["cls"] == "exact") - (c["cls"] == "exact")
            de += (t["code"] == "C") - (c["code"] == "C")
        fam[pid] = {"located_exact_delta": dl, "e2e_correct_delta": de}
    n = len(order)
    cnt = lambda side, pred: sum(pred(field_view(recs[(p,) + side], f)) for p in order for f in FIELDS)
    return {"field_denominator": 2 * n, "page_denominator": n, "transitions": tab, "events": events,
            "fields_with_multiple_events": multi, "family": fam,
            "equal_family_located_delta": sum(v["located_exact_delta"] for v in fam.values()) / n / 2 if n else None,
            "equal_family_e2e_delta": sum(v["e2e_correct_delta"] for v in fam.values()) / n / 2 if n else None,
            "families_up_down": {k: [sum(v[k] > 0 for v in fam.values()), sum(v[k] < 0 for v in fam.values())]
                                 for k in ("located_exact_delta", "e2e_correct_delta")},
            "control": {"located_exact": cnt(control, lambda v: v["cls"] == "exact"),
                        "e2e_C": cnt(control, lambda v: v["code"] == "C"),
                        "e2e_strict": cnt(control, lambda v: v["strict"]),
                        "stop": sum(recs[(p,) + control]["termination"] == "stop" for p in order)},
            "treatment": {"located_exact": cnt(treatment, lambda v: v["cls"] == "exact"),
                          "e2e_C": cnt(treatment, lambda v: v["code"] == "C"),
                          "e2e_strict": cnt(treatment, lambda v: v["strict"]),
                          "stop": sum(recs[(p,) + treatment]["termination"] == "stop" for p in order)}}


def parity(rows, order):
    """Observation controls (blind): observe vs stock whole output; duplicate vs observe committed trace."""
    out = {}
    for pid in order:
        for ck in w50.CHECKPOINTS:
            g = lambda arm: rows.get((pid, ck, arm))
            st, ob, du = g("stock"), g("observe"), g("duplicate")
            tr = lambda r: [[s["k"], s["token_in"], s["pos"], s["committed"]] for s in ((r or {}).get("depth") or {}).get("selected", [])]
            out[f"{pid}|{ck}"] = {
                "observe_whole_output_equals_stock": bool(st and ob and st.get("token_ids") is not None
                                                          and st.get("token_ids") == ob.get("token_ids")
                                                          and st.get("finish_reason") == ob.get("finish_reason")),
                "observe_selected": ((ob or {}).get("depth") or {}).get("n_selected"),
                "duplicate_whole_output_equals_stock": bool(st and du and st.get("token_ids") is not None
                                                            and st.get("token_ids") == du.get("token_ids")),
                "duplicate_trace_equals_observe": bool(du and ob and tr(du) and tr(du) == tr(ob)),
                "duplicate_branch_equal_all": ((du or {}).get("depth") or {}).get("branch_equal_all")}
    return out


def compute(rows_by_key, truth, order, convention="native-draw"):
    recs = {}
    for pid in order:
        for ck in w50.CHECKPOINTS:
            for arm in w50.ARMS:
                recs[(pid, ck, arm)] = analyse_row(rows_by_key.get((pid, ck, arm)), truth["pages"][pid], convention)
    primary = {(p, c, a): r for (p, c, a), r in recs.items() if a != "observe"}
    return {"convention": convention, "records": recs,
            "contrasts": {name: contrast(recs, truth["pages"], order, c, t) for name, c, t in CONTRASTS},
            "parity": parity(rows_by_key, order),
            "scheduled": len(order) * 8, "present": sum(1 for k in recs if k in rows_by_key),
            "primary_page_arms": len(primary)}


# --- recheck choice and comparison --------------------------------------------------------------------------
def select_recheck(result, order):
    """Immutable priority over the frozen order; returns only an opaque choice and reason code."""
    recs = result["records"]
    for prio, reason, test in (
            (1, "wrong_to_correct_same_location_dup_to_repeat",
             lambda c, t, cr, tr, f: "corrected_misread_unique" in pair_events(c, t, cr, tr, f)),
            (2, "new_wrong_owner_bind_dup_to_repeat", lambda c, t, cr, tr, f: t["region"] == "wrong_owner" and t["code"] in "CX"
             and c["region"] != "wrong_owner"),
            (3, "capped_to_stopped_dup_to_repeat", lambda c, t, cr, tr, f: cr["termination"] == "cap" and tr["termination"] == "stop")):
        for pid in order:
            for ck in w50.CHECKPOINTS:
                cr, tr = recs[(pid, ck, "duplicate")], recs[(pid, ck, "repeat")]
                if any(test(field_view(cr, f), field_view(tr, f), cr, tr, f) for f in FIELDS):
                    return {"page_id": pid, "priority": prio, "reason": reason}
    return {"page_id": order[0], "priority": 4, "reason": "first_family"}


def compare_recheck(primary_rows, recheck_rows, truth=None, convention="native-draw"):
    out = {}
    for key, r2 in sorted(recheck_rows.items()):
        r1 = primary_rows.get(key)
        d1, d2 = (r1 or {}).get("depth") or {}, r2.get("depth") or {}
        v = {"tokens_equal": bool(r1) and r1.get("token_ids") == r2.get("token_ids"),
             "text_equal": bool(r1) and r1.get("raw_text") == r2.get("raw_text"),
             "status_equal": bool(r1) and (r1.get("status"), r1.get("finish_reason")) == (r2.get("status"), r2.get("finish_reason")),
             "committed_state_equal": d1.get("committed_state_sha256") == d2.get("committed_state_sha256"),
             "n_selected": [d1.get("n_selected"), d2.get("n_selected")]}
        if truth is not None:
            page = truth["pages"][key[0]]
            a, b = analyse_row(r1, page, convention), analyse_row(r2, page, convention)
            v["codes_equal"] = all(
                (field_view(a, f)["cls"], field_view(a, f)["code"], field_view(a, f)["region"])
                == (field_view(b, f)["cls"], field_view(b, f)["code"], field_view(b, f)["region"]) for f in FIELDS)
        out["|".join(key)] = v
    return out


# --- redaction ---------------------------------------------------------------------------------------------
def public(result, order, truth):
    """Counts only. Units are renamed U1..Un by frozen order; readings, values, ids and text removed."""
    alias = {p: f"U{i + 1}" for i, p in enumerate(order)}
    recs = {}
    for (p, c, a), r in result["records"].items():
        v = {"termination": r["termination"], "n_tokens": r["n_tokens"], "wall_s": r["wall_s"],
             "extra_block_calls": r["extra_block_calls"], "bookkeeping_s": r["bookkeeping_s"]}
        for src in ("authoritative", "diagnostic_prefix"):
            x = r.get(src)
            if x:
                v[src] = {"items": x["items"], "covered_total": x["covered_total"], "covered_partial": x["covered_partial"],
                          "unaligned_elements": x["unaligned_elements"], "elements": x["elements"], "boxed": x["boxed"],
                          "fields": {f: {"cls": x["fields"][f]["value"]["cls"],
                                         "wrong_kind": x["fields"][f]["value"].get("wrong_kind"),
                                         "flags": x["fields"][f]["value"]["flags"],
                                         "label_geom": x["fields"][f]["label_geom"],
                                         "code": x["fields"][f]["e2e"]["code"], "why": x["fields"][f]["e2e"]["why"],
                                         "region": x["fields"][f]["e2e"]["region"],
                                         "strict": x["fields"][f]["e2e"].get("strict")} for f in FIELDS}}
        recs[f"{alias[p]}|{c}|{a}"] = v
    con = json.loads(json.dumps(result["contrasts"]))
    for c in con.values():
        c["family"] = {alias[p]: v for p, v in c["family"].items()}
    return {"convention": result["convention"], "units": [{"unit": alias[p], "stratum": truth["pages"][p].get("stratum")}
                                                         for p in order],
            "records": recs, "contrasts": con,
            "parity": {f"{alias[k.split('|')[0]]}|{k.split('|')[1]}": v for k, v in result["parity"].items()},
            "scheduled": result["scheduled"], "present": result["present"]}


def _jsonable(result):
    return {**result, "records": {"|".join(k): v for k, v in result["records"].items()}}


# --- CLI ---------------------------------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(prog="located.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check-truth")
    c.add_argument("--truth", required=True)
    c.add_argument("--images")
    c.add_argument("--out", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--rows", nargs="+", required=True)
    a.add_argument("--truth", required=True)
    a.add_argument("--pages-json", required=True, help="frozen order source: the blind input pages.json")
    a.add_argument("--label", default="P")
    a.add_argument("--convention", default="native-draw", choices=("native-draw", "letterbox"))
    a.add_argument("--out-private", required=True)
    a.add_argument("--out-public")
    a.add_argument("--recheck-choice")
    r = sub.add_parser("compare-recheck")
    r.add_argument("--primary", nargs="+", required=True)
    r.add_argument("--recheck", nargs="+", required=True)
    r.add_argument("--truth")
    r.add_argument("--out", required=True)
    sub.add_parser("selftest")
    ns = ap.parse_args(argv)
    if ns.cmd == "selftest":
        import controls
        res = controls.run_all()
        print(json.dumps(res, indent=1, sort_keys=True))
        return 0 if all(v["pass"] for v in res.values()) else 1
    if ns.cmd == "check-truth":
        res = check_truth(w50.read_json(ns.truth), ns.images)
        w50.write_new(ns.out, res)
        print(json.dumps({"ok": res["ok"], "pages": len(res["pages"])}))
        return 0 if res["ok"] else 1
    if ns.cmd == "analyze":
        truth = w50.read_json(ns.truth)
        order = [p["id"] for p in w50.read_json(ns.pages_json)["pages"]]
        if sorted(order) != sorted(truth["pages"]):
            raise SystemExit("truth pages differ from the frozen order")
        rows, warm = load_rows(ns.rows, ns.label)
        res = compute(rows, truth, order, ns.convention)
        res["warmups_excluded"] = warm
        if ns.recheck_choice:
            w50.write_new(ns.recheck_choice, select_recheck(res, order))
        w50.write_new(ns.out_private, _jsonable(res))
        if ns.out_public:
            w50.write_new(ns.out_public, public(res, order, truth))
        print(json.dumps({"scheduled": res["scheduled"], "present": res["present"]}))
        return 0
    if ns.cmd == "compare-recheck":
        p, _ = load_rows(ns.primary, "P")
        q, _ = load_rows(ns.recheck, "RC")
        res = compare_recheck(p, q, w50.read_json(ns.truth) if ns.truth else None)
        w50.write_new(ns.out, res)
        print(json.dumps({"pairs": len(res), "tokens_equal": sum(v["tokens_equal"] for v in res.values())}))
        return 0


if __name__ == "__main__":
    sys.exit(main())
