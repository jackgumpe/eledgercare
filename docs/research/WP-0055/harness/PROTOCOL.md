# WP-0055 observer harness: usage and frozen protocol

- **Author:** eld-owner-probe, the sole author of this harness. Claude Code session `14415f78-b0ca-41fd-9bb9-a1058309ed30`, Anthropic Claude Opus 5.5 (`claude-opus-5-5`). High effort was requested; the effort actually applied is not exposed.
- **Status:** written by source inspection only. The author had no shell, so nothing has been executed: not even an import or syntax check. The coordinator's `preflight` is the first execution.
- **Review:** this harness has no independent-review claim. eld-math-reviewer inspects it before release.
- **Governing documents:** WP-0054 §7, plus the WP-0055 reservation in INDEX.md.

## 1. Commands (coordinator only)

All modes use the Q0 interpreter. The working directory is the run directory OUT, and the environment is the coordinator's isolated environment for OUT (the same construction as WP-0014 `probe.isolated_env(OUT)`: offline Hugging Face flags, `CUDA_VISIBLE_DEVICES=<leased UUID>`, `CUDA_DEVICE_ORDER=PCI_BUS_ID`, and every cache variable under `OUT/cache`). Redirect stdout and stderr into OUT; TextStreamer prints the generated text there.

```
<q0-python> -I -B docs/research/WP-0055/harness/wp55.py preflight --out OUT --source SRC --ref REF [--warmup WARM]
<q0-python> -I -B docs/research/WP-0055/harness/wp55.py qualify   --out OUT
<q0-python> -I -B docs/research/WP-0055/harness/wp55.py suite     --out OUT --source SRC --ref REF --backend B [--warmup WARM]
```

| Argument | Meaning |
| --- | --- |
| `--out` | An existing coordinator-owned directory that already contains the environment's `cache/`. In suite mode, none of the output names below may exist yet. |
| `--source` | The exposed dense PDF. SHA-256 `a2fd2c3d…2e159d64`, 300-dpi RGB `01ea630b…b2ce98c`. |
| `--ref` | `docs/research/WP-0015/carbon-evidence/carbon-dense-ab/segment-01-native/02-dense-native/window-001.json`. Its peers `page-001.json` and `raw-001.json` are read from the same folder. |
| `--warmup` | Defaults to WP-0014 `A.pdf` (SHA-256 `25c14530…`, RGB `a1899166…`). Used only for the single excluded warm-up. |
| `--backend` | One of `kineto-cuda`, `kineto-cpu` or `events`. The coordinator chooses it from `qualify` or its own setup test (see §5). |

**Exit codes:**

| Code | Meaning |
| --- | --- |
| 0 | All five calls completed. Parity and gates may still fail; read `summary.json`. |
| 2 | Preflight failed. No model was loaded. |
| 3 | Load failed. |
| 4 | Halted. Some rows are missing; see the reasons. |

**Process boundaries:**

- Exactly one suite process at a time.
- The coordinator runs the per-call watchdog externally, with a 120 s limit per warm call. The harness writes durable start/end markers for it to watch.
- The harness never retries and never issues an extra call.

## 2. What each mode does

**`preflight`** imports no torch, transformers or model, and writes `preflight.json`, or `preflight-failed.json` on failure. It checks:

- the interpreter is 3.12.10 and was started with `-I -B`;
- the WP-0014/F2 environment audit passes, so all `DASH_*` variables are absent and the `head_cls` stage comes from the checkpoint;
- the model directory is present;
- the source and warm-up PDF digests;
- the reference window (363 IDs, `stop`, prompt 279, 364 forwards, dense-fallback kernel path, 1 page) and its peers;
- the kwargs equal `protocol.build_call_kwargs(1)`;
- the lock and manifest digests, and the 32-package dependency lock, with no forbidden importable modules;
- the renderer identity;
- both 300-dpi RGB raster digests, using the archived `astra.inputs`.

It also records harness, reused-code and worker-source digests and distribution versions. Any failure stops the run before any load, warm-up or measurement.

**`qualify`** is optional device work with no model. It runs tiny 256×256 tensors under kineto CPU+CUDA, kineto CPU, and same-stream CUDA events. It reports trace category counts (kernel and user annotation) and a recommended backend in `qualify.json`, and writes `qualify-*-trace.json`.

**`suite`** does the following:

