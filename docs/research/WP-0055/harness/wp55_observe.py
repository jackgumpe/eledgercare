"""WP-0055 observers for the resident native B=1 pipeline.

Module import never imports torch or transformers. Everything here observes; nothing
replaces a native function, changes an argument, or touches a model tensor.

* CommonMonitor  - the archived WP-0015 StageMonitor (identical clock marks, including its
                   two vision synchronizations) plus call counters for both logit guards and
                   the streamer and per-forward host timestamps. Used identically in A and B.
* ObservedNative - the archived WP-0015 astra Native with CommonMonitor substituted in read().
* WindowObserver - B only. A separate sys.monitoring tool that, inside one page call, opens
                   one prespecified window (decode forwards FIRST_DECODE .. FIRST_DECODE+N-1,
                   including the head/guard/selection work after each) and records tagged
                   host ranges plus kineto and/or same-stream CUDA events.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import sys
from pathlib import Path
from time import perf_counter_ns as clock

from formats import native_page, publish, token_classes
from local_ocr import observer, protocol
from native import MODEL, NOTICE, Native, StageMonitor

OBS_TOOL_ID = 3            # sys.monitoring ids 0-2 and 5 are conventionally reserved; 4 is the worker observer
OBS_TOOL_NAME = "eledgercare-wp55-window"
FIRST_DECODE = 201         # decode forward index (1-based; prefill is forward 0)
N_DECODE = 2               # forwards 201 and 202: with the 279-position prompt S = 480 (aligned) and 481
EVENT_POOL = 4096
BACKENDS = ("kineto-cuda", "kineto-cpu", "events")


def code_of(fn):
    return inspect.unwrap(fn).__code__


def code_label(code):
    return f"{Path(code.co_filename).name}:{code.co_firstlineno}:{code.co_qualname}"


def model_fingerprint(model):
    """Cheap CPU-side identity of parameter storage; no device work, no tensor reads."""
    params = list(model.parameters())
    return dict(count=len(params), numel=sum(p.numel() for p in params),
                ptr_sum=sum(p.data_ptr() for p in params) % (1 << 61),
                dtypes=sorted({str(p.dtype) for p in params}),
                devices=sorted({str(p.device) for p in params}),
                training=bool(model.training))


class CommonMonitor(StageMonitor):
    """Archived StageMonitor plus counters. Installed identically in every A and B call."""

    def __init__(self, model):
        super().__init__(model)
        module = sys.modules[type(model).__module__]
        self.guard_codes = {code_of(module._uocr_no_repeat_ngram): "ngram_guard",
                            code_of(module._uocr_page_count_guard): "page_guard"}
        for code, name in self.guard_codes.items():
            self.targets[code] = observer.TargetSpec("", name, "guard")
        self.fwd_code = code_of(type(model.model).forward)
        self.calls = {"ngram_guard": 0, "page_guard": 0, "stream_put": 0}
        self.forward_start_ns = []
        self.forward_return_ns = []

    def _on_start(self, code, offset):
        name = self.guard_codes.get(code)
        if name is not None:
            self.calls[name] += 1
            return
        if code is self.fwd_code:
            self.forward_start_ns.append(clock())
        elif self.extra.get(code) == "stream":
            self.calls["stream_put"] += 1
        super()._on_start(code, offset)

    def _on_return(self, code, offset, result):
        if code in self.guard_codes:
            return
        if code is self.fwd_code:
            self.forward_return_ns.append(clock())
        super()._on_return(code, offset, result)


class ObservedNative(Native):
    """astra Native (verified lock/manifest/platform, generation pin, native load) with the
    archived read() body unchanged except for CommonMonitor and its extra witnesses."""

    def read(self, pages, folder):
        self.pin.verify(str(MODEL), str(NOTICE), self.pin.manifest)
        cfg = protocol.build_call_kwargs(len(pages))
        monitor = CommonMonitor(self.model)
        with monitor:
            text, count, elapsed_ms, vram = self.runtime.run_infer_multi(
                self.model, self.tokenizer, [p["image"] for p in pages], cfg)
        if len(monitor.native_results) != 1 or monitor.tripwire_hits:
            raise ValueError("native observer lost window evidence")
        result = dict(monitor.native_results[0])
        ids = result.pop("token_ids")
        if result.pop("text") != text or len(ids) != count:
            raise ValueError("raw native result mismatch")
        indices = [i for i, tok in enumerate(ids) if tok == protocol.PAGE_TOKEN_ID]
        raw_parts = text.split("<PAGE>")
        ok = (result["finish_reason"] == "stop" and result["expected_pages"] == result["num_pages_out"] == len(pages)
              and len(indices) == len(pages) and indices[0] == 0 and len(raw_parts) == len(pages) + 1 and not raw_parts[0])
        details = dict(**result, native_call_kwargs=cfg, prompt=protocol.PROMPT, native_infer_ms=elapsed_ms, vram=vram,
                       clock_marks_ns=monitor.marks, visual_tokens=monitor.visual_tokens, forward_count=monitor.forward_progress,
                       kernel_path=monitor.kernel_path_label(), triton_starts=monitor.triton_starts,
                       triton_none_returns=monitor.triton_none_returns, dense_starts=monitor.dense_starts,
                       eos_id=self.tokenizer.eos_token_id, eos_is_excluded_from_returned_ids=True,
                       window_token_ids=ids, raw_output=text,
                       wp55_common_calls=monitor.calls, wp55_forward_start_ns=monitor.forward_start_ns,
                       wp55_forward_return_ns=monitor.forward_return_ns)
        output = []
        if ok:
            for i, (page, start) in enumerate(zip(pages, indices)):
                raw = "<PAGE>" + raw_parts[i + 1]
                toks = ids[start:indices[i + 1] if i + 1 < len(indices) else len(ids)]
                output.append((native_page(raw, page["points"]), dict(raw_output=raw, token_ids=toks,
                               token_classes=token_classes(toks, self.tokenizer), token_count=len(toks))))
        self.pin.verify(str(MODEL), str(NOTICE), self.pin.manifest)
        return output, details


def resolve_tags(model):
    """Tag code objects resolved from the live loaded model. Fails closed on ambiguity."""
    layers = list(model.model.layers)
    attn = layers[0].self_attn
    dsv2 = sys.modules[inspect.unwrap(type(attn).forward).__module__]
    uocr = sys.modules[type(model).__module__]
    dash = sys.modules[dsv2._entmax15.__module__]
    import transformers.cache_utils as cache_utils    # the class _uocr_generate instantiates
    moe_layers = [l for l in layers if hasattr(l.mlp, "moe_infer")]
    if not moe_layers or type(attn.indexer.rotary_emb_2d) is not type(attn.rotary_emb_2d_main):
        raise ValueError("unexpected native layer structure")
    moe = moe_layers[0].mlp
    pairs = [
        ("decoder_layer", type(layers[0]).forward),
        ("dash_decode", dsv2._dash_decode_forward),
        ("rope_coords", type(attn)._main_rope_coords),
        ("rotary2d", type(attn.rotary_emb_2d_main).forward),       # main and indexer rotary share this code
        ("indexer_rope", dsv2._dash_indexer_rope),
        ("cache_update", cache_utils.DynamicCache.update),        # main BF16 K/V concatenation
        ("router_qk", dsv2._router_qk),
        ("block_scores", dsv2._block_scores_infer),               # head_cls pad + block summaries + scores
        ("route_select", dsv2._infer_route_select),
        ("entmax", dash._Entmax15.forward),
        ("decode_attend", dsv2._decode_attend),                   # FP32 K/V casts, masks, matmul, softmax
        ("mlp", type(layers[0].mlp).forward),                     # dense layer-0 MLP, experts, shared experts
        ("moe", type(moe).forward),
        ("moe_gate", type(moe.gate).forward),
        ("moe_infer", type(moe).moe_infer),
        ("decode_allow", uocr._uocr_dash_decode_allow),
        ("ngram_guard", uocr._uocr_no_repeat_ngram),
        ("page_guard", uocr._uocr_page_count_guard),
        ("stream_put", uocr.TextStreamer.put),
    ]
    tags = {}
    for name, fn in pairs:
        code = code_of(fn)
        if code in tags:
            raise ValueError(f"tag code collision: {name} / {tags[code]}")
        tags[code] = name
    return tags


class WindowObserver:
    """B-arm observer. arm() and disarm_and_collect() run outside the synchronized page clock;
    the window itself (profiler start/stop, tag ranges, events) runs inside it."""

    def __init__(self, model, backend):
        if backend not in BACKENDS:
            raise ValueError("unknown backend " + backend)
        import torch
        self.torch = torch
        self.backend = backend
        self.use_kineto = backend in ("kineto-cuda", "kineto-cpu")
        self.use_tag_events = backend in ("kineto-cpu", "events")
        self.gen_code = code_of(type(model)._uocr_generate)
        self.fwd_code = code_of(type(model.model).forward)
        self.tags = resolve_tags(model)
        if self.gen_code in self.tags or self.fwd_code in self.tags:
            raise ValueError("control code collides with a tag")
        self.dsv2 = sys.modules[inspect.unwrap(type(model.model.layers[0].self_attn).forward).__module__]
        self.state = "idle"

    def plan(self, prompt_len):
        return dict(backend=self.backend, tool_id=OBS_TOOL_ID, first_decode_forward=FIRST_DECODE,
                    decode_forwards=N_DECODE, window_open="PY_START of decode forward %d" % FIRST_DECODE,
                    window_close="PY_START of decode forward %d, else _uocr_generate return" % (FIRST_DECODE + N_DECODE),
                    expected_cache_positions={str(FIRST_DECODE + i): prompt_len + FIRST_DECODE + i for i in range(N_DECODE)},
                    block_size=32, kineto=self.use_kineto, tag_events=self.use_tag_events,
                    event_pool=EVENT_POOL if self.use_tag_events else 0,
                    tags={name: code_label(code) for code, name in self.tags.items()},
                    control={"generate": code_label(self.gen_code), "model_forward": code_label(self.fwd_code)})

    # ----- arm / disarm (outside the page clock) -----
    def arm(self):
        torch, mon = self.torch, sys.monitoring
        if self.state != "idle" or mon.get_tool(OBS_TOOL_ID) is not None:
            raise RuntimeError("window observer tool id unavailable or observer reused")
        ev = mon.events
        self.records, self.stack, self.errors, self.anomalies = [], [], [], []
        self.fwd_calls, self.window, self.events_exhausted = 0, {}, 0
        self.bound = [torch.cuda.Event(enable_timing=True) for _ in range(2)]
        self.pool = [torch.cuda.Event(enable_timing=True) for _ in range(EVENT_POOL if self.use_tag_events else 0)]
        for e in self.bound + self.pool:     # force lazy cudaEventCreate before the clock starts
            e.record()
        torch.cuda.synchronize()
        self.next_event = 0
        self.prof = None
        if self.use_kineto:
            acts = [torch.profiler.ProfilerActivity.CPU]
            if self.backend == "kineto-cuda":
                acts.append(torch.profiler.ProfilerActivity.CUDA)
            self.prof = torch.profiler.profile(activities=acts, record_shapes=True, profile_memory=False,
                                               with_stack=False, with_flops=False, with_modules=False)
        self.rf_cls = torch.autograd.profiler.record_function
        mon.use_tool_id(OBS_TOOL_ID, OBS_TOOL_NAME)
        mon.register_callback(OBS_TOOL_ID, ev.PY_START, self._on_start)
        mon.register_callback(OBS_TOOL_ID, ev.PY_RETURN, self._on_return)
        mon.register_callback(OBS_TOOL_ID, ev.PY_UNWIND, self._on_unwind)
        for code in (self.gen_code, self.fwd_code):
            mon.set_local_events(OBS_TOOL_ID, code, ev.PY_START | ev.PY_RETURN)
        self.state = "armed"
        self.armed_ns = clock()

    def disarm_and_collect(self, obs_dir: Path, prompt_len=None):
        torch, mon = self.torch, sys.monitoring
        ev = mon.events
        if self.state == "active":
            self._stop_window("disarm_before_close")
        if mon.get_tool(OBS_TOOL_ID) == OBS_TOOL_NAME:
            for code in (self.gen_code, self.fwd_code, *self.tags):
                mon.set_local_events(OBS_TOOL_ID, code, 0)
            mon.set_events(OBS_TOOL_ID, 0)
            for flag in (ev.PY_START, ev.PY_RETURN, ev.PY_UNWIND):
                mon.register_callback(OBS_TOOL_ID, flag, None)
            mon.free_tool_id(OBS_TOOL_ID)
        disarmed_ns = clock()
        torch.cuda.synchronize()
        reached = "start_ns" in self.window
        device_window_ms = self.bound[0].elapsed_time(self.bound[1]) if self.window.get("closed_event") else None
        for r in self.records:
            for key in ("ev0", "ev1"):
                i = r.pop(key, None)
                r["dev_" + key[-1] + "_ms"] = self.bound[0].elapsed_time(self.pool[i]) if (reached and i is not None) else None
        trace = None
        obs_dir.mkdir(parents=True, exist_ok=False)
        if self.prof is not None and reached:
            path = obs_dir / "window-trace.json"
            t = clock()
            self.prof.export_chrome_trace(str(path))
            data = path.read_bytes()
            cats = {}
            for e in json.loads(data).get("traceEvents", []):
                if isinstance(e, dict):
                    cats[e.get("cat", "")] = cats.get(e.get("cat", ""), 0) + 1
            trace = dict(file=path.name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                         category_counts=cats, kernel_events=cats.get("kernel", 0),
                         device_busy_identifiable=cats.get("kernel", 0) > 0, export_ns=clock() - t)
        counts = {}
        for r in self.records:
            counts[r["tag"]] = counts.get(r["tag"], 0) + 1
        summary = dict(backend=self.backend, reached=reached, window=self.window, armed_ns=self.armed_ns,
                       disarmed_ns=disarmed_ns, device_window_ms=device_window_ms, tag_counts=counts,
                       missing_tags=sorted(set(self.tags.values()) - set(counts)), records=len(self.records),
                       events_used=self.next_event, events_exhausted=self.events_exhausted,
                       errors=self.errors, anomalies=self.anomalies, trace=trace,
                       unknowns=self._unknowns(trace, reached))
        publish(obs_dir / "tags.json", dict(records=self.records))
        publish(obs_dir / "observer.json", summary)
        self.pool, self.bound, self.prof, self.stack = [], [], None, []
        self.state = "collected"
        return summary

    def _unknowns(self, trace, reached):
        u = []
        if not reached:
            u.append("window not reached: no attribution for this call")
        if self.backend != "kineto-cuda" or not (trace and trace["device_busy_identifiable"]):
            u.append("kernel busy time and launch-to-kernel latency unobserved; event intervals include gaps between launches")
        if not self.use_kineto:
            u.append("operator names/shapes inside tags unobserved (index cat, pad, casts identified only by enclosing tag)")
        u.append("observer cost inside the window (callbacks, record_function, profiler start/stop) is included in B clocks")
        return u

    # ----- monitoring callbacks (must never raise into native code) -----
    def _on_start(self, code, offset):
        try:
            if code is self.gen_code:
                self.fwd_calls = 0
                self.window.setdefault("generate_start_ns", clock())
                return None
            if code is self.fwd_code:
                self.fwd_calls += 1
                d = self.fwd_calls - 1
                if self.state == "armed" and d == FIRST_DECODE:
                    self._start_window(d)
                elif self.state == "active" and d == FIRST_DECODE + N_DECODE:
                    self._stop_window("next_forward")
                if self.state == "active":
                    self._push(code, "model_forward", d)
                return None
            if self.state == "active":
                tag = self.tags.get(code)
                if tag is not None:
                    self._push(code, tag, self.fwd_calls - 1)
        except BaseException as exc:      # noqa: BLE001 - recorded, never propagated
            self.errors.append("start:" + repr(exc))
        return None

    def _on_return(self, code, offset, retval):
        try:
            if code is self.gen_code:
                if self.state == "active":
                    self._stop_window("generate_return")
                self.window["generate_return_ns"] = clock()
                return None
            if self.state == "active" and (code is self.fwd_code or code in self.tags):
                self._pop(code, unwound=False)
        except BaseException as exc:      # noqa: BLE001
            self.errors.append("return:" + repr(exc))
        return None

    def _on_unwind(self, code, offset, exc):
        try:
            if code is self.gen_code and self.state == "active":
                self._stop_window("generate_unwind")
            elif self.state == "active" and (code is self.fwd_code or code in self.tags):
                self._pop(code, unwound=True)
        except BaseException as err:      # noqa: BLE001
            self.errors.append("unwind:" + repr(err))
        return None

    def _event(self):
        if self.next_event >= len(self.pool):
            if self.use_tag_events:
                self.events_exhausted += 1
            return None
        i = self.next_event
        self.next_event += 1
        self.pool[i].record()
        return i

    def _push(self, code, tag, d):
        ent = dict(tag=tag, decode=d, depth=len(self.stack), code=code, host_start_ns=clock())
        if self.use_tag_events:
            ent["ev0"] = self._event()
        if self.use_kineto:
            rf = self.rf_cls("wp55/" + tag)
            rf.__enter__()
            ent["rf"] = rf
        self.stack.append(ent)

    def _pop(self, code, unwound):
        idx = len(self.stack) - 1
        while idx >= 0 and self.stack[idx]["code"] is not code:
            idx -= 1
        if idx < 0:
            self.anomalies.append(dict(kind="unmatched_return", code=code_label(code), ns=clock()))
            return
        while len(self.stack) > idx + 1:
            self._close(self.stack.pop(), "unbalanced")
        self._close(self.stack.pop(), "unwound" if unwound else None)

    def _close(self, ent, flag):
        rf = ent.pop("rf", None)
        if rf is not None:
            rf.__exit__(None, None, None)
        if self.use_tag_events:
            ent["ev1"] = self._event()
        ent["host_end_ns"] = clock()
        ent.pop("code")
        if flag:
            ent["flag"] = flag
        self.records.append(ent)

    def _start_window(self, d):
        mon = sys.monitoring
        self.window["start_ns"] = clock()
        self.window["start_decode"] = d
        self.bound[0].record()
        if self.prof is not None:
            t = clock()
            self.prof.__enter__()
            self.window["profiler_start_cost_ns"] = clock() - t
        mon.set_events(OBS_TOOL_ID, mon.events.PY_UNWIND)
        for code in self.tags:
            mon.set_local_events(OBS_TOOL_ID, code, mon.events.PY_START | mon.events.PY_RETURN)
        self.state = "active"

    def _stop_window(self, reason):
        mon = sys.monitoring
        while self.stack:
            self._close(self.stack.pop(), "window_closed")
        for code in self.tags:
            mon.set_local_events(OBS_TOOL_ID, code, 0)
        mon.set_events(OBS_TOOL_ID, 0)
        self.bound[1].record()
        self.window["closed_event"] = True
        self.window["end_ns"] = clock()
        self.window["close_reason"] = reason
        self.window["end_decode"] = self.fwd_calls - 1
        if self.prof is not None:
            t = clock()
            self.prof.__exit__(None, None, None)
            self.window["profiler_stop_cost_ns"] = clock() - t
        self.state = "done"


def verify_teardown(model, dsv2):
    """Witness that no observation state survives before A2."""
    import torch
    mon = sys.monitoring
    out = dict(tool3=mon.get_tool(OBS_TOOL_ID), tool4=mon.get_tool(observer.TOOL_ID),
               profiler_enabled=bool(torch._C._autograd._profiler_enabled()),
               dash_infer_on=bool(dsv2._INFER["on"]),
               router_stage0=sorted({str(getattr(l.self_attn.dash_router, "stage0", None)) for l in model.model.layers}),
               fingerprint=model_fingerprint(model))
    out["ok"] = (out["tool3"] is None and out["tool4"] is None and not out["profiler_enabled"]
                 and not out["dash_infer_on"])
    return out
