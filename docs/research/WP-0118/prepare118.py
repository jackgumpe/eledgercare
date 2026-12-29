"""Create or verify the paired synthetic PDF, truth and raster manifest with CUDA hidden."""
import json
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe118 as p
from layout118 import material


def bind(path, b):
    if sys.argv[1:]==["create"]:
        with path.open("xb") as f:
            f.write(b)
    p.need(path.read_bytes()==b,str(path))


def encode(x):
    return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()


def main():
    assert os.environ["CUDA_VISIBLE_DEVICES"]=="" and sys.argv[1:] in (["create"],["check"])
    pdf, rows = material()
    bind(HERE/"pair.pdf",pdf)
    bind(HERE/"truth.json",encode(rows))
    source = p.configure()
    data = {}
    for case in p.CASES:
        images, data[case] = source.render(case,True)
        for im in images:
            im.close()
        assert len({r["rgb_sha256"] for r in data[case]})==3
    bind(p.PLAN/"rasters.json",encode(data))
    assert data==p.inputs()
    print("Original and paired inputs verified, raster equality by position 1 / 0 / 1")


if __name__=="__main__":
    main()
