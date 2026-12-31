"""One precommitted schedule per arm. Private weights, public CPU receipts."""
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synthetic133 import BATCH, GROUPS, assessment, training, digest, reader, require
import boundary133 as boundary
import paths133 as paths
import read131
from fit131 import setup, write

CHAIR = Path("/home/eledgercare/eLedgerCare-Speed/WP-0133/chair")
ARMS = ("fixed", "varied", "plain", "contact")
EPOCHS, SEED = 5, 133
STEPS = GROUPS * EPOCHS
INITIAL = "faefe05fe8000f0c01a08467fa9e1ed9e23eb513d247399309dc401a3c2933f4"


def original(net):
    receipt = json.loads((HERE.parent/"WP-0131"/"fit.json").read_bytes())
    require(receipt["checkpoint"] == INITIAL, "WP-0131 pin")
    read131.load(net, receipt)
    return net


def state(net):
    return digest([(name, list(p.shape), sha256(p.cpu().numpy().tobytes()).hexdigest())
                   for name, p in net.state_dict().items()])


def locator(arm):
    torch.random.default_generator.manual_seed(SEED)
    return boundary.Boundary(contact=arm == "contact").cpu().eval()


def reader_batch(samples):
    x = torch.stack([reader.prepare(s.read_input()) for s in samples])
    labels = [s.text for s in samples]
    t = x.size(3)//4
    slack = min(t-reader.minimum(label) for label in labels)
    require(slack >= 0, "CTC capacity")
    return (x, labels, [t]*len(labels)), slack


def locator_batch(samples):
    features, gather, labels = [], [], []
    width = samples[0].image.width
    for i, s in enumerate(samples):
        z, cols = boundary.features(s.image)
        target = boundary.targets(cols, list(s.boxes))
        require(len(target) == len(cols)-1 and sum(target) == len(s.words)-1,
                "occupied transitions")
        features.append(z)
        gather.extend(i*width+c for c in cols[1:])
        labels.extend(target)
    return (torch.stack(features), torch.tensor(gather, dtype=torch.long),
            torch.tensor(labels, dtype=torch.float32))


def objective(net, batch, is_reader):
    x, a, b = batch
    out = net(x)
    if is_reader:
        return reader.loss(out, a, b)
    return F.binary_cross_entropy_with_logits(out.reshape(-1)[a], b)


def gradient(net, batch, is_reader):
    before = state(net)
    net.eval().zero_grad(set_to_none=True)
    loss = objective(net, batch, is_reader)
    loss.backward()
    grads = [p.grad for p in net.parameters() if p.grad is not None]
    require(grads and all(torch.isfinite(g).all() for g in grads) and
            any(g.abs().max() > 0 for g in grads) and torch.isfinite(loss)
            and before == state(net), "gradient test")
    return dict(initial=before, params=sum(p.numel() for p in net.parameters()),
                loss=float(loss.detach()), gradient_tensors=len(grads))


def schedule():
    rng = random.Random(SEED)
    return [i for _ in range(EPOCHS) for i in rng.sample(range(GROUPS), GROUPS)]


