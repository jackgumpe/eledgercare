"""Post-hoc diagnostics on public transcripts only. No inference or retuning."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def explain():
    rows = json.loads(gzip.decompress((HERE/"lines.json.gz").read_bytes()))
    result = {}
    for font in ("Helvetica-Bold", "Times-Roman"):
        population = [r for r in rows if r["meta"]["target"] and r["meta"]["font"] == font]
        words = {}
        for name in ("old.tight", "fixed.tight", "varied.tight", "varied.full", "varied.line"):
            reader, path = name.split(".")
            pairs = [(r["text"][reader][path].split(" "), r["meta"]["target"]) for r in population]
            words[name] = dict(ids=len(pairs), label=sum("Order" in t for t, _ in pairs),
                               digits=sum(n in t for t, n in pairs))
        result[font] = words
    rows = [r for r in rows if r["meta"]["font"] == "Helvetica-Bold"
            and r["meta"]["gap"] == "zero" and r["meta"]["target"]]
    result["zero_bold"] = {}
    for path in ("contact", "plain", "bit"):
        counts = Counter(ids=len(rows), label=0, value=0, joint=0, label_split=0)
        for r in rows:
            truth, cuts = r["boxes"]["tight"], r["boxes"][path]
            i = r["truth"].split().index("Order")
            label, value = truth[i:i+2]
            counts["label"] += label in cuts
            counts["value"] += value in cuts
            counts["joint"] += label in cuts and value in cuts
            counts["label_split"] += any(label[0] < b[0] < label[2] for b in cuts)
        result["zero_bold"][path] = dict(counts)
    return result


if __name__ == "__main__":
    print(json.dumps(explain(), indent=2))
