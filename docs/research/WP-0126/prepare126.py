"""Create or verify the five challenge windows, truth and raster manifest with CUDA hidden."""
import json
import os
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import probe126 as p
from layout126 import material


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
    bind(HERE/"challenge.pdf",pdf)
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
    def key(seq):
        return tuple(r["rgb_sha256"] for r in seq)
    old={key(seq) for num in ("0118","0119","0122","0124","0125") for seq in
         p.read(p.PLAN.parent/f"WP-{num}/rasters.json").values()}
    new={key(data[c]) for c in p.CASES[:-1]}
    assert len(new)==5 and len(set().union(*new))==7 and not (new&old)
    # Hold both flanking pages fixed and require five previously unseen middles.
    endpoints=p.read(p.PLAN.parent/"WP-0125/rasters.json")
    a,b=(key(endpoints[c]) for c in ("inset_near","inset_far"))
    assert a[::2]==b[::2] and all(ids[::2]==a[::2] for ids in new)
    assert not ({ids[1] for ids in new} & set().union(*old))
    print("One exact historical control and five distinct new windows verified")


if __name__=="__main__":
    main()
