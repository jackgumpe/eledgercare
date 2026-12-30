"""Retain all reported geometry. Dense right-edge estimates are exploratory only."""
import json
from pathlib import Path
import sys

C = Path(__file__).resolve().parent
R = C.parents[1]/"research"
sys.path.insert(0,str(R/"WP-0118"))
from layout118 import reference
q = json.loads((C/"details.json").read_bytes())
truth = json.loads((R/"WP-0113/truth.json").read_bytes())
rows = ["case\tarm\tpage\tgroup\tleft\ttop\tright\tbottom\ttext\tregistration\tdense_nominal_right_pt\tdense_delta_right_pt"]
for run in q["results"]:
    for page in run["pages"]:
        blocks = []
        if run["case"]=="w62" and page["passed"]:
            lines = truth[page["page"]-1]["lines"]
            blocks = [[lines[0]]]+[lines[k:k+2] for k in range(1,45,2)]+[[lines[-1]]]
            assert len(blocks)==len(page["boxes"])
        for j,box in enumerate(page["boxes"] or [[None]*4],1):
            nominal = reference(blocks[j-1])[2] if blocks else None
            diff = round(box[2]-nominal,3) if blocks else None
            values = [run["case"],run["arm"],page["page"],j if box[0] is not None else 0,
                      *box,page["ok"],page["geometry"]["ok"],nominal,diff]
            rows.append("\t".join(map(str,values)))
print("\n".join(rows))
