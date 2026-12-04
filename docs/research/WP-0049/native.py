"""WP-0049 device worker. Imported only inside an admitted child (gate.supervise); never by CPU checks.

Every free-running decode is the unmodified native model.infer(tok, prompt, image_file=[page],
return_dict=True, **Q0 kwargs, max_new_tokens, ngram_window). Arms differ only by what is installed
for the call and removed afterwards:
  stock      nothing installed (the original reader)
  sidecar    model.lm_head := HeadSidecar(base, A, B)   (theta0: B = 0; fitted: loaded checkpoint)
  duplicate  FinalBlockController(arm='duplicate') on layer 11 (+ a capturing head probe)
  repeat     FinalBlockController(arm='repeat') on layer 11 (+ a capturing head probe)
  observe    FinalBlockController(arm='observe') (qualification only)
"""
import contextlib
import datetime as dt
import json
import os
from pathlib import Path
import sys
import time

from common import (BASE, EOS_ID, FIELDS, FIXTURES, GIB, MAX_NEW_TOKENS, MODEL, NGRAM_WINDOW, PAGE_ID, PROMPT,
                    Q0, Q0_KWARGS, SOURCE_RECEIPT, UUID, canon, git, read_json, sha256_bytes, sha256_file,
                    write_new)
import depth
import gate
import scorer
import sidecar

SCHEMA = "wp49-raw/1"
ACTIVE_RUNTIME = {"torch/lib/cudart64_13.dll": "58c509047f9dd1879cf82c6d5375a95c02c7bd295ae6c8362c745c936e2afc31",
                  "torch/cuda/streams.py": "44762c1ec5b741b6430812e37fcc7364c6a5556834caa6ba2f15b1154fad699d"}


