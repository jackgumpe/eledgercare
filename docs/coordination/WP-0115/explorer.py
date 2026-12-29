"""Assemble an offline, read-only viewer for eight recorded pairs."""
import json
from pathlib import Path
C=Path(__file__).resolve().parent
R=C.parents[1]/"research/WP-0115"
data=json.loads((C/"pairs.json").read_bytes())
assert len(data)==8
packed=json.dumps(data,ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")
source=(C/"explorer.template").read_text()
assert source.count("__DATA__")==1
(R/"explorer.html").write_text(source.replace("__DATA__",packed))
