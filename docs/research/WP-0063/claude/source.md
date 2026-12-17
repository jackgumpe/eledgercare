# WP-0063 runtime first pass. Where does an ordinary Windows OCR page spend its time?

eld-owner-probe, independent initial return. Claude Opus 5.5 (`claude-opus-5-5`), requested effort high, new Claude Code session. Worktree `w063-claude`, branch `review/wp-0063-runtime`, reservation `88192834986a58f837c948a0dd66df49367a7d6d`. Evidence read at archive `287db652faf967524798ed21b44e5fc6cc62688f`. `git diff --stat 287db652 HEAD` over every pinned research, coordination and worker path is empty, so the checkout equals the archive for these inputs. No model was loaded and no worker, device, trace or clock was run. No other WP-0063 role, candidate or advisory file was opened.

## Bottom line

1. **The ordinary page is host-bound.** In all six WP-0056 rows the submitting thread was on-CPU for 0.979 to 0.988 of the synchronized wall time, while mean device utilization was 9.0 to 10.7%. The device-busy proxy (mean utilization × wall) is 4.35 to 4.50 s in every row. Decode after the first token is 98.5% of each page.
2. **A6 is a natural experiment.** Row 06-A6 was 7.5 s (15.6%) faster than 05-A5 with the same 363 IDs, the same device-busy proxy (4.36 vs 4.35 s) and the same GPU clocks. The whole gain fell in host-or-idle time. Its utilization stepped from about 9 to about 11–12% about 11 s into the page, which points to an environmental change in host speed. The archive therefore already shows that page time responds strongly to host speed with output unchanged. It does not identify the cause.
3. **Host and device are serialized twelve times per token.** Every MoE layer calls `tokens_per_expert.cpu()` (`_sparse_base_impl.py:790`), and the decode loop calls `int(torch.argmax(logits))` (`modeling_unlimitedocr.py:1176`). That gives 11 + 1 = 12 forced drains per token, about 4,368 per page. A model that lets host issue overlap device work across a whole token is wrong for this path.
4. **Active waiting on a busy device is bounded.** Because the device is idle at least 89% of the time, spinning while kernels run can absorb at most about 4.5 s per page. For waiting to explain half of decode, each drain would need about 4.3 ms of extra latency between issue or completion and host return. That is the quantity separating costly submission from active waiting. It is unmeasured on an ordinary page.
5. **WP-0059's filesystem waits are not an ordinary-page lever above about 2%.** Ordinary on-CPU time leaves at most about 1.0 s per page for all blocked time. The instrumented window ran each forward at about 1.9× ordinary cost.
6. **WP-0057's open frequency premise is settled at source level.** The main and indexer rotary modules are built from the same config keys with equal arguments, and all twelve layers run the same coordinate state machine from one shared prefill seed. Per token, 24 rotary calls compute one distinct (cos, sin) pair. Live buffer bytes and kernel determinism remain runtime obligations.
7. **The checksum controls do not calibrate OCR observation.** WP-0060–62 time a ctypes CRC loop with deliberate sleeps. That loop has no Python model code, ATen, CUDA or WDDM path, so its recorder effects do not transfer to page latency or to a 5% gate.

## 1. Timer and counter nesting (inspected)

Order inside one WP-0056 row (`docs/research/WP-0056/stock.py:58-69`, `docs/research/WP-0055/harness/wp55.py:317-374`, `docs/research/WP-0015/astra/trial.py:47-93`, `workers/local_ocr/local_ocr/worker.py:164-177`).

| Level | Opens | Closes | Includes beyond the next level |
|---|---|---|---|
| CPU bracket | `cpu_times()` before `run_row` | `cpu_times()` after | parity read, `model_fingerprint`, fsync of `.call.json` |
| `outer_sync_s` | `sync_begin_ns` after synchronize | `sync_end_ns` after synchronize | nothing for A rows (observer off) |
| `inner_page_sync_s` | `page_begin_ns` | `page_end_ns` | `max_memory_reserved` read |
| `page_elapsed_s` | `accepted` | `committed` | PDF read and SHA-256, render and RGB SHA-256, four fsync'd publishes (window, raw, page, prediction) |
| `engine_s` | `engine.read` entry | return | two `Generation.verify` namespace scans (`generation.py:57-62`), monitor install and uninstall, page assembly |
| `native_infer_s` | `perf_counter` after synchronize | after synchronize | input building, vision, prefill, decode, decode of text |
| `post_first_s` | first `TextStreamer.put` | `_uocr_generate` return | the decode loop only |

