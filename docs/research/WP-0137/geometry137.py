"""Source pins and exact sampling arithmetic. No reader imports or examples on disk."""
import ast
from fractions import Fraction
from hashlib import sha1, sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "dfd4803ccecbb2e1adaeca9ab6b8a4876e558812"
REV = "0480966938291445591f69f08a13b041c073a96a"
PIN = "625c36729f0ac26097c6cbd2a695489e694b51f484a006315afd9cd9ba3a4198"
PATHS = """research/astra/source-manifest.json
research/astra/sources/hf-modeling_unlimitedocr.py.txt
research/astra/sources/hf-deepencoder.py.txt
workers/local_ocr/manifests/model-files.json
workers/local_ocr/local_ocr/protocol.py
workers/local_ocr/local_ocr/worker.py""".split()
PATHS += ["docs/research/WP-" + name for name in """
0086/inputs.py 0113/raw113.py 0118/probe118.py 0124/immediate124.py 0124/probe124.py
0127/worker127.py 0127/document127.py 0127/spacing127.py 0130/lines130.py 0130/reader130.py
0131/read131.py 0133/boundary133.py 0133/evaluate133.py 0134/evaluate134.py 0135/protocol.md
0123/probe123.py 0131/fit131.py 0131/strips131.py 0133/train133.py""".split()]
T = 128


def require(test, name):
    if not test:
        raise ValueError(name)


def source_grid():
    files = {path: (ROOT / path).read_bytes() for path in PATHS}
    rows = "".join(f"{sha256(data).hexdigest()}  {path}\n" for path, data in files.items())
    require(sha256(rows.encode()).hexdigest() == PIN, "source drift")
    copies = {r["path"]: r for r in json.loads(files[PATHS[0]])}
    manifest = json.loads(files[PATHS[3]])
    require(manifest["revision"] == REV, "worker revision")
    blobs = {r["path"]: r.get("git_blob_sha1") for r in manifest["files"]}
    for path in PATHS[1:3]:
        name = Path(path).name[3:-4]
        raw = files[path]
        require(copies[path]["revision"] == REV and
                copies[path]["sha256"] == sha256(raw).hexdigest() and
                blobs[name] == sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest(), name)
    # Read one literal dictionary. No imports from the inspected sources.
    fixed, = [ast.literal_eval(n.value) for n in ast.parse(files[PATHS[4]]).body
              if isinstance(n, ast.AnnAssign) and n.target.id == "FIXED_CALL_KWARGS"]
    base = fixed["base_size"]
    require(base == 1024 and fixed["crop_mode"] is False, "base mode")
    # Pinned deepencoder lines 645–647, 693–709 and 1027–1037.
    patches = base // 16
    axis = patches
    for _ in range(2):
        axis = (axis + 1) // 2   # kernel 3, padding 1, stride 2
    require((patches, axis) == (64, 16), "visual grid")
    return dict(base=BASE, files=len(files), list_sha256=PIN, baidu_revision=REV,
                crop_mode=False, padded_page_side=base, patch_grid_side=patches,
                visual_grid_side=axis, pitch=16*2*2, spatial_positions=axis**2,
                row_markers=axis, view_markers=1, page_slots=axis*(axis+1)+1,
                immediate="output token guard", ordered_line_supports=None)


def ratio(widths, heights, ink, extent):
    """One piecewise-constant height per cell. Inputs are constructed integers."""
    require(len(widths) == len(heights) == len(ink) == T, "length")
    require(all(type(v) is int and v > 0 for v in widths + heights)
            and sum(widths) == extent, "coverage")
    require(all(type(flag) is bool for flag in ink), "flags")
    travel = [Fraction(w, h) for w, h, mark in zip(widths, heights, ink) if mark]
    if len(travel) < 2:
        return None
    return max(travel) / min(travel)


def controls():
    full, heights, all_ink = [4]*T, [32]*T, [True]*T
    examples = {
        "uniform": (full, heights, all_ink, 512),
        "blank_only_variation": ([4, 2, 6, 4]*32, heights, [True, False, False, True]*32, 512),
        "one_ink": (full, heights, [True]+[False]*127, 512),
        "invented_warp": ([3, 5]*64, heights, all_ink, 512),
        "ratio_boundary": ([4, 6]*64, heights, all_ink, 640),
        "height_change": (full, [32, 16]*64, all_ink, 512),
        "matched_magnification": ([3, 5]*64, [24, 40]*64, all_ink, 512),
        "uniform_half_pixel_units": ([3]*T, [64]*T, all_ink, 384),
        "floored_edges_pixels": ([1, 2]*64, heights, all_ink, 192),
    }
    values = {k: ratio(*args) for k, args in examples.items()}
    require(list(values.values()) == [1, 1, None, Fraction(5, 3), Fraction(3, 2), 2, 1, 1, 2], "controls")
    for bad in ([4]*127, [4]*127+[0], [4]*127+[5]):
        try:
            ratio(bad, heights, all_ink, 512)
        except ValueError:
            continue
        raise ValueError("invalid coverage accepted")
    return {k: dict(max_over_min=str(v) if v is not None else None,
                    meets_ratio=v is not None and 2*v >= 3) for k, v in values.items()}


def former_reader():
    # At crop height 32 every admissible real column count 1..4096 is attainable.
    # These are nominal stride bins on a constant-height crop, not receptive fields.
    cases = {}
    for s in range(1, 4097):
        frames, pad = (s+3)//4, (-s) % 4
        last = s - 4*(frames-1)
        require(1 <= last <= 4 and 4*frames == s+pad, "stride cover")
        if frames == T:
            value = ratio([4]*(T-1)+[last], [32]*T, [True]*T, s)
            cases[s] = dict(pad=pad, terminal=last, full_bin_ratio=1,
                            all_ink_ratio=str(value), meets_ratio=2*value >= 3)
    require(list(cases) == [509, 510, 511, 512]
            and [s for s, v in cases.items() if v["meets_ratio"]] == [509, 510], "tail")
    return dict(real_widths_checked=4096, all_ink_hypothetical_128=cases)


if __name__ == "__main__":
    print(json.dumps(dict(source=source_grid(), former_reader=former_reader(), controls=controls(),
        screen=dict(cells=T, lines_per_family_gap=128, min_passing_lines=(4*128+4)//5,
                    fresh_lines_measured=0, observed_passing_lines=None, eligible=False,
                    reasons=["Page grid has no 128-cell line map.",
                             "Former reader has constant interior pitch, with possible end clipping.",
                             "No nominated full-line transform and ink flags on fresh families."])),
        sort_keys=True, indent=2))
