# WP-0058 / 001: Independent Offline Replay of Single-Page Launch & Activity Timeline (`a4a0c282`)

- **Report:** `docs/agent-reports/eld-math-reviewer/WP-0058/001_2026-12-08_review_eld-math-reviewer.md` (`INDEX.md` WP-0058 `/001`, category: review, published unchanged by `eld-coordinator`)
- **Author / model / session:** `eld-math-reviewer` (independent non-author), Gemini 4 Neon (`xhigh` requested; `XHigh` selected in Google Antigravity CLI; backend-applied effort unexposed), session `9332267c-0e28-494d-9f19-1d4c96684bc3`, pure stdlib CPU-only Python `3.12.10` (`-I -B`; no GPU, WPR, model load, probing, or raw ETL access)
- **Pins:** branch `review/wp-0058-timeline`; frozen evidence `a4a0c28227e89e52153f0324efac3eba26f8a4a2`; actual worker candidate `f66d739962b2204e5b7e8b5b49a6bb1f1748030b` (`docs/research/WP-0058/worker.py` SHA-256 `e54c8c6cc089fa8f5416f6aaf71b243fd0d576a5ea5877b77551243dedd41950`); control candidate `d9acb02654ea2181a08081d30e14fd6c45bab5fe`; pre-OCR failed `page-01` candidate `1701b5ec4b6b0d4392fb87568d9347489f9785ff`; checkpoint `0480966938291445591f69f08a13b041c073a96a`
- **Independent replay artifacts:** `docs/research/WP-0058/review/replay_wp0058.py` and `docs/research/WP-0058/review/replay_results.json`

## 1. Verdict & Arithmetic Verification

**Verdict: ARITHMETIC & ARCHIVE PARITY VERIFIED; ANALYTICAL LIMITS AND MATERIAL DEFECTS RECORDED.**
Standalone offline replay of both sanitized `timeline.json.gz` files (`control` and `page`) independently reproduced **100% of integers** in `control/analysis.json`, `page/analysis.json`, and `page/stacks.json` (`0 ns` discrepancies across all clock brackets, island unions, gap buckets, sensitivity tables, rotary totals, sample counts, and scheduler sums), and confirmed **exact WP-0015 archive parity** on `page-02` (`363` IDs, `stop`, raw text, source-linked `page-001.json`, guards `364/364/363`, resource bounds, and clean lease returns). However, four material analytical/reporting limitations—most notably `analyze.py`'s `114.8 µs` host-device upper bound leaving `84.5%` of `page` gaps and `84.8%` of WPR samples ambiguous, `118.25 ms` of unexplained `Wait (Executive)` inside the `828.9 ms` traced window, unsplit rotary callers/operators in `analysis.json`, and absent CUPTI queue/submission timestamps—prevent claiming physical submission timing or unprofiled ordinary-stock gap shares.

## 2. Calibrated Clock Joins, Gap Classes, Sensitivity & Empty-Queue Subset

Both timelines observed a single `(device, context)` and a single CUDA stream (`stream 7`), `0` overlapping device pairs, `0` multi-issuer island starts, `100%` unique worker-TID API correlation (`33/33` control, `6,974/6,974` page), and `0` lost ETW events.

| Metric | `control` (`33` acts: `21` kern, `12` memset) | `page` (`6,974` acts: `6,686` kern, `288` memcpy) |
| --- | --- | --- |
| `host_qpc_offset_ns` (width) | `[-5798902035609412, -5798902035596012]` (`13.4 µs`, `begin`/`end` overlap) | `[-5798902035602112, -5798902035597712]` (`4.4 µs`, `begin0..3`/`end0..3` overlap) |
| `host_device_offset_ns` (width) | `[-28,978, +3,234]` ns (`32.2 µs`; raw `[-28.5, +2.7] µs`) | `[-10,646, +104,154]` ns (`114.8 µs`; raw `[-10.1, +103.7] µs`) |
| Span / busy union / total gap | `2,681.574 ms` / `194.896 ms` / `2,486.678 ms` (`32` gaps) | `828.886 ms` / `17.267 ms` (`2.08%`) / `811.619 ms` (`6,973` gaps) |
| Nominal `late` / `ambiguous` / `issued` | `10` (`2,486.637 ms`) / `0` / `22` (`0.041 ms`) | `991` (`330.905 ms`) / `5,891` (`480.552 ms`) / `91` (`0.162 ms`) |
| `empty_observed_queue` (no future issue) | `10` gaps (`2,486.637 ms` full; `2,459.884 ms` def. pre-issue) | `991` gaps (`330.905 ms` full; `193.479 ms` def. pre-issue) |
| Nominal `pre` / `in` / `post` (`Δ=0`) | `2,459.916` / `8.556` / `18.206 ms` (`pre_lo..hi`: `2,459.88..2,460.21 ms`) | `628.906` / `173.723` / `8.991 ms` (`pre_lo..hi`: `193.48..701.92 ms`) |
| Midpoint-shifted `pre` / `in` / `post` | `2,460.045` / `8.440` / `18.193 ms` (`Δ=-12.9 µs`) | `321.818` / `314.295` / `175.506 ms` (`Δ=+46.8 µs`) |
| Sensitivity `+5 / +25 / +100 µs` `late` | `10` / `9` / `3` (`issued` steady `22`; `ambig` `0 / 1 / 7`) | `909` / `668` / `211` (`issued` `88 / 67 / 25`; `ambig` `5,976 / 6,238 / 6,737`) |

