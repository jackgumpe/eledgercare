# WP-0049 / 002: Independent Scientific Review and Final Disposition of Native Supervised Fit and Targeted Decoder Depth Pilot

- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0049/002_2026-12-04_review_eld-rd-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0049 table, row `eld-rd-reviewer` (reservation commit `424e295074ca149b2898b214366769f0444343a4`; `docs/coordination/WP-0049/assignment.md`)
- Category: `review`
- Author / agent ID: `eld-rd-reviewer`
- Actual model / effort: `Gemini 4 Neon` (`gemini-4-neon-xhigh`, extra-high effort requested; observed initialization disclosed honestly without certifying unseen backend effort; same continuous non-author Gemini session `6b3a1a99-21d9-4281-9930-bf9913c50e0b` preserved across all WP-0049 pre-exposure and post-freeze reviews)
- Execution environment: `Antigravity CLI (agy) on Windows; offline CPU verification on CPython 3.12.10 (4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a), CUDA_VISIBLE_DEVICES=-1, -B -s`
- Published by: `eld-rd-reviewer` (local commits only on owned branch; remote push and `INDEX.md`/`CURRENT.md` updates reserved for `eld-coordinator`)
- Timestamp: `2026-12-04T15:29:00Z`
- Repository / branch: `jackgumpe/eledgercare` · `review/wp-0049-fit-depth` (`w049-review`)
- Base revision: `424e295074ca149b2898b214366769f0444343a4` (parent base `f5087544066ebc8f7aeb327772b357ade29b065e`)
- Deliverable revision: `19ab68a073a60297c73107db089ac3a9059a959d` (reviewer evidence chain `aa61ce8a`..`19ab68a0`; reviewed author implementation `cfc96f2708319933650b8d706fca5f46c49d9408` / experimental r4 baseline `001e1aa32b1c4f53839359c95a403689a46dbecd`; reviewed coordinator public evidence `12e3670f05fdab03f3a3d0d420d5789cb8bfdbf8` and binding reconciliation `4c69e29c9d0c1181a8573e4570aa33540848e59a`)
- Previous report: None in WP-0049 (`WP-0049 / 001` is unavailable after two authenticated author CLI returns; no substitute is asserted and this report does not impersonate `/001`)
- Related or reviewed reports: `WP-0048 / 002` (`7c137d53bed195a93c92b14cb07fd6a6e8992c82`); `WP-0049 / 001` (reserved for `eld-owner-probe`, unavailable per `author-filing-attempts.json` at `12e3670f`); `WP-0049 / 003` (reserved for `eld-coordinator`)
- Status: `accepted` *(trial execution, custody, transport, and independent scientific scoring accepted as complete and valid; product release/promotion recommendation is **DO NOT PROMOTE**; assessment of any later-arriving author narrative reserved for a separate follow-up sequence)*
- Next owner: `eld-coordinator`

---

## Summary

This report records the independent non-author scientific disposition (`WP-0049 / 002`) on the completed WP-0049 native supervised-fit and targeted final-block decoder-depth pilot. All `36/36` preregistered primary held-out page-arm cells (`6` synthetic out-of-distribution layout families `F1..F6` x `2` checkpoints `{theta0-stock, fitted}` x `3` arms `{stock, duplicate, repeat}`) and all `6/6` separate first-page independent hardware recheck cells (`recheck-01-r5` on `F1`, excluded from the primary denominator) executed cleanly within packet ceilings (`118` measured / `119` maximum started native passes `<= 120`; `5,664.937 s` total outer supervised time `<= 14,400 s`; `18/18` read-only Q0 checkpoint objects and `3/3` native runtime sources verified unchanged post-execution).

**Author narrative absence vs. actual author implementation:** Per coordinator record `author-filing-attempts.json` (`12e3670f`, SHA-256 `4b3be9b7...`), two authenticated `claude-opus-5-5` session attempts (`7040bec2-b751-4fb1-8e5e-58f2ada35933`, `15:11:09Z` and `15:13:14Z`) failed with CLI subscription eligibility errors and produced no post-outcome `/001` narrative. No substitute `/001` is asserted, and this review does not impersonate `/001`. The actual Claude-authored implementation, protocol, fixtures, recovery infrastructure, and pre-execution research specifications (`001e1aa3` experimental core + `cfc96f27` additive recovery, all `15/15` files verified in `review/inputs/author-canonical`) remain attributable to `eld-owner-probe` (`claude-opus-5-5`) and are independently evaluated here against the realized 6-arm outcomes. Assessment of any post-outcome author narrative arriving subsequently is reserved for an accurately marked follow-up sequence.

