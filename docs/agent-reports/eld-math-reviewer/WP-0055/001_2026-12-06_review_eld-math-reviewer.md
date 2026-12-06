# WP-0055 / 001: Independent Pre-Release Admission Review of Corrected Observer Harness (`d6e80a9b`)

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0055/001_2026-12-06_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` — WP-0055 (`eld-math-reviewer`, `/001`)
- Category: review
- Author / agent ID: `eld-math-reviewer` (independent non-author reviewer; uninvolved in authoring or amending the WP-0055 harness, supervisor, or accounting scripts)
- Actual model / effort: Gemini 4 Neon (`xhigh` requested per `INDEX.md`; `XHigh` selected in client; backend-applied effort not exposed), session `9332267c-0e28-494d-9f19-1d4c96684bc3`
- Execution environment: Google Antigravity CLI, Windows, code inspection and CPU-only Python 3.12.10 checks (zero GPU, NVML, torch runtime, model load, or OCR execution)
- Published by: `eld-coordinator` (unchanged on author's behalf)
- Timestamp: 2026-12-06T03:05:00Z
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0055-observer` (worktree `w052-math`)
- Base revision: `e329aaed3da8fa12c48d69738667bd0a326b39ab` (packet base); reviewer frozen expectations/checker at `532b87c65b35ed577d8b9b210190f55fae628ede`
- Deliverable revision: `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d` (corrected harness candidate, merged unchanged with `docs/coordination/WP-0055/` at review-worktree HEAD `790f6afcefc405cfa686346b18075014a6650ddb`)
- Previous report: None in WP-0055 (frozen pre-inspection specs in `docs/research/WP-0055/review/expectations.md` and `check_wp0055.py`)
- Related or reviewed reports: WP-0054 accepted paper `docs/research/WP-0054/Singleton-speed.typ` (`be2a0d20fdf7b2d697e9ea763c0dcdafa8276102`); initial harness by `eld-owner-probe` (Claude Opus 5.5, session `14415f78-b0ca-41fd-9bb9-a1058309ed30`); pre-run amendments and coordination scripts by `eld-coordinator` (Astra/xhigh, session `01a20a53-eec1-72c1-864c-9f8be8f4aff5`); ordinary-user tiny backend qualification `docs/coordination/WP-0055/returns/backend-01.json`
- Status: ready-for-review
- Next owner: `eld-coordinator`

---

## Verdict

**ADMIT — conditional on required pre-suite setup evidence** on exact corrected candidate `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d` (inspected alongside `docs/coordination/WP-0055/supervise.py` and `trace_account.py` at `790f6afcefc405cfa686346b18075014a6650ddb`).

All substantive pre-run blockers from the initial freeze are resolved in `d6e80a9b`:
1. Fresh `WindowObserver` per `B` call fixes the guaranteed `B2` reuse crash.
2. Primary synchronized `outer_sync_s` inclusively charges `B` observer construction, `arm()`, in-window Kineto profiling, `disarm_and_collect()`, Chrome trace export, and observer publication.
3. Peak VRAM accounting closes the `run_infer_multi` reset gap by taking `max(native, before_native, after_native)` against `8 GiB`.
4. Extra per-forward host timestamps on `A` were removed from `CommonMonitor`.
5. `qualify_window()` exercises two consecutive fresh PEP 669 + Kineto CUDA windows and teardown on inert tensor functions before any OCR load.

No remaining code defect blocks launching the bounded four-call suite once the three setup gates below pass.

---

## Required Pre-Suite Setup Evidence (Conditions of Admission)

Before issuing the sole four-call `suite` GPU lease, `eld-coordinator` must record passing receipts for:

1. **Exact CPU `preflight` (`wp55.py preflight` via `supervise.py` `cpu-preflight`, exit `0`):** `preflight.json` pinned to `d6e80a9b` (or its exact merged release commit) confirming Python `3.12.10` with `-I -B`, `"torch" not in sys.modules`, `audit_worker_environment` clean (`DASH_*` absent), exact exposed `SOURCE_SHA`/`SOURCE_RGB`, `WARMUP_SHA`/`WARMUP_RGB`, 32-package dependency lock, renderer identity, and reference peers.
2. **Exact two-window inert callback qualification (`wp55.py qualify` via `supervise.py` ordinary-user GPU job, exit `0`):** `qualify.json` recommending `kineto-cuda` and `actual-window-qualification.json` with `all_ok: true` across both consecutive windows (`inert-0`, `inert-1`: `reached=true`, `clean=true`, `value==3`, `tag_counts.inert_leaf==2`, empty `errors`/`anomalies`, `kernel_events >= 2`), plus offline `trace_account.py` verification that `wp55/inert_leaf` uniquely correlates to the captured CUDA kernels.
3. **Fresh pre-launch GPU occupancy census and sole lease:** ordinary interactive user token (`integrity_rid=8192`, non-elevated, non-admin), pinned worktree `cwd` matching `lease["worktree_commit"]`, clean `OUT` under the packet native directory, `>= 12 GiB` free VRAM headroom, and zero competing compute clients.

