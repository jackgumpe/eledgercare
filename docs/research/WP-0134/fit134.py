"""WP-0134 single-use fitting entry point. Checks, seal and replay never fit."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pages134 import (BATCH, FRESH, KINDS, PREV, ROUNDS, TEST, TRAIN, assessment, digest,
                      pins, require, training)
from train133 import (INITIAL, gradient, locator, objective, original, paths, reader_batch,
                      setup, state, write)
from evaluate133 import restore
import synthetic133

CHAIR = Path("/home/eledgercare/eLedgerCare-Speed/WP-0134/chair")
ARMS = ("single", "mixed")
STEPS = 1280
REFERENCE = json.loads((PREV/"fits.json").read_bytes())


def schedule():
    rng = random.Random(1343)
    n = ROUNDS*len(KINDS)
    result = [i for _ in range(4) for i in rng.sample(range(n), n)]
    require(len(result) == STEPS and BATCH == 8, "fit limit")
    return result


def historical():
    before = original(setup())
    frozen = restore(locator("plain"), "plain", REFERENCE["plain"])
    require(not frozen.contact and not torch.cuda.is_initialized(), "frozen path")
    return before, frozen


def prepare(arm, probe=None):
    batches, keys, labels, widths, slacks = [], [], [], [], []
    counts, gradients = Counter(), {}
    for kind, face, samples in training(arm == "mixed"):
        require(len(samples) == BATCH and face not in FRESH, "matched family")
        counts[face+"/"+kind] += BATCH
        keys.append([kind, face, [s.key() for s in samples]])
        labels.append([s.text for s in samples])
        batch, slack = reader_batch(samples)
        batches.append(batch)
        widths.append(batch[0].size(-1))
        slacks.append(slack)
        if probe is not None and kind not in gradients:
            gradients[kind] = gradient(probe, batch, True)
    families = TRAIN if arm == "mixed" else TRAIN[:1]
    expected = {f+"/"+k: ROUNDS*BATCH//len(families) for f in families for k in KINDS}
    require(counts == expected and len(batches)*4 == STEPS, "exposure")
    stats = dict(inputs=digest(keys), labels=digest(labels), examples=dict(counts),
                 groups=len(batches), min_slack=min(slacks), frames=sum(widths)*BATCH//4)
    return stats, batches, gradients, labels


def check(net, sep):
    receipt = dict(pins=pins(), reader=INITIAL, separator=REFERENCE["plain"]["checkpoint"],
                   previous_varied=REFERENCE["varied"]["checkpoint"], locator_state=state(sep),
                   start=state(net), schedule=digest(schedule()), steps=STEPS, gradients={})
    seen = {s.text for batch in synthetic133.training(True) for s in batch}
    exposed = set()
    for arm in ARMS:
        stats, batches, gradients, labels = prepare(arm, net)
        receipt[arm] = stats
        receipt["gradients"][arm] = gradients
        require(all(g["initial"] == receipt["start"] for g in gradients.values()), "changed state")
        exposed.update(t for group in labels for t in group)
        del batches
    require(receipt["single"]["labels"] == receipt["mixed"]["labels"] and
            receipt["single"]["inputs"] != receipt["mixed"]["inputs"], "font contrast")
    seen.update(exposed)
    keys, ids, invalid, targets, max_width = [], Counter(), Counter(), set(), 0
    per_face = {f: [] for f in TEST}
    for m, s in assessment():
        face, target = m["face"], m["target"]
        require(s.text not in seen and s.image.width <= 8192, "test split or width")
        max_width = max(max_width, s.image.width)
        require(all(int(w[0]) >= 8 for w in s.words if w.isdigit()), "code range")
        require(paths.parse(s.text, "any") == target and paths.parse(s.text, "initial") ==
                (target if m["position"] == "initial" else None), "ground truth")
        require(all(b[2] <= c[0] for b, c in zip(s.boxes, s.boxes[1:])), "word overlap")
        if target:
            ids[face] += 1
            targets.add(target)
        elif any(w.isdigit() and len(w) != 3 for w in s.words):
            invalid[face] += 1
        keys.append([m, s.key()])
        per_face[face].append([s.text, target, m["position"], m["gap"], m["height"], m["offset"]])
    require(len(keys) == 3840 and set(ids) == set(TEST) and set(ids.values()) == {384} and
            set(invalid) == set(TEST) and len(set(map(digest, per_face.values()))) == 1,
            "test design")
    receipt.update(test=digest(keys), lines=len(keys), ids=dict(ids), distinct_ids=len(targets),
                   invalid_lengths=dict(invalid), max_width=max_width)
    require(not torch.cuda.is_initialized(), "device")
    return receipt


def receipt():
    return json.loads((HERE/"preflight.json").read_bytes())


def optimize(arm):
    folder = CHAIR/arm
    folder.mkdir(mode=0o700, exist_ok=False)  # an attempt consumes this slot even on failure
    start = time.monotonic()
    if arm == "mixed":
        require((CHAIR/"single"/"fit.json").is_file(), "serial fits")
    net, sep = historical()
    check_data = receipt()
    require(pins() == check_data["pins"] and state(net) == check_data["start"] and
            state(sep) == check_data["locator_state"], "state")
    info, batches, _, _ = prepare(arm)
    require(info == check_data[arm] and digest(schedule()) == check_data["schedule"], "inputs")
    opt = torch.optim.AdamW(net.parameters(), lr=.0001, weight_decay=.001)
    net.train()
    losses, trace = [], []
    for step, group in enumerate(schedule(), 1):
        require(time.monotonic()-start < 900, "wall limit")
        scale = step/80 if step <= 80 else .55+.45*math.cos(math.pi*(step-80)/(STEPS-80))
        opt.param_groups[0]["lr"] = .0008*scale
        opt.zero_grad(set_to_none=True)
        value = objective(net, batches[group], True)
        value.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5., error_if_nonfinite=True)
        opt.step()
        losses.append(value.item())
        if step % 128 == 0:
            trace.append(dict(step=step, elapsed=time.monotonic()-start, mean128=sum(losses)/128))
            print(arm, trace[-1], flush=True)
            losses.clear()
    net.eval()
    require(step == STEPS and not torch.cuda.is_initialized() and time.monotonic()-start < 900
            and all(torch.isfinite(p).all() for p in net.state_dict().values()), "final state")
    dest = folder/"final.npz"
    with dest.open("xb") as f:
        np.savez(f, **{name: p.numpy() for name, p in net.state_dict().items()})
    write(folder/"fit.json", dict(arm=arm, inputs=info["inputs"], log=trace, state=state(net),
                                  checkpoint=sha256(dest.read_bytes()).hexdigest()))


def load_final(net, arm, fits):
    rec = fits[arm]
    dest = CHAIR/arm/"final.npz"
    require(rec["arm"] == arm and rec["inputs"] == receipt()[arm]["inputs"] and
            rec["log"][-1]["step"] == STEPS and rec["log"][-1]["elapsed"] < 900 and
            sha256(dest.read_bytes()).hexdigest() == rec["checkpoint"], "checkpoint pin")
    with np.load(dest, allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()}, strict=True)
    require(state(net) == rec["state"], "state pin")
    return net.eval()


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode in ARMS:
        optimize(mode)
    elif mode in ("check", "preflight"):
        data = check(*historical())
        if mode == "check":
            require(data == receipt(), "preflight")
        print(json.dumps(data, indent=2, allow_nan=False))
    elif mode == "seal":
        model, _ = historical()
        fits = {a: json.loads((CHAIR/a/"fit.json").read_bytes()) for a in ARMS}
        for a in ARMS:
            load_final(model, a, fits)
        print(json.dumps(fits, indent=2, allow_nan=False))
    else:
        raise ValueError("unknown operation")
