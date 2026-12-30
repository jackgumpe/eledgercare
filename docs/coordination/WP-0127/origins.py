"""Secondary check after the dense result. Never used by the worker or the gates."""
from pathlib import Path
from statistics import median
from hashlib import sha256
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "docs/research/WP-0127"
OLD = HERE.parent / "WP-0113"
sys.path.insert(0, str(HERE))
import grade127 as grade


def read(file):
    return json.loads(file.read_bytes())


def positions(raw, truth):
    decoded, rejected = grade.raw113.strict_doc(raw, grade._RASTERS)
    result = {}
    outside = []
    unmatched = []
    count = 0
    for page, ref in zip(decoded["pages"], truth, strict=True):
        rows = ref["lines"]
        number = ref["page"]
        assert number == page["source_page"]
        assert len(rows) in {3, 4, 46}
        groups = [rows[:1]] + [rows[i:min(i+2, len(rows)-1)]
                               for i in range(1, len(rows)-1, 2)] + [rows[-1:]]
        spans = page["output"]["spans"]
        expected = [" ".join(line[0] for line in group) for group in groups]
        if expected != [s["text"] for s in spans]:
            unmatched.append(number)
            continue
        for i, (group, span) in enumerate(zip(groups, spans, strict=True), 1):
            x0, y0, x1, y1 = span["bbox"]
            result[number, i] = span["bbox"]
            for _, _, x, y in group:
                count += 1
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    outside.append([number, i, x, y])
    return result, dict(rejected=[p["page"] for p in rejected], unmatched_pages=unmatched,
                        spans=len(result), matched_origins=count, outside=outside)


def compare():
    truth = read(OLD / "truth.json")
    assert sha256((OLD / "truth.json").read_bytes()).hexdigest() == (
        "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae")
    assert sum(len(t["lines"]) for t in truth) == 1116
    a, old = positions(read(OLD / "raw-evidence/document-0.json"), truth)
    b, new = positions(read(HERE / "evidence/document-0.json"), truth)
    changed = []
    common = sorted(a.keys() & b.keys())
    for key in common:
        delta = [round(abs(x-y), 3) for x, y in zip(a[key], b[key], strict=True)]
        if max(delta) > 0:
            changed.append(dict(page=key[0], block=key[1], edge_delta_pt=delta, worst_pt=max(delta)))
    return dict(total_origins=1116, historic=old, immediate=new, paired_spans=len(common),
                unpaired_immediate=len(b)-len(common), unpaired_historic=len(a)-len(common),
                changed_spans=len(changed), changed_pages=sorted({d['page'] for d in changed}),
                median_worst_pt_over_changed=median(d['worst_pt'] for d in changed) if changed else None,
                max_worst_pt=max((d['worst_pt'] for d in changed), default=None), changes=changed)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
