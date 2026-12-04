# WP-0049 Pre-Execution Independent Review of Candidate r4 (`001e1aa3`) & Formal Stock Qualification Cross-Check

- **Role / Reviewer:** `eld-rd-reviewer` (independent non-author & held-out custodian)
- **Model / Session Disclosure:** Gemini 4 Neon (extra-high effort), continuous independent session (`review/wp-0049-fit-depth`)
- **Date (UTC):** 2026-12-04
- **Candidate Reviewed:** `001e1aa32b1c4f53839359c95a403689a46dbecd` (`r4-author` 13/13 files verified; clean `w049-native` checkout byte-identical, `HEAD:docs/research/WP-0049` tree `223e448a88ee32a8d4c634e64bd11313e35179d3`)
- **Coordinator & Prior Pins Verified:** `r4-coord` (`6fc2c5af...`, 34/34 files), frozen `c550d268` fit evidence, `c016e92c` (tree `76ac5eaf...`), frozen `sidecar-0008.safetensors` (`k=8`, `e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d`), and delivered `formal-stock-before-fit` (3/3 files)
- **Controls Executed:** CPU-only (`CUDA_VISIBLE_DEVICES=-1`, `torch.cuda.is_initialized() == False` before/after), zero GPU/model loads, zero held-out opening/exposure, zero candidate edits, zero partner-scratch writes. Evidence JSON: [`r4-readiness-checks.json`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/r4-readiness-checks.json) (`cbc59441...`), reproducible verifier: [`verify_r4_candidate_cpu.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/verify_r4_candidate_cpu.py) (`d35e6ca4...`).

---

## 1. Phase-by-Phase Readiness Table (Cumulative Budget: `52 / 120` passes, `1,664.16 s / 14,400 s` used; `68` passes / `3.54 h` remaining)

All commands execute from `C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-native` at `001e1aa3...` using `PY=C:\Users\jackg\eLedgerCare-Q0\WP-0005\venv\Scripts\python.exe`, `R=C:\Users\jackg\eLedgerCare-Speed\WP-0049\author\runs`, and `F=--fitted %R%\fit-01\sidecar-0008.safetensors --fitted-sha256 e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d --fit-receipt %R%\fit-01\fit.json` (run `plan`, publish coordinator release + sole lease bound to exact `plan_sha256`, then replace `plan` with `launch`).

| Phase / Matrix | Verdict | Passes | Wall Cap | Exact `w049-native` Plan Digest / Dry-Plan Status | Exact Release Preconditions |
|---|---|---:|---:|---|---|
| `fit` | **REFUSED (FROZEN)** | — | — | Refused by `cli.py` (verified) | Completed at `c016e92c` (`runs/fit-01`, `k=8`, `e66457db...`); no rerun or reselection. |
| `smoke-depth` (optional diagnostic) | **READY** | `2` | `600 s` | `bb6040a93e053f7e67fa68ae760c03e7948b75ffd56426952bf2de80d19b9f36` | Coordinator release + sole lease; note skipping saves `2` passes (`115/120` vs `117/120` maximal path). |
| `qualify-depth` (frozen `theta0`, `D0–D7`) | **READY** | `10` | `1,500 s` | `99127488e77067d00ba8e6b1e2a6041e846002ff253bb9c89888c3a725e92aa7` | Coordinator release + sole lease; `52 + 10 + 13 reserve = 75 <= 120`. |
| `qualify-fitted-depth` (frozen `k=8`, `D0–D7`) | **READY** | `9` | `1,500 s` | `294cf9cbe8f9080fb6ae096666897ef7d9b48f66964b7005ec0d06c50bd98b14` (analytic for `%R%\fit-01`) | Coordinator release + sole lease; binds `fit-01/fit.json` (`ed207dcd...`, `c016` tree `76ac5eaf...`) & `sidecar-0008.safetensors` (`e66457db...`); `52 + 10 + 9 + 13 = 84 <= 120`. |
| `predict --matrix conventional` (`theta0` + `fitted` stock) | **ALREADY QUALIFIED / READY** | `13` | `1,770 s` | Verified on synthetic 6-page blind placeholder (zero held-out opened) | **No depth gate needed** (`qualify-stock-01` + `fit-01` already verified). Requires pre-opening matrix decision (e.g. if depth is not run or fails), blind `pages.json` plan digest, sole lease. |
| `predict --matrix stock` (`theta0` stock-only fallback) | **ALREADY QUALIFIED / READY** | `7` | `1,230 s` | Verified on synthetic 6-page placeholder | `qualify-stock-01` already verified. Requires pre-opening matrix decision, blind plan digest, sole lease. |
| `predict --matrix frozen` | **CONDITIONAL READY** | `19` | `2,310 s` | Verified on synthetic 6-page placeholder | Requires passing `qualify-depth` (`D0–D7`, tree `223e448a...`) + `qualify-stock-01`, pre-opening matrix decision, blind plan digest, sole lease. |
| `predict --matrix fit-and-frozen-depth` | **CONDITIONAL READY** | `25` | `2,850 s` | Verified on synthetic 6-page placeholder | Requires passing `qualify-depth` (`223e448a...`) + `qualify-stock-01` + `fit-01` (`e66457db...`), pre-opening matrix decision, blind plan digest, sole lease. |
| `predict --matrix fit-and-fitted-depth` | **CONDITIONAL READY** | `25` | `2,850 s` | Verified on synthetic 6-page placeholder | Requires passing `qualify-fitted-depth` (`223e448a...`, `e66457db...`) + `qualify-stock-01` + `fit-01`, pre-opening matrix decision, blind plan digest, sole lease. |
| `predict --matrix full` | **CONDITIONAL READY** | `37` | `3,600 s` | Verified on synthetic 6-page placeholder | Requires ALL FOUR receipts (`qualify-stock-01`, `fit-01`, `qualify-depth` at `223e448a...`, `qualify-fitted-depth` at `223e448a...` pinned to `e66457db...`), pre-opening decision, blind plan digest, sole lease. |
| `recheck` (`--scope all` / `--scope stock`, 1st opaque page) | **CONDITIONAL READY** | `2–7` (`3` for `stock` on `full`/`conv`, `7` for `all` on `full`) | `600 s` | Verified on synthetic `full` (`all`=7, `stock`=3) & `conventional` (`all`=3) | Requires completed primary `predict-01` + coordinator `freeze_predictions.py` receipt + separate numbered sole lease + remaining pass/wall budget. Separate `label="RC"`; never enters primary estimate. |

**Exact CLI commands (verified by `verify_r4_candidate_cpu.py`):**
```powershell
%PY% -B -s docs\research\WP-0049\cli.py plan smoke-depth --attempt 1
%PY% -B -s docs\research\WP-0049\cli.py plan qualify-depth --attempt 1
%PY% -B -s docs\research\WP-0049\cli.py plan qualify-fitted-depth --attempt 1 %F%
%PY% -B -s docs\research\WP-0049\cli.py plan predict --attempt 1 --input <sealed\input> --stock-qual %R%\qualify-stock-01\qualify-stock.json --matrix <M> [<M>-required receipts]
%PY% -B -s docs\research\WP-0049\cli.py plan recheck --attempt 1 --input <sealed\input> --page <first_page_id> --prior-plan %R%\predict-01\plan.json --prior-freeze <freeze_receipt.json> [--scope stock]
```

**Budget check (from `52` used / `1,664.16 s`):**
- Without `smoke-depth`: `52 + 10 (qualify-depth) + 9 (qualify-fitted-depth) + 37 (predict full) + 7 (recheck all) = 115 / 120` passes (`5` passes spare); wall ceiling sum `1,664 + 1,500 + 1,500 + 3,600 + 600 = 8,864 s <= 14,400 s`.
- With `smoke-depth`: `117 / 120` passes (`3` passes spare); wall sum `9,464 s <= 14,400 s`.
- `gate.within_packet` enforces `PRIMARY_RESERVE` (`13` passes, `1,800 s`) before any development phase until a `predict` run finishes, protecting `conventional` (`13` passes) even if depth retries occur.

---

## 2. Formal 9-Pass `qualify-stock-01` Cross-Check (`formal-stock-before-fit`)

All 3 delivered files match `delivery.json`, coordinator `stock-qualification.json`, `returns/qualify-stock-01-r3.json`, `leases/qualify-stock-01-r3.json`, and `fit-01/supervisor.json["packet_usage_before"]`:

- **Delivered hashes (`3/3` PASS):** `qualify-stock.json` (`632 B`, `b3f4385058ab2a32862f486e59d927e005d2d3a1085bf24a1f007e4876c12a7d`), `worker.json` (`3,978 B`, `effdab0fe449a732237fbbabf6ede243c829441398905d4a7959887ffb07ed46`), `supervisor.json` (`44,341 B`, `22e2b1abb8cc09d39e40bb4975968f3db416ec3858b78851beb655639f103373`).
- **Gates (`G1–G4` all `true`):** `G1_stock_repeatable`, `G2_theta0_sidecar_output_equal`, `G3_tf_replay_exact_observed_eos` (`T1-p0`: `242/242` guarded & raw; `T3-p0`: `223/223` guarded & raw; `eos_observed = 1`), `G4_theta0_logits_identical`. `lm_head_sha256 = 462ba7ee...`, `A0_sha256 = 152d8479...`. (Historical cold-smoke `239/242` remains preserved; its cause stays unestablished.)
- **Worker & Supervisor Integrity:** `supervisor.plan_sha256 = fd06473747539a13915b2b9b1fe8e0673e8a02efc825225b02d3c08d6cc27f0b` (matches frozen `qualify-stock` plan), `exit_code = 0`, `stop_reason = null`, `elapsed_s = 262.360 s`, `worker.active_s = 260.735 s`, `cold_load_s = 11.579 s`, `passes = 9`, `output_bytes = 63,453,830 B`, `worker_identity = (True, ok)` (`launcher-parent`), `126` observations (`conhost.exe` only), free VRAM `14.180 GiB` → `6.694 GiB`.
- **18 Base Objects Provenance:** `worker.preflight` verified `18` objects hashed before load; `postflight` confirmed `18` objects unchanged; all `8` loaded dynamic module SHA-256s match `BASE:docs/research/WP-0041/source.json` and `r4-coord/input-fingerprints.json` (`18/18` identical).

---

## 3. Immutable Fit-Audit Scientific Clarification

Preserving [`fit-validation-audit.md`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/fit-validation-audit.md) untouched, this review explicitly clarifies one point from its §3 loss discussion:

- **Correctly ranked (`argmax`-matching) `field` (`114/114` train, `40/40` val) and `eos` (`16/16`, `6/6`) tokens can still contribute positive cross-entropy** (`-log p(y_t) > 0` whenever `p(y_t) < 1`).
- Raw/guarded argmax match counts do **not** identify cross-entropy loss by token stratum. Only the zero `box` token weight (`lambda = 0`) is certain from the recorded recipe; because per-stratum CE was not separately logged in `fit-01`, the share of initial TF cross-entropy attributable to `other`/format versus `field`/`eos` tokens remains **unquantified**.

---

## 4. Technical Verification of `r4-author` (`001e1aa3`) & Findings (with Affected Phases)

### A. Layer-11 Native Mechanics & Controller Verification (Resolved Previous Objections)
Audited directly against pinned Baidu source (`modeling_deepseekv2.py`, `_sparse_base_impl.py`, `dash_attention.py`, `modeling_unlimitedocr.py`, `config.json`, `transformers/cache_utils.py`) and verified via a 12-layer BF16 CPU simulation using real `DynamicCache`, `page2d` RoPE `<PAGE>` crossings, FP32 `_dash_idx_k[11]`, FP32→BF16 attention, MoE, `HeadSidecar`, and native in-place guards (`verify_r4_candidate_cpu.py`):
- **State completeness & aliasing:** Under `_INFER` (`q_len = 1`, layer 11), `DeepseekV2RMSNorm`, `DeepseekV2IndexerRotary2D` (`index_dim == head_dim == 128`), and `DeepseekV2MoE` (`eval()`, `ep_size = 1`) hold zero mutable state. `_dash_decode_forward` writes zero `self.*` attributes and mutates exactly three cache slots, each by **reassignment** (`torch.cat` on `key_cache[11]`/`value_cache[11]` without advancing `_seen_tokens`, `torch.cat` on `_dash_idx_k[11]`, and `torch.where` on `_page_rope_state[11]['page'|'tok']`). Snapshot/restore reproduces bit-identical 12-layer KV, `_seen_tokens`, `_dash_idx_k[11]`, and `_page_rope_state[11]` across `<PAGE>` transitions (`D0–D7` all `True`).
- **Pre-token / guard / tie / truncation / rollback:** `HeadSidecar` returns FP32; `.float()[0, -1]` aliases the same storage, so in-place `_uocr_no_repeat_ngram` and `_uocr_page_count_guard` edits appear directly in `probe.last`. Winners use native first-max `torch.argmax`, never `topk` order; `_num` guards non-finite JSON serialization; truncation (`finish_reason="length"`) attaches `deciding = None` to the unscored last step (`D6` rejects missing `deciding` everywhere else); branch-1 NaN or exception rolls back cleanly to `post0` (`one_entry_per_position = True`); both branches invalid raises `Halt` (`status="halted"`); `MAX_SELECTED = 96` caps selections; `n_selected == 0` fails `D0`, `D2`, `D3`, `D5`, and `repeat_interpretable`.
- **Historical receipt & CLI gates:** `receipts.inspect` admits `qualify-stock-01` (`b3f43850...`) and `fit-01` (`ed207dcd...`, `k=8`, `e66457db...`) from `c016` tree `76ac5eaf...`, rejects stale `c016` depth receipts, enforces exact per-phase/per-matrix flags, and passes all 11 negative refusal checks.

### B. Findings, Caveats & Affected Phases (Zero Execution Blockers)

| # | Severity | Affected Phase(s) | Exact Finding & Disposition |
|---|---|---|---|
| **F1** | **Non-blocking (resolved on reviewer side)** | Independent scoring of `qualify-*-depth`, `predict`, `recheck` | `r4-author` upgrades row schema to `wp49-raw/2` (adding `status="halted"`, `phase="recheck"`, `raw_text_sha256`, `token_ids_sha256`) and dev depth gates to `D0–D7`, which immutable `scorer_v1_1.py` rejects directly. Resolved pre-held-out by freezing [`score_heldout_path_r4.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path_r4.py) (`764c4376...`) + [`test_score_heldout_path_r4.py`](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/test_score_heldout_path_r4.py) (`59b911e1...`, `5/5` PASS), leaving `scorer.py` (`v1.0`), `scorer_v1_1.py` (`v1.1`), and `score_heldout_path.py` (`1.1`) 100% untouched (`68/68` total CPU tests PASS). |
| **F2** | **Provenance contract (enforced fail-closed)** | `predict`, `recheck` (`theta0-stock` & `fitted`) | In `wp49-raw/{1,2}`, row `checkpoint_sha256` means `sidecar_adapter_sha256`: `null` on untrained `theta0-stock` is appropriate (non-null rejected), **but never alone proves base-weight provenance**. `score_heldout_path_r4.py` explicitly binds `theta0-stock` (and the frozen base beneath `fitted`) to `worker.json` (18 objects hashed preflight & unchanged postflight, 8 pinned dynamic module SHAs matching `source.json` / `input-fingerprints.json`, `lm_head` shape/dtype, `grad_enabled_params=0`, `eos_observed=1`, GPU UUID) + optional `qualify-stock.json` (`lm_head_sha256=462ba7ee...`), while enforcing strict non-null `sidecar_adapter_sha256 = e66457db...` on `fitted`. |
| **F3** | **Non-blocking (strict fail-closed summary)** | `predict`, `recheck` depth summary interpretation | In `depth.py`/`native.py`, `branch_equal_all = (sel > 0 and ...)` causes any single held-out page with `n_selected == 0` (e.g., if stock legitimately emits neither label word) to set `duplicate_parity_all = False` and `repeat_interpretable = False` across the whole checkpoint—stricter than `README.md` §8.2 / `protocol.json`'s prose *"at least one page has a real selection"*. Fail-closed and transparent; per-page facts stay visible. |
| **F4** | **Non-blocking (minor docstring & alias scope)** | `qualify-depth`, `qualify-fitted-depth`, `predict`, `recheck` depth arms | (a) `depth.py` line 26 docstring says an invalid branch 0 halts, whereas line 46/266 halts only when *both* branches are invalid (`valid0=False, valid1=True` in `duplicate` is caught fail-closed by `D3`, and in `repeat` NaN propagates via residual). (b) `alias_ok` checks `data_ptr` + tail digest on `k`/`v` (not `data_ptr` on `_dash_idx_k[11]`), mitigated by static `torch.cat` proof + `entry()` hashing `_dash_idx_k[11][:, -1:]` in `D2`/`D3`. |
| **F5** | **Non-blocking (recheck governance & wall cap)** | `recheck` | `cli.py` verifies `prior_plan` and `prior_freeze` file SHAs (and `native.py` re-hashes them) without directly checking `Path(prior_plan).parent / "supervisor.json"` `exit_code == 0`; enforced operationally by coordinator running `freeze_predictions.py` only after `predict` finishes and issuing a separate release/lease. `recheck` `600 s` wall cap is ample for typical ~200–350 tok pages, tight only if a page truncates near 1,536 tokens across 7 passes. |
| **F6** | **Non-blocking (scorer authority)** | `predict`, `recheck` scoring | Author `scorer.py` v2 agrees **36/36** with independent `scorer_v1_1.py` on `fit-01` validation, but disagrees on **7/8 constructed structural stress cases** (`r4-readiness-checks.json`: Markdown tables, `<br/>` cells, non-digit horizontal KV rows, multi-row vertical columns, single-space prose, stacked cards with unpaired right headers, and distinct-block shared-value `AA` vs `CX`). Independent reviewer `scorer_v1_1.py` (via `score_heldout_path_r4.py`) governs held-out. |
| **F7** | **Operational budget note** | `smoke-depth`, `qualify-*-depth`, `predict`, `recheck` | Running optional `smoke-depth` (`2` passes) leaves only `3` spare passes on the maximal `117/120` path (skipping leaves `5` spare, `115/120`). Any 9–10 pass depth retry would require reducing `recheck` to `--scope stock` (`3` passes) or selecting a narrower blind matrix. `conventional` (`13` passes) remains protected by `PRIMARY_RESERVE`. |