1. Repeats preflight and writes `suite-preflight.json`.
2. Performs the cold native load, timed separately in `load.json`. This reuses the archived WP-0015 astra `Native`: the lock, manifest, platform and GPU checks, the Generation read-only pin, `worker.RealTorchRuntime.load_model`, the module-cache verification, and the BF16 check.
3. Resolves the observer's targets against the live model, failing closed, and writes `observer-plan.json`.
4. Runs the frozen schedule in one resident process:

| Row | Input | Arm | Counted |
| --- | --- | --- | --- |
| 00-warmup | A.pdf | A | Excluded; reported separately |
| 01-A1 | dense | A | Order AB |
| 02-B1 | dense | B | Order AB |
| 03-B2 | dense | B | Order BA |
| 04-A2 | dense | A | Order BA |

## 3. The page call and its clocks

Each row calls the archived `astra.document(request, engine, folder, renderer)` unchanged. It reads the PDF and checks its hash, renders the page through `astra.inputs` (with an RGB digest gate), runs `engine.read`, then publishes `window-001.json`, `raw-001.json`, `page-001.json`, `prediction.json` and `timing.json` with fsync.

The engine is `ObservedNative`, the archived `Native.read` body with one change. It uses `CommonMonitor`: the archived StageMonitor plus counters of `_uocr_no_repeat_ngram`, `_uocr_page_count_guard` and `TextStreamer.put` calls, and host timestamps at the start and return of every model forward. The archived StageMonitor's two `torch.cuda.synchronize()` calls at vision start and end are kept. The arithmetic, streamer, guards, kwargs, kernel path and numeric route are identical in A and B.

| Clock (in `rows/NN.call.json` → `clocks`) | Boundary |
| --- | --- |
| `outer_sync_s` (**gated**) | Synchronized start before B observer creation/arm (or the corresponding A boundary), through document publication, disarm, trace export and synchronized return. The inner synchronized stock document interval is also retained. |
| `page_elapsed_s` | Archived astra `accepted_ns` → `document_committed_ns`, nested in the outer clock. |
| `engine_s` | `engine_begin_ns` → `engine_end_ns` around `engine.read`. |
| `native_infer_s` | `RealTorchRuntime.run_infer_multi`: synchronize → `infer_multi` → synchronize. |
| `post_first_s` | First `TextStreamer.put` start → `_uocr_generate` return, using StageMonitor's `first_token`/`generate_end` marks. This is the same definition as WP-0054 §6, where the archive gives 36.051 and 39.837 s. |

## 4. The B arm: observation only

The B arm uses `WindowObserver`, a separate `sys.monitoring` tool (id 3). The worker observer is tool 4.

**Armed around the inner page call (inside the outer clock):** PY_START and PY_RETURN on `_uocr_generate` and on `UnlimitedOCRModel.forward` only. The forward counter resets when generation starts; decode forward *d* is call *d*+1.

**The window:**

- It opens at the PY_START of decode forward **201** and closes at the PY_START of decode forward **203**, or at the return of `_uocr_generate` if generation ends first.
- It therefore covers two complete decode steps: forwards 201 and 202, each followed by the head, both guards, argmax and the streamer.
- With prompt length 279, the cache positions are S = 480 (32-aligned: no `F.pad`, 15 blocks) and S = 481 (non-aligned: `F.pad` to 512, a new 16th block).
- The window is identical in B1 and B2.

**Tags.** These are enabled only inside the window, resolved from live model code objects, and each wraps one existing function. No function is replaced or wrapped:

| Tag | Function | What it reveals |
| --- | --- | --- |
| `model_forward`, `decoder_layer` | Model and layer forwards | Step and layer structure |
| `dash_decode` | `_dash_decode_forward` | The index-key `torch.cat` is inside this tag but outside its children |
| `rope_coords` | `_main_rope_coords` | Coordinate state advance |
| `rotary2d` | Main and indexer rotary | Shared code; the indexer call nests under `indexer_rope` |
| `cache_update` | `DynamicCache.update` | Main BF16 K/V concatenation |
| `router_qk` | `_router_qk` | Index query/key creation |
| `block_scores` | `_block_scores_infer` | head_cls `F.pad`, block summaries, scores |
| `route_select`, `entmax` | Routing and entmax | Block selection |
| `decode_attend` | `_decode_attend` | FP32 K/V casts, masks, matmuls, softmax |
| `mlp`, `moe`, `moe_gate`, `moe_infer` | Dense and expert MLP paths | Expert dispatch, including the host count transfer |
| `decode_allow` | `_uocr_dash_decode_allow` | Decode allow mask |
| `ngram_guard`, `page_guard`, `stream_put` | Guards and streamer | Selection-side work |

**Backends:**

