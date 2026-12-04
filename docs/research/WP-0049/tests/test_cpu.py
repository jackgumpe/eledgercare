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
        cases.update({
            # successor scorer v2: every label sighting counts; repeated identical values no longer post
            "duplicate_identical": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Reference: 0417\n<BLOCK>text[1, 5, 9, 6]<FORK>Reference: 0417\n"
                                    "<BLOCK>text[1, 3, 9, 4]<FORK>Amount: $1,234.56", "AC"),
            "duplicate_table_rows": ("<PAGE><BLOCK>table[1, 1, 9, 9]<FORK><table><tr><td>Reference</td><td>0417</td></tr>"
                                     "<tr><td>Reference</td><td>0417</td></tr><tr><td>Amount</td><td>$1,234.56</td></tr></table>", "AC"),
            "label_without_value": ("<PAGE><BLOCK>text[10, 10, 30, 12]<FORK>Reference:\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount: $1,234.56", "AC"),
            "shared_value": ("<PAGE><BLOCK>text[1, 1, 9, 2]<FORK>Reference: 0417\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount: 0417", "AA"),
            "stacked_in_block": ("<PAGE><BLOCK>text[1, 1, 9, 4]<FORK>Reference\n0417\n<BLOCK>text[1, 5, 9, 6]<FORK>Amount: $1,234.56", "CC"),
            "label_then_inline_elsewhere": ("<PAGE><BLOCK>text[10, 10, 30, 12]<FORK>Reference\n<BLOCK>text[10, 13, 20, 15]<FORK>0417\n"
                                            "<BLOCK>text[1, 30, 9, 32]<FORK>Reference 0417\n<BLOCK>text[1, 3, 9, 4]<FORK>Amount $1,234.56", "AC"),
        })
        for name, (raw, want) in cases.items():
            out = scorer.field_outcomes({"status": "ok", "finish_reason": "stop", "raw_text": raw}, truth)
            self.assertEqual("".join(out[f]["code"] for f in FIELDS), want, name)
        why = scorer.bind(cases["duplicate_identical"][0])["Reference"]["status"]
        self.assertEqual(why, "duplicate_label")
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
        # coordinator's c016 BF16 byte hashing (raw little-endian bytes; distinguishes -0.0)
        z = torch.zeros((4, 4), dtype=torch.bfloat16)
        hz = sidecar.tensor_sha(torch, z)
        z[0, 0] = -0.0
        self.assertNotEqual(sidecar.tensor_sha(torch, z), hz)
        self.assertEqual(sidecar.tensor_sha(torch, torch.tensor([1.0, -0.0, -1.5], dtype=torch.bfloat16)),
                         sha256_bytes(bytes.fromhex("803f0080c0bf")))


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
    def run_arm(self, torch, model, arm, selector="fixed-1-2", patch=None, probe=False):
        import sidecar
        decode = lambda ids: "".join(chr(97 + i) for i in ids)
        base = model.lm_head
        head = sidecar.build(torch)(base, capture=True) if probe else None
        ctrl = depth.FinalBlockController(torch, model, decode, arm, selector, probe=head,
                                          norm=model.model.norm if probe else None)
        if patch:
            patch(ctrl)
        ctrl.install()
        try:
            if head is not None:
                model.lm_head = head
            gen, cache = model.generate([1, 2, 3], 8)
            ctrl.finish(gen, "length", 1)            # the mock loop never emits EOS: a truncated decode
        finally:
            ctrl.remove()
            model.lm_head = base
        self.assertNotIn("forward", model.model.layers[-1].__dict__)
        return gen, cache, ctrl.summary()

    def test_nonvacuous_probe_raw_winners_and_truncation(self):
        torch = torch_or_skip()
        model = mock_model(torch)
        gen, _ = model.generate([1, 2, 3], 8)
        # zero selections: never a parity pass
        depth.SELECT["never"] = lambda k, t: False
        try:
            g0, _, s0 = self.run_arm(torch, model, "duplicate", selector="never")
        finally:
            del depth.SELECT["never"]
        self.assertEqual((g0, s0["n_selected"], s0["non_vacuous"], s0["branch_equal_all"]), (gen, 0, False, False))
        # with the head probe: raw winners of both duplicate branches agree, deciding winners are the chosen tokens
        g1, _, s1 = self.run_arm(torch, model, "duplicate", probe=True)
        self.assertEqual(g1, gen)
        self.assertTrue(s1["branch_equal_all"] and s1["raw_winner_equal_all"])
        self.assertTrue(all(r["deciding"]["win_is_chosen"] for r in s1["selected"]))
        _, _, s_obs = self.run_arm(torch, model, "observe", probe=True)
        self.assertEqual(s_obs["committed_state_sha256"], s1["committed_state_sha256"])
        # a selected last decode call (k=7) is never scored under truncation: no stale deciding facts
        depth.SELECT["last"] = lambda k, t: k == 7
        try:
            _, _, s2 = self.run_arm(torch, model, "duplicate", selector="last", probe=True)
        finally:
            del depth.SELECT["last"]
        self.assertEqual((s2["n_selected"], s2["deciding_unavailable"]), (1, 1))
        self.assertIsNone(s2["selected"][0]["deciding"])
        # first-maximum tie rule: deciding winner uses argmax, not topk index order
        class Probe:
            last = None
        p = Probe()
        ctrl = depth.FinalBlockController(torch, model, lambda ids: "", "observe", "fixed-1-2", probe=p)
        p.last = torch.tensor([3.0, 5.0, 5.0, 1.0])
        rec = {"k": 0}
        ctrl.pending = rec
        ctrl._deciding(1)
        self.assertEqual((rec["deciding"]["win"], rec["deciding"]["win_is_chosen"], rec["deciding"]["margin"]), (1, True, 0.0))
        p.last = torch.tensor([float("-inf"), 2.0, float("-inf")])
        rec = {"k": 1}
        ctrl.pending = rec
        ctrl._deciding(1)
        self.assertEqual((rec["deciding"]["margin"], rec["deciding"]["single_allowed"], rec["deciding"]["n_masked"]), (None, True, 2))
        json.dumps(rec, allow_nan=False)

    def test_selection_cap(self):
        torch = torch_or_skip()
        model = mock_model(torch)
        old = depth.MAX_SELECTED
        depth.MAX_SELECTED = 3
        depth.SELECT["all"] = lambda k, t: True
        try:
            _, _, s = self.run_arm(torch, model, "duplicate", selector="all")
        finally:
            depth.MAX_SELECTED = old
            del depth.SELECT["all"]
        self.assertEqual((s["n_selected"], s["capped"]), (3, 5))
        self.assertTrue(s["calls_identity"])

    def test_halt_when_stock_and_branch_invalid(self):
        torch = torch_or_skip()
        model = mock_model(torch)
        layer = model.model.layers[-1]

        def patch(ctrl):
            orig = ctrl.snapshot
            calls = {"n": 0}

            def snap(c):
                calls["n"] += 1
                if calls["n"] == 1:        # pre-snapshot of the first selected position: poison branch 0
                    layer.poison = True
                return orig(c)
            ctrl.snapshot = snap

        with self.assertRaises(depth.Halt):
            self.run_arm(torch, model, "repeat", patch=patch)
        self.assertNotIn("forward", layer.__dict__)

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


