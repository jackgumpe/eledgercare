"""Describe errors after the decision. No alternative parser or rescoring of candidates."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score134 import CANDIDATE, FACES, FRESH, validate


if __name__ == "__main__":
    rows = json.loads(gzip.decompress((HERE/"traces.json.gz").read_bytes()))
    validate(rows)
    errors, invalid, labels, sources = Counter(), Counter(), Counter(), {}
    for row in rows:
        m, words = row["meta"], row["truth"].split(" ")
        source = m["page"], m["line"]
        sources[source] = row
        if not m["target"]:
            width = len(words[words.index("Order")+1]) if "Order" in words and any(
                w.isdigit() and len(w) != 3 for w in words) else None
            if width:
                invalid[width] += 1
            if row["pred"][CANDIDATE] not in (None, "?"):
                errors[m["face"], width] += 1
        elif m["face"] == "NotoSerif":
            idx = 0 if m["position"] == "initial" else 2
            parts = row["texts"]["mixed.tight"].split(" ")
            if idx < len(parts):
                labels[parts[idx]] += 1
    print("Invalid length population", invalid, "extra returns", errors)
    print("Noto reference transcription at the source label index", labels)
    print("Observed source and transcripts with exact spacing")
    for key in ((286, 4), (398, 4), (417, 1), (769, 1)):
        r = sources[key]
        print(key, r["truth"], repr(r["texts"]["mixed.tight"]), repr(r["texts"][CANDIDATE]))
    for f in FACES:
        current = [r for r in rows if r["meta"]["face"] == f]
        count = sum(r["meta"]["target"] is not None and r["pred"][CANDIDATE] == r["meta"]["target"]
                    for r in current)
        assert len(current) == 768
        print(f, count, "pass coverage" if f in FRESH and count >= 308
              else "fail coverage" if f in FRESH else "control")
