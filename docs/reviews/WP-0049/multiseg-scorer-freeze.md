# WP-0049 Pre-Opening Freeze: Additive Multi-Segment Audit & Scoring Wrapper (NB-1)

- **Owner & model:** `eld-rd-reviewer` (independent non-author and held-out custodian; Gemini 4 Neon, extra-high effort).
- **Pre-opening custody & blindness statement:** Purely pre-opening, offline CPU assessor work (`CUDA_VISIBLE_DEVICES=-1`, `python -B -s`). Zero held-out pixels, truths, primary predictions, or observed statuses were read or scored; zero GPU/model/`nvidia-smi` calls occurred; no `/002` canonical report was written.
- **Prior reviewer readiness commit:** `be538cec610077b0df112b82d9b91dd2f421a9c4` (identified NB-1 as a non-blocking pre-scoring reviewer obligation).

---

## 1. Frozen File Pins & Immutability Verification

| Role / Artifact | Path | SHA-256 | Status |
|---|---|---|---|
| **New NB-1 wrapper** | [score_heldout_path_multiseg.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path_multiseg.py) | `7f1374179a33f5bf90b81ac628da7e2b5c5c5a39f543136df0572b866b485c91` | Frozen (pre-opening, stdlib only) |
| **New CPU test suite** | [test_score_heldout_path_multiseg.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/test_score_heldout_path_multiseg.py) | `12b9a01dd27ea4e1e1d06616289bd8da0d15bffd92a70bcdc295bfb8143ee11f` | Frozen (`10/10` PASS; `24/24` across all `test_score_*.py`) |
| **SAFE test evidence** | [multiseg-scorer-checks.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/multiseg-scorer-checks.json) | `319426415866857b1527bd6659ef0487e9d5e45d0614ac36879bcc7b48e3ba32` | Frozen (`all_passed=true`, `real_heldout_opened_or_scored=false`) |
| **Normative scorer v1.0** | [scorer.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer.py) | `b420b69eef2c0cad948f450e98d1c2455b405585bee56dc6141d56f7b50b3b3d` | Immutable (untouched) |
| **Normative scorer v1.1** | [scorer_v1_1.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/scorer_v1_1.py) | `e5256619139fe09c8911b3d5369e48a99bd3504ddab76b17923e7adc8833fbd2` | Immutable (untouched) |
| **Prior wrapper v1.1** | [score_heldout_path.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path.py) | `82459dcb6f41435d45db81055978eda1a3a0ad981e68dc6035b160962df99e26` | Immutable (untouched) |
| **Prior r4 wrapper v1.2** | [score_heldout_path_r4.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w049-review/docs/reviews/WP-0049/score_heldout_path_r4.py) | `764c43769dde2b9a6c276400254dc26a692454d2ab771982e71437fa96708c42` | Immutable (untouched) |
| **Coordinator transport (`a8ef25aa`)** | `review/inputs/primary_score_input.py` | `bc0b31f4ad900d00b205fba5574a8652a3b46ecfc57e8ed02aff0d7984efe4ae` | Verified byte-equal to `a8ef25aa` |
| **Coordinator plan freeze (`a8ef25aa`)** | `review/inputs/continuation-plan-freeze.json` | `c9e7da2be6a239bd742e511f30452dfed49a0b45919dc15c4643723a90747b01` | Verified byte-equal to `a8ef25aa` |

---

## 2. Reconciliation with Coordinator Transport (`a8ef25aa`) and Hardened Audit Scope

1. **Exact field-by-field & byte-by-byte reconciliation:** On constructed 2-segment (`2` headers, `1` charge event, `2` excluded warmups, `36` `H` cells) and 3-segment (including an intermediate empty/crashed segment) assemblies, `score_heldout_path_multiseg.parse_and_audit_assembly` reproduces coordinator `primary_score_input.prepare(data, schedule)` **record-for-record and byte-for-byte**:
   - Excludes `wp49-segment/1`, `wp49-event/1`, and `label="warmup"` (`warm=False`) rows from the 36-cell denominator;
   - Projects ONLY `phase == "predict-resume"` to `"predict"` in-memory for normative scoring (zero modification of authoritative empirical files);
   - Preserves EVERY other native field (`status`, `finish_reason`, `raw_text`, `raw_text_sha256`, `token_ids`, `token_ids_sha256`, `n_tokens`, `wall_s`, `depth`, `checkpoint_sha256`, `image_sha256`, `call_index`, `schedule_position`, `final_block_calls`, `peak_allocated_bytes`, `peak_reserved_bytes`, `error`).