def preflight(net):
    stats = dict(checkpoint=INITIAL, schedule=digest(schedule()), steps=STEPS, batch=BATCH)
    gradients = {}
    names, keys = None, None
    for mode in ("fixed", "varied"):
        texts, info, slacks = [], [], []
        transitions = cuts = abutting = 0
        for i, samples in enumerate(training(mode == "varied")):
            require(len(samples) == BATCH, "batch")
            texts.extend(s.text for s in samples)
            info.append([s.key() for s in samples])
            batch, slack = reader_batch(samples)
            slacks.append(slack)
            if i == 1:
                gradients[mode] = gradient(net, batch, True)
            if mode == "varied":
                b = locator_batch(samples)
                transitions += b[2].numel()
                cuts += int(b[2].sum().item())
                for s in samples:
                    abutting += sum(x[2] == y[0] for x, y in zip(s.boxes, s.boxes[1:]))
                if i == 1:
                    pair = [locator(arm) for arm in ARMS[2:]]
                    for (k, p), (j, q) in zip(pair[0].named_parameters(), pair[1].named_parameters(),
                                             strict=True):
                        require(k == j and torch.equal(p, q), "ablation start")
                    for arm, module in zip(ARMS[2:], pair):
                        gradients[arm] = gradient(module, b, False)
        require(len(info) == GROUPS and len(texts) == BATCH*GROUPS, "training population")
        stats[mode] = dict(inputs=digest(info), minimum_slack=min(slacks),
                           texts=digest(texts), unique_lines=len(set(texts)))
        if names is not None:
            require(names == texts and all((a == b) == (i % 2 == 0)
                    for i, (a, b) in enumerate(zip(keys, info))), "unmatched geometry")
            require(0 < abutting < cuts < transitions, "boundary distribution")
            stats.update(unchanged=BATCH*GROUPS//2, labels=transitions, boundaries=cuts,
                         adjacent_boundaries=abutting)
        names, keys = texts, info
    test, targets, ids, negatives = [], set(), 0, 0
    train_text = set(names)
    for m, s in assessment():
        require(s.text not in train_text and all(int(w) >= 800 for w in s.words if w.isdigit()),
                "split")
        require(paths.parse(s.text, "any") == m["target"] and
                paths.parse(s.text, "initial") == (m["target"] if m["position"] == "initial"
                                                    else None), "synthetic ownership")
        if m["target"]:
            ids += 1
            targets.add(m["target"])
        else:
            negatives += 1
        test.append([m, s.key()])
    require(ids == negatives == 1152 and not torch.cuda.is_initialized(), "test matrix")
    stats.update(gradients=gradients, test=digest(test), lines=len(test), ids=ids,
                 pages=len(test)//4, distinct_ids=len(targets))
    return stats


def optimize(model, arm, check):
    began = time.monotonic()
    is_reader = arm in ARMS[:2]
    net = model if is_reader else locator(arm)
    require(state(net) == check["gradients"][arm]["initial"] and
            digest(schedule()) == check["schedule"], "unverified start")
    data, keys = [], []
    for samples in training(arm != "fixed"):
        keys.append([s.key() for s in samples])
        data.append(reader_batch(samples)[0] if is_reader else locator_batch(samples))
    key = check["fixed" if arm == "fixed" else "varied"]["inputs"]
    require(digest(keys) == key, "unverified training schedule")
    folder = CHAIR/arm
    folder.mkdir(mode=0o700)
    optimizer = torch.optim.AdamW(net.parameters(), lr=.0001, weight_decay=.001)
    net.train()
    trace, log = [], []
    peak = .0008 if is_reader else .003
    for step, index in enumerate(schedule(), 1):
        require(time.monotonic()-began < 900, "time limit")
        scale = step/80 if step <= 80 else .55 + .45*math.cos(math.pi*(step-80)/(STEPS-80))
        optimizer.param_groups[0]["lr"] = peak*scale
        optimizer.zero_grad(set_to_none=True)
        loss = objective(net, data[index], is_reader)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5., error_if_nonfinite=True)
        optimizer.step()
        trace.append(loss.item())
        if step % 128 == 0:
            row = dict(step=step, mean128=sum(trace)/128, seconds=time.monotonic()-began)
            log.append(row)
            print(arm, row, flush=True)
            trace.clear()
    net.eval()
    require(not torch.cuda.is_initialized() and time.monotonic()-began < 900 and
            all(torch.isfinite(p).all() for p in net.state_dict().values()), "final state")
    path = folder/"final.npz"
    with path.open("xb") as f:
        np.savez(f, **{name: p.numpy() for name, p in net.state_dict().items()})
    write(folder/"fit.json", dict(arm=arm, seed=SEED, train=key, log=log, state=state(net),
                                  checkpoint=sha256(path.read_bytes()).hexdigest()))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    model = original(setup())
    if mode in ("preflight", "check"):
        result = preflight(model)
        if mode == "check":
            require(result == json.loads((HERE/"preflight.json").read_bytes()), "receipt")
        print(json.dumps(result, indent=2, allow_nan=False))
    elif mode in ARMS:
        optimize(model, mode, json.loads((HERE/"preflight.json").read_bytes()))
    else:
        raise ValueError("expected preflight, check, or one of " + str(ARMS))
