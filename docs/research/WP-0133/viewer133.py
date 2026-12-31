"""Render existing synthetic input and archived transcripts offline, without OCR."""
import base64
from collections import defaultdict
import gzip
from io import BytesIO
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synthetic133 import assessment, digest
from recount133 import controls, subset
from score133 import summarize


def render():
    rows = json.loads(gzip.decompress((HERE/"lines.json.gz").read_bytes()))
    controls(rows)
    groups, figures, inputs = defaultdict(list), {}, []
    for row, (m, s) in zip(rows, assessment(), strict=True):
        inputs.append([m, s.key()])
        assert row["meta"] == m and row["truth"] == s.text
        key = "/".join(str(m[k]) for k in ("font", "position", "gap", "height", "offset"))
        groups[key].append(row)
        if m["replica"] == 0 and m["template"] == 1 and m["line"] in (1, 2, 4):
            f = BytesIO()
            s.image.save(f, "PNG")
            figures[key+"/"+str(m["line"])] = dict(src=base64.b64encode(f.getvalue()).decode(),
                width=s.image.width, height=s.image.height, row=row)
    assert digest(inputs) == json.loads((HERE/"preflight.json").read_bytes())["test"]
    assert len(figures) == 144 and len(groups) == 48
    results = {k: {arm: [v["correct"], v["exact_pages"], v["false"]]
               for arm, v in summarize(subset(group)).items()} for k, group in groups.items()}
    data = json.dumps(dict(figures=figures, results=results), separators=(",", ":"))
    return (HERE/"reader.template").read_text().replace("/*DATA*/", data.replace("<", r"\u003c"))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    html = render()
    if mode == "verify":
        assert html.encode() == (HERE/"reader.html").read_bytes()
        print("Verified 144 illustrations, 48 matched settings and 30 methods")
    elif mode == "build":
        sys.stdout.write(html)
    else:
        raise ValueError("build or verify")
