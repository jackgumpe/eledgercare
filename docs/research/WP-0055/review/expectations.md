# WP-0055 Independent Expectations, Admission Checklist, and Decision Logic

- **Role / Session / Model:** `eld-math-reviewer` · session `9332267c-0e28-494d-9f19-1d4c96684bc3` · requested Gemini 4 Neon / `xhigh` (`INDEX.md`, WP-0055) · actual Antigravity CLI, Gemini 4 Neon (`XHigh` selected; backend effort unexposed).
- **Independence & Revision:** Uninvolved in implementing the WP-0055 harness; frozen independently at base `74424a8b222e3264f67a7ee5e9addd9d04194f60` before inspecting the harness candidate or any new run data.
- **Governing Specs:** [WP-0054 Singleton-speed.typ §7](../../WP-0054/Singleton-speed.typ) (`be2a0d20fdf7b2d697e9ea763c0dcdafa8276102`) and [INDEX.md — WP-0055](../../../../INDEX.md).
- **Companion Checker:** [check_wp0055.py](check_wp0055.py) (pure Python stdlib, CPU-only, zero `torch`/CUDA/NVML imports, schema-neutral adapter).

---

## 1. Frozen Input, Runtime, and Prior Dense Archive Fingerprint

All numerical anchors below come directly from the three exposed WP-0015 dense native archives—`docs/research/WP-0015/carbon-evidence/carbon-dense-ab/segment-01-native/02-dense-native/`, `carbon-dense-ba/segment-02-native/02-dense-native/`, and `carbon-moe-01/segment-01-native_profile/02-dense-native_profile/`—with zero synthetic fixtures or mocks. All three archived records agree bit-for-bit on every output, count, and call-parameter field:

| Anchor | Exact Frozen Value (3-way archived agreement) |
| --- | --- |
| Source PDF SHA-256 / bytes | `a2fd2c3d5d3c4800fd8e47d2326ebcc4a98c95e395b6b2212358131a2e159d64` / `39,354` B |
| Common RGB SHA-256 / geometry | `01ea630bb7ae73deb5d6a305327d741692cf5508b3dd657f9bb56494fb2ce98c` / `2550 × 3301` RGB, 300 DPI (`pypdfium2==5.15.2`, `pdfium=159.0.8149.0`) |
| Model & tokenizer | Baidu `Unlimited-OCR-2` rev `0480966938291445591f69f08a13b041c073a96a` (BF16, `B=1`, greedy, ordinary depth 12); `LlamaTokenizerFast` (`c55c165e32c5a67830362a53e1f548c8930dcc8469efa30ff3252a982799c589`) |
| Raw `window_token_ids` | Length `363`; canonical JSON SHA-256 `7be2ebd2e309b91dc7b9c286c3c8bafc0a9dbb1946bd67d5fc9544e60108ef15` (`eos_id = 1` excluded from returned IDs) |
| `raw_output` UTF-8 SHA-256 | `ea52e164991d88e6b6ec8baa335238acd6543a939e548bc5de48641e7a540680` |
| `page-001.json` canonical SHA-256 | `296f36eb31f60b1f22cb9f9bfe7521c6cb27ccbfeed54d61569cb2c717db3c3c` (`state="complete"`, 6 spans, 1 table of 7×6 = 42 cells, 2 empty) |
| `prediction_sha256` | `ff6385be3eff137b022eda9a835cbf515f87130d56e993c201ebed740d16f3c7` |
| Stops, lengths, kernel path | `finish_reason="stop"`, `num_pages_out=1 == expected_pages`, `prompt_len=279`, `visual_tokens=273`, `forward_count=364` (1 prefill + 363 decode), `kernel_path="triton_import_failed_dense_fallback"`, `triton_starts=12`, `triton_none_returns=12`, `dense_starts=12` |
| Guard & call semantics | `prompt="Multi page parsing."`, `crop_mode=false`, `temperature=0.0`, `page_count_guard=true`, `max_page_tokens=20000`, `no_repeat_ngram_size=35`, `ngram_window=128`, `ngram_whitelist_token_ids=null`, `dash_topm=16`, `eval_mode=false`, `max_length=131072`, `max_new_tokens=8000` (record actual frozen value), `DASH_STAGE0` bound explicitly (`head_cls` default in `config.json`) |
| Archived stock VRAM | `cuda_max_allocated_bytes = 7,293,326,848` (`6.792 GiB`); `cuda_max_reserved_bytes = 7,480,541,184` (`6.967 GiB`, leaving `1.033 GiB` under the `8 GiB` cap) |
| Historical unpaired dense clocks | `ab` ordinary: outer `elapsed_s = 36.572 s`, post-first (`first_token→generate_end`) `36.051 s`, `first_token→last_token` `35.959 s`; `ba` ordinary: `40.394 s` / `39.837 s` / `39.734 s`; `prof` instrumented: `44.737 s` / `44.136 s` / `44.026 s`. Historical unpaired `A/A` spread: `10.45%` outer, `10.50%` post-first. |

