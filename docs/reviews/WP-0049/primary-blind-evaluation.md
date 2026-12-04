# WP-0049 Independent Post-Freeze Blind Primary Scoring & Evidence Report (Pre-`/002` Safe Aggregate Release)

- **Role & model:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort).
- **Status:** Safe numeric aggregate & evidence publication for author `/001` handoff. **Canonical `/002` remains reserved** until author `/001` is frozen and delivered.
- **Normative scorer authority:** Frozen pre-opening reviewer stack — `scorer.py` (`b420b69e...`), `scorer_v1_1.py` (`e5256619...`), `score_heldout_path.py` (`82459dcb...`), `score_heldout_path_r4.py` (`764c4376...`, commit `ed4a4998`), and `score_heldout_path_multiseg.py` (`7f137417...`, commit `5bfa493c`) — zero edits, zero post-hoc tuning, zero second opening.
- **Public SAFE aggregate JSON:** [primary-blind-score-safe.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/primary-blind-score-safe.json) (SHA-256 `9919b6842d7e704844e8a6b7347361aaa29c94fada92b8b6cb7f15e93b4b994d`; automated redaction check: `30` protected literals & `1,016` non-hash string leaves scanned, **`0` leaks**, `currency_symbol_found=false`).
- **Offline audit script:** [audit_primary_blind_scoring.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/audit_primary_blind_scoring.py).
- **Custody & disclosure note:** No raw transcripts, truth files, sealed images, geometries, or private family names were shared with the author or written to Git. During an internal post-scoring rule-name inspection of the 7 author-vs-reviewer discrepancy cells, a one-off debug print omitted the `"extracted"` key filter and momentarily displayed one extracted field literal in local terminal output; zero raw transcripts, truths, layouts, or other values were displayed, all frozen scores (`49664ca1...`, `25aca203...`, `12fcec16...`, `66fe80db...`) were computed strictly offline beforehand and remain completely untouched, and zero protected literals appear in any committed artifact or public report.

---

## 1. Exact Revisions, Verified File Digests, Commands & Hardware Record

| Artifact / Pin | Commit / Location | Verified SHA-256 |
|---|---|---|
| Public complete primary freeze | `11a0fb0f23169c2940130e5e16fac2d44de4a0fa` (`predict-complete-freeze.json`) | `b378adc5aea3f1de7cb1bb8eaf1d5d8720858024c95d431fa316af1e3e86cef5` |
| Frozen primary assembled stream | `review/inputs/blind-primary-complete/assembled.jsonl` (`1,227,602 B`, `41` lines) | `f95ef0a67334a4878850fe34809abd2984564a4cb885da224da68db2bc7de915` |
| Coordinator transport & projected stream | `a8ef25aa` (`primary_score_input.py` `bc0b31f4...`) -> `score-input.jsonl` (`1,218,259 B`) | `f2a9b78ecebc97963521f2645f1aeaa160ec84eff10d8349963e58cc29ada2b0` |
| Original Segment 0 prefix (`predict-01`) | `001e1aa3` (`predict-01/raw.jsonl`, `41,093 B`, `7` rows) | `f22859693c279ab80a5746a9200b5f590b6f7b7235f0ea5878d1b916bf5d7f69` |
| Resumed Segment 1 suffix (`predict-resume-01`) | `cfc96f27` (`predict-resume-01/raw.jsonl`, `1,184,255 B`, `31` rows) | `469003d6e1d34ec3e6ccf13907f643ae0d2cb0e358680cd7508ba852ef4b32d8` |
| Separate 1st-page `recheck` (`recheck-01-r5`) | `9bd5b68b` (`recheck-freeze.json` `c588dbc6...`, `raw.jsonl` `115,723 B`, `7` rows) | `05e5a988402c997b677bc3433b301159a2711eaaccfedb8ba3d14533563f6738` |
| Private multiseg score archive (primary only) | `review/private-scores/primary-multiseg-score.json` (private, out of Git) | `49664ca1af7972817961f684e013bc92d4fd77a68d6a0d53eda5d0f20ce2dfde` |
| Private direct r4 score archive (`score-input.jsonl`) | `review/private-scores/primary-r4-direct-score.json` (private, out of Git) | `25aca2034b23a9bf4ffcc2789af370d604010f952242098c42924c26d7c5f6f4` |
| Private author `r4-author/cli.py` score archive | `review/private-scores/primary-author-cli-score.json` (private, out of Git) | `12fcec16e8ef77b97c486f77d60eef3054f9bd380bfb3c7beb7736ef3cb51552` |
| Private multiseg + isolated `recheck` archive | `review/private-scores/primary-plus-recheck-multiseg-score.json` (private, out of Git) | `66fe80dbac890f50725896d1adb066db57a53c1984da1f3084348a7c2010f465` |
| Public SAFE redacted aggregate JSON | [primary-blind-score-safe.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/primary-blind-score-safe.json) | `9919b6842d7e704844e8a6b7347361aaa29c94fada92b8b6cb7f15e93b4b994d` |

