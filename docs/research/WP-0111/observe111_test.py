"""Synthetic hook and ledger tests. No model, checkpoint or CUDA context."""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
    raise RuntimeError("hide all devices for these checks")

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "WP-0105")]
import observe111 as observe

if "torch" in sys.modules:
    raise RuntimeError("observer import requires Torch")

import torch
import challenge105 as legacy


class Gate(torch.nn.Module):
    def __init__(self, number):
        super().__init__()
        self.number = number
        self.step = 0

    def forward(self, x):
        n = x.shape[1]
        self.step += int(n == 1)
        ids = (torch.arange(6).expand(n, 6) + self.number + self.step) % 64
        return ids, ids.float() / 64, None


class MLP(torch.nn.Module):
    def __init__(self, number):
        super().__init__()
        self.gate = Gate(number)
        self.number = number
        self.experts = [None] * 64
        self.ep_size, self.num_experts_per_tok = 1, 6
        self.fault = None
        self.eval()

    def forward(self, x):
        if self.fault == "skip":
            return x
        ids, w, _ = self.gate(x)
        if self.fault == "duplicate":
            self.gate(x)
        if self.fault == "exception":
            raise RuntimeError("fixture")
        y = x + self.number
        if self.fault == "shape":
            return y.float()
        if self.fault == "nan":
            y.fill_(float("nan"))
        if self.fault == "mutate":
            # Source mutations after the respective hooks cannot change history.
            x.zero_()
            ids.zero_()
            w.zero_()
        return y


def fixture():
    layers = [SimpleNamespace(mlp=MLP(i)) for i in range(12)]
    return SimpleNamespace(model=SimpleNamespace(layers=layers))


def request(n):
    return dict(graph_calls=[n]*12, rounds=[[i, 0, None, None] for i in range(1, n+1)],
                verdicts=["single"]*n)


def call(layers, prompt=False):
    for m in layers:
        x = torch.full((1, 827 if prompt else 1, 1280), m.number, dtype=torch.bfloat16)
        y = m(x)
        if m.fault == "mutate":
            y.zero_()


def observe_pair():
    model = fixture()
    prior = legacy.Observer(model)
    observer = observe.Observer(model)
    record = dict(graph_calls=[5]*12, rounds=[[1, 0, None, None], [2, 1, 0, 42], [4, 1, 0, 7]],
                  verdicts=["single", "hit", "miss"])
    with torch.inference_mode(), prior.listen(True), observer.listen(True):
        call(observer.layers, prompt=True)
        for width in (1, 2, 2):
            for layer in observer.layers:
                for _ in range(width):
                    call([layer])
    old, original = prior.finish(record)
    windows, ledger = observer.finish(record)
    return windows, ledger, old, original


