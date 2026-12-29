"""Bind the unchanged WP-0086 raster, prompt, parser and witness checks to the new PDF."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from protocol113 import CASES, check
import fixture113
spec=spec_from_file_location("long_inputs113",HERE.parent/"WP-0086/inputs.py")
reader=module_from_spec(spec)
spec.loader.exec_module(reader)
sys.path.insert(0,str(HERE))
from audit import ROOT, sha

DOC=HERE/"register.pdf"
TRUTH=HERE/"truth.json"
PLAN=ROOT/"docs/coordination/WP-0113"
digest=sha(DOC.read_bytes())
reader.PLAN=PLAN
reader.FILES={c:(str(DOC.relative_to(ROOT)),digest,192,list(range(3*j+1,3*j+4)))
              for j,c in enumerate(CASES)}


def identity():
    pdf, truth=fixture113.material()
    check(pdf==DOC.read_bytes() and truth==TRUTH.read_bytes() and sha(pdf)==digest,
          "serial register identity")
    return {"pdf":digest,"truth":sha(truth),"pages":192,"windows":64}


def rasters():
    identity()
    result={}
    for case in CASES:
        images,result[case]=reader.render(case,True)
        for image in images:
            image.close()
    validate(result)
    return result


def validate(inputs):
    check(set(inputs)==set(CASES),"window coverage")
    seen=set()
    for case in CASES:
        check(len(reader.prompt(case))==827,"native prompt length")
        for i,row in zip(reader.FILES[case][3],inputs[case],strict=True):
            check(i==row["page"] and row["source"]==reader.FILES[case][0]
                  and row["source_sha256"]==digest and row["dpi"]==300
                  and len(row["rgb_sha256"])==64 and row["rgb_sha256"] not in seen,
                  "page identity")
            seen.add(row["rgb_sha256"])
    check(len(seen)==192,"duplicate render")
    return inputs


if __name__=="__main__":
    print(json.dumps(rasters(),indent=2))