- **Control nuance:** `staged` yielded `22` `issued` + `1` initial `late` (`23.701 ms` after first `Memset`), and `intentional` yielded `1` `late` (`2,461.528 ms`). Independent stack/gap check shows `~2.4 s` of that `intentional` gap was cold kernel loading (`nvcuda64!cuLibraryLoadData`, `2,368/2,587` samples; `nvobjectloader64![unresolved]` `2,012` leaf) on the first un-warmed `y.add_(1)`, on top of the `35.323 ms` `UserRequest` sleep.
- **Diagnostic bound check on `page`:** Because `analyze.py:28` uses only `cudaDeviceSynchronize` (`2` trailing calls returning `103.65 µs` after the last GPU op) and `project.py` omits `stream` on `api` records, `hi = +104.154 µs` forces `5,891` gaps (`59.2%` of idle time) into `ambiguous`. Checking correlated pageable `Memcpy DtoH` (`22` synchronous copies in `t["gpu"]`, `hi = +11.682 µs`) or sole-`stream 7` `cudaStreamSynchronize` (`28` calls, `hi = +5.256 µs`) shifts `page` to `6,833` `late` (`809.50 ms`) / `49` `ambig` (`1.96 ms`) or `6,846` `late` (`810.19 ms`) / `36` `ambig` (`1.27 ms`) with `issued` unchanged at `91` (`0.162 ms`), showing the massive `ambiguous` count is primarily an artifact of the loose trailing sync bound.

## 3. Concrete Sampled Native Frames & Scheduler Overlap

- **`page` scheduler sum (`828,766,730 ns` interior QPC, `0 ns` diff):** `running = 705.992 ms` (`85.2%`), `waiting = 118.248 ms` (`14.3%`), `ready = 4.244 ms` (`0.51%`), `unknown = 0.283 ms` (`209.9 µs` Windows `Standby` + `54.6 µs` `Unknown` + `18.0 µs` outgoing `Running`).
- **Unexplained `Wait (Executive)` inside traced `page`:** All `264` waiting intervals (`118.248 ms`) had `reason = Executive`, led by three long waits with **zero overlapping CUDA API calls**: `35.247 ms` inside `wp55/router_qk`, `20.343 ms` and `16.848 ms` inside `wp55/mlp`/`wp55/moe` (`72.44 ms` = `61.3%` of all waiting), plus `261` short waits (`<= 0.345 ms`, `45.81 ms`).
- **Concrete sampled native frames (`704` interior samples: `105` `gap`, `597` `boundary`, `2` `activity`):**
  - *Definite gap sample (`qpc = 54,500,857,707,100`, inside `566.9 µs` GPU gap `[5853402892868930, 5853402893435838]`):* depth `100`; frames `0..18` are `unknown![unresolved]` (kernel-mode frames dropped by user-mode PE export lookup) directly above frame `19` `win32u!NtGdiDdDDISubmitCommandToHwQueue` -> frame `20` `nvdxgdmal64![unresolved]` -> `nvcuda64![unresolved]` -> frame `36` `nvcuda64!cuLaunchKernel` -> `python312!PyObject_Vectorcall` / `_PyEval_EvalFrameDefault`.
  - *Exact-leaf gap sample (`qpc = 54,500,827,602,700`):* `ntdll!RtlAcquireSRWLockExclusive` -> `msvcp140!_Mtx_lock` -> `c10_cuda![unresolved]` -> `c10![unresolved]` -> `torch_cpu![unresolved]` -> `torch_python![unresolved]`.
  - *Symbol resolution & profiler overhead:* Only `8/105` definite-gap leaves (`68/704` overall) resolved an exact exported symbol (`63/105` module-only, `34/105` `unknown`). `cupti64_2025.3.0![unresolved]` accounted for `47/704` (`6.7%`) interior leaf samples (`6/105` in definite gaps), directly evidencing active CUPTI CPU work on the submitting thread.

## 4. Rotary Scope, Caller Distinction & Actual Shapes

`analyze.py` pooled all `48` `wp55/rotary2d` ranges (`528` activities, `0.798 ms` dev union, `56.065 ms` host scope, `26.740 ms` issue) without reading `t["operators"]` or splitting callers. Independent replay verifies:
- **`wp55/rotary2d` by caller (`24` main vs `24` indexer inside `wp55/indexer_rope`):**
  - `main`: `264` acts (`11`/call), `0.411 ms` dev union, `14.485 ms` issue union, `30.984 ms` host scope (`29` WPR samples); successor gaps `59` `late` (`14.671 ms`), `200` `ambiguous` (`17.680 ms`), `5` `issued` (`0.009 ms`).
  - `indexer`: `264` acts (`11`/call), `0.387 ms` dev union, `12.255 ms` issue union, `25.081 ms` host scope (`25` WPR samples); successor gaps `40` `late` (`7.548 ms`), `224` `ambiguous` (`18.287 ms`), `0` `issued`.