---

## 2. Frozen Parity, Schedule, Clock, and Resource Decision Logic

1. **Schedule & 4/4 completeness:** Exactly **4 measured warm calls** inside one resident `B = 1` process in strict **`A, B, B, A`** order (`Order 1 = (A1, B1)`, `Order 2 = (B2, A2)`), where `A` is ordinary stock and `B` is observation-only stock. Cold load time is recorded separately. At most one separate excluded warm-up call (e.g., exposed WP-0014 `A.pdf` or exposed dense warm-up if declared) runs before `A1` and is tagged `warmup = true`, excluded from the four-call denominator. **All 4/4 assigned calls must complete**; missing observations, timeouts, memory overruns, extra/dropped calls, or parity mismatches are counted in the 4-call denominator and disqualify admissibility (`failed_gate` or `unresolved`).
2. **Complete parity (archive + contemporaneous):** Every measured call `A1, B1, B2, A2` must match both the archived fingerprint above and each other on: `source_sha256`, `rgb_sha256`, exact 363-element `window_token_ids`, `raw_output`, `finish_reason="stop"`, `eos_id=1` excluded, `num_pages_out=1 == expected_pages`, `prompt_len=279`, `visual_tokens=273`, `forward_count=364`, `kernel_path` and `DASH_STAGE0`, aligned guard/call kwargs, and (when parser outputs are saved) `page-001` / `prediction_sha256`. Any mismatch fails parity immediately; report first diverging token index.
3. **Clock definitions (strictly separated):**
   - **Outer synchronized wall clock (`outer_s`):** Synchronized outer page call elapsed time (excluding cold model load; must declare whether PDF rendering and publication commit are inside or outside `outer_s` identically for all 4 calls).
   - **Post-first clock (`post_first_s`):** Must declare and keep invariant across all 4 calls which boundary is used—preferring `first_token → generate_end` (`36.051 s` in archived `ab`, matching WP-0054 §6) and cross-checking against `first_token → last_token` (`35.959 s`) and `time_s - prefill_time_s` (`36.052 s`) whenever `clock_marks_ns` are present.
4. **AB/BA perturbation and A/A, B/B repeatability formulas (evaluated on `outer_s`, mirrored on `post_first_s`):**
   - Order 1 (AB): signed $\Delta_1 = B_1 - A_1$, signed relative $(B_1 - A_1)/A_1$, absolute relative $|B_1 - A_1|/A_1$.
   - Order 2 (BA): signed $\Delta_2 = B_2 - A_2$, signed relative $(B_2 - A_2)/A_2$, absolute relative $|B_2 - A_2|/A_2$.
   - **Hard perturbation gate:** $|B_1 - A_1|/A_1 \le 0.05$ **and** $|B_2 - A_2|/A_2 \le 0.05$ on `outer_s`.
   - **Hard A/A repeatability gate (denominator = smaller A):** $\frac{|A_2 - A_1|}{\min(A_1, A_2)} \le 0.05$ on `outer_s`.
   - **B/B repeatability (denominator = smaller B):** $\frac{|B_2 - B_1|}{\min(B_1, B_2)}$ MUST be computed and reported on both `outer_s` and `post_first_s` (any excess $> 5\%$ flagged explicitly).