`timing.json` is published after `committed`, so its fsync lies outside `page_elapsed_s` but inside `outer_sync_s`. Outer minus native is 0.12 to 0.14 s per row, and native minus post-first is 0.4 to 0.6 s. Decode therefore dominates every outer clock. Thread times come from `GetThreadTimes` and every recorded delta is an exact multiple of 1/64 s (R2 `tick_ok`), so each delta carries about ±31 ms of tick quantization. That is negligible against 47 s.

## 2. What "ordinary" contains (inspected)

The A rows are production-like, not uninstrumented.

- `sys.monitoring` tool 4 (`observer.py:113-127`) sets local PY_START/PY_RETURN on about 13 code objects and the global EXCEPTION_HANDLED event. WP-0055's `CommonMonitor` adds counters for both guards and `TextStreamer.put` (`wp55_observe.py:54-78`). The callbacks fire about eight times per token, which is small.
- `StageMonitor` inserts two `torch.cuda.synchronize()` calls around vision (`native.py:43`, `native.py:51`). These are prefill only.
- `infer()` passes `stream=not eval_mode`, so streaming is on (`modeling_unlimitedocr.py:1094`, `:1155`). `TextStreamer` prints with flush to a stdout file opened by the supervisor (`WP-0056/supervise.py:90-93`). That costs about one `WriteFile` per word.
- The supervisor spawns `nvidia-smi` about every 2.2 s, each query taking about 70 ms (`supervise.py:51-75`, R1 sample spacing). This NVML client is present in every row and was not varied.
- The worker runs windowless (`CREATE_NO_WINDOW`) at default priority. Power-throttling state, CPU model, CPU frequency and power plan are not recorded anywhere in the pinned records.

## 3. Native decode order, syncs and buffer lifetimes (inspected source)

All 12 decoder layers are DASH (`sparse_attention_freq` all 1). Layer 0 is dense and layers 1–11 are MoE with 64 routed experts, 6 per token and 2 shared (`config.json`). The model copies in `research/astra/sources/` match the pinned manifest git blob SHA-1 values for all seven Python and two JSON files present (R5).

Per decode step (`modeling_unlimitedocr.py:1166-1195`).

1. `lm_head(h).float()[0,-1]` on the device.
2. `_uocr_no_repeat_ngram` (`:608-623`) runs in Python over up to 94 windows of 35 IDs. It writes to the device only when the banned set is non-empty.
3. `_uocr_page_count_guard` (`:583-605`) writes one scalar fill before the first `<PAGE>`.
4. `int(torch.argmax(logits))` is drain 12.
5. `torch.tensor([[nxt]], device=…)` and `torch.tensor([[pos]], device=…)` create two pageable host-to-device copies per token. ATen's blocking copy normally synchronizes the stream (assumption, ATen source not in tree). The device is already idle here, so these cost latency, not overlap.
6. `self.model(...)` runs, then in each layer `_dash_decode_forward` (`modeling_deepseekv2.py:484-531`) followed by MoE.

Inside each layer the following state and lifetime facts matter.

- `_main_rope_coords` (`_sparse_base_impl.py:1451-1486`) replaces `st['page']` and `st['tok']` with new tensors every step. The returned `[1,1]` views get new addresses each token.
- `past_kv.update` concatenates BF16 K/V (transformers `DynamicCache`, not in tree). `idx_k = torch.cat([...])` (`modeling_deepseekv2.py:516`) grows the router key cache by one row per step. Both allocate a new, slightly larger block and free the old one every token.
- `_decode_attend` casts the whole K and V cache to FP32 and expands heads every step (`:475-479`). This is O(S·H·D) device work and allocator churn that grows with position.
- `_uocr_dash_decode_allow` (`modeling_unlimitedocr.py:482-528`) and the router run as device tensors without host reads.
- `DeepseekV2MoE.forward` takes `moe_infer` in eval (`_sparse_base_impl.py:745`). `moe_infer` (`:751-824`) reads `tokens_per_expert.cpu().numpy()` (drain) and then loops in Python over all 64 experts, launching 6 routed expert MLPs.
- The decode mask is skipped (`_sparse_base_impl.py:3958-3959`). The remaining `.item()` sites in the base file are prefill, page-building or logging functions (scan in §9).
- The Triton attempt and dense fallback happen only in prefill (`modeling_deepseekv2.py:447-451`). That gives 12 failed imports per page, matching `triton_starts = dense_starts = 12`.

