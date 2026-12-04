"""CPU unit contracts for WP-0049. Fixtures here are private synthetic CPU data and mocks; nothing here is a
native measurement. torch (if used) runs on CPU with CUDA hidden. No assertion message prints a literal."""
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"   # Windows deletes a variable assigned "", so use an invalid ordinal
from common import (BASE, FIELDS, FIXTURES, MODEL, PRIVATE, SOURCE_RECEIPT, canon, digest, ensure_site, git,
                    read_json, sha256_bytes, sha256_file)
import depth
import fixtures as fx
import scorer

ensure_site()
REF_RE, AMT_RE = re.compile(r"\d{4}"), re.compile(r"\$\d{1,3}(,\d{3})*\.\d{2}")


def manifest():
    return read_json(FIXTURES / "manifest.json")


class FixtureContracts(unittest.TestCase):
    def test_split_ceilings_and_family_disjointness(self):
        m = manifest()
        pages = m["pages"]
        tr = [p for p in pages if p["split"] == "train"]
        va = [p for p in pages if p["split"] == "val"]
        self.assertLessEqual(len(tr), 16)
        self.assertLessEqual(len(va), 6)
        self.assertFalse({p["family"] for p in tr} & {p["family"] for p in va})
        fonts = lambda s: {m["families"][f][k] for f in m["families"] if m["families"][f]["split"] == s for k in ("font", "bold")}
        self.assertFalse(fonts("train") & fonts("val"))
        self.assertEqual(digest({"x": 1}), digest({"x": 1}))

    def test_each_page_two_labelled_fields_no_duplicate_labels(self):
        for p in manifest()["pages"]:
            t = read_json(FIXTURES / "truth" / (p["page_id"] + ".json"))
            self.assertEqual(sha256_bytes(canon(t)), p["truth_sha256"])
            labels = [b for b in t["blocks"] if b["role"] == "label"]
            for f in FIELDS:
                hits = [b for b in labels if re.fullmatch(rf"{f}:?", b["text"])]
                self.assertEqual(len(hits), 1, "field label count")
                self.assertEqual(sum(f.lower() in b["text"].lower() for b in t["blocks"]), 1, "label word elsewhere")
            self.assertTrue(REF_RE.fullmatch(t["fields"]["Reference"]["value"]), "reference shape")
            self.assertTrue(AMT_RE.fullmatch(t["fields"]["Amount"]["value"]), "amount shape")
            values = [b["text"] for b in t["blocks"] if b["role"] == "value"]
            for f in FIELDS:
                self.assertEqual(values.count(t["fields"][f]["value"]), 1, "field value printed once")

    def test_blind_inputs_carry_no_truth(self):
        for split in ("train", "val"):
            spec = read_json(FIXTURES / split / "pages.json")
            for p in spec["pages"]:
                self.assertEqual(set(p), {"id", "image"})
                self.assertEqual(Path(p["image"]).name, p["image"])
            self.assertFalse(any(x.suffix == ".json" and x.name != "pages.json" for x in (FIXTURES / split).iterdir()))

    def test_targets_round_trip_and_weights(self):
        tok = fx.tokenizer()
        for p in manifest()["pages"]:
            t = read_json(FIXTURES / "targets" / (p["page_id"] + ".json"))
            truth = read_json(FIXTURES / "truth" / (p["page_id"] + ".json"))
            self.assertEqual(sha256_bytes(canon(t)), p["target_sha256"])
            self.assertEqual(t["ids"][-1], 1)
            self.assertEqual(tok.decode(t["ids"][:-1], skip_special_tokens=False), truth["transcript"])
            self.assertEqual(len(t["ids"]), len(t["weights"]))
            self.assertEqual({w for w, k in zip(t["weights"], t["kinds"]) if k == "box"}, {0.0})
            self.assertEqual({w for w, k in zip(t["weights"], t["kinds"]) if k == "field"}, {4.0})
            field_text = tok.decode([i for i, k in zip(t["ids"], t["kinds"]) if k == "field"])
            for f in FIELDS:
                self.assertIn(truth["fields"][f]["value"], field_text, "field tokens cover value")


