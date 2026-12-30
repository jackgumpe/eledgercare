"""Standard-library reconstruction of exact lines, character edits and repeated IDs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
KINDS = ("digits", "mixed", "words")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def edits(a, b):
    if a == b:
        return 0
    cost = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(nxt[-1] + 1, cost[j] + 1, cost[j-1] + (x != y)))
        cost = nxt
    return cost[-1]


def metric(rows):
    counts = Counter(lines=0, exact=0, chars=0, edits=0, empty=0)
    for ref, got in rows:
        require(type(got) is str and all(32 <= ord(k) < 127 for k in got), "string")
        counts.update(lines=1, exact=int(ref == got), chars=len(ref), edits=edits(ref, got),
                      empty=int(not got))
    return counts


def order(s):
    match = re.match(r"Order ([0-9]{3}) ", s)
    return match.group(1) if match else None


def summary(generated, register):
    require(Counter(p["kind"] for p in generated) == {k: 128 for k in KINDS} and
            len({p["target"] for p in generated}) == 384, "probes")
    gen = {}
    for k in ("all", *KINDS):
        subset = [p for p in generated if k in ("all", p["kind"])]
        gen[k] = {m: metric((p["target"], p[m]) for p in subset)
                  for m in ("initial", "tight", "margin", "tilt")}
    raw = (HERE.parent / "WP-0113" / "truth.json").read_bytes()
    require(sha256(raw).hexdigest() == "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae",
            "truth")
    lines = [(p["page"], i, row[0]) for p in json.loads(raw)
             for i, row in enumerate(p["lines"], 1)]
    for (page, line, _), row in zip(lines, register, strict=True):
        require(len(row) == 6 and row[:2] == [page, line] and row[2] == row[3], "paired lines")
    ids = Counter(order(s) for _, _, s in lines if order(s))
    require(sum(ids.values()) == 444 and sum(n for n in ids.values() if n > 1) == 30, "orders")
    result = {}
    for j, arm in enumerate(("reference", "page", "saved", "pad1"), 2):
        pairs = [(s, row[j]) for (_, _, s), row in zip(lines, register, strict=True)]
        stats = metric(pairs)
        stats.update(exact_pages=192 - len({row[0] for row, (s, g) in zip(register, pairs) if s != g}),
                     exact_id=sum(order(s) == order(g) for s, g in pairs if order(s)),
                     repeat_id=sum(order(s) == order(g) for s, g in pairs if ids[order(s)] > 1),
                     false_id=sum(bool(order(g)) for s, g in pairs if not order(s)),
                     changed=sum(row[2] != row[j] for row in register))
        result[arm] = stats
    records = (HERE.parent / "WP-0130" / "evidence.json").read_bytes()
    require(sha256(records).hexdigest() ==
            "d24ba2d8a84472d714e11906644236310a31b9132d613663e479fbfc709e2c15", "geometry")
    widths = [r[2] for p in json.loads(records)["records"] for r in p["refs"]]
    paired = [(t, s, row[2]) for t, (_, _, s), row in zip(widths, lines, register, strict=True)]
    by_width = {"through97": metric((s, g) for t, s, g in paired if t <= 97),
                "over97": metric((s, g) for t, s, g in paired if t > 97)}
    return dict(probes=gen, register=result, reference_width=by_width)


def checks():
    require([edits(a, b) for a, b in [("100", "10"), ("AA", ""), ("", "AAA"),
            ("a a", "aa"), ("X", "x"), ("ab", "ba"), ("A", "A")]] == [1, 2, 3, 1, 1, 2, 0],
            "edit costs")
    require(order("Order 033 X") == "033" and
            all(order(s) is None for s in ("order 033 X", "Other 033", "Order 0333 ")), "ID")
    require(metric([("11", "11"), ("11", "")]) ==
            dict(lines=2, exact=1, chars=4, edits=2, empty=1), "repetition")


if __name__ == "__main__":
    checks()
    if sys.argv[1:] == ["test"]:
        print("edit, ID, blank and repetition controls passed")
    else:
        saved = json.loads((HERE / "predictions.json").read_bytes())
        totals = summary(saved["generated"], saved["register"])
        require(totals == saved["totals"], "score replay")
        print(json.dumps(totals, indent=2))
