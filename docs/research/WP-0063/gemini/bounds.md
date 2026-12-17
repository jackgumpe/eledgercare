# Independent submitting-thread CPU bounds for WP-0056

This note records the initial blind mathematical derivation for WP-0063 by `eld-math-reviewer`, written before reading any cloud submission, chair candidate, or other WP-0063 role directory. Every quantity is reconstructed directly from the pinned WP-0056 raw clock and CPU files, the WP-0015 dense reference, the WP-0055 and WP-0056 harness source, and the WP-0055 `observations.json` record using exact rational arithmetic (`fractions.Fraction`) in offline Python 3.12 stdlib.

The central question is how tightly the WP-0056 archive bounds the submitting thread's true CPU execution time during `first_token` to `generate_end` on each of the six identical warm reads, how that bound reacts to per-reading CPU accounting error $\varepsilon \in \{0, 0.1, 1, 1.5\}$ s, what separates the first five reads from the sixth, and what causal or paired-timing claims remain unidentified.

## 1. Execution order, nested intervals, and identity

In `docs/research/WP-0056/stock.py` lines 58 to 67, each measured row $i \in \{1, \dots, 6\}$ (`01-A1` through `06-A6`, after excluded `00-warmup`) runs sequentially on one submitting thread.

1. `progress.mark(name, "start", tid=tid, limit_s=120)` records $t_{i,\mathrm{ms}}$ via `time.perf_counter_ns()` before writing and syncing the start JSON (`docs/research/WP-0055/harness/wp55.py` lines 244 to 247).
2. `before = cpu_times()` calls Win32 `GetThreadTimes` at unobserved wall instant $t_{i,b}$, then `os.times()` (`GetProcessTimes`) in a separate non-atomic call (`stock.py` lines 15 to 27). Each 100 ns `FILETIME` field is converted by multiplying by `1e-7`.
3. `stock.run_row(..., observed=False, ...)` synchronizes CUDA, records `sync_begin_ns` ($t_{i,\mathrm{sb}}$), synchronizes again, records `page_begin_ns`, calls `astra.document` (`docs/research/WP-0015/astra/trial.py` lines 47 to 93) which reads, hashes, and renders the PDF, records `engine_begin_ns`, and calls `ObservedNative.read` (`wp55_observe.py` lines 85 to 117).
4. Inside `run_infer_multi` (`workers/local_ocr/local_ocr/worker.py` lines 164 to 177), CUDA is synchronized around `model.infer_multi` to emit `native_infer_ms` (rounded to the nearest millisecond). `StageMonitor` (`docs/research/WP-0015/astra/native.py` lines 36 to 55) logs `build_inputs`, `generate_start`, `vision_start` (with pre-sync), `vision_end` (with post-sync), `first_token` ($t_{i,1}$, entry of the first `TextStreamer.put`), `last_token` (entry of the 363rd `TextStreamer.put`), and `generate_end` ($t_{i,2}$, return of `_uocr_generate`). `StageMonitor` places no `torch.cuda.synchronize()` at $t_{i,1}$ or $t_{i,2}$.
5. After `engine.read` returns, `engine_end_ns` is recorded, five JSON files are published with `fsync` and `MoveFileExW`, CUDA is synchronized, `page_end_ns` is recorded, CUDA is synchronized, and `sync_end_ns` ($t_{i,\mathrm{se}}$) is recorded. Then `run_row` executes `clocks()`, `parity()` (reading reference and output JSON files), `model_fingerprint()`, and publishes `{row}.call.json` before returning (`wp55.py` lines 361 to 374).
6. `after = cpu_times()` calls `GetThreadTimes` at unobserved wall instant $t_{i,a}$, then `os.times()`.
7. `stock.py` publishes `{row}.cpu.json`, then calls `progress.mark(name, "end", ...)` to record $t_{i,\mathrm{me}}$ before publishing the end marker.

Because `before` runs before `sync_begin_ns` and `after` runs after `parity()` and `.call.json` publication, the unobserved CPU bracket $[t_{i,b}, t_{i,a}]$ contains the outer synchronized clock $[t_{i,\mathrm{sb}}, t_{i,\mathrm{se}}]$ rather than lying inside it. The smallest observed interval guaranteed to contain $[t_{i,b}, t_{i,a}]$ is the progress-marker bracket $[t_{i,\mathrm{ms}}, t_{i,\mathrm{me}}]$.

$$t_{i,\mathrm{ms}} \le t_{i,b} \le t_{i,\mathrm{sb}} \le t_{i,1} \le t_{i,2} \le t_{i,\mathrm{se}} \le t_{i,a} \le t_{i,\mathrm{me}}$$