class ScorerContracts(unittest.TestCase):
    def test_target_transcripts_bind_both_fields(self):
        n = 0
        for p in manifest()["pages"]:
            t = read_json(FIXTURES / "truth" / (p["page_id"] + ".json"))
            row = {"status": "ok", "finish_reason": "stop", "raw_text": t["transcript"]}
            out = scorer.field_outcomes(row, {f: t["fields"][f]["value"] for f in FIELDS})
            self.assertEqual({o["code"] for o in out.values()}, {"C"}, "target transcript must score C")
            n += len(out)
        self.assertEqual(n, 44)

    def test_constructed_structures(self):
        truth = {"Reference": "0417", "Amount": "$1,234.56"}
        cases = {
            "inline": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Reference: 0417\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount $1,234.56", "CC"),
            "kv_table": ("<PAGE><BLOCK>table[1, 1, 9, 9]<FORK><table><tr><td>Batch</td><td>0099</td></tr><tr><td>Reference</td><td>0417</td></tr>"
                         "<tr><td>Amount</td><td>$1,234.56</td></tr></table>", "CC"),
            "header_table": ("<PAGE><BLOCK>table[1, 1, 9, 9]<FORK><table><tr><td>Reference</td><td>Amount</td><td>Status</td></tr>"
                             "<tr><td>0417</td><td>$1,234.56</td><td>Settled</td></tr></table>", "CC"),
            "wrong_value": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Reference: 0411\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount: $1,234.56", "XC"),
            "ambiguous": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Reference: 0417\n<BLOCK>text[1, 3, 9, 4]<FORK>Reference: 0418", "AA"),
            "missing": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Batch: 0417", "AA"),
            "stacked": ("<PAGE><BLOCK>text[10, 10, 30, 12]<FORK>Reference\n<BLOCK>text[10, 13, 20, 15]<FORK>0417\n"
                        "<BLOCK>text[50, 10, 70, 12]<FORK>Amount:\n<BLOCK>text[50, 13, 70, 15]<FORK>$1,234.56", "CC"),
            "no_boxes": ("<PAGE>Reference\n0417\nAmount: $1,234.56", "CC"),
            "merged_line": ("<PAGE><BLOCK>text[1, 1, 99, 2]<FORK>Reference: 0417   Status: Settled\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount: $1,234.56", "CC"),
        }
        for name, (raw, want) in cases.items():
            out = scorer.field_outcomes({"status": "ok", "finish_reason": "stop", "raw_text": raw}, truth)
            self.assertEqual("".join(out[f]["code"] for f in FIELDS), want, name)
        for status, finish in (("length", "length"), ("error", None)):
            out = scorer.field_outcomes({"status": status, "finish_reason": finish, "raw_text": "Reference: 0417"}, truth)
            self.assertEqual({o["code"] for o in out.values()}, {"F"})

    def test_paper_one_worked_accounting(self):
        # Paper I Table "Constructed paired outcomes": families sizes 1,2,3,6; R=4, G=2, delta=1/6, Dbar=3/8.
        pairs = {"f1": ["AC"], "f2": ["CC", "XC"], "f3": ["CX", "AA", "FC"], "f4": ["CC", "CC", "AX", "CC", "CF", "XC"]}
        ctl, trt, fam = {}, {}, {}
        for f, items in pairs.items():
            for i, ab in enumerate(items):
                key = (f, f"field{i}")
                ctl[key], trt[key] = {"code": ab[0], "value": None}, {"code": ab[1], "value": None}
                fam[f] = f
        r = scorer.paired(ctl, trt, fam)
        self.assertEqual((r["recovered"], r["damaged"], r["fields"]), (4, 2, 12))
        self.assertAlmostEqual(r["delta_pooled"], 1 / 6)
        self.assertAlmostEqual(r["delta_equal_family"], 3 / 8)
        self.assertEqual(r["new_wrong_posts"], 2)
        self.assertEqual(r["families_new_wrong"], ["f3", "f4"])
        self.assertAlmostEqual(scorer.sign_test_upper(7, 8), 9 / 256)
        self.assertAlmostEqual(scorer.sign_test_upper(3, 4), 5 / 16)


class SelectorContracts(unittest.TestCase):
    def test_field_selector(self):
        s = depth.select_field
        self.assertFalse(s(0, "<BLOCK>title[1, 2, 3, 4]<FORK>NORTHWIND"))
        self.assertTrue(s(5, "<FORK>Reference:"))
        self.assertTrue(s(5, "<FORK>Reference:\n<BLOCK>text[247, 141, 324, 153]<FORK>04"))
        self.assertFalse(s(5, "<FORK>Reference:\n<BLOCK>text[247, 141, 324, 153]<FORK>0417\n"))
        self.assertTrue(s(5, "<td>Amount</td><td>$12"))
        self.assertFalse(s(5, "<td>Amount</td><td>$12.00</td>"))
        self.assertTrue(depth.select_fixed(1, "") and depth.select_fixed(2, "") and not depth.select_fixed(0, ""))


