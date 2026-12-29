"""Keep native page bytes intact. Run the strict reader offline, without repair."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import register113 as reg
from protocol113 import check, CASES


def slices(raw, rasters):
    parts = raw.split("<PAGE>")
    check(len(rasters) == 3 and len(parts) == 4 and not parts[0]
          and all(p.strip() for p in parts[1:]), "raw page boundaries")
    pages = [dict(source_page=r["page"], raw="<PAGE>"+part)
             for r, part in zip(rasters, parts[1:], strict=True)]
    check("".join(p["raw"] for p in pages) == raw, "lossless split")
    return pages


# A private instance keeps the admission controls and the strict reader intact.
spec = spec_from_file_location("raw_inputs113", HERE.parent/"WP-0086/inputs.py")
source = module_from_spec(spec)
spec.loader.exec_module(source)
source.PLAN, source.FILES, source.parse = reg.PLAN, reg.reader.FILES, slices
sys.path.insert(0, str(HERE))


def strict_doc(doc, rasters):
    outputs, failures = [], []
    flat = [r for c in CASES for r in rasters[c]]
    check(len(flat) == len(doc["pages"]) == 192, "strict coverage")
    for page, ref in zip(doc["pages"], flat, strict=True):
        i = ref["page"]
        check(page["source_page"] == i == len(outputs)+1, "strict source order")
        try:
            result = reg.reader.visible_page(page["raw"], ref["points"])
        except RuntimeError as error:
            failures.append(dict(page=i, reason=str(error)))
            result = dict(text="", spans=[])
        outputs.append(dict(source_page=i, output=result))
    return dict(outputs=doc["outputs"], pages=outputs), failures
