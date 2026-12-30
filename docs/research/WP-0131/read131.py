"""Evaluate the single final state. Weight-free probes also test the initialization."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fit131 import FIT, setup, controls, reader, require, splits, digest
from strips131 import render, perturb
from score131 import summary


@torch.inference_mode()
def predict(net, strip):
    prepared = reader.prepare(strip)
    path = net(prepared[None])[:, 0].argmax(-1).tolist()
    return reader.decode(path)


def load(net, receipt):
    weight = FIT / "reader.npz"
    require(sha256(weight.read_bytes()).hexdigest() == receipt["checkpoint"], "checkpoint")
    with np.load(weight, allow_pickle=False) as values:
        state = {key: torch.from_numpy(row) for key, row in values.items()}
    net.load_state_dict(state, strict=True)
    net.eval()


def probes(net, rows, receipt):
    examples = list(render(rows))
    initial = [predict(net, im) for im in examples]
    if receipt is not None:
        load(net, receipt)
    result = []
    for (kind, text, *_), im, control in zip(rows, examples, initial, strict=True):
        preds = {k: predict(net, x) for k, x in perturb(im).items()}
        result.append(dict(kind=kind, target=text, initial=control, **preds))
    return result


def register(net):
    from experiment130 import inputs, pdfium, raster
    from lines130 import detect
    _, controls_by_page = controls()
    pdf, _, stamps, _ = inputs()
    result = []
    with pdfium.PdfDocument(pdf) as doc:
        for page, stamp in zip(controls_by_page, stamps, strict=True):
            gray = raster(doc, stamp)
            boxes = detect(gray)
            require([list(b) for b in boxes] == [b for b, *_ in page["page"]], "detector")
            cache = {}

            def read(box):
                key = tuple(box)
                if key not in cache:
                    cache[key] = predict(net, gray.crop(key))
                return cache[key]

            for i, (ref, *_) in enumerate(page["refs"]):
                result.append([page["number"], i + 1, read(ref), read(boxes[i]),
                               read(page["saved"][i][0]), read(page["pad1"][i][0])])
    return result


def run(receipt):
    net = setup()
    train, rows = splits()
    if receipt is not None:
        require(digest(train) == receipt["train"]["labels"] and
                digest(rows) == receipt["train"]["probes"], "generation")
    generated = probes(net, rows, receipt)
    known = register(net)
    require(not torch.cuda.is_initialized(), "device")
    return dict(totals=summary(generated, known), generated=generated, register=known)


if __name__ == "__main__":
    require(len(sys.argv) == 2 and sys.argv[1] in ("smoke", "predict", "replay"), "mode")
    mode = sys.argv[1]
    if mode == "smoke":
        net = setup()
        sample = probes(net, splits()[1][::32], None)
        require(all(p["tight"] == p["initial"] for p in sample), "unstable init")
        print("12 probes with 3 transforms and initial control OK")
    else:
        raw = (FIT / "fit.json").read_bytes()
        if mode == "replay":
            require(raw == (HERE / "fit.json").read_bytes(), "fit receipt")
        result = run(json.loads(raw))
        data = (json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode()
        if mode == "predict":
            with (FIT / "predictions.json").open("xb") as f:
                f.write(data)
        else:
            require(data == (HERE / "predictions.json").read_bytes(), "prediction mismatch")
            print("384 synthetic probes and 1,116 register lines replay exactly")
        print(sha256(data).hexdigest())
