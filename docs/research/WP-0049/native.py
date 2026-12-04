"""WP-0049 device worker. Imported only inside an admitted child (gate.supervise); CPU checks import it only
for its pure gate/schedule functions (no torch import at module level).

Every free-running decode is the unmodified native model.infer(tok, prompt, image_file=[page],
return_dict=True, **Q0 kwargs, max_new_tokens, ngram_window). Arms differ only by what is installed for the
call and removed afterwards:
  stock      nothing installed at theta0 (the original reader); model.lm_head := fitted sidecar at 'fitted'
  duplicate  FinalBlockController(arm='duplicate') on layer 11 (+ a capturing head probe)
  repeat     FinalBlockController(arm='repeat') on layer 11 (+ a capturing head probe)
  observe    FinalBlockController(arm='observe') (qualification only)

Row timing scope (wall_s): CUDA-synchronised before and after model.infer; includes native preprocessing
(_uocr_build_inputs: resize/pad/normalise, tokenisation), prefill, every decode step, the native guards,
the native TextStreamer writing to a file, and, for controller arms, all controller bookkeeping (selector
decoding, snapshots, digests whose device-to-host copies synchronise CUDA, raw-score probes); the latter is
also reported separately as depth.bookkeeping_s. It excludes reading/decoding the PNG (image_open_s,
measured once per page in load_pages), model load (cold_load_s in worker.json) and the excluded warm-up
decode. call_index/schedule_position record order; all depth arms run after all stock arms.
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
import receipts
import scorer
import sidecar

SCHEMA = "wp49-raw/2"
ACTIVE_RUNTIME = {"torch/lib/cudart64_13.dll": "58c509047f9dd1879cf82c6d5375a95c02c7bd295ae6c8362c745c936e2afc31",
                  "torch/cuda/streams.py": "44762c1ec5b741b6430812e37fcc7364c6a5556834caa6ba2f15b1154fad699d"}
QUAL_PAGES, WARM_PAGE, FIT_WARM_PAGE, SMOKE_PAGE = ("T1-p0", "T3-p0"), "T2-p0", "T4-p0", "T1-p0"
THETA0 = {"name": "theta0-stock", "sha256": None}
BLIND_PAGES = 6                      # the main schedule requires exactly the six committed held-out pages
TIMING_SCOPE = ("cuda-synchronised model.infer: native preprocessing, prefill, decode, guards, streamer-to-file, "
                "controller bookkeeping; excludes PNG read/decode, model load and the excluded warm-up")

# Predeclared blind matrices built from independently admitted components. Stock arms of every admitted
# checkpoint form the primary block and run first; depth arms of a checkpoint appear only when that
# checkpoint's own development depth qualification passed (and, at 'fitted', the fitted stock arm exists).
MATRICES = {
    "stock":                 {"stock": ["theta0"], "depth": []},
    "conventional":          {"stock": ["theta0", "fitted"], "depth": []},
    "frozen":                {"stock": ["theta0"], "depth": ["theta0"]},
    "fit-and-frozen-depth":  {"stock": ["theta0", "fitted"], "depth": ["theta0"]},
    "fit-and-fitted-depth":  {"stock": ["theta0", "fitted"], "depth": ["fitted"]},
    "full":                  {"stock": ["theta0", "fitted"], "depth": ["theta0", "fitted"]},
}


def matrix_receipts(name):
    m = MATRICES[name]
    need = {"stock_qual"}
    if "fitted" in m["stock"]:
        need.add("fit_receipt")
    if "theta0" in m["depth"]:
        need.add("depth_qual")
    if "fitted" in m["depth"]:
        need.add("fitted_depth_qual")
    return need


def schedule(name, pages, scope="all"):
    """Ordered (page, checkpoint, arm) list: the stock block over all pages, then the depth block."""
    m = MATRICES[name]
    out = [(p, c, "stock") for p in pages for c in m["stock"]]
    if scope == "all":
        out += [(p, c, a) for p in pages for c in m["depth"] for a in ("duplicate", "repeat")]
    return out


# --- pure gate evaluation (CPU-testable) ------------------------------------------------------------------
def ok_stop(r):
    return r.get("status") == "ok" and r.get("finish_reason") == "stop" and r.get("token_ids") is not None


def same_output(a, b):
    """Whole-output parity: token ids, decoded text, status and stop reason all identical, both completed."""
    return (a is not None and b is not None and a.get("token_ids") is not None and a.get("status") == b.get("status")
            and a.get("token_ids") == b.get("token_ids") and a.get("raw_text") == b.get("raw_text")
            and a.get("finish_reason") == b.get("finish_reason") and a.get("status") in ("ok", "length"))


def stock_gates(first, second, side, replay, eos):
    """replay[i]: {steps:[[raw, guarded], ...], target:[...], error} for the teacher-forced replay of first[i].
    G3 requires an observed native stop on the reference, a replay of every emitted token plus the terminal
    step, guarded winners equal to the targets everywhere, and a terminal guarded winner equal to the
    tokenizer's observed EOS id. Raw (pre-guard) agreement is reported, not gated."""
    n = len(first)
    g = {"G1_stock_repeatable": n > 0 and len(second) == n and all(ok_stop(a) and ok_stop(b) and a["token_ids"] == b["token_ids"]
                                                                   for a, b in zip(first, second)),
         "G2_theta0_sidecar_output_equal": n > 0 and len(side) == n and all(ok_stop(a) and ok_stop(c) and a["token_ids"] == c["token_ids"]
                                                                            for a, c in zip(first, side))}
    g3, detail = n > 0 and len(replay) == n, []
    for ref, r in zip(first, replay):
        steps = r.get("steps") or []
        target = r.get("target") or []
        m = len(ref["token_ids"]) if ref.get("token_ids") is not None else None
        good = (ok_stop(ref) and r.get("error") is None and m is not None and len(steps) == m + 1 == len(target)
                and target[-1] == eos and target[:-1] == ref["token_ids"]
                and all(s[1] == t for s, t in zip(steps, target)) and steps[-1][1] == eos)
        detail.append({"page": r.get("page"), "pass": good, "steps": len(steps), "emitted": m,
                       "guarded_match": sum(s[1] == t for s, t in zip(steps, target)),
                       "raw_match": sum(s[0] == t for s, t in zip(steps, target)),
                       "first_mismatch": next((i for i, (s, t) in enumerate(zip(steps, target)) if s[1] != t), None),
                       "terminal_guarded_win": steps[-1][1] if steps else None, "eos_observed": eos,
                       "error": r.get("error")})
        g3 = g3 and good
    g["G3_tf_replay_exact_observed_eos"] = g3
    g["G4_theta0_logits_identical"] = n > 0 and len(replay) == n and all(r.get("theta0_logits_equal") is True for r in replay)
    return g, detail