FITTED_SHA = "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d"


def fake_run(root, name, phase, tree, body_name, body, finished=True, tamper_digest=False):
    """A synthetic completed run directory (CPU test material only)."""
    d = Path(root) / name
    d.mkdir(parents=True)
    plan = {"phase": phase, "candidate_tree": tree, "phase_limits": {"passes": 9, "wall_s": 100}}
    (d / "plan.json").write_text(json.dumps(plan, indent=1, sort_keys=True), encoding="utf8")
    sup = {"plan_sha256": "0" * 64 if tamper_digest else digest(plan), "exit_code": 0, "stop_reason": None, "elapsed_s": 50.0}
    (d / "supervisor.json").write_text(json.dumps(sup), encoding="utf8")
    (d / "worker.json").write_text(json.dumps({"status": "finished" if finished else "error", "passes": 9}), encoding="utf8")
    (d / body_name).write_text(json.dumps(body), encoding="utf8")
    return d / body_name


def row(page, ck, arm, ids, depth_summary=None, status="ok", finish="stop"):
    r = {"page_id": page, "checkpoint": ck, "arm": arm, "status": status, "finish_reason": finish,
         "token_ids": ids, "raw_text": "t" + "-".join(map(str, ids or [])), "model_forward_calls": 1 + len(ids or []),
         "final_block_calls": 1 + len(ids or []) + ((depth_summary or {}).get("n_selected") or 0) * (arm in ("duplicate", "repeat"))}
    if depth_summary is not None:
        r["depth"] = depth_summary
    return r