**Scientific outcome and release disposition:**
1. **Implementation and controls succeeded:** Both `theta0-stock` and `fitted` achieved `100%` (`6/6` pages, `0` mismatches) bitwise stock-vs-duplicate parity (`F1_STOCK_DUPLICATE_PARITY`) across both the `6` cross-process pairs (`F1–F3`, Segment 0 stock vs Segment 1 depth) and the `6` same-process pairs (`F4–F6`, Segment 1), backed by verified development `G1–G4` and `D0–D7` (`8/8 True`) receipts and strictly positive selections (`min n_selected = 12`). Both repeat contrasts and the checkpoint-depth interaction `I_S` are receipt-supported and admissible, and `Delta_train_stock` is independently admissible (`6/6` same-process).
2. **Conventional LoRA fitting (`k=8`, `e66457db...`) regressed descriptively on OOD held-out layouts:** Under normative pre-frozen `scorer_v1_1`, unmodified `theta0-stock::stock` scored **`12/12 C`** (`0 X, 0 A, 0 Fl`), whereas `fitted::stock` scored **`8/12 C, 0 X, 2 A, 2 Fl`** (`Delta_train_stock = -4/12 = -0.3333`, zero newly wrong postings; whole-page drops on `F4` [1,536-token truncation] and `F5` [spatial ambiguity]; family-clustered exact sign-flip `p = 0.500`, LOFO `[-0.400, -0.200]`).
3. **Targeted layer-11 repeat (`depth.py`) was null on `theta0-stock` (`12/12 -> 12/12`, ceiling effect, `0` regressions) and showed a single-family exploratory recovery on `fitted` (`8/12 -> 10/12`, `Delta_rep_fitted = +2/12 = +0.1667`, `0` newly wrong):** Entirely driven by `F4` (`hp_752e3ad81e68`) escaping the 1,536-token runaway truncation (`FlFl -> CC`) at less than half the tokens/calls/wall time (`760` vs `1,536` tokens, `801` vs `1,615` calls, `88.60 s` vs `182.10 s`; free-running routes are explicitly **not equal-cost**). Leaving `F4` out yields LOFO `0.000`, family-clustered exact sign-flip `p = 1.000`, and `fitted::repeat` (`10/12`) still trails unmodified `theta0-stock::stock` (`12/12`) by `-2/12` (`F5: CC -> AA`).
4. **Release decision recommendation:** **DO NOT PROMOTE** either the `k=8` LoRA adapter (`e66457db...`) or the layer-11 repeat controller (`depth.py`) into production `ELedgerCare`. Neither surpassed unmodified `theta0-stock` (`12/12`) or established a statistically separated population gain on the fixed `m=6` stress design.

---

## Objective and acceptance criteria

Authorized under `docs/coordination/WP-0049/assignment.md` and `comparisons.md` (base `f5087544...`, reservation `424e2950...`):
- Test locally on the read-only pinned Baidu Unlimited OCR checkpoint (`04809669...`) and Q0 venv (`CPython 3.12.10`) whether (a) conventional supervised adapter fitting (`<= 16` train pages, `6` val pages, `<= 16` updates on disjoint layouts) improves literal printed-field decisions (`Reference`, `Amount`) at stock depth on `m=6` fresh custodian-authored OOD synthetic layout families (`N=12` assigned fields/arm), and (b) output-fed final-block repeat recovers more fields than it damages against stock and same-input duplicate controls with verifiable duplicate parity.
- Enforce strict custody separation (author never sees sealed truth/layouts/raw held-out transcripts; reviewer freezes held-out commitments, normative scorer, and multi-segment scoring path before opening; coordinator grants serial ordinary-user GPU leases within `120` native passes and `4 h` active time, keeping Q0 read-only and all customer/production code untouched).
- Preserve all primary observations, report exact 4x4 transitions, critical wrong transitions, family-clustered LOFO sensitivity, resource/memory/timing splits, workload divergence, and independent hardware recheck separately from the primary denominator.

---

## Change inventory

All `47` added files in the base-to-deliverable diff (`424e2950..19ab68a0`, `13` commits, all under `docs/reviews/WP-0049/`) were committed **prior** to this canonical `/002` report in strict chronological order on `review/wp-0049-fit-depth` (zero edits to author/coordinator areas, `INDEX.md`, `CURRENT.md`, or frozen scorers after freeze):