def trace(row):
    """Position-matched committed state at selected steps: [(k, token_in, pos, committed entry)]."""
    return [[r["k"], r["token_in"], r["pos"], r["committed"]] for r in ((row or {}).get("depth") or {}).get("selected", [])]


def deciding_ok(row):
    """Every selected position's post-guard winner (first maximum) is the token the native loop chose. Only
    the last selected position of a truncated ('length') decode may lack deciding facts (never scored)."""
    sel = ((row or {}).get("depth") or {}).get("selected", [])
    for i, s in enumerate(sel):
        dec = s.get("deciding")
        if dec is None:
            if not (i == len(sel) - 1 and row.get("finish_reason") == "length"):
                return False
        elif dec.get("win_is_chosen") is not True:
            return False
    return True


def depth_gates(pure, obs, dup, rep, extra_dup=()):
    """Development depth qualification at one checkpoint. pure/obs/dup/rep are per-page rows (same order)."""
    n = len(pure)
    d = lambda r: (r or {}).get("depth") or {}
    dups = list(dup) + list(extra_dup)
    aligned = n > 0 and len(obs) == len(dup) == len(rep) == n

    def increment(x, p):
        return (x.get("final_block_calls") is not None and p.get("model_forward_calls") is not None
                and x["final_block_calls"] == p["model_forward_calls"] + (d(x).get("n_selected") or 0))

    return {
        "D0_observer_neutral_nonvacuous": aligned and all(same_output(o, p) and ok_stop(p) and d(o).get("n_selected", 0) > 0
                                                          for o, p in zip(obs, pure)),
        "D1_duplicate_whole_output": aligned and all(same_output(x, p) for x, p in zip(dup, pure))
        and all(same_output(x, pure[0]) for x in extra_dup),
        "D2_committed_state_position_matched": aligned and all(
            trace(x) and trace(x) == trace(o) and d(x).get("committed_state_sha256") == d(o).get("committed_state_sha256")
            for x, o in zip(dup, obs)),
        "D3_branch_equal_nonvacuous": bool(dups) and all(d(x).get("branch_equal_all") is True and
                                                         d(x).get("raw_winner_equal_all") is True for x in dups),
        "D4_entry_alias_calls_increment": aligned and all(
            d(x).get("one_entry_per_position") is True and d(x).get("alias_restored_all") is True
            and d(x).get("calls_identity") is True and d(x).get("rollbacks") == 0 for x in dups)
        and all(increment(x, p) for x, p in zip(dup, pure)) and all(increment(x, pure[0]) for x in extra_dup)
        and all(d(x).get("one_entry_per_position") is True and d(x).get("alias_restored_all") is True
                and d(x).get("calls_identity") is True for x in rep),
        "D5_selector_fired_all_arms": aligned and all((d(x).get("n_selected") or 0) > 0 for x in list(obs) + dups + list(rep)),
        "D6_deciding_win_is_chosen": aligned and all(deciding_ok(x) for x in dups + list(rep)),
        "D7_repeat_completed": aligned and all(x.get("status") in ("ok", "length") for x in rep),
    }


