"""WP-0049 device worker. Imported only inside an admitted child (gate.supervise); CPU checks import it only
for its pure gate functions (no torch import at module level).

Every free-running decode is the unmodified native model.infer(tok, prompt, image_file=[page],
return_dict=True, **Q0 kwargs, max_new_tokens, ngram_window). Arms differ only by what is installed for the
call and removed afterwards:
  stock      nothing installed at theta0 (the original reader); model.lm_head := fitted sidecar at 'fitted'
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

from common import (BASE, EOS_ID, FIELDS, FIXTURES, MAX_NEW_TOKENS, MODEL, NGRAM_WINDOW, PAGE_ID, PROMPT, Q0,
                    Q0_KWARGS, SOURCE_RECEIPT, UUID, VENV_PYTHON, canon, git, read_json, sha256_bytes, sha256_file,
                    write_new)
import depth
import gate
import scorer
import sidecar

SCHEMA = "wp49-raw/1"
ACTIVE_RUNTIME = {"torch/lib/cudart64_13.dll": "58c509047f9dd1879cf82c6d5375a95c02c7bd295ae6c8362c745c936e2afc31",
                  "torch/cuda/streams.py": "44762c1ec5b741b6430812e37fcc7364c6a5556834caa6ba2f15b1154fad699d"}
QUAL_PAGES, WARM_PAGE, FIT_WARM_PAGE, SMOKE_PAGE = ("T1-p0", "T3-p0"), "T2-p0", "T4-p0", "T1-p0"
THETA0 = {"name": "theta0-stock", "sha256": None}
# Predeclared blind matrices. Each may run only when its required qualification receipts pass (cli.plan).
MATRICES = {
    "stock": [("theta0", "stock")],
    "frozen": [("theta0", "stock"), ("theta0", "duplicate"), ("theta0", "repeat")],
    "conventional": [("theta0", "stock"), ("fitted", "stock")],
    "fit-and-frozen-depth": [("theta0", "stock"), ("theta0", "duplicate"), ("theta0", "repeat"), ("fitted", "stock")],
    "full": [("theta0", "stock"), ("theta0", "duplicate"), ("theta0", "repeat"),
             ("fitted", "stock"), ("fitted", "duplicate"), ("fitted", "repeat")],
}
MATRIX_RECEIPTS = {"stock": {"stock_qual"}, "frozen": {"stock_qual", "depth_qual"},
                   "conventional": {"stock_qual", "fit_receipt"},
                   "fit-and-frozen-depth": {"stock_qual", "depth_qual", "fit_receipt"},
                   "full": {"stock_qual", "depth_qual", "fit_receipt", "fitted_depth_qual"}}
MAX_BLIND_PAGES = 6


# --- pure gate evaluation (CPU-testable) ------------------------------------------------------------------
def ok_stop(r):
    return r.get("status") == "ok" and r.get("finish_reason") == "stop" and r.get("token_ids") is not None


def stock_gates(first, second, side, replay, eos):
    """replay[i]: {steps:[[raw, guarded], ...], target:[...], error} for the teacher-forced replay of first[i].
    G3 requires an observed native stop on the reference, a replay of every emitted token plus the terminal
    step, guarded winners equal to the targets everywhere, and a terminal guarded winner equal to the
    tokenizer's observed EOS id. Raw (pre-guard) agreement is reported, not gated."""
    g = {"G1_stock_repeatable": bool(first) and all(ok_stop(a) and ok_stop(b) and a["token_ids"] == b["token_ids"]
                                                    for a, b in zip(first, second)),
         "G2_theta0_sidecar_output_equal": bool(first) and all(ok_stop(a) and ok_stop(c) and a["token_ids"] == c["token_ids"]
                                                               for a, c in zip(first, side))}
    g3, detail = bool(first), []
    for ref, r in zip(first, replay):
        steps = r.get("steps") or []
        target = r.get("target") or []
        n = len(ref["token_ids"] or []) if ref.get("token_ids") is not None else None
        good = (ok_stop(ref) and r.get("error") is None and n is not None and len(steps) == n + 1 == len(target)
                and target[-1] == eos and target[:-1] == ref["token_ids"]
                and all(s[1] == t for s, t in zip(steps, target)) and steps[-1][1] == eos)
        detail.append({"page": r.get("page"), "pass": good, "steps": len(steps), "emitted": n,
                       "guarded_match": sum(s[1] == t for s, t in zip(steps, target)),
                       "raw_match": sum(s[0] == t for s, t in zip(steps, target)),
                       "terminal_guarded_win": steps[-1][1] if steps else None, "eos_observed": eos,
                       "error": r.get("error")})
        g3 = g3 and good
    g["G3_tf_replay_exact_observed_eos"] = g3
    g["G4_theta0_logits_identical"] = bool(replay) and all(r.get("theta0_logits_equal") is True for r in replay)
    return g, detail


