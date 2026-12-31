"""Offline replay using just CPython and the archived synthetic line traces."""
from collections import Counter
from functools import lru_cache
import gzip
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paths133 import dual, parse
from score133 import paired, summarize

READERS = ("old", "fixed", "varied")
CUTS = ("local", "primary", "relative", "contact", "plain", "bit")
FORMS = (*CUTS, "line", "tight", "full")
TIMED = tuple(r+"."+p for r in READERS
              for p in ("line", "dual", "plain", "bit", "relative", "contact"))
PAIRS = [("fixed."+c, "varied."+c) for c in ("line", "dual", "plain", "bit")]
PAIRS += [("old."+c, "varied.line") for c in ("dual", "plain", "bit", "contact", "relative")]
PAIRS += [(r+".plain", r+".bit") for r in READERS]
PAIRS += [(r+".dual", r+".line") for r in READERS]


def proposals_for(form):
    return ("local", "primary") if form == "dual" else (form,)


def project(row, grammar):
    pred = {}
    for reader, strings in row["text"].items():
        for form in (*FORMS, "dual"):
            inputs = [strings[key] for key in proposals_for(form)]
            value = "?" if None in inputs else (
                dual(*inputs, grammar) if form == "dual" else parse(inputs[0], grammar))
            pred[reader+"."+form] = value
    return pred


@lru_cache(maxsize=32768)
def edits(a, b):
    prev = list(range(len(b)+1))
    for i, ch in enumerate(a, 1):
        cur = [i]
        for j, other in enumerate(b, 1):
            cur.append(min(cur[-1]+1, prev[j]+1, prev[j-1]+(ch != other)))
        prev = cur
    return prev[-1]


def controls(rows):
    for i, row in enumerate(rows):
        m, boxes, truth = row["meta"], row["boxes"], row["truth"]
        assert (m["page"], m["line"]) == (1+i//4, 1+i % 4)
        assert parse(truth, "any") == m["target"]
        assert parse(truth, "initial") == (m["target"] if m["position"] == "initial" else None)
        assert set(boxes) == set(FORMS) and len(boxes["tight"]) == len(truth.split(" "))
        assert set(row["text"]) == set(READERS)
        for strings in row["text"].values():
            assert set(strings) == set(FORMS)
            for form, string in strings.items():
                assert (string is None) == (len(boxes[form]) > 128)
        row["pred"] = project(row, "initial" if m["position"] == "initial" else "any")
    assert len(rows) == 2304 and edits("811", "81") == 1


def subset(rows, forced=None):
    pages, data = {}, []
    for row in rows:
        m = row["meta"]
        pred = row["pred"] if forced is None else project(row, forced)
        data.append(dict(page=pages.setdefault(m["page"], len(pages)+1),
                         line=m["line"], target=m["target"], pred=pred))
    return data


def geometric(rows):
    out = {}
    for form in (*CUTS, "union"):
        result = Counter(words=0, recovered=0, proposed=0, ids=0, id_boxes=0,
                         complete_lines=0, over_cap=0)
        for row in rows:
            boxes = row["boxes"]
            truth = [tuple(b) for b in boxes["tight"]]
            proposals = {tuple(b) for key in (("local", "primary") if form == "union" else (form,))
                         for b in boxes[key]}
            result["words"] += len(truth)
            result["recovered"] += len(set(truth) & proposals)
            result["proposed"] += len(proposals)
            result["complete_lines"] += set(truth) == proposals
            result["over_cap"] += len(proposals) > 128
            if row["meta"]["target"]:
                i = row["truth"].split(" ").index("Order")+1
                result["ids"] += 1
                result["id_boxes"] += truth[i] in proposals
        out[form] = dict(result)
    return out


def section(rows, forced=None):
    data = subset(rows, forced)
    scores = summarize(data)
    for key in scores:
        # A wrong answer equal to a different printed number is a proxy, not provenance.
        scores[key]["other_number"] = sum(bool(d["target"]) and
            d["pred"][key] != d["target"] and d["pred"][key] in r["truth"].split(" ")
            for d, r in zip(data, rows))
    pairs = {a+"->"+b: paired(data, a, b) for a, b in PAIRS}
    diff = {c: scores["varied."+c]["correct"]-scores["fixed."+c]["correct"]
            for c in ("line", "dual", "plain", "bit")}
    interaction = {c: diff["line"]-diff[c] for c in ("dual", "plain", "bit")}
    return dict(scores=scores, pairs=pairs, interaction_numerator=interaction,
                geometry=geometric(rows))


def summarize_text(rows):
    out = {}
    for reader in READERS:
        for form in FORMS:
            pairs = [(r["truth"], r["text"][reader][form] or "") for r in rows]
            out[reader+"."+form] = dict(lines=len(pairs), exact=sum(a == b for a, b in pairs),
                chars=sum(len(a) for a, _ in pairs), errors=sum(edits(a, b) for a, b in pairs))
    infeasible = 0
    for row in rows:
        _, _, w, h = row["boxes"]["line"][0]
        text = row["truth"]
        needed = len(text)+sum(a == b for a, b in zip(text, text[1:]))
        infeasible += (32*w+4*h-1)//(4*h) < needed
    return dict(whole_line_infeasible=infeasible, transcripts=out)


def summarize_all(rows, timing):
    controls(rows)
    out = {"all": section(rows)}
    for feature in ("font", "position", "gap", "height", "offset"):
        for value in sorted({r["meta"][feature] for r in rows}):
            part = [r for r in rows if r["meta"][feature] == value]
            out[feature+"="+str(value)] = section(part)
            if feature == "position" and value == "moved":
                out["moved_forced_initial"] = section(part, "initial")
    for height in (30, 36):
        for gap in ("normal", "narrow", "zero"):
            out[f"{height}/{gap}"] = section([r for r in rows if
                (r["meta"]["height"], r["meta"]["gap"]) == (height, gap)])
    assert set(timing["trials"]) == set(TIMED) and timing["pages"] == 12
    ms = {k: median(v)/timing["pages"]/1e6 for k, v in timing["trials"].items()}
    return dict(cells=out, ms_per_page=ms, text=summarize_text(rows))


def recount():
    rows = json.loads(gzip.decompress((HERE/"lines.json.gz").read_bytes()))
    timing = json.loads((HERE/"timing.json").read_bytes())
    return summarize_all(rows, timing)


if __name__ == "__main__":
    option, = sys.argv[1:]
    if option == "score":
        print(json.dumps(recount(), allow_nan=False, separators=(",", ":")))
    elif option == "verify":
        data = recount()
        assert data == json.loads((HERE/"results.json").read_bytes())
        for arm, score in data["cells"]["all"]["scores"].items():
            print(arm, *(score[k] for k in ("correct", "wrong", "false", "abstained", "exact_pages")))
        print("verified", len(data["cells"]), "sections")
    else:
        raise ValueError("score or verify")