**Actual offline scoring commands executed (`CUDA_VISIBLE_DEVICES=-1`, CPython `3.12.10` `4d6f5f81...`, `-B -s`):**
1. Frozen NB-1 multi-segment entrypoint (`5bfa493c`): `score_heldout_path_multiseg.py --commitments sealed-commitments.json --input-dir sealed\input --truth sealed\truth.json --assembly assembled.jsonl --schedule primary-schedule.json --freeze predict-complete-freeze.json --transport-script primary_score_input.py --expected-fitted-sha256 e66457db... --seg0-worker-identity ... --seg0-pre-continuation-checks ... --seg0-outer-receipt ... --seg0-interrupted-origin ... --resume-worker-json ... --resume-supervisor-json ... --resume-call-starts ... --stock-qual-json ... --fingerprints-json ... --dev-depth-receipt ... --dev-fitted-depth-receipt ... --out primary-multiseg-score.json` -> `COMMITMENTS_VERIFIED (6 pages)`, `SCORED_MULTISEG`, `all_segments_provenance_verified=true`, `transport_reconciled=true`.
2. Direct frozen r4 entrypoint (`ed4a4998`) on `score-input.jsonl`: `score_heldout_path_r4.py --commitments sealed-commitments.json --input-dir sealed\input --truth sealed\truth.json --predictions score-input.jsonl --phase heldout --label H --frozen-ckpt theta0-stock --fitted-ckpt fitted --expected-fitted-sha256 e66457db... --allow-unverified-base-provenance ... --out primary-r4-direct-score.json` -> **100% numerically identical** `score` block (`multiseg_wrapper_matches_r4_direct_exactly=true`).
3. Author frozen `r4-author` (`001e1aa3`) `cli.score_rows` / `scorer.py` v2 executed locally in an isolated subprocess under reviewer custody on identical `assembled.jsonl` + `predict-01/plan.json` + in-memory `sealed/truth.json` (`--out primary-author-cli-score.json`).
4. Frozen NB-1 entrypoint re-run separately with `--recheck-predictions blind-recheck\raw.jsonl --recheck-freeze recheck-freeze.json --recheck-worker-json worker.json --recheck-supervisor-json supervisor.json --out primary-plus-recheck-multiseg-score.json` -> primary `score` block verified bitwise unchanged.

**Hardware & packet integrity record (`cdd6fa37`, `67e7094a`):** NVIDIA GeForce RTX 5070 Ti (`GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d`, driver `621.01`, ordinary unelevated interactive token `integrity_rid=8192`), `118` measured native passes / **`119` maximum started passes `<= 120`** (including `+1` unconfirmed in-flight allowance on `predict-01`), `5,664.937 s` cumulative outer supervised wall time `<= 14,400 s`, and `18/18` Q0 model objects + `3/3` runtime sources verified unchanged post-execution (`cfe4c32b... == cfe4c32b...`).

---

## 2. Transport Verification & Per-Segment Provenance Separation

