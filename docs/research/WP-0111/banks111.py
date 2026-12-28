"""Serial ownership of eleven packed expert banks and their guarded CUDA graphs."""

from contextlib import ExitStack, contextmanager
from functools import partial
from time import monotonic_ns

import torch

import challenge105
import experiment107
import experiment110
from protocol105 import check


def _device():
    return torch.device("cuda", torch.cuda.current_device())


def _snapshot(device):
    torch.cuda.synchronize(device)
    free, total = torch.cuda.mem_get_info(device)
    return dict(allocated=torch.cuda.memory_allocated(device),
                reserved=torch.cuda.memory_reserved(device),
                peak_allocated=torch.cuda.max_memory_allocated(device),
                peak_reserved=torch.cuda.max_memory_reserved(device),
                free=free, total=total)


def _pack(mlp, device):
    # Reuse the checked source layout. Compare one expert at a time so there
    # is no second stack and no bank-sized temporary comparison tensor.
    original = experiment107.unpack(mlp)
    check(all(w.device == device for matrices in original.values() for w in matrices),
          "expert device")
    bank = experiment107.pack(original)
    for name in ("gate", "up", "down"):
        tensor = bank[name]
        check(tensor.is_contiguous() and tensor.dtype == torch.bfloat16
              and tensor.device == device and tensor.data_ptr() % 16 == 0
              and tensor.shape == (64, *original[name][0].shape), "packed layout")
        for index, w in enumerate(original[name]):
            check(torch.equal(tensor[index].view(torch.int16), w.view(torch.int16)),
                  f"packed bytes {name} expert {index}")
    return bank


def _seed(width, device):
    return (torch.zeros((width, 1280), device=device, dtype=torch.bfloat16),
            torch.arange(6 * width, device=device, dtype=torch.int64).view(width, 6),
            torch.full((width, 6), 1/6, device=device, dtype=torch.float32))


def _retire(replay):
    # Also invalidate any borrowed Replay handle, which otherwise contains raw
    # graph addresses after the bank is released. All streams are fenced first.
    try:
        replay.graph.reset()
    finally:
        del replay.graph, replay.args, replay.valid, replay.stages, replay.value


class _Resident:
    def __init__(self, model, widths):
        check(type(widths) is tuple and all(type(w) is int for w in widths)
              and widths in ((1,), (1, 2)), "resident widths")
        self._layers = tuple(layer.mlp for layer in model.model.layers[1:])
        check(len(self._layers) == len({id(m) for m in self._layers}) == 11
              and all(not m.training and m.ep_size == 1 and len(m.experts) == 64
                      and m.num_experts_per_tok == 6 and callable(m.moe_infer)
                      for m in self._layers), "routed layer contract")
        self._device = _device()
        self._caller = torch.cuda.current_stream(self._device)
        self._active = False
        self._binding = None
        self._native = {}
        self._counts = dict(prompt=[0]*11, decode=[0]*11)
        self.banks, self.graphs = {}, {}
        self.memory = dict(widths=list(widths), layers=11, before=_snapshot(self._device))

    def _build(self, widths):
        stream = torch.cuda.Stream(device=self._device)
        stream.wait_stream(self._caller)
        with torch.cuda.stream(stream):
            start = monotonic_ns()
            for i, mlp in enumerate(self._layers, 1):
                self.banks[i] = _pack(mlp, self._device)
            size = sum(t.numel() * t.element_size() for b in self.banks.values() for t in b.values())
            check(size == 11 * experiment107.BANK, "packed bytes")
            self.memory.update(bank_bytes=size, checked_tensors=sum(map(len, self.banks.values())),
                               checked_matrices=sum(len(t) for b in self.banks.values() for t in b.values()),
                               packed=_snapshot(self._device))
            self.memory["pack_ns"] = monotonic_ns() - start
            start = monotonic_ns()
            for i in self.banks:
                self.graphs[i] = {}
                for width in widths:
                    self.graphs[i][width] = challenge105.Replay(
                        experiment110.complete, self.banks[i], stream, _seed(width, self._device))
        self._caller.wait_stream(stream)
        self.memory.update(ready=_snapshot(self._device),
                           graph_count=sum(map(len, self.graphs.values())))
        self.memory["capture_ns"] = monotonic_ns() - start
        self._active = True

    def counts(self):
        return {key: list(values) for key, values in self._counts.items()}

    def _infer(self, token, layer, x, ids, weights):
        check(self._binding is token and not torch.is_grad_enabled()
              and torch.cuda.current_stream(self._device) == self._caller, "inactive or foreign replay")
        if x.shape == (827, 1280):
            result = self._native[layer](x, ids, weights)
            self._counts["prompt"][layer-1] += 1
            return result
        check(x.shape == (1, 1280) and x.dtype == torch.bfloat16
              and ids.shape == weights.shape == (1, 6)
              and ids.dtype == torch.int64 and weights.dtype == torch.float32, "decode metadata")
        # Replay checks exactly the seed metadata before copying, then checks
        # original ID range and uniqueness on device before returning a clone.
        result = self.graphs[layer][1].run((x, ids, weights))
        self._counts["decode"][layer-1] += 1
        return result

    def _install(self, token):
        for i, mlp in enumerate(self._layers, 1):
            self._native[i] = mlp.moe_infer
            attrs = vars(mlp)
            if "moe_infer" in attrs:
                token.callback(attrs.__setitem__, "moe_infer", attrs["moe_infer"])
            else:
                token.callback(attrs.pop, "moe_infer", None)
            replacement = partial(self._infer, token, i)
            attrs["moe_infer"] = replacement
            check(mlp.moe_infer is replacement, "instance binding")

    def _restore(self):
        token, self._binding = self._binding, None
        self._native.clear()
        if token is not None:
            token.close()

    @contextmanager
    def bind(self):
        """Bind for one window. Only successfully completed calls are counted."""
        check(self._active and self._binding is None, "closed or nested binding")
        token = self._binding = ExitStack()
        try:
            self._install(token)
            yield self
        finally:
            if self._binding is token:
                self._restore()

    def _release_graphs(self):
        with ExitStack() as retire:
            for group in self.graphs.values():
                for replay in group.values():
                    retire.callback(_retire, replay)
                group.clear()
            self.graphs.clear()

    def _release_banks(self):
        for bank in self.banks.values():
            bank.clear()
        self.banks.clear()
        self._layers = ()
        self._caller = None
        self.memory["after"] = _snapshot(self._device)

    def _close(self):
        self._active = False
        with ExitStack() as cleanup:
            cleanup.callback(self._release_banks)
            cleanup.callback(self._release_graphs)
            self._restore()
            self.memory["last"] = _snapshot(self._device)


@contextmanager
def resident_set(model, widths):
    """Borrow packed banks and graphs within this scope on the serial caller stream."""
    state = _Resident(model, widths)
    try:
        # Keep Replay.args writable even when an inference-mode caller later
        # switches to no_grad. Restore the caller's original mode before use.
        with torch.inference_mode(False), torch.no_grad():
            state._build(widths)
        yield state
    finally:
        state._close()