class Worker:
    def __init__(self, phase, plan_obj, out):
        self.phase, self.plan, self.out = phase, plan_obj, Path(out)
        self.t_start = time.monotonic()
        self.model = self.tok = self.torch = self.mod = None
        self.passes = 0
        self.rows = open(self.out / "raw.jsonl", "x", encoding="utf8")
        self.stream = open(self.out / "native.stream.log", "x", encoding="utf8")
        self.receipts = {}

    # --- provenance -----------------------------------------------------------------------------------
    def preflight(self):
        import importlib.metadata as md
        import importlib.util as util
        src = json.loads(git("show", f"{BASE}:{SOURCE_RECEIPT}"))
        bad = {n: md.version(n) for n, v in src["versions"]["verified_pinned_distributions"].items() if md.version(n) != v}
        if bad or util.find_spec("triton") is not None:
            raise RuntimeError(f"distribution drift {bad} or Triton present")
        site = Q0 / "venv/Lib/site-packages"
        for name, sha in {**src["versions"]["runtime_source_sha256"], **ACTIVE_RUNTIME}.items():
            if sha256_file(site / name) != sha:
                raise RuntimeError("runtime source: " + name)
        files = {}
        for name, item in src["files"].items():
            p = MODEL / name
            if sha256_file(p) != item["sha256"]:
                raise RuntimeError("model object: " + name)
            st = p.stat()
            files[name] = [st.st_size, st.st_mtime_ns]
        self.model_stat = files
        self.receipts["preflight"] = {"python": sys.version, "executable": sys.executable,
                                      "model_objects_verified": len(files), "pathext": os.environ.get("PATHEXT"),
                                      "hf_modules_cache": os.environ.get("HF_MODULES_CACHE")}

    def postflight(self):
        changed = [n for n, v in self.model_stat.items() if [(MODEL / n).stat().st_size, (MODEL / n).stat().st_mtime_ns] != v]
        if changed:
            raise RuntimeError(f"base model objects changed: {changed}")
        self.receipts["postflight"] = {"model_objects_unchanged": len(self.model_stat), "passes": self.passes}

    def load(self):
        """Lazy: called by the first phase step that needs the model. Cold load timed separately."""
        if self.model is not None:
            return
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.torch = torch
        if torch.cuda.device_count() != 1 or str(torch.cuda.get_device_properties(0).uuid).removeprefix("GPU-") != UUID[4:]:
            raise RuntimeError("visible CUDA device")
        props = torch.cuda.get_device_properties(0)
        torch.cuda.set_per_process_memory_fraction(gate.LIMITS["allocator_bytes"] / props.total_memory)
        free, total = torch.cuda.mem_get_info()
        if free < gate.LIMITS["device_free_initial"]:
            raise RuntimeError("initial device free")
        torch.manual_seed(49)
        t0 = time.perf_counter()
        self.tok = AutoTokenizer.from_pretrained(str(MODEL), local_files_only=True, trust_remote_code=True)
        self.model = AutoModel.from_pretrained(str(MODEL), local_files_only=True, trust_remote_code=True,
                                               use_safetensors=True, torch_dtype=torch.bfloat16).eval().cuda()
        torch.cuda.synchronize()
        load_s = time.perf_counter() - t0
        self.model.requires_grad_(False)
        self.mod = sys.modules[type(self.model).__module__]
        layers = self.model.model.layers
        last = layers[-1]
        if len(layers) != 12 or last.self_attn.layer_idx != 11 or getattr(last.self_attn, "indexer", None) is None:
            raise RuntimeError("unexpected decoder structure")
        if any(m.training for m in self.model.modules()) or any(getattr(m, "ep_size", 1) != 1 for m in self.model.modules()):
            raise RuntimeError("training mode or distributed experts")
        origins = {}
        package = type(self.model).__module__.rsplit(".", 1)[0]
        src = json.loads(git("show", f"{BASE}:{SOURCE_RECEIPT}"))
        for name, m in list(sys.modules.items()):
            if name.startswith(package + "."):
                f = Path(m.__file__).resolve()
                if not str(f).startswith(str(Path(os.environ["HF_MODULES_CACHE"]).resolve())) or \
                        sha256_file(f) != src["files"][f.name]["sha256"]:
                    raise RuntimeError("dynamic module origin: " + name)
                origins[name] = sha256_file(f)
        lm = self.model.lm_head.weight
        self.receipts["load"] = {
            "cold_load_s": load_s, "torch": torch.__version__, "cuda": torch.version.cuda,
            "device": props.name, "total_memory": props.total_memory, "free_before_load": free,
            "allocated_after_load": torch.cuda.memory_allocated(), "modules": origins,
            "lm_head": {"dtype": str(lm.dtype), "device": str(lm.device), "shape": list(lm.shape)},
            "layer11_param_dtype": str(next(last.parameters()).dtype), "layer11_device": str(next(last.parameters()).device),
            "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
            "tf32_matmul": torch.backends.cuda.matmul.allow_tf32, "cudnn_tf32": torch.backends.cudnn.allow_tf32,
            "grad_enabled_params": sum(p.requires_grad for p in self.model.parameters()),
            "tokenizer_class": type(self.tok).__name__, "eos": self.tok.eos_token_id}
        self.lm_sha = sidecar.tensor_sha(torch, lm)

    # --- calls ----------------------------------------------------------------------------------------
    def kwargs(self):
        return {**Q0_KWARGS, "max_new_tokens": MAX_NEW_TOKENS, "ngram_window": NGRAM_WINDOW}

    def bump(self):
        self.passes += 1
        if self.passes > gate.PHASES[self.phase]["passes"]:
            raise RuntimeError("page-pass budget exceeded")
        free, _ = self.torch.cuda.mem_get_info()
        if free < gate.LIMITS["device_free_during"]:
            raise RuntimeError("device free reserve")

    def decode_ids(self, ids):
        return self.tok.decode(ids, skip_special_tokens=False)

    def call(self, page, arm, ckpt, warm=True, selector=None, label=""):
        """One free-running page decode through the native infer(). Returns the JSONL row."""
        torch = self.torch
        self.bump()
        if arm not in ("stock", "duplicate", "repeat", "observe"):
            raise ValueError("arm")
        base = self.model.lm_head
        Head = sidecar.build(torch)
        probe = ctrl = None
        needs_ctrl = arm != "stock"
        if ckpt.get("A") is not None:                     # theta0-sidecar or fitted head
            probe = Head(base, ckpt["A"], ckpt["B"], capture=needs_ctrl)
        elif needs_ctrl:                                  # theta0 with a pure capturing probe
            probe = Head(base, capture=True)
        if needs_ctrl:
            ctrl = depth.FinalBlockController(torch, self.model, self.decode_ids, arm, selector, probe=probe,
                                              norm=self.model.model.norm)
        row = {"schema": SCHEMA, "phase": self.phase, "label": label, "page_id": page["id"], "image": page["image"],
               "image_sha256": page["sha256"], "image_size": list(page["img"].size), "arm": arm,
               "checkpoint": ckpt["name"], "checkpoint_sha256": ckpt.get("sha256"), "selector": selector,
               "call_index": self.passes, "warm": warm, "kwargs": self.kwargs()}
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        try:
            if probe is not None:
                self.model.lm_head = probe
            if ctrl is not None:
                ctrl.install()
            with contextlib.redirect_stdout(self.stream):
                res = self.model.infer(self.tok, prompt=PROMPT, image_file=[page["img"]], return_dict=True, **self.kwargs())
            torch.cuda.synchronize()
            row.update(status="ok" if res["finish_reason"] == "stop" else "length", error=None,
                       finish_reason=res["finish_reason"], raw_text=res["text"], token_ids=res["token_ids"],
                       n_tokens=len(res["token_ids"]), prompt_tokens=len(res["prompt_token_ids"]),
                       prompt_sha256=sha256_bytes(canon(res["prompt_token_ids"])), expected_pages=res["expected_pages"],
                       num_pages_out=res["num_pages_out"], native_time_s=res["time"], native_prefill_s=res["prefill_time"])
            if ctrl is not None:
                ctrl.finish(res["token_ids"], res["finish_reason"])
        except Exception as exc:
            torch.cuda.synchronize()
            row.update(status="error", error=repr(exc)[:500], finish_reason=None, raw_text=None, token_ids=None, n_tokens=None)
        finally:
            if ctrl is not None:
                ctrl.remove()
            self.model.lm_head = base
            self.stream.flush()
        row["wall_s"] = time.perf_counter() - t0
        row["peak_allocated_bytes"] = torch.cuda.max_memory_allocated()
        row["peak_reserved_bytes"] = torch.cuda.max_memory_reserved()
        row["device_free_after"] = torch.cuda.mem_get_info()[0]
        n = row.get("n_tokens")
        row["model_forward_calls"] = None if n is None else 1 + n          # native loop: prefill + one per appended token
        if ctrl is None:
            row["final_block_calls"], row["final_block_basis"] = row["model_forward_calls"], "derived from native loop source"
        else:
            s = ctrl.summary()
            row.update(final_block_calls=s["final_block_calls"], final_block_basis="counted by controller", depth=s)
        if row["peak_reserved_bytes"] > gate.LIMITS["allocator_bytes"]:
            raise RuntimeError("allocator high-water above ceiling")
        self.rows.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
        self.rows.flush()
        return row

    def tf_pass(self, page, target_ids):
        """Teacher-forced native decode along target_ids (last = EOS): the exact _uocr_generate prefill/decode
        sequence with forced tokens. Returns post-norm features h_t (predicting target_ids[t]) and, per
        step, (raw argmax, guarded argmax) of the installed head."""
        torch, mod, model = self.torch, self.mod, self.model
        from transformers.cache_utils import DynamicCache
        self.bump()
        prompt = "<PAGE><image>" + PROMPT
        input_ids, imgs, seq_mask, spatial = mod._uocr_build_inputs(
            self.tok, prompt, [page["img"]], crop_mode=False, base_size=Q0_KWARGS["base_size"],
            image_size=Q0_KWARGS["image_size"], max_crops=Q0_KWARGS["max_crops"])
        device = model.lm_head.weight.device
        ids = input_ids.unsqueeze(0).to(device)
        expected = input_ids.tolist().count(PAGE_ID)
        kw = dict(images=[(imgs[0].to(device), imgs[1].to(device), spatial)],
                  images_seq_mask=seq_mask.unsqueeze(0).to(device), images_spatial_crop=spatial)
        cfg = model.config
        saved = (getattr(cfg, "_ring_window", None), getattr(cfg, "sliding_window", None))
        cfg._ring_window = None
        cfg.sliding_window = None
        state = mod.configure_dash_inference(model.model, True, topm=Q0_KWARGS["dash_topm"])
        feats, steps, gen, gst = [], [], [], {"marker_cum": 0, "scanned": 0, "page_len": 0}
        t0 = time.perf_counter()
        try:
            with torch.no_grad():
                cache = DynamicCache()
                S = ids.shape[1]
                out = model.model(input_ids=ids, past_key_values=cache, use_cache=True,
                                  position_ids=torch.arange(S, device=device)[None], return_dict=True, **kw)
                h = out.last_hidden_state[:, -1:]
                for t, y in enumerate(target_ids):
                    feats.append(h[0, -1].clone())
                    logits = model.lm_head(h).float()[0, -1]
                    raw = int(torch.argmax(logits))
                    logits = mod._uocr_no_repeat_ngram(logits, gen, Q0_KWARGS["no_repeat_ngram_size"], NGRAM_WINDOW, set())
                    logits = mod._uocr_page_count_guard(logits, gen, expected, PAGE_ID, EOS_ID, Q0_KWARGS["max_page_tokens"], gst)
                    steps.append((raw, int(torch.argmax(logits))))
                    if y == EOS_ID or t == len(target_ids) - 1:
                        break
                    gen.append(int(y))
                    pos = S + len(gen) - 1
                    out = model.model(input_ids=torch.tensor([[int(y)]], device=device), past_key_values=cache,
                                      use_cache=True, position_ids=torch.tensor([[pos]], device=device), return_dict=True)
                    h = out.last_hidden_state
        finally:
            mod.configure_dash_inference(model.model, False, state=state)
            cfg._ring_window, cfg.sliding_window = saved
        torch.cuda.synchronize()
        return torch.stack(feats), steps, {"prompt_tokens": int(ids.shape[1]), "tf_s": time.perf_counter() - t0}

    def write(self, name, obj):
        write_new(self.out / name, obj)

    def close(self):
        self.rows.close()
        self.stream.close()