- **Assembly & disjoint union:** `assembled.jsonl` (`41` lines, `f95ef0a6...`) embeds `predict-01/raw.jsonl` (`7` rows: `1` warmup + cells `0..5`) and `predict-resume-01/raw.jsonl` (`31` rows: `1` warmup + cells `6..35`) verbatim byte-for-byte, plus `2` `wp49-segment/1` headers and `1` `wp49-event/1` charge event (`call_index=8`). Zero overlap, zero missing cells, exact 36-cell ordered schedule coverage.
- **Transport reconciliation (`a8ef25aa`):** `score-input.jsonl` (`f2a9b78e...`) matches `primary_score_input.prepare(assembled, schedule)` **byte-for-byte**, and matches `score_heldout_path_multiseg`'s projection **field-by-field across all 36 records** (`all_36_records_field_by_field_equal=true`, `all_native_fields_except_phase_preserved=true`; the exact `+6`-byte raw-stream delta between `1,218,265 B` and `1,218,259 B` is strictly the `6` Windows `\r` bytes on unchanged Segment 0 lines, which `primary_score_input.py` normalizes to LF).
- **Separate Segment 0 vs Segment 1 provenance (zero backfilling):**
  - **Segment 0 (`predict-01`, `001e1aa3`, `predict-01-r4`):** `7` flushed rows -> proven Claim C upper bound `<= 8` passes (original `37`-pass fallback preserved alongside); outer elapsed `409.078 s` (measured warmup + 6 `H` cells sum `359.2083 s`); **`inner worker.json = null`, `inner supervisor.json = null`, `cold_load_s = null`, `inner postflight = null`** (never inferred or backfilled from Segment 1). Verified via `interrupt-worker-identity.json` (`4c2b2061...`, limited-user `launcher-parent`, CPython `3.12.10` `4d6f5f81...`, offline/deterministic env), `interrupt-receipt.json` (`cc55af6e...`), `interrupted-origin.json` (`f3f7ebe0...`), and post-stop external `18/18` Q0 object + `3/3` runtime hashes (`pre-continuation-checks.json` `b1544b81...`, `cfe4c32b...`).
  - **Segment 1 (`predict-resume-01`, `cfc96f27`, `predict-resume-01-r5`):** `31` passes (`31` contiguous durable `call-starts.jsonl` entries `c536e6b3...`), finished `worker.json` (`955c837d...`: `18/18` preflight/postflight, `8/8` pinned dynamic modules, `lm_head` `[129280, 1280]` `bfloat16`, `grad_enabled_params=0`, `eos_observed=1`, **`cold_load_s = 13.2315 s`**, `allocated_after_load = 6.3201 GiB`, `active_s = 2426.359 s`), `supervisor.json` (`35dde018...`: `exit_code=0`, `stop_reason=null`, `elapsed_s = 2428.735 s`), outer return `94ac9aa7` (`elapsed_s = 2432.265 s`).
  - **Two-tier sidecar provenance:** `theta0-stock` strictly `checkpoint_sha256 = null` + 18-object base checks + `G1–G4` (`qualify-stock.json` `b3f43850...`, `lm_head_sha256 = 462ba7ee...`); `fitted` strictly `checkpoint_sha256 = e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d` across both segments.

---

## 3. Six Preregistered Trial Arms (Normative `scorer_v1_1`, `m=6` Families, `N=12` Fields/Arm)

All 6 preregistered arms completed (`36/36` actual rows, `0` unavailable). Equal-per-field assignment (`6` `Reference`, `6` `Amount` per arm; `2` fields per family).

| Arm | Actual / Unavail | `C` | `X` | `A` | `Fl` | Ref (`C/X/A/Fl`) | Amt (`C/X/A/Fl`) | Exact (Pooled = Equal-Fam) | Crit Wrong (`X/12`) | Finish (`stop/len`) | Opaque Page Outcomes (`F1..F6`, Ref/Amt) |
|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|---|
| `theta0-stock::stock` | `6 / 0` | **12** | 0 | 0 | 0 | `6/0/0/0` | `6/0/0/0` | **1.0000** | 0.0000 | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:CC F6:CC` |
| `theta0-stock::duplicate` | `6 / 0` | **12** | 0 | 0 | 0 | `6/0/0/0` | `6/0/0/0` | **1.0000** | 0.0000 | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:CC F6:CC` |
| `theta0-stock::repeat` | `6 / 0` | **12** | 0 | 0 | 0 | `6/0/0/0` | `6/0/0/0` | **1.0000** | 0.0000 | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:CC F6:CC` |
| `fitted::stock` | `6 / 0` | **8** | 0 | 2 | 2 | `4/0/1/1` | `4/0/1/1` | **0.6667** | 0.0000 | `5 / 1` | `F1:CC F2:CC F3:CC F4:FlFl F5:AA F6:CC` |
| `fitted::duplicate` | `6 / 0` | **8** | 0 | 2 | 2 | `4/0/1/1` | `4/0/1/1` | **0.6667** | 0.0000 | `5 / 1` | `F1:CC F2:CC F3:CC F4:FlFl F5:AA F6:CC` |
| `fitted::repeat` | `6 / 0` | **10** | 0 | 2 | 0 | `5/0/1/0` | `5/0/1/0` | **0.8333** | 0.0000 | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:AA F6:CC` |

