"""Author-side literal field scorer for WP-0049 (stdlib only). The reviewer owns an independent scorer.

Binding contract (no fuzzy editing, no truth-based matching). From the native raw text alone, each
label L in {Reference, Amount} collects candidate literal values from four structural rules:
  B1 inline:    one block line or cell whose text is  L <':' or whitespace> value; the value ends at the
                first run of two or more spaces, a tab or ' | '
  B2 row pair:  a label-only text block with a box; the nearest text block to its right whose vertical
                centre lies within the label's row band (+-half its height); if that block is absent or
                label-like, the nearest block below that overlaps it horizontally and starts within two
                bands (stacked label/value). Without boxes: the next emitted block on the page.
  B3 table row: a label-only cell in a row containing a digit (key/value row): the next cell in the row
  B4 table col: a label-only cell in a row without digits (header row): cell k of the next row
  B5 stacked:   inside one multi-line block, a label-only line followed by another line: that next line
Label-only means the text equals L, optionally followed by ':' (case-insensitive word match). Label-like
means label-only for either field, or any text ending in ':'. A value is the candidate text stripped of
surrounding whitespace, unchanged otherwise; empty and label-like candidates are dropped.

Uniqueness (scorer v2, successor amendment 2; supersedes the 3d4b119c rule that posted repeated identical
values). Every structural occurrence of a label is a sighting, whether or not it yields a value. Exactly
one sighting with a valid value posts it; zero sightings abstain (missing); two or more sightings abstain
(duplicate_label) even when their values are identical; one sighting without a value abstains
(label_without_value); a value bound to both fields abstains both (shared_value_collision).
Outcomes: C correct post, X wrong post (critical), A abstain, F runtime failure (status != ok or a
truncated stop, or a missing scheduled row). Every assigned field stays in the denominator.
"""
import html
import math
import re

FIELDS = ("Reference", "Amount")
BLOCK_RE = re.compile(r"^(?P<type>[A-Za-z_]+)(?:<LEVEL\d+>)?\[(?P<box>\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*)\]$")
ROW_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL_RE = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.S)


def parse_blocks(raw):
    """Split native text into page-tagged blocks: {page, type, box|None, text, table_rows|None}."""
    blocks = []
    pages = raw.split("<PAGE>")
    if len(pages) > 1 and not pages[0].strip():
        pages = pages[1:]
    for p, page in enumerate(pages):
        if "<BLOCK>" not in page:
            for line in page.split("\n"):
                if line.strip():
                    blocks.append({"page": p, "type": "line", "box": None, "text": line, "rows": None})
            continue
        for chunk in page.split("<BLOCK>"):
            if not chunk.strip():
                continue
            head, sep, body = chunk.partition("<FORK>")
            if not sep:
                head, body = "", chunk
            body = body[:-1] if body.endswith("\n") else body
            m = BLOCK_RE.match(head.strip())
            box = [int(v) for v in m.group("box").split(",")] if m else None
            btype = m.group("type") if m else (head.strip() or "unknown")
            rows = None
            if "<table" in body:
                rows = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in CELL_RE.findall(r)]
                        for r in ROW_RE.findall(body)]
            blocks.append({"page": p, "type": btype, "box": box, "text": body, "rows": rows})
    return blocks


def is_label(text, label):
    return re.fullmatch(rf"\s*{label}\s*:?\s*", text, re.I) is not None


def any_label_only(text):
    return text.strip().endswith(":") or any(is_label(text, f) for f in FIELDS)


def inline_value(text, label):
    m = re.fullmatch(rf"\s*{label}(?:\s*:\s*|\s+)(\S.*?)\s*", text, re.I | re.S)
    return re.split(r"\s{2,}|\t|\s\|\s", m.group(1))[0] if m else None


def _right_or_below(b, text_blocks):
    x1, y1, x2, y2 = b["box"]
    band = max(1, y2 - y1)
    right = below = None
    for c in text_blocks:
        if c is b or c["page"] != b["page"] or c["box"] is None:
            continue
        cx1, cy1, cx2, cy2 = c["box"]
        if y1 - band / 2 <= (cy1 + cy2) / 2 <= y2 + band / 2 and cx1 >= x2 - band:
            if right is None or cx1 < right["box"][0]:
                right = c
        elif cy1 >= y2 - band / 2 and cy1 <= y2 + 2 * band and cx1 < x2 and cx2 > x1:
            if below is None or cy1 < below["box"][1]:
                below = c
    if right is not None and not any_label_only(right["text"]):
        return right
    return below


def _valid(v):
    return v is not None and v.strip() != "" and not any_label_only(v)