| Backend | What is recorded | What stays unknown |
| --- | --- | --- |
| `kineto-cuda` (preferred) | `torch.profiler` with CPU+CUDA activities and `record_shapes`, active only inside the window. Each tag is a `record_function("wp55/<tag>")`. Two boundary CUDA events. Saved as raw `window-trace.json`: kineto chrome trace with aten ops and shapes, runtime launches, kernels, annotations. | Nothing additional if kernels are present. If the trace has no `kernel` events (no CUPTI), kernel busy time is recorded as unknown. |
| `kineto-cpu` (fallback) | Kineto CPU ops with shapes, plus one same-stream CUDA event at each tag edge. | Kernel busy time and launch-to-kernel latency. |
| `events` (minimal fallback) | Same-stream CUDA events and host `perf_counter_ns` at each tag edge. | Kernel busy time, launch-to-kernel latency, operator names and shapes. Event intervals include gaps between launches. |

Every backend records host start/end ns, decode index and depth for each tag in `rows/NN.observer/tags.json`.

**No stacks, no whole-page collection, no Nsight dependency.**

**Teardown and witnesses:**

- After each B call, everything is released: local events off, global PY_UNWIND off, callbacks unregistered, tool id freed, the profiler stopped, the event pool released.
- Before A2, `teardown-before-A2.json` must show: tool ids 3 and 4 free, the autograd profiler disabled, `_INFER` off, the router stage, and an unchanged parameter fingerprint. Otherwise A2 is not run.
- `observer.json` records reached/close reason, tag counts, missing tags, event use and exhaustion, profiler start/stop costs, callback errors, anomalies, trace category counts and an explicit unknowns list.
- Callbacks never raise into native code; errors are recorded instead.

## 5. Gates, halting and outputs

**Per-row gates (`call.json` → `gates`):**

- Peak reserved memory, `torch.cuda.max_memory_reserved` during `infer_multi`, at most 8 GiB.
- `outer_sync_s` at most 120 s.

**Halting:** an exception, an observer arm failure, a gate breach, or a teardown failure halts the run. Every later row is then written as `status: "missing"` with a reason. A parity mismatch never halts the run; it is recorded.

**Parity** for each measured row, compared with the archived ordinary record:

- the raw ID list (with the first divergence), stop, pages, prompt length, raw output, kwargs, kernel path, forward count and visual tokens;
- `page-001.json` (page and source link) equal to the reference;
- `raw-001.json` fields equal to the reference: RGB, size, token classes;
- the guard witness: n-gram and page-guard calls = IDs + 1 and stream calls = IDs, in both A and B.

**`summary.json`** reports, for `outer_sync_s` (gated) and for post-first, page, and synchronized infer clocks (reported):

- A/A spread, |A2−A1| / min(A1, A2);
- order AB, |B1−A1| / A1;
- order BA, |B2−A2| / A2;
- B/B spread.

The gates are: each of those three spreads at most 5%, 4/4 complete, parity exact everywhere, memory and time within limits, both windows reached, and teardown ok. The summary also lists missing rows, excesses and unknowns. The warm-up and load are reported separately.

**Output files:**

- `progress/NN-<step>-<start|end>.json`, durable markers;
- `rows/NN-*/` with the archived document files;
- `rows/NN-*.call.json`;
- `rows/NN-B*.observer/`;
- `load.json`;
- `observer-plan.json`;
- `teardown-before-A2.json`;
- `summary.json`.

## 6. Scope and limits

- **No changes:** no model, Q0, production or optimization change; no candidate; no sealed data.
- **What A observes:** only the archived common marks plus counters.
- **What this cannot establish:**
  - which treatment is faster;
  - the causal observer overhead, since B−A mixes run variation with observation;
  - within-order variance, since each arm is run once per order;
  - routing and position witnesses beyond output parity and guard counts.
- **Publication caution:** tracebacks and stdout may contain host paths; the coordinator should review them before publication. Request PDF paths are written relative to the working directory.

### Pre-run corrections and authorship

The coordinator amended Claude's initial source before measurement. Each B call owns a fresh observer. Common bookkeeping uses the archival StageMonitor plus guard/stream call counts. Only B records fine-grained ranges. The outer clock includes observer arm, disarm, collection and export. The 8 GiB check takes the maximum of the pre-native, native and post-native peak-reserved readings. Before A2 the stock router stage and parameter-storage fingerprint must agree with the state before warm-up, both monitoring slots must be free, inference mode off and the profiler disabled. A separate two-window inert qualification exercises the deployed observation callbacks and teardown before the suite. These inert kernels are excluded from the OCR schedule.
