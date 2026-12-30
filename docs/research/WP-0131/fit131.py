"""Exactly one chair-owned CPU fit. An import or a preflight never enters optimization."""
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from strips131 import SEED, reader, splits, train_data, digest, require

ROOT = HERE.parents[2]
WORK = Path("/home/eledgercare/eLedgerCare-Speed/WP-0131/chair")
CHECK = WORK / "preflight.json"
FIT = WORK / "fit"
STEPS, BATCH = 2800, 16
PARAMS = 87088
HISTORY = HERE.parent / "WP-0130" / "evidence.json"


def setup():
    require(os.getenv("CUDA_VISIBLE_DEVICES") == "" and not torch.cuda.is_initialized(),
            "CPU only")
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.random.default_generator.manual_seed(SEED)
    net = reader.LineReader().cpu().eval()
    require(sum(p.numel() for p in net.parameters()) == PARAMS, "parameter count")
    return net


def hashed(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, path.name)
    return json.loads(raw)


def controls():
    src = hashed(HERE.parent / "WP-0113" / "truth.json",
                 "d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae")
    pages = hashed(HISTORY, "d24ba2d8a84472d714e11906644236310a31b9132d613663e479fbfc709e2c15")
    require(pages["totals"]["page"]["exact_pages"] == 192 and
            pages["totals"]["reference"]["short"] == 0, "controls")
    for p in pages["records"]:
        for i, (ref, n, t, m) in enumerate(p["refs"]):
            require(p["page"][i] == [ref, t, [[i, n]]], "reference mismatch")
            for arm in ("saved", "pad1"):
                contacts = p[arm][i][2]
                require(len(contacts) == 1 and contacts[0][0] == i, "association")
    return src, pages["records"]


def data():
    src, _ = controls()
    train, probes = splits()
    train_set, probe_set = ({s for _, s, *_ in part} for part in (train, probes))
    known = {s for p in src for s, *_ in p["lines"]}
    require(not ((train_set | probe_set) & known or train_set & probe_set), "split overlap")
    buckets, info = train_data(train)
    info["probes"] = digest(probes)
    return buckets, info


def batches(buckets):
    rng = random.Random(SEED + 3)
    while True:
        epoch = []
        for t, examples in sorted(buckets.items()):
            indices = list(range(len(examples)))
            rng.shuffle(indices)
            for start in range(0, len(indices), BATCH):
                epoch.append((t, indices[start:start+BATCH]))
        rng.shuffle(epoch)
        for t, idx in epoch:
            labels, xs = zip(*(buckets[t][i] for i in idx), strict=True)
            yield t, labels, torch.stack(xs)


def write(path, obj):
    with path.open("x") as f:
        print(json.dumps(obj, indent=2, allow_nan=False), file=f)


def preflight(net, buckets, info):
    t, labels, x = next(batches(buckets))
    before = {k: p.clone() for k, p in net.state_dict().items()}
    value = reader.loss(net(x), labels, [t] * len(labels))
    value.backward()
    require(all(p.grad is not None and torch.isfinite(p.grad).all() for p in net.parameters())
            and all(torch.equal(p, before[k]) for k, p in net.state_dict().items()),
            "gradient control")
    require(not torch.cuda.is_initialized(), "device")
    print(json.dumps(info), "gradient OK, unchanged", float(value.detach()), flush=True)


def rate(step):
    if step <= 120:
        return .0003 + .0027 * step / 120
    return .0001 + .00145 * (1 + math.cos(math.pi * (step - 120) / (STEPS - 120)))


def optimize(net, buckets, info):
    require(info == json.loads(CHECK.read_bytes()), "different training data")
    FIT.mkdir(mode=0o700)  # exclusive, never overwrite a previous attempt
    start = time.monotonic()
    optimizer = torch.optim.AdamW(net.parameters(), lr=.0003, weight_decay=.001)
    net.train()
    stream = batches(buckets)
    log, examples, losses = [], 0, []
    for step in range(1, STEPS + 1):
        require(time.monotonic() - start < 900, "time cap")
        t, labels, x = next(stream)
        optimizer.param_groups[0]["lr"] = rate(step)
        optimizer.zero_grad(set_to_none=True)
        loss = reader.loss(net(x), labels, [t] * len(labels))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5.0, error_if_nonfinite=True)
        optimizer.step()
        losses.append(loss.item())
        examples += len(labels)
        if step % 100 == 0:
            seconds = time.monotonic() - start
            log.append(dict(step=step, examples=examples, loss100=sum(losses)/100, seconds=seconds))
            print(json.dumps(log[-1], allow_nan=False), flush=True)
            losses.clear()
    require(not torch.cuda.is_initialized() and all(torch.isfinite(p).all()
            for p in net.state_dict().values()) and seconds < 900, "final state")
    weight = FIT / "reader.npz"
    with weight.open("xb") as f:
        np.savez(f, **{k: p.detach().cpu().numpy() for k, p in net.eval().state_dict().items()})
    write(FIT / "fit.json", dict(seed=SEED, params=PARAMS, train=info, log=log,
                                 checkpoint=sha256(weight.read_bytes()).hexdigest()))


if __name__ == "__main__":
    require(len(sys.argv) == 2 and sys.argv[1] in ("check", "release", "fit"), "mode")
    model = setup()
    groups, meta = data()
    if sys.argv[1] == "fit":
        optimize(model, groups, meta)
    else:
        preflight(model, groups, meta)
        if sys.argv[1] == "release":
            write(CHECK, meta)