---

## Gate-by-Gate Audit (`d6e80a9bb6b10d7e3c28ae65c96117d491c3357d` & `790f6afcefc405cfa686346b18075014a6650ddb`)

| Requirement (`INDEX.md` / `WP-0054 §7` / `expectations.md`) | Status | Verified Implementation & Notes |
| --- | --- | --- |
| Unmodified read-only model, lock, kwargs, guards, streamer; no optimization switches | **Present** | `ObservedNative` reuses archived WP-0015 `Native` (`Generation` Win32 read-only handles, AST safety, module-cache verify, 32-package lock, BF16 check, `protocol.build_call_kwargs(1)`). `supervise.py` removes `CUBLAS_WORKSPACE_CONFIG` and thread caps and runs `probe.isolated_env(output)`. No model function is patched or wrapped. |
| Exposed inputs only; zero sealed data | **Present** | `wp55.py:41-45, 95-130` pins dense PDF `a2fd2c3d…2e159d64` (RGB `01ea630b…b2ce98c`), warm-up `A.pdf` `25c14530…` (RGB `a1899166…`), and WP-0015 dense reference peers. |
| Single resident process; strict `A, B, B, A`; separate load & excluded warm-up; no retries | **Present** | `wp55.py:51-52, 444-501`: cold load timed in `load.json`; `00-warmup` excluded from `summarize()` and reported under `summary["warmup"]`; exact 4-row order `01-A1`, `02-B1`, `03-B2`, `04-A2`; halts on exception/gate/teardown failure and marks remaining rows `"missing"`. |
| Complete raw-ID, stop, page, kwargs, kernel-path, and guard parity | **Present** | `wp55.py:266-299` checks all 12 parity keys (`window_token_ids` + `first_divergence`, `finish_reason`, pages, `prompt_len`, `raw_output`, `native_call_kwargs`, `kernel_path`, `forward_count`, `visual_tokens`, `page-001.json`, `raw-001.json`, and exact guard/stream counts: `ngram_guard == page_guard == n + 1 = 364`, `stream_put == n = 363`, verified against `modeling_unlimitedocr.py:1166-1195`). *Note:* `prediction_sha256` is not checked inside `parity()`, but is saved in `timing.json` and checked by `check_wp0055.py` in `/003`. |
| Synchronized inclusive outer clock + post-first clock + exact `<= 5%` gates | **Present** | `wp55.py:326-357` brackets `outer_sync_s` with `torch.cuda.synchronize()` around `WindowObserver` creation, `arm()`, `astra.document()`, `disarm_and_collect()`, and trace export; retains `inner_page_sync_s`, `page_elapsed_s`, `engine_s`, `native_infer_s`, and WP-0054 §6 `post_first_s` (`first_token → generate_end`). `summarize()` (`wp55.py:377-396`) implements exact `|A2-A1|/min(A1,A2) <= 0.05`, `|B1-A1|/A1 <= 0.05`, `|B2-A2|/A2 <= 0.05` on `outer_sync_s`, and reports `bb_spread` and all four spreads on secondary clocks. |
| Peak reserved VRAM `<= 8 GiB` | **Present** | `wp55.py:327, 342, 357, 368-371` takes `max(native_vram, reserved_before_native_bytes, reserved_after_native_bytes) <= 8 * 2**30` B (`8,589,934,592` B), preserving `cuda_max_allocated_bytes` alongside. |
| Warm wall limit `<= 120 s` per call (internal + external watchdog) | **Present** | Internal `time_ok = outer_sync_s <= 120.0` (`wp55.py:372`). External `supervise.py:49-59` polls durable `progress/*.json` every 2 s (`limit_s=120.0` on warm rows only, absent on `load`) using system-wide Windows QPC `perf_counter_ns()`. |
| Complete observer teardown after `B1` and before `A2` | **Present** | `wp55.py:483-493` halts after any `B` row if tool 3 or `_profiler_enabled()` remains live, and gates `04-A2` on `teardown-before-A2.json` (`tool3 is None`, `tool4 is None`, `not profiler_enabled`, `not dash_infer_on`, `same_parameter_storage`, `same_router_stage`). Verified against `dash_attention.py:931` and `modeling_deepseekv2.py:296-335` that `_uocr_generate`'s `finally` restores `router.stage0` to load-time `"indexer"`, so `same_router_stage` matches without false failure (while active `"head_cls"` during inference is enforced by `env_guard` + pinned `config.json` and directly witnessable in `window-trace.json`). |
| Sampled trace attribution & interval union | **Present** | `WindowObserver` captures raw `window-trace.json` (Kineto CPU+CUDA with `record_shapes=True`) for decode forwards `201` ($S = 480$, 32-aligned, 15 blocks, no `F.pad`) and `202` ($S = 481$, non-aligned, 16 blocks, `F.pad` active). `trace_account.py` computes exact Lebesgue interval union clipped to `[t0, t1]` and fails closed on ambiguous correlations (`len(assoc) != 1`), matching `backend-01.json` (`2/2` matched kernels on `torch 2.13.0+cu130`). |