*(Opaque family ordinal mapping: `F1=hp_33b72c98812c`, `F2=hp_4a960e5b7a45`, `F3=hp_6f1914d59449` [Segment 0 stock / Segment 1 depth]; `F4=hp_752e3ad81e68`, `F5=hp_d411b32e79d9`, `F6=hp_f3d196a16e28` [all arms Segment 1].)*

---

## 4. Complete Paired Comparisons, 4x4 Matrices, LOFO Variability & Interaction `I_S`

Critical wrong is defined normatively as `X`: a uniquely structurally bound literal value that differs from ground truth. Across **every** arm and **every** pair under normative `scorer_v1_1`, `newly_wrong (non-X -> X) = 0`, `wrong_to_wrong (X -> X) = 0`, and `wrong_to_wrong_changed_literal = 0`.

| Contrast (`arm_a -> arm_b`) | Process Split (`same/cross`) | 4x4 Non-Zero Cells (`row->col: n`) | `2x2` (`CC / rec / reg / nonC`) | `Delta` Exact (`m=6, N=12`) | McNemar `p` | Family Diffs (`F1..F6`) | LOFO `[min, max]` (Jack SE) | Sign-Flip `p` (`min=0.03125`) |
|---|---|---|---|---:|---:|---|---|---:|
| **`Delta_train_stock`** (`theta0::stock -> fitted::stock`) | `6 / 0` (`3` Seg0, `3` Seg1) | `C->C:8, C->A:2, C->Fl:2` | `8 / 0 / 4 / 0` | **-0.3333** (`-4/12`) | `0.1250` | `0, 0, 0, -1, -1, 0` | `[-0.400, -0.200]` (`0.2108`) | `0.5000` |
| **`Delta_parity_frozen`** (`theta0::stock -> theta0::dup`) | `3 / 3` (`3` xproc `F1-F3`) | `C->C:12` | `12 / 0 / 0 / 0` | **0.0000** (`0/12`) | `1.0000` | `0, 0, 0, 0, 0, 0` | `[0.000, 0.000]` (`0.0000`) | `1.0000` |
| **`Delta_parity_fitted`** (`fitted::stock -> fitted::dup`) | `3 / 3` (`3` xproc `F1-F3`) | `C->C:8, A->A:2, Fl->Fl:2` | `8 / 0 / 0 / 4` | **0.0000** (`0/12`) | `1.0000` | `0, 0, 0, 0, 0, 0` | `[0.000, 0.000]` (`0.0000`) | `1.0000` |
| **`Delta_rep_frozen`** (`theta0::dup -> theta0::rep`) | `6 / 0` (`6` Seg1) | `C->C:12` | `12 / 0 / 0 / 0` | **0.0000** (`0/12`) | `1.0000` | `0, 0, 0, 0, 0, 0` | `[0.000, 0.000]` (`0.0000`) | `1.0000` |
| **`Delta_rep_fitted`** (`fitted::dup -> fitted::rep`) | `6 / 0` (`6` Seg1) | `C->C:8, A->A:2, Fl->C:2` | `8 / 2 / 0 / 2` | **+0.1667** (`+2/12`) | `0.5000` | `0, 0, 0, +1, 0, 0` | `[0.000, +0.200]` (`0.1667`) | `1.0000` |
| **`Delta_stock_to_rep_frozen`** (`theta0::stock -> theta0::rep`) | `3 / 3` (`3` xproc `F1-F3`) | `C->C:12` | `12 / 0 / 0 / 0` | **0.0000** (`0/12`) | `1.0000` | `0, 0, 0, 0, 0, 0` | `[0.000, 0.000]` (`0.0000`) | `1.0000` |
| **`Delta_stock_to_rep_fitted`** (`fitted::stock -> fitted::rep`) | `3 / 3` (`3` xproc `F1-F3`) | `C->C:8, A->A:2, Fl->C:2` | `8 / 2 / 0 / 2` | **+0.1667** (`+2/12`) | `0.5000` | `0, 0, 0, +1, 0, 0` | `[0.000, +0.200]` (`0.1667`) | `1.0000` |
| **`I_S` (ckpt x depth interaction)** `(fit_rep-fit_dup) - (t0_rep-t0_dup)` | `6 / 0` (`6` Seg1) | — | — | **+0.1667** | — | `0, 0, 0, +1, 0, 0` | `[0.000, +0.200]` (`0.1667`) | `1.0000` |