# --- inputs -----------------------------------------------------------------------------------------------
def load_pages(input_dir, ids=None):
    """Blind interface: input_dir/pages.json = {"pages":[{"id","image"}]}; image is a PNG basename."""
    from PIL import Image
    input_dir = Path(input_dir)
    spec = read_json(input_dir / "pages.json")
    pages = []
    for p in spec["pages"]:
        if ids is not None and p["id"] not in ids:
            continue
        name = p["image"]
        if Path(name).name != name or not name.lower().endswith(".png"):
            raise ValueError("image must be a PNG basename")
        data = (input_dir / name).read_bytes()
        img = Image.open(input_dir / name)
        img.load()
        pages.append({"id": p["id"], "image": name, "sha256": sha256_bytes(data), "img": img.convert("RGB")})
    if ids is not None and [p["id"] for p in pages] != list(ids):
        raise ValueError("requested pages missing or out of order")
    return pages


def fixture_page(page_id):
    split = "train" if page_id.startswith("T") else "val"
    return load_pages(FIXTURES / split, [page_id])[0]


def fixture_target(page_id, manifest):
    tgt = read_json(FIXTURES / "targets" / (page_id + ".json"))
    row = next(r for r in manifest["pages"] if r["page_id"] == page_id)
    if sha256_bytes(canon(tgt)) != row["target_sha256"]:
        raise RuntimeError("target commitment " + page_id)
    return tgt


