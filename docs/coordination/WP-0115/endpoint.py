"""Recompute the full paired scores, check results and print a compact reviewer receipt."""
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
R=C.parents[1]/"research"
sys.path.insert(0,str(R/"WP-0115"))
import recovery115
d=recovery115.score(R/"WP-0114/evidence",R/"WP-0115/evidence")
assert d==json.loads((C/"recovery.json").read_bytes())
for side in ("archive","candidate"):
    x=d[side]
    print(side,"rejected",x["rejected_pages"],"failed",x["failed_pages"])
    print("IDs",x["ids"],"lines",x["lines"])
    print("actual duplicate occurrences",x["retained_duplicate_occurrences"])
    print("loop flags",x["raw_repeat_pages"],x["token_loop_windows"])
    print("boxes, ordered, overlaps",[(p["page"],len(p["boxes"]),p["tops_increasing"],len(p["vertical_overlap_after"])) for p in x["pages"]])
print("control",d["control_byte_exact"],"recovered",d["recovered"],"restored",d["recovered_pages"],"regressed",d["regressed_pages"])