**Fixed-sample statistical discipline (`m=6` independent families, `N=12` fields):** None of the observed contrasts reach conventional statistical significance under exact fixed-sample tests (`Delta_train_stock`: McNemar `p=0.125`, sign-flip `p=0.500`; `Delta_rep_fitted` & `I_S`: McNemar `p=0.500`, sign-flip `p=1.000`, driven by a single family `F4` where leaving `F4` out gives LOFO mean `0.000`). The minimum attainable two-sided sign-flip p-value at `m=6` (`2^6=64` sign assignments) is `0.03125`.

---

## 5. Conditional Admissibility & Process-Boundary Stratification

- **Stock-vs-duplicate parity & admissibility:** **BOTH `theta0-stock` and `fitted` passed `F1_STOCK_DUPLICATE_PARITY` across all `6/6` pages (`0` mismatches)** — including all **6 cross-process pairs (`F1, F2, F3 x {theta0-stock, fitted}`)** where `stock` ran in Segment 0 and `duplicate` ran in Segment 1! Combined with verified `D0–D7` dev receipts (`qualify-depth-01-r4` `4b60ea15...`, `qualify-fitted-depth-01-r4` `014393cc...`, both `8/8 True`), `G1–G4` (`qualify-stock.json` `b3f43850...`), and strictly positive selections on all 24 depth cells (`min n_selected = 12`, `0` zero-selected pages, `0` rollbacks):
  - **`theta0-stock` repeat contrast:** **ADMISSIBLE / INTERPRETABLE** (ceiling effect at `12/12 C`, `0` regressions).
  - **`fitted` repeat contrast & `I_S`:** **ADMISSIBLE / INTERPRETABLE** (`+2/12` recovery on `F4`, `0` regressions, `0` newly wrong postings).
  - **`Delta_train_stock`:** **INDEPENDENTLY ADMISSIBLE** (`6/6` same-process: `3` pairs in Segment 0, `3` in Segment 1).
- **Stratified contrasts by process boundary:**
  - **Stratum A — Cross-process `stock`-vs-`depth` (`F1–F3`, `m=3, N=6`):** `100%` exact (`6/6 C`) on all 6 arms; `Delta_train_stock = 0.0`, `Delta_parity_* = 0.0`, `Delta_rep_* = 0.0`; `F1_STOCK_DUPLICATE_PARITY = True` at both checkpoints despite crossing Segment 0 -> Segment 1.
  - **Stratum B — Same-process all arms (`F4–F6`, `m=3, N=6`):** All observed regressions and recoveries occurred inside Segment 1 (`Delta_train_stock = -4/6 = -0.6667`, `F4: FlFl`, `F5: AA`, `F6: CC`; `Delta_parity_* = 0.0`; `Delta_rep_fitted = +2/6 = +0.3333` recovering `F4: FlFl -> CC`).

---

## 6. Resources, Timings, Memory Hierarchy & Free-Running Workload Divergence

**Excluded warmups & cold load (strictly separated from measured cells):**
- Segment 0 (`predict-01`): `cold_load_s = null` (unknown); excluded warmup `T2-p0` (`warm=false`, `ok`, `stop`): `37.2007 s`, `170` tokens, `171` calls, `6.8003 GiB` alloc / `6.9668 GiB` resv. Outer elapsed `409.078 s` (warmup + 6 `H` cells sum `359.2083 s`).
- Segment 1 (`predict-resume-01`): **`cold_load_s = 13.2315 s`** (`allocated_after_load = 6.3201 GiB`); excluded warmup `T2-p0`: `40.2345 s`, `170` tokens, `171` calls, `6.8003 GiB` alloc / `6.9668 GiB` resv. Inner worker `active_s = 2426.359 s`, inner `supervisor.json` `elapsed_s = 2428.735 s`, outer `elapsed_s = 2432.265 s` (warmup + 30 `H` cells sum `2400.6844 s`).