- **Exact `t["operators"]` shapes (identical on both `main` and `indexer`):** `48` `aten::_to_copy` `[[1,1]]` (`__int64`), `24` `aten::cat` `[[[1,1,63],[1,1,1]]]`, `24` `aten::cat` `[[[1,1,64],[1,1,64]]]`, `24` `aten::cos` `[[1,1,128]]` (`float`), `24` `aten::sin` `[[1,1,128]]` (`float`), and `48` `aten::_to_copy` `[[1,1,128]]` (`float`).
- **Clean separation outside `wp55/rotary2d`:** `wp55/rope_coords` (`24` ranges, `22.229 ms` host scope, `192` acts, `0.244 ms` dev); `rotate_half` `aten::cat` (`48` `[[1,10,1,64],[1,10,1,64]]` in `dash_decode`, `48` `[[1,1,1,64],[1,1,1,64]]` in `router_qk`); disjoint from `index-key history concat` (`12` `[1,479,128]+[1,1,128]` + `12` `[1,480,128]+[1,1,128]`) and KV cache `cat` (`24+24` `[1,10,479/480,128]+[1,10,1,128]`).

## 5. Archive Parity, Page Clocks, Resources & Pre-OCR Failed Init

- **WP-0015 archive parity (`page-02`, PID `9300`, TID `20168`):** `100%` exact (`363` IDs, `raw_output`, `page-001.json` spans/tables/link, `raw-001.json` metadata/classes, `finish_reason="stop"`, `eos_id=1` excluded, `prompt_len=279`, `visual_tokens=273`, `forward_count=364`, `triton_import_failed_dense_fallback`, `native_call_kwargs`, `ngram_guard=page_guard=364`, `stream_put=363`; `3/3` `native_sha256` and `local_ocr` `worker_source` verified; `0.0 s` clock discrepancy).
- **Page clocks & resources (cold load, no OCR warm-up):** `load = 21.518 s`, `outer_sync_s = 73.906 s <= 120 s`, `inner_page_sync_s = 69.131 s` (`outer - inner = 4.775 s`), `first_token_after_gen_start = 22.966 s`, `post_first_s = 45.865 s`, `window_wall = 1,001.31 ms` (`wpr_handshake = 491.59 ms`, `profiler_start = 132.21 ms`, `profiler_stop = 739.39 ms`), peak reserved VRAM `7,480,541,184 B` (`6.967 GiB <= 8 GiB`), `teardown.ok = true`, `peak_device_used = 8,918 MiB` (`22` desktop `C+G` contexts), all three leases (`control-01`, `page-01`, `page-02`) and WPR sessions returned cleanly.
- **Pre-OCR failed init (`page-01`, candidate `1701b5ec...`):** Loaded model (`35.886 s`) and exited `1` with `0` OCR calls because `args.backend` was absent at `wp55.py:331` before `astra.document` (note minor clerical defect: `page-01-setup.json` cites `"later at line 346"`, whereas `wp55.py` calls `astra.document` at **line 344**).

## 6. Material Defects & Remaining Unknowns

1. **Material analytical/reporting defects:** (a) `analyze.py`'s trailing-`cudaDeviceSynchronize`-only upper bound (`+104.2 µs`) inflates `page` `ambiguous` to `84.5%` of gaps and `boundary` to `84.8%` of WPR samples, while `partition_ns` (`pre/in/post`) evaluates at $\Delta=0$ instead of the asymmetric interval `[−10.6, +104.2] µs`; (b) `analyze.py` does not separate `main` vs `indexer` `rotary2d` callers or verify `t["operators"]` shapes; (c) `symbols.py` drops kernel-mode symbols (`37.1%` of `page` leaves `unknown`) and non-exported C++ functions; (d) `page-01-setup.json` misstates `astra.document` as line `346` instead of `344`.
2. **Physical submission remains unknown:** `nonzero_queued = 0` and `nonzero_submitted = 0` on both traces; neither CUPTI nor `win32u!NtGdiDdDDISubmitCommandToHwQueue` timestamps measure WDDM hardware-ring arrival, driver batching flushes, or desktop `C+G` GPU preemption.
3. **Ordinary timing & counterfactual savings remain unknown:** With one cold-loaded page, active CUPTI (`6.7%` of leaves) + WPR, `118.25 ms` of `Wait (Executive)`, and a `828.9 ms` 2-step traced span (`~414 ms/step`, `>3x` the page's own `~126 ms/step` unprofiled mean), neither uninstrumented gap shares nor rotary CUDA-Graph speedup are identified.
