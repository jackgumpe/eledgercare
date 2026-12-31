"""Secondary arithmetic check without importing generator, selectors or scorer."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import re


HERE = Path(__file__).resolve().parent


def parse(text, initial):
    if text is None:
        return "?"
    prefix = r"^" if initial else r"(?:^| )"
    candidates = re.findall(prefix+r"Order ([0-9]{3})(?= |$)", text)
    return candidates[0] if len(candidates) == 1 else ("?" if candidates else None)


def decision(transcripts, path, initial):
    if path != "dual":
        return parse(transcripts[path], initial)
    values = {parse(transcripts[p], initial) for p in ("local", "primary")} - {None}
    return None if not values else (values.pop() if len(values) == 1 else "?")


def audit():
    raw = gzip.decompress((HERE/"lines.json.gz").read_bytes())
    rows = json.loads(raw)
    results = json.loads((HERE/"results.json").read_bytes())
    raw_timing = json.loads((HERE/"timing.json").read_bytes())
    cells = results["cells"]
    assert parse("Order 811 Order 811", False) == "?"
    assert parse("Order 811 Order 811", True) == "811"
    assert parse("Order  811", False) is None
    assert len(rows) == 2304
    by_condition = Counter()
    for i, row in enumerate(rows):
        meta = row["meta"]
        assert (meta["page"]-1)*4+meta["line"] == i+1 and 1 <= meta["line"] <= 4
        assert parse(row["truth"], False) == meta["target"]
        by_condition[tuple(meta[k] for k in
                           ("font", "gap", "height", "offset", "position", "replica", "template",
                            "line"))] += 1
    expected = product(("Times-Roman", "Helvetica-Bold"), ("normal", "narrow", "zero"),
                       (36, 30), (0, 8), ("initial", "moved"), range(3), range(1,5), range(1,5))
    assert by_condition == Counter(expected)
    for arm, runs in raw_timing["trials"].items():
        assert len(runs) == 3 and min(runs) > 0
        assert results["ms_per_page"][arm] == sorted(runs)[1]/12/1e6
    for key, group in cells.items():
        def member(m):
            if key == "all":
                return True
            if key == "moved_forced_initial":
                return m["position"] == "moved"
            if "/" in key:
                return key == str(m["height"])+"/"+m["gap"]
            field, value = key.split("=")
            return str(m[field]) == value
        chosen = [row for row in rows if member(row["meta"])]
        targets = {i for i, row in enumerate(chosen) if row["meta"]["target"]}
        pages = {row["meta"]["page"] for row in chosen}
        assert len(chosen) == 4*len(pages) == 2*len(targets)
        hits = {}
        for arm, counts in group["scores"].items():
            reader, path = arm.split(".")
            correct, failed_pages = set(), set()
            wrong = missed = false = abstained = negatives = other = 0
            for i, row in enumerate(chosen):
                m = row["meta"]
                initial = m["position"] == "initial" or key == "moved_forced_initial"
                v = decision(row["text"][reader], path, initial)
                if v == m["target"]:
                    if i in targets:
                        correct.add(i)
                    else:
                        negatives += 1
                else:
                    failed_pages.add(m["page"])
                    abstained += v == "?"
                    if i not in targets:
                        false += v != "?"
                    elif v in (None, "?"):
                        missed += 1
                    else:
                        wrong += 1
                        other += v in row["truth"].split()
            assert counts == dict(pages=len(pages), lines=len(chosen), ids=len(targets),
                                  correct=len(correct), exact_pages=len(pages-failed_pages),
                                  negatives=len(chosen)-len(targets), false=false, wrong=wrong,
                                  abstained=abstained, missed=missed, correct_negative=negatives,
                                  other_number=other), (key, arm)
            hits[arm] = correct
        for names, pairs in group["pairs"].items():
            a, b = (hits[name] for name in names.split("->"))
            assert pairs == dict(both=len(a & b), neither=len(targets-a-b),
                                 gained=len(b-a), lost=len(a-b))
        for form, numerator in group["interaction_numerator"].items():
            assert numerator == (len(hits["varied.line"])+len(hits["fixed."+form])
                                -len(hits["fixed.line"])-len(hits["varied."+form]))
        for form, geo in group["geometry"].items():
            recovered = id_boxes = proposed = words = complete = 0
            for row in chosen:
                boxes = row["boxes"]
                options = boxes["local"] + boxes["primary"] if form == "union" else boxes[form]
                unique = {tuple(box) for box in options}
                proposed += len(unique)
                words += len(boxes["tight"])
                matches = sum(b in options for b in boxes["tight"])
                recovered += matches
                complete += matches == len(boxes["tight"]) == len(unique)
                if row["meta"]["target"]:
                    i = row["truth"].split().index("Order")+1
                    id_boxes += boxes["tight"][i] in options
            assert (proposed, recovered, words, id_boxes, complete) == tuple(
                geo[k] for k in ("proposed", "recovered", "words", "id_boxes", "complete_lines"))
    print("Source positions, regex assignments, page sets, appearance pairs, contrasts, boxes",
          len(rows), len(cells), len(cells["all"]["scores"]), sha256(raw).hexdigest())


if __name__ == "__main__":
    audit()