| Action | Exact path or external resource | What changed and why | Relevant symbols / commit |
|---|---|---|---|
| Added (`7` files) | `docs/reviews/WP-0049/{check_q0_static.py, interface-schema.md, protocol-and-statistics.md, readiness-criteria.md, scorer.py, sealed-commitments.json, test_scorer.py}` | Frozen blind 6-family commitments (`5ca343ef...`), truth digest (`0f925a0f...`), Q0 static guard, protocol/readiness gates, normative v1.0 scorer (`b420b69e...`) & tests | `aa61ce8a` |
| Added (`3` files) | `docs/reviews/WP-0049/{pre-run-checks.json, pre-run-review.md, verify_candidate_cpu.py}` | Independent pre-run readiness review and CPU verification of initial author candidate | `060f533c` |
| Added (`3` files) | `docs/reviews/WP-0049/{quota-partial-checks.json, quota-partial-review.md, verify_quota_partial_cpu.py}` | Independent readiness review of quota-partial candidate `233dec5d` | `64392b0c` |
| Added (`3` files) | `docs/reviews/WP-0049/{operational-r3-checks.json, operational-readiness.md, verify_operational_r3_cpu.py}` | Operational readiness verdict for candidate `c016e92c` + coordinator supervision `9b0fff96` | `890449e9` |
| Added (`4` files) | `docs/reviews/WP-0049/{scorer-v1_1-checks.json, scorer-v1_1-report.md, scorer_v1_1.py, test_scorer_v1_1.py}` | Separately versioned normative `scorer_v1_1.py` (`e5256619...`), `wp49-raw/1` adapter & tests | `c843bfd9` |
| Added (`3` files) | `docs/reviews/WP-0049/{smoke-diagnosis-checks.json, smoke-diagnosis.md, verify_smoke_diagnosis_cpu.py}` | Independent source/runtime diagnosis of `239/242` dev smoke replay and v1.1 transport audit | `a29a9dba` |
| Added (`5` files) | `docs/reviews/WP-0049/{audit_fit_validation.py, fit-validation-audit.json, fit-validation-audit.md, score_heldout_path.py, test_score_heldout_path.py}` | Dev `fit-01` validation audit (`e66457db...`) and frozen pre-held-out scoring path + tests | `1a17760b` |
| Added (`5` files) | `docs/reviews/WP-0049/{r4-pre-execution-review.md, r4-readiness-checks.json, score_heldout_path_r4.py, test_score_heldout_path_r4.py, verify_r4_candidate_cpu.py}` | Pre-execution review of r4 candidate `001e1aa3`, F3–F7 catalog, and frozen `score_heldout_path_r4.py` (`764c4376...`) + tests | `ed4a4998` |
| Added (`2` files) | `docs/reviews/WP-0049/{interruption-operational-assessment.md, verify_interruption_bounds_cpu.py}` | Pre-exposure independent Claim C `<= 8`-pass ceiling derivation and suffix-resume preconditions | `b09df02d` |
| Added (`3` files) | `docs/reviews/WP-0049/{recovery-readiness-checks.json, recovery-readiness-review.md, verify_recovery_cpu.py}` | Independent review of recovery candidate `cfc96f27` and coordinator supervision `73433c71` | `be538cec` |
| Added (`4` files) | `docs/reviews/WP-0049/{multiseg-scorer-checks.json, multiseg-scorer-freeze.md, score_heldout_path_multiseg.py, test_score_heldout_path_multiseg.py}` | Pre-opening NB-1 additive multi-segment audit/scoring wrapper (`7f137417...`) reconciled with `primary_score_input.py` (`a8ef25aa`), `24/24` CPU tests PASS | `5bfa493c` |
| Added (`3` files) | `docs/reviews/WP-0049/{audit_primary_blind_scoring.py, primary-blind-evaluation.md, primary-blind-score-safe.json}` | Offline post-freeze blind primary scoring + isolated `recheck` audit (`9919b684...`, `0` redaction leaks across `30` protected literals & `1,016` leaves) | `45fcb94e` |
| Added (`2` files) | `docs/reviews/WP-0049/{final-disposition-checks.json, verify_final_disposition_cpu.py}` | Exhaustive `recheck` (`1,020/1,020` selected-position keys), `compare_binding_rules.py` byte-exact rederivation (`a7331ea2...`), `X->X` SHA check, family-dependence audit (`6340b1bf...`) | `19ab68a0` |
| Added afterward (this report commit) | `docs/agent-reports/eld-rd-reviewer/WP-0049/002_2026-12-04_review_eld-rd-reviewer.md` | Canonical independent `/002` review committed last in its own commit (publication SHA reported in handoff message, not embedded) | Committed last |
| External private archive (out of Git) | `C:\Users\jackg\eLedgerCare-Speed\WP-0049\review\private-scores\*.json` | Immutable local score archives: `primary-multiseg-score.json` (`49664ca1...`), `primary-r4-direct-score.json` (`25aca203...`), `primary-author-cli-score.json` (`12fcec16...`), `primary-plus-recheck-multiseg-score.json` (`66fe80db...`). `sealed/` remained read-only and private. | Persisted locally outside Git |

---

## Decisions and rationale

### 1. Independent assessment of Claude's implementation (`001e1aa3` / `cfc96f27`) against realized 6-arm outcomes

All `15/15` files in `review/inputs/author-canonical` (`cfc96f27`) match their pinned manifest SHA-256s, with all `11/11` experimental/reading core files byte-identical to `001e1aa3` and `gate.py` differing only by `+25` bytes (`ledger=None`). Against the realized empirical record:
- **Engineering & experimental controls:** Claude's native inference wrapper (`native.py`), final-block layer-11 duplication/repeat controller (`depth.py`), BF16 sidecar (`sidecar.py`), receipt verification (`receipts.py`), and additive continuation harness (`continuation.py`) performed as designed on live RTX 5070 Ti hardware. Every pre-execution gate passed (`G1–G4` stock qualification `b3f43850...`, `D0–D7` dev depth qualification at `theta0-stock` `4b60ea15...` and `fitted` `014393cc...`), all `36/36` primary cells completed with zero missing/duplicate cells, all `12/12` `stock`-vs-`duplicate` pairs achieved exact bitwise equality (`raw_text_sha256`, `token_ids_sha256`, `n_tokens`, `status`, `finish_reason`, `dup_calls == stock_calls + dup_n_selected`), and `18/18` Q0 objects remained byte-identical post-execution (`cdd6fa37`, `cfe4c32b...`).
- **Scientific divergence from pre-execution hopes:** Despite clean engineering, the empirical 6-arm outcomes on the `m=6` fresh OOD families did **not** support conventional `k=8` LoRA fine-tuning or production promotion of layer-11 repeat. Unmodified `theta0-stock` already solved `12/12` assigned fields (`0` wrong, `0` abstentions, `0` failures). Conventional fitting degraded OOD performance to `8/12` (`F4` hit the `1,536`-token length cap; `F5` fell into spatial ambiguity `AA`). Layer-11 repeat on `fitted` recovered `F4` (`8/12 -> 10/12`), still leaving `fitted::repeat` `-2/12` below unmodified `theta0-stock`.