def parity_summary(rows):
    """Held-out parity per (page, checkpoint), keeping distinct kinds of evidence apart:
      whole_output            measured: ids, text, status and stop of the duplicate equal its stock arm
      committed_vs_branch0    measured: at each selected step the committed entry and block output equal the
                              branch-0 (stock computation from the same snapshot) entry and output
      raw_winner_equal        measured: pre-guard argmax of both duplicate branches equal
      committed_vs_stock_run  NOT observed held-out (no observer arm); measured on development by D2
      operator facts          rollbacks, halts, call increment, alias restore, one entry per position
      selections              n_selected per arm; zero selections are reported, never a parity pass
    A checkpoint's repeat contrast is interpretable only if every page's duplicate passes every measured
    parity check and at least one page has a real selection."""
    pages = {}
    for page, ck in sorted({(r["page_id"], r["checkpoint"]) for r in rows}):
        get = lambda arm: next((r for r in rows if r["page_id"] == page and r["checkpoint"] == ck and r["arm"] == arm), None)
        st, du, re_ = get("stock"), get("duplicate"), get("repeat")
        if du is None and re_ is None:
            continue
        dd, rd = (du or {}).get("depth") or {}, (re_ or {}).get("depth") or {}
        inc = (du is not None and st is not None and du.get("final_block_calls") is not None and st.get("model_forward_calls") is not None
               and du["final_block_calls"] == st["model_forward_calls"] + (dd.get("n_selected") or 0))
        v = {"whole_output": same_output(du, st),
             "committed_vs_branch0": dd.get("branch_equal_all") is True,
             "raw_winner_equal": dd.get("raw_winner_equal_all") is True,
             "committed_vs_stock_run": "not observed held-out (development D2 only)",
             "one_entry_per_position": dd.get("one_entry_per_position") is True,
             "alias_restored": dd.get("alias_restored_all") is True, "calls_identity": dd.get("calls_identity") is True,
             "call_increment": inc, "duplicate_rollbacks": dd.get("rollbacks"),
             "duplicate_n_selected": dd.get("n_selected"), "duplicate_capped": dd.get("capped"),
             "repeat_n_selected": rd.get("n_selected"), "repeat_rollbacks": rd.get("rollbacks"),
             "repeat_zero_selected": None if re_ is None else rd.get("n_selected") == 0,
             "repeat_status": None if re_ is None else re_.get("status"),
             "duplicate_status": None if du is None else du.get("status")}
        v["duplicate_parity"] = (v["whole_output"] and v["committed_vs_branch0"] and v["raw_winner_equal"]
                                 and v["one_entry_per_position"] and v["alias_restored"] and v["calls_identity"]
                                 and inc and v["duplicate_rollbacks"] == 0)
        pages[f"{page}|{ck}"] = v
    by_ck = {}
    for key, v in pages.items():
        ck = key.split("|")[1]
        b = by_ck.setdefault(ck, {"pages": 0, "duplicate_parity_all": True, "pages_with_selection": 0})
        b["pages"] += 1
        b["duplicate_parity_all"] = b["duplicate_parity_all"] and v["duplicate_parity"] is True
        b["pages_with_selection"] += bool(v["duplicate_n_selected"])
    for b in by_ck.values():
        b["repeat_interpretable"] = b["duplicate_parity_all"] and b["pages_with_selection"] > 0
    return {"pages": pages, "checkpoints": by_ck}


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
            "cudnn_deterministic": torch.backends.cudnn.deterministic, "cudnn_benchmark": torch.backends.cudnn.benchmark,
            "grad_enabled_params": sum(p.requires_grad for p in self.model.parameters()),
            "tokenizer_class": type(self.tok).__name__, "eos_observed": self.eos,
            "note": "native defaults kept unchanged (no determinism flags set): the qualified stock reader is the "
                    "one that ran qualify-stock-01 and fit-01"}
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

    def call(self, page, arm, ckpt, warm=True, selector=None, label="", position=None):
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
               "image_sha256": page["sha256"], "image_size": list(page["img"].size), "image_open_s": page.get("open_s"),
               "arm": arm, "checkpoint": ckpt["name"], "checkpoint_sha256": ckpt.get("sha256"), "selector": selector,
               "call_index": self.passes, "schedule_position": position, "warm": warm, "kwargs": self.kwargs(),
               "timing_scope": TIMING_SCOPE}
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
                ctrl.finish(res["token_ids"], res["finish_reason"], self.eos)
        except depth.Halt as exc:
            torch.cuda.synchronize()
            row.update(status="halted", error=repr(exc)[:500], finish_reason="halted", raw_text=None, token_ids=None, n_tokens=None)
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
        row["raw_text_sha256"] = None if row.get("raw_text") is None else sha256_bytes(row["raw_text"].encode("utf8"))
        row["token_ids_sha256"] = None if row.get("token_ids") is None else \
            sha256_bytes(json.dumps(row["token_ids"], separators=(",", ":")).encode())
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
        t0 = time.perf_counter()
        data = (input_dir / name).read_bytes()
        img = Image.open(input_dir / name)
        img.load()
        rgb = img.convert("RGB")
        pages.append({"id": p["id"], "image": name, "sha256": sha256_bytes(data), "img": rgb,
                      "open_s": time.perf_counter() - t0})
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


