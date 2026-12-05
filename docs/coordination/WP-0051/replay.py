"""Replay the two frozen text extractors over public synthetic archive bytes. No OCR."""
import hashlib
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[3]
A = ROOT / "docs/research/WP-0015/astra"
D = ROOT / "docs/evaluation/WP-0015/dev"
B = ROOT / "docs/evidence/WP-0007/eld-rd-astra/runtime-dev/20261116T051059Z-eda73dc6"
REV = "0480966938291445591f69f08a13b041c073a96a"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_development():
    assert digest(A / "formats.py") == "b832a7ee452f807a01a4acaa4d63fed927241f73b75fc1a47c7ae830ce28c0a6"
    adapt = runpy.run_path(str(A / "formats.py"))["native_page"]
    primary = {}
    launches = set()
    for run in ("native-initial-02", "dev-ab-01", "dev-ba-01"):
        folder = A / "evidence" / run
        assert read(folder / "launch.json")["source"] == "82206bc4b77654010ac02364adaaf589d1f36780"
        load = read(folder / "load-native.json")
        assert load["model_revision"] == REV and load["verified_modules"] == 8
        assert load["manifest_sha256"] == digest(ROOT / "workers/local_ocr/manifests/model-files.json")
        launches.add(read(folder / "child.json")["creation_filetime"])
        for name in ("short", "dense"):
            source = digest(D / name / "source.pdf")
            row, = [r for r in read(folder / "session.json")
                    if r["request"]["label"] == name and r["request"]["mode"] == "native"]
            sub, = folder.glob(f"*-{name}-native")
            raw = read(sub / "raw-001.json")
            window = read(sub / "window-001.json")
            assert row["request"]["sha256"] == raw["source_sha256"] == source == window["source_sha256"]
            assert raw["rgb_sha256"] == row["request"]["rgb_sha256"][0]
            assert row["status"] == "completed" and window["finish_reason"] == "stop"
            assert not window["native_call_kwargs"]["crop_mode"]
            assert row["prediction_sha256"] == digest(sub / "prediction.json")
            page, = read(sub / "prediction.json")["pages"]
            assert page == read(sub / "page-001.json")
            reconstructed = adapt(raw["raw_output"], raw["points"])
            assert all(page[k] == value for k, value in reconstructed.items())
            key = (raw["raw_output"], raw["token_ids"], page)
            if name not in primary:
                primary[name] = key
            assert key == primary[name]
    assert len(launches) == 3
    short, _, short_page = primary["short"]
    for line in ("Ticket CL-1007", "Gauge reading 0.81 bar."):
        assert f"<FORK>{line}" in short and any(s["text"] == line for s in short_page["spans"])
    d_raw, _, d_page = primary["dense"]
    truth = read(D / "dense/truth.json")["pages"][0]["tables"][0]["rows"]
    for pos, expected, description in ((1, "I0-701", "Seal, low pressure"), (2, "10-7O1", "Seal, high pressure")):
        assert [c["text"] for c in truth[pos][:2]] == [expected, description]
        assert d_page["tables"][0]["rows"][pos][:2] == ["I0-701", description]
        assert f"<tr><td>I0-701</td><td>{description}</td>" in d_raw
    short_truth = read(D / "short/truth.json")["pages"][0]["lines"]
    assert [short_truth[i]["text"] for i in (1, 3)] == ["Ticket CL-I0O7", "Gauge reading 0.81 bar."]
    print("WP-0015: 3 distinct saved launches; 2 PDFs; 4 selected fields verified.")


def check_baseline():
    core = ROOT / "qualification/baseline"
    assert digest(core / "native.py") == "67a0ee062b22e93978857f5f19ad3b72d43b0407f8545a5d594039b5c755997c"
    assert digest(core / "mapping.json") == "eed1fba8aeee921e2f0f586cb4caf0b9ec0d4cd93d74df43d68c6358e1b21bf9"
    native = runpy.run_path(str(core / "native.py"))
    scores = read(B / "scores.json")
    assert scores["run_result_sha256"] == digest(B / "run-result.json")
    cases = {
        "F01": ("SYN-WO-01-v0-clean", "stock_parts", [
            (1, "P01", 0, "part_sku", "CAP-45-5MFD-440V", "CAP-45-SMFD-440V", "CAP-45-SMFD-440V"),
            (1, "P02", 1, "part_sku", "CONT-24V-2P30A", "CONT-24V-2P30A", "CONT-24V-2P30A")]),
        "F07": ("SYN-MP-01-v0-clean", "line_items", [
            (1, "L01", 0, "sku", "WO-004701", "WO-004701", "WO-004701"),
            (2, "L09", 0, "sku", "WO-004724", "WO-004724", None),
            (2, "L10", 1, "net_line", "$100.00", "$100.00", None)])}
    for family, (fixture, table, rows) in cases.items():
        stem = B / "evidence" / (fixture + ".measured")
        raw = Path(str(stem) + ".raw.txt")
        obs = read(Path(str(stem) + ".observation.json"))
        rendered = read(Path(str(stem) + ".render.json"))
        assert rendered["pdf_sha256"] == digest(ROOT / "evaluation/synthetic/pdfs" / family / (fixture + ".pdf"))
        score, = [item for item in scores["scores"] if item["fixture_id"] == fixture]
        assert digest(raw) == score["raw_sha256"] == obs["native"]["text_sha256"] == obs["raw_output"]["full_sha256"]
        assert obs["kind"] == "measured" and obs["native"]["finish_reason"] == "stop"
        text = raw.read_bytes().decode("utf-8")
        pred = native["extract_prediction"](native["parse_native"](text), read(core / "mapping.json"))
        assert not pred["parse_errors"]
        for pn, rid, ordinal, column, printed, raw_value, final in rows:
            d, = [c for c in score["cells"]["details"] if
                  (c["page"], c["row_id"], c["column"], c["table"]) == (pn, rid, column, table)]
            assert (d["expected_printed"], d["predicted"]) == (printed, final)
            page_text = text.split("<PAGE>")[pn]
            prefix = f"<tr><td>{rid}</td>" if family == "F07" else f"<tr><td>{raw_value}</td>"
            row_text = page_text.split(prefix)
            assert len(row_text) == 2
            assert f"<td>{raw_value}</td>" in prefix + row_text[1].split("</tr>")[0]
            matches = [t for t in pred["tables"] if t["page"] == pn and t["table_id"] == table]
            if final is None:
                assert not matches
            else:
                t, = matches
                assert t["rows"][ordinal]["values"][t["columns"].index(column)] == final
    print("WP-0007: 2 measured documents; 5 selected fields verified, including 2 absent mapped values.")


if __name__ == "__main__":
    check_development()
    check_baseline()
