"""Boolean-only: does the chair's private TraceLog module record for the worker ntdll carry the
pinned size / PE stamp / checksum / CodeView? Prints no bases, paths or system-wide rows.

  python -I -B p051_metadata.py RANGES_JSON MAPS_JSON [MAPS_JSON ...]
"""
import json
import sys
from pathlib import Path

pin = json.loads(Path(sys.argv[1]).read_text())
img = pin["image"]
for p in sys.argv[2:]:
    m = json.loads(Path(p).read_bytes())
    nt = [x for x in m["modules"] if x["name"].lower() == "ntdll" and x["pid"] not in (0, 4)]
    print(Path(p).parent.name, "worker_ntdll_records", len(nt),
          "size_eq", [x["image_size"] == img["size"] for x in nt],
          "stamp_eq", [(x["stamp"] & 0xFFFFFFFF) == img["stamp"] for x in nt],
          "stamp_zero", [x["stamp"] == 0 for x in nt],
          "checksum_eq", [(x["checksum"] & 0xFFFFFFFF) == img["checksum"] for x in nt],
          "guid_age_eq", [(x["guid"].lower(), x["age"]) == (pin["pdb_guid"], pin["pdb_age"]) for x in nt])