def committed_map(row):
    return {r["k"]: r["committed"] for r in (row.get("depth") or {}).get("selected", [])}


def depth_gates(pure, obs, dup, rep, extra_dup=()):
    same = lambda a, b: ok_stop(a) and ok_stop(b) and a["token_ids"] == b["token_ids"] and \
        a.get("raw_text") == b.get("raw_text") and a["finish_reason"] == b["finish_reason"]
    dups = list(dup) + list(extra_dup)
    d = lambda r: r.get("depth") or {}
    return {
        "D0_observer_neutral": bool(pure) and all(same(o, p) for o, p in zip(obs, pure)),
        "D1_duplicate_whole_output": bool(pure) and all(same(x, p) for x, p in zip(dup, pure))
        and all(same(x, pure[0]) for x in extra_dup),
        "D2_committed_state_vs_observed_stock": bool(dup) and all(committed_map(x) == committed_map(o) and committed_map(x)
                                                                 for x, o in zip(dup, obs)),
        "D3_branch_equal": bool(dups) and all(d(x).get("branch_equal_all") is True for x in dups),
        "D4_one_entry_alias_calls_no_rollback": bool(dups) and all(
            d(x).get("one_entry_per_position") and d(x).get("alias_restored_all") and d(x).get("calls_identity")
            and d(x).get("rollbacks") == 0 for x in dups)
        and all(d(x).get("one_entry_per_position") and d(x).get("alias_restored_all") and d(x).get("calls_identity")
                for x in rep),
        "D5_selector_fired": bool(dup) and all((d(x).get("n_selected") or 0) > 0 for x in list(dup) + list(rep)),
        "D6_deciding_win_is_chosen": bool(dups) and all(s.get("deciding", {}).get("win_is_chosen") is True
                                                        for x in dups + list(rep) for s in d(x).get("selected", [])),
    }


def parity_summary(rows):
    """Held-out parity per (page, checkpoint), keeping four kinds of evidence apart:
    whole_output (measured: ids, text, stop of duplicate vs stock), duplicate_branch_equal (measured: branch-0
    stock call vs committed branch at each selected step), committed_vs_stock_selected (NOT observed held-out;
    measured on development by qualify-*-depth D2) and the operator facts (rollbacks, zero selections)."""
    out = {}
    keys = sorted({(r["page_id"], r["checkpoint"]) for r in rows})
    for page, ck in keys:
        get = lambda arm: next((r for r in rows if r["page_id"] == page and r["checkpoint"] == ck and r["arm"] == arm), None)
        st, du, re_ = get("stock"), get("duplicate"), get("repeat")
        if du is None and re_ is None:
            continue
        dd, rd = (du or {}).get("depth") or {}, (re_ or {}).get("depth") or {}
        out[f"{page}|{ck}"] = {
            "whole_output": None if du is None else bool(st and ok_stop(st) and ok_stop(du) and du["token_ids"] == st["token_ids"]
                                                         and du.get("raw_text") == st.get("raw_text")),
            "duplicate_branch_equal": dd.get("branch_equal_all"),
            "committed_vs_stock_selected": "not observed held-out (development D2 only)",
            "duplicate_rollbacks": dd.get("rollbacks"), "duplicate_n_selected": dd.get("n_selected"),
            "repeat_rollbacks": rd.get("rollbacks"), "repeat_n_selected": rd.get("n_selected"),
            "repeat_zero_selected": None if re_ is None else rd.get("n_selected") == 0,
            "repeat_status": None if re_ is None else re_.get("status")}
    by_ck = {}
    for key, v in out.items():
        ck = key.split("|")[1]
        ok = v["whole_output"] is True and v["duplicate_branch_equal"] is True and v["duplicate_rollbacks"] == 0
        by_ck[ck] = by_ck.get(ck, True) and ok
    return {"pages": out, "repeat_interpretable": by_ck}


