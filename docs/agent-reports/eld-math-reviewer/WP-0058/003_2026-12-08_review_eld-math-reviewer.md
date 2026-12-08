# WP-0058 / 003: Independent Saved-Evidence Reconciliation of Scalar Completion Fences (`586991f0`)

- **Report:** `docs/agent-reports/eld-math-reviewer/WP-0058/003_2026-12-08_review_eld-math-reviewer.md` (`INDEX.md` WP-0058 `/003`, category: review, published unchanged by `eld-coordinator`; prior signed `/001` at `291dce63` stands intact)
- **Author / model / session:** `eld-math-reviewer` (independent non-author), Gemini 4 Neon (`xhigh` requested; `XHigh` selected in Google Antigravity CLI; backend-applied effort unexposed), session `9332267c-0e28-494d-9f19-1d4c96684bc3`, offline CPU-only stdlib Python `3.12.10` (`-I -B`; zero native runs, probing, or raw ETL access)
- **Reconciled revision & sources:** frozen commit `586991f0ea329d604a971da6d7418a7cee2d7f43` (`review/wp-0058-timeline`), prior scope-ranking commit `4abe2f135bbc9448bb99bdcc998140934773ffcd`, worker candidate `f66d739962b2204e5b7e8b5b49a6bb1f1748030b`; wheel upstream commit `cf30153c4c131c8164ee7798e5022d810682e2cb` (`CUDAScalar.cu` SHA-256 `fbe158090e0f1312a88d6283b2669894378dc4eb7915340e30bc518b07b6bb5c` and `CUDAFunctions.h` SHA-256 `574a03a19014c7335044410195877739dfb63c1914722f696591997c261832ef` verified bit-exact in authorized source folder; installed wheel header `c9515d4b...` and version file `0dd11eb0...` are outside reviewer scope and accepted only conditionally as recorded by chair)

## 1. Verdict on the Two Scalar Witnesses

**Verdict: JUSTIFIED AS A SECONDARY, SOURCE-CONDITIONED BOUND ONLY — DOES NOT REPLACE THE PRIMARY `cudaDeviceSynchronize` GATE (`[-10,646, +104,154]` ns).**

1. **Source binding verified (`cf30153c`):** `CUDAScalar.cu:52-62` (`_local_scalar_dense_cuda_impl`) allocates a 1-element pinned host buffer, obtains `cudaStream_t stream = at::cuda::getCurrentCUDAStream()`, invokes `at::cuda::memcpy_and_sync(..., sizeof(scalar_t), cudaMemcpyDeviceToHost, stream)`, and reads the copied scalar upon return. `CUDAFunctions.h:78-108` (`c10::cuda::memcpy_and_sync`) calls `cudaMemcpyAsync(..., stream)` (line `105`) immediately followed by `cudaStreamSynchronize(stream)` (line `106`) on the **identical stream handle**—requiring no global-stream assumption, only same-stream ordering of that single 8-byte copy.
2. **Trace witnesses verified against `page/timeline.json.gz`:** Exactly `2` `Memcpy DtoH (Device -> Pinned)` activities exist in `page/timeline.json.gz`, both on `stream 7` outside `wp55/*` layer scopes (end-of-step `argmax().item()` at relative window positions `0.520` and `1.000`). Both entries in `page/scalar-fences.json` (`ext=11377`, `corr=46039/46040`; `ext=22954`, `corr=92538/92539`) match `timeline.json.gz` bit-exact on `(start, end, stream, name, corr)`, satisfy strict nesting `item <= scalar <= copy < sync <= scalar <= item`, and contain **zero other worker-TID CUDA runtime calls** inside `scalar` or `item`:
   - **Witness 1 (`ext=11377`, `rel_pos=0.520`):** `copy = 399.5 µs`, `sync = 8.0 µs`, `sync_end - gpu_end = +343,835 ns` -> `+500 ns = +344,335 ns` (looser than primary `+104,154 ns`).
   - **Witness 2 (`ext=22954`, `rel_pos=1.000`):** `copy = 48.1 µs`, `sync = 418.9 µs`, `sync_end - gpu_end = +4,756 ns` -> `+500 ns = +5,256 ns` (active blocking wait on the 8-byte copy).
3. **Explicit scope caveats:** (a) `External id`, `bytes=8`, and `aten::_local_scalar_dense`/`aten::item` spans are exported from the private raw trace into `scalar-fences.json` rather than `timeline.json.gz`, so this verification is conditional on that extraction and the chair's recorded match against installed wheel header `c9515d4b...`; (b) because the tight `+5,256 ns` upper bound comes from **Witness 2 alone at the trailing edge (`rel_pos = 1.000`)**, applying `[-10,646, +5,256]` ns across the `828.9 ms` window assumes a stable relative host-device clock rate (zero unmodeled drift exceeding `500 ns`).

