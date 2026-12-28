"""Observe native routed MLPs. The ledger verifier has no Torch dependency."""

from contextlib import contextmanager, ExitStack
from functools import partial
from hashlib import sha256
import json
import re


LAYERS = 11
BLOCK = 128
PINS = {"x", "y", "weights"}
LEGACY = PINS | {"ids", "prompts"}


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _pins(row):
    _require(type(row) is dict and row.keys() == PINS and all(
        type(v) is str and re.fullmatch("[0-9a-f]{64}", v) for v in row.values()), "tensor hashes")


def _routes(groups, n):
    _require(type(groups) is list and len(groups) == LAYERS, "route layers")
    for group in groups:
        _require(type(group) is list and len(group) == n, "route rows")
        for row in group:
            _require(type(row) is list and len(row) == 6
                     and all(type(i) is int and 0 <= i < 64 for i in row)
                     and len(set(row)) == 6, "route IDs")


def _digest(layers):
    return sha256(json.dumps(layers, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify(ledger, prior, n):
    """Check both histories, their shared fields and the ordered new layer list.

    Only layer 1 has historical tensor pins. The digest for all eleven layers
    checks internal consistency, not the provenance of newly captured values.
    """
    _require(type(n) is int and n > 0, "physical row count")
    _require(type(prior) is dict and prior.keys() == LEGACY, "prior schema")
    _require(type(ledger) is dict and ledger.keys() == LEGACY | {"layers", "layers_sha256"},
             "observer schema")
    for data in (prior, ledger):
        _routes(data["ids"], n)
        prompts = data["prompts"]
        _require(type(prompts) is list and len(prompts) == 12
                 and all(type(v) is int and v == 1 for v in prompts), "prompt coverage")
        _pins({k: data[k] for k in PINS})
    _require(all(ledger[k] == prior[k] for k in LEGACY), "prior history changed")
    layers = ledger["layers"]
    _require(type(layers) is list and len(layers) == LAYERS, "missing layer hashes")
    for row in layers:
        _pins(row)
    _require(layers[0] == {k: prior[k] for k in PINS}, "layer 1 changed")
    digest = _digest(layers)
    _require(ledger["layers_sha256"] == digest, "layer digest")
    return dict(passed=True, layers=LAYERS, rows=n, layers_sha256=digest)


def _stamp(t):
    import torch
    # Read once at finish. Byte order is identical to challenge105.stamp.
    cpu = t.cpu()
    _require(bool(torch.isfinite(cpu).all()), "nonfinite capture")
    return sha256(cpu.view(torch.uint8).numpy()).hexdigest()


class Observer:
    """One enabled capture. Preserve independent snapshots on the calling stream."""

    def __init__(self, model):
        self.layers = [layer.mlp for layer in model.model.layers[1:]]
        _require(len(self.layers) == LAYERS and all(
            len(m.experts) == 64 and m.ep_size == 1 and m.num_experts_per_tok == 6
            and not m.training for m in self.layers), "layer contract")
        _require(len({id(m) for m in self.layers}) == LAYERS
                 and len({id(m.gate) for m in self.layers}) == LAYERS, "shared module")
        self.blocks = [[] for _ in self.layers]
        self.counts = [0] * LAYERS
        self.prompts = [0] * LAYERS
        self.boundaries = [0] * LAYERS
        self.state = "ready"
        self.active = None
        self.device = None

    def _begin(self, i, module, args):
        import torch
        _require(self.active is None and len(args) == 1, "nested or malformed MLP")
        x, = args
        if self.device is None:
            self.device = x.device
        prompt = x.shape == (1, 827, 1280)
        _require((prompt or x.shape == (1, 1, 1280)) and x.device == self.device
                 and x.dtype == torch.bfloat16, "MLP input")
        _require(self.boundaries[i] == int(not prompt), "prompt order")
        self.active = i, x
        self.gated = False
        if not prompt:
            j = self.counts[i] % BLOCK
            if j == 0:
                # Avoid holding four independent CUDA allocations per row.
                self.blocks[i].append((
                    x.new_empty((BLOCK, 1280)),
                    x.new_empty((BLOCK, 6), dtype=torch.int64),
                    x.new_empty((BLOCK, 6), dtype=torch.float32),
                    x.new_empty((BLOCK, 1280))))
            self.blocks[i][-1][0][j].copy_(x[0, 0].detach())

    def _gate(self, i, module, args, result):
        import torch
        _require(self.active is not None and self.active[0] == i and not self.gated
                 and len(args) == 1 and args[0] is self.active[1], "unpaired gate")
        ids, weights, aux = result
        length = args[0].shape[1]
        _require(ids.shape == weights.shape == (length, 6)
                 and ids.device == weights.device == self.device
                 and ids.dtype == torch.int64 and weights.dtype == torch.float32
                 and aux is None, "gate metadata")
        if length == 827:
            self.prompts[i] += 1
        else:
            j = self.counts[i] % BLOCK
            self.blocks[i][-1][1][j].copy_(ids[0].detach())
            self.blocks[i][-1][2][j].copy_(weights[0].detach())
        self.gated = True

    def _end(self, i, module, args, y):
        import torch
        _require(self.active is not None and self.active[0] == i and self.gated
                 and len(args) == 1 and args[0] is self.active[1], "missing gate or MLP")
        _require(y.shape == args[0].shape and y.dtype == torch.bfloat16
                 and y.device == self.device, "MLP output")
        if y.shape[1] == 827:
            self.boundaries[i] += 1
        else:
            j = self.counts[i] % BLOCK
            self.blocks[i][-1][3][j].copy_(y[0, 0].detach())
            self.counts[i] += 1
        self.active = None

    @contextmanager
    def listen(self, enabled):
        _require(self.state == "ready", "observer already used")
        if not enabled:
            yield
            return
        self.state = "listening"
        try:
            with ExitStack() as hooks:
                for i, m in enumerate(self.layers):
                    hooks.enter_context(m.register_forward_pre_hook(partial(self._begin, i)))
                    hooks.enter_context(m.gate.register_forward_hook(partial(self._gate, i)))
                    hooks.enter_context(m.register_forward_hook(partial(self._end, i)))
                yield
                _require(self.active is None, "unfinished MLP")
            self.state = "captured"
        except BaseException:
            self.active = None
            self.blocks.clear()
            self.state = "failed"
            raise

    def finish(self, record):
        from protocol105 import index_rounds
        import torch
        _require(self.state == "captured", "capture unavailable")
        self.state = "finished"
        try:
            calls = record["graph_calls"]
            _require(len(calls) == 12 and all(type(c) is int and c > 0 and c == calls[0]
                                              for c in calls), "graph counts")
            n = calls[0]
            _require(self.prompts == self.boundaries == [1]*LAYERS
                     and self.counts == [n]*LAYERS, "capture coverage")
            indices = list(index_rounds(record))
            windows, routes, layers = {}, [], []
            for layer, chunks in enumerate(self.blocks, 1):
                # Drop each layer's chunks before materializing the next one.
                x, ids, weights, y = (torch.cat(parts[:-1] + (parts[-1][:(n-1)%BLOCK+1],))
                                      for parts in zip(*chunks, strict=True))
                chunks.clear()
                routes.append(ids.tolist())
                layers.append(dict(x=_stamp(x), y=_stamp(y), weights=_stamp(weights)))
                windows[layer] = (indices.copy(), x, ids, weights, y)
            _routes(routes, n)
            # Legacy prompts counted every gate and only layer 1's MLP boundary.
            ledger = dict(ids=routes, prompts=self.prompts + self.boundaries[:1], **layers[0],
                          layers=layers, layers_sha256=_digest(layers))
            return windows, ledger
        finally:
            self.blocks.clear()