THETA0 = {"name": "theta0-stock", "sha256": None}


# --- phases -----------------------------------------------------------------------------------------------
QUAL_PAGES, WARM_PAGE, FIT_WARM_PAGE = ("T1-p0", "T3-p0"), "T2-p0", "T4-p0"


def qualify_stock(w):
    w.load()
    torch = w.torch
    pages = [fixture_page(i) for i in QUAL_PAGES]
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    first = [w.call(p, "stock", THETA0, label="S1") for p in pages]
    second = [w.call(p, "stock", THETA0, label="S2") for p in pages]
    A0, B0 = sidecar.init_params(torch, w.model.lm_head.weight.shape[1], w.model.lm_head.weight.shape[0], "cuda")
    z = {"name": "theta0-sidecar", "sha256": None, "A": A0, "B": B0}
    side = [w.call(p, "stock", z, label="Z") for p in pages]
    Head = sidecar.build(torch)
    gates = {"G1_stock_repeatable": all(a["token_ids"] == b["token_ids"] and a["status"] == "ok" for a, b in zip(first, second)),
             "G2_theta0_sidecar_output_equal": all(a["token_ids"] == c["token_ids"] for a, c in zip(first, side))}
    replay = []
    for p, ref in zip(pages, first):
        target = list(ref["token_ids"]) + ([EOS_ID] if ref["finish_reason"] == "stop" else [])
        feats, steps, info = w.tf_pass(p, target)
        with torch.no_grad():
            head0 = Head(w.model.lm_head, A0, B0)
            stock_logits = w.model.lm_head(feats).float()
            same = bool(torch.equal(stock_logits, head0(feats)))
        replay.append({"page": p["id"], "steps": len(steps), "guarded_match": sum(g == y for (_, g), y in zip(steps, target)),
                       "raw_match": sum(r == y for (r, _), y in zip(steps, target)), "theta0_logits_equal": same, **info})
    gates["G3_tf_replay_exact"] = all(r["guarded_match"] == r["steps"] == len(f["token_ids"]) + 1 for r, f in zip(replay, first))
    gates["G4_theta0_logits_identical"] = all(r["theta0_logits_equal"] for r in replay)
    w.write("qualify-stock.json", {"gates": gates, "replay": replay, "lm_head_sha256": w.lm_sha,
                                   "A0_sha256": sidecar.tensor_sha(torch, A0)})
    return gates


