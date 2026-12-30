"""Reproduce all selected slots, including any noncontiguous schedules."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"research/WP-0119"))
import recount119
facts = recount119.reconstruct()
assert facts==json.loads((HERE/"details.json").read_bytes())
assert facts["summary"]==json.loads((HERE/"summary.json").read_bytes())
for s in facts["summary"]:
    if s["skipped"]:
        print(s["slot"],s["case"],s["arm"],"skipped",s["reason"])
    else:
        print(s["slot"],s["case"],s["arm"],s["count"],"changes",s["changes"],
              "orders",s["orders"],"pages",[x["passed"] for x in s["pages"]])
print("All gate and custody receipts verified,",facts["slots"],"completed,",
      6-facts["slots"],"skipped")
