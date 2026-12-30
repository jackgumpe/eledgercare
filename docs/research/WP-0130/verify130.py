"""Rerender from source and compare every saved integer. No device or writes."""
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))

if __name__ == "__main__":
    from experiment130 import run, require
    data = run()
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    require(raw.encode() == (here / "evidence.json").read_bytes(), "evidence mismatch")
    print("192 pages replayed, evidence byte-identical")
