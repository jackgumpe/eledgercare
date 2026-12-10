"""Aggregate the chair's published filtered events by CRC-path region (public data only).

  python -I -B docs/research/WP-0061/claude/public_regions.py

Regions are the half-open RVAs bound in symbols-check.json. Also reports the p05-1
sensitivity in which its ntdll/kernel images are treated as the same build as the other
runs (see the review), using the chair's own phase rule and clock bracket.
"""
import gzip
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYM = json.loads((Path(__file__).with_name("symbols-check.json")).read_text())
T = SYM["targets"]
U = SYM["unnamed_and_neighbour_code"]
REGIONS = {
    "crc32_sse42_simd_": tuple(T["crc32_sse42_simd_"]["pdata"]),
    "crc32_z": tuple(T["crc32_z"]["pdata"]),
    "crc32_z_callee_unnamed": (U["crc32_z_callee_in_gap"]["begin"], U["crc32_z_callee_in_gap"]["end"]),
    "crc32_export_thunk": (U["export_jump_target"]["begin"], U["export_jump_target"]["end"]),
    "RtlComputeCrc32": (T["RtlComputeCrc32"]["publics"][0][0], T["RtlComputeCrc32"]["section_contribution"]["end"]),
    "crc32_avx512_simd_": tuple(U["crc32_avx512_simd_"]["pdata"]),
}


def runs():
    for p in sorted((ROOT / "evidence").glob("*.json.gz")):
        yield json.loads(gzip.decompress(p.read_bytes()))


def clock(run):
    tm = dict(run["trace_marks"])
    v = max(lo - tm[i] for i, lo, hi in run["worker_marks"])
    w = min(hi - tm[i] for i, lo, hi in run["worker_marks"])
    return v, w


def main():
    out = dict(regions={k: list(v) for k, v in REGIONS.items()}, runs=[], totals=Counter())
    for r in runs():
        v, w = clock(r)
        windows = [(a, b) for _, a, b in r["phases"]]
        c = Counter()
        for e in r["events"]:
            certain = any(a <= e["q"] + v and e["q"] + w < b for a, b in windows)
            if e["module"] == "ntdll" and e["rva"] is not None:
                for k, (a, b) in REGIONS.items():
                    if a <= e["rva"] < b:
                        c[k] += 1
                        if certain:
                            c[k + "@compute"] += 1
            c["reason:" + e["reason"]] += 1
            if certain:
                c["compute:" + e["identity"] + ":" + e["mode"]] += 1
        out["runs"].append(dict(id=r["id"], arm=r["arm"], events=len(r["events"]), **dict(sorted(c.items()))))
        out["totals"].update(c)

    # p05-1 same-build sensitivity (model-dependent; not the frozen primary).
    p5 = next(r for r in runs() if r["id"] == "p05-1")
    v, w = clock(p5)
    windows = [(a, b) for _, a, b in p5["phases"]]
    s = Counter()
    for e in p5["events"]:
        if not any(a <= e["q"] + v and e["q"] + w < b for a, b in windows):
            continue
        s["certain"] += 1
        if e["mode"] == "kernel":
            s["K_if_kernel_address_is_kernel"] += 1
        elif e["mode"] == "user" and e["rva"] is not None and e["module"] == "ntdll":
            a, b = REGIONS["crc32_sse42_simd_"]
            s["C_if_same_ntdll" if a <= e["rva"] < b else "H_ntdll_other"] += 1
        elif e["mode"] == "user" and e["identity"] == "exact":
            s["H_exact_other_image"] += 1
        else:
            s["unresolved:" + e["mode"] + ":" + e["reason"]] += 1
        names = sorted({c["name"].lower() + ":" + c["status"] for c in e["candidates"]}) or ["none"]
        s["candidates:" + e["mode"] + ":" + "|".join(names)] += 1
    out["p05_1_same_build_sensitivity"] = dict(sorted(s.items()))
    out["totals"] = dict(sorted(out["totals"].items()))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
