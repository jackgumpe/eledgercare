# WP-0049 Development-Only Fit & Measurement Audit + Pre-Held-Out Scoring Path Freeze

- **Role / Reviewer:** `eld-rd-reviewer` (independent non-author & held-out custodian)
- **Model / Session Disclosure:** Gemini 4 Neon (extra-high effort), same continuous session (`review/wp-0049-fit-depth`)
- **Date (UTC):** 2026-12-04
- **Audit Scope:** Development-only private copy `review/inputs/fit-validation/` (`fit-01` under operational candidate `c016e92c` / tree `76ac5eaf5ab034eaad7660f1f9b25ac408dc05c1` and historical `fixtures-v2`). **Zero held-out pixels or truths were opened or scored; zero GPU/hardware jobs were executed (`CUDA_VISIBLE_DEVICES=-1`).**
- **Status:** Non-canonical review artifact in `docs/reviews/WP-0049/` (no ledger edits, no push, no `/002` closing report).

---

## 1. Executive Verdict

| Area | Verdict | Exact Pin / Evidence |
|---|---|---|
| Delivery, manifest, plan, worker & supervisor integrity | **VERIFIED** | `14/14` delivered files match `delivery.json`; `manifest.json` matches public commitment (`42da5227...`, 16 train / 6 val, disjoint families); `plan.json` matches frozen fit plan (`aade9d70...`); `supervisor.exit_code=0`, `stop_reason=null`, `worker_identity_verified=true` (`launcher-parent`); `18/18` base model objects unchanged postflight. |
| Sidecars (`sidecar-0008.safetensors`, `sidecar-0016.safetensors`) | **VERIFIED (CPU-only)** | Both `8,356,120 B`, exact file & raw-tensor SHA-256 matches, `A:[16,1280] fp32`, `B:[129280,16] fp32` (`2,068,480/2,068,480` nonzero), `A0`/`B0` reconstructed identically from CPU seed 49, all 6 implementation checks `true`. |
| Validation free-running rescore (`v1.1` vs `v1.0` vs author) | **100% EXACT AGREEMENT (36/36 field outcomes)** | `theta0-stock`: **`12/12 C`** (`100.0%`); `fitted-k8` (**selected**): **`11/12 C, 1 A`** (`91.7%`); `fitted-k16`: **`9/12 C, 3 A`** (`75.0%`); **`0 X`, `0 Fl`** across all arms. Author selection **`k=8` (`e66457db...`)** preserved immutably. |
| Pre-held-out scoring path freeze (`score_heldout_path.py`) | **FROZEN & VALIDATED (63/63 CPU tests)** | Wraps untouched normative `scorer_v1_1.py` (`e5256619...`) & `scorer.py` (`b420b69e...`): `9/9` wrapper tests + `35/35` `v1.0` + `19/19` `v1.1` PASS; `6/6` sealed held-out commitments verified intact. |
| Additional input needed before canonical `/002` closure | **NON-BLOCKING REQUEST** | Formal `qualify-stock-01` sanitized receipt bundle (`qualify-stock.json`, `worker.json`, `supervisor.json`; referenced in `fit`'s `supervisor.json` as 9 passes / `262.36 s`) was not in `fit-validation/`. |

---

## 2. Provenance, Delivery & Packet Budget Audit

All verification was performed locally by [`audit_fit_validation.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/audit_fit_validation.py) (`2f0aaa9a...`) producing SAFE aggregate JSON [`fit-validation-audit.json`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/fit-validation-audit.json) (`a407bda3...`) with structural + literal zero-leakage assertions.

- **Delivery (`delivery.json`):** `14/14` files byte-verified (`fit.json`, `manifest.json`, `plan.json`, `raw.jsonl`, both sidecars, `supervisor.json`, `worker.json`, `truth/V1-p0..V2-p2.json`).
- **Fixtures & Splits:** `manifest.json` SHA-256 `42da52277653dde069838d55ed7791cf69ffc34e2ce15acf3f0f9da696f37ae5` matches `commitments/fixtures.json`. Splits are strictly disjoint: **16 train** pages (`T1–T4`, 4 pages/family) and **6 validation** pages (`V1–V2`, 3 pages/family).
- **Frozen Plan & Supervision:** `plan.json` canonical digest `aade9d701e36031d8d0c3499e6b3971a24004e1bfb5fec690ba708bba032238a` matches the frozen `fit` plan (`candidate_tree = 76ac5eaf5ab034eaad7660f1f9b25ac408dc05c1`; phase caps: `41` passes, `4800 s`, `1 GiB` output). Outer `supervisor.json` exited cleanly (`exit_code = 0`, `stop_reason = null`, `output_bytes = 79,468,398 B` / `75.8 MiB`, `worker_identity_verified = true`, `observations = 619` with only `conhost.exe` as unowned system process).
- **Runtime Hygiene (`worker.json`):** `status = "finished"`, `passes = 41` (16 train TF + 6 val TF + 1 val warm-up + 18 val decodes = **41/41** exact!), `venv_relation = "launcher-parent"`, all 5 determinism env vars + 11-entry `PATHEXT` active, `eos_observed = 1`, `grad_enabled_params = 0`, `tf32_matmul = false`, `cudnn_tf32 = true`, `deterministic_algorithms = false`, `preflight` hashed 18 base objects before load and `postflight` confirmed all 18 unchanged (`lm_head` BF16 `[129280, 1280]` SHA `462ba7ee...` unchanged).
- **Cumulative Packet Budget (from `supervisor.json["packet_usage_before"]` + `fit-01`):**
  - Prior runs: `smoke-01` (`2` passes, `108.41 s`) + `qualify-stock-01` (`9` passes, `262.36 s`) = `11` passes / `370.77 s`.
  - After `fit-01` (`41` passes, `1293.39 s`): **`52 / 120` passes** (`43.3%`) and **`1,664.16 s / 14,400 s` (`0.46 h / 4.00 h`, `11.6%`)**.

---

## 3. Independent CPU Sidecar & Training Audit

Inspected strictly on CPU (`torch.cuda.is_initialized()` verified `False` before and after):

| Artifact | Size (B) | File SHA-256 | `A` `[16, 1280]` fp32 | `B` `[129280, 16]` fp32 | `||A - A0||_2` | `||B||_2` (CPU) | Matches `fit.json`? |
|---|---:|---|---|---|---|---:|---|
| Reconstructed `A0`/`B0` (CPU seed 49) | — | — | `152d8479...` (`||A0||=3.9854`) | `9521bf68...` (all zeros) | `0.0` | `0.0` | **YES** (exact) |
| **`sidecar-0008.safetensors` (SELECTED)** | `8,356,120` | `e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d` | `4efffbd0...`, `81,920 B`, finite, `||A||=5.3484` | `df11b997...`, `8,273,920 B`, finite, `2,068,480/2,068,480` nonzero | `3.4642` | `5.7086` | **YES** (file + both raw tensor SHAs exact) |
| `sidecar-0016.safetensors` | `8,356,120` | `b451e225bbe73abf98597478168934d8b114172daa13709d815b796a84961f55` | `144ea623...`, `81,920 B`, finite, `||A||=5.7037` | `36276b75...`, `8,273,920 B`, finite, `2,068,480/2,068,480` nonzero | `3.9752` | `7.5108` | **YES** (file + both raw tensor SHAs exact) |

- **Header metadata:** Both files bind `recipe="wp49-recipe/1"`, `lm_head_sha256="462ba7ee67baa4c7045ffd854209e52bf506acb1511a7105576387bd58f473b9"`, and `k="8"` / `k="16"`.
- **Non-trivial evolution `k=8 -> k=16`:** `||A16 - A8||_2 = 0.8109`, `||B16 - B8||_2 = 1.9245`. The `0.0019` difference between CPU `||B8||_2 = 5.7086` and GPU-logged `5.7105` is standard FP32 reduction-order rounding across 2,068,480 elements; the serialized raw tensor bytes are bit-for-bit identical (`df11b997...`).
- **Recipe, Gradients & Loss Trajectory:**
  - Equal-family weighted CE (`lambda = 4` field value, `0` box coordinate, `1` other incl. EOS) on detached native post-norm `tf_pass` features (`16` full-batch train docs, `6,203` train tokens, `1,845` val tokens; prompt length `279` on all 22 pages).
  - `16` AdamW updates (`lr = 0.005`, 2-step warmup, cosine decay to `0.0005`, `weight_decay = 0.0`, `foreach = False`, `clip_norm = 1.0`).
  - Update 1 has `grad_norm_A = 0.0` (expected since `B0 = 0`) and `grad_norm_B = 0.011472 > 0`; updates `2..16` have strictly positive finite norms for both `A` and `B`, pre-clip total norm in `[0.00955, 0.04170]` (never clipped). Adam state shows `step = 16.0` on both tensors.
  - All 6 native positive/implementation checks passed (`lm_head_unchanged`, `base_params_no_grad`, `theta0_logits_identical`, `positive_gradient_update1`, `retained_change`, `reload_checksums` = all `true`).
  - **Train weighted CE:** `0.013744` (`k=1`) → `0.001202` (`k=8`, **11.4x drop**) → `0.000960` (`k=16`, **14.3x drop**; slight momentum overshoot `k=9..11` at `0.00131–0.00145` before settling).
  - **Validation teacher-forced loss & logit shift:** `0.013201` (`theta0`) → `0.004877` (`k=8`, **2.71x drop**, `val_logit_delta_absmax = 3.267`, `6` argmax flips on `V1-p0`) → `0.004583` (`k=16`, **2.88x drop**, `absmax = 4.550`, `5` argmax flips).
  - **Pre-fit frozen `theta0` TF ceiling on `fixtures-v2` targets:** Frozen `theta0` already matched **`114/114` train & `40/40` val** on `field` tokens and **`16/16` train & `6/6` val** on `eos` tokens! The non-zero initial TF loss came almost entirely from `other` formatting tokens (`2071/2089` train, `606/611` val, `lambda = 1`) while `box` mismatches (`3479/3984` train, `1036/1188` val) had weight `lambda = 0`.

---

## 4. Independent Free-Running Validation Rescore (`v1.1` vs `v1.0` vs Author)

`raw.jsonl` contains **19 rows**: `1` excluded warm-up (`T4-p0`, `warm=False`, `label="warmup"`, `19.093 s`) + `18` measured validation rows (`label="V"`, `warm=True`, `6` pages x `3` arms; all `18/18` have `status="ok"`, `finish_reason="stop"`, **0 errors, 0 length truncations**).

| Checkpoint (`stock` arm, `label="V"`, warm) | Val TF Loss | `C` | `X` | `A` | `Fl` | Equal-Family Exact | `V1` (`3` pages / `6` fields) | `V2` (`3` pages / `6` fields) | `v1.1` = `v1.0` = Author? | Tokens (sum) | Median / Mean / Max Wall (s) |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---|
| `theta0-stock` | `0.013201` | **12** | 0 | 0 | 0 | **100.0%** (`1.0000`) | `6/6` | `6/6` | **Exact match** | `1,021` | `17.291 / 18.575 / 25.152` |
| **`fitted-k8` (SELECTED, `e66457db...`)** | `0.004877` | **11** | 0 | 1 | 0 | **91.7%** (`0.9167`) | `6/6` | `5/6` (`V2-p0 Reference`: `C->A`) | **Exact match** | `1,195` | `21.007 / 21.520 / 24.967` |
| `fitted-k16` (`b451e225...`) | `0.004583` | **9** | 0 | 3 | 0 | **75.0%** (`0.7500`) | `6/6` | `3/6` (`V2-p0/p1/p2 Reference`: `C->A`) | **Exact match** | `1,171` | `20.989 / 21.085 / 24.411` |

### Key Scientific & Audit Observations
1. **Selection agreement & immutability:** Independent `scorer_v1_1.py` (using explicit `phase="val"`, `label="V"`, warm-up excluded, checkpoint names `theta0-stock`/`fitted-k8`/`fitted-k16`), immutable `scorer.py` (`v1.0`), and the author scorer agree **100% on all 36 field outcomes (`C/X/A/Fl`)** and on selecting **`k = 8` (`sidecar-0008.safetensors`, `e66457db...`)** under the predeclared free-running validation rule (`max` equal-family exact rate, ties → earliest). **The originally selected `k=8` adapter is retained unchanged.**
2. **Cluster-unit discrepancy preserved (zero effect on point estimates or selection):** On validation (`V1`, `V2`, 3 pages each), the author computes paired contrasts clustered into `2` families (`m = 2`, giving `sign_test_negative_p = 0.5` for both `k=8` and `k=16`), whereas `v1.1` indexes 1 page = 1 family (`m = 6`, matching the 1-page-per-family held-out design, giving `sign_test_negative_p = 0.5` for `k=8` and `0.125` for `k=16`). Because `V1` and `V2` have equal size (3 pages each), equal-family rates (`1.0000`, `0.9167`, `0.7500`) and paired deltas (`-0.0833`, `-0.2500`) are identical.
3. **Teacher-forced loss vs. free-running divergence (important empirical finding):** Lower `val_tf_loss` (`0.0132 -> 0.0049 -> 0.0046`) coincided with **worse** free-running exact-field accuracy (`12/12 -> 11/12 -> 9/12`) and longer outputs (`1,021 -> 1,195 / 1,171` tokens). Extraction mechanism codes reveal the mechanism cleanly without reading raw text: `theta0-stock` natively emitted HTML tables (`html_table_horizontal` on 5/6 val pages), whereas fitting on synthetic `<BLOCK>` transcripts (`other` weight `lambda = 1`, while `field` tokens were already `114/114` at `theta0`) pushed both `fitted-k8` and `fitted-k16` into `<BLOCK>` serialization (`block_inline_inline_colon` on `V1` and `Amount`), causing `Reference` abstentions on `V2` (`missing_label` on `V2-p0` at `k=8`; `label_without_value` via `block_spatial` on all three `V2` pages at `k=16`), with **0 critical wrong posts (`X = 0`)**. This empirically validates Paper I's warning that teacher-forced CE decrease does not guarantee free-running field improvement and confirms the free-running selection rule operated as intended.

---

## 5. Exact Timing Decomposition & Memory Units

### Timing Decomposition (Distinguishing Optimizer vs. Native TF Extraction vs. Warm Decodes vs. Outer Supervisor)

| Component | Count / Scope | Time (s) | Share of Outer Wall | Source |
|---|---|---:|---:|---|
| Outer supervisor total (`elapsed_s`) | Full supervised `fit` job | **`1,293.391`** (`21.56 min`) | `100.0%` | `supervisor.json` |
| Inner worker active (`active_s`) | `worker` start → close | **`1,291.375`** | `99.84%` | `worker.json` |
| Cold model load (`cold_load_s`) | Native `from_pretrained` + `.cuda()` | **`12.876`** | `1.00%` | `worker.json["load"]` |
| Native TF feature extraction (`train`) | `16` pages (`6,203` tokens; mean `42.47 s/page`) | **`679.550`** | `52.54%` | `fit.json["tf"]` |
| Native TF feature extraction (`val`) | `6` pages (`1,845` tokens; mean `32.64 s/page`) | **`195.838`** | `15.14%` | `fit.json["tf"]` |
| **AdamW sidecar optimizer (`train_s`)** | **`16` full-batch updates on detached features** | **`2.497`** | **`0.19%`** | `fit.json["train_s"]` |
| Excluded validation warm-up | `1` cold decode (`T4-p0`, `warm=False`) | **`19.093`** | `1.48%` | `raw.jsonl` |
| Measured warm validation decodes (sum) | `18` decodes (`theta0: 111.45 s`, `k8: 129.12 s`, `k16: 126.51 s`; native sum `365.54 s`) | **`367.086`** | `28.38%` | `raw.jsonl` |
| Residual preflight/postflight/reload/scoring | Weight SHA hashing (18 objects x 2) + checkpoint reloads | `~14.43` | `1.12%` | derived |

**Key distinction:** Actual low-rank sidecar optimization took **`2.50 s`**, whereas sequential single-token teacher-forced native feature extraction (`tf_pass`) accounted for **`875.39 s` (`67.7%` of outer wall)**!

### Memory Units (Exact Bytes & GiB, `1 GiB = 2^30 = 1,073,741,824 B`)

| Metric | Bytes | GiB | Guard / Ceiling | Status |
|---|---:|---:|---|---|
| Device total VRAM (`worker` / `nvidia-smi`) | `17,066,360,832` / `17,094,934,528` | `15.894` / `15.921` | RTX 5070 Ti (`cc 12.0`) | Verified |
| `free_before_load` (`worker`) / `initial_device.free` | `15,769,534,464` / `15,225,323,520` | `14.687` / `14.180` | `>= 6 GiB` start floor | PASS |
| `allocated_after_load` | `6,786,129,920` | `6.320` | — | Verified |
| `train_peak_allocated` (`fit.json`) | `7,465,223,680` | `6.953` | — | Verified |
| Val decode `peak_allocated_bytes` (max, all 3 arms) | `7,378,772,480` | `6.872` | — | Verified |
| Val decode `peak_reserved_bytes` (max, all 3 arms) | `8,585,740,288` | **`7.996`** | `<= 10.000 GiB` allocator cap | **PASS** |
| Val decode `device_free_after` (min, all 3 arms) | `7,047,479,296` | **`6.563`** | `>= 2.000 GiB` reserve floor | **PASS** |
| Outer supervisor `last_device.free_bytes` | `6,300,893,184` | **`5.868`** | `>= 2.000 GiB` reserve floor | **PASS** |

---

## 6. Frozen Pre-Held-Out Scoring Path (Untouched `v1.0` & `v1.1`)

Before any held-out access, the exact end-to-end scoring transport is frozen in [`score_heldout_path.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path.py) (`82459dcb6f41435d45db81055978eda1a3a0ad981e68dc6035b160962df99e26`) and tested by [`test_score_heldout_path.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/test_score_heldout_path.py) (`6fbdf9d8867ed183a7b7c06a92b7f9343dd0d5e4612b916b63813ec936f06664`).

- **Immutable normative engines preserved bit-for-bit:**
  - [`scorer.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer.py) (`v1.0`): `b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d` (`test_scorer.py`: **35/35 PASS**)
  - [`scorer_v1_1.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer_v1_1.py) (`v1.1`): `e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2` (`test_scorer_v1_1.py`: **19/19 PASS**)
- **Controls verified in `test_score_heldout_path.py` (`9/9 PASS`):**
  1. **Legacy `warm=False` vs actual `label`:** Explicit `label="warmup"` rows are always excluded with wall time logged under `excluded_warmup_wall_s_sum`. Any non-warmup row carrying `warm=False` (e.g., an accidental cold held-out row) **fails closed (`ValueError`)** by default; legacy cold non-warmup passes (like `smoke-01`) can be audited only via explicit `--include-warm-false --phase warmup`, keeping `warm_wall_s_n = 0` and isolating cold pass times under `cold_non_warmup_wall_s_sum`. Optional `--label` and `--selector` filters handle multi-pass dev logs (`S1`/`S2`, `D`/`Dfixed`).
  2. **Checkpoint naming & fail-closed SHA pinning:** Supports canonical `theta0-stock`/`fitted` auto-resolution or overrides (`--frozen-ckpt`, `--fitted-ckpt`), rejects mixed SHAs within one checkpoint, and fails closed if `--expected-fitted-sha256` is missing or mismatched.
  3. **Receipt-supported depth parity:** Enforces held-out `v1.1` parity (`whole_output`, `branch_equal_all`, `one_entry_per_position`, `alias_restored_all`, `calls_identity`, `duplicate rollbacks == 0`), **both** duplicate and repeat non-vacuity (`n_selected > 0`), AND verified dev `D0–D6` receipts (`--dev-depth-receipt`, `--dev-fitted-depth-receipt`) with matching checkpoint name & SHA-256 (or direct `observe` stock rows) before setting `repeat_efficacy_admissible_with_receipts = True` on `Delta_rep_*` and `I_S`. Stock-only `Delta_train_stock` remains independently admissible.
  4. **Cold/warm resource parsing:** Separates `worker.load.cold_load_s`, `allocated_after_load` (bytes & GiB), `excluded_warmup_wall_s_sum`, `cold_non_warmup_wall_s_sum`, per-arm warm wall/memory (bytes & GiB), inner `worker.active_s`, and outer `supervisor.elapsed_s`.
  5. **End-to-end CLI check on `fit-validation/`:** Reproduced `12/12`, `11/12`, `9/12`, `warmups_excluded=1`, `cold_load_s=12.876 s`, `active_s=1291.375 s`, `elapsed_s=1293.391 s` with zero raw text or dollar literals emitted.
- **Exact frozen future held-out command template (NOT run yet):**
  ```powershell
  python -B docs/reviews/WP-0049/score_heldout_path.py `
    --commitments docs/reviews/WP-0049/sealed-commitments.json `
    --input-dir C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\input `
    --truth C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\truth.json `
    --predictions <FROZEN_PREDICT_RAW_JSONL> `
    --phase heldout --label H `
    --frozen-ckpt theta0-stock --fitted-ckpt fitted `
    --expected-fitted-sha256 e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d `
    --worker-json <PREDICT_WORKER_JSON> --supervisor-json <PREDICT_SUPERVISOR_JSON> `
    [--dev-depth-receipt <QUALIFY_DEPTH_JSON>] [--dev-fitted-depth-receipt <QUALIFY_FITTED_DEPTH_JSON>] `
    --out <HELDOUT_SCORE_JSON>
  ```

---

## 7. Exact Additional Inputs Requested & Remaining Gates

1. **Exact additional input requested (non-blocking for this audit or scoring freeze; needed before canonical `/002` closure):**
   - Sanitized/aggregate `qualify-stock-01` receipts (`qualify-stock.json`, `worker.json`, `supervisor.json` — no raw transcripts needed) to independently verify `G1–G4` (especially `G3` replay status after the `239/242` smoke observation) and close the full execution chain from `smoke-01` → `qualify-stock-01` → `fit-01`.
2. **Remaining gates before reviewing Claude's successor source and authorizing any held-out run:**
   - **Held-out seal intact:** Verified `COMMITMENTS_VERIFIED (pages: 6)` on untouched `sealed-commitments.json`; zero held-out access performed.
   - **Adapter frozen:** `sidecar-0008.safetensors` (`k=8`, `e66457db...`) is permanently fixed as the fitted candidate (no further training or checkpoint re-selection).
   - **Before `predict` (`conventional` stock-only vs. `fit-and-frozen-depth` / `full`):** Independent review of Claude's successor source is still required for: (a) `cli.py` `--matrix` + receipt binding (missing in `c016e92c`), (b) `depth.py` fixes (`F3` rollback/prefill guard, `F4` selector/probe edge cases) if any depth arm is scheduled, (c) `protocol.json` synchronization with live `gate.py`/`native.py`, and (d) live development `qualify-depth` (and `qualify-fitted-depth` pinned to `e66457db...`) passing `D0–D6` with non-vacuous `n_selected > 0` before any depth arm enters held-out.