def sightings(blocks, label):
    """Every structural occurrence of label: [(rule, value or None)]."""
    found = []
    text_blocks = [b for b in blocks if b["rows"] is None]
    for i, b in enumerate(blocks):
        if b["rows"] is not None:
            rows = b["rows"]
            for r, row in enumerate(rows):
                keyed = any(re.search(r"\d", c) for c in row)
                for k, cell in enumerate(row):
                    v = inline_value(cell, label)
                    if v is not None:
                        found.append(("B1", v))
                    if not is_label(cell, label):
                        continue
                    if keyed:
                        found.append(("B3", row[k + 1] if k + 1 < len(row) else None))
                    else:
                        found.append(("B4", rows[r + 1][k] if r + 1 < len(rows) and k < len(rows[r + 1]) else None))
            continue
        lines = b["text"].split("\n")
        for j, line in enumerate(lines):
            v = inline_value(line, label)
            if v is not None:
                found.append(("B1", v))
            elif len(lines) > 1 and is_label(line, label):
                found.append(("B5", lines[j + 1] if j + 1 < len(lines) else None))
        if len(lines) > 1 or not is_label(b["text"], label):
            continue
        if b["box"] is None:
            nxt = next((c for c in blocks[i + 1:] if c["page"] == b["page"]), None)
            found.append(("B2", nxt["text"] if nxt is not None and nxt["rows"] is None else None))
            continue
        hit = _right_or_below(b, text_blocks)
        found.append(("B2", hit["text"] if hit is not None else None))
    return [(rule, v.strip() if _valid(v) else None) for rule, v in found]


def candidates(blocks, label):
    """Valid literal values among the sightings (kept for diagnostics)."""
    return [(rule, v) for rule, v in sightings(blocks, label) if v is not None]


def bind(raw):
    blocks = parse_blocks(raw)
    out = {}
    for label in FIELDS:
        s = sightings(blocks, label)
        rules = [r for r, _ in s]
        if not s:
            out[label] = {"status": "missing", "value": None, "rules": rules}
        elif len(s) > 1:
            out[label] = {"status": "duplicate_label", "value": None, "rules": rules, "sightings": len(s)}
        elif s[0][1] is None:
            out[label] = {"status": "label_without_value", "value": None, "rules": rules}
        else:
            out[label] = {"status": "posted", "value": s[0][1], "rules": rules}
    posted = [out[f]["value"] for f in FIELDS if out[f]["status"] == "posted"]
    if len(posted) == len(FIELDS) and len(set(posted)) < len(posted):
        for f in FIELDS:
            out[f] = {"status": "shared_value_collision", "value": None, "rules": out[f]["rules"]}
    return out


def field_outcomes(record, truth_fields):
    """record: one prediction row; truth_fields: {label: literal}. Returns {label: outcome dict}."""
    failed = record.get("status") != "ok" or record.get("finish_reason") != "stop"
    bindings = {} if failed else bind(record.get("raw_text") or "")
    res = {}
    for label in FIELDS:
        if failed:
            res[label] = {"code": "F", "value": None, "why": record.get("status") or "failed"}
            continue
        b = bindings[label]
        if b["status"] != "posted":
            res[label] = {"code": "A", "value": None, "why": b["status"]}
        else:
            res[label] = {"code": "C" if b["value"] == truth_fields[label] else "X", "value": b["value"],
                          "why": "+".join(b["rules"])}
    return res


def sign_test_upper(r_pos, n_dis):
    """One-sided exact P(Binomial(n_dis, 1/2) >= r_pos)."""
    if n_dis == 0:
        return 1.0
    return sum(math.comb(n_dis, k) for k in range(r_pos, n_dis + 1)) / 2 ** n_dis


def paired(control, treatment, families):
    """control/treatment: {(page, label): outcome dict}; families: {page: family}. Paper I accounting."""
    keys = sorted(control)
    if sorted(treatment) != keys:
        raise ValueError("paired outcome keys differ")
    codes = "CXAF"
    table = {a: {b: 0 for b in codes} for a in codes}
    fam = {}
    rec = dam = both_c = both_i = new_x = changed_same = 0
    for k in keys:
        a, b = control[k]["code"], treatment[k]["code"]
        table[a][b] += 1
        ya, yb = a == "C", b == "C"
        rec += (not ya) and yb
        dam += ya and not yb
        both_c += ya and yb
        both_i += (not ya) and (not yb)
        new_x += b == "X" and a != "X"
        changed_same += ya == yb and control[k]["value"] != treatment[k]["value"]
        f = families[k[0]]
        fam.setdefault(f, []).append(int(yb) - int(ya))
    n = len(keys)
    d = {f: sum(v) / len(v) for f, v in fam.items()}
    pos, neg = sum(v > 0 for v in d.values()), sum(v < 0 for v in d.values())
    count = lambda arm, c: sum(arm[k]["code"] == c for k in keys)
    return {"fields": n, "families": len(fam), "transition": table, "recovered": rec, "damaged": dam,
            "both_correct": both_c, "both_incorrect": both_i, "new_wrong_posts": new_x,
            "changed_string_same_correctness": changed_same,
            "delta_pooled": (rec - dam) / n if n else None,
            "delta_equal_family": sum(d.values()) / len(d) if d else None, "family_D": d,
            "families_new_wrong": sorted({families[k[0]] for k in keys
                                          if treatment[k]["code"] == "X" and control[k]["code"] != "X"}),
            "sign_test_positive_p": sign_test_upper(pos, pos + neg),
            "sign_test_negative_p": sign_test_upper(neg, pos + neg),
            "control": {c: count(control, c) for c in codes}, "treatment": {c: count(treatment, c) for c in codes},
            "coverage": {"control": sum(control[k]["code"] in "CX" for k in keys) / n if n else None,
                         "treatment": sum(treatment[k]["code"] in "CX" for k in keys) / n if n else None}}