2. **Additional fail-closed auditing enforced by `score_heldout_path_multiseg.py` beyond inert transport:**
   - Strict LF newline framing (no torn trailing line, no blank lines) and freeze-receipt `stream_sha256` + `lines` verification;
   - Cryptographic check of each segment's embedded raw bytes against its `wp49-segment/1` `raw_sha256`, `raw_bytes`, `rows`, `warmup_rows`, and contiguous `cells = [lo, hi]` covering `[0, 36]`;
   - Strict phase discipline (`predict` in Segment 0, `predict-resume` in Segment `s >= 1`), refusing `recheck`/`RC` or cross-segment phase leakage;
   - Strict warmup discipline (`T2-p0`, `theta0-stock`, `stock`, `call_index=1`, `schedule_position=None`, `warm=False`, `label="warmup"`), refusing warmups on held-out pages or missing warmups in non-empty segments;
   - Strict `wp49-event/1` ordering (only after segment raw rows) and segment index match;
   - Built-in `wp49-raw/2` `raw_text_sha256` / `token_ids_sha256` integrity and optional committed `image_sha256` verification;
   - Uniform two-tier sidecar SHA provenance across ALL segments (`theta0-stock` strictly `null`; `fitted` strictly `e66457db...`), refusing alternate checkpoints or cross-segment sidecar drift.
3. **Per-segment provenance & resource separation (no backfilling):**
   - **Segment 0 (`predict-01`):** explicitly preserves `has_inner_terminal_receipts=False`, `inner_cold_load_s=None`, and `inner_postflight_verified=None` while verifying `interrupt-worker-identity.json`, `pre-continuation-checks.json` (`18/18` external Q0 model objects & `3/3` runtime files unchanged, `includes_outcome_or_truth_checks=False`), `interrupt-receipt.json`, and `interrupted-origin.json` (verified directly on the real control-only Segment 0 files in `test_10`).
   - **Resumed segment(s) (`s >= 1`):** verifies finished terminal `worker.json` (18-object preflight/postflight, 8 dynamic modules, GPU UUID, `lm_head`, `grad_enabled_params=0`, `eos_observed=1`, actual `cold_load_s`), `supervisor.json` (`exit_code=0`, `stop_reason=None`, `plan_sha256`), and optional `call-starts.jsonl`. Intermediate interrupted resumed segments preserve `inner_cold_load_s=None` and `inner_postflight_verified=None`. Segment 1's `cold_load_s` is **never** stamped onto Segment 0 rows.
4. **Normative pooled + process-boundary-stratified contrasts (+ optional isolated 1st-page `recheck`):**
   - Delegates 100% of extraction, literal classification (`C`/`X`/`A`/`Fl`), paired statistics, `F1_STOCK_DUPLICATE_PARITY`, and `D0-D7` dev depth admissibility to immutable `score_heldout_path_r4.py` -> `scorer_v1_1.py` -> `scorer.py`.
   - Computes exact contrast-level same-process vs cross-process page counts and normative stratified `scorer_v1_1` scores separating the **6 cross-process `(3 pages x 2 checkpoints)` stock-vs-depth comparisons** (pages 1–3 in a 2-segment run) from the **6 same-process `(3 pages x 2 checkpoints)` comparisons** (pages 4–6), generalizing cleanly to 3+ segments.
   - Supports optional strictly isolated 1st-page independent hardware `recheck` (`--recheck-predictions`, `label="RC"`, `counts_in_primary_estimate=False`, page restricted to `schedule[0][0] == hp_33b72c98812c`), comparing `recheck` vs `primary_seg0`/`primary_seg1` and `within_recheck` same-process `stock` vs `duplicate` parity without mixing into the 36-cell primary denominator.

---

## 3. CPU Verification Coverage (`test_score_heldout_path_multiseg.py`, 10/10 PASS)