def qualify_depth(w):
    w.load()
    pages = [fixture_page(i) for i in QUAL_PAGES]
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    pure = [w.call(p, "stock", THETA0, label="P") for p in pages]
    obs = [w.call(p, "observe", THETA0, selector="field-v1", label="O") for p in pages]
    dup = [w.call(p, "duplicate", THETA0, selector="field-v1", label="D") for p in pages]
    rep = [w.call(p, "repeat", THETA0, selector="field-v1", label="R") for p in pages]
    dfix = w.call(pages[0], "duplicate", THETA0, selector="fixed-1-2", label="Dfixed")

    def committed(row):
        return {r["k"]: r["committed"] for r in row["depth"]["selected"]}

    gates = {
        "D0_observer_neutral": all(o["token_ids"] == p["token_ids"] for o, p in zip(obs, pure)),
        "D1_duplicate_whole_output": all(d["token_ids"] == p["token_ids"] and d["raw_text"] == p["raw_text"]
                                         and d["finish_reason"] == p["finish_reason"] for d, p in zip(dup, pure))
        and dfix["token_ids"] == pure[0]["token_ids"],
        "D2_committed_state_matched": all(committed(d) == committed(o) and len(committed(d)) > 0 for d, o in zip(dup, obs)),
        "D3_branch_equal": all(d["depth"]["branch_equal_all"] for d in dup + [dfix]),
        "D4_one_entry_alias_calls": all(r["depth"]["one_entry_per_position"] and r["depth"]["alias_restored_all"]
                                        and r["depth"]["calls_identity"] for r in dup + rep + [dfix]),
        "D5_selector_fired": all(r["depth"]["n_selected"] > 0 for r in dup + rep),
        "D6_deciding_win_is_chosen": all(s.get("deciding", {}).get("win_is_chosen", False)
                                         for r in dup + rep + [dfix] for s in r["depth"]["selected"]),
    }
    w.write("qualify-depth.json", {"gates": gates,
                                   "repeat_changed_output": [r["token_ids"] != p["token_ids"] for r, p in zip(rep, pure)],
                                   "n_selected": {r["label"] + ":" + r["page_id"]: r["depth"]["n_selected"] for r in dup + rep + [dfix]}})
    return gates


