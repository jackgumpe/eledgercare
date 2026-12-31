"""Public arithmetic, decision and stop-rule tests. No fonts or checkpoints required."""
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"WP-0133"))
from paths133 import parse
from score133 import summarize, paired

FACES = ("Helvetica-Bold", "Times-Roman", "Ubuntu", "DejaVuSans", "NotoSerif")
FRESH = FACES[2:]
ARMS = ("old", "speed", "single", "mixed")
FORMS = ("tight", "auto", "line", "full")
CANDIDATE = "mixed.auto"
BASE = "old.auto"
TIMED = (BASE, "speed.line", "single.auto", CANDIDATE, "mixed.line")
PAIRS = ((BASE, CANDIDATE), ("single.auto", CANDIDATE), ("single.tight", "mixed.tight"),
         ("mixed.tight", CANDIDATE), ("speed.line", "mixed.line"))


def gate(cells):
    """A conjunction. No pooled score, substitute winner or waiver."""
    passed = {}
    for f in FACES:
        scores = cells[f]["scores"]
        v = scores[CANDIDATE]
        if (v["ids"], v["negatives"], v["pages"]) != (384, 384, 192):
            raise ValueError("incomplete population")
        if f in FRESH:
            passed[f+"/minimum"] = 5*v["correct"] >= 4*v["ids"]
        passed[f+"/wrong"] = v["wrong"] == 0
        passed[f+"/extra"] = v["false"] == 0
    bold = cells[FACES[0]]["scores"]
    passed["bold_retained"] = bold[CANDIDATE]["correct"] >= bold[BASE]["correct"]
    return dict(decision="freeze" if all(passed.values()) else "retire",
                failed=[k for k, value in passed.items() if not value], checks=passed)


def tests():
    cases = {f: {"scores": {k: dict(ids=384, negatives=384, pages=192, correct=308,
                                         wrong=0, false=0) for k in (BASE, CANDIDATE)}} for f in FACES}
    assert gate(cases)["decision"] == "freeze"
    for name, key, value in ((FRESH[0], "correct", 307), (FACES[0], "correct", 307),
                             (FACES[1], "wrong", 1), (FRESH[2], "false", 1)):
        v = cases[name]["scores"][CANDIDATE]
        prev, v[key] = v[key], value
        assert len(gate(cases)["failed"]) == 1 and gate(cases)["decision"] == "retire"
        v[key] = prev
    cases[FACES[0]]["scores"][CANDIDATE]["ids"] -= 1
    try:
        gate(cases)
    except ValueError:
        return
    raise AssertionError("accepted missing row")


def decide(text, pos):
    if text is None:
        return "?"
    value = parse(text, "initial" if pos == "initial" else "any")
    # Separate regex check, exact ASCII spaces. No cleanup.
    prefix = r"\A" if pos == "initial" else r"(?:\A| )"
    hits = re.findall(prefix+r"Order ([0-9]{3})(?= |\Z)", text)
    assert value == (None if not hits else hits[0] if len(hits) == 1 else "?")
    return value


def validate(rows):
    expected = list(product(FACES, ("initial", "moved"), (20, 7, 0), (30, 36), (0, 8),
                            (0, 1), range(1, 5), range(1, 5)))
    assert len(rows) == len(expected) == 3840
    for i, row in enumerate(rows):
        m, target = row["meta"], row["meta"]["target"]
        assert m["page"] == i//4+1
        assert tuple(m[k] for k in ("face", "position", "gap", "height", "offset", "rep",
                                     "template", "line")) == expected[i]
        assert decide(row["truth"], m["position"]) == decide(row["truth"], "moved") == target
        assert set(row["texts"]) == {a+"."+b for a in ARMS for b in FORMS}
        assert len(row["reference"]) == len(row["truth"].split())
        for k, val in row["texts"].items():
            assert (val is None) == (len(row["auto"]) > 128 and k.split(".")[1] in ("full", "auto"))
        row["pred"] = {k: decide(v, m["position"]) for k, v in row["texts"].items()}
    common = [(r["truth"], r["meta"]["target"]) for r in rows[:768]]
    for j in range(768, 3840, 768):
        assert common == [(r["truth"], r["meta"]["target"]) for r in rows[j:j+768]]