def torch_or_skip():
    try:
        import torch
    except Exception as exc:  # pragma: no cover
        raise unittest.SkipTest(f"torch unavailable: {exc}")
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "-1" or torch.cuda.is_initialized():
        raise RuntimeError("CUDA must stay hidden and uninitialised for CPU checks")
    return torch


def tearDownModule():
    if "torch" in sys.modules and sys.modules["torch"].cuda.is_initialized():
        raise RuntimeError("CUDA was initialised during CPU checks")


class SidecarContracts(unittest.TestCase):
    def test_theta0_identity_gradient_fit_reload(self):
        torch = torch_or_skip()
        import sidecar
        torch.manual_seed(0)
        d, V = 32, 50
        base = torch.nn.Linear(d, V, bias=False).to(torch.bfloat16)
        base.requires_grad_(False)
        w0 = base.weight.detach().clone()
        Head = sidecar.build(torch)
        rec = dict(sidecar.RECIPE, rank=4, alpha=4.0, updates=4, warmup_updates=1, checkpoint_grid=[2, 4])
        A0, B0 = sidecar.init_params(torch, d, V, "cpu", rec)
        h = torch.randn(20, d).to(torch.bfloat16)
        self.assertTrue(torch.equal(Head(base, A0, B0, rec["alpha"])(h), base(h).float()))
        docs = [{"family": f, "h": torch.randn(12, d).to(torch.bfloat16), "y": torch.randint(0, V, (12,)),
                 "w": torch.tensor([1.0] * 10 + [0.0, 4.0])} for f in ("a", "a", "b")]
        saved = {}
        tmp = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))

        def on_ckpt(k, A, B):
            saved[k] = (tmp / f"c{k}.safetensors", A, B)
            saved[k] = saved[k] + (sidecar.save(torch, saved[k][0], A, B, {"k": k}),)

        r = sidecar.fit(torch, base, docs, "cpu", on_ckpt, r=rec)
        u = r["updates"]
        self.assertGreater(u[0]["grad_norm_B"], 0.0)
        self.assertEqual(u[0]["grad_norm_A"], 0.0)          # B = 0 at theta0, so dL/dA = 0 exactly
        self.assertLess(u[-1]["loss_before_step"], u[0]["loss_before_step"])
        self.assertTrue(torch.equal(base.weight, w0))
        self.assertEqual(sorted(saved), [2, 4])
        path, A, B, sha = saved[4]
        A2, B2 = sidecar.load(torch, path, sha, "cpu")
        self.assertTrue(torch.equal(A, A2) and torch.equal(B, B2))
        fitted = Head(base, A2, B2, rec["alpha"])(h)
        self.assertGreater(float((fitted - base(h).float()).abs().max()), 0.0)
        with self.assertRaises(RuntimeError):
            sidecar.load(torch, path, "0" * 64, "cpu")


class MockCache:
    def __init__(self):
        self.key_cache, self.value_cache, self._dash_idx_k, self._page_rope_state = [], [], {}, {}

    def update(self, k, v, li):
        if len(self.key_cache) <= li:
            self.key_cache.append(k)
            self.value_cache.append(v)
        else:
            self.key_cache[li] = __import__("torch").cat([self.key_cache[li], k], dim=-2)
            self.value_cache[li] = __import__("torch").cat([self.value_cache[li], v], dim=-2)
        return self.key_cache[li], self.value_cache[li]


