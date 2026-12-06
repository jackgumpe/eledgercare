"""WP-0055 observer harness: preflight | qualify | suite. Interface and protocol: PROTOCOL.md.

Run with the Q0 interpreter as `python -I -B wp55.py <mode> ...` in the coordinator's isolated
environment (WP-0014 probe.isolated_env(OUT)), cwd OUT. Only the coordinator runs device modes.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
import traceback
from io import TextIOWrapper
from pathlib import Path
from time import perf_counter_ns as clock

for _stream in (sys.stdout, sys.stderr):      # TextStreamer prints generated text
    if isinstance(_stream, TextIOWrapper):
        _stream.reconfigure(encoding="utf-8", errors=_stream.errors)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ASTRA = ROOT / "docs/research/WP-0015/astra"
WP14 = ROOT / "docs/research/WP-0014/eld-latency-author"
WORKER = ROOT / "workers/local_ocr"
sys.path[:0] = [str(HERE), str(ASTRA), str(WP14), str(WORKER)]

from formats import digest, publish                                   # noqa: E402  (archived WP-0015)
from local_ocr import protocol, verify_runtime, worker                # noqa: E402
from local_ocr.env_guard import audit_worker_environment, current_process_create_filetime  # noqa: E402
from local_ocr.pdf_render import verify_renderer_identity             # noqa: E402
from native import GPU, LOCK_SHA, MANIFEST_SHA, MODEL, Q0             # noqa: E402

_spec = importlib.util.spec_from_file_location("wp55_astra_trial", ASTRA / "trial.py")
astra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(astra)          # archived render/stopwatch/publish boundary: astra.inputs, astra.document

PYTHON_VERSION = "3.12.10"
SOURCE_SHA = "a2fd2c3d5d3c4800fd8e47d2326ebcc4a98c95e395b6b2212358131a2e159d64"
SOURCE_RGB = "01ea630bb7ae73deb5d6a305327d741692cf5508b3dd657f9bb56494fb2ce98c"
WARMUP_SHA = "25c14530845cad96329b528f860032c27a1259ed46de3ccb56f0e57730aa0858"
WARMUP_RGB = "a189916661ad64469762ea65a693b49c0d59ca2508df2742cc5d92b60f7dd18d"
DEFAULT_WARMUP = WP14 / "A.pdf"
REF_IDS, REF_PROMPT, REF_FORWARDS, REF_KERNEL_PATH = 363, 279, 364, "triton_import_failed_dense_fallback"
VRAM_GATE_BYTES = 8 * 2**30
CALL_LIMIT_S = 120.0
SPREAD_GATE = 0.05
# Exactly one excluded warm-up and four measured rows; no retries anywhere.
SCHEDULE = (("00-warmup", "warmup", False), ("01-A1", "A", False), ("02-B1", "B", True),
            ("03-B2", "B", True), ("04-A2", "A", False))
SUITE_NAMES = ("suite-preflight.json", "suite-preflight-failed.json", "progress", "rows", "load.json",
               "load-failed.json", "observer-plan.json", "teardown-before-A2.json", "summary.json")
HARNESS_FILES = ("wp55.py", "wp55_observe.py", "PROTOCOL.md")
REUSED_FILES = (ASTRA / "native.py", ASTRA / "trial.py", ASTRA / "formats.py", WP14 / "generation.py", WP14 / "probe.py")


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def rel(path):
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(path).name                    # never publish host paths outside the repository


def file_sha(path):
    return digest(Path(path).read_bytes())


def read_json(path):
    return json.loads(Path(path).read_bytes())


# ---------------------------------------------------------------- preflight (no torch import)
def preflight(args, out: Path) -> dict:
    checks = {}

    def check(name, ok, detail=None):
        checks[name] = dict(ok=bool(ok), detail=detail)
        if not ok:
            raise ValueError(f"preflight check failed: {name}: {detail}")

    check("interpreter", sys.version.split()[0] == PYTHON_VERSION and sys.flags.isolated == 1
          and sys.flags.dont_write_bytecode == 1, dict(version=sys.version.split()[0],
          isolated=sys.flags.isolated, dont_write_bytecode=sys.flags.dont_write_bytecode))
    check("no_torch_or_hf_imported", not ({"torch", "transformers", "huggingface_hub"} & set(sys.modules)))
    audit_worker_environment(dict(os.environ), run_dir=out, readonly_q0_root=Q0, leased_gpu_uuid=GPU)
    check("environment_audit", True, dict(DASH_STAGE0=os.environ.get("DASH_STAGE0"), cwd_is_out=Path.cwd().resolve() == out.resolve()))
    check("model_dir_present", MODEL.is_dir())

    src = Path(args.source)
    check("source_pdf", src.is_file() and file_sha(src) == SOURCE_SHA, dict(sha256=file_sha(src) if src.is_file() else None))
    warm = Path(args.warmup)
    check("warmup_pdf", warm.is_file() and file_sha(warm) == WARMUP_SHA, dict(sha256=file_sha(warm) if warm.is_file() else None))

    ref_path = Path(args.ref)
    ref = read_json(ref_path)
    ref_page = read_json(ref_path.parent / "page-001.json")
    ref_raw = read_json(ref_path.parent / "raw-001.json")
    ids = ref.get("window_token_ids") or []
    check("reference_window", ref.get("source_sha256") == SOURCE_SHA and ref.get("finish_reason") == "stop"
          and len(ids) == REF_IDS and ref.get("prompt_len") == REF_PROMPT and ref.get("forward_count") == REF_FORWARDS
          and ref.get("kernel_path") == REF_KERNEL_PATH and ref.get("num_pages_out") == ref.get("expected_pages") == 1,
          dict(ids=len(ids), prompt_len=ref.get("prompt_len"), forward_count=ref.get("forward_count")))
    check("reference_kwargs", ref.get("native_call_kwargs") == protocol.build_call_kwargs(1))
    check("reference_peers", ref_raw.get("token_ids") == ids and ref_raw.get("rgb_sha256") == SOURCE_RGB
          and ref_page.get("source_sha256") == SOURCE_SHA and ref_page.get("page") == 1)

    lock, lock_sha = verify_runtime.load_json_checked(protocol.DEPENDENCY_LOCK_PATH, LOCK_SHA, "lock")
    _, manifest_sha = verify_runtime.load_json_checked(protocol.MODEL_MANIFEST_PATH, MANIFEST_SHA, "manifest")
    rt = worker.RealTorchRuntime()
    deps = verify_runtime.verify_dependency_lock(lock, accepted_provenance_exceptions=["torchvision-local-sha256-TOFU"],
                                                 installed_distributions=rt.installed_distributions(),
                                                 is_importable_fn=rt.is_importable)
    check("dependency_lock", True, deps)
    renderer = verify_renderer_identity(rt.import_pdfium(), rt.dist_version, lock)
    check("renderer", True, renderer)
    import pypdfium2
    for label, pdf, rgb in (("source_raster", src, SOURCE_RGB), ("warmup_raster", warm, WARMUP_RGB)):
        with pypdfium2.PdfDocument(pdf.read_bytes()) as doc:
            rows = astra.inputs(doc, 0, len(doc), dict(rgb_sha256=[rgb]))
        for r in rows:
            r["image"].close()
        check(label, len(rows) == 1 and rows[0]["rgb_sha256"] == rgb,
              dict(rgb_sha256=rows[0]["rgb_sha256"], width=rows[0]["width"], height=rows[0]["height"]))
    check("no_torch_after_cpu_checks", "torch" not in sys.modules)

    versions = {}
    for name in ("torch", "transformers", "tokenizers", "safetensors", "accelerate", "numpy", "pillow", "pypdfium2"):
        try:
            versions[name] = rt.dist_version(name)
        except Exception:                                   # noqa: BLE001
            versions[name] = None
    return dict(utc=utc(), pid=os.getpid(), creation_filetime=current_process_create_filetime(), argv=sys.argv[1:],
                checks=checks, versions=versions, python=sys.version, lock_sha256=lock_sha, manifest_sha256=manifest_sha,
                renderer=renderer, worker_source_sha256=protocol.compute_worker_source_sha256(),
                harness_sha256={n: file_sha(HERE / n) for n in HARNESS_FILES if (HERE / n).exists()},
                reused_sha256={rel(p): file_sha(p) for p in REUSED_FILES},
                inputs=dict(source=dict(file=rel(src), sha256=SOURCE_SHA, rgb_sha256=SOURCE_RGB),
                            warmup=dict(file=rel(warm), sha256=WARMUP_SHA, rgb_sha256=WARMUP_RGB),
                            reference=dict(file=rel(ref_path), sha256=file_sha(ref_path),
                                           page_sha256=file_sha(ref_path.parent / "page-001.json"),
                                           raw_sha256=file_sha(ref_path.parent / "raw-001.json"))),
                out_entries_before=sorted(p.name for p in out.iterdir()))


# ---------------------------------------------------------------- qualify (tiny, no model)
def qualify_window(out):
    """Exercise real B-arm activation/cleanup on inert tensor functions, without constructing OCR."""
    import torch
    from wp55_observe import WindowObserver, FIRST_DECODE, N_DECODE, code_of
    def leaf(x):
        return x + 1
    def forward(x, step):
        return leaf(x) if FIRST_DECODE <= step < FIRST_DECODE+N_DECODE else x
    def generate(x):
        for step in range(FIRST_DECODE+N_DECODE+2):
            x=forward(x, step)
        return x
    rows=[]
    for unit in range(2):
        obs=WindowObserver.__new__(WindowObserver)
        obs.torch,obs.backend,obs.use_kineto,obs.use_tag_events=torch,"kineto-cuda",True,False
        obs.gen_code,obs.fwd_code,obs.tags,obs.state=code_of(generate),code_of(forward),{code_of(leaf):"inert_leaf"},"idle"
        x=torch.ones(1,device="cuda")
        obs.arm()
        try:
            result=generate(x)
        finally:
            record=obs.disarm_and_collect(out/f"inert-{unit}")
        record["value"]=result.item()
        record["clean"]=sys.monitoring.get_tool(3) is None and not torch._C._autograd._profiler_enabled()
        record["ok"]=(record["reached"] and record["clean"] and record["value"]==3
                      and record["tag_counts"].get("inert_leaf")==N_DECODE
                      and not record["errors"] and not record["anomalies"]
                      and record["trace"]["kernel_events"]>=2)
        rows.append(record)
    publish(out/"actual-window-qualification.json",dict(rows=rows, all_ok=all(r["ok"] for r in rows)))
    return all(r["ok"] for r in rows)


def qualify(out: Path) -> int:
    rec = dict(utc=utc(), argv=sys.argv[1:], tests={})
    try:
        audit_worker_environment(dict(os.environ), run_dir=out, readonly_q0_root=Q0, leased_gpu_uuid=GPU)
        import torch
        rec.update(torch=torch.__version__, cuda=torch.version.cuda, cuda_available=torch.cuda.is_available(),
                   device=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                   tool3_free=sys.monitoring.get_tool(3) is None)
        a = torch.ones((256, 256), device="cuda")
        (a @ a).sum().item()
        for name, acts in (("kineto-cuda", [torch.profiler.ProfilerActivity.CPU, torch.profiler.ProfilerActivity.CUDA]),
                           ("kineto-cpu", [torch.profiler.ProfilerActivity.CPU])):
            try:
                t = clock()
                with torch.profiler.profile(activities=acts, record_shapes=True) as prof:
                    with torch.autograd.profiler.record_function("wp55/qualify"):
                        b = torch.cat([a @ a, a])
                    torch.cuda.synchronize()
                path = out / f"qualify-{name}-trace.json"
                prof.export_chrome_trace(str(path))
                cats = {}
                for e in json.loads(path.read_bytes()).get("traceEvents", []):
                    if isinstance(e, dict):
                        cats[e.get("cat", "")] = cats.get(e.get("cat", ""), 0) + 1
                rec["tests"][name] = dict(ok=True, category_counts=cats, kernel_events=cats.get("kernel", 0),
                                          user_annotations=cats.get("user_annotation", 0), wall_ns=clock() - t)
                del b
            except Exception as exc:                        # noqa: BLE001
                rec["tests"][name] = dict(ok=False, error=repr(exc))
        try:
            e0, e1 = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
            e0.record()
            c = a @ a
            e1.record()
            torch.cuda.synchronize()
            rec["tests"]["events"] = dict(ok=True, elapsed_ms=e0.elapsed_time(e1))
            del c
        except Exception as exc:                            # noqa: BLE001
            rec["tests"]["events"] = dict(ok=False, error=repr(exc))
        rec["profiler_enabled_after"] = bool(torch._C._autograd._profiler_enabled())
        t = rec["tests"]
        rec["recommended_backend"] = ("kineto-cuda" if t.get("kineto-cuda", {}).get("kernel_events", 0) > 0
                                      and t["kineto-cuda"].get("user_annotations", 0) > 0
                                      else "kineto-cpu" if t.get("kineto-cpu", {}).get("ok") and t.get("events", {}).get("ok")
                                      else "events" if t.get("events", {}).get("ok") else None)
        status = 0 if qualify_window(out) else 3
    except Exception as exc:                                # noqa: BLE001
        rec.update(error=repr(exc), traceback=traceback.format_exc())
        status = 2
    publish(out / "qualify.json", rec)
    return status


# ---------------------------------------------------------------- suite
class Progress:
    def __init__(self, folder: Path):
        self.folder, self.seq = folder, 0

    def mark(self, step, phase, **extra):
        self.seq += 1
        publish(self.folder / f"{self.seq:02d}-{step}-{phase}.json",   # fsync + write-through rename (durable)
                dict(step=step, phase=phase, utc=utc(), ns=clock(), pid=os.getpid(), **extra))


def cwd_relative(path):
    """astra.document records request["pdf"] in timing.json; keep host prefixes out of evidence."""
    try:
        return os.path.relpath(Path(path).resolve(), Path.cwd())
    except ValueError:                                      # different drive
        return str(Path(path).resolve())


def request_for(arm, args):
    if arm == "warmup":
        return dict(label="warmup", pdf=cwd_relative(args.warmup), pages=1, warmup=True, sha256=WARMUP_SHA,
                    rgb_sha256=[WARMUP_RGB], mode="native")
    return dict(label="dense", pdf=cwd_relative(args.source), pages=1, warmup=False, sha256=SOURCE_SHA,
                rgb_sha256=[SOURCE_RGB], mode="native")


def parity(folder: Path, ref_path: Path) -> dict:
    ref = read_json(ref_path)
    ref_page = read_json(ref_path.parent / "page-001.json")
    ref_raw = read_json(ref_path.parent / "raw-001.json")
    win = read_json(folder / "window-001.json") if (folder / "window-001.json").exists() else None
    if win is None:
        return dict(exact=False, missing="window-001.json")
    page = read_json(folder / "page-001.json") if (folder / "page-001.json").exists() else None
    raw = read_json(folder / "raw-001.json") if (folder / "raw-001.json").exists() else None
    calls = win.get("wp55_common_calls") or {}
    n = len(win.get("window_token_ids") or [])
    p = dict(
        token_ids=win.get("window_token_ids") == ref["window_token_ids"],
        first_divergence=next((i for i, (x, y) in enumerate(zip(win.get("window_token_ids") or [], ref["window_token_ids"])) if x != y), None),
        id_count=n,
        finish_reason=win.get("finish_reason") == ref["finish_reason"],
        pages=(win.get("num_pages_out"), win.get("expected_pages")) == (ref["num_pages_out"], ref["expected_pages"]),
        prompt_len=win.get("prompt_len") == ref["prompt_len"],
        raw_output=win.get("raw_output") == ref["raw_output"],
        kwargs=win.get("native_call_kwargs") == ref["native_call_kwargs"],
        kernel_path=win.get("kernel_path") == ref["kernel_path"],
        forward_count=win.get("forward_count") == ref["forward_count"],
        visual_tokens=win.get("visual_tokens") == ref["visual_tokens"],
        page_link=page is not None and page == ref_page,
        raw_page=raw is not None and all(raw.get(k) == ref_raw.get(k) for k in
                                         ("page", "points", "rgb_sha256", "width", "height", "source_sha256",
                                          "raw_output", "token_ids", "token_classes", "token_count")),
        guard_calls_expected=calls.get("ngram_guard") == calls.get("page_guard") == n + 1 and calls.get("stream_put") == n,
        guard_calls=calls,
    )
    keys = ("token_ids", "finish_reason", "pages", "prompt_len", "raw_output", "kwargs", "kernel_path",
            "forward_count", "visual_tokens", "page_link", "raw_page", "guard_calls_expected")
    p["exact"] = all(p[k] for k in keys)
    return p


def clocks(call: dict, folder: Path) -> dict:
    win = read_json(folder / "window-001.json") if (folder / "window-001.json").exists() else {}
    tim = read_json(folder / "timing.json") if (folder / "timing.json").exists() else {}
    m = win.get("clock_marks_ns") or {}
    return dict(
        outer_sync_s=(call["sync_end_ns"] - call["sync_begin_ns"]) / 1e9,
        page_elapsed_s=tim.get("elapsed_s"),
        engine_s=(win["engine_end_ns"] - win["engine_begin_ns"]) / 1e9 if "engine_end_ns" in win else None,
        native_infer_s=win["native_infer_ms"] / 1e3 if "native_infer_ms" in win else None,
        post_first_s=(m["generate_end"] - m["first_token"]) / 1e9 if {"generate_end", "first_token"} <= set(m) else None,
        first_token_after_generate_start_s=(m["first_token"] - m["generate_start"]) / 1e9 if {"first_token", "generate_start"} <= set(m) else None,
        inner_page_sync_s=(call["page_end_ns"]-call["page_begin_ns"])/1e9,
        vram=win.get("vram"))


def run_row(name, arm, observed, args, eng, renderer, rows: Path, obs, ref_path):
    import torch
    from wp55_observe import model_fingerprint
    folder = rows / name
    req = request_for(arm, args)
    call = dict(row=name, arm=arm, observed=observed, request=dict(req, pdf=rel(req["pdf"])),
                tool3_before=sys.monitoring.get_tool(3), tool4_before=sys.monitoring.get_tool(4))
    status, error = "completed", None
    obs_summary = None
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    call["sync_begin_ns"] = clock()
    if observed:
        from wp55_observe import WindowObserver
        obs = WindowObserver(eng.model, args.backend)
        try:
            obs.arm()
        except Exception as exc:                            # noqa: BLE001 - no page call is issued
            call.update(status="failed", error=dict(error=repr(exc), traceback=traceback.format_exc()),
                        reason="observer arm failed; page call not issued",
                        clocks=dict(outer_sync_s=None), gates=dict(vram_ok=False, time_ok=False))
            publish(rows / (name + ".call.json"), call)
            return call
    torch.cuda.synchronize()
    call["page_begin_ns"] = clock()
    call["reserved_before_native_bytes"] = torch.cuda.max_memory_reserved()
    try:
        call["timing"] = astra.document(req, eng, folder, renderer)
    except Exception as exc:                                # noqa: BLE001
        status, error = "failed", dict(error=repr(exc), traceback=traceback.format_exc())
    finally:
        torch.cuda.synchronize()
        call["page_end_ns"] = clock()
        if observed:
            try:
                obs_summary = obs.disarm_and_collect(rows / (name + ".observer"))
            except Exception as exc:                        # noqa: BLE001
                obs_summary = dict(collect_error=repr(exc), traceback=traceback.format_exc())
        torch.cuda.synchronize()
        call["sync_end_ns"] = clock()
        call["reserved_after_native_bytes"] = torch.cuda.max_memory_reserved()
    if error:
        publish((folder / "failure.json") if folder.exists() else rows / (name + ".failure.json"),
                dict(status="failed", request=call["request"], **error))
    call.update(status=status, error=error, clocks=clocks(call, folder),
                parity=parity(folder, ref_path) if arm != "warmup" else None,
                observer=None if obs_summary is None else {k: v for k, v in obs_summary.items() if k != "records"},
                fingerprint_after=model_fingerprint(eng.model),
                dash_infer_on_after=bool(obs.dsv2._INFER["on"]),
                tool3_after=sys.monitoring.get_tool(3), tool4_after=sys.monitoring.get_tool(4))
    c = call["clocks"]
    reserved = (c.get("vram") or {}).get("cuda_max_reserved_bytes")
    if reserved is not None:
        reserved = max(reserved, call["reserved_before_native_bytes"], call["reserved_after_native_bytes"])
    call["gates"] = dict(vram_reserved_bytes=reserved, vram_ok=reserved is not None and reserved <= VRAM_GATE_BYTES,
                         outer_s=c["outer_sync_s"], time_ok=c["outer_sync_s"] <= CALL_LIMIT_S)
    publish(rows / (name + ".call.json"), call)
    return call


def rel_diff(x, base):
    return abs(x - base) / base if (x is not None and base) else None


def summarize(results: dict, backend, load, teardown) -> dict:
    def clk(row, key):
        r = results.get(row) or {}
        return (r.get("clocks") or {}).get(key) if r.get("status") == "completed" else None

    gates, report = {}, {}
    for key in ("outer_sync_s", "post_first_s", "page_elapsed_s", "native_infer_s"):
        a1, b1, b2, a2 = (clk(r, key) for r in ("01-A1", "02-B1", "03-B2", "04-A2"))
        report[key] = dict(A1=a1, B1=b1, B2=b2, A2=a2,
                           aa_spread=rel_diff(max(a1, a2), min(a1, a2)) if a1 and a2 else None,
                           ab_order=rel_diff(b1, a1), ba_order=rel_diff(b2, a2),
                           bb_spread=rel_diff(max(b1, b2), min(b1, b2)) if b1 and b2 else None)
    o = report["outer_sync_s"]
    gates["aa_spread_le_5pct"] = o["aa_spread"] is not None and o["aa_spread"] <= SPREAD_GATE
    gates["ab_order_le_5pct"] = o["ab_order"] is not None and o["ab_order"] <= SPREAD_GATE
    gates["ba_order_le_5pct"] = o["ba_order"] is not None and o["ba_order"] <= SPREAD_GATE
    measured = ("01-A1", "02-B1", "03-B2", "04-A2")
    gates["four_of_four_completed"] = all((results.get(r) or {}).get("status") == "completed" for r in measured)
    gates["parity_exact_all"] = all(((results.get(r) or {}).get("parity") or {}).get("exact") for r in measured)
    gates["vram_le_8gib_all"] = all(((results.get(r) or {}).get("gates") or {}).get("vram_ok") for r in measured)
    gates["time_le_120s_all"] = all(((results.get(r) or {}).get("gates") or {}).get("time_ok") for r in measured)
    gates["observer_windows_reached"] = all(((results.get(r) or {}).get("observer") or {}).get("reached") for r in ("02-B1", "03-B2"))
    gates["teardown_ok"] = bool(teardown and teardown.get("ok"))
    gates["all_admissible"] = all(gates.values())
    unknowns = sorted({u for r in ("02-B1", "03-B2") for u in (((results.get(r) or {}).get("observer") or {}).get("unknowns") or [])})
    unknowns += ["causal observer overhead (B minus A mixes run variation and observation)",
                 "within-order variance (one call per arm per order)",
                 "routing/position witnesses beyond guard call counts and output parity"]
    return dict(utc=utc(), backend=backend, load_s=(load or {}).get("elapsed_s"),
                rows={k: dict(status=v.get("status"), reason=v.get("reason"), clocks=v.get("clocks"),
                              parity_exact=(v.get("parity") or {}).get("exact"), gates=v.get("gates"))
                      for k, v in results.items()},
                report=report, gates=gates,
                missing=[k for k, v in results.items() if v.get("status") != "completed"],
                excesses={k: v["gates"] for k, v in results.items()
                          if v.get("gates") and not (v["gates"]["vram_ok"] and v["gates"]["time_ok"])},
                unknowns=unknowns)


def suite(args, out: Path) -> int:
    if args.backend not in ("kineto-cuda", "kineto-cpu", "events"):
        raise SystemExit("unknown backend")
    clash = [n for n in SUITE_NAMES if (out / n).exists()]
    if clash:
        raise SystemExit(f"output names already present: {clash}")
    progress_dir, rows = out / "progress", out / "rows"
    progress_dir.mkdir()
    rows.mkdir()
    progress = Progress(progress_dir)
    progress.mark("preflight", "start")
    try:
        pre = preflight(args, out)
        pre["backend"] = args.backend
        publish(out / "suite-preflight.json", pre)
    except Exception as exc:                                # noqa: BLE001
        publish(out / "suite-preflight-failed.json", dict(error=repr(exc), traceback=traceback.format_exc()))
        progress.mark("preflight", "end", status="failed")
        return 2
    progress.mark("preflight", "end", status="ok")

    rt = worker.RealTorchRuntime()
    lock, _ = verify_runtime.load_json_checked(protocol.DEPENDENCY_LOCK_PATH, LOCK_SHA, "lock")
    renderer = verify_renderer_identity(rt.import_pdfium(), rt.dist_version, lock)
    progress.mark("load", "start")
    t = clock()
    try:
        from wp55_observe import ObservedNative, WindowObserver, model_fingerprint, verify_teardown
        eng = ObservedNative(out)
    except Exception as exc:                                # noqa: BLE001
        publish(out / "load-failed.json", dict(error=repr(exc), traceback=traceback.format_exc(),
                                               elapsed_s=(clock() - t) / 1e9))
        progress.mark("load", "end", status="failed")
        return 3
    load = dict(elapsed_s=(clock() - t) / 1e9, renderer=renderer, **eng.info)
    publish(out / "load.json", load)
    progress.mark("load", "end", status="ok", elapsed_s=load["elapsed_s"])

    results, teardown, halted = {}, None, None
    try:
        obs = WindowObserver(eng.model, args.backend)
        if sys.monitoring.get_tool(3) is not None or sys.monitoring.get_tool(4) is not None:
            raise RuntimeError("monitoring tool ids 3/4 not free")
        publish(out / "observer-plan.json", dict(plan=obs.plan(REF_PROMPT), fingerprint=model_fingerprint(eng.model)))
    except Exception as exc:                                # noqa: BLE001
        publish(out / "observer-plan.json", dict(error=repr(exc), traceback=traceback.format_exc()))
        halted = "observer resolution failed before warm-up"
        obs = None
    try:
        import torch
        initial_state = verify_teardown(eng.model, obs.dsv2) if obs is not None else None
        for name, arm, observed in SCHEDULE:
            if halted:
                results[name] = dict(status="missing", reason=halted)
                continue
            progress.mark(name, "start", arm=arm, limit_s=CALL_LIMIT_S)
            call = run_row(name, arm, observed, args, eng, renderer, rows, obs, Path(args.ref))
            results[name] = call
            progress.mark(name, "end", status=call["status"], outer_s=call["clocks"]["outer_sync_s"])
            if call["status"] != "completed":
                halted = f"halted after {name}: {call['status']}"
            elif not (call["gates"]["vram_ok"] and call["gates"]["time_ok"]):
                halted = f"halted after {name}: resource gate"
            if observed and not halted and (sys.monitoring.get_tool(3) is not None or
                    torch._C._autograd._profiler_enabled()):
                halted = "live observer state after observed call"
            if name == "03-B2" and not halted:
                teardown = verify_teardown(eng.model, obs.dsv2)
                teardown["same_parameter_storage"] = teardown["fingerprint"] == initial_state["fingerprint"]
                teardown["same_router_stage"] = teardown["router_stage0"] == initial_state["router_stage0"]
                teardown["ok"] &= teardown["same_parameter_storage"] and teardown["same_router_stage"]
                publish(out / "teardown-before-A2.json", teardown)
                if not teardown["ok"]:
                    halted = "teardown verification failed before A2"
    finally:
        eng.close()
        summary = summarize({k: v for k, v in results.items() if k != "00-warmup"}, args.backend, load, teardown)
        summary["warmup"] = {k: (results.get("00-warmup") or {}).get(k) for k in ("status", "reason", "clocks", "gates")}
        summary["halted"] = halted
        publish(out / "summary.json", summary)
        progress.mark("suite", "end", halted=halted)
    return 0 if not halted else 4


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("preflight", "qualify", "suite"))
    p.add_argument("--out", required=True, type=Path, help="existing coordinator-owned run directory (env caches inside)")
    p.add_argument("--source", type=Path, help="exposed dense PDF (sha256 a2fd2c3d...)")
    p.add_argument("--ref", type=Path, help="archived ordinary WP-0015 dense window-001.json (peers alongside)")
    p.add_argument("--warmup", type=Path, default=DEFAULT_WARMUP, help="WP-0014 A.pdf (excluded warm-up)")
    p.add_argument("--backend", choices=("kineto-cuda", "kineto-cpu", "events"), help="suite: B observation backend")
    args = p.parse_args()
    out = args.out.resolve()
    if not out.is_dir():
        p.error("--out must be an existing directory")
    if args.mode == "qualify":
        return qualify(out)
    if not (args.source and args.ref):
        p.error("--source and --ref are required")
    if args.mode == "preflight":
        try:
            publish(out / "preflight.json", preflight(args, out))
            return 0
        except Exception as exc:                            # noqa: BLE001
            publish(out / "preflight-failed.json", dict(error=repr(exc), traceback=traceback.format_exc()))
            return 2
    if not args.backend:
        p.error("suite requires --backend")
    return suite(args, out)


if __name__ == "__main__":
    sys.exit(main())