**Per-arm measured synchronized timings, tokens, physical calls & PyTorch memory (`6` pages/arm):**

| Arm | `wall_s` sum / mean / med / `[min, max]` | Tokens sum / mean / `[min, max]` | `final_block_calls` | `n_selected` | `bookkeeping_s` | PyTorch Peak Alloc / Resv |
|---|---|---|---:|---:|---:|---|
| `theta0-stock::stock` | `373.01` / `62.17` / `59.28` / `[50.14, 77.02]` | `3,351` / `558.5` / `[461, 681]` | `3,357` | `0` | — | `6.8003 / 6.9668 GiB` |
| `theta0-stock::duplicate` | `398.49` / `66.41` / `62.91` / `[54.52, 79.78]` | `3,351` / `558.5` / `[461, 681]` | `3,544` | `187` | `1.6820 s` | `6.8047 / 6.9727 GiB` |
| `theta0-stock::repeat` | `393.20` / `65.53` / `62.80` / `[53.50, 78.45]` | `3,351` / `558.5` / `[461, 681]` | `3,544` | `187` | `1.6622 s` | `6.8047 / 6.9727 GiB` |
| `fitted::stock` | `526.36` / `87.73` / `76.84` / `[46.56, 180.03]` | `4,647` / `774.5` / `[431, 1536]` | `4,653` | `0` | — | `6.8003 / 6.9668 GiB` |
| `fitted::duplicate` | `537.74` / `89.62` / `78.01` / `[50.65, 182.10]` | `4,647` / `774.5` / `[431, 1536]` | `4,896` | `243` | `2.2151 s` | `6.8051 / 6.9727 GiB` |
| `fitted::repeat` | `453.66` / `75.61` / `78.83` / `[51.13, 97.04]` | `3,871` / `645.2` / `[431, 805]` | `4,082` | `205` | `1.8937 s` | `6.8056 / 6.9727 GiB` |

**True memory hierarchy:** PyTorch max `peak_allocated = 6.8056 GiB`, max `peak_reserved = 6.9727 GiB` (`allocated_after_load = 6.3201 GiB` Seg 1), vs outer WDDM sampled whole-device `peak_used / min_free`: `predict-01-r4` `9,042 / 6,956 MiB` (`188` samples), `predict-resume-01-r5` `9,589 / 6,409 MiB` (`1,118` samples), `recheck-01-r5` `9,247 / 6,751 MiB` (`216` samples). *(Note: `wall_s` includes ancillary `lm_head` projections, SHA-256 state digesting, CUDA synchronization, and `bookkeeping_s` beyond layer-11 `final_block_calls`.)*

**Free-running trajectory workload divergence (`12` page|checkpoint pairs — NOT equal-cost!):**