- `test_01`: Coordinator `primary_score_input.py` SHA pin (`bc0b31f4...`), 2-segment byte/field reconciliation, Segment 0 vs Segment 1 `cold_load_s`/provenance isolation, `6` cross-process vs `6` same-process pairs, exact contrast boundary counts, `F1` parity + `D0-D7` admissibility.
- `test_02`: 3-segment multi-resume (`6 + 10 + 20`) with intermediate absent inner receipts AND 3-segment stream with intermediate crashed empty segment (`0` rows, `1` warmup charge event).
- `test_03`: Status retention (`C`, `X`, `A`, `length` truncation -> `Fl`, `halted` -> `Fl`, `error` -> `Fl`, `finish_reasons` distinction, exact raw field preservation across both Seg 0 and Seg 1).
- `test_04`: Missing cell, extra/duplicate cell, prefix reordering, suffix reordering, cyclic reordering, unknown `page_id`, mismatched `image_sha256`, torn LF, freeze SHA/line mismatch, cross-segment phase leakage, injected `recheck`/`RC`, corrupted `raw_text_sha256`.
- `test_05`: Alternate fitted sidecar SHA, cross-segment mixed sidecar SHA, non-null `theta0-stock` sidecar SHA, Segment 0 `17/18` objects / `HF_HUB_OFFLINE=0` refusals, Segment 1 `17/18` postflight / non-zero `exit_code` refusals.
- `test_06`: Warmup on held-out page, `warm=True` warmup, `wp49-event/1` wrong segment index, `wp49-event/1` mid-segment placement.
- `test_07`: Cross-process-only drift on page 1 (`hp_33b72c98812c`) cleanly isolated: pooled parity fails normatively, cross-process stratum (`pages 1–3`) flags exact pair & field code diff, same-process stratum (`pages 4–6`) independently passes parity, `Delta_train_stock` stays independent.
- `test_08`: Isolated 1st-page `recheck` (`--scope all` and `--scope stock`), Seg-0 vs recheck difference detection, wrong-page / wrong-label / freeze-mismatch refusals.
- `test_09`: End-to-end frozen CLI invocation + exclusive-create (`FileExistsError` on duplicate `--out`).
- `test_10`: Direct check of `audit_segment0_provenance` against the real control-only Segment 0 origin receipts (`interrupt-worker-identity.json`, `pre-continuation-checks.json`, `interrupt-receipt.json`, `interrupted-origin.json`) + multi-resume repeatable `--resume-segment` CLI invocation.

---

## 4. Frozen Command Line for Future Final Blind Scoring Handoff (DO NOT RUN UNTIL JOINT FREEZE DELIVERED)

**Standard 2-segment completion (`predict-01` + `predict-resume-01`, optional `--recheck-*` appended if executed):**

```powershell
$env:CUDA_VISIBLE_DEVICES = "-1"
C:\Users\jackg\AppData\Local\Programs\Python\Python312\python.exe -B -s `
  "C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-review\docs\reviews\WP-0049\score_heldout_path_multiseg.py" `
  --commitments "C:\Users\jackg\Asp.net Projects\eledgercare-worktrees\w049-review\docs\reviews\WP-0049\sealed-commitments.json" `
  --input-dir "C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\input" `
  --truth "C:\Users\jackg\eLedgerCare-Speed\WP-0049\sealed\truth.json" `
  --assembly "<PRIVATE_COMBINED_RESTORED_JSONL>" `
  --schedule "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\recovery-supervision\primary-schedule.json" `
  --freeze "<COMBINED_FREEZE_RECEIPT_JSON>" `
  --transport-script "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\primary_score_input.py" `
  --expected-fitted-sha256 "e66457db98cb210874c7f313c29e31054ed2635969c042e76cea666b51fe006d" `
  --seg0-worker-identity "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\interrupt-worker-identity.json" `
  --seg0-pre-continuation-checks "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\recovery-supervision\pre-continuation-checks.json" `
  --seg0-outer-receipt "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\interrupt-receipt.json" `
  --seg0-interrupted-origin "C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\inputs\recovery-supervision\interrupted-origin.json" `
  --resume-worker-json "<RESUME_01_WORKER_JSON>" `
  --resume-supervisor-json "<RESUME_01_SUPERVISOR_JSON>" `
  --resume-call-starts "<RESUME_01_CALL_STARTS_JSONL>" `
  --stock-qual-json "<QUALIFY_STOCK_JSON>" `
  --fingerprints-json "<INPUT_FINGERPRINTS_JSON>" `
  --dev-depth-receipt "<QUALIFY_DEPTH_JSON>" `
  --dev-fitted-depth-receipt "<QUALIFY_FITTED_DEPTH_JSON>" `
  --out "<REVIEW_PRIVATE_OUT_JSON>"
```

- **If 3+ segments occur (multi-resume):** replace `--resume-worker-json` / `--resume-supervisor-json` / `--resume-call-starts` with one repeatable `--resume-segment` flag per resumed segment in order (e.g., `--resume-segment "call_starts=<R1_STARTS>"` or `--resume-segment "absent"` for an interrupted intermediate segment, followed by `--resume-segment "worker=<R2_WORKER>;supervisor=<R2_SUP>;call_starts=<R2_STARTS>"` for the finished final segment).
- **If 1st-page `recheck` (`hp_33b72c98812c`, label `RC`) is delivered frozen:** append `--recheck-predictions "<RECHECK_RAW_JSONL>" --recheck-freeze "<RECHECK_FREEZE_JSON>" --recheck-worker-json "<RECHECK_WORKER_JSON>" --recheck-supervisor-json "<RECHECK_SUPERVISOR_JSON>"`.