The drain structure rules out capturing a whole decode step as one CUDA graph without changing `moe_infer`. It is consistent with WP-0057 restricting its cut to one rotary call.

## 4. Host versus device on ordinary pages (record checks R1–R3)

**Model.** Index tokens by t and the 12 drain segments of a token by k. Let h_tk be host time from the previous drain's return to the drain call (Python, dispatcher, allocator, launch and driver submission, in user or kernel mode). Let d_tk be device busy time for the segment's work. Let q_tk be delay between issue and device start not caused by device busy time (deferred physical submission), and ℓ_tk the latency from device completion to host return. Then segment wall time satisfies

  max(h_tk, d_tk) ≤ s_tk ≤ h_tk + q_tk + d_tk + ℓ_tk

and the decode time is T = Σ s_tk with N = Σ 1 ≈ 4,368 drains per page. With D = Σ d_tk,

  Σ h_tk ≥ T − D − Σ (q_tk + ℓ_tk).

**Observation (R1, R2).** For 01-A1 the outer wall is 47.6 s, decode T ≈ 46.9 s, D ≤ 4.50 s (utilization proxy over the whole row) and on-CPU time = 0.979 of wall. WP-0059 recorded 6,974 device intervals over two decode forwards, about 3,487 device activities per token. Host-or-idle time is therefore about 118.8 ms per token, or about 34 µs per device activity.

**Worked example.** If the mean of q + ℓ is 50 µs, Σ h ≥ 46.9 − 4.5 − 0.22 = 42.2 s, so host issue is at least 90% of decode. For host issue to fall below half of decode, the mean of q + ℓ must exceed (23.45 − 4.5) / 4,368 ≈ 4.3 ms per drain.

**Boundary.** The bound depends on the utilization proxy. `nvidia-smi` utilization reports the fraction of a driver sampling period in which any kernel ran. It counts a tiny kernel as busy for its whole lifetime and ignores copy engines. The proxy is a coarse estimate of D, not a measurement (assumption, driver semantics not in tree). If D were 3× larger, the conclusion would still hold.

**A6 (R1, R3).** Adjacent-row differences were +0.6%, −1.1%, +1.1%, +0.8% and then −15.6%. In A1–A5 the utilization series are flat at 8–11 across the page. In A6, samples 1–5 average 8.8 and samples 6–19 average 11.4. If device work per token is unchanged, the later part of A6 ran about 23% faster per token. On-CPU fraction (0.988) and kernel share (0.264) barely changed, so the thread spent its time the same way, only faster. The records cannot tell a faster clock, less contention (Chrome, Steam and ProtonDrive are admitted desktop graphics clients in the WP-0056 inventory) or a changed memory or allocator state apart. Cycle counts would.

**Falsifier for item 1.** An ordinary page with on-CPU fraction near 0.98 but per-drain latency q + ℓ measured in milliseconds would move most of T into waiting. Under blocking-sync scheduling, a collapse of the on-CPU fraction well below 0.85 with unchanged wall time would do the same.

## 5. Costly submission versus active waiting

Both mechanisms fit a thread that is 98% on-CPU and a device that is about 91% idle.

- **M1, costly submission.** h dominates. Launches start the device promptly and drains return within microseconds. Savings from host-side changes pass through almost 1:1 until h_tk ≈ d_tk per segment.
- **M2, deferred submission with spinning.** q is milliseconds per drain because WDDM or the driver holds the batch until the drain flushes it. The host spins (user time plus yields in kernel time) while the device is idle. Host-side code cuts save little. Reducing the number of drains or the batching delay saves a lot.

The 27% kernel share does not separate them, because driver submission and yield-based spinning both run in kernel mode. WP-0058's 991 definitely-late host entries and the scalar-fence host/device shift interval of about −11 to +5 µs favour M1, but only under CUPTI tracing, which can change submission behaviour and made each forward about 1.9× slower. M1 versus M2 remains open on an ordinary page.

