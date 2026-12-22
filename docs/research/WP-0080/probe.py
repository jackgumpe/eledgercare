"""Excluded diagnostics. Observe dispatch reads and compare actual expert calls."""
from contextlib import contextmanager
from hashlib import sha256
import inspect
import sys

from audit import require
import bench
from comparison import exact
from dispatch import selected, six

TOOL = 2


def layout(t):
    return tuple(t.stride()), t.storage_offset(), t.is_contiguous()


class Comparison:
    def __init__(self):
        self.reference = []
        self.sealed = None
        self.passed = False

    @contextmanager
    def observe(self, modules, arm, steps=222):
        self.arm = arm
        self.cursor = 0
        self.owner = None
        self.hashes = [sha256() for _ in modules]
        self.calls = []
        require(not self.passed and ((arm == "A" and not self.reference and not self.sealed)
                or (arm == "B" and len(self.reference) == steps*11 and self.sealed)),
                "dispatch gate sequence")
        m = modules[0]
        self.mlp = inspect.unwrap(m.shared_experts.forward).__code__
        self.mixture = inspect.unwrap(m.forward).__code__
        self.infer = inspect.unwrap(m.moe_infer).__code__ if arm == "A" else six.__code__
        mon = sys.monitoring
        mon.use_tool_id(TOOL, "eld-diagnostic-experts")
        targets = (self.mlp, self.mixture, self.infer)
        try:
            mon.register_callback(TOOL, mon.events.PY_RETURN, self.returned)
            for code in targets:
                mon.set_local_events(TOOL, code, mon.events.PY_RETURN)
            yield
            require(self.cursor == steps*11 and self.owner is None, "incomplete expert trace")
        finally:
            for code in targets:
                mon.set_local_events(TOOL, code, 0)
            mon.register_callback(TOOL, mon.events.PY_RETURN, None)
            mon.free_tool_id(TOOL)
        digests = [h.hexdigest() for h in self.hashes]
        if arm == "A":
            self.sealed = digests
        else:
            require(digests == self.sealed, "expert seals")
            self.reference.clear()
            self.passed = True
        self.receipt = dict(compared=self.passed, visits=self.cursor, experts=6*self.cursor,
                            shared=self.cursor, host_reads=self.cursor,
                            bytes_per_read=512 if arm=="A" else 48, scalar_reads=0,
                            digests=digests)

    @contextmanager
    def capture(self, module, step, layer):
        # Monitor Python tensor reads only inside dispatch. Diagnostic comparisons
        # take their own snapshots after leaving this scope.
        from torch.overrides import TorchFunctionMode
        require(self.cursor == step*11+layer and self.owner is None and not self.calls,
                "expert chronology")
        self.owner = module
        self.saved = None
        reads = []

        class Reads(TorchFunctionMode):
            def __torch_function__(self, func, types, args=(), kwargs=None):
                require(func.__name__ not in ("item", "tolist", "__int__", "__index__",
                                              "__float__", "__bool__"), "scalar read")
                result = func(*args, **(kwargs or {}))
                if func.__name__ == "cpu":
                    reads.append((args[0], result))
                return result

        with Reads():
            yield
        require(len(reads) == 1 and self.saved is not None, "dispatch host read count")
        source, host = reads[0]
        require(host.device.type == "cpu" and source.device == self.saved[0].device
                and source.dtype == host.dtype == bench.torch.int64
                and source.shape == host.shape == ((64,) if self.arm=="A" else (1,6)),
                "host payload")
        if self.arm == "A":
            require(host.tolist() == self.counts, "count read")
        else:
            require(source is self.saved[1], "ID read")

    def returned(self, code, offset, value):
        if self.owner is None:
            return
        loc = sys._getframe(1).f_locals
        if code is self.mlp:
            self.calls.append((loc["self"], loc["x"], value))
        elif code is self.infer:
            require(loc["self"] is self.owner and len(self.calls)==6 and self.saved is None,
                    "expert return")
            if self.arm=="A":
                self.counts = loc["tokens_per_expert"].tolist()
            self.saved = (loc["x"], loc["topk_ids"], loc["topk_weight"], loc["idxs"],
                          loc["sorted_tokens"], loc["outs"], loc["new_x"], value)
        else:
            require(code is self.mixture and loc["self"] is self.owner
                    and len(self.calls) == 7 and self.saved is not None, "shared return")
            self.compare(value)
            self.owner = self.saved = None
            self.calls.clear()

    def compare(self, final):
        step, layer = divmod(self.cursor, 11)
        x, ids, weights, perm, packed, outs, restored, reduced = self.saved
        gate = ids[0].tolist()
        order = selected(gate)
        ranks = perm.tolist()
        require(ranks == sorted(range(6), key=gate.__getitem__)
                and [gate[j] for j in ranks] == order, "device and host schedule")
        if self.arm == "A":
            require(self.counts == [int(i in gate) for i in range(64)], "native counts")
        require(packed.shape == outs.shape == restored.shape == (6,1280)
                and layout(packed) == ((1280,1),0,True)
                and packed.data_ptr() != x.data_ptr() and restored.dtype != weights.dtype,
                "packed layout or reduction alias")
        fields = [x, ids, weights, perm, packed]
        for r, (expert, row, output) in enumerate(self.calls[:6]):
            require(expert is self.owner.experts[order[r]] and row.shape == (1,1280)
                    and row.data_ptr() == packed[r:r+1].data_ptr()
                    and layout(row) == layout(packed[r:r+1]), "expert order or slice")
            fields.extend([row, output])
        shared, identity, part = self.calls[6]
        require(shared is self.owner.shared_experts and identity.data_ptr()==x.data_ptr(),
                "shared identity")
        fields.extend([outs, restored, reduced, identity, part, final])
        observed = [(layout(t), *exact(t)) for t in fields]
        if self.arm == "A":
            self.reference.append(observed)
        else:
            for k, (a,b) in enumerate(zip(self.reference[self.cursor], observed, strict=True)):
                require(a == b, f"MoE step {step} layer {layer+1} field {k}")
        for shape, kind, data in observed:
            self.hashes[layer].update(repr((shape,kind,len(data))).encode()+b"\0"+data)
        self.cursor += 1
