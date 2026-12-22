"""Three synthetic Linux workloads, including two live page changes in one call."""
from pathlib import Path
import sys
from contextlib import closing

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0066")]
from audit import ROOT, PAGE, IMAGE, native_page, path_of, read, require, sha
from prepare import protocol, WARM, PDFS

CASES = ("short", "order", "boundary")
FILES = {
    "warm": (WARM, PDFS[WARM], 1, [1]),
    "short": ("docs/evaluation/WP-0015/dev/short/source.pdf",
              "10f84af9a8c803f78e53bc4b43739f680aa557f2a6e2b8cf343ca9697aba402a", 1, [1]),
    "order": ("docs/coordination/WP-0023/fixtures/development.pdf",
              "0ac89ffffc412ec73573ecc7bd3daae0c6748ca69e304a59841ded180e2a7f66", 12, [7]),
    "boundary": ("docs/evaluation/WP-0015/dev/boundary/source.pdf",
                 "b276156fc8c6c1cb55265977fd664c7d91bf1512bcdbd02455ae7eb9ea634966", 4, [1,2,3]),
}
PLAN = ROOT/"docs/coordination/WP-0074"


def prompt(case):
    return [0] + ([PAGE]+[IMAGE]*273)*len(FILES[case][3]) + [37460,4366,76466,16]


def layout(case):
    ids = prompt(case)
    page, lo, hi = -1, [], []
    for k in range(0, len(ids), 32):
        images = []
        for token in ids[k:k+32]:
            if token == PAGE:
                page += 1
            if token == IMAGE:
                images.append(page)
        lo.append(min(images, default=-1))
        hi.append(max(images, default=-1))
    return dict(bmin=[lo], bmax=[hi], pp=[page+1], mcum=[page+1])


def candidates(case, ids):
    bounds = layout(case)
    count = len(prompt(case))
    page = -1
    for j, token in enumerate(ids):
        page += int(token == PAGE)
        b = (count+j)//32
        mask = [0 <= low <= page <= high for low, high in
                zip(bounds["bmin"][0], bounds["bmax"][0], strict=True)]
        mask += [False]*(b+1-len(mask))
        if not any(mask):
            mask = [True]*(b+1)
        yield mask


def expected_rgb(case):
    path = ROOT/FILES[case][0]
    if case == "warm":
        return [read(PLAN.parent/"WP-0066/preflight.json")["rasters"][WARM]["rgb_sha256"]]
    if case == "order":
        return [read(path.with_name("manifest.json"))["windows"]["long"][0]["rgb_sha256"]]
    return [read(path.with_name("rasters.json"))["pages"][p-1]["rgb_sha256"] for p in FILES[case][3]]


def render(case):
    import pypdfium2 as pdfium
    src, digest, count, numbers = FILES[case]
    data = (ROOT/src).read_bytes()
    require(sha(data) == digest, "PDF changed")
    images, rasters = [], []
    try:
        with pdfium.PdfDocument(data) as doc:
            require(len(doc) == count, "page count")
            for number in numbers:
                with closing(doc[number-1]) as page, closing(page.render(scale=protocol.RENDER_SCALE)) as bm:
                    img = bm.to_pil().convert("RGB")
                    images.append(img)
                    require(img.mode == "RGB" and 0 < min(img.size) <= max(img.size) <= 6000, "raster")
                    rasters.append(dict(source=src, source_sha256=digest, page=number,
                                        points=list(page.get_size()), width=img.width, height=img.height,
                                        dpi=300, rgb_sha256=sha(img.tobytes()),
                                        renderer=str(pdfium.version.PDFIUM_INFO)))
        require([x["rgb_sha256"] for x in rasters] == expected_rgb(case), "raster reference")
        return images, rasters
    except BaseException:
        for img in images:
            img.close()
        raise


def parse(raw, rasters):
    require(raw.startswith("<PAGE>") and raw.count("<PAGE>") == len(rasters), "raw markers")
    return [dict(source_page=r["page"], output=native_page("<PAGE>"+s, r["points"]))
            for s, r in zip(raw.split("<PAGE>")[1:], rasters, strict=True)]


def validate(row, case, inputs):
    ids, n, w = row["token_ids"], row["count"], row["witness"]
    pages = len(FILES[case][3])
    require(row["case"] == case and row["rasters"] == inputs[case] and
            row["kwargs"] == protocol.build_call_kwargs(pages) and row["prompt"] == protocol.PROMPT,
            "input linkage")
    raw = row["raw"]
    require(row["native_match"] and n == len(ids) and 0 < n < 8000*pages and ids[0] == PAGE
            and ids.count(PAGE) == pages and 1 not in ids and all(type(t) == int and t >= 0 for t in ids)
            and row["pages"] == row["expected"] == pages and row["stop"] == "stop"
            and row["raw_sha256"] == sha(raw.encode()) and 0 < len(raw.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES
            and row["parsed"] == parse(raw, inputs[case]), "native output")
    require(w["returned"] == w["eos"] == 1 and not w["tripwire"] and w["bail"] == 0
            and all(w[k] == n+1 for k in ("forwards","ngram","page","layout"))
            and w["prompt_ids"] == prompt(case) and w["prefill_layout"] == layout(case)
            and w["prefill_ids"] == list(range(12)) and w["prefill_ok"] and w["decode_positions_ok"]
            and w["decode_positions_checked"] == 12*n and
            w["layers"] == dict(decode=[n]*12, coords=[n+1]*12, indexer=[n+1]*12,
                                scores=[n+1]*12, attend=[n]*12), "witness")
    require(w["router"] == [dict(idx_scale=128/128**.5, floor=1e-4, sigma=1., K=12, topm=16,
                                 stage="head_cls", block=32, local=128, image=True, index_dim=128)]*12,
            "router config")
    require(path_of(w) == "triton", "prefill path")


if __name__ == "__main__":
    import json
    result = {}
    for name in FILES:
        images, result[name] = render(name)
        for image in images:
            image.close()
    print(json.dumps(result, indent=2))
