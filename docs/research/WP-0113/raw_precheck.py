"""Inspect the precise runtime delta against the frozen primary modules."""
from pathlib import Path
import sys
import json
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import raw113 as raw
import quality113
from precheck113 import reject
from audit import sha

changes = {
    "page_lease": ("raw_lease", [
        ('ROOT / "docs/coordination/WP-0113"', 'ROOT / "docs/coordination/WP-0113/raw"'),
        ('eLedgerCare-Speed/WP-0113"', 'eLedgerCare-Speed/WP-0113-raw"'),
        ('COORD / "rasters.json"', 'COORD.parent / "rasters.json"'),
        ('startswith("004_")', 'startswith("007_")'),
        ('WP-0113/release.json', 'WP-0113/raw/release.json'),
        ('"docs/coordination/WP-0113/plan.md",', '"docs/coordination/WP-0113/plan.md", "docs/coordination/WP-0113/raw-plan.md",'),
        ('HERE/"page_worker.py"', 'HERE/"raw_worker.py"')]),
    "page_worker": ("raw_worker", [
        ('from page_lease import', 'from raw_lease import'),
        ('read(PLAN/"rasters.json")', 'read(PLAN.parent/"rasters.json")'),
        ('from document113 import Document', 'from raw_document import Document')]),
    "document113": ("raw_document", [
        ('from register113 import reader as source', 'from raw113 import source'),
        ('from page_lease import RECORD', 'from raw_lease import RECORD')]),
    "cpu": ("raw_cpu", [
        ('import page_worker as worker', 'import raw_worker as worker'),
        ('import page_lease as lease', 'import raw_lease as lease'),
        ('lease.PRIVATE.name=="WP-0113"', 'lease.PRIVATE.name=="WP-0113-raw"'),
        ('import document113 as doc', 'import raw_document as doc'),
        ('lease.COORD/"rasters.json"', 'lease.COORD.parent/"rasters.json"')])
}


def check():
    for original, (variant, pairs) in changes.items():
        expected = (HERE/(original+".py")).read_text()
        for before, after in pairs:
            assert before in expected
            expected = expected.replace(before, after)
        assert expected == (HERE/(variant+".py")).read_text(), variant
    reg = raw.reg
    rasters = reg.validate(json.loads((reg.PLAN/"rasters.json").read_bytes()))
    assert raw.source is not reg.reader and raw.source.parse is not reg.reader.parse
    sample = (HERE/"interruption.txt").read_text()
    assert "[56,, 475, 616, 507]<FORK>Order 433" in sample
    reject(reg.reader.parse, sample, rasters["w23"])
    slices = raw.slices(sample, rasters["w23"])
    assert [p["source_page"] for p in slices] == [67,68,69]
    for bad in (sample[1:], "x"+sample, sample+"<PAGE>", sample.replace("<PAGE>","",1),
                "<PAGE><PAGE>A<PAGE>B", "<PAGE>A<PAGE>B<PAGE> "):
        reject(raw.slices, bad, rasters["w23"])
    pages = []
    for j in range(64):
        c = f"w{j+1:02}"
        out = json.loads((HERE/f"evidence/output-0-{j%22}.json").read_bytes())
        if j < 22:
            reg.reader.validate(out, c, rasters)
            out["parsed"] = raw.slices(out["raw"], rasters[c])
            raw.source.validate(out, c, rasters)
            out["parsed"][0]["raw"] += "?"
            reject(raw.source.validate, out, c, rasters)
        pages.extend(raw.slices(sample if j==22 else out["raw"],rasters[c]))
    doc, failures = raw.strict_doc(dict(pages=pages, outputs=[sha(b"test")]*64),rasters)
    assert failures == [dict(page=67, reason="malformed token")]
    assert doc["pages"][66]["output"] == dict(text="", spans=[])
    quality113.accuracy(doc, json.loads(reg.TRUTH.read_bytes()))
    print("Exact runtime delta. All 22 primary windows verified. Preserved w23. Strict rejection on page 67.")


if __name__ == "__main__":
    check()