def fitted_ckpt(w):
    torch = w.torch
    sel = w.plan["receipts"]["fit_receipt"]["selected"]
    if sel["path"] != w.plan["args"]["fitted"] or sel["sha256"] != w.plan["args"]["fitted_sha256"]:
        raise RuntimeError("fitted checkpoint differs from the fit receipt's frozen selection")
    A, B = sidecar.load(torch, sel["path"], sel["sha256"], "cuda")
    return {"name": "fitted", "sha256": sel["sha256"], "A": A, "B": B}


def depth_summary(rows):
    return {f"{r['label']}:{r['page_id']}": {k: (r.get("depth") or {}).get(k) for k in
            ("n_selected", "capped", "rollbacks", "branch_equal_all", "raw_winner_equal_all", "committed_state_sha256",
             "bookkeeping_s", "deciding_unavailable")} | {"status": r.get("status"), "token_ids_sha256": r.get("token_ids_sha256")}
            for r in rows}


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


def smoke_depth(w):
    """Measurement-first depth smoke (diagnostic only, gates nothing): warm-up stock, then one duplicate
    decode at theta0 with the primary selector. Reports controller facts within minutes so an
    implementation failure is seen before the 10-pass qualification."""
    w.load()
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    row = w.call(fixture_page(SMOKE_PAGE), "duplicate", THETA0, selector="field-v1", label="Dsmoke")
    d = row.get("depth") or {}
    w.write("smoke-depth.json", {"diagnostic_only": True, "status": row["status"], "error": row.get("error"),
                                 "token_ids_sha256": row.get("token_ids_sha256"), "n_tokens": row.get("n_tokens"),
                                 "wall_s": row["wall_s"], "depth": depth_summary([row]),
                                 "one_entry_per_position": d.get("one_entry_per_position"),
                                 "alias_restored_all": d.get("alias_restored_all"), "calls_identity": d.get("calls_identity"),
                                 "note": "compare token_ids_sha256 with qualify-stock-01 S1 T1-p0 for an informal whole-output check"})
    return {"status": row["status"], "n_selected": d.get("n_selected"), "branch_equal_all": d.get("branch_equal_all")}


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


