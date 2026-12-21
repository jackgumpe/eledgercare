"""Shared validation of stock records. No torch, PDFium or device access."""
from pathlib import Path
import json
import math
import os
import statistics
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare import HERE, ROOT, PDFS, WARM, DENSE, require, protocol, sha
from formats import native_page

GIB = 2**30
COORD = ROOT / "docs/coordination/WP-0066"
SOURCES = [WARM] + [DENSE] * 6
PAGE = 128827
IMAGE = 128815


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def publish(path, value):
    data = encode(value)
    temp = path.with_suffix(".pending")
    with temp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.link(temp, path, follow_symlinks=False)
    temp.unlink()
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return sha(data)


def path_of(w):
    key = (w["triton"], w["triton_ok"], w["triton_none"], w["dense"], w["handled"])
    paths = {(12, 12, 0, 0, 0): "triton", (12, 0, 12, 12, 12): "dense_after_import_error",
             (12, 0, 12, 12, 0): "dense_after_none", (0, 0, 0, 12, 0): "dense_only"}
    require(key in paths, "ambiguous prefill " + str(key))
    return paths[key]


def validate(row, pre, slot):
    raster = row["raster"]
    require(raster == pre["rasters"][SOURCES[slot]] and raster["source_sha256"] == PDFS[SOURCES[slot]]
            and raster["page"] == 1 and raster["dpi"] == 300, "raster")
    require(row["prompt"] == pre["prompt"] == protocol.PROMPT and
            row["kwargs"] == pre["kwargs"] == protocol.build_call_kwargs(1), "call")
    out = row["raw"]
    w = row["witness"]
    ids = row["token_ids"]
    n = len(ids)
    require(0 < len(out.encode()) <= protocol.MAX_RAW_OUTPUT_BYTES and out.startswith("<PAGE>")
            and out.count("<PAGE>") == 1 and row["raw_sha256"] == sha(out.encode()), "UTF-8")
    require(row["page"] == native_page(out, raster["points"]) and row["page"]["text"].strip(), "page")
    require(0 < n == row["count"] < 8000 and ids[0] == PAGE and ids.count(PAGE) == 1 and 1 not in ids
            and all(type(x) is int and x >= 0 for x in ids), "IDs")
    require(row["native_match"] and row["stop"] == "stop" and row["pages"] == row["expected"] == 1
            and w["returned"] == 1 and w["eos"] == 1 and not w["tripwire"], "native result")
    require(all(w[k] == n+1 for k in ("forwards", "ngram", "page", "layout")), "guard count")
    prompt = w["prompt_ids"]
    require(prompt[:275] == [0, PAGE] + [IMAGE]*273 and prompt.count(PAGE) == 1
            and prompt.count(IMAGE) == 273 and len(prompt) > 275, "prompt layout")
    blocks = [0 if IMAGE in prompt[j:j+32] else -1 for j in range(0, len(prompt), 32)]
    require(w["prefill_layout"] == dict(bmin=[blocks], bmax=[blocks], pp=[1], mcum=[1]), "page blocks")
    require(w["prefill_ids"] == list(range(12)) and w["prefill_ok"] and w["decode_positions_ok"]
            and w["decode_positions_checked"] == 12*n, "positions")
    require(w["bail"] == 0 and w["layers"] == dict(decode=[n]*12, coords=[n+1]*12, indexer=[n+1]*12,
                                                   scores=[n+1]*12, attend=[n]*12), "layer path")
    expected = dict(idx_scale=128/math.sqrt(128), floor=1e-4, sigma=1., K=12, topm=16, stage="head_cls",
                    block=32, local=128, image=True, index_dim=128)
    require(w["router"] == [expected]*12, "inference settings")
    return path_of(w)


def summary(times, hashes):
    result = dict(ordered_ns=times, complete=len(times) == len(hashes) == 6, repeatable=False)
    if result["complete"]:
        require(all(type(t) is int and t > 0 for t in times), "times")
        median = statistics.median(times)
        span = (max(times)-min(times))/median
        result.update(median_ns=median, range_ns=[min(times), max(times)], relative_span=span,
                      unstable=span > .05, repeatable=len(set(hashes)) == 1)
    return result


def replay(folder, pre):
    terminal = read(folder / "terminal.json")
    starts = [i for i in range(7) if (folder / f"start-{i}.json").exists()]
    require(starts == list(range(len(starts))) == terminal["attempted"], "slot order")
    digests, times = [], []
    path = None
    last = 0
    for i in terminal["valid"]:
        rowpath = folder / f"output-{i}.json"
        row = read(rowpath)
        digest = sha(rowpath.read_bytes())
        receipt = read(folder / f"time-{i}.json")
        raw = read(folder / f"raw-{i}.json")
        native, = raw["native"]
        require(native["text"] == raw["raw"] == row["raw"] and raw["count"] == row["count"]
                and native["token_ids"] == row["token_ids"] and native["finish_reason"] == row["stop"]
                and native["num_pages_out"] == row["pages"] and native["expected_pages"] == row["expected"]
                and native["prompt_len"] == len(row["witness"]["prompt_ids"]), "native linkage")
        p = validate(row, pre, i)
        require(path is None or path == p, "changed prefill")
        path = p
        require(receipt["sha256"] == digest and rowpath.read_bytes() == encode(row), "output seal")
        phases = receipt["phase_ns"]
        begin = read(folder / f"start-{i}.json")["mono"]
        require(last < begin <= phases[0] and sorted(phases) == phases and
                0 < phases[-1]-phases[0] == receipt["elapsed_ns"] <= 360*10**9 and
                0 < receipt["cuda_max_reserved_bytes"] <= 12*GIB, "time or memory")
        valid = read(folder / f"valid-{i}.json")
        require(valid["sha256"] == digest and valid["path"] == path and valid["modules"] > 0
                and phases[-1] <= valid["mono"] <= begin+360*10**9, "slot receipt")
        last = valid["mono"]
        if i:
            digests.append(digest)
            times.append(receipt["elapsed_ns"])
    require(terminal["valid"] == starts[:len(terminal["valid"])] and
            terminal["not_started"] == list(range(len(starts), 7)), "attempt ledger")
    require(terminal["status"] != "complete" or terminal["valid"] == list(range(7)), "false success")
    if terminal["status"] == "complete":
        boot = read(folder / "loaded.json")
        end = read(folder / "verified.json")
        require(boot["weights"] == end["weights"] and len(boot["weights"]["routers"]) == 60
                and boot["modules"] > 0 and end["modules"] >= boot["modules"], "integrity")
        opened = read(folder / "opening.json")
        samples = read(folder / "observations.json")
        require(len(samples) == terminal["observations"] and any(s["owned_mib"] > 0 for s in samples)
                and all(s["compute"] in (0, 1) and s["bytes"] <= 8*GIB and s["free"] >= 20*GIB for s in samples)
                and opened["gpu"]["compute"] == terminal["gpu"]["compute"] == 0
                and opened["gpu"]["free_mib"] >= 10240
                and opened["mono"] < boot["ready_ns"] <= opened["mono"] + 600*10**9
                and last < end["mono"] <= terminal["mono"] <= opened["mono"] + 2400*10**9, "envelope")
        require(terminal["returncode"] == 0 and terminal["released"] and terminal["observations"] > 1,
                "lease return")
    elif len(times) == 6:
        return dict(ordered_ns=times, complete=False, repeatable=False, status=terminal["status"])
    return dict(summary(times, digests), prefill=path, sha256=digests, status=terminal["status"])


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "evidence"
    print(json.dumps(replay(folder, read(COORD / "preflight.json")), indent=2))