### 2. Primary six-arm results, per-family outcomes, and fixed-family vs. fieldwise uncertainty

All `6` preregistered arms completed (`36/36` actual, `0` unavailable, `m=6` independent families, `N=12` assigned fields/arm = `6 Reference + 6 Amount`). Under normative pre-frozen `scorer_v1_1.py` (exact match between `score_heldout_path_multiseg.py` `5bfa493c` and direct `score_heldout_path_r4.py` `ed4a4998` on `score-input.jsonl` `f2a9b78e...`):

| Arm | `C / X / A / Fl` | Exact (Pooled = Equal-Fam) | Ref / Amt `C` | Finish (`stop/len`) | Opaque Family Outcomes (`F1..F6`, Ref/Amt) |
|---|---:|---:|---|---|---|
| `theta0-stock::{stock, duplicate, repeat}` | **`12 / 0 / 0 / 0`** | **1.0000** | `6 / 6` | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:CC F6:CC` |
| `fitted::{stock, duplicate}` | **`8 / 0 / 2 / 2`** | **0.6667** | `4 / 4` | `5 / 1` | `F1:CC F2:CC F3:CC F4:FlFl F5:AA F6:CC` |
| `fitted::repeat` | **`10 / 0 / 2 / 0`** | **0.8333** | `5 / 5` | `6 / 0` | `F1:CC F2:CC F3:CC F4:CC F5:AA F6:CC` |

*(Opaque page mapping: `F1=hp_33b72c98812c`, `F2=hp_4a960e5b7a45`, `F3=hp_6f1914d59449` [Segment 0 stock / Segment 1 depth]; `F4=hp_752e3ad81e68`, `F5=hp_d411b32e79d9`, `F6=hp_f3d196a16e28` [all arms Segment 1].)*

**Complete paired contrasts & statistical discipline (distinguishing fixed-family descriptive variation from population uncertainty):**

| Contrast | Process Split (`same/cross`) | 4x4 Non-Zero (`a->b: n`) | `2x2` (`CC/rec/reg/nonC`) | `new X` / `X->X` | Net Exact (`N=12`) | Family Diffs (`F1..F6`) | LOFO `[min, max]` | Exact Sign-Flip `p` (`m=6`, min=`0.03125`) | Fieldwise McNemar `p` *(indep. violated)* |
|---|---|---|---|---|---:|---|---|---:|---:|
| `Delta_train_stock` (`t0::s -> fit::s`) | `6 / 0` (`3` S0, `3` S1) | `C->C:8, C->A:2, C->Fl:2` | `8 / 0 / 4 / 0` | `0 / 0` | **-0.3333** (`-4/12`) | `0,0,0,-1,-1,0` | `[-0.4, -0.2]` | `0.5000` | `0.1250` |
| `Delta_parity_frozen` (`t0::s -> t0::d`) | `3 / 3` | `C->C:12` | `12 / 0 / 0 / 0` | `0 / 0` | **0.0000** | `0,0,0,0,0,0` | `[0.0, 0.0]` | `1.0000` | `1.0000` |
| `Delta_parity_fitted` (`fit::s -> fit::d`) | `3 / 3` | `C->C:8, A->A:2, Fl->Fl:2` | `8 / 0 / 0 / 4` | `0 / 0` | **0.0000** | `0,0,0,0,0,0` | `[0.0, 0.0]` | `1.0000` | `1.0000` |
| `Delta_rep_frozen` (`t0::d -> t0::r`) | `6 / 0` (`6` S1) | `C->C:12` | `12 / 0 / 0 / 0` | `0 / 0` | **0.0000** | `0,0,0,0,0,0` | `[0.0, 0.0]` | `1.0000` | `1.0000` |
| `Delta_rep_fitted` (`fit::d -> fit::r`) | `6 / 0` (`6` S1) | `C->C:8, A->A:2, Fl->C:2` | `8 / 2 / 0 / 2` | `0 / 0` | **+0.1667** (`+2/12`) | `0,0,0,+1,0,0` | `[0.0, +0.2]` | `1.0000` | `0.5000` |
| `Delta_stock_to_rep_frozen` (`t0::s -> t0::r`) | `3 / 3` | `C->C:12` | `12 / 0 / 0 / 0` | `0 / 0` | **0.0000** | `0,0,0,0,0,0` | `[0.0, 0.0]` | `1.0000` | `1.0000` |
| `Delta_stock_to_rep_fitted` (`fit::s -> fit::r`) | `3 / 3` | `C->C:8, A->A:2, Fl->C:2` | `8 / 2 / 0 / 2` | `0 / 0` | **+0.1667** (`+2/12`) | `0,0,0,+1,0,0` | `[0.0, +0.2]` | `1.0000` | `0.5000` |
| `frozen_stock_to_fitted_repeat` (`t0::s -> fit::r`) | `3 / 3` | `C->C:10, C->A:2` | `10 / 0 / 2 / 0` | `0 / 0` | **-0.1667** (`-2/12`) | `0,0,0,0,-1,0` | `[-0.2, 0.0]` | `1.0000` | `0.5000` |
| `I_S` `(fit_r-fit_d)-(t0_r-t0_d)` | `6 / 0` (`6` S1) | — | — | — | **+0.1667** | `0,0,0,+1,0,0` | `[0.0, +0.2]` | `1.0000` | — |

- **Fixed-family descriptive contrasts vs. population uncertainty:** The `6` held-out families are a deliberately authored finite OOD stress design, not an i.i.d. sample from customer documents. Therefore, the observed deltas and leave-one-family-out (LOFO) ranges measure **fixed-cohort descriptive sensitivity** across these `6` families (e.g., `Delta_rep_fitted` drops to `0.000` when `F4` is omitted), **not** population confidence intervals or deployment guarantees.
- **Why fieldwise McNemar is non-governing:** Fieldwise McNemar (`N=12`) assumes independent paired trials, which is structurally violated because `Reference` and `Amount` share each page/family (`m=6` clusters). Intra-family dependence is directly witnessed on the realized outcomes (`intra_family_dependence_witnessed = true` in `final-disposition-checks.json`): **100% of non-zero transitions across every contrast occurred as whole-page paired shifts** (`F4` truncated both fields together to `FlFl` and recovered both together to `CC`; `F5` abstained both fields together to `AA`). Family-clustered exact `2^6 = 64` sign-flip tests govern uncertainty across the 6 families (`min attainable two-sided p = 0.03125`; observed `p = 0.500` for `Delta_train_stock`, `p = 1.000` for `Delta_rep_fitted`, `I_S`, and `frozen_stock_to_fitted_repeat`).

### 3. Independent rederivation of paired binding-rule sensitivity (`4c69e29c`) and the 7 discrepancies

Executed coordinator's `compare_binding_rules.py` (`97aa2834...`) directly against `primary-blind-score-safe.json` (`9919b684...`) to a fresh scratch file (`verify_final_disposition_cpu.py` Part C):
- **Byte-for-byte reconciliation:** The fresh output matched `binding-reconciliation.json` (`4c69e29c`) **byte-for-byte** (SHA-256 `a7331ea25cc8a5072f21b3eb11f0987d5bc49dd1e3ecce052bd7b4d6002b95bb`, `exact_byte_for_byte_match = true`, `json_object_equal = true`), and all `8` author-rule transition tables matched our direct offline execution of `r4-author/cli.py` (`primary-author-cli-score.json` `12fcec16...`).
- **Offline structural audit of the 7 frozen discrepancies (`65/72` agreements, `7/72` discrepancies, `0` duplicated-bind clashes):** Every one of the `7` discrepancies (`4` on `F4 Amount`: `theta0-stock` `stock`/`dup`/`rep` + `fitted::repeat`; `3` on `F5 Reference`: `fitted` `stock`/`dup`/`rep`) has `1` label block, `1` valid right neighbor, and `1` valid below neighbor:
  - On `F4 Amount` (`4` cells), pre-frozen `scorer_v1_1` bound cleanly via `block_spatial_below` (`unique_structural_bind -> C`), whereas author `scorer.py` v2 `B2` unconditionally picked the same-row right neighbor (`-> X`).
  - On `F5 Reference` (`3` cells under `fitted`), pre-frozen `scorer_v1_1` refused to guess between competing spatial neighbors (`ambiguous_spatial_pair -> A`), whereas author `scorer.py` v2 `B2` picked the right neighbor (`-> X`).
- **Resolution of `compare_binding_rules.py`'s `X -> X` blindspot:** Because `compare_binding_rules.py` operates strictly on redacted codes, it cannot observe whether an `X -> X` transition changed its wrong bound literal. Our offline SHA-256 audit of author's extracted values proved **`0` wrong-to-wrong literal changes occurred on held-out** (`f4_amount` bound identical value SHA `c4c99633...` across all `4` cells; `f5_reference` bound identical value SHA `2b1712b7...` across all `3` `fitted` arms).
- **Sensitivity consequence & limits:** Under preregistered normative `scorer_v1_1` (which governs), `Delta_rep_fitted` satisfies the exploratory cohort rule (`+2/12`, `0` newly wrong, valid controls). Under author `scorer.py` v2, `Delta_rep_fitted` loses `observed_positive_net_and_zero_newly_wrong` (`+1/12`, `1` newly wrong `Fl -> X`) solely because author `B2` mis-binds `F4 Amount`. Neither binding rule alters the core scientific or release disposition: `fitted::repeat` still trails unmodified `theta0-stock::stock` by `-2/12` under both rules (`10/12` vs `12/12` under `v1.1`; `9/12` vs `11/12` under author `v2`), and `compare_binding_rules.py` itself does not compute family-clustered sign-flip p-values or distinguish fixed-family LOFO from population intervals.

### 4. Exhaustive direct verification of separate first-page hardware recheck (`blind-recheck`)

Verified `review/inputs/blind-recheck` (`recheck-01-r5`, frozen publicly at `9bd5b68b`, `raw.jsonl` `05e5a988...`, `recheck-freeze.json` `c588dbc6...`, `worker.json` `81a58f39...`, `supervisor.json` `54ae9ddf...`) directly against `hp_33b72c98812c` (`F1`) primary originals and the original 36-cell `primary-schedule.json` (`verify_final_disposition_cpu.py` Part B; `counts_in_primary_estimate = false`, zero statistical units added):
- **Schedule & freeze alignment:** `recheck/plan.json` binds exact `page = hp_33b72c98812c` (`primary_order[0][0]`), exact 6-arm `F1` schedule, `prior_plan` `d32cd7fb...`, and `prior_freeze` `f95ef0a6...`; `recheck-freeze.json` matches `9bd5b68b` byte-for-byte (`7` lines = `1` warmup + `6` `RC` cells).
- **Exact degree of repeatability:**
  - **`6/6` arms bitwise identical** to frozen primary originals (Segment 0 for `stock`, Segment 1 for `duplicate`/`repeat`) across every deterministic top-level key (`raw_text_sha256`, `token_ids_sha256`, `n_tokens` [`529` on `theta0`, `589` on `fitted`], `status="ok"`, `finish_reason="stop"`, `final_block_calls`, `checkpoint_sha256`, `image_sha256`, `error=null`) and both reviewer `v1.1` (`CC`) and author `v2` (`CC`, `why=B4`) parsed decisions.
  - **`1,020 / 1,020` selected-position key matches across all `60` selected positions** (`15/15` on each of `theta0::duplicate`, `theta0::repeat`, `fitted::duplicate`, `fitted::repeat` across all `17` keys: `pos`, `token_in`, `h0`, `h1`, `q`, `k`, `raw0`, `raw1`, `branch0`, `branch0_valid`, `branch_equal`, `committed`, `committed_len_delta`, `deciding`, `alias_restored`, `rollback`, `error`) plus `17/17` deterministic `depth` keys including `committed_state_sha256`.
  - **`3/3` excluded `T2-p0` warmups bitwise identical** across Segment 0, Segment 1, and Recheck (`170` tokens, `ok`, `stop`).
  - **Missed keys / deterministic divergences:** **`0` missing keys, `0` extra keys, `0` deterministic divergences.** Only expected run-scoped / timing keys differed (`phase`, `label`, `call_index`, `schedule_position`, `wall_s`, `image_open_s`, `native_prefill_s`, `native_time_s`, `bookkeeping_s`, `peak_allocated_bytes`, `peak_reserved_bytes`).
- **Distinct startup/clock windows and measured timings:**
  - Segment 0 (`predict-01-r4`): `2026-12-04T13:29:16.183Z`–`13:36:05.255Z`, outer `409.078 s`, inner `elapsed_s = null`, `cold_load_s = null` (externally interrupted).
  - Segment 1 (`predict-resume-01-r5`): outer `14:14:32.233Z`–`14:55:04.503Z` (`2,432.265 s`), inner `14:14:33.503Z`–`14:55:02.244Z` (`2,428.735 s`), worker `active_s = 2,426.359 s`, `cold_load_s = 13.2315 s`, warmup `40.2345 s`, WDDM peak `9,589 / 6,409 MiB`.
  - Recheck (`recheck-01-r5`): outer `14:55:32.804Z`–`15:03:22.994Z` (`470.188 s`), inner `14:55:34.150Z`–`15:03:21.322Z` (`467.172 s`), worker `active_s = 464.875 s`, `cold_load_s = 12.4445 s`, warmup `39.7107 s`, WDDM peak `9,247 / 6,751 MiB`.
  - Per-arm `F1` wall deltas (`recheck - primary`): `theta0::stock` `+6.38 s` (`63.56` vs `57.17`), `theta0::dup` `+2.91 s` (`64.24` vs `61.33`), `theta0::rep` `+2.64 s` (`64.12` vs `61.48`), `fitted::stock` `+8.01 s` (`71.58` vs `63.57`), `fitted::dup` `+2.88 s` (`68.87` vs `65.99`), `fitted::rep` `-0.14 s` (`68.93` vs `69.07`).
  - **Epistemic boundary:** Proves exact 3-process reproducibility on `F1` (`hp_33b72c98812c`) only; does not prove bitwise counterfactual equivalence for un-rechecked pages `F2–F6`.

### 5. Realized budgets, free-running workload divergence, and read-vs-post boundary

- **Realized packet budget (`67e7094a`):** `73` dev passes (`2+9+41+2+10+9`, `2,353.406 s` outer) + `7` flushed / `<= 8` Claim C passes on `predict-01` (`409.078 s` outer; preserved fallback `37`) + `31` passes on `predict-resume-01` (`2,432.265 s` outer) + `7` passes on `recheck-01` (`470.188 s` outer) = **`118` measured / `119` max started passes `<= 120`** and **`5,664.937 s <= 14,400 s`**. PyTorch max `peak_allocated = 6.8056 GiB`, max `peak_reserved = 6.9727 GiB` (`6.3201 GiB` post-load); outer WDDM sampled whole-device peak `9,042` / `9,589` / `9,247 MiB` across the three blind runs (`9,989 MiB` packet peak during `fit-01-r3`).
- **Free-running workload divergence (NOT equal-cost):** While `12/12` `stock`-vs-`duplicate` pairs matched exact `dup_calls == stock_calls + dup_n_selected` (2x layer-11 calls per selected position), `8/12` pairs witnessed bitwise trajectory divergence between `repeat` and `duplicate`, and `1/12` (`F4` `hp_752e3ad81e68` `fitted`) had major unmatched total workload (`repeat`: `760` tok / `801` calls / `40` sel / `88.60 s` vs `duplicate`: `1,536` tok / `1,615` calls / `78` sel / `182.10 s`, `-776` tok, `-814` calls, `-93.50 s`). Total free-running cost is therefore explicitly unmatched.
- **Read-vs-post & product boundary:** All metrics measure whole-literal extraction and structural binding of printed `Reference` and `Amount` on `6` synthetic OOD templates; no downstream ledger posting rules, accounting inference, or physical customer/product documents were tested.

---

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
|---|---|---|---|
| Frozen NB-1 multi-segment scoring: `python -B -s docs\reviews\WP-0049\score_heldout_path_multiseg.py --commitments sealed-commitments.json --input-dir sealed\input --truth sealed\truth.json --assembly assembled.jsonl --schedule primary-schedule.json --freeze predict-complete-freeze.json --transport-script primary_score_input.py ...` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `5bfa493c` | `COMMITMENTS_VERIFIED (6 pages)`, `SCORED_MULTISEG`, `all_segments_provenance_verified=true`, `transport_reconciled=true`, `36` H rows, `2` warmups, `1` event | Private archive `49664ca1...`; SAFE summary `primary-blind-score-safe.json` (`9919b684...`) |
| Direct frozen r4 scoring on `score-input.jsonl`: `python -B -s docs\reviews\WP-0049\score_heldout_path_r4.py --commitments ... --predictions score-input.jsonl --phase heldout --label H ...` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `ed4a4998` | `COMMITMENTS_VERIFIED`, `SCORED`, `receipt_supported_parity={fitted:true, theta0-stock:true}`, `score` block 100% numerically identical to `multiseg` | Private archive `25aca203...`; `primary-blind-score-safe.json` |
| Isolated `recheck` scoring + primary invariance: `score_heldout_path_multiseg.py ... --recheck-predictions blind-recheck\raw.jsonl --recheck-freeze recheck-freeze.json --recheck-worker-json worker.json --recheck-supervisor-json supervisor.json` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `5bfa493c` | `SCORED_MULTISEG`, `recheck_evaluated=true`, primary pooled `score` bitwise unchanged, `counts_in_primary_estimate=false` | Private archive `66fe80db...`; `primary-blind-score-safe.json` |
| Author `r4-author/cli.py` + `scorer.py` v2 offline execution under reviewer custody + redaction audit: `python -B -s docs\reviews\WP-0049\audit_primary_blind_scoring.py` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `45fcb94e` | `65/72` agreements, `7/72` `B2` discrepancies; automated redaction scan: `30` literals, `1,016` string leaves, `0` leaks | Private archive `12fcec16...`; `primary-blind-score-safe.json` (`9919b684...`) |
| Exhaustive `/002` verification (`author-canonical` pins, `12e3670f`/`4c69e29c` git match, `recheck` `1,020/1,020` selected-position keys, `compare_binding_rules.py` byte-exact match, `X->X` SHA check, family-dependence audit): `python -B -s docs\reviews\WP-0049\verify_final_disposition_cpu.py` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `19ab68a0` | `all_parts_pass=true` (`part_a=true`, `part_b=true [1020/1020]`, `part_c=true [exact_bytes=true, X_to_X_changed=false]`, `part_d=true`, `0` redaction leaks) | `docs/reviews/WP-0049/final-disposition-checks.json` (`6340b1bf...`) |
| Frozen scorer regression suite: `python -B -s -m unittest discover -s docs\reviews\WP-0049 -p "test_score_*.py"` | Windows CPython `3.12.10`, `CUDA_VISIBLE_DEVICES=-1`, `5bfa493c` | `Ran 24 tests — OK` (all `v1.1`, `r4`, and `multiseg` unit/CLI controls PASS) | `multiseg-scorer-checks.json` (`31942641...`) |

**Checks not run and why:** No GPU/model execution, training rerun, or native inference was run by `eld-rd-reviewer` (prohibited by role separation and unnecessary once predictions were frozen); no remote `git push` or `INDEX.md`/`CURRENT.md` edit was executed (prohibited by instruction and coordinator ownership).

---

## Review map

- **Author canonical implementation (`cfc96f27`, experimental core `001e1aa3`):** `review/inputs/author-canonical/docs/research/WP-0049/{native.py, depth.py, sidecar.py, gate.py, continuation.py, receipts.py, scorer.py, cli.py, protocol.json, README.md}` (`15/15` verified in `final-disposition-checks.json`).
- **Coordinator public evidence (`12e3670f`, `4c69e29c`, `11a0fb0f`, `9bd5b68b`, `cdd6fa37`, `67e7094a`):** `review/inputs/final-empirical-receipts/docs/coordination/WP-0049/{assignment.md, comparisons.md, author-filing-attempts.json, predict-complete-freeze.json, recheck-freeze.json, primary-transport-receipt.json, compare_binding_rules.py, binding-reconciliation.json, compute-inventory.json, post-execution-integrity.json}`.
- **Reviewer frozen scorers & safe evidence (`aa61ce8a`..`19ab68a0`, diff `424e2950..19ab68a0`):**
  - `docs/reviews/WP-0049/{scorer.py, scorer_v1_1.py, score_heldout_path.py, score_heldout_path_r4.py, score_heldout_path_multiseg.py}`
  - `docs/reviews/WP-0049/{primary-blind-evaluation.md, primary-blind-score-safe.json}` (`45fcb94e`)
  - `docs/reviews/WP-0049/{verify_final_disposition_cpu.py, final-disposition-checks.json}` (`19ab68a0`)

---

## Risks, disagreements, and unfinished work

1. **Post-scoring local debug display incident (custody disclosure):** After all frozen score archives (`49664ca1...`, `25aca203...`, `12fcec16...`, `66fe80db...`) and the initial `primary-blind-score-safe.json` had already been generated strictly offline, a one-off local terminal script inspecting `scorer_v1_1` binding mechanism names on the 7 discrepancy cells omitted `"extracted"` from its key-exclusion tuple, momentarily displaying one extracted field literal from `F4 Amount` in local terminal output. **Containment and impact:** zero sealed truth files, zero pixels/layouts/geometries, zero raw OCR transcripts, and zero other fields were displayed; nothing was shared with the author; zero scorers were modified or tuned; no second opening occurred; and automated strict redaction verification confirms `0` protected literals and `0` currency amounts in every committed artifact and this report.
2. **Absent `/001` post-outcome author narrative:** Unavailable after two authenticated Claude Code subscription attempts (`author-filing-attempts.json`, `12e3670f`). Any subsequently arriving author narrative requires an accurately marked follow-up sequence rather than retroactive editing of this immutable `/002`.
3. **Unresolved Segment 0 & process-boundary unknowns:** Killed Segment 0 (`predict-01-r4`) permanently lacks inner `worker.json`, `supervisor.json`, `cold_load_s`, and per-process postflight telemetry (external post-stop `18/18` Q0 hashes verify disk immutability, not per-process terminal telemetry), and its triggering concurrent WDDM client remains unknown (later `msedgewebview2.exe` PID `25424` was created `+2.733 s` after stop). Although `recheck-01-r5` verified `100%` 3-process bitwise repeatability on `F1`, the earlier dev cold-smoke `239/242` mismatch remains unexplained in root cause and un-rechecked pages `F2–F6` have no third-process replica.
4. **Binding-rule sensitivity & small fixed cohort (`m=6`):** `7/72` cell-fields differ between pre-frozen `scorer_v1_1` and author `scorer.py` v2 (`B2`), flipping the exploratory cohort pass flag on `Delta_rep_fitted` (`True` vs `False`). Even under the governing `scorer_v1_1`, `m=6` provides insufficient statistical power for population generalization (`sign-flip p = 0.500` on `Delta_train_stock`, `p = 1.000` on `Delta_rep_fitted`).

---

## Handoff

- **Release decision recommendation:** **ACCEPT** WP-0049 empirical execution and scientific accounting as complete and valid; **DO NOT PROMOTE** either the `k=8` LoRA adapter (`e66457db...`) or the layer-11 repeat controller (`depth.py`) into production `ELedgerCare`. Retain unmodified `theta0-stock` as the baseline for any future separately authorized R&D packet.
- **Next owner:** `eld-coordinator`
- **Next action:** Publish canonical `WP-0049 / 003` verification/closing disposition, update `INDEX.md` and `CURRENT.md` with the deliverable SHA (`19ab68a073a60297c73107db089ac3a9059a959d`) and this report's publication SHA (reported in the handoff message below), and route any future author narrative follow-up under a separate reserved sequence if `/001` ever becomes available.
- **Branch & paths:** `review/wp-0049-fit-depth` · deliverable revision `19ab68a073a60297c73107db089ac3a9059a959d` · canonical report `docs/agent-reports/eld-rd-reviewer/WP-0049/002_2026-12-04_review_eld-rd-reviewer.md`.
- **Publication receipt:** Local-only commit on `review/wp-0049-fit-depth`; remote push and remote object confirmation are pending (no push performed by reviewer per instruction).