class CaptureTests(unittest.TestCase):
    def assert_clear(self, observer):
        for m in observer.layers:
            self.assertFalse(m._forward_hooks or m._forward_pre_hooks or m.gate._forward_hooks)
        self.assertIsNone(observer.active)

    def test_compatibility(self):
        windows, ledger, old, prior = observe_pair()
        self.assertEqual({k: ledger[k] for k in prior}, prior)
        self.assertEqual(set(windows), set(range(1, 12)))
        checked = observe.verify(json.loads(json.dumps(ledger)), prior, 5)
        self.assertTrue(checked["passed"])
        for i, (indices, x, ids, w, y) in windows.items():
            self.assertEqual(indices, old[0])
            self.assertTrue(all(t.is_contiguous() for t in (x, ids, w, y)))
            self.assertTrue(bool((x == i).all() and (y == 2*i).all()))
            expected = torch.arange(6)[None] + i + torch.arange(1, 6)[:, None]
            self.assertTrue(torch.equal(ids, expected))
            self.assertTrue(torch.equal(w, expected.float()/64))
            self.assertEqual(ledger["layers"][i-1], dict(x=legacy.stamp(x), y=legacy.stamp(y),
                                                       weights=legacy.stamp(w)))
            packet = {"w09": windows[i], "w02": windows[i]}
            _, _, timing = legacy.suite(packet)
            self.assertEqual(len(timing), 9)
        for x, y in zip(windows[1][1:], old[1:], strict=True):
            self.assertTrue(torch.equal(x, y))

    def test_snapshot_and_block_edges(self):
        for n in (observe.BLOCK, observe.BLOCK+1):
            obs = observe.Observer(fixture())
            with obs.listen(True):
                call(obs.layers, True)
                for m in obs.layers:
                    m.fault = "mutate"
                for _ in range(n):
                    call(obs.layers)
            windows, _ = obs.finish(request(n))
            self.assertFalse(obs.blocks)
            self.assert_clear(obs)
            for i, (_, x, ids, w, y) in windows.items():
                self.assertEqual(x.shape, (n, 1280))
                self.assertTrue(bool((x == i).all() and (y == 2*i).all()))
                self.assertEqual(ids[-1, 0].item(), (i+n) % 64)
                self.assertTrue(torch.equal(w, ids.float()/64))
            with self.assertRaises(ValueError):
                obs.finish(request(n))

    def test_hook_cleanup_and_disabled(self):
        obs = observe.Observer(fixture())
        with obs.listen(False):
            self.assert_clear(obs)
            call(obs.layers)
        self.assertFalse(any(obs.counts))
        for fault in ("skip", "duplicate", "shape", "exception"):
            with self.subTest(fault=fault):
                obs = observe.Observer(fixture())
                with self.assertRaises((ValueError, RuntimeError)), obs.listen(True):
                    call(obs.layers, True)
                    obs.layers[-1].fault = fault
                    call(obs.layers)
                self.assertFalse(obs.blocks)
                self.assert_clear(obs)

    def test_bad_capture(self):
        for fault in ("missing", "nan", "ids", "weights", "coverage", "graph"):
            with self.subTest(fault=fault):
                obs = observe.Observer(fixture())
                with obs.listen(True):
                    call(obs.layers, True)
                    if fault == "nan":
                        obs.layers[5].fault = fault
                    call(obs.layers[:-1] if fault == "missing" else obs.layers)
                record = request(1)
                if fault == "ids":
                    obs.blocks[8][0][1][0].zero_()
                if fault == "weights":
                    obs.blocks[7][0][2][0].fill_(float("inf"))
                if fault == "coverage":
                    record["rounds"].clear()
                    record["verdicts"].clear()
                if fault == "graph":
                    record["graph_calls"][-1] = 2
                with self.assertRaises((ValueError, RuntimeError)):
                    obs.finish(record)
                self.assertFalse(obs.blocks)
                self.assert_clear(obs)

    def test_ledger_damage(self):
        _, ledger, _, prior = observe_pair()
        for fault in ("short", "hash", "prompt", "layer", "duplicate", "bounds", "order",
                      "bool", "first", "prior", "length", "extra"):
            with self.subTest(fault=fault):
                a, b = deepcopy(ledger), deepcopy(prior)
                n = 5
                if fault == "short":
                    a["ids"][-1].pop()
                elif fault == "hash":
                    a["layers"][-1]["y"] = "1"*64
                elif fault == "prompt":
                    a["prompts"][-1] = True
                elif fault == "layer":
                    a["layers"].pop()
                elif fault == "duplicate":
                    a["ids"][2][1][0] = a["ids"][2][1][1]
                elif fault == "bounds":
                    a["ids"][5][0][0] = 64
                elif fault == "order":
                    a["ids"][9][2].reverse()
                elif fault == "bool":
                    b["ids"][0][0][0] = True
                elif fault == "first":
                    a["layers"][0]["x"] = "0"*64
                    a["layers_sha256"] = observe._digest(a["layers"])
                elif fault == "prior":
                    b["x"] = "F"*64
                elif fault == "length":
                    n = 4
                elif fault == "extra":
                    a["unused"] = None
                with self.assertRaises(ValueError):
                    observe.verify(a, b, n)


if __name__ == "__main__":
    torch.set_num_threads(1)
    unittest.main(verbosity=2)