All pinned objects and identities reconcile with zero mismatches in [bounds_output.txt](bounds_output.txt) and [bounds_output.json](bounds_output.json). All 18 `git_objects` and 49 `ordinary` entries in `inputs.json` match both `HEAD` (`88192834986a58f837c948a0dd66df49367a7d6d`) and archive `287db652faf967524798ed21b44e5fc6cc62688f`, `stock.py` is byte-identical to WP-0056 candidate `4ea37b302544de47595ce5aa4073a8d33fd456ee`, all 54 `raw_artifact_sha256` digests in `summary.json` match disk bytes, and all 3 harness and 5 reused file digests match `suite-preflight.json`. Across all seven rows (including warmup), every progress marker and CPU file records `pid` 23024 and `tid` 28840, every integer timestamp sits on a 100 ns grid (10 MHz QPC), the full 18-point timestamp chain increases strictly within each row and across rows through `19-suite-end.json`, and all 56 CPU readings are exact integer multiples of $1/64$ s ($0.015625$ s) whose binary64 values match `(ticks * 156250) * 1e-7`. Note that `stock.py` queries `tid` once per iteration before `run_row` and `StageMonitor` does not log `tid` per callback. Also note that `timing.json` is omitted from published WP-0056 files, so `page_elapsed_s` is checked as a duration only (`D < gen_s < native_infer_s < engine_s < page_elapsed_s < inner_page_sync_s < O < M` holds on every row). The model-internal float `time_s` differs from `generate_end - generate_start` by `-4.902` to `+0.189` ms (changing sign on `02-A2`) and is not assumed nested on the `perf_counter_ns` clock.

All six measured rows match the frozen WP-0015 dense reference identically on all 363 `window_token_ids`, `raw_output`, `finish_reason` (`stop`), `prompt_len` (279), `visual_tokens` (273), `forward_count` (364), `kernel_path` (`triton_import_failed_dense_fallback`, 12 Triton starts, 12 `None` returns, 12 dense starts), `wp55_common_calls` (364 `ngram_guard`, 364 `page_guard`, 363 `stream_put`), `native_call_kwargs`, `prompt`, `page-001.json`, `raw-001.json`, `prediction.json`, peak allocated VRAM (7,293,326,848 bytes), and peak reserved VRAM (7,480,541,184 bytes), with `arm = A`, `observed = false`, `dash_infer_on_after = false`, and both monitoring tool slots `null`.

## 2. Symbols, assumptions, and accounting identities

All durations and CPU times are expressed in seconds (converted from exact nanoseconds or exact multiples of $1/64$ s) for row $i \in \{1, \dots, 6\}$.

| Symbol | Definition |
| --- | --- |
| $M_i = t_{i,\mathrm{me}} - t_{i,\mathrm{ms}}$ | Observed marker-bracket wall duration containing $[t_{i,b}, t_{i,a}]$ |
| $O_i = t_{i,\mathrm{se}} - t_{i,\mathrm{sb}}$ | Observed outer synchronized wall duration (`outer_sync_s`) |
| $D_i = t_{i,2} - t_{i,1}$ | Target decode wall duration (`first_token` to `generate_end`) |
| $K_i = M_i - D_i$ | Complement wall duration inside the marker bracket |
| $K_i^{\mathrm{out}} = O_i - D_i$ | Complement wall duration inside the outer synchronized clock |
| $P_i = t_{i,1} - t_{i,b}$, $Q_i = t_{i,a} - t_{i,2}$ | Unobserved pre-decode and post-decode spans inside $[t_{i,b}, t_{i,a}]$ |
| $C(t) = U(t) + S(t)$ | True cumulative user plus kernel CPU time of thread `tid` 28840 at wall time $t$ |
| $c_i = C(t_{i,a}) - C(t_{i,b})$ | True submitting-thread CPU time across $[t_{i,b}, t_{i,a}]$ |
| $\hat{c}_i = \hat{u}_i + \hat{k}_i$ | Observed submitting-thread user plus kernel CPU delta from `{row}.cpu.json` |
| $\hat{p}_i$, $\hat{c}_{i,\mathrm{other}} = \hat{p}_i - \hat{c}_i$ | Observed process CPU delta (`os.times()`) and residual attributed to other threads |
| $x_i = C(t_{i,2}) - C(t_{i,1})$ | Target true submitting-thread CPU time during `first_token` to `generate_end` |
| $x_{i,\mathrm{out}} = x_{i,\mathrm{pre}} + x_{i,\mathrm{post}}$ | True submitting-thread CPU time on $[t_{i,b}, t_{i,1}]$ plus $[t_{i,2}, t_{i,a}]$ |
| $N_i = D_i - x_i$ | True submitting-thread non-CPU wall time during `first_token` to `generate_end` |
| $e_i = \hat{c}_i - c_i$, $\delta \ge 0$ | Row-level CPU accounting error and its uniform bound $\lvert e_i \rvert \le \delta$ |

The derivation rests on four explicit assumptions. First, `perf_counter_ns` timestamps are exact, monotone, and measured on one wall clock with negligible rate drift relative to true CPU time. Second, `GetThreadTimes`, `run_row`, `TextStreamer.put`, and `_uocr_generate` execute on the same OS thread `tid` 28840. Third, a single OS thread accumulates additive, nonnegative CPU time at rate at most 1 core-second per wall-clock second, so $0 \le C(v) - C(u) \le v - u$ for all $u \le v$. Fourth, accounting error is bounded according to the stated error model below. Note that active spin-waiting or polling while scheduled on a core is counted inside $C(t)$, whereas blocking, sleep, and preemption lie inside $N_i$.

Combining $c_i = x_i + x_{i,\mathrm{out}}$, $M_i = D_i + K_i$, and $e_i = \hat{c}_i - c_i$ yields the exact partition identities verified on all six rows.