---

## 5. Frozen Reviewer Held-Out Scoring Command (`score_heldout_path_r4.py`, NOT Executed Yet)

```powershell
python -B docs/reviews/WP-0049/score_heldout_path_r4.py `
  --commitments docs/reviews/WP-0049/sealed-commitments.json `
  --input-dir C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\input `
  --truth C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\truth.json `
  --predictions <FROZEN_PREDICT_RAW_JSONL> `
  --phase heldout --label H `
  --frozen-ckpt theta0-stock --fitted-ckpt fitted `
  --expected-fitted-sha256 e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d `
  --worker-json <PREDICT_WORKER_JSON> --supervisor-json <PREDICT_SUPERVISOR_JSON> `
  --stock-qual-json <QUALIFY_STOCK_JSON> --fingerprints-json <INPUT_FINGERPRINTS_JSON> `
  [--dev-depth-receipt <QUALIFY_DEPTH_JSON>] [--dev-fitted-depth-receipt <QUALIFY_FITTED_DEPTH_JSON>] `
  --out <HELDOUT_SCORE_JSON>
```
*(For separate post-freeze 1-page recheck verification, pass `--phase recheck --label RC` and recheck's `raw.jsonl`/`worker.json`/`supervisor.json`; `counts_in_primary_estimate` is forced `false`.)*