def section(rows):
    pages, scores, geometry, tokens, pairs = {}, [], Counter(), {}, {}
    for r in rows:
        m, truth = r["meta"], r["truth"]
        p = pages.setdefault(m["page"], len(pages)+1)
        scores.append(dict(page=p, line=m["line"], target=m["target"], pred=r["pred"]))
        geometry["over_cap"] += len(r["auto"]) > 128
        if m["target"]:
            i = truth.split(" ").index("Order")
            label, digits = [b in r["auto"] for b in r["reference"][i:i+2]]
            geometry.update(dict(ids=1, label=int(label), digits=int(digits), joint=int(label and digits)))
    counts = summarize(scores)
    eligible = {i for i, r in enumerate(scores) if r["target"]}
    hits = {}
    for k, total in counts.items():
        hits[k] = {i for i in eligible if scores[i]["target"] == scores[i]["pred"][k]}
        failed = {r["page"] for r in scores if r["pred"][k] != r["target"]}
        assert total["correct"] == len(hits[k]) and total["exact_pages"] == len(pages)-len(failed)
        assert total["wrong"] == sum(scores[i]["pred"][k] not in (None, "?")
                                     for i in eligible - hits[k])
        assert total["false"] == sum(r["target"] is None and r["pred"][k] not in (None, "?")
                                     for r in scores)
        total["positive_pages"] = len({r["page"] for r in scores if r["target"]}-failed)
        total["exact_lines"] = sum(r["texts"][k] == r["truth"] for r in rows)
        label = digits = 0
        for i in eligible:
            words = (rows[i]["texts"][k] or "").split(" ")
            label += "Order" in words
            digits += scores[i]["target"] in words
        tokens[k] = dict(label=label, digits=digits)
    for a, b in PAIRS:
        result = paired(scores, a, b)
        assert result == dict(gained=len(hits[b]-hits[a]), lost=len(hits[a]-hits[b]),
                              both=len(hits[a]&hits[b]), neither=len(eligible-hits[a]-hits[b]))
        pairs[a+"->"+b] = result
    return dict(scores=counts, geometry=dict(geometry), tokens=tokens, pairs=pairs)


def reconstruct():
    raw = gzip.decompress((HERE/"traces.json.gz").read_bytes())
    rows = json.loads(raw)
    validate(rows)
    cells = {f: section([r for r in rows if r["meta"]["face"] == f]) for f in FACES}
    cells["all"] = section(rows)
    fresh = [r for r in rows if r["meta"]["face"] in FRESH]
    cells["fresh"] = section(fresh)
    for feature in ("gap", "position"):
        for v in sorted({r["meta"][feature] for r in fresh}):
            cells[f"{feature}={v}"] = section([r for r in fresh if r["meta"][feature] == v])
    timing = json.loads((HERE/"timing.json").read_bytes())
    assert timing["pages"] == 30 and set(timing["ns"]) == set(TIMED)
    assert all(len(x) == 3 and min(x) > 0 for x in timing["ns"].values())
    ms = {k: median(v)/30e6 for k, v in timing["ns"].items()}
    return dict(trace=sha256(raw).hexdigest(), gate=gate(cells), cells=cells, ms=ms)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    tests()
    if mode == "test":
        print("308 passes, 307 fails, regression/wrong/extra fail and missing population rejected")
    elif mode == "score":
        print(json.dumps(reconstruct(), separators=(",", ":"), allow_nan=False))
    elif mode == "verify":
        r = reconstruct()
        assert r == json.loads((HERE/"results.json").read_bytes())
        for f in (*FACES, "fresh", "all"):
            c = r["cells"][f]["scores"]
            print(f, "old/single/mixed, wrong, extra, exact pages",
                  *(c[k]["correct"] for k in (BASE, "single.auto", CANDIDATE)),
                  *(c[CANDIDATE][k] for k in ("wrong", "false", "exact_pages")))
        print(r["trace"], r["gate"]["decision"], r["gate"]["failed"])
    else:
        raise ValueError("test, score or verify")