## 6. WP-0057 rotary contract audit

Confirmed against source. `V` is `[1,10,1,128]` BF16. Inverse-frequency lengths are 63 and 1 (`dim=128`, `page_pairs=1`). The forward body (`_sparse_base_impl.py:2046-2061`) is FP32 under disabled autocast, with `remainder(int64, 2)`, two multiplications, two concatenations, cos, sin and two casts to `V.dtype`, about 10 device kernels when the `.to`/`.float` calls on already-FP32 buffers are no-ops (assumption on ATen dispatch). The staging requirement is correct, because the coordinate views get new storage every token (§3). The fallback branches at `modeling_deepseekv2.py:126-143` are described accurately, and `index_dim == head_dim == 128` selects the 2D indexer rotation.

**New source fact.** WP-0057 left open whether main and indexer frequencies are equal. The main module takes `(head_dim=128, sparse_rope_tok_theta=10000, sparse_rope_page_theta=256, sparse_rope_page_pairs=1, sparse_main_rope_tok_freq_mode="resample", sparse_rope_page_mod=2)` (`_sparse_base_impl.py:1416-1425`). The indexer takes the same values from `sparse_index_dim`, `sparse_rope_tok_theta`, `sparse_rope_page_theta`, `sparse_rope_page_pairs`, `sparse_rope_tok_freq_mode` and `sparse_rope_page_mod` (`:2330-2347`). Both receive `v` and the same `coords` tuple (`modeling_deepseekv2.py:503-511`). The model forward hands one `_rope2d` and one `_page_rope_meta` to every layer (`modeling_unlimitedocr.py:686-693`), so the twelve per-layer state machines start equal and apply identical transitions. Per token, the 24 rotary calls therefore compute one distinct value pair, provided that live buffer bytes are equal after placement and that the elementwise kernels are deterministic. Both are cheap one-time runtime checks.

**Objections for any graph or sharing design.** (a) A single static output pair reused for main and indexer within one layer is safe on one stream only if every consumer of the earlier result is enqueued first. The main `(cos, sin)` also feeds the indexer fallback argument, so a later fallback would alias overwritten storage. (b) A per-call graph adds two staging copies and one graph launch per call. On a path costing about 34 µs of host time per device activity, the net saving depends on the host cost of graph launch on WDDM, which is unmeasured. (c) Deduplicating 23 of 24 calls per token removes about 230 of about 3,487 device activities (6.6%). Under the hypothetical assumption of uniform per-activity host cost, that would be about 7.8 ms per token (about 6% of a page). The assumption is unverified, so the figure is not a prediction. (d) Graph pools and warmed allocator blocks persist when the treatment is switched off in a resident process. That carries over into later control rows.

## 7. WP-0058/59 capture assumptions and transfer

- Each was one cold page with no OCR warm-up (first token at 23 s). The window covered decode forwards 201–202, which is warm by then.
- Kineto with CUDA activities plus monitoring tags ran each two-forward window in 495–499 ms (R4), about 1.9× the WP-0056 ordinary 262 ms and about 2.1× WP-0055's own A1 rate. The CUPTI and `record_function` costs are per operation and per launch, so launch-dense segments inflate more than heavy kernels. WP-0059's residence shares (gate projection, heap, rotary) therefore do not transfer to ordinary pages without a uniform-inflation argument.
- WP-0058's post-first decode (45.86 s) nearly equals ordinary decode (46.9 s), so ETW CPU sampling outside the Kineto window did not visibly change decode speed on that page. That is one page, so the comparison has no error estimate.
- The three WP-0059 waits (72.4 ms, frame walk plus storage completion) lie inside the instrumented window. Ordinary on-CPU fraction caps all blocked time at about 1.0 s per page (§4). Whatever their origin, such waits can move an ordinary page by at most about 2%.

## 8. WP-0055 pairing and the 5% gate (runtime side)

WP-0055 ran A1, B1, B2, A2 in that order at 42.5, 47.0, 53.3 and 50.1 s native, a monotone rise across the first three rows. The explicit observer costs (window inflation about 0.24 s, profiler stop 0.65–0.72 s inside the page, export 0.66–0.74 s inside the outer clock) total about 1.6 s. The residual 2.3–3.5 s in each B−A outer difference is unexplained drift. WP-0056 shows the same host regime changing within one resident process (§4). Six pairs at a 5% threshold are credible only if pairs are much shorter than the regime-switch interval and the regime covariates are recorded. Those covariates are host cycles, system CPU load, GPU clocks and power state. Pre-declare the covariate rule rather than excluding rows after the fact. In WP-0056 one step in five adjacent differences exceeded 5%.

