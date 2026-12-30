"""Read-only dense recovery and full-register acceptance for WP-0113 raw returns."""
import json
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[3]
_OLD = _ROOT / "docs/research/WP-0113"
_saved = sys.path.copy()
try:
    sys.path[:0] = [str(_OLD), str(_OLD.parent / "WP-0115")]
    import quality113
    import recovery115 as recovery
    import raw113
finally:
    sys.path[:] = _saved

_CONTROL = recovery.pinned(_OLD / "raw-evidence/output-0-1.json", recovery.REFERENCE["w02"])
_RASTERS = json.loads(recovery.pinned(_ROOT / "docs/coordination/WP-0113/rasters.json",
    "fc2973f8b31070724c65111c2cb781c882ff36612e7d63fb52789a505c87331a"))
_BAD_INPUT = (ValueError, TypeError, AttributeError, KeyError, IndexError, OverflowError, RuntimeError)


def _failure(message):
    return dict(passed=False, reasons=[message])


def _normal(data):
    try:
        row = json.loads(data, object_pairs_hook=recovery.unique)
        w = row["witness"]
        return (row["stop"] == "stop" and row["native_match"] is True and
                all(type(w[k]) is int and w[k] == v for k, v in
                    (("returned", 1), ("eos", 1), ("bail", 0))) and w["tripwire"] == [])
    except _BAD_INPUT:
        return False


def dense(records, rasters):
    """Four case-keyed byte strings. Preserve the strict recovery endpoint."""
    if type(rasters) is not dict or rasters != _RASTERS:
        return _failure("expected the complete WP-0113 raster mapping")
    if (type(records) is not dict or records.keys() != recovery.REFERENCE.keys()
            or not all(type(data) is bytes for data in records.values())):
        return _failure("expected w02, w23, w42, w62 only, each as bytes")
    try:
        result = recovery.summarize(records, rasters)
    except _BAD_INPUT as error:
        return _failure(f"invalid dense evidence: {error}")
    # summarize also validates the native witness, counts, raw hash and lossless slices.
    pages = result.pop("pages")
    reasons = []
    result["control_byte_exact"] = records["w02"] == _CONTROL
    if not result["control_byte_exact"]:
        reasons.append("w02 bytes differ from WP-0113")
    result["abnormal_stops"] = [c for c in recovery.REFERENCE if not _normal(records[c])]
    result["page_count"] = len(pages)
    result["passed_pages"] = sum(p["ok"] for p in pages)
    result["nonliteral_pages"] = [p["page"] for p in pages if not p["literal"]]
    if result["page_count"] != 12 or result["passed_pages"] != 12:
        reasons.append("incomplete strict page recovery")
    for key in ("abnormal_stops", "rejected_pages", "failed_pages", "raw_repeat_pages",
                "token_loop_windows"):
        if result[key]:
            reasons.append(key)
    for field, n in (("ids", 264), ("lines", 552)):
        counts = result[field]
        if (counts["expected"] != n or counts["observed"] != n or counts["matched"] != n
                or counts["missing"] or counts["extra"] or counts["in_order_pages"] != 12):
            reasons.append(f"incomplete or unordered {field}")
    if (result["retained_duplicate_occurrences"] != 16 or
            any(d["expected_pages"] != d["retained_pages"] for d in result["duplicates"].values())):
        reasons.append("lost repeated order pairs")
    return dict(passed=not reasons, reasons=reasons, **result)


def full(document, rasters):
    """Score assembled raw pages. Literal and normalized word errors are diagnostics."""
    if type(rasters) is not dict or rasters != _RASTERS:
        return _failure("expected the complete WP-0113 raster mapping")
    if (type(document) is not dict or set(document) != {"outputs", "pages"}
            or type(document["pages"]) is not list or len(document["pages"]) != 192):
        return _failure("expected a 192-page raw document with output digests")
    for i, p in enumerate(document["pages"], 1):
        if (type(p) is not dict or set(p) != {"source_page", "raw"}
                or type(p["source_page"]) is not int or p["source_page"] != i
                or type(p["raw"]) is not str):
            return _failure(f"invalid raw page or source order at page {i}")
    try:
        parsed, rejected = raw113.strict_doc(document, rasters)
        result = quality113.accuracy(parsed, recovery.TRUTH)
    except _BAD_INPUT as error:
        return _failure(f"invalid full evidence: {error}")
    pages = result.pop("pages")
    result.pop("occurrences")
    result["rejected_pages"] = [p["page"] for p in rejected]
    result["rejections"] = rejected
    result["unowned_pages"] = [p["page"] for p in pages if not p["owned"]]
    result["id_errors"] = [dict(page=p["page"], expected=p["expected_ids"], actual=p["actual_ids"])
                           for p in pages if not p["ids_in_order"]]
    result["literal_differences"] = [dict(page=p["page"], **p["first_difference"])
                                     for p in pages if not p["literal"]]
    reasons = []
    for key in ("rejected_pages", "unowned_pages", "id_errors"):
        if result[key]:
            reasons.append(key)
    if any(result[k] != n for k, n in (
            ("page_count", 192), ("anchor_pages", 192), ("ids_in_order_pages", 192),
            ("expected_ids", 444), ("actual_ids", 444), ("matched_ids", 444),
            ("missing_ids", 0), ("extra_ids", 0), ("repeated_expected_ids", 30),
            ("repeated_missing_ids", 0), ("repeated_extra_ids", 0))):
        reasons.append("incomplete or unordered page-level order coverage")
    return dict(passed=not reasons, reasons=reasons, **result)
