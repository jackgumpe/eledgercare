"""Page-bound scoring for the 192-page goods register, independent of engine identity.

As in WP-0086, literal equality folds whitespace only. Normalized words are
lowercase ASCII alphanumeric runs. Every purely numeric word is an observed
ID, including short, long and stray numbers. Preserve leading zeros. Text
is authoritative. The caller binds spans, hashes and source rasters to it.
No score establishes box accuracy or correctness of a field association.
"""

from collections import Counter, defaultdict
from math import isfinite
import re


DENSE = (2, 23, 42, 62)
EXPANDED = (1, 16, 17, 32, 33, 48, 49, 64)
SCOPES = ("within_page", "across_pages", "across_windows")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _number(value):
    return type(value) is int or (type(value) is float and isfinite(value))


def _words(text):
    return re.findall("[a-z0-9]+", text.lower())


def _distance(left, right):
    """Unit-cost word insertions, deletions and substitutions within one page."""
    if left == right:
        return 0
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for i, x in enumerate(left, 1):
        row = [i]
        for j, y in enumerate(right, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j-1] + (x != y)))
        previous = row
    return previous[-1]


def _reference(truth):
    _require(type(truth) is list and len(truth) == 192, "truth coverage")
    labels, sentences = set(), {}
    for i, row in enumerate(truth, 1):
        window = (i-1)//3 + 1
        err = f"truth page {i}"
        _require(type(row) is dict and set(row) == {"page", "case", "label", "width", "height", "lines"}
                 and type(row["page"]) is int and row["page"] == i and row["case"] == f"w{window:02d}"
                 and all(_number(row[k]) and row[k] > 0 for k in ("width", "height"))
                 and type(row["label"]) is str and re.fullmatch("[A-Za-z]+", row["label"])
                 and type(row["lines"]) is list, err)
        label = row["label"].lower()
        _require(label not in labels, f"{err} duplicate anchor")
        labels.add(label)
        order_count = 0
        for line in row["lines"]:
            _require(type(line) is list and len(line) == 4 and type(line[0]) is str
                     and line[0].strip() and all(_number(v) for v in line[1:])
                     and line[1] > 0, f"{err} line")
            text = line[0]
            if text.startswith("Order"):
                match = re.match(r"Order ([0-9]{3})\b", text)
                _require(match and re.findall("[0-9]+", text) == [match[1]], f"{err} order")
                _require(sentences.setdefault(match[1], text) == text, f"{err} inconsistent order")
                order_count += 1
            else:
                _require(not re.search(r"\d", text), f"{err} unexpected digits")
        _require(order_count == (22 if window in DENSE else 1), f"{err} order count")
    return labels


def _transcription(page, i):
    err = f"document page {i}"
    _require(type(page) is dict and set(page) == {"source_page", "output"}
             and type(page["source_page"]) is int and page["source_page"] == i, err)
    out = page["output"]
    _require(type(out) is dict and set(out) in ({"text", "spans"}, {"text", "spans", "tables"})
             and type(out["text"]) is str and type(out["spans"]) is list
             and type(out.get("tables", [])) is list, f"{err} output")
    for span in out["spans"]:
        _require(type(span) is dict and type(span.get("text")) is str
                 and type(span.get("flagged")) is bool and type(span.get("bbox")) is list
                 and len(span["bbox"]) == 4 and all(_number(v) for v in span["bbox"]), f"{err} span")
    return " ".join(out["text"].split())


def _page(row, page, labels):
    i = row["page"]
    window = (i-1)//3 + 1
    name = row["label"].lower()
    source = " ".join(" ".join(line[0].split()) for line in row["lines"])
    text = _transcription(page, i)
    ref, got = _words(source), _words(text)
    _require(labels.intersection(ref) == {name} and ref.count(name) == 2, f"truth page {i} anchors")
    anchors = sorted(labels.intersection(got))
    expected, actual = ([w for w in seq if w.isdigit()] for seq in (ref, got))
    result = dict(page=i, case=row["case"], quarter=(i-1)//48 + 1,
                  density="dense" if window in DENSE else "expanded" if window in EXPANDED else "ordinary",
                  name=name, anchors=anchors, label_count=got.count(name),
                  owned=anchors == [name] and got.count(name) == 2,
                  words=len(ref), observed=len(got), edits=_distance(ref, got),
                  literal=source == text, exact=ref == got, ids_in_order=expected == actual,
                  expected_ids=expected, actual_ids=actual,
                  missing_ids=list((Counter(expected) - Counter(actual)).elements()),
                  extra_ids=list((Counter(actual) - Counter(expected)).elements()))
    if text != source:
        pos = next((j for j, (a, b) in enumerate(zip(source, text)) if a != b), min(len(source), len(text)))
        result["first_difference"] = dict(offset=pos, expected=source[pos:pos+48], actual=text[pos:pos+48])
    return result