def dsum(arm, sel, **kw):
    s = {"n_selected": len(sel), "selected": sel, "rollbacks": 0, "calls_identity": True, "committed_state_sha256": digest(
        [[x["k"], x["token_in"], x["pos"], x["committed"]] for x in sel])}
    if arm != "observe":
        s.update(one_entry_per_position=True, alias_restored_all=True)
    if arm == "duplicate":
        s.update(branch_equal_all=bool(sel), raw_winner_equal_all=bool(sel))
    s.update(kw)
    return s


SEL = [{"k": 4, "token_in": 7, "pos": 300, "committed": {"len": 301, "k": "a", "v": "b", "idx": "c", "rope": [1, 0]},
        "deciding": {"win_is_chosen": True}}]


class NativePureGates(unittest.TestCase):
    def test_stock_gates_observed_eos_and_failures(self):
        import native
        ref = {"status": "ok", "finish_reason": "stop", "token_ids": [5, 6]}
        good = {"page": "T1-p0", "target": [5, 6, 1], "steps": [[5, 5], [9, 6], [1, 1]], "error": None, "theta0_logits_equal": True}
        g, det = native.stock_gates([ref], [dict(ref)], [dict(ref)], [good], 1)
        self.assertTrue(all(g.values()))                        # a raw (pre-guard) mismatch alone does not fail G3
        self.assertEqual((det[0]["raw_match"], det[0]["guarded_match"]), (2, 3))
        bad_eos = dict(good, steps=[[5, 5], [6, 6], [2, 2]])
        self.assertFalse(native.stock_gates([ref], [ref], [ref], [bad_eos], 1)[0]["G3_tf_replay_exact_observed_eos"])
        length = dict(ref, status="length", finish_reason="length")
        g2, _ = native.stock_gates([length], [length], [length], [good], 1)
        self.assertFalse(g2["G1_stock_repeatable"] or g2["G3_tf_replay_exact_observed_eos"])
        short = dict(good, steps=good["steps"][:2])
        self.assertFalse(native.stock_gates([ref], [ref], [ref], [short], 1)[0]["G3_tf_replay_exact_observed_eos"])
        self.assertFalse(native.stock_gates([ref], [], [ref], [good], 1)[0]["G1_stock_repeatable"])

    def test_depth_gates_nonvacuous_and_position_matched(self):
        import native
        pure = [row("T1-p0", "theta0-stock", "stock", [5, 6]), row("T3-p0", "theta0-stock", "stock", [7])]
        obs = [row(p["page_id"], "theta0-stock", "observe", p["token_ids"], dsum("observe", SEL)) for p in pure]
        dup = [row(p["page_id"], "theta0-stock", "duplicate", p["token_ids"], dsum("duplicate", SEL)) for p in pure]
        rep = [row(p["page_id"], "theta0-stock", "repeat", [8], dsum("repeat", SEL)) for p in pure]
        g = native.depth_gates(pure, obs, dup, rep, [])
        self.assertTrue(all(g.values()), g)
        import receipts
        self.assertEqual(tuple(sorted(g)), tuple(sorted(receipts.DEPTH_GATES)))
        # vacuous: nothing selected anywhere
        e = lambda arm: dsum(arm, [])
        g0 = native.depth_gates(pure, [row(p["page_id"], "x", "observe", p["token_ids"], e("observe")) for p in pure],
                                [row(p["page_id"], "x", "duplicate", p["token_ids"], e("duplicate")) for p in pure],
                                [row(p["page_id"], "x", "repeat", p["token_ids"], e("repeat")) for p in pure])
        self.assertFalse(g0["D0_observer_neutral_nonvacuous"] or g0["D2_committed_state_position_matched"]
                         or g0["D3_branch_equal_nonvacuous"] or g0["D5_selector_fired_all_arms"])
        # committed state at a matched position differs from the observer's
        other = [dict(SEL[0], committed=dict(SEL[0]["committed"], k="z"))]
        dup2 = [dict(dup[0], depth=dsum("duplicate", other)), dup[1]]
        self.assertFalse(native.depth_gates(pure, obs, dup2, rep)["D2_committed_state_position_matched"])
        # one extra physical call (increment wrong)
        dup3 = [dict(dup[0], final_block_calls=dup[0]["final_block_calls"] + 1), dup[1]]
        self.assertFalse(native.depth_gates(pure, obs, dup3, rep)["D4_entry_alias_calls_increment"])
        # raw text differs while ids agree: whole output fails
        dup4 = [dict(dup[0], raw_text="other"), dup[1]]
        self.assertFalse(native.depth_gates(pure, obs, dup4, rep)["D1_duplicate_whole_output"])
        # repeat error
        rep2 = [dict(rep[0], status="error", token_ids=None), rep[1]]
        self.assertFalse(native.depth_gates(pure, obs, dup, rep2)["D7_repeat_completed"])
        # stale deciding allowed only on the last position of a truncated decode
        nodec = [dict(SEL[0], deciding=None)]
        dup5 = [dict(dup[0], depth=dsum("duplicate", nodec)), dup[1]]
        self.assertFalse(native.depth_gates(pure, obs, dup5, rep)["D6_deciding_win_is_chosen"])
        self.assertTrue(native.deciding_ok(dict(dup5[0], finish_reason="length")))

    def test_parity_summary_distinguishes_evidence(self):
        import native
        st = row("hp_a", "theta0-stock", "stock", [5, 6])
        du = row("hp_a", "theta0-stock", "duplicate", [5, 6], dsum("duplicate", SEL))
        re_ = row("hp_a", "theta0-stock", "repeat", [5, 9], dsum("repeat", SEL))
        p = native.parity_summary([st, du, re_])
        v = p["pages"]["hp_a|theta0-stock"]
        self.assertTrue(v["whole_output"] and v["committed_vs_branch0"] and v["call_increment"] and v["duplicate_parity"])
        self.assertIn("not observed", v["committed_vs_stock_run"])
        self.assertTrue(p["checkpoints"]["theta0-stock"]["repeat_interpretable"])
        zero = row("hp_a", "theta0-stock", "duplicate", [5, 6], dsum("duplicate", []))
        p0 = native.parity_summary([st, zero, re_])
        self.assertFalse(p0["checkpoints"]["theta0-stock"]["repeat_interpretable"])
        self.assertFalse(p0["pages"]["hp_a|theta0-stock"]["duplicate_parity"])
        bad = dict(du, finish_reason="length", status="length")
        self.assertFalse(native.parity_summary([st, bad])["pages"]["hp_a|theta0-stock"]["whole_output"])
        rb = dict(du, depth=dsum("duplicate", SEL, rollbacks=1))
        self.assertFalse(native.parity_summary([st, rb])["checkpoints"]["theta0-stock"]["duplicate_parity_all"])

    def test_schedules_and_matrix_receipts(self):
        import native
        pages = [f"hp_{i}" for i in range(6)]
        want = {"stock": 6, "conventional": 12, "frozen": 18, "fit-and-frozen-depth": 24, "fit-and-fitted-depth": 24, "full": 36}
        for m, n in want.items():
            s = native.schedule(m, pages)
            self.assertEqual(len(s), n, m)
            arms = [a for _, _, a in s]
            first_depth = next((i for i, a in enumerate(arms) if a != "stock"), len(arms))
            self.assertTrue(all(a == "stock" for a in arms[:first_depth]) and all(a != "stock" for a in arms[first_depth:]))
            for _, c, a in s:
                if a != "stock":
                    self.assertIn(c, native.MATRICES[m]["stock"])      # depth arms always have their stock comparator
        self.assertEqual(native.matrix_receipts("fit-and-fitted-depth"), {"stock_qual", "fit_receipt", "fitted_depth_qual"})
        self.assertEqual(native.matrix_receipts("frozen"), {"stock_qual", "depth_qual"})
        self.assertEqual(len(native.schedule("full", pages[:1], scope="stock")), 2)


