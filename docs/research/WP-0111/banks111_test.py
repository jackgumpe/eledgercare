"""CPU tests with miniature weight banks and the original guarded Replay.run."""

from contextlib import contextmanager
import gc
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import weakref

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("test with CUDA_VISIBLE_DEVICES empty")

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / f"WP-{p:04d}") for p in (111, 110, 109, 108, 107, 105)]
import banks111 as b

CPU = torch.device("cpu")
NAMES = ("gate", "up", "down")


class MLP(torch.nn.Module):
    def __init__(self, tag):
        super().__init__()
        self.experts = tuple(range(64))
        self.ep_size = 1
        self.num_experts_per_tok = 6
        self.eval()
        self.source = {}
        for j, name in enumerate(NAMES):
            t = torch.full((64, 2, 3), tag+20*j, dtype=torch.bfloat16)
            t[-1, 0, 0] = -0.
            t[-1, 1, 2] = float("nan")
            self.source[name] = t.unbind()

    def moe_infer(self, x, ids, weights):
        return x


def model():
    return SimpleNamespace(model=SimpleNamespace(layers=[None] + [
        SimpleNamespace(mlp=MLP(i)) for i in range(1, 12)]))


class Stream:
    def __init__(self):
        self.waited = []

    def wait_stream(self, other):
        self.waited.append(other)


class Graph:
    def __init__(self, replay, bank, events):
        self.args, self.valid, self.value = replay.args, replay.valid, replay.value
        self.source = weakref.ref(bank["gate"])
        self.events = events

    def replay(self):
        x, ids, weights = self.args
        ordered = ids.sort(dim=1).values
        ok = ((ids >= 0) & (ids < 64)).all() & (ordered[:, 1:] != ordered[:, :-1]).all()
        self.valid.copy_(ok)
        self.value.copy_(x + self.source()[0, 0, 0])

    def reset(self):
        if self.source() is None:
            raise RuntimeError("bank freed before graph")
        self.events.append("reset")


class Replay(b.challenge105.Replay):
    # The real .run copies, fences via .item(), checks guards, and returns a clone.
    def __init__(self, bank, seed, events):
        self.args = tuple(t.clone() for t in seed)
        self.valid = torch.empty((), dtype=torch.bool)
        self.value = torch.empty_like(seed[0])
        self.stages = ()
        self.graph = Graph(self, bank, events)