def _scope(pages):
    if not pages:
        return "unexpected"
    if len(pages) == 1:
        return "single"
    if len({(p-1)//3 for p in pages}) > 1:
        return "across_windows"
    return "within_page" if len(set(pages)) == 1 else "across_pages"


def _inventory(pages):
    # Invert the page ledger without collapsing repeated (page, ID) pairs.
    ledger = defaultdict(lambda: dict(expected=[], actual=[], missing=[], extra=[]))
    for page in pages:
        for kind in ("expected", "actual", "missing", "extra"):
            for code in page[kind + "_ids"]:
                ledger[code][kind].append(page["page"])
    for entry in ledger.values():
        entry["scope"] = _scope(entry["expected"])
    return dict(sorted(ledger.items()))


def _summary(pages, repeated):
    def total(key):
        return sum(p[key] for p in pages)

    expected, actual, missing, extra = (
        Counter(code for p in pages for code in p[k + "_ids"])
        for k in ("expected", "actual", "missing", "extra")
    )
    words, edits = total("words"), total("edits")
    return dict(page_count=len(pages), words=words, observed=total("observed"),
                edits=edits, word_error_pct=100*edits/words,
                literal_pages=total("literal"), exact_pages=total("exact"),
                anchor_pages=total("owned"), ids_in_order_pages=total("ids_in_order"),
                expected_ids=expected.total(), actual_ids=actual.total(),
                matched_ids=expected.total()-missing.total(),
                missing_ids=missing.total(), extra_ids=extra.total(),
                repeated_expected_ids=sum(expected[k] for k in repeated),
                repeated_missing_ids=sum(missing[k] for k in repeated),
                repeated_extra_ids=sum(extra[k] for k in repeated),
                global_missing_ids=(expected-actual).total(), global_extra_ids=(actual-expected).total())


def accuracy(doc, truth):
    """Compute JSON-safe scores. Reject malformed records, retain OCR failures.

    Each code matches min(expected, observed) times on its own page. Global
    counter differences ignore location and are separate diagnostics. Order is
    assessed independently. A swap within a page changes order only for the
    ID metrics. A move between pages causes one miss and one extra. Repetition
    classes use the broadest span of the truth occurrences and are disjoint.
    """
    _require(type(doc) is dict and set(doc) == {"outputs", "pages"}
             and type(doc["pages"]) is list and len(doc["pages"]) == 192
             and type(doc["outputs"]) is list and len(doc["outputs"]) == 64
             and all(type(h) is str and re.fullmatch("[0-9a-f]{64}", h) for h in doc["outputs"]),
             "document coverage or hashes")
    labels = _reference(truth)
    pages = [_page(t, p, labels) for t, p in zip(truth, doc["pages"], strict=True)]
    occurrences = _inventory(pages)
    repetition = {}
    repeated = set()
    for scope in SCOPES:
        ids = [code for code, entry in occurrences.items() if entry["scope"] == scope]
        repeated.update(ids)
        repetition[scope] = dict(ids=ids, **{
            kind + "_ids": sum(len(occurrences[code][kind]) for code in ids)
            for kind in ("expected", "actual", "missing", "extra")
        })
    # Each owned page has two copies of its unique label and no foreign
    # labels. Two such pages cannot have identical normalized texts.
    return dict(**_summary(pages, repeated), all_identified=all(p["owned"] for p in pages),
                mismatch_pages=[p["page"] for p in pages if not p["literal"]],
                pages=pages, occurrences=occurrences, repetition=repetition,
                quarters=[_summary([p for p in pages if p["quarter"] == q], repeated) for q in range(1, 5)],
                density={d: _summary([p for p in pages if p["density"] == d], repeated)
                         for d in ("dense", "expanded", "ordinary")})