class Ownership(unittest.TestCase):
    def test_classify_and_worker_identity(self):
        import gate
        interp = {"path": "C:/Py/python.exe", "venv_launcher": "C:/Q0/venv/Scripts/python.exe"}
        root = {"pid": 100, "ppid": 50, "exe": "C:/Q0/venv/Scripts/python.exe", "create_time": 10.0}
        worker = {"pid": 101, "ppid": 100, "exe": "C:/Py/python.exe", "create_time": 10.5}
        foreign = {"pid": 102, "ppid": 100, "exe": "C:/Other/python.exe", "create_time": 10.6}
        recycled = {"pid": 103, "ppid": 100, "exe": "C:/Py/python.exe", "create_time": 9.0}
        conhost = {"pid": 104, "ppid": 100, "exe": "C:/Windows/System32/conhost.exe", "create_time": 10.1}
        owned, rejected = gate.classify(root, [worker, foreign, recycled, conhost], interp)
        self.assertEqual([o["pid"] for o in owned], [100, 101])
        self.assertEqual(sorted(r["pid"] for r in rejected), [102, 103, 104])
        self.assertTrue(gate.verify_worker_identity(dict(worker), owned, interp, 50)[0])
        self.assertFalse(gate.verify_worker_identity(dict(foreign), owned + [foreign], interp, 50)[0])
        self.assertFalse(gate.verify_worker_identity(dict(worker, create_time=11.0), owned, interp, 50)[0])
        self.assertFalse(gate.verify_worker_identity(dict(worker, ppid=7), owned, interp, 50)[0])
        self.assertFalse(gate.verify_worker_identity(dict(worker, pid=999), owned, interp, 50)[0])
        # the launched root itself as worker (direct venv interpreter): parent must be this supervisor
        self.assertTrue(gate.verify_worker_identity(dict(root), owned, interp, 50)[0])
        self.assertFalse(gate.verify_worker_identity(dict(root), owned, interp, 51)[0])


