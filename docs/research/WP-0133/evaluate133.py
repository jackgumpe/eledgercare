"""Read-only evaluation, including a separate batch-one loaded timing run."""
from functools import lru_cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from train133 import (ARMS, CHAIR, boundary, locator, original, paths, read131, require,
                      setup, state)
from synthetic133 import FONTS, GAPS, Image, assessment, digest
from recount133 import READERS, TIMED, proposals_for

LIMIT = 128


def restore(model, arm, receipt):
    path = CHAIR/arm/"final.npz"
    require(receipt["arm"] == arm and
            sha256(path.read_bytes()).hexdigest() == receipt["checkpoint"], "checkpoint")
    with np.load(path, allow_pickle=False) as saved:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in saved.items()}, strict=True)
    require(state(model) == receipt["state"], "restored model")
    return model.eval()


def models(receipts):
    nets = dict(old=original(setup()))
    for arm in ARMS:
        net = read131.reader.LineReader().cpu() if arm in READERS else locator(arm)
        nets[arm] = restore(net, arm, receipts[arm])
    return nets


def learned(image, model):
    x, columns = boundary.features(image)
    logits = model(x[None])[0]
    return boundary.decode(image, columns, logits)


def read(net, im):
    return read131.predict(net, im)


def recognize(image, boxes, function, cache):
    if len(boxes) > LIMIT:
        return None
    strings = []
    for box in boxes:
        if box not in cache:
            cache[box] = function(image.crop(box))
        strings.append(cache[box])
    return " ".join(strings)


def trace(nets):
    @lru_cache(maxsize=16384)
    def cached(arm, size, pixels):
        return read(nets[arm], Image.frombytes("L", size, pixels))

    rows, keys = [], []
    for m, sample in assessment():
        keys.append([m, sample.key()])
        image = sample.image
        require(image.width <= 8192 and image.height <= 512, "input limits")
        boxes = paths.proposals(image)
        boxes["plain"] = learned(image, nets["plain"])
        boxes["bit"] = learned(image, nets["contact"])
        # Diagnostics with access to annotated positions, always separate.
        boxes["tight"] = list(sample.boxes)
        boxes["full"] = [(l, 0, r, image.height) for l, _, r, _ in sample.boxes]
        boxes["line"] = [(0, 0, *image.size)]
        text = {}
        for arm in READERS:
            cache = {}
            def fetch(crop):
                return cached(arm, crop.size, crop.tobytes())
            text[arm] = {key: recognize(image, cuts, fetch, cache) for key, cuts in boxes.items()}
        rows.append(dict(meta=m, truth=sample.text, boxes=boxes, text=text))
    require(digest(keys) == json.loads((HERE/"preflight.json").read_bytes())["test"],
            "assessment identity")
    return rows


def bench_lines():
    for m, s in assessment():
        f, g, h = FONTS.index(m["font"]), list(GAPS).index(m["gap"]), int(m["height"] == 30)
        if (m["template"] == 1 and m["replica"] == 0 and
                (m["position"] == "moved") == bool((f+g+h) % 2) and
                m["offset"] == 8*((f+h) % 2)):
            yield ("initial" if m["position"] == "initial" else "any"), s.image


def bench_one(nets, arm, grammar, image):
    name, form = arm.split(".")
    net = nets[name]
    if form == "line":
        return paths.parse(read(net, image), grammar)
    if form in ("plain", "bit"):
        cuts = learned(image, nets["plain" if form == "plain" else "contact"])
        text = recognize(image, cuts, lambda crop: read(net, crop), {})
        return "?" if text is None else paths.parse(text, grammar)
    boxes = paths.proposals(image)
    cache = {}
    answers = [recognize(image, boxes[key], lambda crop: read(net, crop), cache)
               for key in proposals_for(form)]
    if None in answers:
        return "?"
    if form == "dual":
        return paths.dual(*answers, grammar)
    return paths.parse(answers[0], grammar)


def timing(nets):
    samples = list(bench_lines())
    require(len(samples) == 48, "12 pages")
    runs = {arm: [] for arm in TIMED}
    for trial in range(4):
        for j in range(len(TIMED)):
            arm = TIMED[(j+3*trial) % len(TIMED)]
            start = time.perf_counter_ns()
            for grammar, image in samples:
                bench_one(nets, arm, grammar, image)
            if trial:
                runs[arm].append(time.perf_counter_ns()-start)
    return dict(pages=12, unit="ns", trials=runs)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "seal":
        data = {arm: json.loads((CHAIR/arm/"fit.json").read_bytes()) for arm in ARMS}
        models(data)
        print(json.dumps(data, indent=2, allow_nan=False))
        sys.exit(0)
    all_nets = models(json.loads((HERE/"fits.json").read_bytes()))
    with torch.inference_mode():
        if mode == "time":
            print(json.dumps(timing(all_nets), indent=2))
        elif mode in ("predict", "verify"):
            raw = json.dumps(trace(all_nets), separators=(",", ":"), allow_nan=False).encode()
            if mode == "verify":
                require(raw == gzip.decompress((HERE/"lines.json.gz").read_bytes()), "traces")
                print("verified", len(raw), "bytes", sha256(raw).hexdigest())
            else:
                sys.stdout.buffer.write(gzip.compress(raw, compresslevel=6, mtime=0))
        else:
            raise ValueError("mode")
    require(not torch.cuda.is_initialized(), "device")