# --- worker -----------------------------------------------------------------------------------------------
def self_identity():
    """Actual inner process identity, written before any heavy work (read by the supervisor)."""
    import psutil
    me = psutil.Process()
    par = me.parent()
    gp = par.parent() if par else None
    interp = gate.base_interpreter()
    exe = gate.norm_path(me.exe())
    rel = ("launcher-parent" if exe == gate.norm_path(interp["path"]) and par and gate.norm_path(par.exe()) == gate.norm_path(VENV_PYTHON)
           else "direct-venv" if exe == gate.norm_path(VENV_PYTHON) else "unrecognised")
    return {"pid": me.pid, "ppid": me.ppid(), "exe": me.exe(), "create_time": me.create_time(),
            "sys_executable": sys.executable, "sys_base_executable": getattr(sys, "_base_executable", None),
            "prefix": sys.prefix, "base_prefix": sys.base_prefix, "version": sys.version, "cwd": os.getcwd(),
            "parent": None if par is None else {"pid": par.pid, "exe": par.exe(), "ppid": par.ppid()},
            "grandparent_pid": None if gp is None else gp.pid, "venv_relation": rel,
            "env": {k: os.environ.get(k) for k in ("PATHEXT", "PATH", "CUDA_VISIBLE_DEVICES", "CUDA_DEVICE_ORDER",
                                                   "HF_HOME", "HF_MODULES_CACHE", "HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE",
                                                   "PYTHONHASHSEED", "TEMP", "CUBLAS_WORKSPACE_CONFIG", "OMP_NUM_THREADS",
                                                   "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "TOKENIZERS_PARALLELISM")},
            "interpreter": interp}


class Worker:
    def __init__(self, phase, plan_obj, out):
        self.phase, self.plan, self.out = phase, plan_obj, Path(out)
        self.t_start = time.monotonic()
        self.model = self.tok = self.torch = self.mod = None
        self.passes = 0
        self.rows = open(self.out / "raw.jsonl", "x", encoding="utf8")
        self.stream = open(self.out / "native.stream.log", "x", encoding="utf8")
        self.receipts = {}
        self.src = json.loads(git("show", f"{BASE}:{SOURCE_RECEIPT}"))

    # --- provenance -----------------------------------------------------------------------------------
    def preflight(self, weights=True):
        import importlib.metadata as md
        import importlib.util as util
        src = self.src
        bad = {n: md.version(n) for n, v in src["versions"]["verified_pinned_distributions"].items() if md.version(n) != v}
        if bad or util.find_spec("triton") is not None:
            raise RuntimeError(f"distribution drift {bad} or Triton present")
        site = Q0 / "venv/Lib/site-packages"
        for name, sha in {**src["versions"]["runtime_source_sha256"], **ACTIVE_RUNTIME}.items():
            if sha256_file(site / name) != sha:
                raise RuntimeError("runtime source: " + name)
        if sha256_file(sys._base_executable if hasattr(sys, "_base_executable") else sys.executable) != src["python_sha256"]:
            raise RuntimeError("base interpreter hash")
        files = {}
        for name, item in src["files"].items():
            p = MODEL / name
            st = p.stat()
            if st.st_size != item["bytes"]:
                raise RuntimeError("model object size: " + name)
            if (weights or not name.endswith(".safetensors")) and sha256_file(p) != item["sha256"]:
                raise RuntimeError("model object: " + name)
            files[name] = [st.st_size, st.st_mtime_ns]
        self.model_stat = files
        self.receipts["preflight"] = {"model_objects": len(files), "weights_hashed_before_load": weights}

    def verify_weights_after(self):
        for name, item in self.src["files"].items():
            if name.endswith(".safetensors") and sha256_file(MODEL / name) != item["sha256"]:
                raise RuntimeError("model object after measurement: " + name)
        self.receipts["weights_hashed_after_measurement"] = True

    def postflight(self):
        changed = [n for n, v in self.model_stat.items() if [(MODEL / n).stat().st_size, (MODEL / n).stat().st_mtime_ns] != v]
        if changed:
            raise RuntimeError(f"base model objects changed: {changed}")
        self.receipts["postflight"] = {"model_objects_unchanged": len(self.model_stat), "passes": self.passes}

    def load(self):
        """Lazy: called by the first step that needs the model. Cold load timed separately."""
        if self.model is not None:
            return
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.torch = torch
        props = torch.cuda.get_device_properties(0)
        if torch.cuda.device_count() != 1 or str(props.uuid).removeprefix("GPU-") != UUID[4:]:
            raise RuntimeError("visible CUDA device")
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
        self.eos = int(self.tok.eos_token_id)
        if self.eos != EOS_ID:
            raise RuntimeError("observed tokenizer EOS differs from the targets' EOS")
        self.mod = sys.modules[type(self.model).__module__]
        layers = self.model.model.layers
        last = layers[-1]
        if len(layers) != 12 or last.self_attn.layer_idx != 11 or getattr(last.self_attn, "indexer", None) is None:
            raise RuntimeError("unexpected decoder structure")
        if any(m.training for m in self.model.modules()) or any(getattr(m, "ep_size", 1) != 1 for m in self.model.modules()):
            raise RuntimeError("training mode or distributed experts")
        origins = {}
        package = type(self.model).__module__.rsplit(".", 1)[0]
        for name, m in list(sys.modules.items()):
            if name.startswith(package + "."):
                f = Path(m.__file__).resolve()
                if not str(f).startswith(str(Path(os.environ["HF_MODULES_CACHE"]).resolve())) or \
                        sha256_file(f) != self.src["files"][f.name]["sha256"]:
                    raise RuntimeError("dynamic module origin: " + name)
                origins[name] = sha256_file(f)
        lm = self.model.lm_head.weight
        self.receipts["load"] = {
            "cold_load_s": load_s, "torch": torch.__version__, "cuda": torch.version.cuda,
            "device": {"name": props.name, "uuid": str(props.uuid), "total_memory": props.total_memory,
                       "capability": [props.major, props.minor], "index": torch.cuda.current_device()},
            "free_before_load": free, "allocated_after_load": torch.cuda.memory_allocated(), "modules": origins,
            "lm_head": {"dtype": str(lm.dtype), "device": str(lm.device), "shape": list(lm.shape)},
            "layer11_param_dtype": str(next(last.parameters()).dtype), "layer11_device": str(next(last.parameters()).device),
            "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
            "tf32_matmul": torch.backends.cuda.matmul.allow_tf32, "cudnn_tf32": torch.backends.cudnn.allow_tf32,
            "grad_enabled_params": sum(p.requires_grad for p in self.model.parameters()),
            "tokenizer_class": type(self.tok).__name__, "eos_observed": self.eos}
        self.lm_sha = sidecar.tensor_sha(torch, lm)

    # --- calls ----------------------------------------------------------------------------------------
    def kwargs(self):
        return {**Q0_KWARGS, "max_new_tokens": MAX_NEW_TOKENS, "ngram_window": NGRAM_WINDOW}

    def bump(self):
        self.passes += 1
        if self.passes > self.plan["phase_limits"]["passes"]:
            raise RuntimeError("page-pass budget exceeded")
        free, _ = self.torch.cuda.mem_get_info()
        if free < gate.LIMITS["device_free_during"]:
            raise RuntimeError("device free reserve")

    def decode_ids(self, ids):
        return self.tok.decode(ids, skip_special_tokens=False)

    def call(self, page, arm, ckpt, warm=True, selector=None, label=""):
        """One free-running page decode through the native infer(). Returns the JSONL row (failures included)."""
        torch = self.torch
        if arm not in ("stock", "duplicate", "repeat", "observe"):
            raise ValueError("arm")
        self.bump()
        base = self.model.lm_head
        Head = sidecar.build(torch)
        probe = ctrl = None
        needs_ctrl = arm != "stock"
        if ckpt.get("A") is not None:
            probe = Head(base, ckpt["A"], ckpt["B"], capture=needs_ctrl)
        elif needs_ctrl:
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
        row["model_forward_calls"] = None if n is None else 1 + n
        if ctrl is None:
            row["final_block_calls"], row["final_block_basis"] = row["model_forward_calls"], "derived from native loop source"
        else:
            s = ctrl.summary()
            row.update(final_block_calls=s["final_block_calls"], final_block_basis="counted by controller", depth=s)
        self.rows.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
        self.rows.flush()
        if row["peak_reserved_bytes"] > gate.LIMITS["allocator_bytes"]:
            raise RuntimeError("allocator high-water above ceiling")
        return row

    def tf_pass(self, page, target_ids):
        """Teacher-forced native decode along target_ids: the exact _uocr_generate prefill/decode sequence with
        forced tokens, stopping after the step whose target is the observed EOS. Returns post-norm features
        h_t (predicting target_ids[t]) and per-step [raw argmax, guarded argmax]."""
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
                    logits = mod._uocr_page_count_guard(logits, gen, expected, PAGE_ID, self.eos, Q0_KWARGS["max_page_tokens"], gst)
                    steps.append([raw, int(torch.argmax(logits))])
                    if int(y) == self.eos or t == len(target_ids) - 1:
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

    def replay(self, page, ref, A0, B0):
        """Teacher-forced replay of a stock row's own tokens plus the observed EOS; failures are recorded."""
        torch = self.torch
        target = list(ref["token_ids"] or []) + [self.eos]
        entry = {"page": page["id"], "target": target, "steps": [], "error": None, "theta0_logits_equal": None}
        if not ok_stop(ref):
            entry["error"] = "reference decode did not stop natively; replay not attempted"
            return entry
        try:
            feats, steps, info = self.tf_pass(page, target)
            with torch.no_grad():
                Head = sidecar.build(torch)
                entry["theta0_logits_equal"] = bool(torch.equal(self.model.lm_head(feats).float(),
                                                                Head(self.model.lm_head, A0, B0)(feats)))
            entry.update(steps=steps, **info)
        except Exception as exc:
            entry["error"] = repr(exc)[:500]
        return entry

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


def recheck_receipts(plan_obj):
    """Bound qualification/fit receipts must be byte-identical to those the plan committed."""
    for key, rec in (plan_obj.get("receipts") or {}).items():
        if sha256_file(rec["path"]) != rec["sha256"]:
            raise RuntimeError("receipt changed since plan: " + key)


def fitted_ckpt(w):
    torch = w.torch
    sel = w.plan["receipts"]["fit_receipt"]["selected"]
    A, B = sidecar.load(torch, sel["path"], sel["sha256"], "cuda")
    return {"name": "fitted", "sha256": sel["sha256"], "A": A, "B": B}


# --- phases -----------------------------------------------------------------------------------------------
def smoke(w):
    """Measurement-first development smoke: one cold stock decode, its teacher-forced replay and the theta0
    sidecar identity, then the full weight hash. Diagnostic only; it gates nothing."""
    w.load()
    page = fixture_page(SMOKE_PAGE)
    row = w.call(page, "stock", THETA0, warm=False, label="smoke")
    A0, B0 = sidecar.init_params(w.torch, w.model.lm_head.weight.shape[1], w.model.lm_head.weight.shape[0], "cuda")
    rep = w.replay(page, row, A0, B0)
    w.verify_weights_after()
    g, detail = stock_gates([row], [row], [row], [rep], w.eos)
    w.write("smoke.json", {"diagnostic_only": True, "replay": detail,
                           "theta0_logits_identical": rep["theta0_logits_equal"], "decode_status": row["status"],
                           "wall_s": row["wall_s"], "n_tokens": row.get("n_tokens"),
                           "peak_allocated_bytes": row["peak_allocated_bytes"], "load": w.receipts.get("load")})
    return {"G3_like": g["G3_tf_replay_exact_observed_eos"], "G4_like": g["G4_theta0_logits_identical"]}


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
    replay = [w.replay(p, ref, A0, B0) for p, ref in zip(pages, first)]
    gates, detail = stock_gates(first, second, side, replay, w.eos)
    w.write("qualify-stock.json", {"gates": gates, "replay": detail, "lm_head_sha256": w.lm_sha,
                                   "A0_sha256": sidecar.tensor_sha(torch, A0), "eos_observed": w.eos})
    return gates


def _depth_run(w, ckpt, with_fixed):
    pages = [fixture_page(i) for i in QUAL_PAGES]
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    pure = [w.call(p, "stock", ckpt, label="P") for p in pages]
    obs = [w.call(p, "observe", ckpt, selector="field-v1", label="O") for p in pages]
    dup = [w.call(p, "duplicate", ckpt, selector="field-v1", label="D") for p in pages]
    rep = [w.call(p, "repeat", ckpt, selector="field-v1", label="R") for p in pages]
    extra = [w.call(pages[0], "duplicate", ckpt, selector="fixed-1-2", label="Dfixed")] if with_fixed else []
    gates = depth_gates(pure, obs, dup, rep, extra)
    return gates, {"repeat_changed_output": [r.get("token_ids") != p.get("token_ids") for r, p in zip(rep, pure)],
                   "repeat_rollbacks": [(r.get("depth") or {}).get("rollbacks") for r in rep],
                   "n_selected": {f"{r['label']}:{r['page_id']}": (r.get("depth") or {}).get("n_selected") for r in dup + rep + extra}}


def qualify_depth(w):
    w.load()
    gates, info = _depth_run(w, THETA0, True)
    w.write("qualify-depth.json", {"gates": gates, "checkpoint": "theta0-stock", **info})
    return gates


def qualify_fitted_depth(w):
    """Independent development check at the fitted checkpoint before any fitted repeat may enter held-out."""
    recheck_receipts(w.plan)
    w.load()
    ck = fitted_ckpt(w)
    gates, info = _depth_run(w, ck, False)
    w.write("qualify-fitted-depth.json", {"gates": gates, "checkpoint": "fitted", "checkpoint_sha256": ck["sha256"], **info})
    return gates


def fit(w):
    recheck_receipts(w.plan)
    w.load()
    torch = w.torch
    manifest = read_json(FIXTURES / "manifest.json")
    if sha256_file(FIXTURES / "manifest.json") != w.plan["inputs"]["manifest_sha256"]:
        raise RuntimeError("fixture manifest commitment")
    docs, val_docs, tf = [], [], []
    for row in manifest["pages"]:
        tgt = fixture_target(row["page_id"], manifest)
        truth = read_json(FIXTURES / "truth" / (row["page_id"] + ".json"))
        if w.tok.encode(truth["transcript"], add_special_tokens=False) + [w.eos] != tgt["ids"]:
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
                   **{f"guarded_match_{k}": sum(s[1] == t for s, t, kk in zip(steps, tgt["ids"], kinds) if kk == k)
                      for k in ("field", "box", "other", "eos")},
                   **{f"raw_match_{k}": sum(s[0] == t for s, t, kk in zip(steps, tgt["ids"], kinds) if kk == k)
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
            c["val_logit_delta_absmax"] = float((Head(base, A, B)(h) - base(h).float()).abs().max())
            c["val_argmax_changed"] = int((Head(base, A, B)(h).argmax(-1) != base(h).float().argmax(-1)).sum())
            vloss[f"k{k}"] = sum(float(sidecar.doc_loss(torch, Head(base, A, B), d["h"], d["y"], d["w"])) for d in val_docs) / len(val_docs)
            c["A"], c["B"] = A, B
    checks["positive_gradient_update1"] = receipts["updates"][0]["grad_norm_B"] > 0
    checks["retained_change"] = all(c["val_logit_delta_absmax"] > 0 for c in ckpts.values())
    checks["reload_checksums"] = all(c["reload_equal"] for c in ckpts.values())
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
              "checkpoints": {str(k): {x: c[x] for x in c if x not in ("A", "B")} for k, c in ckpts.items()},
              "selected": {"k": best, "path": sel["path"], "sha256": sel["sha256"], "rule": sidecar.RECIPE["selector"]},
              "recipe": sidecar.RECIPE,
              "note": "selection requires no improvement over theta0; checks are implementation checks only"}
    w.write("fit.json", result)
    return checks


def predict(w):
    """One predeclared blind opening: the plan's matrix on the plan's committed pages; no interim scoring."""
    recheck_receipts(w.plan)
    w.load()
    args = w.plan["args"]
    pages = load_pages(args["input"])
    if [{"id": p["id"], "sha256": p["sha256"]} for p in pages] != w.plan["inputs"]["pages"]:
        raise RuntimeError("blind input commitment")
    schedule = MATRICES[args["matrix"]]
    ck = {"theta0": THETA0}
    if any(c == "fitted" for c, _ in schedule):
        ck["fitted"] = fitted_ckpt(w)
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    rows = []
    for p in pages:
        for c, arm in schedule:
            rows.append(w.call(p, arm, ck[c], selector=None if arm == "stock" else args["selector"], label="H"))
    w.write("predict.json", {"matrix": args["matrix"], "rows": len(rows), "parity": parity_summary(rows)})
    return {"rows": len(rows)}


PHASE_FN = {"smoke": smoke, "qualify-stock": qualify_stock, "qualify-depth": qualify_depth, "fit": fit,
            "qualify-fitted-depth": qualify_fitted_depth, "predict": predict}


def main(phase, plan_obj, out):
    import psutil
    msg = json.loads(sys.stdin.readline())
    ident = self_identity()
    write_new(Path(out) / "worker-identity.json", ident)       # read by the supervisor's ownership check
    rel = gate.admit(phase, plan_obj)
    expected_supervisor = ident["grandparent_pid"] if ident["venv_relation"] == "launcher-parent" else ident["ppid"]
    if msg.get("lease") != rel["lease_id"] or msg.get("parent") != expected_supervisor:
        raise RuntimeError("supervised child handshake")
    if ident["venv_relation"] == "unrecognised":
        raise RuntimeError("worker interpreter is neither the venv launcher's child nor the venv interpreter")
    if os.environ.get("CUDA_VISIBLE_DEVICES") != UUID or os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("child environment")
    w = Worker(phase, plan_obj, out)
    w.receipts["identity"] = ident
    status, result = "error", None
    try:
        w.preflight(weights=phase != "smoke")
        result = PHASE_FN[phase](w)
        w.postflight()
        status = "finished"
    except Exception as exc:
        w.receipts["error"] = repr(exc)[:1000]
        raise
    finally:
        w.receipts.update(status=status, result=result, passes=w.passes,
                          end_utc=dt.datetime.now(dt.timezone.utc).isoformat(), active_s=time.monotonic() - w.t_start)
        w.close()
        write_new(Path(out) / "worker.json", w.receipts)
    return result