def fit(w):
    w.load()
    torch = w.torch
    manifest = read_json(FIXTURES / "manifest.json")
    if sha256_file(FIXTURES / "manifest.json") != w.plan["inputs"]["manifest_sha256"]:
        raise RuntimeError("fixture manifest commitment")
    docs, val_docs, tf = [], [], []
    for row in manifest["pages"]:
        tgt = fixture_target(row["page_id"], manifest)
        truth = read_json(FIXTURES / "truth" / (row["page_id"] + ".json"))
        if w.tok.encode(truth["transcript"], add_special_tokens=False) + [EOS_ID] != tgt["ids"]:
            raise RuntimeError("native tokenizer disagrees with target ids " + row["page_id"])
        page = fixture_page(row["page_id"])
        feats, steps, info = w.tf_pass(page, tgt["ids"])
        if feats.shape[0] != len(tgt["ids"]):
            raise RuntimeError("teacher-forced length")
        y = torch.tensor(tgt["ids"], device=feats.device)
        wt = torch.tensor(tgt["weights"], dtype=torch.float32, device=feats.device)
        d = {"family": row["family"], "page": row["page_id"], "h": feats, "y": y, "w": wt}
        (docs if row["split"] == "train" else val_docs).append(d)
        kinds = tgt["kinds"]
        tf.append({"page": row["page_id"], "split": row["split"], "n": len(steps), **info,
                   **{f"guarded_match_{k}": sum(g == t for (_, g), t, kk in zip(steps, tgt["ids"], kinds) if kk == k)
                      for k in ("field", "box", "other", "eos")},
                   **{f"n_{k}": kinds.count(k) for k in ("field", "box", "other", "eos")}})
    if len(docs) > 16 or len(val_docs) > 6:
        raise RuntimeError("split ceilings")
    Head = sidecar.build(torch)
    base = w.model.lm_head
    lm_before = sidecar.tensor_sha(torch, base.weight)
    ckpts = {}

    def on_ckpt(k, A, B):
        path = w.out / f"sidecar-{k:04d}.safetensors"
        sha = sidecar.save(torch, path, A, B, {"recipe": sidecar.RECIPE["schema"], "k": k, "lm_head_sha256": w.lm_sha})
        ckpts[k] = {"name": f"fitted-k{k}", "path": str(path), "sha256": sha, "A_sha256": sidecar.tensor_sha(torch, A),
                    "B_sha256": sidecar.tensor_sha(torch, B)}

    t0 = time.perf_counter()
    torch.cuda.reset_peak_memory_stats()
    with torch.enable_grad():
        receipts = sidecar.fit(torch, base, docs, "cuda", on_ckpt)
    torch.cuda.synchronize()
    train_s, train_peak = time.perf_counter() - t0, torch.cuda.max_memory_allocated()
    lm_after = sidecar.tensor_sha(torch, base.weight)
    checks = {"lm_head_unchanged": lm_before == lm_after == w.lm_sha,
              "base_params_no_grad": not any(p.requires_grad or p.grad is not None for p in w.model.parameters())}
    A0, B0 = sidecar.init_params(torch, base.weight.shape[1], base.weight.shape[0], "cuda")
    vloss = {}
    with torch.no_grad():
        h = val_docs[0]["h"]
        checks["theta0_logits_identical"] = bool(torch.equal(base(h).float(), Head(base, A0, B0)(h)))
        vloss["theta0"] = sum(float(sidecar.doc_loss(torch, Head(base, A0, B0), d["h"], d["y"], d["w"])) for d in val_docs) / len(val_docs)
        for k, c in ckpts.items():
            A, B = sidecar.load(torch, c["path"], c["sha256"], "cuda")
            c["reload_equal"] = sidecar.tensor_sha(torch, A) == c["A_sha256"] and sidecar.tensor_sha(torch, B) == c["B_sha256"]
            delta = Head(base, A, B)(h) - base(h).float()
            c["val_logit_delta_absmax"] = float(delta.abs().max())
            c["val_argmax_changed"] = int((Head(base, A, B)(h).argmax(-1) != base(h).float().argmax(-1)).sum())
            vloss[f"k{k}"] = sum(float(sidecar.doc_loss(torch, Head(base, A, B), d["h"], d["y"], d["w"])) for d in val_docs) / len(val_docs)
            c["A"], c["B"] = A, B
    checks["positive_gradient_update1"] = receipts["updates"][0]["grad_norm_B"] > 0
    checks["retained_change"] = all(c["val_logit_delta_absmax"] > 0 for c in ckpts.values())
    checks["reload_checksums"] = all(c["reload_equal"] for c in ckpts.values())
    # Validation free running (selector input).
    w.call(fixture_page(FIT_WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    val_pages = [fixture_page(d["page"]) for d in val_docs]
    arms = [THETA0] + [ckpts[k] for k in sorted(ckpts)]
    rows = {a["name"]: [w.call(p, "stock", a, label="V") for p in val_pages] for a in arms}
    truth = {d["page"]: read_json(FIXTURES / "truth" / (d["page"] + ".json")) for d in val_docs}
    fam = {p: t["family"] for p, t in truth.items()}
    outcomes = {name: {(r["page_id"], f): o for r in rs for f, o in scorer.field_outcomes(r, {x: truth[r["page_id"]]["fields"][x]["value"] for x in FIELDS}).items()}
                for name, rs in rows.items()}

    def eq_family_rate(o):
        per = {}
        for (p, f), v in o.items():
            per.setdefault(fam[p], []).append(v["code"] == "C")
        return sum(sum(v) / len(v) for v in per.values()) / len(per)

    rates = {name: eq_family_rate(o) for name, o in outcomes.items()}
    best = min(sorted(ckpts), key=lambda k: (-rates[f"fitted-k{k}"], k))
    sel = ckpts[best]
    result = {"tf": tf, "training": receipts, "train_s": train_s, "train_peak_allocated": train_peak, "checks": checks,
              "val_tf_loss": vloss, "val_rates": rates,
              "val_paired_vs_theta0": {n: scorer.paired(outcomes["theta0-stock"], o, fam) for n, o in outcomes.items() if n != "theta0-stock"},
              "checkpoints": {k: {x: c[x] for x in c if x not in ("A", "B")} for k, c in ckpts.items()},
              "selected": {"k": best, "path": sel["path"], "sha256": sel["sha256"], "rule": sidecar.RECIPE["selector"]},
              "recipe": sidecar.RECIPE}
    w.write("fit.json", result)
    return checks


def predict(w):
    w.load()
    torch = w.torch
    args = w.plan["args"]
    pages = load_pages(args["input"])
    if [{"id": p["id"], "sha256": p["sha256"]} for p in pages] != w.plan["inputs"]["pages"]:
        raise RuntimeError("blind input commitment")
    A, B = sidecar.load(torch, args["fitted"], args["fitted_sha256"], "cuda")
    fitted = {"name": "fitted", "sha256": args["fitted_sha256"], "A": A, "B": B}
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    schedule = [(THETA0, "stock"), (THETA0, "duplicate"), (THETA0, "repeat"),
                (fitted, "stock"), (fitted, "duplicate"), (fitted, "repeat")]
    rows = []
    for p in pages:
        for ck, arm in schedule:
            rows.append(w.call(p, arm, ck, selector=None if arm == "stock" else args["selector"], label="H"))
    parity = {}
    for p in pages:
        get = lambda c, a: next(r for r in rows if r["page_id"] == p["id"] and r["checkpoint"] == c and r["arm"] == a)
        for c in ("theta0-stock", "fitted"):
            d, base_row = get(c, "duplicate"), get(c, "stock")
            parity[f"{p['id']}:{c}"] = {"whole_output": d["token_ids"] == base_row["token_ids"] and d["status"] == base_row["status"],
                                        "branch_equal_all": d.get("depth", {}).get("branch_equal_all")}
    w.write("predict.json", {"parity": parity, "rows": len(rows),
                             "duplicate_parity_all": all(v["whole_output"] and v["branch_equal_all"] for v in parity.values())})
    return parity


PHASE_FN = {"qualify-stock": qualify_stock, "qualify-depth": qualify_depth, "fit": fit, "predict": predict}


def main(phase, plan_obj, out):
    import psutil
    msg = json.loads(sys.stdin.readline())
    rel = gate.admit(phase, plan_obj)
    if msg.get("lease") != rel["lease_id"] or msg.get("parent") not in {p.pid for p in psutil.Process().parents()}:
        raise RuntimeError("supervised child handshake")
    if os.environ.get("CUDA_VISIBLE_DEVICES") != UUID or os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("child environment")
    w = Worker(phase, plan_obj, out)
    status = "error"
    try:
        w.preflight()
        result = PHASE_FN[phase](w)
        w.postflight()
        status = "finished"
    finally:
        w.receipts.update(status=status, passes=w.passes, end_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                          active_s=time.monotonic() - w.t_start)
        w.close()
        write_new(Path(out) / "worker.json", w.receipts)
    return result
