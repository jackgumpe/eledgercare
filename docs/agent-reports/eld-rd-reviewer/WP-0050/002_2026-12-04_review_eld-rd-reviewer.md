# WP-0050 / 002: Independent non-author review of located reading, termination, ownership, and 8-arm recheck

- Report path: `docs/agent-reports/eld-rd-reviewer/WP-0050/002_2026-12-04_review_eld-rd-reviewer.md`
- Sequence reservation: `INDEX.md` WP-0050 reservation `ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0`
- Category: review
- Author / agent ID: `eld-rd-reviewer`
- Actual model / effort: Gemini 4 Neon (`gemini-4-neon-xhigh`, extra-high effort requested; actual internal effort setting not exposed beyond CLI request); local Antigravity CLI session `60f9463a-2a09-4ba6-8408-5d683b4e1924` (same independent non-author session across custody freeze, readiness review, primary scoring, and this closing review; recorded in `docs/coordination/WP-0050/dispatch.json` at `f9f6935a6cb597653a8312c7150664907730c3b6`)
- Execution environment: Local Antigravity CLI on Windows (`powershell`); offline CPU only (`CUDA_VISIBLE_DEVICES=-1`) using read-only Q0 venv CPython `3.12.10` (`-B -s`). Zero GPU or model calls were run by the reviewer.
- Published by: `eld-coordinator` publishes this unchanged commit on `review/wp-0050-located-fields`.
- Timestamp: `2026-12-04T21:11:54Z`
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0050-located-fields`, worktree `w050-review`
- Base revision: `597c007f9d54a3dbd41a45d6426b8838542a39fa`
- Deliverable revision: `77c917189ef2c539a8d53737186277a07a6f323c` (`docs/reviews/WP-0050` tree `0e51f6deb1b1e6c5b0d9f18cb21a29e3218d1f18`; committed prior to this report)
  - Prior immutable reviewer freezes on this branch:
    - First independent scorer and sealed cohort custody freeze: `5e9272788d20163b94c542e9ededb5c71be5ade3`
    - Pre-execution readiness review: `bde7c08164252c6d6c1fe2650993b84846711d95`
    - Primary dual-route scoring and recheck choice: `f031236ac40b608f82ba5c92728f294d70d67080`
- Previous report: none in this packet.
- Related or reviewed reports:
  - Author canonical research report: `WP-0050 / 001` (`eld-owner-probe`, `dc06a8f4bec71627dbbb91aa87fc8765783be202`, [001_2026-12-04_research_eld-owner-probe.md](../../eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md))
  - Reviewed author deliverables: native candidate `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` (`docs/research/WP-0050` tree `64f03f4f219524352b3779336a6fc75a9350bbe4`, pinned WP-0049 tree `03fbf11e38ef471aac60760420768cee4a45ba40`); pre-outcome readiness response `94be6b90c0a139ede870922a3f8229e00cbcb1ac`
  - Inspected coordinator evidence cuts: primary freeze `cc1395bebf0fe049e74a407676206d24d2b86503`; final public evidence cut `f9f6935a6cb597653a8312c7150664907730c3b6`
  - Coordinator integration report: `WP-0050 / 003` (`eld-coordinator`, pending)
- Status: accepted
- Next owner: `eld-coordinator` (publish unchanged branch commits and issue `WP-0050 / 003`)

---

## Summary

This is an independent non-author review and empirical verification by `eld-rd-reviewer` (zero authorship in production code, native candidate `6ad9c0d1...`, or coordinator execution scripts; independent owner of the sealed six-family synthetic cohort and frozen `wp50_scorer.py`).

**Substantive disposition: ACCEPTED (scientific record verified on these six synthetic designs; do NOT adopt step-8 fitted adapter or frozen output-fed final-block repeat as accuracy treatments; narrow technical qualifications retained).**

1. **Full primary and 8-arm recheck integrity verified directly on immutable private originals:**
   - All `54/54` delivered files at coordinator cut `f9f6935a...`, all `8/8` author files at `dc06a8f4...`, all `12/12` prior reviewer files at `f031236a...`, clean `w050-native` at `6ad9c0d1...`, private sealed oracle proofs (`227/227` regions, `0` overlaps, `0` undeclared text ink pixels, opaque freeze `67e4982e...`, canonical result `c0bb7bfc...`), locked primary stream `primary.jsonl` (`2c254c45...`, `1,450,822` bytes, exact `6` excluded warm-ups + `48` primary rows), and separate recheck stream `recheck-01/unit/raw.jsonl` (`5e20b118...`, `115,183` bytes, `1` warm-up + `8` `RC` rows on `p50_2e29a8fac1e4`) matched byte-for-byte.
   - Resource accounting matches `resource-return.json` identically across all `9` serial leases: `81/84` charged starts (including the conservatively charged `9`-start zero-call failure on `primary-02`), `72` completed native rows (`9` qualification, `54` primary, `9` recheck), `3,603.983 / 14,400 s` outer wall time, and identical pre/post runtime fingerprints (`cfe4c32b...`).
2. **Unmodified `0/48` dispatch retained + second independent metadata-only primary recomputation confirmed 100% equivalent:**
   - Re-running unmodified Turn 1 `wp50_scorer.py` (`bfac60fd...`) deterministically reproduces its original `0/48` primary / `48` `qual_depth` / `6` `warmup` partition (`7979c072...`) caused by the pre-opening label heuristic (`label == "P"`).
   - Selecting the `48` primary and `6` warm-up rows strictly from pre-frozen schedule metadata (`admission-freeze.json` + `primary-freeze.json`, reproducing coordinator `verify_partition.py` / `phase-partition-check.json` verbatim) and evaluating them directly via **unchanged frozen `wp50_scorer.py` field and summary functions** (zero modification to `classify_record_role` or any scoring equation) yields **100% exact equality** with both Turn 3 reconciled scores (`f031236a...`) and coordinator `paired-field-audit.json` (`f9f6935a...`).
3. **Decisive primary empirical results (`m = 6` synthetic families, `N = 12` assigned fields, `227` marked items/arm):**
   - **Control parity and completeness:** `12/12` `(unit, checkpoint)` three-way parity controls passed (`stock == observe == duplicate`, non-vacuous selections `126` on `theta0-stock` and `267` on `fitted`, `0` rollbacks, exact physical call increments). Both mechanistic `duplicate -> repeat` contrasts are admissible. All `48/48` primary arms stopped cleanly (`0` caps, `0` errors, `0` halts; cap-prefix denominator is `0/48`). Under `native-draw` (`S = 999`), `227/227` marked items were covered with `0` omitted (`44/227` single-cell exact on `theta0-stock`, `45/227` single-cell exact and `6` single-cell wrong on `fitted`, remainder merged/ambiguous).
   - **Original `theta0-stock` baseline:** `12/12` (`100%`) end-to-end exact (`v1_1`, `v1_0`, and author `v2`), all `12/12` emitted inside merged containers (`10` HTML tables + `2` inline label+value blocks -> `12/12` `C_UNION`, `0/12` `C_CELL`, `0` wrong-emission opportunities).
   - **Depth repeat (`duplicate -> repeat`):** `0/12` recovered, `0/12` damaged, `0/12` strict local wrong-to-exact corrections, `0/12` wrong-owner transitions across all scorers and transforms. On `theta0-stock`, `6/6` pages were bit-identical (`0` tokens changed, `+126` extra final-block calls). On `fitted`, `3/6` pages differed (`U1`: `2` tokens, `U4`: `4` tokens, `U6`: `1` token; `length_change = 0` on `6/6`), and **all `7` differing tokens across `5` changed blocks were normalized `0..999` box-coordinate integer shifts of L1 magnitude `1–2` units (NOT input raster pixels; `1` unit equals `W/999` or `H/999` pixels) with `0` body-text characters changed**.
   - **`U6::Amount` inline glyph observation vs. single-cell provenance (`fitted`):** On `U6`, `fitted::duplicate` introduced a real `1`-character glyph insertion error (`len 9 -> 10`, Levenshtein `1`, not matching any other truth item) inside a `2`-item inline label+value block (`union_same_field_label_and_value`). Under governing single-cell provenance, this block is `merged_multi_item` (`X_UNION_OR_UNKNOWN`), so the strict single-cell wrong-emission opportunity denominator is `0/12` everywhere; under author anchored sensitivity, it is `1/12` real inline glyph error (`wrong (glyph)`), and `fitted::repeat` left it **unchanged (`both_wrong_unchanged_literal`, `0/1` repaired)** despite executing `50` consecutive repeat steps (`k = 735..784`) directly across `Reference` (block `30`) and `Amount` (block `31`).
   - **`theta0-stock` vs. `fitted` (`stock -> stock` and `theta0-stock -> fitted::repeat`):** Governing end-to-end exactness (`v1_1` & `v1_0`, `0/96` disagreements) dropped from `12/12` to `11/12` (`net = -1/12`, `LOFO [-0.10, 0.00]`, McNemar `p = 1.0`, sign-flip `p = 1.0`, `1/6` new-wrong families, 95% CP upper `0.582`), while single-cell non-target `content` misreads on `U6` rose `0 -> 6`. `fitted` reduced HTML tables `11 -> 3`, turning `U4` into `2/12` single-cell `C_CELL`/`L_EXACT` (`+2/12` provenance shift, `0` misread corrections) and triggering author-binder `D6` distractor routing (`9/12` in author `v2`) and `D2a` table-flattening artifacts (`+2` spurious `corrected_misread_unique` in author `located.py`).
4. **Independent 8-arm recheck (`recheck-01`, `p50_2e29a8fac1e4` / `U1`, Priority `4`, `primary_denominator_increment = 0`):**
   - Verified directly across all three independent engines (`wp50_scorer.compare_recheck_8arms`, author `located.py compare-recheck`, and coordinator `verify_recheck.py` == committed `recheck-comparison.json`): **all `8/8` arms reproduced bit-for-bit** on `token_ids`, `raw_text`, termination, `model_forward_calls`, `final_block_calls`, `v1_1`/`v1_0`/`v2` located & extraction codes, all `17` page items, and all `6/6` controller arms' full `14` selected records and `committed_state_sha256` — including exact cross-process reproduction of the `2`-token `fitted::duplicate` vs `fitted::repeat` normalized `0..999` coordinate shift at token positions `[190, 196]` on block `7` (`content`, L1 delta `= 2` normalized units, `0` body-text chars changed).
5. **Audit of author canonical report `WP-0050 / 001` (`dc06a8f4...`):**
   - No scientific overclaims or empirical fabrications were found; all core findings, defect disclosures, scope restrictions, and arm recommendations agree with independent verification. Six narrow technical qualifications/clarifications are recorded in Section 4.4 (none altering the scientific conclusion).

---

## Objective and acceptance criteria

Authorized scope is bounded by `docs/coordination/WP-0050/assignment.md`, `comparisons.md`, and `evidence-rules.md` (`f9f6935a...`):
1. Independently construct and seal `6` fresh synthetic one-page families (`2` per predeclared stratum, `N = 12` target fields `Reference`/`Amount`, `227` declared printed-text items) with pixel-grounded differential proofs and blind GPU inputs (`5e927278...`).
2. Perform non-author pre-execution readiness verification of author candidate `6ad9c0d1...` and coordinator supervisor `e361bcf0...` on offline CPU (`bde7c081...`).
3. Score all `48` frozen primary page-arm rows (`6` pages x `2` checkpoints x `4` arms, excluding `6` warm-ups) under both frozen scorer routes (`wp50_scorer.py` and `located.py`), verify three-way control parity (`stock == observe == duplicate`), preserve unmodified first outputs, and select one opaque recheck page under the immutable `P1 -> P2 -> P3 -> P4` rule (`f031236a...`).
4. Independently recompute primary scores via a second metadata-only schedule-driven route, verify the separate 8-arm recheck (`recheck-01`) directly against immutable primary originals without expanding primary denominators (`primary_denominator_increment = 0`), audit author report `WP-0050 / 001` (`dc06a8f4...`) and coordinator cut `f9f6935a...`, commit safe verification evidence first (`77c91718...`), and file canonical review `WP-0050 / 002`.
5. Maintain strict isolation: zero GPU/model execution by reviewer, zero raw text/images/literals/coordinates/family names/seeds in provider context or Git, zero writes to `INDEX.md`, `CURRENT.md`, WP-0049, author, or coordination files.

---

## Change inventory

Base `597c007f9d54a3dbd41a45d6426b8838542a39fa` to final deliverable `77c917189ef2c539a8d53737186277a07a6f323c` (all files strictly under `docs/reviews/WP-0050/`):

| Action | Exact path or external resource | Commit | What changed and why | Relevant symbols / hashes |
| --- | --- | --- | --- | --- |
| Added | [docs/reviews/WP-0050/oracle_verifier.py](../../../reviews/WP-0050/oracle_verifier.py) | `5e927278` | Independent differential raster/crop/ink-mask oracle verifier | `verify_cohort`, `verify_page_raster` (`a7419c2a...`) |
| Added | [docs/reviews/WP-0050/wp50_scorer.py](../../../reviews/WP-0050/wp50_scorer.py) | `5e927278` | Frozen independent located-field scorer, parity gate, recheck selector, redaction auditor | `evaluate_page_arm`, `verify_checkpoint_three_way_parity`, `select_recheck_page`, `compare_recheck_8arms`, `audit_no_secret_leaks` (`bfac60fd...`) |
| Added | [docs/reviews/WP-0050/test_wp50_controls.py](../../../reviews/WP-0050/test_wp50_controls.py) | `5e927278` | 14 preregistered SAFE CPU negative and adversarial controls | `TestOracleVerifierAdversarial`, `TestPreregisteredNegativeControls`, `TestScoringParityRecheckAndRedaction` (`4f603c37...`) |
| Added | [docs/reviews/WP-0050/sealed-commitments.json](../../../reviews/WP-0050/sealed-commitments.json) | `5e927278` | Public opaque cohort hashes, counts, and oracle proof summary | `opaque_freeze_sha256: 67e4982e...` (`5c387f84...`) |
| Added | [docs/reviews/WP-0050/preregistration-and-math.md](../../../reviews/WP-0050/preregistration-and-math.md) | `5e927278` | Preregistered geometry, provenance, finite math, decision table, and falsifiers | `b24bbecc...` |
| Added | [docs/reviews/WP-0050/verify_readiness_cpu.py](../../../reviews/WP-0050/verify_readiness_cpu.py) | `bde7c081` | Isolated offline CPU readiness verification and D1–D7 / E1–E6 reproducers | `run_adversarial_discrepancy_and_edge_checks`, `qualify_real_parsing_on_exposed_dev` (`814fc9d9...`) |
| Added | [docs/reviews/WP-0050/readiness-cpu-checks.json](../../../reviews/WP-0050/readiness-cpu-checks.json) | `bde7c081` | Leak-audited safe readiness CPU evidence | `7ee8adc6...` |
| Added | [docs/reviews/WP-0050/readiness.md](../../../reviews/WP-0050/readiness.md) | `bde7c081` | Pre-execution readiness clearances, D1–D7 register, and phase gates | `bd56f6cb...` |
| Added | [docs/reviews/WP-0050/score_primary_wp50.py](../../../reviews/WP-0050/score_primary_wp50.py) | `f031236a` | Offline dual-route primary scoring harness (preserves unmodified `0/48` + runs reconciled `48/48` & author routes) | `run_unmodified_frozen_reviewer_cli`, `run_reconciled_reviewer_route`, `run_frozen_author_route` (`f3526005...`) |
| Added | [docs/reviews/WP-0050/primary-scored-bundle.json](../../../reviews/WP-0050/primary-scored-bundle.json) | `f031236a` | Leak-audited public projections of both scorer routes, `227`-item breakdowns, contrasts, and private hashes | `df051954...` |
| Added | [docs/reviews/WP-0050/recheck-choice.json](../../../reviews/WP-0050/recheck-choice.json) | `f031236a` | Verifiable opaque recheck selection (`p50_2e29a8fac1e4`, Priority `4`) with per-family flags | `a0c348df...` (Git LF) / `c304ddac...` (disk CRLF) |
| Added | [docs/reviews/WP-0050/primary-scoring-summary.md](../../../reviews/WP-0050/primary-scoring-summary.md) | `f031236a` | Public-safe primary tables, `duplicate -> repeat` analysis, and dissent resolution | `d92182ea...` |
| Added | [docs/reviews/WP-0050/verify_recheck_and_close_wp50.py](../../../reviews/WP-0050/verify_recheck_and_close_wp50.py) | `77c91718` | Second metadata-only primary recomputation, 3-engine 8-arm recheck verification, and `f9f6935a`/`dc06a8f4` integrity audit | `recompute_primary_via_second_metadata_schedule_route`, `verify_8arm_recheck_all_routes` (`1e849347...`) |
| Added | [docs/reviews/WP-0050/recheck-and-close-evidence.json](../../../reviews/WP-0050/recheck-and-close-evidence.json) | `77c91718` | Leak-audited closing verification evidence (`586` non-hash leaves, `0` leaks) | `d698a5da...` |
| Added (separate report commit) | `docs/agent-reports/eld-rd-reviewer/WP-0050/002_2026-12-04_review_eld-rd-reviewer.md` | This report commit | Canonical non-author closing review `WP-0050 / 002` | Committed separately after deliverable `77c91718...` |
| External (private, outside Git) | `%USERPROFILE%/eLedgerCare-Speed/WP-0050/sealed/` | Persistent | Sealed blind inputs (`pages.json` + 6 PNGs), private `truth.json`, `bg/*.png`, `item-proofs.json`, `private-seed.json`, `generate_cohort.py`, audit overlays | Re-verified untouched; zero raw content committed |
| External (private, outside Git) | `%USERPROFILE%/eLedgerCare-Speed/WP-0050/review/primary-scoring/` and `final-verification/` | Persistent | Private detailed scorer outputs (`rev_*`, `auth_*`) and `auth_recheck_compare.json` | Exact SHA-256 digests recorded in public evidence JSONs |

No edits were made to `INDEX.md`, `CURRENT.md`, `docs/research/`, `docs/coordination/`, `docs/reviews/WP-0049/`, or any file outside this packet.

---

## Independent verification findings and mathematical reconciliation

### 4.1 Unmodified `0/48` dispatch retention & second metadata-only primary recomputation
- **Retained pre-opening first run:** Unmodified Turn 1 `wp50_scorer.py` (`5e927278...`, SHA-256 `bfac60fd...`) exited `0` on `primary.jsonl` (`2c254c45...`) with `primary_page_arms_recorded = 0 / 48`, `preserved_warmups_count = 6`, and `preserved_non_primary_counts = {"qual_depth": 48}` (safe output SHA-256 `7979c072...`, reproduced identically at `77c91718...`). This occurred solely because `classify_record_role` inherited WP-0049's `label in ("P", "O", "D", "R", "Dfixed", "Q") -> "qual_depth"` heuristic before Turn 1 author `w50.py` (`phase = "wp50-primary"`, `label = "P"`) was revealed.
- **Post-opening adaptation and independent second-route verification:** The 1-line phase-first role adapter in `score_primary_wp50.py` (`f031236a...`) was identified post-opening. To eliminate any reliance on monkey-patching `classify_record_role`, `verify_recheck_and_close_wp50.py` (`77c91718...`) executed a **second independent metadata-only schedule-driven route**:
  1. Partitioned `primary.jsonl` into `6` exact `9`-row segments verified against `primary-freeze.json` per-segment `raw_sha256` and `admission-freeze.json` `ordered_conditions` (`i == 0` -> `warmup` on `T2-p0`; `i in 1..8` -> exact `page_id`, `image_sha256`, `checkpoint`, `arm`, `schedule_position`, `phase == "wp50-primary"`, `label == "P"`, `warm == True`), yielding `6` warm-ups and `48` primary rows and reproducing coordinator `verify_partition.py` / `phase-partition-check.json` verbatim.
  2. Directly invoked ONLY unchanged frozen `wp50_scorer.py` functions (`evaluate_page_arm`, `summarize_single_arm`, `verify_checkpoint_three_way_parity`, `summarize_paired_contrast`, `select_recheck_page`) on those `48` rows.
  3. **Exact equivalence proved:** Every arm summary (`second_route_arms_sha256: fbf36bdb...`), three-way parity object (`89286692...`), paired contrast (`b6efecc6...`), and recheck selection (`433a5273...`) matched `f031236a:primary-scored-bundle.json` **100% bit-for-bit** AND matched coordinator `paired-field-audit.json` (`f9f6935a...`) on all `8/8` conditions. Re-running frozen author `located.py` (`6ad9c0d1...`) likewise matched Turn 3 private/public/recheck hashes bit-for-bit on both `native-draw` and `letterbox`.

### 4.2 Primary empirical outcomes, denominators, coordinate units & `U6::Amount` provenance
Full per-unit (`U1..U6`), per-arm, and role-stratified tables are published in [primary-scoring-summary.md](../../../reviews/WP-0050/primary-scoring-summary.md) and [primary-scored-bundle.json](../../../reviews/WP-0050/primary-scored-bundle.json). Key verified totals (`m = 6` pages, `N = 12` fields, `227` marked text items/arm; `0/48` caps so cap-prefix denominator is `0`):

| Checkpoint / Arm | Stops (`/6`) | Parity Admissible | Marked Items (`geo1 / ex1 / wr1 / mrg / amb / om`, ND `/227`) | Governing `v1_1` & `v1_0` (`C / X / A / Fl`) | Governing E2E Provenance (`/12`) | Author `v2` (`C / X / A`) & ND Located (`ex / wr`) | Warm Wall s (`sum`) / Tokens / Final Calls |
| --- | :---: | :---: | :---: | :---: | --- | --- | --- |
| `theta0-stock::stock` | `6/6` | Baseline | `44 / 44 / 0 / 173 / 10 / 0` | `12 / 0 / 0 / 0` | `12` `C_UNION` (`10` tbl, `2` lbl+val) | `12 / 0 / 0`; `8 / 4` (`4` `D2a`) | `313.59 s` / `2,797` / `2,803` (src) |
| `theta0-stock::observe` | `6/6` | Control | `44 / 44 / 0 / 173 / 10 / 0` | `12 / 0 / 0 / 0` | `12` `C_UNION` | `12 / 0 / 0`; `8 / 4` | `313.86 s` / `2,797` / `2,803` (`126` sel) |
| `theta0-stock::duplicate` | `6/6` | Control | `44 / 44 / 0 / 173 / 10 / 0` | `12 / 0 / 0 / 0` | `12` `C_UNION` | `12 / 0 / 0`; `8 / 4` | `317.43 s` / `2,797` / `2,929` (`+126`) |
| `theta0-stock::repeat` | `6/6` | **Yes** | `44 / 44 / 0 / 173 / 10 / 0` | `12 / 0 / 0 / 0` | `12` `C_UNION` | `12 / 0 / 0`; `8 / 4` | `316.97 s` / `2,797` / `2,929` (`+0` vs dup) |
| `fitted::stock` | `6/6` | Baseline | `51 / 45 / 6 / 176 / 0 / 0` | `11 / 1 / 0 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION` | `9 / 3 / 0` (`2` `D6`); `9 / 3` (`2` `D2a`, `1` `glyph`) | `318.93 s` / `2,854` / `2,860` (src) |
| `fitted::observe` | `6/6` | Control | `51 / 45 / 6 / 176 / 0 / 0` | `11 / 1 / 0 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION` | `9 / 3 / 0`; `9 / 3` | `320.13 s` / `2,854` / `2,860` (`267` sel) |
| `fitted::duplicate` | `6/6` | Control | `51 / 45 / 6 / 176 / 0 / 0` | `11 / 1 / 0 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION` | `9 / 3 / 0`; `9 / 3` | `322.64 s` / `2,854` / `3,127` (`+267`) |
| `fitted::repeat` | `6/6` | **Yes** | `51 / 45 / 6 / 176 / 0 / 0` | `11 / 1 / 0 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION` | `9 / 3 / 0`; `9 / 3` | `323.10 s` / `2,854` / `3,127` (`+0` vs dup) |

**Three critical technical distinctions preserved explicitly:**
1. **Normalized `0..999` box units vs. input raster pixels:** All `7` differing tokens between `fitted::duplicate` and `fitted::repeat` (`U1`: `2` tokens at `[190, 196]` on block `7`; `U4`: `4` tokens starting at `k = 107` across blocks `5, 7, 17`; `U6`: `1` token at `k = 774` on block `32`) altered only normalized native `0..999` bounding-box coordinate integers by L1 magnitude `1–2` units with `0` body-text characters changed. Under the `native-draw` mapping `x = u * W / 999`, `y = v * H / 999`, a `1`-unit change in native coordinates equals `W/999` or `H/999` source pixels (not `1` input raster pixel). (Note: one table cell in `f031236a:primary-scoring-summary.md` Section 4.2 loosely wrote `"1-2 px box jitter"` while Section 1 and Section 4.2 text correctly wrote `"1-2 unit"`; this review corrects that phrasing explicitly to **normalized native `0..999` integer units**.)
2. **`U6::Amount` inline glyph observation vs. single-cell provenance:** On `U6` (`fitted`), `Amount` sits inside a `2`-item inline label+value block (`union_same_field_label_and_value`). Under governing single-cell geometry (`wp50_scorer.py`), its located status is `merged_multi_item` and end-to-end outcome is `X_UNION_OR_UNKNOWN`, leaving `0/12` comparable single-cell wrong-emission opportunities across all contrasts. Under author anchored sensitivity (`located.py`), it is a real `1`-character glyph insertion (`wrong (glyph)`, `len 9 -> 10`, Levenshtein `1`, not matching any other truth item), present identically in both `fitted::duplicate` and `fitted::repeat` (`both_wrong_unchanged_literal`, `0/1` repaired) despite `50` active `field-v1` repeat steps (`k = 735..784`) spanning blocks `30` (`Reference`) and `31` (`Amount`).
3. **Coordinate registration (`native-draw` vs. `letterbox`) and syntax (`D4b`):** `native-draw` covered `227/227` (`100%`) items on all `48` rows (`0` omitted, `0` unaligned, `0` spurious blocks), whereas `letterbox` collapsed to `197/227` (`theta0`) and `168/227` (`fitted`, `59` omitted in reviewer; `U3` `5/31`), empirically supporting stretched `0..999` coordinates on these six designs. Standard `<BLOCK>type[x0,y0,x1,y1]<FORK>` accounted for `760/760` blocks (`0/48` `<BBOX>` or `<|det|>` tags -> `D4b` moot).

### 4.3 Independent 8-arm recheck verification (`recheck-01`, `p50_2e29a8fac1e4` / `U1`)
Executed on `recheck-01/unit/raw.jsonl` (`5e20b118...`, `115,183` bytes; cold load `11.2862 s`; excluded `T2-p0` warm-up `37.7259 s`, `170` tokens; `primary_denominator_increment = 0`):

| Arm (`U1`: `p50_2e29a8fac1e4`) | Tokens (`prim / rc`) | Final Calls (`prim / rc`) | `token_ids` & `raw_text` Equal | Selected Records & `committed_sha` Equal | Rev `v1_1`/`v1_0` & `17` Items Equal | Auth `located` Codes Equal | Coord `recheck-comparison` Match | Warm Wall (`prim -> rc`, delta s) |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `theta0-stock::stock` | `209 / 209` | `210 / 210` | `true` | N/A | `true` (`C_UNION` x2) | `true` | `true` | `24.77 -> 23.28` (`-1.50`) |
| `theta0-stock::observe` | `209 / 209` | `210 / 210` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `24.92 -> 23.32` (`-1.60`) |
| `theta0-stock::duplicate` | `209 / 209` | `224 / 224` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `25.02 -> 23.99` (`-1.03`) |
| `theta0-stock::repeat` | `209 / 209` | `224 / 224` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `25.44 -> 23.57` (`-1.87`) |
| `fitted::stock` | `209 / 209` | `210 / 210` | `true` | N/A | `true` (`C_UNION` x2) | `true` | `true` | `24.52 -> 23.24` (`-1.28`) |
| `fitted::observe` | `209 / 209` | `210 / 210` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `25.53 -> 23.47` (`-2.06`) |
| `fitted::duplicate` | `209 / 209` | `224 / 224` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `24.15 -> 23.72` (`-0.43`) |
| `fitted::repeat` | `209 / 209` | `224 / 224` | `true` | `true` (`14/14`) | `true` (`C_UNION` x2) | `true` | `true` | `23.94 -> 23.37` (`-0.57`) |

- **Standalone recheck parity:** Passed for both `theta0-stock` and `fitted` (`audit_traces` + `wp50_scorer`).
- **Deterministic cross-process reproduction of box-coordinate drift:** The `2`-token `fitted::duplicate` vs `fitted::repeat` difference on `U1` reproduced bit-for-bit at exact token positions `[190, 196]` on block `7` (`content`, L1 delta `= 2` normalized `0..999` units, `body_text_changed = false`).
- **Cross-process timing noise:** All `8` recheck arms ran `0.43–2.06 s` faster than in `primary-01` despite identical tokens and calls, proving that sub-second paired `repeat - duplicate` wall deltas (`-0.74` to `+0.42 s` on `theta0`, `-1.47` to `+1.93 s` on `fitted`) lie inside ordinary cross-process WDDM host variance.

### 4.4 Audit of author canonical report `WP-0050 / 001` (`dc06a8f4...`)
Inspection of [001_2026-12-04_research_eld-owner-probe.md](../../eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md) (`3b86971a...`) confirms that **all core numeric tables, token/call totals, parity statements, defect disclosures (`D1–D7`, raster heuristic), scope restrictions, and arm recommendations are accurate and free of overclaims**. Six narrow qualifications are recorded for completeness:
1. **Direct recheck raw-stream verification:** Author `/001` (§5) inferred identical recheck scores conditionally from coordinator `recheck-comparison.json` (having appropriately no access to fresh raw text). This review directly verified `recheck-01/unit/raw.jsonl` against private `truth.json` under `wp50_scorer`, `located.py compare-recheck`, and `verify_recheck.py`, confirming exact 8/8 equivalence.
2. **Whole-page literal-completeness wording on `fitted` (§1, line 117):** `/001` reproduces coordinator `paired-field-audit.json`'s mutually exclusive partition (`"5/6; on the remaining page at least one observed literal is wrong"`). To prevent misreading, note explicitly that **`6/6` fitted pages contain unresolved merged items (`176/227` across all 6 pages)**; `U6` has `24` merged items *plus* `6` observed single-cell wrong content items (`+1` inline `Amount` glyph error).
3. **Finite-sample uncertainty bounds (§3, line 156):** `/001` reports `LOFO [-0.10, 0.00]`, McNemar `p = 1.0`, and `1/6` new-wrong families, omitting the exact Clopper-Pearson 95% upper bounds (`0.582` on `1/6` new-wrong families for `theta0 -> fitted`; `0.393` on `0/6` for `duplicate -> repeat`) and Hoeffding 95% half-width (`1.1089` at `m = 6`), which underscore how wide finite-sample uncertainty remains.
4. **Metadata-only score recomputation vs. role-partition check (§6, line 226):** `/001` cites coordinator `phase-partition-check.json` (which verified the 48/6 role partition without evaluating fields). This review (`77c91718...`) completes the actual end-to-end metadata-only score recomputation into unchanged frozen `wp50_scorer` field functions, proving 100% equivalence.
5. **Line-ending digest note on `recheck-choice.json` (§6, `D7`):** Coordinator `recheck-choice.json` recorded `reviewer_original_choice_sha256: c304ddac...` (the Windows CRLF working-tree bytes), whereas `git show f031236a:docs/reviews/WP-0050/recheck-choice.json` hashes to `a0c348df...` (Git LF-normalized bytes). Both represent identical JSON content and identical `page_id = p50_2e29a8fac1e4`.
6. **Execution/provenance disclosures:** `D1` (`runner.py:156` resume crash) remains unrepaired on `6ad9c0d1...` (harmless here because no resume ran); author's private dryrun plan digest `48196fbe...` (§Verification) was outside delivered inputs (distinct from verified coordinator plan `acf2aca7...`); and author CPU runs omitted `CUDA_VISIBLE_DEVICES=-1` (fully covered by reviewer's isolated CPU re-executions with `CUDA_VISIBLE_DEVICES=-1`).

---

## Decisions and rationale

- **Disposition:** **ACCEPT** the WP-0050 empirical record and `WP-0050 / 001` scientific conclusions with the six narrow technical qualifications in Section 4.4.
- **Frozen arm conclusions (scoped strictly to these six synthetic designs):**
  1. **Original `theta0-stock` (unhooked) remains the reference baseline:** `6/6` clean stops, `12/12` governing end-to-end exact, `0` single-cell content misreads, lowest physical call count (`2,803`) and warm wall sum (`313.59 s`).
  2. **Reject adoption of the step-8 fitted adapter:** Regressed governing end-to-end accuracy (`12/12 -> 11/12`, `1` real glyph error on `U6::Amount`), introduced `6` single-cell non-target content misreads on `U6`, increased tokens (`2,797 -> 2,854`), and gained `+2` `C_CELL` on `U4` solely through serialization change (not misread repair).
  3. **Reject frozen output-fed final-block repeat as an accuracy treatment:** Over `393` verified non-vacuous selected positions (`126` at `theta0`, `267` at `fitted`), it altered `0` text characters, failed to repair the single observed inline glyph error across `50` consecutive selected steps on `U6`, and added `+4.50%` (`theta0`) and `+9.34%` (`fitted`) physical final-block calls.
- **No retroactive metric fitting:** Frozen `wp50_scorer.py` (`5e927278...`) and `located.py` (`6ad9c0d1...`) remain byte-immutable; all defects (`0/48` pre-opening role dispatch, `D1–D7`, raster heuristic) are preserved as originally observed.

---

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `$env:CUDA_VISIBLE_DEVICES='-1'; <Q0 venv python> -B -s docs/reviews/WP-0050/verify_recheck_and_close_wp50.py` | Q0 CPython `3.12.10` (`-B -s`), `w050-review` -> `77c91718`, `w050-native` `6ad9c0d1`, `f9f6935a`, `dc06a8f4` | Exit `0`; `54/54` coord & `8/8` author files exact; `227/227` oracle proofs (`c0bb7bfc...`); unmodified `0/48` preserved (`7979c072...`); second schedule-driven route 100% identical to `f031236a` & `paired-field-audit.json` & `phase-partition-check.json`; author rerun hashes exact; 8-arm recheck 100% identical across `wp50_scorer`, `located.py`, and `verify_recheck.py`; `81/84` starts & `3,603.983 s` exact; `0` leaks (`586` leaves) | [recheck-and-close-evidence.json](../../../reviews/WP-0050/recheck-and-close-evidence.json) |
| `$env:CUDA_VISIBLE_DEVICES='-1'; <Q0 venv python> -B -s -m unittest discover -s docs/reviews/WP-0050 -p "test_*.py"` | Q0 CPython `3.12.10`, `w050-review` (`5e927278` tests unchanged) | Exit `0`; `Ran 14 tests in 0.895s — OK` | [test_wp50_controls.py](../../../reviews/WP-0050/test_wp50_controls.py) |
| Earlier isolated readiness & primary scoring suites (preserved unchanged) | Q0 CPython `3.12.10`, `bde7c081` & `f031236a` | Author `16/16` tests OK (`0.866 s`), `located.py selftest` `13/13`, `runner.py verify` OK (`acf2aca7...`), exposed dev parsing `179/179` boxes, `48/48` dual-route scoring (`18,325` leaves, `0` leaks) | [readiness-cpu-checks.json](../../../reviews/WP-0050/readiness-cpu-checks.json), [primary-scored-bundle.json](../../../reviews/WP-0050/primary-scored-bundle.json) |
| Pre-commit leak audit on `verify_recheck_and_close_wp50.py`, `recheck-and-close-evidence.json`, and this `/002` report | Q0 CPython `3.12.10`, `w050-review` | `0` target values, `0` family names, `0` `master_seed_hex` hits, `0` currency symbols | Local verification before commit |

**Checks not run and why:**
- No GPU or native model runs by the reviewer (forbidden by role separation; all hardware execution belonged exclusively to `eld-coordinator` under serialized sole leases).
- Author private `author/dryrun/` and `author/scratch/` files were not inspected (outside delivered public/review scope; all claims verified independently on committed sources and raw streams).

---

## Review map

- Reviewer public deliverables (`git diff 597c007f9d54a3dbd41a45d6426b8838542a39fa 77c917189ef2c539a8d53737186277a07a6f323c -- docs/reviews/WP-0050`):
  - Turn 1 freeze (`5e927278`): [preregistration-and-math.md](../../../reviews/WP-0050/preregistration-and-math.md), [oracle_verifier.py](../../../reviews/WP-0050/oracle_verifier.py), [wp50_scorer.py](../../../reviews/WP-0050/wp50_scorer.py), [test_wp50_controls.py](../../../reviews/WP-0050/test_wp50_controls.py), [sealed-commitments.json](../../../reviews/WP-0050/sealed-commitments.json)
  - Turn 2 readiness (`bde7c081`): [readiness.md](../../../reviews/WP-0050/readiness.md), [verify_readiness_cpu.py](../../../reviews/WP-0050/verify_readiness_cpu.py), [readiness-cpu-checks.json](../../../reviews/WP-0050/readiness-cpu-checks.json)
  - Turn 3 primary scoring (`f031236a`): [primary-scoring-summary.md](../../../reviews/WP-0050/primary-scoring-summary.md), [primary-scored-bundle.json](../../../reviews/WP-0050/primary-scored-bundle.json), [recheck-choice.json](../../../reviews/WP-0050/recheck-choice.json), [score_primary_wp50.py](../../../reviews/WP-0050/score_primary_wp50.py)
  - Turn 4 closing verification (`77c91718`): [verify_recheck_and_close_wp50.py](../../../reviews/WP-0050/verify_recheck_and_close_wp50.py), [recheck-and-close-evidence.json](../../../reviews/WP-0050/recheck-and-close-evidence.json)
- Reviewed author report & candidate (`6ad9c0d1`, `94be6b90`, `dc06a8f4`): [001_2026-12-04_research_eld-owner-probe.md](../../eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md), [runner.py](../../../research/WP-0050/runner.py), [located.py](../../../research/WP-0050/located.py), [w50.py](../../../research/WP-0050/w50.py), [readiness-response.md](../../../research/WP-0050/readiness-response.md)
- Coordinator public evidence (`f9f6935a`, under `docs/coordination/WP-0050/`): [primary-freeze.json](../../../coordination/WP-0050/primary-freeze.json), [native-parity.json](../../../coordination/WP-0050/native-parity.json), [native-costs.json](../../../coordination/WP-0050/native-costs.json), [paired-field-audit.json](../../../coordination/WP-0050/paired-field-audit.json), [phase-partition-check.json](../../../coordination/WP-0050/phase-partition-check.json), [recheck-choice.json](../../../coordination/WP-0050/recheck-choice.json), [recheck-comparison.json](../../../coordination/WP-0050/recheck-comparison.json), [raster-reconciliation.json](../../../coordination/WP-0050/raster-reconciliation.json), [zero-start-recovery.json](../../../coordination/WP-0050/zero-start-recovery.json), [resource-return.json](../../../coordination/WP-0050/resource-return.json)

---

## Risks, disagreements, and unfinished work

- **Permanent unobservable scope boundaries (distinct from native results on these six synthetic designs):**
  1. **No external / real-world data:** Zero camera/scanner captures, zero customer documents, zero human double-keying, and zero population or production accuracy/speed uplift are measured or implied (`m = 6` synthetic families, `N = 12` target fields).
  2. **Baseline ceiling / near-zero correction opportunity:** `theta0-stock` scored `12/12` (`0` wrong emissions) and `fitted` had `0/12` strict single-cell wrong emissions (`1/12` inline-block glyph error on `U6::Amount`). Thus WP-0050 observes `0/1` repair on one inline glyph error and `0/0` on strict single-cell errors, rather than ruling out repeat efficacy on an opportunity-enriched error cohort.
  3. **Merged-container literal completeness:** `173/227` (`theta0`) and `176/227` (`fitted`) marked items were emitted inside multi-item blocks/tables (`+10` ambiguous overlapping content items on `U6` `theta0`); per-item literal completeness inside those merged containers remains unverified by strict single-cell alignment.
  4. **Mechanistic cause of `fitted::repeat` box jitter:** Reproducible cross-process `1–2` normalized-unit box shifts on `U1` (`[190, 196]`), `U4`, and `U6` demonstrate downstream sensitivity to altered committed layer-11 states at earlier selected positions, without identifying an internal mechanism or generalizing across aspect ratios.
  5. **Undocumented combined background digest format:** Coordinator `raster-reconciliation.json` static audit closed the background-glyph caveat; individual ordered `bg/*.png` SHA-256 hashes are published in `primary-scored-bundle.json`, while the exact serialization rule behind coordinator's combined `7d0bfcb2...` digest remains undocumented.
- **Unrepaired non-exercised author defect:** `D1` (`runner.py:156` `AttributeError` on `--resume-of`) remains unrepaired on `6ad9c0d1...` and must be patched at a fresh reviewed revision before any future packet reuses `--resume-of`.
- **No unresolved escalation:** Author and reviewer agree on governing rules, numeric outcomes, recheck equivalence, and negative recommendations on the frozen arms.

---

## Handoff

- **Next owner:** `eld-coordinator`
- **Next action:** Publish unchanged local branch commits on `review/wp-0050-located-fields`, file coordinator integration report `WP-0050 / 003`, and update `INDEX.md` / `CURRENT.md`.
- **Branch / worktree:** `review/wp-0050-located-fields` (`w050-review`)
- **Final verification deliverable SHA (committed first):** `77c917189ef2c539a8d53737186277a07a6f323c` (prior reviewer freezes: `5e9272788d20163b94c542e9ededb5c71be5ade3`, `bde7c08164252c6d6c1fe2650993b84846711d95`, `f031236ac40b608f82ba5c92728f294d70d67080`)
- **Canonical report path:** `docs/agent-reports/eld-rd-reviewer/WP-0050/002_2026-12-04_review_eld-rd-reviewer.md` (committed separately after `77c91718...`; report publication SHA provided in the handoff message and omitted from this file)
- **Publication receipt:** Local-only commit pending coordinator push and remote verification (`eld-rd-reviewer` does not push).