class Receipts(unittest.TestCase):
    def test_prior_c016_receipts_admitted_by_digest_and_contents(self):
        import receipts
        from common import RUNS, tree_of
        qs, fj = RUNS / "qualify-stock-01" / "qualify-stock.json", RUNS / "fit-01" / "fit.json"
        if not (qs.exists() and fj.exists()):
            raise unittest.SkipTest("private development runs absent")
        tree = tree_of("HEAD")
        a = receipts.inspect("stock_qual", qs, tree)
        self.assertEqual((a["candidate_tree"], a["source_commit"]), (receipts.C016["tree"], receipts.C016["commit"]))
        self.assertEqual(a["sha256"], "b3f4385058ab2a32862f486e59d927e005d2d3a1085bf24a1f007e4876c12a7d")
        b = receipts.inspect("fit_receipt", fj, tree, FITTED_SHA)
        self.assertEqual((b["selected"]["k"], b["selected"]["sha256"]), (8, FITTED_SHA))
        self.assertEqual(b["sha256"], "ed207dcdb0ca6d3889db3b49af92c857b3a20822bf4975d27b23563aa3843e27")
        with self.assertRaises(receipts.ReceiptError):
            receipts.inspect("fit_receipt", fj, tree, "0" * 64)
        with self.assertRaises(receipts.ReceiptError):           # depth receipts are never admitted from c016
            receipts.inspect("depth_qual", qs, tree)

    def test_synthetic_receipts_and_tampering(self):
        import receipts
        tree = "c" * 40                         # a synthetic current tree (independent of the commit state)
        root = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))
        gates = {k: True for k in receipts.STOCK_GATES}
        ok = fake_run(root, "qs", "qualify-stock", tree, "qualify-stock.json", {"gates": gates})
        self.assertEqual(receipts.inspect("stock_qual", ok, tree)["source_commit"], "current candidate")
        bad = [fake_run(root, "g", "qualify-stock", tree, "qualify-stock.json", {"gates": dict(gates, G1_stock_repeatable=False)}),
               fake_run(root, "t", "qualify-stock", "f" * 40, "qualify-stock.json", {"gates": gates}),
               fake_run(root, "d", "qualify-stock", tree, "qualify-stock.json", {"gates": gates}, tamper_digest=True),
               fake_run(root, "w", "qualify-stock", tree, "qualify-stock.json", {"gates": gates}, finished=False),
               fake_run(root, "p", "qualify-depth", tree, "qualify-stock.json", {"gates": gates})]
        for b in bad:
            with self.assertRaises(receipts.ReceiptError, msg=b.parent.name):
                receipts.inspect("stock_qual", b, tree)
        dg = {k: True for k in receipts.DEPTH_GATES}
        fd = fake_run(root, "fd", "qualify-fitted-depth", tree, "qualify-fitted-depth.json",
                      {"gates": dg, "checkpoint": "fitted", "checkpoint_sha256": FITTED_SHA})
        self.assertTrue(receipts.inspect("fitted_depth_qual", fd, tree, FITTED_SHA))
        with self.assertRaises(receipts.ReceiptError):
            receipts.inspect("fitted_depth_qual", fd, tree, "1" * 64)
        stale = fake_run(root, "old", "qualify-depth", receipts.C016["tree"], "qualify-depth.json",
                         {"gates": dg, "checkpoint": "theta0-stock"})
        with self.assertRaises(receipts.ReceiptError):
            receipts.inspect("depth_qual", stale, tree)


