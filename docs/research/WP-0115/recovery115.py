"""Offline WP-0115 endpoint. Run with the archive and candidate directories."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

RESEARCH = Path(__file__).resolve().parents[1]
OLD = RESEARCH / "WP-0113"
ARCHIVE = RESEARCH / "WP-0114/evidence"
REFERENCE = {
    "w02": "561f300f5af2c9ac2142312423a7a06902a79b9496d5ae6b0c039c1288413196",
    "w23": "c79eecb905a067d926c5427fd18645f66615473fecc39b6447e475cca4c132ea",
    "w42": "3b4644c9cae06d2561d3370e7d4ca44a34af34243fb4f642aed8bfb26def907f",
    "w62": "85618c67a95ab9a0c7d576e93e124262a4f2aae59d037a3a74ebfde00bdb2dd2",
}


def digest(data):
    return sha256(data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"reference mismatch {path.name}")
    return data


pinned(RESEARCH / "WP-0086/headings.py", "4691e04a9d3bc98a625b527175024a77083eac2444aaa017497161c58008fa5e")
pinned(OLD / "raw113.py", "bd0cf881dfa6d75cf9c9eaa27211063cfe0e4a20895b791ac7f0988433b0439d")
TRUTH = json.loads(pinned(OLD / "truth.json", "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae"))
# WP-0113 binds the WP-0086 strict reader and separately verifies lossless raw slices.
_original_path = sys.path.copy()
try:
    sys.path.insert(0, str(OLD))
    import raw113
    from register113 import reader
finally:
    sys.path[:] = _original_path


def lines(text):
    """Dense fixture only. Separate the heading, period-ended sentences and closing."""
    body = " ".join(text.split())
    if not body:
        return []
    title = re.match(r"Delivery note [A-Za-z]+(?= |$)", body)
    head = [title[0]] if title else []
    rest = body[title.end():].strip() if title else body
    return head + (re.split(r"(?<=\.) ", rest) if rest else [])


def codes(text):
    return [w for w in re.findall("[a-z0-9]+", text.lower()) if w.isdigit()]


def delta(expected, observed):
    ref, got = Counter(expected), Counter(observed)
    return dict(expected=expected, observed=observed, in_order=expected == observed,
                missing=list((ref-got).elements()), extra=list((got-ref).elements()))


def raw_repeats(raw, expected):
    # This diagnostic can see a loop even if the strict parser rejected the page.
    # No payload found this way earns transcription credit.
    payload = " ".join(b.partition("<FORK>")[2] for b in raw.split("<BLOCK>"))
    counts, allowed = Counter(lines(payload)), Counter(expected)
    return {line: n for line, n in counts.items() if n > max(1, allowed[line])}


def token_loop(ids):
    """First three consecutive copies of a 1..64 ID sequence, if present."""
    for j in range(len(ids)):
        for d in range(1, min(64, (len(ids)-j)//3) + 1):
            if ids[j] == ids[j+d] and ids[j:j+d] == ids[j+d:j+2*d] == ids[j+2*d:j+3*d]:
                return dict(start=j, period=d)
    return None


def page_score(row, raw, failure=None):
    expected = [x[0] for x in row["lines"]]
    points = row["width"], row["height"]
    text, boxes = "", []
    if failure is None:
        try:
            result = reader.visible_page(raw, points)
            text, boxes = result["text"], [s["bbox"] for s in result["spans"]]
        except (RuntimeError, ValueError) as error:
            failure = str(error)
    bounded = bool(boxes) and all(0 <= x < r <= points[0] and 0 <= y < b <= points[1]
                                  for x, y, r, b in boxes)
    neighbors = list(zip(boxes, boxes[1:]))
    ordered = bool(boxes) and all(a[1] < b[1] for a, b in neighbors)
    overlaps = [i for i, (a, b) in enumerate(neighbors, 1) if a[3] > b[1]]
    observed = lines(text)
    ids = delta(codes(" ".join(expected)), codes(text))
    literal = text == " ".join(expected)
    repeated = raw_repeats(raw, expected)
    ok = (failure is None and bounded and ordered and literal and expected == observed
          and ids["in_order"] and not repeated)
    return dict(page=row["page"], failure=failure, boxes=boxes, bounded=bounded,
                tops_increasing=ordered, vertical_overlap_after=overlaps, literal=literal,
                lines=delta(expected, observed), ids=ids, raw_repeats=repeated, ok=ok)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def window(data, case, rasters):
    failure, parsed, loop = None, {}, None
    try:
        if data is None:
            raise ValueError("missing or unreadable file")
        row = json.loads(data, object_pairs_hook=unique)
        raw = row["raw"]
        if isinstance(raw, str):
            pieces = raw.split("<PAGE>")
            if len(pieces) == 4 and not pieces[0]:
                parsed = {r["page"]: "<PAGE>"+s for r, s in zip(rasters, pieces[1:], strict=True)}
        ids = row["token_ids"]
        if isinstance(ids, list) and len(ids) <= 24000 and all(type(t) is int for t in ids):
            loop = token_loop(ids)
        if (type(row["count"]) is not int or type(ids) is not list or
                row["native_match"] is not True or type(raw) is not str):
            raise ValueError("invalid native record")
        raw113.source.validate(row, case, {case: rasters})
    except (KeyError, TypeError, ValueError, AttributeError, RuntimeError, IndexError) as error:
        failure = f"{case} record error {error}"
    pages = [page_score(TRUTH[r["page"]-1], parsed.get(r["page"], ""), failure) for r in rasters]
    return dict(case=case, sha256=digest(data) if data is not None else None,
                failure=failure, token_loop=loop), pages


def duplicate_pairs(pages):
    """Count complete two-line orders on their own pages, even for repeated codes."""
    pairs = {}
    for p in pages:
        ref, got = p["lines"]["expected"], p["lines"]["observed"]
        seen = Counter(zip(got, got[1:]))
        for i in range(1, len(ref)-1, 2):
            order = ref[i], ref[i+1]
            code = codes(order[0])[0]
            item = pairs.setdefault(code, dict(expected_pages=[], retained_pages=[]))
            item["expected_pages"].append(p["page"])
            if seen[order]:
                item["retained_pages"].append(p["page"])
                seen[order] -= 1
    return {code: item for code, item in pairs.items() if len(item["expected_pages"]) > 1}


def summarize(records, refs):
    pages, windows = [], []
    for case in REFERENCE:
        win, batch = window(records[case], case, refs[case])
        windows.append(win)
        pages.extend(batch)
    totals = {}
    for field in ("ids", "lines"):
        value = {kind: sum(len(p[field][kind]) for p in pages)
                 for kind in ("expected", "observed", "missing", "extra")}
        value["matched"] = value["expected"] - value["missing"]
        value["in_order_pages"] = sum(p[field]["in_order"] for p in pages)
        totals[field] = value
    duplicates = duplicate_pairs(pages)
    return dict(windows=windows, pages=pages, **totals, duplicates=duplicates,
                retained_duplicate_occurrences=sum(len(x["retained_pages"]) for x in duplicates.values()),
                rejected_pages=[p["page"] for p in pages if p["failure"]],
                failed_pages=[p["page"] for p in pages if not p["ok"]],
                raw_repeat_pages=[p["page"] for p in pages if p["raw_repeats"]],
                token_loop_windows=[w["case"] for w in windows if w["token_loop"]])


def score(archive_dir, candidate_dir):
    """Return JSON-ready paired endpoint scores. A changed reference is an input error."""
    originals, candidates, refs = {}, {}, {}
    for case, pin in REFERENCE.items():
        name = f"output-{case}.json"
        originals[case] = pinned(Path(archive_dir) / name, pin)
        refs[case] = json.loads(originals[case])["rasters"]
        try:
            candidates[case] = (Path(candidate_dir) / name).read_bytes()
        except OSError:
            candidates[case] = None
    archive, candidate = summarize(originals, refs), summarize(candidates, refs)
    failed = [67, 124, 184]
    if archive["rejected_pages"] != failed or archive["failed_pages"] != failed:
        raise ValueError("historical control changed")
    control = originals["w02"] == candidates["w02"]
    bad = candidate["failed_pages"]
    return dict(recovered=control and not bad and not candidate["token_loop_windows"],
                control_byte_exact=control, archive=archive, candidate=candidate,
                recovered_pages=[n for n in failed if n not in bad],
                regressed_pages=[n for n in bad if n not in failed])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("candidate")
    args = parser.parse_args()
    try:
        print(json.dumps(score(args.archive, args.candidate), sort_keys=True))
    except (OSError, ValueError) as error:
        print(json.dumps(dict(recovered=False, error=str(error))))
        raise SystemExit(2)
