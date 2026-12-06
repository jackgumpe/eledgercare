# WP-0055 / 003: Independent Saved-Output Replay and Gate Disposition (`48f36fa7` / `ca2959d2`)

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0055/003_2026-12-06_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md` — WP-0055 (`eld-math-reviewer`, `/003`)
- Category: review
- Author / agent ID: `eld-math-reviewer` (independent non-author reviewer; non-author independence applies solely to Gemini — uninvolved in authoring/amending the harness, running the suite, or producing the evidence freeze)
- Actual model / effort: Gemini 4 Neon (`xhigh` requested per `INDEX.md`; `XHigh` selected in Google Antigravity CLI; actual backend-applied effort not exposed), session `9332267c-0e28-494d-9f19-1d4c96684bc3`
- Execution environment: Google Antigravity CLI, Windows, pure Python `3.12.10` stdlib CPU-only replay (`-I -B`; zero `torch`, CUDA, NVML, model/runtime import, or hardware execution)
- Published by: `eld-coordinator` (unchanged on author's behalf)
- Timestamp: 2026-12-06T04:25:00Z
- Repository / branch: `jackgumpe/eledgercare` / `review/wp-0055-observer`
- Base revision: `e329aaed3da8fa12c48d69738667bd0a326b39ab` (packet base); frozen reviewer checker `532b87c65b35ed577d8b9b210190f55fae628ede`
- Deliverable / inspected revisions:
  - Exact executed harness candidate: `d6e80a9bb6b10d7e3c28ae65c96117d491c3357d`
  - Frozen saved-evidence commit: `48f36fa763681f029bc1c3c2f08bb1ede9b558de` (lease `1474183ed0d47b5a57e74e64b76215b56529aad4`, return `93007f82767c4a67e93ebc06c8bf7e8753cc85ad`)
  - Supplemental evidence commits inspected: `6cad3f1af9d8fd289043a93eb7f8380f4f9e3313` (`source-attribution.json`), `f2c0c9683428415e496addf61b26e448e8242948` (`published-evidence.json`), `ca2959d27b87cf6f500681f693fc65a159c5def0` (`paired-gates.json`, worktree HEAD)
- Previous report: `docs/agent-reports/eld-math-reviewer/WP-0055/001_2026-12-06_review_eld-math-reviewer.md` (published at `8839fa98dacdf195e6e834c1d8a09aeffa4cefdf`, SHA-256 `7195fab1359b5dbc7a67c23464c9848d04323838aea634d877592af15abedbb2`)
- Related or reviewed artifacts:
  - Frozen checker (unchanged): `docs/research/WP-0055/review/check_wp0055.py` (`30,761` B, SHA-256 `9c7036ea49873b538371eeae53b1ddf0c59e852ce9f46c4c2d58a808921d2643`)
  - Reviewer schema adapter & replay script (retained unchanged): `docs/research/WP-0055/review/replay_wp0055.py` (`44,897` B, SHA-256 `955ab9bff76d5aed27405ccf2a974a99e42bde33cfd2f823f9b9fbe86352603e`)
  - Reviewer retained replay output (unchanged): `docs/research/WP-0055/review/replay_results.json` (`199,794` B, SHA-256 `9841d5a12133051e233218ac636beea4ce37901a49916257d85a00fdc6387184`)
  - Frozen evidence & coordination returns: `docs/research/WP-0055/evidence/{observations,paired-gates,source-attribution}.json`, `00-warmup..04-A2/*`, `docs/coordination/WP-0055/{returns/suite-01,leases/suite-01,qualification,admission,evidence-freeze}.json`, and published WP-0015 references (`carbon-dense-ab`, `carbon-dense-ba`, `carbon-moe-01`)
- Status: ready-for-review
- Next owner: `eld-coordinator`

---

## 1. Gate Decision & Summary

**Actual Gate Decision: `UNRESOLVED` (diagnostic timing gates failed; parity, completeness, resource, and teardown gates passed).**

Executing the independently frozen checker `check_wp0055.py` (`532b87c65b35ed577d8b9b210190f55fae628ede`) unchanged via `replay_wp0055.py` against all three published WP-0015 dense archives (`--verify-archive`, exit `0`, `strict_complete=true`) and all four frozen WP-0055 measured calls at `48f36fa763681f029bc1c3c2f08bb1ede9b558de` yields **`frozen_checker_verdict = "unresolved"`** with `gate_failures = []` and five recorded `unresolved_reasons`:
1. **Outer `A/A` spread (`|A2 − A1| / min(A1, A2)`):** **`17.7624%`** (`+7.5769 s / 42.6572 s`) `> 5%` (**FAIL**).
2. **Order 1 `AB` outer perturbation (`|B1 − A1| / A1`):** **`12.1221%`** (`+5.1710 s / 42.6572 s`) `> 5%` (**FAIL**).
3. **Order 2 `BA` outer perturbation (`|B2 − A2| / A2`):** **`7.7923%`** (`+3.9144 s / 50.2342 s`) `> 5%` (**FAIL**).
4. **Warning (reported):** Outer `B/B` spread (`|B2 − B1| / min(B1, B2)`) = **`13.2148%`** (`+6.3204 s / 47.8282 s`) `> 5%`.
5. **Missing explicit trace label (`B1`, `B2`):** `missing = ['label:index_pad']` in `replay_results.json` because no native `wp55/index_pad` `record_function` tag exists and the initial adapter checked only inner `External id`-linked `cpu_op` names (`aten::fill_`/`aten::copy_`) rather than enclosing `aten::pad` spans. Independent inspection of enclosing `cpu_op` rows inside `wp55/block_scores` confirms **0 `aten::pad` ops at `d=201` ($S=480$) vs `12 + 12 = 24` `aten::pad` ops at `d=202` ($S=481$)** launching `48` device events (`0.0366 ms` total in both `B1` and `B2`). Resolving that adapter miss leaves the **`unresolved`** verdict unchanged because all three `<= 5%` outer clock gates fail cleanly.

All structural, parity, resource, teardown, and trace-correlation requirements **passed**:
- Single resident process (PID `28156`, creation FILETIME `134410000613672662`, `child_return = 0`, `launcher_return = 0`, `halted = null`), strict `A, B, B, A` schedule (`4/4` completed), separate cold load (`54.5802 s`, `load_ms = 23,267 ms`), and 1 excluded warm-up (`00-warmup`, `A.pdf`, `28.4634 s`, `57` IDs, `stop`, `58` forwards, `ngram_guard = page_guard = 58`, `stream_put = 57`).
- **100% bit-exact parity (`strict_complete = true` on `4/4` measured rows)** against all three WP-0015 archives and contemporaneously across `A1, B1, B2, A2`, including raw 363-token IDs, `raw_output`, `page-001.json`, `raw-001.json`, `prediction.json`, `finish_reason = "stop"`, `eos_id = 1` excluded, `num_pages_out = expected_pages = 1`, `prompt_len = 279`, `visual_tokens = 273`, `forward_count = 364`, `kernel_path = "triton_import_failed_dense_fallback"` (`triton_starts = 12`, `triton_none_returns = 12`, `dense_starts = 12`), all `native_call_kwargs`, `DASH_STAGE0 = null` (checkpoint `"head_cls"`), and exact guard/streamer call counts (`ngram_guard = 364`, `page_guard = 364`, `stream_put = 363`).
- Peak reserved VRAM `7,480,541,184 B` (`6.967 GiB <= 8 GiB = 8,589,934,592 B`) and allocated `7,293,326,848 B` (`6.792 GiB`) identically on all 4 measured rows; all warm outer calls `<= 54.149 s` (`<< 120.0 s`); `teardown-before-A2.json` `ok = true` (`tool3 = tool4 = null`, `profiler_enabled = false`, `dash_infer_on = false`, `router_stage0 = ["indexer"]` unchanged, `same_parameter_storage = true` across `2,818` params / `3,343,978,240` numel BF16 on `cuda:0`).

---

## 2. Independent Clock Replay from Raw Nanoseconds & Paired Gates

All clocks below were recomputed directly from raw integer nanosecond timestamps (`sync_begin_ns`, `sync_end_ns`, `page_begin_ns`, `page_end_ns`, `accepted_ns`, `document_committed_ns`, `engine_begin_ns`, `engine_end_ns`, `clock_marks_ns`) in `observations.json` and `00-warmup..04-A2/window-001.json`. Maximum absolute discrepancy against `observations.json` floats is **`0.000e+00 s`** on all 5 rows, and all 12 comparisons in supplemental `paired-gates.json` (`ca2959d2`) match to full float64 precision.

### Per-Row Recomputed Clocks, VRAM, and Parity

| Row | Arm | `outer_sync_s` | `inner_page_sync_s` | `outer − inner` (s) | `post_first_s` (`gen_end`) | `post_first_s` (`last_tok`) | `time − prefill` (s) | Reserved VRAM (B) | Parity / Guards |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `00-warmup` | excluded (`A.pdf`) | `28.463407` | `28.463342` | `0.000065` | `7.147261` | `7.033673` | `7.148350` | `7,480,541,184` | `57` IDs, `58/58/57` |
| `01-A1` | A | `42.657236` | `42.657220` | `0.000016` | `42.044226` | `41.933079` | `42.044643` | `7,480,541,184` | Exact (`363`, `364/364/363`) |
| `02-B1` | B | `47.828188` | `47.154703` | `0.673485` | `46.558264` | `46.416196` | `46.558857` | `7,480,541,184` | Exact (`363`, `364/364/363`) |
| `03-B2` | B | `54.148566` | `53.396703` | `0.751864` | `52.692074` | `52.551306` | `52.693284` | `7,480,541,184` | Exact (`363`, `364/364/363`) |
| `04-A2` | A | `50.234179` | `50.234159` | `0.000020` | `49.491837` | `49.350253` | `49.491207` | `7,480,541,184` | Exact (`363`, `364/364/363`) |

*Reference digests matched bit-for-bit across `A1, B1, B2, A2` and all 3 WP-0015 archives:* `source_sha256 = a2fd2c3d5d3c4800fd8e47d2326ebcc4a98c95e395b6b2212358131a2e159d64`, `rgb_sha256 = 01ea630bb7ae73deb5d6a305327d741692cf5508b3dd657f9bb56494fb2ce98c`, `window_token_ids` canonical SHA-256 `7be2ebd2e309b91dc7b9c286c3c8bafc0a9dbb1946bd67d5fc9544e60108ef15`, `raw_output` UTF-8 SHA-256 `ea52e164991d88e6b6ec8baa335238acd6543a939e548bc5de48641e7a540680`, `page-001.json` canonical SHA-256 `296f36eb31f60b1f22cb9f9bfe7521c6cb27ccbfeed54d61569cb2c717db3c3c` (raw file `cd78c12a...`), `prediction.json` SHA-256 `ff6385be3eff137b022eda9a835cbf515f87130d56e993c201ebed740d16f3c7`.

### Relative AB, BA, A/A, and B/B Spreads Across Clocks

| Clock | Order 1 `AB` `(B1−A1)/A1` | Order 2 `BA` `(B2−A2)/A2` | `A/A` `|A2−A1|/min(A1,A2)` | `B/B` `|B2−B1|/min(B1,B2)` | Gate Status |
| --- | ---: | ---: | ---: | ---: | --- |
| **`outer_sync_s` (gated)** | **`+12.1221%`** (`+5.1710 s`) | **`+7.7923%`** (`+3.9144 s`) | **`17.7624%`** (`+7.5769 s`) | `13.2148%` (`+6.3204 s`) | **FAIL (3/3 `> 5%`)** |
| `inner_page_sync_s` | `+10.5433%` (`+4.4975 s`) | `+6.2956%` (`+3.1625 s`) | `17.7624%` (`+7.5769 s`) | `13.2373%` (`+6.2420 s`) | Mirrors failure |
| `page_elapsed_s` | `+10.5439%` | `+6.2953%` | `17.7635%` | `13.2374%` | Mirrors failure |
| `engine_s` | `+10.5757%` | `+6.2915%` | `17.8135%` | `13.2489%` | Mirrors failure |
| `native_infer_s` | `+10.5858%` | `+6.2888%` | `17.8264%` | `13.2480%` | Mirrors failure |
| `post_first_s` (`first_token→gen_end`) | `+10.7364%` (`+4.5140 s`) | `+6.4662%` (`+3.2002 s`) | `17.7138%` (`+7.4476 s`) | `13.1745%` (`+6.1338 s`) | Reported (all `> 5%`) |
| `post_first_s` (`first_token→last_tok`) | `+10.6911%` | `+6.4864%` | `17.6881%` | `13.2176%` | Cross-check |
| `time_s − prefill_time_s` | `+10.7367%` | `+6.4700%` | `17.7111%` | `13.1756%` | Cross-check |

**Key timing observation:** B-arm deterministic observer overhead is explicitly bounded (`02-B1`: `arm = 2.6 ms`, `profiler_start = 37.8 ms`, `profiler_stop = 717.4 ms`, `disarm/export = 670.9 ms`, plus `~200 ms` 2-step window inflation ≈ `~1.63 s` = `~3.8%` of `A1`; `03-B2`: `arm = 0.5 ms`, `profiler_start = 1.5 ms`, `profiler_stop = 654.8 ms`, `disarm/export = 751.3 ms`, plus `~210 ms` ≈ `~1.62 s` = `~3.2%` of `A2`). Yet `A2` (`50.234 s`) ran **slower than `B1` (`47.828 s`)**, and `inner_page_sync_s` / `post_first_s` still exceed `5%` on `AB`, `BA`, and `A/A` (`+17.76%` drift across the 4-minute run). Thus the `5%` gate failure reflects large non-stationary host/device slowdown compounded with `~3–4%` B-arm profiler stop/export cost.

---

## 3. Concrete Accounting for `all_published_file_hashes_match_originals = false`

In `replay_results.json`, `all_published_file_hashes_match_originals` evaluated to `false` across the 24 checked files in `docs/research/WP-0055/evidence/`. Concrete byte-level inspection against Git blobs at `48f36fa763681f029bc1c3c2f08bb1ede9b558de`, Git blobs at `ca2959d27b87cf6f500681f693fc65a159c5def0`, working-tree bytes, and `observations.json["original_file_hashes"]` resolves every single file:

1. **20 / 24 files are bit-for-bit identical across all four sources** (`working_tree == Git blob 48f36fa7 == Git blob ca2959d2 == original_file_hashes`, LF-only, zero CRLF): `window-001.json`, `raw-001.json`, `page-001.json`, and `prediction.json` for all 5 rows (`00-warmup`, `01-A1`, `02-B1`, `03-B2`, `04-A2`).
2. **4 / 24 files differ in raw bytes ONLY due to JSON pretty-printing (`indent=2`) prior to commit `48f36fa7` — NOT Git working-tree line-ending transport:**
   - For all 4 files (`02-B1/observer.json`, `02-B1/tags.json`, `03-B2/observer.json`, `03-B2/tags.json`), `working_tree == Git blob 48f36fa7 == Git blob ca2959d2` and `crlf = False` (LF-only).
   - `formats.publish()` originally wrote compact single-line JSON (`separators=(",", ":")` + `\n`), whereas the committed public copies were serialized with 2-space indentation.
   - Re-serializing the parsed JSON objects of all 4 committed files with `json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"` reproduces all 4 SHA-256 digests in `original_file_hashes` **bit-for-bit**:

| Published File | Git Blob (`48f36fa7` = `ca2959d2` = WT) SHA-256 (bytes) | Compact Rehash SHA-256 | `original_file_hashes` Match |
| --- | --- | --- | --- |
| `02-B1/observer.json` | `9ca1975b0b9e…2f9a98859` (`1,736` B, LF) | `1d644a5de955444a3d45b03858be92cbe821467b59414902092c9963484699ad` | **Exact logical match** |
| `02-B1/tags.json` | `ffe26cb69a9c…10533f91c` (`104,970` B, LF) | `658f91a8d93dcdc067184683849af91d1fd4bcd7e3cf58d7c66ed96236513ede` | **Exact logical match** |
| `03-B2/observer.json` | `34631f5cff47…c08359c06` (`1,735` B, LF) | `31d8aed5f4673fbd51e311260cb1fed1fe2ba3922962718c28559f7c9df01531` | **Exact logical match** |
| `03-B2/tags.json` | `f61247e8398b…daafadae68` (`104,970` B, LF) | `89d3ca87d7ed4f54fb25aa0b8a5a3c829c99187af50713edec9b0e7468bd3656` | **Exact logical match** |

3. **Trace projections:** Both `02-B1/trace.json.gz` (`573,973` B, SHA-256 `1e7d806db9ee…7c8ba0c`) and `03-B2/trace.json.gz` (`580,025` B, SHA-256 `835b172f6d39…3ddc7652`) match `observations.json` bit-for-bit, and their embedded `source_sha256` fields match the original raw `window-trace.json` hashes (`ac807540a7fb…`, `ce2cd3a4665b…`).
4. **Unresolved byte differences:** **None** semantically or logically; only the formatting difference (`indent=2` vs compact) on the 4 observer JSON files accounts for `all_published_file_hashes_match_originals = false`.

---

## 4. Independent Replay of Both Compressed Trace Projections (`d = 201` & `d = 202`)

Both `02-B1/trace.json.gz` and `03-B2/trace.json.gz` (`37,687` complete-event rows each: `22,454` `cpu_op`, `7,739` `cuda_runtime`, `6,686` `kernel`, `288` `gpu_memcpy`, `0` `gpu_memset`, `0` `cuda_driver`, `520` `user_annotation`) were replayed independently from scratch using `check_wp0055.interval_union_ns`.

### Overall and Per-Step Device Unions, Overlap, Gaps, and Host Activity

| Window | Span (ms) | Clipped Dev Events (`kern` / `memcpy`) | Device Union (ms) | Kernel Union (ms) | Memcpy Union (ms) | Dev Overlap (ms) | Gap w/o Traced Dev (ms) | Traced Dev Frac | Host `cpu_op` Union (ms) | Host `cuda_runtime` Union (ms) | Median Launch→Dev (µs) |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`02-B1` all (`201+202`)** | `456.119` | `6,972` (`6,686` / `286`) | `16.853` | `16.628` | `0.225` | `0.0000` | `439.266` | `3.70%` | `333.361` (`73.1%`) | `135.503` (`29.7%`) | `18.01` |
| `02-B1` `d=201` ($S=480$) | `233.684` | `3,463` (`3,331` / `132`) | `8.461` | `8.358` | `0.103` | `0.0000` | `225.223` | `3.62%` | `168.519` (`72.1%`) | `68.514` (`29.3%`) | `18.20` |
| `02-B1` `d=202` ($S=481$) | `222.436` | `3,509` (`3,355` / `154`) | `8.393` | `8.271` | `0.122` | `0.0000` | `214.043` | `3.77%` | `164.842` (`74.1%`) | `66.989` (`30.1%`) | `17.73` |
| **`03-B2` all (`201+202`)** | `496.872` | `6,972` (`6,686` / `286`) | `26.934` | `26.711` | `0.223` | `0.0000` | `469.938` | `5.42%` | `363.208` (`73.1%`) | `149.493` (`30.1%`) | `19.02` |
| `03-B2` `d=201` ($S=480$) | `268.992` | `3,463` (`3,331` / `132`) | `8.715` | `8.613` | `0.102` | `0.0000` | `260.277` | `3.24%` | `199.781` (`74.3%`) | `82.345` (`30.6%`) | `19.45` |
| `03-B2` `d=202` ($S=481$) | `227.880` | `3,509` (`3,355` / `154`) | `18.219` | `18.099` | `0.120` | `0.0000` | `209.661` | `8.00%` | `163.427` (`71.7%`) | `67.148` (`29.5%`) | `18.62` |

*Correlation, stream, and boundary facts:*
- **Single serialized stream (`stream 7`):** `0.0000 ms` overlap (`sum == union` on every step); `kernel_union + memcpy_union == device_union` cleanly.
- **100% unique correlation (`6,972 / 6,972` clipped device events; `0` unmatched/ambiguous; `0` scope tie-break diffs between `ts` and `(ts, -dur)`; `0` multi-op shared `External id`).**
- **Exact accounting of the 2 unclipped device events (`6,686 + 288 = 6,974` vs `6,972` clipped):** Both are `Memcpy HtoD (Pageable -> Device)` (`aten::copy_`, shape `[[1, 1], [1, 1], []]`, `0.38–0.67 µs`), launched `~121 µs` and `~280 µs` after `t1` (`stream_put` end of `d=202`) — matching `torch.tensor([[nxt]], device=device)` and `torch.tensor([[pos]], device=device)` right before `d=203` (`modeling_unlimitedocr.py:1191-1192`). Between `d=201` `stream_put` and `d=202` `model_forward`, the exact corresponding 2 HtoD `[1, 1]` copies (`0.51 µs` total) fall inside the `0.395 ms` inter-step gap (`outside tags` in `d=201`, explaining `6` vs `4` `outside tags` events in `d=201` vs `d=202`).

### Verification of Supplemental `source-attribution.json` & `paired-gates.json` (Scope vs Shape, and `0` vs `12+12` Pads)

Independent shape-level replay confirms every single scope-vs-shape correction in `source-attribution.json` (`6cad3f1a`) and `paired-gates.json` (`ca2959d2`), and exposes two remaining reporting limitations:

1. **Direct `dash_decode` `aten::cat` (`36` events/step in original `intervals.json`) splits 1:2 by shape:**
   - **True `"index-key history concat"` (`12` events/step, `24` total):** `aten::cat` axis `1` on `[1, 479, 128] + [1, 1, 128]` (`d=201`) and `[1, 480, 128] + [1, 1, 128]` (`d=202`) -> **`0.0214 / 0.0210 ms`** (`B1`), **`0.0216 / 0.0270 ms`** (`B2`).
   - **`"rotary half-vector concat"` (`24` events/step, `48` total):** `aten::cat` axis `-1` on `[1, 10, 1, 64] + [1, 10, 1, 64]` from `_llama_apply_rotary_pos_emb`'s `rotate_half` (`q` and `k`, untagged inside `dash_decode`) -> **`0.0408 / 0.0409 ms`** (`B1`), **`0.0407 / 0.0406 ms`** (`B2`). Original `intervals.json` overcounted index concat `3×`.
2. **`decode_attend` conversion/copy (`60` events/step in original `intervals.json`) splits 24:36 by shape:**
   - **True `"full main K/V history widening"` (`24` events/step, `48` total):** `aten::copy_` `BF16 -> FP32` on `[1, 10, 480, 128]` (`d=201`) / `[1, 10, 481, 128]` (`d=202`) -> **`0.0818 / 0.0816 ms`** (`B1`), **`0.0818 / 0.0815 ms`** (`B2`).
   - **`"other attention conversion/copy"` (`36` events/step, `72` total):** `[1, 1, 16]` × `12`, `[1, 1, S]` × `12`, and `q.float()` `[1, 10, 1, 128]` × `12` -> **`0.0390 / 0.0391 ms`** (`B1`), **`0.0391 / 0.0389 ms`** (`B2`).
3. **`block_scores` padding (`0` vs `12+12` `aten::pad`):**
   - `d=201` ($S=480$, 15 blocks): `0` `aten::pad` ops (`432` device events in `block_scores`, `0.592 / 0.579 ms`).
   - `d=202` ($S=481$, 16 blocks): `12` `aten::pad` on `[1, 481, 128]` (`idx_k`) + `12` `aten::pad` on `[1, 481]` (`real`) = `24` `aten::pad` ops, launching exactly **`48` device events** (`432 -> 480` in `block_scores`, `0.618 / 0.629 ms`) totaling **`0.0366 ms`** device time (`+0.026 ms` / `+0.050 ms` net `block_scores` delta across `B1` / `B2`).
4. **Remaining discrepancies & omissions in `intervals.json` / `source-attribution.json`:**
   - **Per-step `events_by_category` bug:** Both `intervals.json` and `source-attribution.json` print the **whole 2-step** counts (`kernel: 6686, gpu_memcpy: 288, ...`) inside `by_decode["201"]` and `by_decode["202"]` rather than the actual per-step counts (`3,331`/`132` and `3,355`/`154`).
   - **Float64 timestamp-subtraction ULP rounding (`<= 2.96e-5 ms` = `30 ns`):** `trace_account.py` computes `(ts + dur) - ts` directly on `ts ~ 5.67e12 µs` (float64 ULP `~0.977 ns`), creating up to `~30 ns` drift across `6,972` events relative to `replay_wp0055.py`'s nanosecond union (`event_diff = 0` on all 19 groups).
   - **Untagged `outside tags` identity (`10` events total):** `lm_head` GEMV `aten::mm` `[1, 1280] × [1280, 129280]` (`0.774 ms` normally; **`7.022 ms`** on `03-B2 d=202`), `.float()` `[1, 1, 129280]` (`1.8 µs`), `aten::argmax` `[129280]` (`26.8–50.8 µs`), `aten::_local_scalar_dense` DtoH (`0.9–1.2 µs`), plus the `2` inter-step HtoD `[1, 1]` copies.
   - **Host dispatch vs GPU work & `03-B2 d=202` late-step slowdown anomaly:**
     - Inside the profiled steps, `cudaLaunchKernel` alone accounts for `3,331–3,355` host calls/step (`64.4 ms/step`, `~19.3 µs/launch`), `cudaMemcpyAsync` for `132–154` calls (`3.4–4.5 ms/step`), and `cudaStreamSynchronize` (`11` in `moe_infer` + `3` in `outside tags`) for only **`0.092 ms/step`** because the GPU finishes tiny kernels while the host is still dispatching. Exclusive host wall times from `tags.json` (`d=201`/`d=202` in `02-B1`) are led by `router_qk` (`31.3 / 29.1 ms`), `mlp` (`28.0 / 31.9 ms`), `block_scores` (`26.6 / 25.2 ms`), `decode_attend` (`19.1 / 21.5 ms`), `entmax` (`18.8 / 18.2 ms`), `route_select` (`16.4 / 16.9 ms`), `dash_decode` (`16.2 / 17.2 ms`), `rotary2d` (`17.0 / 15.7 ms`), and `moe_infer` (`15.9 / 15.3 ms`), while `cache_update` is only `1.6 ms` host (`0.10 ms` device).
     - On **`03-B2 d=202`**, layers `0..9` ran normally (`0.51–0.65 ms/layer` device), then layers `10..11` jumped `~3.5–4.2×` (`2.683 ms` and `2.135 ms`), `mlp` jumped `2.47 -> 5.57 ms` (one GEMV at `0.889 ms`, several at `0.103–0.106 ms` vs `0.045 ms`), and `lm_head` jumped **`9.1×`** (`0.774 -> 7.022 ms`), lifting `d=202` device union from `8.71` to `18.22 ms` (`8.00%` busy). Cause (GPU idle P-state downclocking vs WDDM preemption by desktop contexts vs thermal/power shift) is not directly observed in Kineto traces.

---

## 5. Occupancy, Supervision, and Instrumentation / Critical-Path Limits

- **Supervision & Occupancy (`docs/coordination/WP-0055/returns/suite-01.json`, `qualification.json`, `admission.json`):**
  - Pre-suite CPU `preflight` (`d6e80a9b`, SHA-256 `65118a58...`) and ordinary-user two-window inert qualification (`returns/windowqual-01.json`, `all_ok = true`, `2` kernels/window) both passed before `suite-01` launched.
  - `suite-01` ran under an ordinary interactive user token (`integrity_rid = 8192`, `elevated = false`, `effective_admin = false`), `exclusive_research_job_with_desktop_contexts = true`, with **25 persistent desktop `C+G` contexts** (`dwm.exe`, browsers, IDE, etc.) and zero competing compute jobs; `130` telemetry samples over `281.437 s`, `start_free = 14,722 MiB`, `final_free = 14,754 MiB`, `peak_device_used = 9,153 MiB` (`02-B1`), `utilization_pct` range `[1, 31]%` (including `1–26%` desktop activity before weights reached GPU during `load`, median `10–13%` during warm calls, and a `30%` spike at `04-A2` start).
- **Visibility, Scope, and Critical-Path Limits:**
  1. **Unresolved timing gates block causal attribution:** With `A/A = 17.76%`, `AB = +12.12%`, `BA = +7.79%`, and `A2 > B1`, causal observer overhead (`B − A`) is confounded with non-stationary host/device drift and cannot be separated.
  2. **Profiled host inflation:** Inside the 2-step window, Kineto + `record_shapes=True` + `520` `record_function` ranges roughly doubles step wall time (`222–269 ms/step` vs `116–136 ms/step` unprofiled mean on `A1`/`A2`), so host `cpu_op`/`cuda_runtime`/tag durations inside the window are upper-biased and do not measure uninstrumented critical-path shares.
  3. **Sampled coverage & padding duty cycle:** Sampling `d = 201, 202` observes only `2 / 363` (`0.55%`) of decode steps at $S \in \{480, 481\}$ with a `1:1` aligned:padded split (vs `1:31` across a full page) and excludes prefill ($S=279$) and late-page growth ($S \le 642$).
  4. **No counterfactual speedup or generalization claim:** Single exposed dense page ($P=279$, $F=363$, $n=2$/arm) cannot estimate within-order variance, cannot extrapolate to 60-page Packet A ($P=827$, 20 windows), and cannot prove that removing any traced kernel group (e.g., `index-key concat` `0.021 ms`, `F.pad` `0.037 ms`, `K/V FP32 cast` `0.082 ms`, `cache_update` `0.100 ms`) meets the `>= 5%` uninstrumented wall-time gate.

---

## 6. Verification Executed & Handoff

| Check / Command | Environment & Revision | Actual Result | Retained Artifact |
| --- | --- | --- | --- |
| `check_wp0055.py --verify-archive` (frozen unchanged) | Q0 Python `3.12.10` `-I -B`, CPU stdlib only, `532b87c65b35ed577d8b9b210190f55fae628ede` | `exit 0`; 3/3 WP-0015 dense archives `strict_complete = true` | `docs/research/WP-0055/review/check_wp0055.py` |
| `replay_wp0055.py` (schema adapter + `check_wp0055.evaluate_wp0055_bundle` + raw ns clocks + both `.json.gz` replays + occupancy) | Q0 Python `3.12.10` `-I -B`, CPU stdlib only, `48f36fa7` / `ca2959d2` | `exit 0`; verdict **`unresolved`** (3 outer clock gates `> 5%` + adapter `missing=['label:index_pad']`); 4/4 parity `strict_complete = true`; 20/24 exact file hashes, 4/24 compact-JSON logical matches | `docs/research/WP-0055/review/replay_wp0055.py`, `docs/research/WP-0055/review/replay_results.json` |
| Supplemental cross-check (`paired-gates.json`, `source-attribution.json`, Git blobs `48f36fa7` vs `ca2959d2`, enclosing `aten::pad`, `03-B2 d=202` per-layer breakdown) | Q0 Python `3.12.10` `-I -B`, CPU stdlib only | `0.0` float diff on `paired-gates.json`; exact shape splits & `0` vs `12+12` `aten::pad` (`48` dev events = `0.0366 ms`) confirmed; `events_by_category` per-step bug and `03-B2 d=202` `L10–L11`/`lm_head` slowdown documented | Reported in §§2–4 above |
| Device / `torch` / OCR execution | Not run by reviewer | None (saved-output review only) | — |

- **Next owner:** `eld-coordinator`.
- **Action:** Publish this unchanged `/003` report together with the retained `docs/research/WP-0055/review/replay_wp0055.py` and `docs/research/WP-0055/review/replay_results.json`, and record the WP-0055 disposition as **`unresolved`** per `INDEX.md` and WP-0054 §7.
- **Publication receipt:** Pending coordinator commit and push.