| Pair (`Ord`, `page_id`, `ckpt`) | Cross-Proc? | `s==d` Bitwise & `2x` Calls | Tokens (`s / d / r`, `dr`) | Calls (`s / d / r`, `dc`) | `n_sel` (`d / r`, `ds`) | `wall_s` (`s / d / r`) | `r != d` Diverged? | Unmatched Workload? |
|---|---|---|---|---|---|---|---:|---:|
| `F1` `hp_33b72c98812c` `theta0` | Yes | `True / True` | `529 / 529 / 529` (`0`) | `530 / 545 / 545` (`0`) | `15 / 15` (`0`) | `57.17 / 61.33 / 61.48` | No | No |
| `F1` `hp_33b72c98812c` `fitted` | Yes | `True / True` | `589 / 589 / 589` (`0`) | `590 / 605 / 605` (`0`) | `15 / 15` (`0`) | `63.57 / 65.99 / 69.07` | **Yes** | No |
| `F2` `hp_4a960e5b7a45` `theta0` | Yes | `True / True` | `461 / 461 / 461` (`0`) | `462 / 516 / 516` (`0`) | `54 / 54` (`0`) | `50.14 / 54.52 / 53.50` | **Yes** | No |
| `F2` `hp_4a960e5b7a45` `fitted` | Yes | `True / True` | `431 / 431 / 431` (`0`) | `432 / 486 / 486` (`0`) | `54 / 54` (`0`) | `46.56 / 50.65 / 51.13` | No | No |
| `F3` `hp_6f1914d59449` `theta0` | Yes | `True / True` | `486 / 486 / 486` (`0`) | `487 / 499 / 499` (`0`) | `12 / 12` (`0`) | `52.37 / 60.08 / 59.93` | No | No |
| `F3` `hp_6f1914d59449` `fitted` | Yes | `True / True` | `482 / 482 / 482` (`0`) | `483 / 495 / 495` (`0`) | `12 / 12` (`0`) | `52.20 / 57.62 / 56.95` | **Yes** | No |
| `F4` `hp_752e3ad81e68` `theta0` | No | `True / True` | `534 / 534 / 534` (`0`) | `535 / 575 / 575` (`0`) | `40 / 40` (`0`) | `61.40 / 64.49 / 64.13` | No | No |
| **`F4` `hp_752e3ad81e68` `fitted`** | **No** | **`True / True`** | **`1536 / 1536 / 760` (`-776`)** | **`1537 / 1615 / 801` (`-814`)** | **`78 / 40` (`-38`)** | **`180.03 / 182.10 / 88.60`** | **Yes** | **YES** |
| `F5` `hp_d411b32e79d9` `theta0` | No | `True / True` | `681 / 681 / 681` (`0`) | `682 / 708 / 708` (`0`) | `26 / 26` (`0`) | `77.02 / 79.78 / 78.45` | **Yes** | No |
| `F5` `hp_d411b32e79d9` `fitted` | No | `True / True` | `805 / 805 / 805` (`0`) | `806 / 850 / 850` (`0`) | `44 / 44` (`0`) | `90.11 / 91.35 / 97.04` | **Yes** | No |
| `F6` `hp_f3d196a16e28` `theta0` | No | `True / True` | `660 / 660 / 660` (`0`) | `661 / 701 / 701` (`0`) | `40 / 40` (`0`) | `74.91 / 78.28 / 75.72` | **Yes** | No |
| `F6` `hp_f3d196a16e28` `fitted` | No | `True / True` | `804 / 804 / 804` (`0`) | `805 / 845 / 845` (`0`) | `40 / 40` (`0`) | `93.89 / 90.02 / 90.89` | **Yes** | No |

**Critical disclosure:** While `12/12` `stock`-vs-`duplicate` pairs executed exact 2x layer-11 calls per selected position (`dup_calls == stock_calls + dup_n_selected`), **`8/12` pairs witnessed free-running trajectory divergence between `repeat` and `duplicate`**, and **`1/12` (`F4` `hp_752e3ad81e68` `fitted`) had large unmatched total workload**: `fitted::stock` and `fitted::duplicate` hit the `1,536`-token length ceiling (`status="length"`, `1,615` calls, `78` selected, `182.10 s`), whereas `fitted::repeat` terminated cleanly at `760` tokens (`-776` tokens, `-814` calls, `-38` selected positions, `-93.50 s`, >2x faster) and recovered both fields (`Fl, Fl -> C, C`). The free-running `duplicate` and `repeat` routes are therefore **NOT equal-cost overall** (and here the workload difference favored `repeat`!).

---

## 7. Author (`r4-author/scorer.py` v2) vs Reviewer (`scorer_v1_1.py`) & F3–F7 Audit

- **Side-by-side scoring comparison (`72` cell-fields = `36 rows x 2 fields`):** **`65/72` exact agreements, `7/72` discrepancies** (zero duplicated-bind discrepancies; zero tuning; all 7 adjudicated strictly by pre-frozen `scorer_v1_1.py`):
  - **4 discrepancies on `F4` (`hp_752e3ad81e68`, `Amount`, across `theta0-stock` `stock`/`dup`/`rep` and `fitted::repeat`):** Reviewer `scorer_v1_1` -> **`C`** (`exact_match` via pre-frozen `block_spatial_below`); Author `scorer.py` v2 -> **`X`** (`why="B2"` nearest-right-block spatial rule).
  - **3 discrepancies on `F5` (`hp_d411b32e79d9`, `Reference`, across `fitted` `stock`/`dup`/`rep`):** Reviewer `scorer_v1_1` -> **`A`** (`ambiguous_spatial_pair` via `block_spatial`); Author `scorer.py` v2 -> **`X`** (`why="B2"`).
  - **Author v2 group counts (`C/X/A/F`):** `theta0-stock` `{stock, dup, rep}` = `11/1/0/0`; `fitted` `{stock, dup}` = `8/1/1/2`; `fitted::repeat` = `9/2/1/0`. Directional conclusions match reviewer `scorer_v1_1` (`100%` stock-duplicate parity, `fitted` regresses vs `theta0-stock`, `theta0::repeat` null at ceiling, `fitted::repeat` recovers `F4` from truncation).
