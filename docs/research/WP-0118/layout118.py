"""Paired synthetic windows and an offline, reference-only registration check."""

from importlib.util import module_from_spec, spec_from_file_location
from math import isfinite
from pathlib import Path


# Bind the original PDF writer without changing the caller's import path.
_source = Path(__file__).resolve().parents[1] / "WP-0113" / "fixture113.py"
_spec = spec_from_file_location("fixture113", _source)
fixture113 = module_from_spec(_spec)
_spec.loader.exec_module(fixture113)

FOLLOWING_Y = 176
SHIFT = 180
# Left, top, right, bottom tolerances in top-down PDF points.
TOLERANCE = (8, 8, 17, 8)


def material():
    """Return PDF bytes and six fresh WP-0113 truth records in source order."""
    pages = []
    plan = (("Cedar", 701, 702, 96), ("Maple", 701, 703, 126), ("Pine", 704, 705, 96))
    for case in ("aligned", "moved"):
        for label, first, second, y in plan:
            shift = SHIFT if case == "moved" and label == "Maple" else 0
            lines = [[f"Delivery note {label}", 22, 48, 56]]
            for code, baseline in ((first, y), (second, FOLLOWING_Y + shift)):
                for j, text in enumerate(fixture113._order(code, True)):
                    lines.append([text, 17, 48, baseline + 20*j])
            lines.append([f"End of delivery {label}", 17, 48, 426])
            pages.append(dict(page=len(pages)+1, case=case, label=label, width=792,
                              height=1224, lines=lines))
    return fixture113._pdf(pages), pages


# Nominal Helvetica and Helvetica-Bold advances in thousandths of an em
# for the fixture alphabet. No kerning in the writer's Tj strings.
_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_WIDTH = {
    17: dict(zip(_ALPHABET, (
        667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,
        556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,
    ), strict=True)),
    22: dict(zip(_ALPHABET, (
        722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,
        556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,
    ), strict=True)),
}
for _widths in _WIDTH.values():
    _widths.update(dict.fromkeys(" .", 278))
    _widths.update(dict.fromkeys("0123456789", 556))


def _envelope(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)]


def reference(lines):
    """Nominal text envelope in points, without consulting predicted geometry."""
    boxes = []
    for text, size, x, y in lines:
        advance = sum(_WIDTH[size][c] for c in text)
        boxes.append([x, y - 0.8*size, x + size*advance/1000, y + 0.2*size])
    return [round(v, 3) for v in _envelope(boxes)]


def _valid(box, row):
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return False
    if not all(type(v) is int or (type(v) is float and isfinite(v)) for v in box):
        return False
    l, t, r, b = box
    return 0 <= l < r <= row["width"] and 0 <= t < b <= row["height"]


def _measure(lines, box):
    ref = reference(lines)
    delta, ok = None, False
    if box is not None:
        # The strict reader projects and rounds each edge to 0.001 pt.
        delta = [round(v - a, 3) for v, a in zip(box, ref, strict=True)]
        ok = (all(abs(v) <= limit for v, limit in zip(delta, TOLERANCE, strict=True))
              and 2*round(box[3]-box[1], 3) >= round(ref[3]-ref[1], 3))
    return dict(reference=ref, observed=box, delta_pt=delta, ok=ok)


def _register(name, lines, texts, boxes):
    """Exact complete groups only. No nearest-box reassignment of wrong text."""
    phrases = [line[0] for line in lines]
    hits = [[i] for i, s in enumerate(texts) if s == " ".join(phrases)]
    if len(lines) == 2:
        hits.extend([i, i+1] for i in range(len(texts)-1) if texts[i:i+2] == phrases)
    indices = hits[0] if len(hits) == 1 else []
    found = [boxes[i] for i in indices]
    observed = _envelope(found) if found and None not in found else None
    result = _measure(lines, observed)
    parts = []
    if len(found) == 2:
        parts = [_measure([line], box) for line, box in zip(lines, found, strict=True)]
        result["ok"] = result["ok"] and all(p["ok"] for p in parts)
    return dict(name=name, hits=len(hits), indices=indices, parts=parts, **result)


def assess(row, spans):
    """Compare one trusted material() row and visible_page()['spans'].

    Missing, ambiguous or misplaced groups fail. Diagnostics retain the other
    groups. The caller separately scores strict parsing, occurrence counts,
    loops, stop conditions and whether a repeat conflict was exercised.
    """
    spans = spans if type(spans) is list else []
    texts, boxes = [], []
    for span in spans:
        text = span.get("text") if type(span) is dict else None
        box = span.get("bbox") if type(span) is dict else None
        texts.append(" ".join(text.split()) if type(text) is str else "")
        boxes.append(list(box) if _valid(box, row) else None)
    bounded = bool(boxes) and None not in boxes
    increasing = bounded and all(a[1] < b[1] for a, b in zip(boxes, boxes[1:]))
    lines = row["lines"]
    literal = " ".join(texts) == " ".join(line[0] for line in lines)
    groups = (("heading", lines[:1]), ("first", lines[1:3]),
              ("following", lines[3:5]), ("footer", lines[5:]))
    rows = [_register(name, group, texts, boxes) for name, group in groups]
    coverage = [i for r in rows for i in r["indices"]] == list(range(len(spans)))
    registered = all(r["ok"] for r in rows) and coverage
    target = rows[2]
    band = "unmatched"
    if target["observed"] is not None:
        top = target["observed"][1]
        band = "other"
        for label, y in (("aligned", FOLLOWING_Y), ("moved", FOLLOWING_Y + SHIFT)):
            if abs(round(top - (y - 0.8*17), 3)) <= TOLERANCE[1]:
                band = label
    return dict(page=row["page"], case=row["case"], ok=literal and increasing and registered,
                text_exact=literal, boxes_valid=bounded, tops_increasing=increasing,
                registered=registered, following_band=band, rows=rows)