## 9. Parity gaps

`parity()` (`wp55.py:266-299`) checks IDs, stop, pages, prompt length, raw text, kwargs, kernel path, forward count, visual tokens, the page and raw links, and guard **call counts**. Guard **decisions** (the banned sets and page-guard branches) are never recorded. Identical IDs imply identical argmax outcomes on this page only. Logits and hidden states are not compared, so a near-tie that a host-side change could flip on another page is invisible. Everything rests on one source page with 363 IDs. The warm-up page differs (57 IDs).

## 10. Smallest discriminating observations

1. **Already done offline (R1–R3).** Device busy time stays constant while host-or-idle time moves. Host-side speed matters for an unchanged page.
2. **Cheapest live addition, for a separate release.** Keep ordinary rows with no Kineto and no ETW. Add per row `QueryThreadCycleTime`, `QueryProcessCycleTime`, `GetSystemTimes`, `gc.get_stats()` and one power-throttling or plan readout. These are a few syscalls outside the decode loop. For an A6-like step, equal cycles with less wall time would indicate clock or contention, while fewer cycles would indicate less host work. This decides whether a 5% paired design needs covariate stratification.
3. **For M1 versus M2, if the chair needs it.** Run one ordinary pair with CUDA blocking-sync scheduling set before context creation. Under M1 the on-CPU fraction drops by at most about D/T plus wake-up overhead (about 10–15 points) and wall time rises slightly. Under M2 the on-CPU fraction collapses. This is an intervention on the wait mechanism, not a pure observation, and its own wake-up cost (about 4,368 wake-ups) must be counted.

## Inspected versus assumed

| Item | Status |
|---|---|
| Timer nesting, monitoring scope, stdout path, supervisor poller | inspected source |
| 12 drains per token (11 MoE `.cpu()` and argmax), decode mask skipped, Triton in prefill only | inspected source |
| Main and indexer rotary arguments equal, shared per-layer seed | inspected source |
| Device busy ≈ utilization × wall | assumption on `nvidia-smi` semantics |
| Pageable `torch.tensor(..., device=)` synchronizes the stream | assumption, ATen not in tree |
| `DynamicCache.update` concatenates and `get_seq_length` reads only shapes | assumption, transformers not in tree |
| CUDA spin or yield scheduling default on this host | unknown |
| CPU model, frequency, power plan, throttling, SMT sharing | unrecorded |
| ~3,487 device activities per token | observed in the WP-0059 instrumented window, assumed equal ordinarily |
| ~10 kernels per rotary call | source count, dispatch assumption |

**Not in tree.** `configuration_deepseek_v2.py`, `conversation.py`, `packing_patch.py`, the tokenizer files, transformers, torch/ATen, CUDA and the WDDM driver. Module-level tallies of WP-0059 J samples are not in the published rows I read.

## Commands

From the worktree root with Python 3.12 stdlib only.

```text
git rev-parse HEAD                                  # 88192834986a58f837c948a0dd66df49367a7d6d
git diff --stat 287db652faf967524798ed21b44e5fc6cc62688f HEAD -- docs/research docs/coordination/WP-0055 ... workers   # empty
python -I -B docs/research/WP-0063/claude/record_checks.py > docs/research/WP-0063/claude/record_checks.out.txt
```

Sync-site scans used inline `python -I -B -c` over `research/astra/sources/hf-*.py.txt`, mapping each `.item()`, `.cpu()` and `.tolist()` line to its enclosing `def`. Lines 205, 1638, 2460–2496, 2561–2595, 2775–2834 and 2996 map to `_get_unpad_data`, `_attn_forward` logging, `_build_page_aware_ids`, `_page_rope_offsets`, `_log_image_mask`, `_log_token_coverage` and `_blk`. None is on the decode path. A private copy of the earlier single-purpose check is kept in role scratch.

**Files.** `docs/research/WP-0063/claude/source.md`, `record_checks.py`, `record_checks.out.txt`.
