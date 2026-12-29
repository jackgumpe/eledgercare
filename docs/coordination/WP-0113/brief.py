"""Rebuild the three-page brief with the local typst 0.14.9 Python package (Typst 0.14.2 engine)."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.home()/'eLedgerCare-Speed/WP-0099/chair/doc-tools'))
import typst
assert typst.__version__=="0.14.9"
here = Path(__file__).resolve().parents[2]/"research/WP-0113"
pdf = typst.compile(str(here/"brief.typ"))
# Omit the optional default field that triggers a warning in the local PDF reader.
# Preserve offsets and the tagged structure.
field = b"/Suspects false"
assert pdf.count(field)==1
(here/"brief.pdf").write_bytes(pdf.replace(field, b" "*len(field)))