def _depth_run(w, ckpt, with_fixed, name, extra):
    """P/O/D/R on both qualification pages (plus Dfixed); the gates file is written even on an exception."""
    rows = {"P": [], "O": [], "D": [], "R": [], "Dfixed": []}
    gates, err = None, None
    try:
        pages = [fixture_page(i) for i in QUAL_PAGES]
        w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
        for p in pages:
            rows["P"].append(w.call(p, "stock", ckpt, label="P"))
        for p in pages:
            rows["O"].append(w.call(p, "observe", ckpt, selector="field-v1", label="O"))
        for p in pages:
            rows["D"].append(w.call(p, "duplicate", ckpt, selector="field-v1", label="D"))
        for p in pages:
            rows["R"].append(w.call(p, "repeat", ckpt, selector="field-v1", label="R"))
        if with_fixed:
            rows["Dfixed"].append(w.call(pages[0], "duplicate", ckpt, selector="fixed-1-2", label="Dfixed"))
    except Exception as exc:
        err = repr(exc)[:500]
        raise
    finally:
        gates = depth_gates(rows["P"], rows["O"], rows["D"], rows["R"], rows["Dfixed"])
        if err is not None:
            gates = {k: False for k in gates}
        w.write(name, {"gates": gates, "error": err, **extra,
                       "repeat_changed_output": [r.get("token_ids") != p.get("token_ids") for r, p in zip(rows["R"], rows["P"])],
                       "depth": depth_summary([r for k in ("O", "D", "R", "Dfixed") for r in rows[k]])})
    return gates


def qualify_depth(w):
    w.load()
    return _depth_run(w, THETA0, True, "qualify-depth.json", {"checkpoint": "theta0-stock", "checkpoint_sha256": None})


def qualify_fitted_depth(w):
    """Independent development check at the frozen fitted checkpoint before any fitted repeat may enter held-out."""
    receipts.recheck(w.plan["receipts"])
    w.load()
    ck = fitted_ckpt(w)
    return _depth_run(w, ck, False, "qualify-fitted-depth.json", {"checkpoint": "fitted", "checkpoint_sha256": ck["sha256"]})