def mock_model(torch, d=8, V=12, layers=2, seed=3):
    nn = torch.nn
    torch.manual_seed(seed)

    class Attn(nn.Module):
        def __init__(self, li):
            super().__init__()
            self.layer_idx, self.indexer, self._sparse_source_input_ids = li, True, None

    class Layer(nn.Module):
        def __init__(self, li):
            super().__init__()
            self.self_attn = Attn(li)
            self.q, self.k, self.v, self.o = (nn.Linear(d, d, bias=False) for _ in range(4))
            self.poison = False

        def forward(self, hidden_states, attention_mask=None, position_ids=None, past_key_value=None,
                    output_attentions=False, use_cache=False):
            li, c, h = self.self_attn.layer_idx, past_key_value, hidden_states
            K, Vv = c.update(self.k(h)[:, None], self.v(h)[:, None], li)
            c._dash_idx_k[li] = torch.cat([c._dash_idx_k[li], self.k(h)], 1) if li in c._dash_idx_k else self.k(h)
            st = c._page_rope_state.setdefault(li, {"tok": torch.tensor([-1]), "page": torch.tensor([0])})
            st["tok"] = st["tok"] + h.shape[1]
            att = torch.softmax(self.q(h)[:, None] @ K.transpose(-1, -2) / d ** 0.5, -1) @ Vv
            out = h + self.o(att[:, 0])
            if self.poison:
                self.poison = False
                out = out * float("nan")
            return (out, c, None)

    class Inner(nn.Module):
        def __init__(self):
            super().__init__()
            self.embed = nn.Embedding(V, d)
            self.layers = nn.ModuleList(Layer(i) for i in range(layers))
            self.norm = nn.LayerNorm(d)

        def forward(self, ids, cache, pos):
            for l in self.layers:
                l.self_attn._sparse_source_input_ids = ids
            h = self.embed(ids)
            for l in self.layers:
                h = l(h, attention_mask=None, position_ids=pos, past_key_value=cache, use_cache=True)[0]
            return self.norm(h)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.model = Inner()
            self.lm_head = nn.Linear(d, V, bias=False)

        @torch.no_grad()
        def generate(self, prompt, steps):
            cache = MockCache()
            ids = torch.tensor([prompt])
            h = self.model(ids, cache, torch.arange(len(prompt))[None])[:, -1:]
            gen = []
            for _ in range(steps):
                y = int(torch.argmax(self.lm_head(h).float()[0, -1]))
                gen.append(y)
                h = self.model(torch.tensor([[y]]), cache, torch.tensor([[len(prompt) + len(gen) - 1]]))
            return gen, cache

    return Model().eval()


class DepthContracts(unittest.TestCase):
    def run_arm(self, torch, model, arm, selector="fixed-1-2", patch=None):
        decode = lambda ids: "".join(chr(97 + i) for i in ids)
        ctrl = depth.FinalBlockController(torch, model, decode, arm, selector)
        if patch:
            patch(ctrl)
        ctrl.install()
        try:
            gen, cache = model.generate([1, 2, 3], 8)
        finally:
            ctrl.remove()
        self.assertNotIn("forward", model.model.layers[-1].__dict__)
        return gen, cache, ctrl.summary()

    def test_duplicate_parity_repeat_and_defect(self):
        torch = torch_or_skip()
        model = mock_model(torch)
        gen, cache = model.generate([1, 2, 3], 8)
        self.assertNotIn("forward", model.model.layers[-1].__dict__)
        g_obs, c_obs, s_obs = self.run_arm(torch, model, "observe")
        g_dup, c_dup, s_dup = self.run_arm(torch, model, "duplicate")
        self.assertEqual(g_obs, gen)
        self.assertEqual(g_dup, gen)
        for li in range(2):
            self.assertTrue(torch.equal(c_dup.key_cache[li], cache.key_cache[li]))
            self.assertTrue(torch.equal(c_dup._dash_idx_k[li], cache._dash_idx_k[li]))
            self.assertTrue(torch.equal(c_dup._page_rope_state[li]["tok"], cache._page_rope_state[li]["tok"]))
        self.assertTrue(s_dup["branch_equal_all"] and s_dup["alias_restored_all"] and s_dup["calls_identity"])
        self.assertEqual(s_dup["n_selected"], 2)
        self.assertEqual(s_dup["final_block_calls"], 1 + 8 + 2)
        self.assertEqual({r["k"]: r["committed"] for r in s_dup["selected"]},
                         {r["k"]: r["committed"] for r in s_obs["selected"]})
        g_rep, c_rep, s_rep = self.run_arm(torch, model, "repeat")
        self.assertTrue(s_rep["one_entry_per_position"])
        self.assertEqual(c_rep.key_cache[1].shape, c_rep.key_cache[0].shape)
        self.assertEqual(int(c_rep._page_rope_state[1]["tok"]), int(cache._page_rope_state[1]["tok"]))
        self.assertTrue(any(r["h0"] != r["h1"] for r in s_rep["selected"]))
        # Shared-cache defect (no restore between branches): detected by length and parity checks.
        g_def, c_def, s_def = self.run_arm(torch, model, "duplicate", patch=lambda c: setattr(c, "restore", lambda cache, snap: None))
        self.assertGreater(c_def.key_cache[1].shape[-2], c_def.key_cache[0].shape[-2])
        self.assertFalse(s_def["one_entry_per_position"] and s_def["branch_equal_all"])

    def test_rollback_commits_stock_tuple(self):
        torch = torch_or_skip()
        model = mock_model(torch)
        gen, cache = model.generate([1, 2, 3], 8)
        layer = model.model.layers[-1]

        def patch(ctrl):
            orig_snapshot = ctrl.snapshot
            calls = {"n": 0}

            def snap(c):
                calls["n"] += 1
                if calls["n"] == 2:        # post-branch-0 snapshot of the first selected position
                    layer.poison = True
                return orig_snapshot(c)
            ctrl.snapshot = snap

        g, c, s = self.run_arm(torch, model, "repeat", patch=patch)
        self.assertEqual(s["rollbacks"], 1)
        self.assertTrue(s["selected"][0]["rollback"])
        self.assertTrue(s["one_entry_per_position"])
        self.assertEqual(c.key_cache[1].shape, c.key_cache[0].shape)