- **F3–F7 (`ed4a4998`) actual held-out disposition:**
  - **F3 (`branch_equal_all` when `n_selected==0`):** Not triggered (`min(n_selected) = 12`, `0` zero-selected cells).
  - **F4 (halt/alias invariants):** `0` `halted`, `0` `error`, `2` `length` truncations (`F4` `fitted` `stock`/`dup`); all `12/12` duplicate `branch_equal_all`, `24/24` `one_entry_per_position`, `alias_restored_all`, and `calls_identity` are `True`.
  - **F5 (`recheck` 600 s cap):** Page 1 (`F1`) 6-arm primary wall sum `378.60 s` (max `589` tokens); actual `recheck-01-r5` completed cleanly in `467.17 s` inner / `470.19 s` outer `< 600 s`.
  - **F6 (`7/8` constructed binder differences):** Manifested on **`7/72`** held-out cell-fields strictly via author's `B2` nearest-right-block rule (no duplicated-bind clash).
  - **F7 (packet budget):** Actual packet totals `118` measured / `119` max started passes `<= 120`, `5,664.937 s <= 14,400 s`.

---

## 8. Isolated First-Page Independent Hardware Recheck (`recheck-01-r5`, Excluded from Primary)

`recheck-01-r5` (`9bd5b68b`, `dc8a4006`, `c4d9d41f`, `page_id = hp_33b72c98812c` [`F1`], `scope = "all"`, `label = "RC"`, **`counts_in_primary_estimate = false`**) completed `7` passes (`cold_load_s = 12.4445 s`, `allocated_after_load = 6.3201 GiB`, excluded warmup `39.7107 s` / `170` tok, inner `467.172 s` / outer `470.188 s`, WDDM peak `9,247 / 6,751 MiB`, `18/18` preflight/postflight & `8/8` dynamic modules verified):
- **`6/6` arms bitwise identical to frozen primary originals:** BOTH `Segment 0` stock runs (`theta0-stock::stock` `529` tok / `530` calls; `fitted::stock` `589` tok / `590` calls) AND ALL FOUR `Segment 1` depth runs (`theta0-stock`/`fitted` `duplicate`/`repeat`) matched `raw_text_sha256`, `token_ids_sha256`, `n_tokens`, `status="ok"`, `finish_reason="stop"`, and `parsed_field_outcomes = {Reference: C, Amount: C}` **100%**.
- **`60/60` selected-position states identical (`15/15` on all 4 depth arms):** Every selected position index `pos`, source/branch hashes (`h0`, `h1`, `branch0`), `committed` state hash, `deciding`, `branch_equal`, `alias_restored`, `rollback`, and aggregate `committed_state_sha256` matched **15/15** between `recheck` (Process 2) and primary `Segment 1` (Process 1).
- **Within-recheck same-process `stock` vs `duplicate` parity:** `True` (100% bitwise) at both `theta0-stock` and `fitted`.
- **Epistemic boundary:** Confirms exact cross-process reproducibility across three separate cold-loaded processes **for `hp_33b72c98812c` (`F1`) only**; never enters the primary denominator and does not prove bitwise counterfactual equivalence for un-rechecked pages `F2–F6`.

---

## 9. Scope Boundaries & Next Handoff

- **Whole-literal reading/binding vs product posting:** This evaluation measures whole-literal extraction and structural binding of `Reference` and `Amount` on 6 synthetic out-of-distribution layout families (`m=6, N=12`). It does **not** evaluate inferred accounting/posting logic or any physical customer/product measurement.
- **Unresolved / retained items for `/002`:** Awaiting author's frozen `/001` report built on these SAFE aggregates; once delivered, reviewer will issue the final independent canonical `/002` disposition (preserving all original scoring receipts and hashes).