$$M_i = (t_{i,\mathrm{sb}} - t_{i,\mathrm{ms}}) + O_i + (t_{i,\mathrm{me}} - t_{i,\mathrm{se}}) = D_i + K_i$$

$$N_i + (K_i - x_{i,\mathrm{out}}) = M_i - c_i = (M_i - \hat{c}_i) + e_i$$

Here $K_i - x_{i,\mathrm{out}} = (t_{i,b} - t_{i,\mathrm{ms}}) + (P_i - x_{i,\mathrm{pre}}) + (Q_i - x_{i,\mathrm{post}}) + (t_{i,\mathrm{me}} - t_{i,a}) \ge 0$ is the non-CPU and unbracketed margin outside $[t_{i,1}, t_{i,2}]$. For any contrast between row $i$ and row $6$, the wall-clock change splits identically into CPU and non-CPU components as $D_i - D_6 = (x_i - x_6) + (N_i - N_6)$.

| Row | $M_i$ (s) | $O_i$ (s) | $D_i$ (s) | $K_i$ (s) | $M_i - O_i$ (ms) | $\hat{u}_i$ (s) | $\hat{k}_i$ (s) | $\hat{c}_i$ (s) | $\hat{p}_i$ (s) | $\hat{c}_{i,\mathrm{other}}$ (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `01-A1` | 47.6759794 | 47.6362377 | 46.8966588 | 0.7793206 | 39.7417 | 33.765625 | 12.890625 | 46.656250 | 47.718750 | 1.062500 |
| `02-A2` | 47.9870893 | 47.9388516 | 47.3223407 | 0.6647486 | 48.2377 | 33.437500 | 13.687500 | 47.125000 | 48.203125 | 1.078125 |
| `03-A3` | 47.4586032 | 47.4173464 | 46.7809128 | 0.6776904 | 41.2568 | 34.187500 | 12.578125 | 46.765625 | 47.718750 | 0.953125 |
| `04-A4` | 47.9874435 | 47.9483094 | 47.3239774 | 0.6634661 | 39.1341 | 33.921875 | 13.203125 | 47.125000 | 48.156250 | 1.031250 |
| `05-A5` | 48.3743661 | 48.3305879 | 47.7482248 | 0.6261413 | 43.7782 | 34.578125 | 12.937500 | 47.515625 | 48.515625 | 1.000000 |
| `06-A6` | 40.8240773 | 40.7860450 | 40.1321406 | 0.6919367 | 38.0323 | 29.687500 | 10.625000 | 40.312500 | 41.343750 | 1.031250 |

Across consecutive rows, the inter-row thread CPU delta $\hat{C}_{i+1,b} - \hat{C}_{i,a}$ is exactly 0 on five of six transitions (`00-warmup` to `01-A1`, and `02-A2` through `06-A6`) and equals one 64 Hz tick (`15.6250` ms, in `thread_user_s` and `process_user_s`) between `01-A1` and `02-A2`, where the observed gap is `2.0943` ms between progress markers ($t_{2,\mathrm{ms}} - t_{1,\mathrm{me}}$) and `42.5265` ms between `sync_end_ns` and `sync_begin_ns`.

## 3. Exact single-row bounds, feasibility, and tightness

**Proposition (single-row projection).** Fix row $i$ with $0 \le D_i \le M_i$, $K_i = M_i - D_i$, observed $\hat{c}_i$, and tolerance $\delta \ge 0$. A tuple $(t_{i,b}, t_{i,a}, x_{i,\mathrm{pre}}, x_i, x_{i,\mathrm{post}}, c_i)$ satisfies $t_{i,b} \in [t_{i,\mathrm{ms}}, t_{i,\mathrm{sb}}]$, $t_{i,a} \in [t_{i,\mathrm{se}}, t_{i,\mathrm{me}}]$, $0 \le x_{i,\mathrm{pre}} \le P_i$, $0 \le x_i \le D_i$, $0 \le x_{i,\mathrm{post}} \le Q_i$, $c_i = x_{i,\mathrm{pre}} + x_i + x_{i,\mathrm{post}}$, and $\lvert \hat{c}_i - c_i \rvert \le \delta$ for a given $x_i$ if and only if $x_i \in [L_i(\delta), U_i(\delta)]$, where

$$L_i(\delta) = \max\bigl(0,\; \hat{c}_i - \delta - K_i\bigr) = \max\bigl(0,\; D_i - (M_i - \hat{c}_i) - \delta\bigr), \qquad U_i(\delta) = \min\bigl(D_i,\; \hat{c}_i + \delta\bigr).$$

Equivalently, non-CPU time satisfies $N_i \in [\max(0, D_i - \hat{c}_i - \delta),\; \min(D_i, M_i - \hat{c}_i + \delta)]$, and the system is feasible ($L_i(\delta) \le U_i(\delta)$) if and only if $-\delta \le \hat{c}_i \le M_i + \delta$, giving minimum feasible tolerance $\delta_i^{\min} = \max(0, -\hat{c}_i, \hat{c}_i - M_i)$.

**Proof.** As $t_{i,b}$ and $t_{i,a}$ vary over their closed intervals, $P_i + Q_i = (t_{i,a} - t_{i,b}) - D_i$ spans $[K_i^{\mathrm{out}}, K_i]$, so the achievable range of $x_{i,\mathrm{out}} = x_{i,\mathrm{pre}} + x_{i,\mathrm{post}}$ is the entire closed interval $[0, K_i]$ (attain any $y \in [0, K_i]$ by setting $t_{i,b} = t_{i,\mathrm{ms}}$, $t_{i,a} = t_{i,\mathrm{me}}$, $x_{i,\mathrm{pre}} = \min(y, P_i)$, and $x_{i,\mathrm{post}} = y - x_{i,\mathrm{pre}}$). By Fourier-Motzkin elimination of $x_{i,\mathrm{out}} \in [0, K_i]$, there exists such an $x_{i,\mathrm{out}}$ with $x_i + x_{i,\mathrm{out}} \in [\hat{c}_i - \delta, \hat{c}_i + \delta]$ if and only if $\hat{c}_i - \delta - x_i \le K_i$ and $0 \le \hat{c}_i + \delta - x_i$. Intersecting with $0 \le x_i \le D_i$ yields $[L_i(\delta), U_i(\delta)]$. Comparing all four pairs in $\max(0, \hat{c}_i - \delta - K_i) \le \min(D_i, \hat{c}_i + \delta)$, the inequalities $0 \le D_i$ and $0 \le K_i + 2\delta$ hold automatically, while $0 \le \hat{c}_i + \delta$ and $\hat{c}_i - \delta - K_i \le D_i = M_i - K_i$ simplify to $-\delta \le \hat{c}_i \le M_i + \delta$. Both endpoints are attained constructively when feasible by placing $t_{i,b} = t_{i,\mathrm{ms}}$ and $t_{i,a} = t_{i,\mathrm{me}}$, using $c_i = \max(0, \hat{c}_i - \delta)$ for $L_i(\delta)$ and $c_i = \max(U_i(\delta), \hat{c}_i - \delta)$ for $U_i(\delta)$, so the extra outside overflow $\max(0, \hat{c}_i - \delta - D_i) \le K_i$ is placed in $x_{i,\mathrm{out}}$. If strict interiority $t_{i,b} > t_{i,\mathrm{ms}}$ and $t_{i,a} < t_{i,\mathrm{me}}$ is imposed because `publish` runs between the markers and `cpu_times()`, $L_i(\delta)$ remains the sharp infimum.

**Worked example (`06-A6` at $\delta = 0$).** Here $M_6 = 40.8240773$ s, $D_6 = 40.1321406$ s, $K_6 = 0.6919367$ s, and $\hat{c}_6 = 29.6875 + 10.625 = 40.3125$ s. Because $0 \le 40.3125 \le 40.8240773$, the record is feasible with $\delta_6^{\min} = 0$. The lower bound is $40.3125 - 0.6919367 = 39.6205633$ s (attained with all $0.6919367$ s of complement busy), and the upper bound is $\min(40.1321406, 40.3125) = 40.1321406$ s (attained with $x_6 = D_6$ and the forced overflow $40.3125 - 40.1321406 = 0.1803594$ s of CPU time outside $[t_{6,1}, t_{6,2}]$).

**Error-model scaling for per-reading error $\varepsilon$.** Because `GetThreadTimes` returns cumulative counters before and after each row, three natural conventions map a per-reading tolerance $\varepsilon$ to $\delta$ (plus coupled cross-row forms).

| Model | Error assumption | Row delta $\delta$ | Cross-row coupling |
| --- | --- | --- | --- |
| `M1` | $\lvert \hat{c}_i - c_i \rvert \le \varepsilon$ per measured row delta | $\varepsilon$ | Uncoupled |
| `M2u` | $\lvert \hat{C}_r - C_r \rvert \le \varepsilon$ per `GetThreadTimes` call | $2\varepsilon$ | Uncoupled |
| `M2c` | $\lvert \hat{C}_r - C_r \rvert \le \varepsilon$ per `GetThreadTimes` call | $2\varepsilon$ per row | Enforces $0 \le C_{i+1,b} - C_{i,a} \le t_{i+1,b} - t_{i,a}$ |
| `M4` | $\lvert \hat{u}_r - U_r \rvert \le \varepsilon$ and $\lvert \hat{k}_r - S_r \rvert \le \varepsilon$ separately | $4\varepsilon$ | Uncoupled |
| `M4c` | Same per-component error with cross-row continuity | $4\varepsilon$ per row | Equivalent to `M2c` evaluated at $2\varepsilon$ |

`M2c` is solved as an exact 30-variable linear program via two-phase simplex (Bland's rule) in `Fraction` arithmetic, with every optimum checked against primal feasibility, dual feasibility, and strong duality ($c^\top x^* = -b^\top y^*$). Adding `00-warmup` (35 variables) leaves every checked `M2c` bound unchanged.

A sharp coupling result emerges on `01-A1`. For every $\varepsilon \ge 0$ (before $L_1$ hits 0), $C_{1,a} - t_{1,a} \ge C_{2,b} - t_{2,b} \ge (\hat{C}_{2,b} - \varepsilon) - t_{2,\mathrm{sb}}$, whereas the isolated row gives $C_{1,a} - t_{1,a} \ge (\hat{C}_{1,a} - \varepsilon) - t_{1,\mathrm{me}}$. Because $-\varepsilon$ cancels, `M2c` raises the lower bound on $x_1$ by a permanent `(15.6250 - 5.5711) = 10.0539` ms (from `45.8769294` to `45.8869833` s at $\varepsilon = 0$, and from `42.8769294` to `42.8869833` s at $\varepsilon = 1.5$ s). Every other single-row endpoint ($x_2$ through $x_6$ and $U_1$) matches `M2u` to `0.0000` ms. At $\varepsilon = 0$, the joint lower bound on $x_1 + x_2$ also increases by `(15.6250 - 2.0943) = 13.5307` ms over $L_1(0) + L_2(0)$, because $t_{1,a}$ and $t_{2,b}$ cannot simultaneously hit their outer markers while accommodating `15.6250` ms inside a `2.0943` ms gap.

## 4. Zero-error bounds, error sensitivity, and first five vs sixth contrast

At $\delta = 0$ (uncoupled single-row), all six rows keep submitting-thread CPU share inside `first_token` to `generate_end` between `97.8256%` and `100.0000%`.

| Row | $L_i(0)$ (s) | $U_i(0)$ (s) | Share $x_i / D_i$ | $N_i$ (s) | Invalid $O_i$-bracket bias (ms) |
| --- | ---: | ---: | --- | --- | ---: |
| `01-A1` | 45.8769294 | 46.6562500 | 97.8256% to 99.4874% | 0.2404088 to 1.0197294 | +39.7417 |
| `02-A2` | 46.4602514 | 47.1250000 | 98.1783% to 99.5830% | 0.1973407 to 0.8620893 | +48.2377 |
| `03-A3` | 46.0879346 | 46.7656250 | 98.5187% to 99.9673% | 0.0152878 to 0.6929782 | +41.2568 |
| `04-A4` | 46.4615339 | 47.1250000 | 98.1776% to 99.5795% | 0.1989774 to 0.8624435 | +39.1341 |
| `05-A5` | 46.8894837 | 47.5156250 | 98.2015% to 99.5129% | 0.2325998 to 0.8587411 | +43.7782 |
| `06-A6` | 39.6205633 | 40.1321406 | 98.7253% to 100.0000% | 0.0000000 to 0.5115773 | +38.0323 |

Upper bounds saturate at $U_i(\delta) = D_i$ ($N_i^{\min} = 0$) once $\delta \ge \max(0, D_i - \hat{c}_i)$, which is `0` s for `06-A6`, `0.0152878` s for `03-A3`, `0.1973407` s for `02-A2`, `0.1989774` s for `04-A4`, `0.2325998` s for `05-A5`, and `0.2404088` s for `01-A1`. Across $\varepsilon \in \{0, 0.1, 1, 1.5\}$ s, the single-row CPU share lower bound $L_i / D_i$ across all six rows (uncoupled, with `01-A1` higher by `0.0214` percentage points under `M2c`) and maximum non-CPU time $N_i^{\max}$ stay as follows.

| Model | $\varepsilon = 0$ s | $\varepsilon = 0.1$ s | $\varepsilon = 1$ s | $\varepsilon = 1.5$ s |
| --- | --- | --- | --- | --- |
| `M1` share min | 97.8256% to 98.7253% | 97.6123% to 98.4761% | 95.6932% to 96.3810% | 94.6271% to 95.3122% |
| `M2u` share min | 97.8256% to 98.7253% | 97.3991% to 98.2269% | 93.5609% to 94.2434% | 91.2500% to 92.1058% |
| `M4` share min | 97.8256% to 98.7253% | 96.9726% to 97.7286% | 88.7582% to 89.9682% | 83.7747% to 85.6929% |
| `M1` $N_i^{\max}$ (s) | 0.5115773 to 1.0197294 | 0.6115773 to 1.1197294 | 1.5115773 to 2.0197294 | 2.0115773 to 2.5197294 |
| `M2u` $N_i^{\max}$ (s) | 0.5115773 to 1.0197294 | 0.7115773 to 1.2197294 | 2.5115773 to 3.0197294 | 3.5115773 to 4.0197294 |
| `M4` $N_i^{\max}$ (s) | 0.5115773 to 1.0197294 | 0.9115773 to 1.4197294 | 4.5115773 to 5.0197294 | 6.5115773 to 7.0197294 |

Note that at the single-tick benchmark $\varepsilon = 1/64 = 0.015625$ s, pure quantization shifts $L_i$ by at most `0.0156` to `0.0625` s (full per-row tables are in [bounds_output.json](bounds_output.json)).

**First five vs sixth raw contrast.** The first five reads cluster tightly, with spread `(max - min) / min` equal to `1.925965%` on $O_i$ and `2.067749%` on $D_i$. Adding `06-A6` raises the spread to `18.497854%` on $O_i$ and `18.977518%` on $D_i$, failing the 5% gate.

| Metric | Mean (1 to 5) | Median (1 to 5) | Range (1 to 5) | Row 6 (`06-A6`) | Row 6 minus mean (1 to 5) | Relative |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| $M_i$ (s) | 47.8966963 | 47.9870893 | 47.4586032 to 48.3743661 | 40.8240773 | -7.0726190 | -14.766% |
| $O_i$ (s) | 47.8542666 | 47.9388516 | 47.4173464 to 48.3305879 | 40.7860450 | -7.0682216 | -14.770% |
| $D_i$ (s) | 47.2144229 | 47.3223407 | 46.7809128 to 47.7482248 | 40.1321406 | -7.0822823 | -15.000% |
| $K_i$ (s) | 0.6822734 | 0.6647486 | 0.6261413 to 0.7793206 | 0.6919367 | +0.0096633 | +1.416% |
| $\hat{u}_i$ (s) | 33.9781250 | 33.9218750 | 33.4375000 to 34.5781250 | 29.6875000 | -4.2906250 | -12.628% |
| $\hat{k}_i$ (s) | 13.0593750 | 12.9375000 | 12.5781250 to 13.6875000 | 10.6250000 | -2.4343750 | -18.641% |
| $\hat{c}_i$ (s) | 47.0375000 | 47.1250000 | 46.6562500 to 47.5156250 | 40.3125000 | -6.7250000 | -14.297% |
| $\hat{c}_{i,\mathrm{other}}$ (s) | 1.0250000 | 1.0312500 | 0.9531250 to 1.0781250 | 1.0312500 | +0.0062500 | +0.610% |
| $M_i - \hat{c}_i$ (s) | 0.8591963 | 0.8620893 | 0.6929782 to 1.0197294 | 0.5115773 | -0.3476190 | -40.459% |
| $\hat{k}_i / \hat{c}_i$ | 0.2776305 | 0.2762894 | 0.2689609 to 0.2904509 | 0.2635659 | -0.0140646 | -5.066% |

Virtually the entire `-7.0726190` s marker-bracket drop occurs inside $D_i$ (`-7.0822823` s), while $K_i$ is slightly longer (`+0.0096633` s) and other-thread process CPU is essentially flat (`+0.0062500` s). Both user time (`-4.2906250` s) and kernel time (`-2.4343750` s) fall together, preserving the kernel share near `26.4%` to `29.0%`.

**Bounded contrast $\bar{x}_{1..5} - x_6$ and smallest pairwise gap $\min_{i \le 5} (x_i - x_6)$.** Because $U_6(\delta) = D_6$ is already saturated at $\delta = 0$, the lower bound on $x_i - x_6$ decreases at slope $-\delta$ (not $-2\delta$). Under `M2c`, summing rows 1 to 5 telescopes $C_{5,a} - C_{1,b}$, cutting the mean-contrast error slope to $-0.4\varepsilon$ once $\varepsilon$ absorbs the `5.9638` ms sum of inter-row marker gaps on rows 2 to 5. At $\varepsilon = 0$, `M2u` and `M4` coincide with `M1`, and `M4c` coincides with `M2c`.

| Model | $\varepsilon$ (s) | $\bar{x}_{1..5} - x_6$ (s) | Share of `7.0822823` s drop | Min pairwise `01-A1 - 06-A6` lower bound (s) |
| --- | ---: | --- | --- | ---: |
| `M1` | 0 | 6.2230860 to 7.4169367 | 87.87% to 104.73% | 5.7447888 |
| `M1` | 0.1 | 6.1230860 to 7.5999943 | 86.46% to 107.31% | 5.6447888 |
| `M1` | 1 | 5.2230860 to 8.5938596 | 73.75% to 121.34% | 4.7447888 |
| `M1` | 1.5 | 4.7230860 to 9.0938596 | 66.69% to 128.40% | 4.2447888 |
| `M2u` | 0.1 | 6.0230860 to 7.7792579 | 85.04% to 109.84% | 5.5447888 |
| `M2u` | 1 | 4.2230860 to 9.5938596 | 59.63% to 135.46% | 3.7447888 |
| `M2u` | 1.5 | 3.2230860 to 10.5938596 | 45.51% to 149.58% | 2.7447888 |
| `M2c` | 0 | 6.2257921 to 7.4169367 | 87.91% to 104.73% | 5.7548427 |
| `M2c` | 0.1 | 6.1845994 to 7.6600617 | 87.32% to 108.16% | 5.5548427 |
| `M2c` | 1 | 5.8245994 to 9.5938596 | 82.24% to 135.46% | 3.7548427 |
| `M2c` | 1.5 | 5.6245994 to 10.5938596 | 79.42% to 149.58% | 2.7548427 |
| `M4` | 0.1 | 5.8230860 to 7.9938596 | 82.22% to 112.87% | 5.3447888 |
| `M4` | 1 | 2.2230860 to 11.5938596 | 31.39% to 163.70% | 1.7447888 |
| `M4` | 1.5 | 0.2230860 to 13.5938596 | 3.15% to 191.94% | -0.2552112 |
| `M4c` | 1.5 | 5.0245994 to 13.5938596 | 70.95% to 191.94% | -0.2451573 |

Exact critical thresholds show where claims break. Allowing zero mean CPU drop ($\bar{x}_{1..5} = x_6$) requires $\delta = 6.2230860$ s (`M2u` $\varepsilon = 3.1115430$ s, `M4` $\varepsilon = 1.5557715$ s, `M2c` $\varepsilon = 15.5614985$ s). Allowing zero pairwise drop on the closest pair (`01-A1` vs `06-A6`) requires $\delta = 5.7447888$ s (`M2u` $\varepsilon = 2.8723944$ s, `M4` $\varepsilon = 1.4361972$ s, `M2c` $\varepsilon = 2.8774214$ s), and `03-A3` vs `06-A6` crosses at $\delta = 5.9557940$ s (`M4` $\varepsilon = 1.4889485$ s), which is why `M4` and `M4c` turn negative on the pairwise minimum at $\varepsilon = 1.5$ s while `mean5 - x6` remains positive. Allowing non-CPU time to account for at least half of the `7.0822823` s mean wall drop requires $\delta = 2.6819449$ s (`M2u` $\varepsilon = 1.3409724$ s, `M4` $\varepsilon = 0.6704862$ s). Allowing $\bar{x}_{1..5} - x_6 \le 5\%$ of $\bar{D}_{1..5}$ requires $\delta = 3.8623649$ s. Separately, the uncoupled user-only mean drop hits zero at $\delta_u = 1.8041758$ s and the kernel-only mean drop hits zero at $\delta_k = 0.8760508$ s (neither upper bound hits $D_6$). Note that $\bar{x}_{1..5} - x_6 > 0$ only contrasts this ordered 5-vs-1 split. With $\binom{6}{1} = 6$ leave-one-out partitions and no randomization, even an extreme split carries a minimum one-sided permutation rate of $1/6$ (`16.67%`).

## 5. Infeasibility, tightness, and counterexamples

**Infeasibility.** All seven real WP-0056 submitting-thread records are individually and jointly feasible at $\varepsilon = 0$. By contrast, substituting process CPU $\hat{p}_i$ into the single-thread cap $M_i$ fails on all 6 rows at $\delta = 0$ (excess $\hat{p}_i - M_i$ ranges from `0.0427706` s on `01-A1` to `0.5196727` s on `06-A6`) and on 5 of 6 rows at $\delta = 0.1$ s, confirming multi-thread CPU accumulation outside `tid` 28840. Six synthetic infeasibility tests also pass in [bounds_check.py](bounds_check.py). These cover upper-cap breach ($M = 10, D = 8, \hat{c} = 10.5$, feasible iff $\delta \ge 0.5$, singleton `[8, 8]` at 0.5), negative-CPU breach ($\hat{c} = -0.3$, feasible iff $\delta \ge 0.3$, singleton `[0, 0]` at 0.3), non-nested bracket rejection ($D = 11 > M = 10$), two-row joint infeasibility when both rows pass individually (positive gap jump `0.05` s over `0.02` s max gap needs $\varepsilon \ge 0.015$ s, and negative gap jump `-0.05` s needs $\varepsilon \ge 0.025$ s), spurious infeasibility under the narrower $O$ bracket ($O = 10, M = 10.04, D = 9, \hat{c} = 10.03$), and pinning $t_{1,a} = t_{1,\mathrm{me}}$ with $t_{2,b} = t_{2,\mathrm{ms}}$ on real `01-A1` to `02-A2` (infeasible below $\varepsilon = 6.76535$ ms).

**Tightness.** Constructive witnesses passed all inequality checks in exact `Fraction` arithmetic for all 6 real rows across 11 values of $\delta$ from `0` to `6` s (132 of 132 endpoint witnesses) and across all 7 synthetic regime corners (both inner bounds active, lower clamped at 0, upper clamped at $D$ with and without outside overflow, trivial `[0, D]`, and boundary singletons `[D, D]` and `[0, 0]`). Every `M2c` optimum also passed exact primal-dual verification.

**Counterexamples.**

- **CE1a (causal spin-wait vs productive CPU work).** Two distinct mechanisms match exact `01-A1` data with $x_1 = 46$ s (`98.0880%` of $D_1$). Mechanism A spends `45` s on serialized host issue and `1` s spin-waiting, so halving host work saves `22.5` s. Mechanism B spends `4` s on host work and `42` s actively spin-waiting on a `42` s device bottleneck, so halving host work saves `0.0` s when the `2` s reduction converts into extra spin-wait. `GetThreadTimes` counts both identically.
- **CE1b (causal frequency shift vs instruction count).** Dropping $x$ from `46` s to `40` s on `9.2e10` cycles occurs identically under a `+15.00%` effective clock rise (`2.0` to `2.3` GHz) with unchanged instructions or under a `-13.0435%` cycle drop at constant `2.0` GHz. Likewise, cutting spin-wait from `42` s to `36` s reduces $D$ and $x$ by `6` s with zero change in productive host work. In `summary.json`, `06-A6` also reaches the highest GPU temperature median (`58.13` C), highest power median (`70.47` W), flattest GPU clock (`2947.0` MHz), and slightly higher GPU utilization median (`11.0%` vs `9.0%` to `9.5%`), so CPU and non-CPU explanations remain confounded.
- **CE2 (invalid outer-sync bracket).** Valid traces on all six real rows fall strictly below the naive $O_i$-based lower bound $\hat{c}_i - K_i^{\mathrm{out}}$ at $\varepsilon = 0$, by `29.6878` ms on `01-A1` (even under `M2c` coupling) and `38.0323` to `48.2377` ms on `02-A2` through `06-A6`.
- **CE3a (paired variation on actual WP-0056 null data).** All six WP-0056 rows ran identical arm `A` (true treatment effect $\tau = 0$). Pairing them into `(A1, A2)`, `(A3, A4)`, and `(A5, A6)` across all 8 `AB`/`BA` sign assignments produces mean `B - A` exceeding 5% of mean `A` in 6 of 8 assignments on both $O_i$ and $D_i$ (ranging from `-5.8094%` to `+6.1677%` on $O_i$, with the two monotone orders at `-4.6804%` and `+4.9102%`).
- **CE3b (balanced 6-pair schedules).** Under balanced `AB, BA, AB, BA, AB, BA` (12 calls) at $\tau = 0$, a phase-locked period-4 baseline `(48, 40, 40, 48)` repeated three times yields `B - A = -8` s (`-16.6667%`) on all 6 pairs (two-sided paired sign-flip rate `2/64`). Conversely, with a true `-5%` speedup ($\tau = -2.4$ s on a `48` s baseline), placing a single WP-0056-size step drop (`7.5445429` s, matching `A5 - A6`) on call 12 shifts the observed 6-pair mean to `-1.1425762` s (`-2.3804%` of `48` s, or `-2.4444%` of mean `A`), masking the 5% effect.
- **CE3c and CE3d (drift and WP-0055 `ABBA`).** Unbalanced 6-pair `AB` at $\tau = 0$ with the WP-0055 linear drift `(A2 - A1) / 3 = +2.5256475` s/call adds `+2.5256475` s to every pair (`+5.9208%` of `A1`, `+4.5684%` of the drifted 6-pair mean `A`). In WP-0055 (`A1 = 42.6572364`, `B1 = 47.8281878`, `B2 = 54.1485662`, `A2 = 50.2341790` s, `AA` spread `17.7624%`), the balanced `ABBA` mean `(B1 - A1 + B2 - A2) / 2 = +4.5426693` s (`+9.7806%` of mean `A`) cancels linear drift, yet is reproduced at $\tau = 0$ by adding a symmetric `+4.5426693` s bump to the two middle calls (`B1`, `B2`). In a single pair, true decode CPU can drop `-3` s (`46` to `43` s) while non-CPU preemption rises `+4` s (`1` to `5` s), raising wall time `+1` s, and equal $O_i$ can hide a `-2` s shift in $D_i$ offset by `+2` s in $K_i^{\mathrm{out}}$.
- **CE4 (64 Hz tick-sampling bias).** Over `40` s (`2,560` intervals of `1/64` s), a thread running `1` ms per interval has true CPU `2.5600` s. Under naive clock-interrupt sampling, phase-locking to straddle every tick charges `40.0000` s (error `+37.4400` s), while running between ticks charges `0.0000` s (error `-2.5600` s). Observing a `1/64` s quantization grid does not by itself bound cumulative `GetThreadTimes` error to `1/64` s.

## 6. Claim status and closing note

**Observed.** Record pins, digests, 6/6 parity, `pid`/`tid` fields, 18-point nesting, 100 ns clock grid, 56/56 exact `1/64` s CPU grid values, the `15.6250` ms inter-row jump between `01-A1` and `02-A2`, raw contrast numbers, and process CPU exceeding $M_i$ on all 6 rows.

**Proved conditionally (given the four assumptions and the chosen error model).** Single-row bounds $[L_i(\delta), U_i(\delta)]$, feasibility condition $-\delta \le \hat{c}_i \le M_i + \delta$, constructive tightness, permanent `+10.0539` ms `M2c` gain on `01-A1`, exact primal-dual `M2c` contrasts, and all critical thresholds.

**Disproved by counterexample.** Validity of substituting $O_i$ for $M_i$ or $\hat{p}_i$ for $\hat{c}_i$, sufficiency of high `GetThreadTimes` share to prove productive non-spin host CPU bottleneck, sufficiency of a `1/64` s grid to bound cumulative tick-sampling error to `1/64` s, and immunity of 3-pair or balanced 6-pair 5% decisions to WP-0056-scale step shifts or phase-locked regimes.

**Open (unmeasured in this archive).** Actual `GetThreadTimes` accounting error $\varepsilon$, fraction of submitting-thread CPU spent spin-waiting versus dispatching or computing, CPU frequency and core-type state, per-callback thread IDs inside `_uocr_generate`, and the physical cause of the `06-A6` drop. The smallest discriminating observation is to pair uninstrumented `GetThreadTimes` with per-row `QueryThreadCycleTime` plus OS context-switch and ready/spin sampling on randomized, step-aware sequences before changing execution code (no execution is requested or released here).

**Provenance and disclosure.** Authored independently by `eld-math-reviewer` (Gemini 4 Neon, extra-high effort, Antigravity CLI session `71bf5644-3228-48e2-9745-518c40f59f26`) on branch `review/wp-0063-bounds`, reservation commit `88192834986a58f837c948a0dd66df49367a7d6d`, archive commit `287db652faf967524798ed21b44e5fc6cc62688f`. Executed via `python -B docs/research/WP-0063/gemini/bounds_check.py --out-json docs/research/WP-0063/gemini/bounds_output.json --out-txt docs/research/WP-0063/gemini/bounds_output.txt` (Python `3.12.10`, exit code 0, all checks passed). Only `docs/research/WP-0063/gemini/` was written. No Git writes, external access, delegation, measurements, or model runs occurred. No formal report was created in this phase.