---

## PEP 669 (`sys.monitoring`) Feasibility & B-Only vs Stock Monitoring Separation

1. **Tool ID 4 — Common monitoring on both `A` and `B` (`CommonMonitor(StageMonitor(InferenceMonitor))`, `wp55_observe.py:54-79`):**
   - **Q0 production stock (`workers/local_ocr/local_ocr/observer.py`):** 8 local `PY_START | PY_RETURN` targets (`infer`, `UnlimitedOCRModel.forward`, 4 save/eval tripwires, `_forward_triton`, `_forward_dense`) + global `EXCEPTION_HANDLED`.
   - **Archived WP-0015 `StageMonitor` (`docs/research/WP-0015/astra/native.py`):** +5 local targets (`_uocr_build_inputs`, `sam_model.forward` + sync, `projector.forward` + sync, `_uocr_generate`, `TextStreamer.put` for `first_token`/`last_token`).
   - **WP-0055 `CommonMonitor` delta (symmetric on `A` and `B`):** +2 local targets (`_uocr_no_repeat_ngram`, `_uocr_page_count_guard`) plus integer increment on already-monitored `TextStreamer.put`. No extra CUDA syncs, no tensor touches, and no per-forward host timestamps remain in `d6e80a9b` (728 tiny integer-increment callbacks/page symmetrically in `A` and `B`).
2. **Tool ID 3 — Strictly B-only (`WindowObserver`, `wp55_observe.py:162-405`):**
   - Outside the 2-step window: local `PY_START | PY_RETURN` on `_uocr_generate` and `UnlimitedOCRModel.forward` only.
   - Inside decode forwards `201..202` (`2/363 = 0.55%` of decode steps): enables local `PY_START | PY_RETURN` on 19 resolved decode/DASH/rotary/cache/MoE/guard/streamer targets + global `PY_UNWIND` + `torch.profiler.profile(CPU+CUDA, record_shapes=True)` + `record_function("wp55/<tag>")`, closing all tags, global `PY_UNWIND`, and the profiler at `PY_START` of decode forward `203`.
3. **Static & CPU verification:**
   - All 21 code objects (2 control + 19 B-only tags, including `@torch.no_grad()`-unwrapped functions via `functools.wraps` in `torch/utils/_contextlib.py` and `@staticmethod` `dash_attention._Entmax15.forward` invoked through `THPFunction_apply`) exist at the exact attribute paths in the pinned native sources and `transformers 4.52.1`, are mutually distinct (zero code collisions), and execute during decode steps `201..202`.
   - `torch._C._autograd._profiler_enabled()` is confirmed present in installed `torch/_C/_autograd.pyi:125`.
   - Pure-Python syntax compilation (`py_compile`) passed on `wp55.py`, `wp55_observe.py`, `supervise.py`, and `trace_account.py`, and a dual-tool PEP 669 test (simultaneous tool 3 + tool 4 on overlapping code objects with dynamic mid-callback `set_local_events` activation/deactivation and teardown) passed cleanly on the Q0 Python 3.12.10 interpreter.

---

## Non-Blocking Limitations & Operational Notes (Tracked for Setup and `/003`)

None of the items below corrupt the four-call measurements or saved raw evidence; they do not block admission, but govern how the chair executes setup and how `/003` interprets saved outputs:

1. **`summary.json` `all_admissible` does not inspect observer quality fields (`wp55.py:402`, `wp55_observe.py:237, 376`):** `gates["observer_windows_reached"]` checks only `observer.get("reached")` (`"start_ns" in self.window`, written before `self.prof.__enter__()`), not `errors == []`, `anomalies == []`, `missing_tags == []`, or `trace.kernel_events > 0`. All of those fields and `window-trace.json` are durably preserved; `/003` will require zero observer errors/anomalies, complete expected tag presence, and correlated CUDA kernels independently of `summary.json`.
2. **Supervisor `cwd` vs `PROTOCOL.md:10` & private `argv` scrubbing:** `WP-0049/supervise.py:126` asserts `git rev-parse HEAD == lease["worktree_commit"]` in `plan["cwd"]`, so `gpu` plans must set `cwd` to the pinned git worktree (not `OUT`); `wp55.py:92` keeps `cwd_is_out` diagnostic-only and `cwd_relative()` still avoids host prefixes. Because `preflight.json`, `suite-preflight.json`, and `qualify.json` record raw `sys.argv[1:]` (`wp55.py:138, 187`), keep those receipts private or scrub host paths before any public copy.
3. **Offline trace-accounting boundaries (`trace_account.py` & `N_DECODE = 2`):**
   - Sampling `d = 201, 202` covers `2/363` (`0.55%`) of decode steps with a 1:1 aligned:padded ratio ($S = 480$ vs $S = 481$), whereas a full page runs 31/32 padded steps; `/003` must analyze `S = 480` and `S = 481` separately without extrapolating blindly to the whole page or prefill.
   - `lm_head`, `.float()`, and `argmax` between `model_forward` return and `ngram_guard`/`stream_put` carry no `wp55/` tag and appear as `"outside tags"` in `trace_account.py` (still included in `device_interval_union_ms`/`kernel_union_ms` and directly inspectable by `cpu_op` name/shape in raw `window-trace.json`).
   - `trace_account.py:55` sorts per-lane tags by `ts` only (`(r[ts], -r[dur])` avoids outer/inner inversion if nested tags ever tie in start microsecond); offline refinement only.
4. **Minor stale doc line:** `PROTOCOL.md:78` still mentions per-forward host timestamps in `CommonMonitor`; `PROTOCOL.md:186` and `wp55_observe.py:54-79` accurately reflect their removal.

---

## Verification Executed

| Check | Environment & Revision | Actual Result |
| --- | --- | --- |
| Static line-by-line audit of `wp55.py`, `wp55_observe.py`, `PROTOCOL.md`, `supervise.py`, `trace_account.py` against pinned native sources (`modeling_unlimitedocr.py`, `modeling_deepseekv2.py`, `dash_attention.py`, `_sparse_base_impl.py`, `config.json`), `workers/local_ocr/*`, `docs/research/WP-0015/astra/*`, `docs/coordination/WP-0049/supervise.py`, and installed `torch`/`transformers` `.py`/`.pyi` sources | Code inspection only; `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d` / `790f6afcefc405cfa686346b18075014a6650ddb` | All gates, 21 monitoring targets, teardown paths, and clock/VRAM formulas verified; no admission blocker found. |
| `py_compile.compile(..., doraise=True)` on `wp55.py`, `wp55_observe.py`, `supervise.py`, `trace_account.py` | Q0 Python `3.12.10` `-I -B`, CPU-only, no `torch` import | `4/4` `SYNTAX OK`. |
| Dual-tool PEP 669 `sys.monitoring` check (tool 3 + tool 4 on overlapping code objects, mid-callback `set_local_events`, global `PY_UNWIND`, teardown to `None`) | Q0 Python `3.12.10` `-I -B`, CPU-only, no `torch` import | `RESULT: 15`, exact window events captured, `TOOL3: None`, `TOOL4: None`. |
| Device execution (`preflight`, `qualify`, `suite`, OCR) | Not run by reviewer | Coordinator-only per `INDEX.md` and WP-0055 scope. |

---

## Handoff

- **Next owner:** `eld-coordinator`.
- **Action:** Publish this unchanged `/001` report (`docs/agent-reports/eld-math-reviewer/WP-0055/001_2026-12-06_review_eld-math-reviewer.md`), execute the three required pre-suite setup checks (CPU `preflight`, ordinary-user two-window inert `qualify` + `trace_account.py` correlation check, and fresh occupancy census/sole lease), then launch the single bounded four-call suite (`A1, B1, B2, A2` + excluded warm-up) and hand the frozen saved outputs back to `eld-math-reviewer` for independent `/003` reproduction via `check_wp0055.py` and raw trace inspection.
- **Publication receipt:** Pending coordinator commit and push.
