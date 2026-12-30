"""Compare full retained evidence to the receipts and the short table."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"research/WP-0118"))
import recount118
facts = recount118.reconstruct()
assert facts==json.loads((HERE/"details.json").read_bytes())
assert facts["summary"]==json.loads((HERE/"summary.json").read_bytes())
for s in facts["summary"]:
    print(s["case"],s["arm"],s["count"],"changes",s["changes"],
          "orders",s["orders"],"pages",[x["passed"] for x in s["pages"]])
print("All receipts match, including returned worker and nine slots")
