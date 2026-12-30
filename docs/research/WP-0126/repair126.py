"""Counterfactual string edits on private copies. Never modify or reissue token IDs."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "WP-0118"
sys.path.insert(0, str(OLD))
from grade118 import one, prev

# One incomplete line immediately followed by the identical beginning of a full box.
DUP = re.compile(r"^(<BLOCK>text\[(?:0|[1-9][0-9]{0,2}),)\n\1"
                 r"(?= [0-9]{1,3}, [0-9]{1,3}, [0-9]{1,3}\]<FORK>)", re.M)
CASES = ("y404", "y424", "y444", "y464", "offset", "prior")


def variants(raw):
    """Return deletion, LF-only substitution and LF-preserving deletion. No truth."""
    matches = list(DUP.finditer(raw))
    unchanged = raw, raw, raw
    if (len(matches) != 1 or raw.count("<BLOCK>") != raw.count("<FORK>")+1
            or not raw.startswith("<PAGE>") or raw.count("<PAGE>") != 3):
        return unchanged
    m, = matches
    lf = m.end(1)
    drop = raw[:m.start()] + raw[lf+1:]
    try:
        for part in drop.split("<PAGE>")[1:]:
            prev.reader.visible_page("<PAGE>"+part, (792, 1224))
    except (ValueError, RuntimeError):
        return unchanged
    spaces = raw[:lf] + "  " + raw[lf+1:]
    keep = raw[:lf+1] + raw[m.end():]
    return drop, spaces, keep


def read(path):
    return json.loads(path.read_bytes())


def grade(case, rows, raw):
    pages = [one(case, row, "<PAGE>"+part) for row, part in
             zip(rows, raw.split("<PAGE>")[1:], strict=True)]
    if case != "prior":
        for page in pages:
            page["geometry"].pop("following_band")
    return pages


def controls(raw, rows):
    # Even a unique duplicate can hide an unrelated wrong top coordinate.
    opener = "<BLOCK>text[214,\n"
    assert raw.count(opener) == 1
    for bad in (raw.replace(opener, "<BLOCK>text[213,\n"),
                raw.replace(opener, opener*2),
                raw.replace("text[214, 480,", "text[214,\n<BLOCK>text[214, 480,", 1)):
        assert variants(bad) == (bad,)*3
    shifted = raw.replace("214, 317, 764, 352]", "214, 287, 764, 352]")
    edited = variants(shifted)[0]
    page = grade("y404", rows, edited)[1]
    assert edited != shifted and page["ok"] and not page["passed"]
    assert page["geometry"]["rows"][2]["delta_pt"][1] < -8


def main():
    official = read(HERE.parents[1]/"coordination/WP-0126/results.json")["results"]
    totals, errors = defaultdict(lambda: [0, 0, 0]), defaultdict(list)
    for t, case in enumerate(CASES):
        records = {}
        for k, arm in enumerate("LIA", 3*t):
            path = HERE / f"evidence/output-{k}.json"
            trial = read(HERE / f"evidence/trial-{k}.json")
            assert sha256(path.read_bytes()).hexdigest() == trial["output"]
            out = records[arm] = read(path)
            assert out["case"] == case and trial["target"] == [case, arm]
            assert out["stop"] == "stop" and prev.token_loop(out["token_ids"]) is None
            assert "".join(p["raw"] for p in out["parsed"]) == out["raw"]
        raw = records["L"]["raw"]
        drop, spaces, keep = variants(raw)
        texts = {a: o["raw"] for a, o in records.items()}
        texts.update(R=drop, W=spaces, K=keep)
        # Only now consult the references.
        truth = read((OLD if case == "prior" else HERE)/"truth.json")
        rows = [r for r in truth if r["case"] == ("moved" if case == "prior" else case)]
        assert len(rows) == 3 and rows[1]["label"] == "Maple"
        pages = {a: grade(case, rows, text) for a, text in texts.items()}
        for k, arm in enumerate("LIA", 3*t):
            assert official[k]["slot"] == k and pages[arm] == official[k]["pages"]
        assert pages["K"] == pages["R"] and pages["W"] == pages["L"]
        assert variants(drop) == (drop,)*3  # idempotent
        if case == "offset":
            assert raw == drop == spaces == keep
        else:
            assert raw != drop and pages["L"][1]["failure"] == "malformed token"
            assert (pages["R"][0], pages["R"][2]) == (pages["L"][0], pages["L"][2])
            assert pages["R"][1]["passed"]
        for a, batch in pages.items():
            n = sum(p["passed"] for p in batch)
            repeated = prev.duplicate_pairs(batch)["701"]
            complete = n == 3 and repeated["expected_pages"] == repeated["retained_pages"]
            total = totals["challenges" if t < 4 else case, a]
            total[0] += n
            total[1] += 2*n
            total[2] += int(complete)
            expected = 2 if case != "offset" and a in ("L", "W") else 3
            assert n == expected and complete == (expected == 3)
        if t < 4:
            for a in "RIA":
                assert pages[a][1]["passed"]
                box = pages[a][1]["geometry"]["rows"][2]
                assert box["name"] == "following" and rows[1]["lines"][3][0].startswith("Order 703 ")
                values = [abs(v) for v in box["delta_pt"]]
                errors[a].extend(values)
                print(case, a, *("%.3f" % x for x in values))
        if t == 0:
            controls(raw, rows)
    for group in ("challenges", "offset", "prior"):
        print(group, "pages/orders/windows", {a: totals[group, a] for a in "LWRKIA"})
    for a, values in errors.items():
        assert len(values) == 16
        print(a, "mean absolute error (pt)", round(sum(values)/16, 4))
    for a in "IA":
        pairs = list(zip(errors["R"], errors[a], strict=True))
        print("R vs", a, "smaller/equal/larger", sum(x < y for x, y in pairs),
              sum(x == y for x, y in pairs), sum(x > y for x, y in pairs))
    print("Counterfactual grades only. No edits to official records.")


if __name__ == "__main__":
    main()