class PlanAndGate(unittest.TestCase):
    def test_plan_digest_and_refusal_without_release(self):
        import argparse
        import cli
        import gate
        ns = argparse.Namespace(phase="qualify-stock", attempt=1, input=None, fitted=None, fitted_sha256=None, selector="field-v1")
        p1, p2 = cli.plan(ns), cli.plan(ns)
        self.assertEqual(digest(p1), digest(p2))
        self.assertEqual(p1["kwargs"]["no_repeat_ngram_size"], 35)
        self.assertEqual(p1["inputs"]["manifest_sha256"], sha256_file(FIXTURES / "manifest.json"))
        with self.assertRaises(RuntimeError):
            gate.admit("qualify-stock", p1)
        total = sum(v["passes"] for v in gate.PHASES.values())
        self.assertLessEqual(total, 120)
        proto = read_json(HERE / "protocol.json")
        self.assertEqual(proto["reader"]["kwargs"], p1["kwargs"])
        self.assertEqual({k: v for k, v in proto["budgets"]["page_passes"].items() if k in gate.PHASES},
                         {k: v["passes"] for k, v in gate.PHASES.items()})
        self.assertEqual(proto["budgets"]["page_passes"]["total"], total)
        self.assertEqual({k: v for k, v in proto["budgets"]["wall_s"].items() if k in gate.PHASES},
                         {k: v["wall_s"] for k, v in gate.PHASES.items()})
        for k in ("allocator_bytes", "device_free_initial", "device_free_during", "disk_free_initial",
                  "disk_free_during", "host_rss_bytes"):
            self.assertEqual(proto["budgets"][k], gate.LIMITS[k], k)


class StaticSourceBindings(unittest.TestCase):
    def test_pinned_native_sources_and_cut_assumptions(self):
        src = json.loads(git("show", f"{BASE}:{SOURCE_RECEIPT}"))
        for name, item in src["files"].items():
            if name.endswith(".py"):
                self.assertEqual(sha256_file(MODEL / name), item["sha256"], name)
        uo = (MODEL / "modeling_unlimitedocr.py").read_text(encoding="utf8")
        ds = (MODEL / "modeling_deepseekv2.py").read_text(encoding="utf8")
        for needle in ("logits = self.lm_head(h).float()[0, -1]", "nxt = int(torch.argmax(logits))",
                       "def _uocr_build_inputs(", "def _uocr_no_repeat_ngram(", "def _uocr_page_count_guard(",
                       "dash_state = configure_dash_inference(self.model, True, topm=dash_topm)",
                       "prompt = '<PAGE><image>' * n_img + prompt"):
            self.assertIn(needle, uo)
        dec = ds[ds.index("def _dash_decode_forward("):]
        dec = dec[:dec.index("\ndef ", 10) if "\ndef " in dec[10:] else len(dec)]
        self.assertIn("k_all, v_all = past_kv.update(k, v, self.layer_idx)", dec)
        self.assertIn("past_kv._dash_idx_k[self.layer_idx] = idx_k", dec)
        self.assertIn("coords = self._main_rope_coords(q_len, past_kv)", dec)
        self.assertEqual(len(re.findall(r"self\.\w+\s*=(?!=)", dec)), 0, "decode path writes no module attribute")
        cu = (MODEL.parents[1] / "venv/Lib/site-packages/transformers/cache_utils.py").read_text(encoding="utf8")
        self.assertIn("self.key_cache[layer_idx] = torch.cat([self.key_cache[layer_idx], key_states], dim=-2)", cu)
        base = (MODEL / "_sparse_base_impl.py").read_text(encoding="utf8")
        rope = base[base.index("    def _main_rope_coords("):base.index("    def forward(self, *args, **kwargs):\n        import math")]
        self.assertIn("st['page'] = torch.where(", rope)
        self.assertIn("st['tok'] = torch.where(", rope)


if __name__ == "__main__":
    unittest.main()
