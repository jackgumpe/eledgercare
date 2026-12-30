"""Offline decisions at the five observed LF forks. No runtime or policy imports."""
from base64 import b64decode
from hashlib import sha256
import json
from math import log
from pathlib import Path
from struct import pack, unpack
from zlib import decompress

HERE = Path(__file__).resolve().parent
CO = HERE.parents[1] / "coordination/WP-0124"
CASES = ("near", "far", "inset_near", "inset_far", "offset", "prior")
LF, H, BLOCK = 201, 262, 128828


def read(path, pin=None):
    data = path.read_bytes()
    assert pin is None or sha256(data).hexdigest() == pin
    return json.loads(data)


def arm(row, name, case):
    slot = row["slot"]
    path = HERE / "evidence"
    valid = read(path / f"valid-{slot}.json")
    trial = read(path / f"trial-{slot}.json", valid["sha256"])
    out, trace = (read(path / f"{k}-{slot}.json", trial[k]) for k in ("output", "scores"))
    assert trial["target"] == [case, name] == [row["case"], row["arm"]] == [out["case"], trace["arm"]]
    assert row["prefills"] == len(trace["discarded"])
    assert row["extra"] == sum(len(t["ids"]) for t in trace["discarded"])
    assert row["ids"] == 2 * sum(row["pages"]) and row["count"] == len(out["token_ids"])
    assert out["stop"] == "stop" and row["passed"] == all(row["pages"])
    return out, trace


def inspect(case, rows):
    (go, g), (io, i), (ao, a) = [arm(r, name, case) for r, name in zip(rows, "GIA", strict=True)]
    assert go["rasters"] == io["rasters"] == ao["rasters"]
    assert go["witness"]["prompt_ids"] == io["witness"]["prompt_ids"]
    assert go["token_ids"] == io["token_ids"] and go["raw"] == io["raw"]
    assert not i["discarded"] and not a["discarded"] and rows[0]["passed"] and rows[1]["passed"]
    if case == "offset":
        assert not g["discarded"] and not (g["events"] or i["events"] or a["events"])
        assert ao["token_ids"] == io["token_ids"] and ao["raw"] == io["raw"] and rows[2]["passed"]
        print(case, "no opportunity")
        return None

    attempt, = g["discarded"]
    initial, after = attempt["events"]
    event, following = i["events"]
    first, alt = (event["comparison"][k] for k in ("first", "candidate"))
    assert initial == dict(first, guard=event["guard"], follow=event["follow"])
    assert alt == attempt["alert"]["candidate"]
    assert g["events"] == [dict(alt, guard=event["guard"], follow=event["follow"]), following]
    assert event == dict(g["events"][0], comparison=event["comparison"])
    assert all(first[k] == alt[k] for k in ("position", "prefix", "raw", "page", "repeat", "earlier"))
    j = first["position"]
    prefix = io["token_ids"][:j]
    assert j == 196 and prefix == ao["token_ids"][:j] and attempt["ids"] == prefix + [LF]
    assert sha256(pack(f"<{j}I", *prefix)).hexdigest() == first["prefix"]
    assert io["token_ids"][j] == H and after["position"] == j+1
    n = after["decision"]
    assert after["guard"]["marker_cum"] == 2 and after["guard"]["page_len"] < 20000
    assert after["guard"] == following["guard"] and not following["decision"]["blocked"]
    assert not n["blocked"] and n["choice"] == n["native"] == n["free"] == BLOCK
    f, b = first["decision"], alt["decision"]
    assert f["choice"] == LF and b["choice"] == H and b["reason"] == "horizontal_survivor"
    assert f["native"] == b["native"] != H and f["blocked"] == b["blocked"] == [223]
    assert first["parts"]["201"] == "\n" and alt["parts"]["262"] == "  "
    raw = decompress(b64decode(first["raw"]["zlib_b64"], validate=True))
    assert sha256(raw).hexdigest() == first["raw"]["sha256"]
    z = unpack("<129280f", raw)
    for d in (f, b):
        k = d["choice"]
        rank = 1 + sum(v > z[k] or (v == z[k] and t < k) for t, v in enumerate(z) if t not in (1, 223))
        assert rank == d["rank"]
    gap = z[LF] - z[H]
    native = f["native"] == LF
    if native:
        assert a["events"] == attempt["events"] and ao["token_ids"][j:j+2] == [LF, BLOCK]
        assert rows[2]["pages"] == [True, False, True] and ",\n<BLOCK>" in ao["parsed"][1]["raw"]
    else:
        assert ao["token_ids"][j] == 223 and rows[2]["passed"]
    print(case, "ranks", f["rank"], b["rank"], "gap", gap,
          "N", LF if native else H, "M", LF if gap > log(100) else H,
          "LF path", "A failed middle" if native else "block decision only")
    return gap


def main():
    rows = read(CO / "results.json", "41f1f7e20d754c6be8d80435c81608405550d275d2a9e55ea7dfb92d227b4c44")["summary"]
    assert [r["slot"] for r in rows] == list(range(18))
    gaps = {}
    for t, case in enumerate(CASES):
        gap = inspect(case, rows[3*t:3*t+3])
        if gap is not None:
            gaps[case] = gap
    print("orders / passing pages / windows / returned IDs / extra prompts / discarded steps")
    for label, subset in (("challenge", rows[:12]), ("offset", rows[12:15]), ("prior", rows[15:])):
        for k, name in enumerate("GIA"):
            metrics = [(r["ids"], sum(r["pages"]), r["passed"], r["count"], r["prefills"], r["extra"])
                       for r in subset[k::3]]
            print(label, name, *map(sum, zip(*metrics, strict=True)))
    for threshold in [0, *sorted(set(gaps.values()))]:
        print("M threshold", threshold, "keeps LF on", [c for c, gap in gaps.items() if gap > threshold])

    # Same near decision evidence, reversed possible next winners. A field needs a decimal.
    parts = read(CO / "parts.json", "ff9c2b29d6c06bad8b088f6ef25ed0fb1982c5373f5e0635b6b2a3ecbc501df4")
    assert parts[str(BLOCK)]["part"] == "<BLOCK>"
    for lf_next, h_next in ((2722, BLOCK), (BLOCK, 2722)):
        good = {k: parts[str(n)]["part"].lstrip()[:1].isdecimal()
                for k, n in ((LF, lf_next), (H, h_next))}
        assert good[LF] != good[H] and parts["2722"]["part"] == "196"
        print("constructed near", lf_next, h_next, "starts decimal", good)


if __name__ == "__main__":
    main()
