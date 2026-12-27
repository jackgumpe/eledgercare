"""Trusted example generator. No model or external data."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lla

original, child = [json.loads((HERE / (name + ".json")).read_bytes())
                   for name in ("exact", "redesign")]
result = lla.evaluate("check", original, lla.fingerprint())
child["ticket"].update(packet=original["ticket"]["packet"], generation=2, spent=3)
child["ticket"]["study"]["parent"] = result["record_id"]
print(json.dumps({"original": original, "child": child}))