## 2. Independent Recomputation (`[-10,646, +5,256]` ns, Width `15,902 ns`)

Standalone offline replay directly from `page/timeline.json.gz` reproduces `page/scalar-result.json` to **`0 ns`** across all `6,973` strictly disjoint interior gaps (`811,619,372 ns` total):

| Metric | Primary (`[-10,646, +104,154]` ns) | Secondary (`[-10,646, +5,256]` ns) | Secondary `+5 / +25 / +100 µs` Sensitivity |
| --- | --- | --- | --- |
| `late` (`count`, full `ns`) | `991` (`330,905,244` = `40.77%`) | **`6,846` (`810,191,256` = `99.82%`)** | `6,835` / `6,705` / `970` |
| `issued` (`count`, full `ns`) | `91` (`161,853` = `0.02%`) | **`91` (`161,853` = `0.02%`)** | `88` / `67` / `25` |
| `ambiguous` (`count`, full `ns`) | `5,891` (`480,552,275` = `59.21%`) | **`36` (`1,266,263` = `0.16%`)** | `50` / `201` / `5,978` |
| `empty_observed_queue` gaps | `991` (`330,905,244 ns` full) | **`6,846` (`810,191,256 ns` full)** | — |
| `minimum_before_any_future_issue_ns` | `193,479,153` (`193.479 ms`, `23.84%`) | **`592,897,801` (`592.898 ms`, `73.05%`)** | — |

## 3. Confirmation & Correction of Successor Scope Ranking (Labels Only)

- **Earlier ranking confirmed exact at primary `+104,154 ns`:** Recomputing `page/successor-scopes.json` (`4abe2f13`, smallest enclosing `wp55/*` scope on the successor API call) matches all `17` rows bit-for-bit (`sum = 193,479,153 ns`).
- **Material rank reshuffle corrected under secondary `+5,256 ns` (`sum = 592,897,801 ns`, labels only):** Revealing `+399.419 ms` of shorter (`5–104 µs`) pre-issue gaps keeps `#1` and `#2` intact but substantially reshuffles ranks `3–11` (`wp55/decode_allow` drops `#3 -> #11`; `wp55/block_scores`, `wp55/decode_attend`, and `wp55/entmax` climb sharply):

| Rank (`+5.3 µs`) | Successor Scope Label | Secondary `gaps` / `min_pre` (`ms`) / `full` (`ms`) | Primary Rank (`+104.2 µs`, `min_pre` `ms`) |
| ---: | --- | --- | --- |
| 1 | `wp55/mlp` | `757` / `108.346` / `134.415` | `#1` (`55.997`) |
| 2 | `wp55/router_qk` | `1,028` / `107.225` / `137.554` | `#2` (`51.718`) |
| 3 | `wp55/block_scores` | `894` / `58.820` / `87.270` | `#6` (`8.640`) |
| 4 | `wp55/decode_attend` | `658` / `42.324` / `62.592` | `#10` (`4.974`) |
| 5 | `wp55/rotary2d` | `521` / `41.586` / `57.939` | `#5` (`8.756`) |
| 6 | `wp55/entmax` | `768` / `41.571` / `66.008` | `#11` (`3.616`) |
| 7 | `wp55/route_select` | `596` / `38.528` / `56.362` | `#9` (`6.464`) |
| 8 | `wp55/decoder_layer` | `425` / `33.865` / `47.032` | `#4` (`9.740`) |
| 9 | `wp55/dash_decode` | `379` / `33.674` / `46.089` | `#7` (`7.348`) |
| 10 | `wp55/moe_infer` | `373` / `29.002` / `41.454` | `#8` (`6.916`) |
| 11 | `wp55/decode_allow` | `36` / `23.372` / `25.199` | `#3` (`20.554`) |

*(Remaining labels at `+5.3 µs`: `wp55/rope_coords` `15.019 ms`, `wp55/moe_gate` `8.428 ms`, `outside` `3.180 ms`, `wp55/model_forward` `3.174 ms`, `wp55/cache_update` `2.994 ms`, `wp55/moe` `1.791 ms`. As noted in `successor-scopes.json`, each label tags the **next launch** after the gap—not which code or `Wait (Executive)` occupied the preceding interval.)*

## 4. Boundaries Unchanged

This secondary bound does **not** replace the primary device-wide `cudaDeviceSynchronize` gate, assumes no global-stream fence, draws **zero** physical WDDM submission conclusions (`nonzero_queued = nonzero_submitted = 0`), and leaves ordinary unprofiled timing and counterfactual speedup unmeasured.

*Signed: `eld-math-reviewer` (Gemini 4 Neon, `xhigh` requested / `XHigh` selected, backend effort unexposed, session `9332267c-0e28-494d-9f19-1d4c96684bc3`).*