5. **Resource & timeout ceilings:** Every call must satisfy `cuda_max_reserved_bytes <= 8 GiB` (`8,589,934,592` B) and `outer_s <= 120.0 s`. Peak allocated and reserved bytes must be reported per call.

---

## 3. Trace Attribution, Interval Union, Teardown, and Scope Limits

1. **Single-axis host/device correlation:** Observer traces (`B1`, `B2`) must correlate CPU launch/issue spans and waits with GPU execution intervals (`[start_ns, end_ns]`) on a common time axis per step $t \in \{0,\dots,362\}$ and active length $S = 279 + t$, resolving: rotary/coordinates, index-key concat, `head_cls` pad + block reductions (`k_bar`), top-k/entmax routing, BF16 `DynamicCache` concat, FP32 `k/v.float()` casts, main attention, MoE (gate/sort/count-transfer/expert-loop/shared), `lm_head`, guards, streamer, and host waits.
2. **Interval union vs. occupancy & raw sums:** Device-busy time over any declared bracket `[T_start, T_end]` MUST be computed as the exact Lebesgue measure of the union of closed GPU kernel intervals $\mu(\bigcup_i [s_i, e_i])$, with `overlap = sum(e_i - s_i) - union` and `idle_gap = (T_end - T_start) - union`. Raw kernel-time sums can exceed wall span under overlap, and SM occupancy measures warp residency rather than timeline busy coverage—neither substitutes for interval union.
3. **Sampled-trace honesty & block-boundary trends:** If `B` samples fewer than `363` decode steps, exact sampled step indices and coverage fraction (`sampled / 363`) must be declared; un-sampled steps must not be extrapolated silently. Attribution must inspect both step-$t$ trends and `S mod 32 == 0` vs. `S mod 32 != 0` alignment steps (`head_cls` `F.pad` trigger).
4. **Observer teardown before `A2`:** Because the schedule is `A1, B1, B2, A2`, all hooks, monkey-patches, profilers, and trace buffers attached for `B1`/`B2` must be completely removed and verified clean before `A2` starts. Residual observer hooks on `A2` silently corrupt `|B2 - A2|/A2` and `A/A`.
5. **Decision & window limitations:** Per WP-0054 §7, raw kernel sums and aggregate busy fraction alone cannot select a rewrite; candidate upper-bound savings must be evaluated by zeroing candidate nodes on the order-invariant realized critical chain. This four-call, single-page (`P = 279`, `n = 2` per arm) diagnostic cannot estimate within-order variance, cannot prove a candidate speedup or meet the `≥ 5%` uninstrumented promotion gate, and cannot establish 60-page Packet A (`P = 827`, 20 windows) or population benefit. Any failure of parity, completeness, teardown, `≤ 5%` outer gates, or trace attribution returns **`unresolved`** (never an attribution claim).

---

## 4. Pre-Release Harness Admission Checklist (For Frozen Candidate Inspection)

Before signing `/001` admission on the frozen harness SHA, verify statically by code inspection:
- [ ] Zero edits to read-only Baidu weights/modules, `transformers` `cache_utils.py`, Q0 kwargs, guards, streamer, or product code; no optimization switches enabled.
- [ ] Exposed inputs only (`a2fd2c3d...` dense PDF + `01ea630b...` RGB check; optional single excluded WP-0014 `A.pdf` warm-up); zero sealed data paths.
- [ ] Exact resident single-process `A, B, B, A` schedule (4 measured calls, separate cold load, separate excluded warm-up).
- [ ] Complete observer teardown & restoration verified before `A2` (`A1` and `A2` run genuinely uninstrumented stock).
- [ ] Both synchronized `outer_s` and unambiguously defined `post_first_s` clocks recorded identically on all 4 calls, plus per-call peak CUDA reserved/allocated bytes and `120 s` timeout enforcement.
- [ ] Witness capture on `A` uses only lightweight existing outputs (any witness requiring extra hooks is restricted to `B` and labeled explicitly).
- [ ] Trace schema preserves raw `[start_ns, end_ns]` intervals (or exact interval-union summary), host/device correlation IDs, sampled step indices, and all required DASH/MoE/rotary/copy/reduction labels.