def fit(w):
    """The conventional fit ran once (runs/fit-01) on candidate c016e92c and is frozen: selected k=8,
    sidecar-0008.safetensors e66457db.... The executed code is c016e92c:docs/research/WP-0049/native.py
    def fit (lines 537-630; the coordinator archived that file as native.py sha256 32b66864...). It is not
    carried here because this successor changes the author scorer the fit used for its validation selection;
    cli.plan refuses this phase so no rerun or reselection can occur from this tree."""
    raise RuntimeError("fit completed at c016e92c (runs/fit-01); no rerun or reselection is released")


def _blind(w, pages, sched, label):
    """Run a schedule; one row-level failure never stops later rows. Returns the rows."""
    ck = {"theta0": THETA0}
    if any(c == "fitted" for _, c, _ in sched):
        ck["fitted"] = fitted_ckpt(w)
    by_id = {p["id"]: p for p in pages}
    w.call(fixture_page(WARM_PAGE), "stock", THETA0, warm=False, label="warmup")
    rows = []
    for i, (pid, c, arm) in enumerate(sched):
        rows.append(w.call(by_id[pid], arm, ck[c], selector=None if arm == "stock" else w.plan["args"]["selector"],
                           label=label, position=i))
    return rows


def predict(w):
    """One predeclared blind opening: the plan's matrix on all committed pages; no interim scoring."""
    receipts.recheck(w.plan["receipts"])
    w.load()
    pages = load_pages(w.plan["args"]["input"])
    if [{"id": p["id"], "sha256": p["sha256"]} for p in pages] != w.plan["inputs"]["pages"] or len(pages) != BLIND_PAGES:
        raise RuntimeError("blind input commitment")
    sched = [tuple(x) for x in w.plan["schedule"]]
    rows, err = [], None
    try:
        rows = _blind(w, pages, sched, "H")
    except Exception as exc:
        err = repr(exc)[:500]
        raise
    finally:
        w.write("predict.json", {"matrix": w.plan["args"]["matrix"], "scheduled": len(sched), "rows": len(rows),
                                 "statuses": [r.get("status") for r in rows], "error": err,
                                 "parity": parity_summary(rows), "scoring": "none in this process (blind)"})
    return {"rows": len(rows), "scheduled": len(sched)}


def recheck(w):
    """Independent hardware recheck of one committed page under a separate lease, after the primary
    predictions were frozen. Separate label 'RC'; never part of the primary estimate."""
    receipts.recheck(w.plan["receipts"])
    for key in ("prior_plan", "prior_freeze"):
        if sha256_file(w.plan["prior"][key]["path"]) != w.plan["prior"][key]["sha256"]:
            raise RuntimeError("prior commitment changed since plan: " + key)
    w.load()
    page_id = w.plan["args"]["page"]
    pages = load_pages(w.plan["args"]["input"], [page_id])
    if [{"id": p["id"], "sha256": p["sha256"]} for p in pages] != w.plan["inputs"]["pages"]:
        raise RuntimeError("recheck page commitment")
    sched = [tuple(x) for x in w.plan["schedule"]]
    rows, err = [], None
    try:
        rows = _blind(w, pages, sched, "RC")
    except Exception as exc:
        err = repr(exc)[:500]
        raise
    finally:
        w.write("recheck.json", {"page": page_id, "scope": w.plan["args"]["scope"], "scheduled": len(sched),
                                 "rows": len(rows), "statuses": [r.get("status") for r in rows], "error": err,
                                 "parity": parity_summary(rows), "counts_in_primary_estimate": False})
    return {"rows": len(rows), "scheduled": len(sched)}


PHASE_FN = {"smoke": smoke, "smoke-depth": smoke_depth, "qualify-stock": qualify_stock, "qualify-depth": qualify_depth,
            "fit": fit, "qualify-fitted-depth": qualify_fitted_depth, "predict": predict, "recheck": recheck}


def main(phase, plan_obj, out):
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
        w.preflight(weights=phase not in ("smoke", "smoke-depth"))
        result = PHASE_FN[phase](w)
        if phase == "smoke-depth":
            w.verify_weights_after()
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