class BankTests(unittest.TestCase):
    def setUp(self):
        self.assertFalse(torch.cuda.is_initialized())
        self.caller, self.side = Stream(), Stream()
        self.current = self.caller
        self.events, self.refs = [], []
        self.fail_capture = None
        self.enterContext(torch.no_grad())
        for module, key, value in (
            (b, "_device", lambda: CPU), (b, "_snapshot", self.snapshot),
            (b.experiment107, "unpack", lambda layer: layer.source),
            (b.experiment107, "BANK", 64*2*3*3*2),
            (torch.cuda, "current_stream", lambda device: self.current),
            (torch.cuda, "Stream", lambda device: self.side),
            (torch.cuda, "stream", self.stream),
            (b.challenge105, "Replay", self.capture),
        ):
            self.enterContext(patch.object(module, key, value))

    def tearDown(self):
        self.assertFalse(torch.cuda.is_initialized())

    @contextmanager
    def stream(self, stream):
        self.current = stream
        try:
            yield
        finally:
            self.current = self.caller

    def snapshot(self, device):
        self.events.append("snapshot")
        return {"point": len(self.events)}

    def capture(self, project, bank, stream, seed):
        self.assertIs(project, b.experiment110.complete)
        self.assertIs(stream, self.side)
        self.assertIs(self.current, stream)
        self.assertFalse(torch.is_grad_enabled() or torch.is_inference_mode_enabled())
        self.assertEqual(seed[1].flatten().tolist(), list(range(6*len(seed[0]))))
        if len(self.refs) == self.fail_capture:
            raise RuntimeError("capture failure")
        replay = Replay(bank, seed, self.events)
        self.refs.append([weakref.ref(t) for t in (*bank.values(), *replay.args,
                                                  replay.graph, replay.valid, replay.value)])
        return replay

    def released(self):
        gc.collect()
        self.assertTrue(all(ref() is None for group in self.refs for ref in group))
        self.assertEqual(self.events.count("reset"), len(self.refs))
        self.assertEqual(self.events[-1], "snapshot")

    def test_all_graphs_and_mode_transition(self):
        m = model()
        with torch.inference_mode(), b.resident_set(m, (1, 2)) as state:
            self.assertTrue(torch.is_inference_mode_enabled())
            self.assertEqual(self.side.waited, [self.caller])
            self.assertEqual(self.caller.waited, [self.side])
            self.assertEqual(list(state.banks), list(range(1, 12)))
            self.assertEqual(state.memory["graph_count"], 22)
            self.assertEqual(state.memory["checked_tensors"], 33)
            self.assertEqual(state.memory["checked_matrices"], 2112)
            self.assertEqual(state.memory["bank_bytes"], 11 * b.experiment107.BANK)
            with torch.inference_mode(False), torch.no_grad():
                for i in range(1, 12):
                    for width in (1, 2):
                        borrowed = state.graphs[i][width]
                        first = borrowed.run(b._seed(width, CPU))
                        args = b._seed(width, CPU)
                        args[0].fill_(1)
                        self.assertTrue((borrowed.run(args) == i+1).all())
                        self.assertTrue((first == i).all())
        self.assertFalse(hasattr(borrowed, "graph"))
        self.assertEqual((state.banks, state.graphs), ({}, {}))
        self.assertGreater(state.memory["after"]["point"], state.memory["last"]["point"])
        self.assertEqual(json.loads(json.dumps(state.memory)), state.memory)
        self.released()

    def test_per_window_restore_and_counts(self):
        m = model()
        layers = [z.mlp for z in m.model.layers[1:]]
        native = MLP.moe_infer
        override = lambda x, ids, weights: x
        layers[3].moe_infer = override
        untouched = MLP(12)
        args = b._seed(1, CPU)
        prompt = tuple(t.repeat(827, 1) for t in args)
        with b.resident_set(m, (1,)) as state:
            for window in (1, 2):
                with state.bind():
                    self.assertIs(MLP.moe_infer, native)
                    self.assertIs(untouched.moe_infer.__func__, native)
                    with self.assertRaisesRegex(RuntimeError, "nested"):
                        with state.bind():
                            self.fail("nested bind")
                    for i, layer in enumerate(layers, 1):
                        self.assertIs(layer.moe_infer(*prompt), prompt[0])
                        for _ in range(3):
                            self.assertTrue((layer.moe_infer(*args) == i).all())
                    stale = layers[0].moe_infer
                self.assertIs(layers[3].moe_infer, override)
                self.assertTrue(all("moe_infer" not in vars(z) for z in layers if z is not layers[3]))
                with self.assertRaisesRegex(RuntimeError, "inactive"):
                    stale(*args)
                state.counts()["decode"][0] = -1
                self.assertEqual(state.counts(), {"prompt": [window]*11, "decode": [3*window]*11})
        with self.assertRaisesRegex(RuntimeError, "closed"):
            with state.bind():
                self.fail("closed set")
        refs = [weakref.ref(z) for z in layers]
        del layers, m, layer
        self.released()
        self.assertTrue(all(ref() is None for ref in refs))

    def test_failure_and_recovery(self):
        m = model()
        layer = m.model.layers[1].mlp
        args = b._seed(1, CPU)
        with self.assertRaisesRegex(RuntimeError, "window failure"):
            with b.resident_set(m, (1,)) as state:
                for bad in (-1, 64, 1):
                    args[1][0, 0] = bad
                    with self.assertRaisesRegex(RuntimeError, "route acceptance"), state.bind():
                        layer.moe_infer(*args)
                    self.assertNotIn("moe_infer", vars(layer))
                args[1][0, 0] = 0
                with state.bind():
                    with self.assertRaisesRegex(RuntimeError, "metadata"):
                        layer.moe_infer(*b._seed(2, CPU))
                    with self.assertRaisesRegex(RuntimeError, "metadata"):
                        layer.moe_infer(args[0], args[1].int(), args[2])
                    with self.stream(self.side), self.assertRaisesRegex(RuntimeError, "foreign"):
                        layer.moe_infer(*args)
                    with torch.inference_mode():
                        self.assertTrue((layer.moe_infer(*args) == 1).all())
                    raise RuntimeError("window failure")
        self.assertTrue(all("moe_infer" not in vars(z.mlp) for z in m.model.layers[1:]))
        self.assertEqual(state.counts()["decode"], [1] + [0]*10)
        self.released()

    def test_unfinished_binding(self):
        m = model()
        with b.resident_set(m, (1,)) as state:
            leaked = state.bind()
            leaked.__enter__()
            self.assertIn("moe_infer", vars(m.model.layers[1].mlp))
        self.assertTrue(all("moe_infer" not in vars(z.mlp) for z in m.model.layers[1:]))
        leaked.__exit__(None, None, None)
        self.released()

    def test_partial_capture(self):
        self.fail_capture = 7
        with self.assertRaisesRegex(RuntimeError, "capture failure"):
            with b.resident_set(model(), (1, 2)):
                self.fail("partial set")
        self.assertEqual(len(self.refs), 7)
        self.released()

    def test_signed_zero_corruption_and_contract(self):
        pack = b.experiment107.pack

        def corrupt(original):
            bank = pack(original)
            bank["down"][-1, 0, 0] = 0.
            return bank

        with patch.object(b.experiment107, "pack", corrupt):
            with self.assertRaisesRegex(RuntimeError, "packed bytes down expert 63"):
                with b.resident_set(model(), (1,)):
                    self.fail("accepted byte change")
        m = model()
        for widths in ((2,), (True,), (1, 1), (1, 2, 3), [1]):
            with self.assertRaisesRegex(RuntimeError, "widths"):
                with b.resident_set(m, widths):
                    self.fail("widths")
        m.model.layers[2] = m.model.layers[1]
        with self.assertRaisesRegex(RuntimeError, "layer contract"):
            with b.resident_set(m, (1,)):
                self.fail("shared layer")


if __name__ == "__main__":
    unittest.main(verbosity=2)