class PlanAndGate(unittest.TestCase):
    def plan(self, *argv):
        import cli
        return cli.plan(cli.parser().parse_args(["plan", *argv]))

    def refused(self, *argv):
        with self.assertRaises(SystemExit, msg=" ".join(argv)):
            self.plan(*argv)

    def test_plan_digest_refusal_without_release_and_budget_table(self):
        import gate
        p1, p2 = self.plan("qualify-stock"), self.plan("qualify-stock")
        self.assertEqual(digest(p1), digest(p2))
        self.assertEqual(p1["kwargs"]["no_repeat_ngram_size"], 35)
        self.assertEqual(p1["inputs"]["manifest_sha256"], sha256_file(FIXTURES / "manifest.json"))
        with self.assertRaises(RuntimeError):
            gate.admit("qualify-stock", p1)
        proto = read_json(HERE / "protocol.json")
        self.assertEqual(proto["reader"]["kwargs"], p1["kwargs"])
        self.assertEqual(proto["budgets"]["per_run_ceilings"],
                         {k: {"passes": v["passes"], "wall_s": v["wall_s"]} for k, v in gate.PHASES.items()})
        self.assertEqual(proto["budgets"]["packet_caps"], gate.PACKET_CAPS)
        self.assertEqual(proto["budgets"]["primary_reserve"], gate.PRIMARY_RESERVE)
        plan_rem = proto["budgets"]["planned_after_c016"]
        self.assertLessEqual(plan_rem["used_passes"] + sum(plan_rem["phases"].values()), gate.PACKET_CAPS["passes"])
        for k in ("allocator_bytes", "device_free_initial", "device_free_during", "disk_free_initial",
                  "disk_free_during", "host_rss_bytes"):
            self.assertEqual(proto["budgets"][k], gate.LIMITS[k], k)

    def test_per_phase_flags(self):
        for ph in ("smoke", "smoke-depth", "qualify-depth"):
            self.assertEqual(self.plan(ph)["args"], {})
            self.refused(ph, "--matrix", "stock")
            self.refused(ph, "--fitted", "x")
        self.refused("fit")
        self.refused("qualify-stock", "--input", ".")
        self.refused("qualify-fitted-depth")
        self.refused("predict", "--matrix", "stock")
        self.refused("recheck", "--page", "x")

    def test_matrices_recheck_and_receipt_binding(self):
        import gate
        import receipts
        from PIL import Image
        from common import RUNS, tree_of
        qs, fj = RUNS / "qualify-stock-01" / "qualify-stock.json", RUNS / "fit-01" / "fit.json"
        if not (qs.exists() and fj.exists()):
            raise unittest.SkipTest("private development runs absent")
        tree = tree_of("HEAD")
        root = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))
        inp = root / "blind"
        inp.mkdir()
        ids = [f"hp_{i:012x}" for i in range(6)]
        for i, pid in enumerate(ids):           # synthetic placeholder images (not held-out material)
            Image.new("RGB", (8, 8), (i, i, i)).save(inp / f"{pid}.png")
        (inp / "pages.json").write_text(json.dumps({"pages": [{"id": p, "image": p + ".png"} for p in ids]}), encoding="utf8")
        dg = {k: True for k in receipts.DEPTH_GATES}
        qd = fake_run(root, "qd", "qualify-depth", tree, "qualify-depth.json", {"gates": dg, "checkpoint": "theta0-stock"})
        qfd = fake_run(root, "qfd", "qualify-fitted-depth", tree, "qualify-fitted-depth.json",
                       {"gates": dg, "checkpoint": "fitted", "checkpoint_sha256": FITTED_SHA})
        fitted = str(RUNS / "fit-01" / "sidecar-0008.safetensors")
        F = ["--fitted", fitted, "--fitted-sha256", FITTED_SHA, "--fit-receipt", str(fj)]
        base = ["predict", "--input", str(inp), "--stock-qual", str(qs)]
        want = {"stock": ([], 7), "conventional": (F, 13), "frozen": (["--depth-qual", str(qd)], 19),
                "fit-and-frozen-depth": (F + ["--depth-qual", str(qd)], 25),
                "fit-and-fitted-depth": (F + ["--fitted-depth-qual", str(qfd)], 25),
                "full": (F + ["--depth-qual", str(qd), "--fitted-depth-qual", str(qfd)], 37)}
        plans = {}
        for m, (extra, passes) in want.items():
            p = self.plan(*base, "--matrix", m, *extra)
            self.assertEqual(p["phase_limits"]["passes"], passes, m)
            self.assertLessEqual(p["phase_limits"]["wall_s"], gate.PHASES["predict"]["wall_s"])
            self.assertEqual(set(p["receipts"]), {"stock_qual"} | ({"fit_receipt"} if F[0] in extra else set())
                             | ({"depth_qual"} if str(qd) in extra else set()) | ({"fitted_depth_qual"} if str(qfd) in extra else set()))
            self.assertEqual(digest(p), digest(self.plan(*base, "--matrix", m, *extra)))
            plans[m] = p
        self.assertEqual(plans["stock"]["receipts"]["stock_qual"]["source_commit"], receipts.C016["commit"])
        self.assertNotIn("selector", plans["conventional"]["args"])
        self.assertEqual(plans["full"]["args"]["selector"], "field-v1")
        # inapplicable or missing receipts for the matrix are refused; neither fit nor depth gates the other
        self.refused(*base, "--matrix", "stock", *F)
        self.refused(*base, "--matrix", "conventional")
        self.refused(*base, "--matrix", "frozen", "--depth-qual", str(qd), "--selector", "field-v1", *F)
        self.refused(*base, "--matrix", "conventional", *F, "--selector", "field-v1")
        self.refused(*base, "--matrix", "full", *F, "--depth-qual", str(qd))
        self.refused(*base, "--matrix", "frozen", "--depth-qual", str(qfd))
        self.refused(*base[:-1], str(qd), "--matrix", "stock")
        self.refused("predict", "--input", str(inp), "--matrix", "conventional", "--stock-qual", str(qs),
                     "--fitted", fitted, "--fitted-sha256", "0" * 64, "--fit-receipt", str(fj))
        # the main schedule requires all six pages
        five = root / "five"
        five.mkdir()
        for pid in ids[:5]:
            (five / f"{pid}.png").write_bytes((inp / f"{pid}.png").read_bytes())
        (five / "pages.json").write_text(json.dumps({"pages": [{"id": p, "image": p + ".png"} for p in ids[:5]]}), encoding="utf8")
        self.refused("predict", "--input", str(five), "--stock-qual", str(qs), "--matrix", "stock")
        # one-page recheck bound to the primary plan and a freeze receipt
        prior = root / "prior-plan.json"
        prior.write_text(json.dumps(plans["full"], indent=1, sort_keys=True), encoding="utf8")
        freeze = root / "freeze.json"
        freeze.write_text(json.dumps({"stream_sha256": "a" * 64, "lines": 37, "rows": []}), encoding="utf8")
        R = ["recheck", "--input", str(inp), "--prior-plan", str(prior), "--prior-freeze", str(freeze)]
        rc = self.plan(*R, "--page", ids[0])
        self.assertEqual((rc["phase_limits"]["passes"], len(rc["schedule"])), (7, 6))
        self.assertEqual(rc["inputs"]["pages"], [plans["full"]["inputs"]["pages"][0]])
        self.assertEqual(rc["prior"]["prior_plan"]["plan_sha256"], digest(plans["full"]))
        self.assertEqual([a for _, _, a in rc["schedule"]][:2], ["stock", "stock"])
        self.assertEqual(self.plan(*R, "--page", ids[0], "--scope", "stock")["phase_limits"]["passes"], 3)
        self.refused(*R, "--page", ids[1])
        self.refused(*R, "--page", ids[0], "--matrix", "full")
        bad_freeze = root / "bad-freeze.json"
        bad_freeze.write_text(json.dumps({"lines": 0}), encoding="utf8")
        self.refused("recheck", "--input", str(inp), "--prior-plan", str(prior), "--prior-freeze", str(bad_freeze), "--page", ids[0])
        # qualify-fitted-depth binds the fit receipt and its frozen selection
        q = self.plan("qualify-fitted-depth", *F)
        self.assertEqual(q["receipts"]["fit_receipt"]["selected"]["sha256"], FITTED_SHA)

    def test_packet_ledger_and_primary_reserve(self):
        import gate
        root = Path(tempfile.mkdtemp(dir=PRIVATE / "scratch"))
        for name, phase, passes, wall, done in (("smoke-01", "smoke", 2, 108.4, True), ("qualify-stock-01", "qualify-stock", 9, 262.4, True),
                                                ("fit-01", "fit", 41, 1293.4, True)):
            d = root / name
            d.mkdir()
            (d / "plan.json").write_text(json.dumps({"phase": phase, "phase_limits": gate.PHASES[phase]}), encoding="utf8")
            (d / "worker.json").write_text(json.dumps({"status": "finished", "passes": passes}), encoding="utf8")
            (d / "supervisor.json").write_text(json.dumps({"elapsed_s": wall}), encoding="utf8")
        u = gate.packet_usage(root)
        self.assertEqual(u["passes"], 52)
        crashed = root / "qualify-depth-01"
        crashed.mkdir()
        (crashed / "plan.json").write_text(json.dumps({"phase": "qualify-depth", "phase_limits": gate.PHASES["qualify-depth"]}), encoding="utf8")
        u2 = gate.packet_usage(root)
        charged = {r["run"]: r["charged_cap"] for r in u2["runs"]}
        self.assertEqual((u2["passes"], charged["qualify-depth-01"], charged["fit-01"]), (62, True, False))
        qd = {"phase": "qualify-depth", "phase_limits": gate.PHASES["qualify-depth"]}
        self.assertTrue(gate.within_packet(qd, root)[0])
        for i in range(2, 6):                       # repeated depth attempts cannot eat the primary stock block
            d = root / f"qualify-depth-0{i}"
            d.mkdir()
            (d / "plan.json").write_text(json.dumps(qd), encoding="utf8")
        self.assertFalse(gate.within_packet(qd, root)[0])
        conv = {"phase": "predict", "phase_limits": {"passes": 13, "wall_s": gate.blind_wall(13, "predict")}}
        self.assertTrue(gate.within_packet(conv, root)[0])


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
