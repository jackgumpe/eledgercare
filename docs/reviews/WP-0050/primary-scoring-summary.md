# WP-0050 Independent Primary Scoring, Dual-Route Reconciliation & Recheck Choice

- **Role / Custodian:** `eld-rd-reviewer` (independent non-author; Gemini 4 Neon, extra-high effort requested; local Antigravity CLI session `60f9463a-2a09-4ba6-8408-5d683b4e1924`)
- **Branch / Worktree:** `review/wp-0050-located-fields` (`w050-review`)
- **Pinned Revisions & Inputs Verified Byte-for-Byte:**
  - Base: `597c007f9d54a3dbd41a45d6426b8838542a39fa`; Reservation: `ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0`
  - Frozen Reviewer First Source & Custody: `5e9272788d20163b94c542e9ededb5c71be5ade3` (`wp50_scorer.py` SHA-256 `bfac60fdd0b5887bcda08a8aa9a867c22fdbca03ef176c3b9a7738e1a6cdfcac`, `oracle_verifier.py` SHA-256 `a7419c2af3becf2cd0bd08a44cefe0ba4a639dfc624d83a9982339b8958d5b87`)
  - Reviewer Readiness Review: `bde7c08164252c6d6c1fe2650993b84846711d95`
  - Frozen Native Author Candidate: `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` (`docs/research/WP-0050` tree `64f03f4f219524352b3779336a6fc75a9350bbe4`, immutable `docs/research/WP-0049` tree `03fbf11e38ef471aac60760420768cee4a45ba40`, `located.py` SHA-256 `52d10df8de64b5afee98573aef4fd5aa086ea17d999ee0dc108df356d6a2addb`)
  - Author Pre-Outcome Readiness Response: `94be6b90c0a139ede870922a3f8229e00cbcb1ac` (`7/7` delivered files match Git blobs; all `6/6` code/README files unchanged from `6ad9c0d1...`)
  - Immutable Public Primary Freeze: `cc1395bebf0fe049e74a407676206d24d2b86503` (`44/44` delivered files match Git blobs; `primary-freeze.json` SHA-256 `19b0c41e5e6b68abe06b8392cd961681cc849dc60326b3c0bdf4c3b5434bd64b`)
  - Frozen Private Primary Stream: `review/inputs/primary-locked/primary.jsonl` (`1,450,822` bytes, SHA-256 `2c254c454a75b88460bac8294ad9adbfd51e17b57d91c42b28606ec397dbff3c`; exact `6` excluded warm-ups + `48` primary page-arms; all `6/6` 9-row per-segment SHA-256s exact; `0` integrity errors; `0` train rows)
- **Mode & Hard Boundaries:** Strictly offline CPU (`CUDA_VISIBLE_DEVICES=-1`); zero GPU execution; no altered primary sources or predictions; no canonical `/002` report until recheck completes; zero source literals, raw OCR strings, coordinates, family names, or secret descriptions in context or Git.
- **Public Machine-Readable Deliverables:**
  - Executable offline scoring harness: [score_primary_wp50.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/score_primary_wp50.py)
  - Full safe scored bundle & both route projections: [primary-scored-bundle.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/primary-scored-bundle.json) (`18,325` non-hash string leaves audited, `0` leaks)
  - Verifiable recheck choice artifact: [recheck-choice.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/recheck-choice.json) (`478` non-hash string leaves audited, `0` leaks)

---

## 1. Executive Decisive Findings

1. **All 12 `(unit, checkpoint)` three-way parity controls passed 100% (`stock == observe == duplicate`, non-vacuous selections on every page, `0` rollbacks, `6/6` clean stops on all 8 arms).** Both `theta0-stock` (`126` selected positions) and `fitted` (`267` selected positions) mechanistic `duplicate -> repeat` contrasts are **100% admissible** (`repeat_efficacy_admissible = True`).
2. **Null efficacy of output-fed final-block repeat (`duplicate -> repeat`) on both checkpoints (`0/12` recovered, `0/12` damaged, `0/12` strict local corrections, `0/12` wrong-owner transitions across ALL scorers and transforms):**
   - **`theta0-stock` (`duplicate -> repeat`):** Exact bit-for-bit token identity on `6/6` pages (`0` tokens changed anywhere). Baseline `theta0-stock::stock` already achieves **`12/12` (`100%`) end-to-end exact** (`wp49_v1_1`, `wp49_v1_0`, `author v2`) with `0` wrong-emission opportunities, all `12/12` emitted inside merged containers (`10` HTML tables, `2` inline label+value blocks -> `12/12` `C_UNION`, `0/12` `C_CELL`).
   - **`fitted` (`duplicate -> repeat`):** Diverged on `3/6` pages (`U1`: `2` tokens, `U4`: `4` tokens, `U6`: `1` token; `length_change = 0` on all `6/6` pages). Redacted structural inspection shows **all `7` differing tokens across all `5` changed blocks were pure `1–2` unit bounding-box integer jitter (`box_norm_l1_delta in {1, 2}`, `body_text_changed = false`, `body_char_len_delta = 0`)**. Zero text characters changed anywhere on any page. Crucially, on `U6::Amount` (`fitted`), `field-v1` executed `50` consecutive repeat steps (`k = 735..784`) directly across `Reference` (block `30`) and `Amount` (block `31`), where `fitted::duplicate` had a real `1`-character glyph insertion error (`len 9 -> 10`, `lev_dist = 1`, `is_other_truth_item = False`) inside an inline label+value block (`union_same_field_label_and_value`). **`fitted::repeat` failed to repair that real glyph error (`both_wrong_unchanged_literal`)**, altering only a `1`-unit coordinate token at `k = 774` on the following `content` block (`32`).
3. **Original `theta0-stock` vs `fitted` checkpoint comparison (`stock -> stock` and `theta0-stock -> fitted::repeat`):**
   - **Governing end-to-end accuracy (`wp49_v1_1` & `wp49_v1_0`, `0/96` disagreements):** Drops from **`12/12` (`100%`)** on `theta0-stock` to **`11/12` (`91.7%`, `1` critical wrong `X` on `U6::Amount`)** on `fitted` (`net = -1/12`, `LOFO [-0.10, 0.00]`, `McNemar p = 1.0`, `sign-flip p = 1.0`, `1/6` new-wrong families, 95% CP upper `0.582`), while also adding `6` single-cell non-target `content` misreads on `U6` (`single_cell_wrong`: `0 -> 6`).
   - **Serialization / single-cell shift:** `fitted` reduced HTML tables from `11` to `3` across the 6 pages, converting `U4` (`Reference` & `Amount`) from a vertical HTML table (`C_UNION`) to isolated single-cell blocks (`2/12` `L_EXACT` / `C_CELL`, `+2/12` single-cell provenance gain with `0` misread corrections).
4. **Live empirical confirmation of readiness warnings `D2a` and `D6`, plus resolution of coordinate convention (`S = 999` vs `letterbox`):**
   - **`D2a` fired on `U1` & `U4` (`theta0-stock`):** Author `located.py` flattened 100%-correct vertical HTML tables and scored all `4` fields as `wrong (other_item)`, then fabricated **`corrected_misread_unique = 2`** on `U4` (`theta0 -> fitted`) purely from table-to-block re-serialization. Governing `wp50_scorer.py` scored `0` misread corrections.
   - **`D6` fired on `U4` (`fitted`):** Governing `v1_1` and `v1_0` bound both clean single-cell fields below (`2/2` `C_CELL`), whereas Author `v2` jumped horizontally across the card gutter to distractors (`2/2` `X`, `region = distractor`), lowering Author `v2` `fitted` accuracy to `9/12` (`-3/12` instead of `-1/12`).
   - **Coordinate registration empirically resolved:** Under `native-draw` (`S = 999`), all `227/227` (`100%`) declared items are covered (`0` omitted, `0` unaligned, `0` spurious blocks); under `letterbox` (`1024`), coverage collapses to `197/227` (`theta0`) and `168/227` (`fitted`, `U3` drops from `31/31` to `5/31`), confirming the unmodified model outputs stretched `0..999` coordinates.
5. **Unanimous Recheck Selection (`docs/reviews/WP-0050/recheck-choice.json`):** Governing `wp50_scorer.py`, Author `located.py (native-draw)`, and Author `located.py (letterbox)` all select **`p50_2e29a8fac1e4` (`U1`, Priority `4`, `P4_fallback_first_family` / `first_family`)** because `P1 = 0`, `P2 = 0`, `P3 = 0` across all 6 families and both checkpoints.

---

## 2. Pre-Join Integrity, Unmodified First-Result Preservation & Dissent Reconciliation

### 2.1 Private Sealed Rehash, Source Commits & `6 + 48` Primary Stream Verification
All checks in `score_primary_wp50.py` passed (`integrity_all_ok = True`, `coord_cross_check_ok = True`):
- **Sealed Cohort Rehash:** `oracle_verifier.verify_cohort` passed (`227/227` proof items verified, `0` overlaps, `0` undeclared text ink pixels); `live_freeze_sha256 == 67e4982e110003be56a3d59756b47f03a1cbe71af5aba9a83c0c9ef8242c679f` (exact match to `sealed-commitments.json`); `pages.json` (`8c266152...`), `truth.json` (`4f0abab1...`), `item-proofs.json` (`99ad5c9c...`), `generate_cohort.py` (`9aa81d29...`), and canonical verifier digest (`c0bb7bfc...`) all match `first-freezes.json`, `mark-verification.json`, and `raster-reconciliation.json`.
- **Primary Locked Stream:** `primary.jsonl` matches `2c254c454a75b88460bac8294ad9adbfd51e17b57d91c42b28606ec397dbff3c` (`1,450,822` bytes, `54` lines = `6` warm-ups + `48` primary rows covering all `6 x 2 x 4` unique keys; all `6/6` 9-row per-segment SHA-256s match `primary-freeze.json`; `0` schema/hash integrity errors; `0` train rows).
- **Private Output Artifact SHA-256s (stored strictly under `%USERPROFILE%/eLedgerCare-Speed/WP-0050/review/primary-scoring/`):**
  - `rev_unmodified_private.json`: `557e23243fb649a0177fac471a19f72ca7adc85eae51de0de3c767f77d117c30` (`rev_unmodified_safe.json`: `7979c0721e7662a5cb2025ab498b9d0e2e6875707a0d1d0dc74543b1baac2dcd`)
  - `rev_reconciled_private.json`: `71a68c5b3d2e09d6356ef14ce17cd278670fa98f4889269f93a7705b9e18c5db` (`rev_reconciled_safe.json`: `853b09990a9a88348d9e1498cbef49643af0bfbacdfc2fe5fab9ab0c81f6387a`)
  - `auth_native_draw_private.json`: `9b524678088a4f8d246ec3c8f76a2655f609b11e5d1d755ce806ddca01a268e7` (`auth_native_draw_public.json`: `06fedd7dc474d673db2bb9d839e46547bc0c57dd303d36a5b1cfbb220d75eb06`, `auth_native_draw_recheck.json`: `82ef9772b43793db45116b19ece7c9d1ca39a1ca4164d57fbc9087828830dc86`)
  - `auth_letterbox_private.json`: `d2b995de76e45e0b7754b503d68ba2ddb4c772186231a236b8a5448b322e7fc5` (`auth_letterbox_public.json`: `950b2196fe30ff7ea438aa90c8a733c811d0a8ed06b7d5d8f1b56f6adf447fc7`, `auth_letterbox_recheck.json`: `82ef9772b43793db45116b19ece7c9d1ca39a1ca4164d57fbc9087828830dc86`)

### 2.2 Preserved First Result of Frozen `wp50_scorer.py` & Narrow Role-Dispatch Reconciliation
- **Preserved First Result (unmodified frozen `wp50_scorer.py` at `5e927278...`, SHA-256 `bfac60fd...`):**
  - Command exited `0` (`valid_without_schema_errors = True`), recording `preserved_warmups_count = 6`, `primary_page_arms_recorded = 0 / 48`, and `preserved_non_primary_counts = {"qual_depth": 48}`.
- **Exact Narrow Defect:** Written independently in Turn 1 before reading author `w50.py`, `wp50_scorer.classify_record_role` (`wp50_scorer.py:1664`) inherited WP-0049's `label in ("P", "O", "D", "R", "Dfixed", "Q") -> "qual_depth"` heuristic, whereas author `w50.py:39` + `runner.py:297` emit `phase == "wp50-primary"` with `label == "P"`.
- **Narrow Independent Reconciliation (no retrospective fitting):** Frozen `wp50_scorer.py` remains byte-immutable on disk and in Git. [score_primary_wp50.py](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/score_primary_wp50.py) applies a 1-line phase-first role router (`phase == "wp50-primary" & label == "P" -> "primary"`) and invokes every frozen `wp50_scorer.py` parser, geometry matcher, `v1_1` provenance extractor, parity verifier, contrast analyzer, and recheck selector verbatim (`48/48` primary rows scored). Zero threshold, parsing, geometry, extraction, or scoring equations were altered.

### 2.3 Resolution of Author Response (`94be6b90...`) & Remaining Dissent
- **Unions (`D4a`):** Author accepted `C_CELL` vs `C_UNION` as governing while maintaining `"own owner without competing owner"` as a factual property of inline label+value unions. On the real cohort, inline `union_same_field_label_and_value` blocks occur on `2/12` fields (`U2`) for `theta0-stock` and `8/12` fields (`U2`, `U3`, `U5`, `U6`) for `fitted` (`7` `C_UNION` + `1` `X_UNION_OR_UNKNOWN`). Both facts are reported cleanly side-by-side: governing strict single-cell provenance (`0/12` `C_CELL` on `theta0`, `2/12` `C_CELL` on `fitted`) alongside author's `"own-owner without competing owner"` count (`2/12` on `theta0`, `7/12` `C` + `1/12` `X` on `fitted`). Neither is conflated with isolated single-cell localization.
- **Selector-visible box syntax (`D4b`):** Author kept `scorer.parse_blocks()` provenance for `v2` while accepting unified parsing as governing. Empirically, **`0/48` primary rows contained `<BBOX>` or `<|det|>` tags** (`760/760` valid standard `<BLOCK>type[x0,y0,x1,y1]<FORK>` blocks, `0` invalid, `0` absent). The `D4b` dissent has **zero empirical effect** on the primary cohort.
- **Background / raster proof (`raster-reconciliation.json`):** Coordinator independently audited byte-committed `generate_cohort.py` (`9aa81d29...`) and verified statically that all `6` family builders create blank backgrounds and emit only `line` and `rectangle` drawing operations on `I_bg`, with all text drawn exclusively onto the final copy, isolated proof canvases, and audit overlay. This closes the author's conditional raster caveat. (All `6` individual ordered `bg/<pid>_bg.png` SHA-256 digests are published in [primary-scored-bundle.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/primary-scored-bundle.json); coordinator's combined `7d0bfcb2...` serialization format was not documented in `raster-reconciliation.json` and is noted transparently.)
- **Observed empirical effects of `D2a` and `D6`:** Explicitly reconciled in Sections 4 and 5 below.

---

## 3. Per-Condition Result Tables (Original `theta0-stock` & `fitted`, All 8 Arms)

All 48 primary page-arms terminated cleanly (`6/6` `clean_native_stop`, `0` length caps, `0` runtime errors, `0` halts). Because `0/48` rows hit the `1,536`-token cap, the **cap-prefix diagnostic denominator is `0/48` (`0/6` pages, `0/12` fields per arm)** — kept explicitly separated from the authoritative stopped tables below.

### 3.1 Termination, Marked Inventory Completeness (`227` Items/Arm) & Geometry vs. Readable Exactness

| Condition (`ckpt::arm`) | Role | Clean Stop (`/6`) | Cap / Err (`/6`) | Omitted Items (`/227`, ND) | Rev Single-Cell Geo (`/227`) | Rev Merged Geo (`/227`) | Rev Ambig / Dup (`/227`) | Rev Single-Cell Exact (`/227`) | Rev Single-Cell Wrong (`/227`) | Auth ND Covered (`/227`) | Auth LB Covered (`/227`) | Rev LB Omitted (`/227`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `theta0-stock::stock` | Uninstrumented baseline | `6/6` | `0/6` | `0/227` | `44` (`19.4%`) | `173` (`76.2%`) | `10` (`4.4%`) | `44/227` (`19.4%`) | `0` | `227/227` | `197/227` | `30/227` |
| `theta0-stock::observe` | State parity control (excl.) | `6/6` | `0/6` | `0/227` | `44` (`19.4%`) | `173` (`76.2%`) | `10` (`4.4%`) | `44/227` (`19.4%`) | `0` | `227/227` | `197/227` | `30/227` |
| `theta0-stock::duplicate` | Compute-matched control | `6/6` | `0/6` | `0/227` | `44` (`19.4%`) | `173` (`76.2%`) | `10` (`4.4%`) | `44/227` (`19.4%`) | `0` | `227/227` | `197/227` | `30/227` |
| `theta0-stock::repeat` | Depth-repeat treatment | `6/6` | `0/6` | `0/227` | `44` (`19.4%`) | `173` (`76.2%`) | `10` (`4.4%`) | `44/227` (`19.4%`) | `0` | `227/227` | `197/227` | `30/227` |
| `fitted::stock` | Fitted baseline | `6/6` | `0/6` | `0/227` | `51` (`22.5%`) | `176` (`77.5%`) | `0` (`0.0%`) | `45/227` (`19.8%`) | `6` | `227/227` | `168/227` | `59/227` |
| `fitted::observe` | State parity control (excl.) | `6/6` | `0/6` | `0/227` | `51` (`22.5%`) | `176` (`77.5%`) | `0` (`0.0%`) | `45/227` (`19.8%`) | `6` | `227/227` | `168/227` | `59/227` |
| `fitted::duplicate` | Compute-matched control | `6/6` | `0/6` | `0/227` | `51` (`22.5%`) | `176` (`77.5%`) | `0` (`0.0%`) | `45/227` (`19.8%`) | `6` | `227/227` | `168/227` | `59/227` |
| `fitted::repeat` | Depth-repeat treatment | `6/6` | `0/6` | `0/227` | `51` (`22.5%`) | `176` (`77.5%`) | `0` (`0.0%`) | `45/227` (`19.8%`) | `6` | `227/227` | `168/227` | `59/227` |

**Role-Stratified `227`-Item Breakdown (`native-draw` `S = 999`; identical across all 4 arms within each checkpoint):**
- **`theta0-stock`:** `label` (`12`: `0` single-cell, `12` merged); `value` (`12`: `0` single-cell, `12` merged); `distractor` (`70`: `8` single-cell exact, `62` merged); `content` (`133`: `36` single-cell exact, `87` merged, `10` `duplicate_with_merged_overlap` on `U6`). Unweighted page means: `single_cell_geo = 0.1985`, `merged_geo = 0.7653`, `single_cell_exact = 0.1985`, `omitted = 0.0000`.
- **`fitted`:** `label` (`12`: `2` single-cell exact on `U4`, `10` merged); `value` (`12`: `2` single-cell exact on `U4`, `10` merged); `distractor` (`70`: `4` single-cell exact, `66` merged); `content` (`133`: `43` single-cell geo -> `37` exact + `6` `L_WRONG` on `U6`, `90` merged, `0` ambiguous). Unweighted page means: `single_cell_geo = 0.2309`, `merged_geo = 0.7691`, `single_cell_exact = 0.2091`, `omitted = 0.0000`.

### 3.2 Target Value Located Readings, End-to-End Correctness & Provenance (`N = 12` Assigned Fields/Arm)

| Condition (`ckpt::arm`) | Rev Located Value (`/12`) | Rev E2E `v1_1` (`C/X/A/Fl`) | Rev E2E `v1_0` (`C/X/A`) | Rev E2E Located (`C_CELL / C_UNION / X_UNION / WO`) | Rev Provenance Breakdown (`/12`) | Auth ND Located (`exact / wrong`) | Auth ND `v2` (`C / X / A`) | Auth ND `v2` Provenance (`own_val [strict] / merged / distr`) |
| :--- | :--- | :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| `theta0-stock::stock` | `0` `L_EXACT`, `0` `L_WRONG`, `12` `merged_multi_item` | `12 / 0 / 0 / 0` | `12 / 0 / 0` | `0` `C_CELL`, `12` `C_UNION`, `0` `X`, `0` `WO` | `10` `union_table`, `2` `union_lbl+val` | `8 / 4` (`4` `D2a` `other_item`) | `12 / 0 / 0` | `2` `own_value` (`strict`), `10` `merged_multi`, `0` `distr` |
| `theta0-stock::observe` | `0` `L_EXACT`, `0` `L_WRONG`, `12` `merged_multi_item` | `12 / 0 / 0 / 0` | `12 / 0 / 0` | `0` `C_CELL`, `12` `C_UNION`, `0` `X`, `0` `WO` | `10` `union_table`, `2` `union_lbl+val` | `8 / 4` (`4` `D2a` `other_item`) | `12 / 0 / 0` | `2` `own_value` (`strict`), `10` `merged_multi`, `0` `distr` |
| `theta0-stock::duplicate` | `0` `L_EXACT`, `0` `L_WRONG`, `12` `merged_multi_item` | `12 / 0 / 0 / 0` | `12 / 0 / 0` | `0` `C_CELL`, `12` `C_UNION`, `0` `X`, `0` `WO` | `10` `union_table`, `2` `union_lbl+val` | `8 / 4` (`4` `D2a` `other_item`) | `12 / 0 / 0` | `2` `own_value` (`strict`), `10` `merged_multi`, `0` `distr` |
| `theta0-stock::repeat` | `0` `L_EXACT`, `0` `L_WRONG`, `12` `merged_multi_item` | `12 / 0 / 0 / 0` | `12 / 0 / 0` | `0` `C_CELL`, `12` `C_UNION`, `0` `X`, `0` `WO` | `10` `union_table`, `2` `union_lbl+val` | `8 / 4` (`4` `D2a` `other_item`) | `12 / 0 / 0` | `2` `own_value` (`strict`), `10` `merged_multi`, `0` `distr` |
| `fitted::stock` | `2` `L_EXACT`, `0` `L_WRONG`, `10` `merged_multi_item` | `11 / 1 / 0 / 0` | `11 / 1 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION`, `0` `WO` | `2` `exact_cell`, `8` `union_lbl+val`, `2` `union_table` | `9 / 3` (`2` `D2a` `other_item`, `1` real `glyph`) | `9 / 3 / 0` | `8` `own_value` (`7` `strict`, `1` `X`), `2` `merged_multi`, `2` `distr` (`D6`) |
| `fitted::observe` | `2` `L_EXACT`, `0` `L_WRONG`, `10` `merged_multi_item` | `11 / 1 / 0 / 0` | `11 / 1 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION`, `0` `WO` | `2` `exact_cell`, `8` `union_lbl+val`, `2` `union_table` | `9 / 3` (`2` `D2a` `other_item`, `1` real `glyph`) | `9 / 3 / 0` | `8` `own_value` (`7` `strict`, `1` `X`), `2` `merged_multi`, `2` `distr` (`D6`) |
| `fitted::duplicate` | `2` `L_EXACT`, `0` `L_WRONG`, `10` `merged_multi_item` | `11 / 1 / 0 / 0` | `11 / 1 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION`, `0` `WO` | `2` `exact_cell`, `8` `union_lbl+val`, `2` `union_table` | `9 / 3` (`2` `D2a` `other_item`, `1` real `glyph`) | `9 / 3 / 0` | `8` `own_value` (`7` `strict`, `1` `X`), `2` `merged_multi`, `2` `distr` (`D6`) |
| `fitted::repeat` | `2` `L_EXACT`, `0` `L_WRONG`, `10` `merged_multi_item` | `11 / 1 / 0 / 0` | `11 / 1 / 0` | `2` `C_CELL`, `9` `C_UNION`, `1` `X_UNION`, `0` `WO` | `2` `exact_cell`, `8` `union_lbl+val`, `2` `union_table` | `9 / 3` (`2` `D2a` `other_item`, `1` real `glyph`) | `9 / 3 / 0` | `8` `own_value` (`7` `strict`, `1` `X`), `2` `merged_multi`, `2` `distr` (`D6`) |

*Letterbox (`1024`) sensitivity on target fields (`/12`):* Under `letterbox`, `theta0-stock` stays `12` `C_UNION` (reviewer) / `8` exact, `4` `D2a` wrong (author), while `fitted` drops to `1` `L_EXACT`, `8` `merged_multi_item`, `3` `omitted_or_unlocated` (`1` `C_CELL`, `6` `C_UNION`, `3` `C_UNPROVENANCED`, `1` `X_UNION_OR_UNKNOWN`, `1` false `X_WRONG_OWNER_SAME_LITERAL` on `U5::Reference`) in reviewer and `5` `exact`, `3` `wrong`, `1` `partial`, `3` `missing` (`4` `strict`) in author — strictly due to letterbox coordinate misalignment on non-square pages (`U3`, `U4`, `U5`), with zero `duplicate -> repeat` changes under `letterbox` either.

---

## 4. Predeclared Paired Contrasts, `duplicate -> repeat` Deep Dive & Scorer Differences

### 4.1 All Predeclared Contrasts (`m = 6` Families, `N = 12` Assigned Fields)

| Contrast | Admissible | Metric / Route | Both-Right | Recovered | Damaged | Neither | Net (`/12`) | Per-Family Diffs `[U1..U6]` | Mean / LOFO Range | Exact Tests (`McNemar p` / `Sign-Flip p`) | New-Wrong Families (95% CP Upper) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **`theta0::stock -> fitted::stock`** | Yes | Rev `v1_1` & `v1_0` E2E (`C`) | `11` | `0` | `1` | `0` | `-1` | `[0, 0, 0, 0, 0, -0.5]` | `-0.0833` / `[-0.10, 0.00]` | `1.000` / `1.000` | `1/6` (`0.582`) |
| `theta0::stock -> fitted::stock` | Yes | Rev Single-Cell Located (`L_EXACT`) | `0` | `2` | `0` | `10` | `+2` | `[0, 0, 0, +1.0, 0, 0]` | `+0.1667` / `[0.00, 0.20]` | `0.500` / `1.000` | — |
| `theta0::stock -> fitted::stock` | Yes | Rev E2E Single-Cell (`C_CELL`) | `0` | `2` | `0` | `10` | `+2` | `[0, 0, 0, +1.0, 0, 0]` | `+0.1667` / `[0.00, 0.20]` | `0.500` / `1.000` | `1/6` (`0.582`) |
| `theta0::stock -> fitted::stock` | Yes | Auth `v2` E2E (`C`, `D6` impact) | `9` | `0` | `3` | `0` | `-3` | `[0, 0, 0, -1.0, 0, -0.5]` | `-0.2500` / `[-0.30, -0.10]` | `0.250` / `0.500` | `2/6` (`0.777`) |
| `theta0::stock -> fitted::stock` | Yes | Auth ND Located (`exact`, `D2a` impact) | `7` | `2` | `1` | `2` | `+1` | `[0, 0, 0, +1.0, 0, -0.5]` | `+0.0833` / `[-0.10, 0.20]` | `1.000` / `1.000` | — |
| **`theta0::stock -> theta0::dup`** | Yes | All metrics (`v1_1`, `v1_0`, `v2`, Loc) | `12` (`0` cell) | `0` | `0` | `0` (`12` non-cell) | `0` | `[0, 0, 0, 0, 0, 0]` | `0.0000` / `[0.00, 0.00]` | `1.000` / `1.000` | `0/6` (`0.393`) |
| **`fitted::stock -> fitted::dup`** | Yes | Rev `v1_1` & `v1_0` (`C`) / `C_CELL` | `11` / `2` | `0` | `0` | `1` / `10` | `0` | `[0, 0, 0, 0, 0, 0]` | `0.0000` / `[0.00, 0.00]` | `1.000` / `1.000` | `0/6` (`0.393`) |
| **`theta0::dup -> theta0::repeat`** | **Yes** | Rev `v1_1`/`v1_0` (`C`) / `C_CELL` / Auth `v2` | `12` / `0` / `12` | `0` | `0` | `0` / `12` / `0` | `0` | `[0, 0, 0, 0, 0, 0]` | `0.0000` / `[0.00, 0.00]` | `1.000` / `1.000` | `0/6` (`0.393`) |
| **`fitted::dup -> fitted::repeat`** | **Yes** | Rev `v1_1`/`v1_0` (`C`) / `C_CELL` / Auth `v2` | `11` / `2` / `9` | `0` | `0` | `1` / `10` / `3` | `0` | `[0, 0, 0, 0, 0, 0]` | `0.0000` / `[0.00, 0.00]` | `1.000` / `1.000` | `0/6` (`0.393`) |
| **`theta0::stock -> fitted::repeat`** | **Yes** | Rev `v1_1` & `v1_0` (`C`) | `11` | `0` | `1` | `0` | `-1` | `[0, 0, 0, 0, 0, -0.5]` | `-0.0833` / `[-0.10, 0.00]` | `1.000` / `1.000` | `1/6` (`0.582`) |
| `theta0::stock -> fitted::repeat` | **Yes** | Rev Single-Cell (`L_EXACT` / `C_CELL`) | `0` | `2` | `0` | `10` | `+2` | `[0, 0, 0, +1.0, 0, 0]` | `+0.1667` / `[0.00, 0.20]` | `0.500` / `1.000` | `1/6` (`0.582`) |
| `theta0::stock -> fitted::repeat` | **Yes** | Auth `v2` E2E (`C`, `D6` impact) | `9` | `0` | `3` | `0` | `-3` | `[0, 0, 0, -1.0, 0, -0.5]` | `-0.2500` / `[-0.30, -0.10]` | `0.250` / `0.500` | `2/6` (`0.777`) |
| `theta0/fitted::stock -> observe` | Yes | State-parity controls (both ckpts) | `12` / `11` | `0` | `0` | `0` / `1` | `0` | `[0, 0, 0, 0, 0, 0]` | `0.0000` / `[0.00, 0.00]` | `1.000` / `1.000` | `0/6` (`0.393`) |

*Finite-sample Hoeffding 95% half-width at `m = 6` independent families is `1.1089` (descriptive cohort only; zero population claim).*

### 4.2 Mechanistic `duplicate -> repeat` Opportunity & Transition Table by Checkpoint (`/12` Fields)

| Metric (`duplicate -> repeat`) | `theta0-stock` (Governing Rev) | `fitted` (Governing Rev) | `theta0-stock` (Auth ND) | `fitted` (Auth ND) |
| :--- | :---: | :---: | :---: | :---: |
| Both-stopped assigned fields | `12 / 12` | `12 / 12` | `12 / 12` | `12 / 12` |
| Comparable unique single-cell readings in both arms | `0 / 12` | `2 / 12` (`U4` both `L_EXACT`) | `8 / 12` anchored (`4` `D2a` table) | `9 / 12` (`2` isolated, `7` inline) + `1` inline `glyph` wrong + `2` `D2a` table |
| Comparable strict single-cell wrong-emission opportunities | `0 / 12` | `0 / 12` | `0 / 12` isolated | `0 / 12` isolated |
| Real end-to-end / inline-anchored glyph wrong opportunities | `0 / 12` | **`1 / 12`** (`U6::Amount`, `lev=1`, inside `k=735..784`) | `0 / 12` real (`4` `D2a` artifact) | **`1 / 12`** real `glyph` (`2` `D2a` artifact) |
| **Strict local wrong -> exact (`corrected_misread_same_location`)** | **`0 / 12`** | **`0 / 12`** | **`0 / 12`** | **`0 / 12`** |
| Strict local exact -> wrong (losses / regressions) | `0 / 12` | `0 / 12` | `0 / 12` | `0 / 12` |
| Both wrong, unchanged literal (distinguished from neither) | `0` single-cell / `0` E2E | `0` single-cell / **`1` E2E inline (`U6::Amount`)** | `4` `D2a` artifact | **`1` real `glyph` (`U6::Amount`)** + `2` `D2a` artifact |
| Both wrong, changed literal (still wrong) | `0 / 12` | `0 / 12` | `0 / 12` | `0 / 12` |
| Added output after cap (`length -> stop`) | `0 / 12` | `0 / 12` | `0 / 12` | `0 / 12` |
| Pairing / merge ambiguity transitions | `0 / 12` | `0 / 12` | `0 / 12` | `0 / 12` |
| True wrong-owner selected bind transitions (new / repaired) | `0 / 0` | `0 / 0` | `0 / 0` | `0 / 0` |
| Correct literal from wrong place (`X_WRONG_OWNER_SAME_LITERAL`) | `0 / 12` | `0 / 12` | `0 / 12` | `0 / 12` |
| Pages with any token divergence (`repeat != duplicate`) | `0 / 6` | `3 / 6` (`U1`: `2`, `U4`: `4`, `U6`: `1` tok) | `0 / 6` | `3 / 6` (pure `1–2` px box jitter; `0` body-text chars changed) |

**Exact Redacted Characterization of the `7` Differing Tokens on `fitted::repeat`:**
- **`U1` (`2` tokens, first diff `k = 190`, unselected position after earlier selected K/V state drift):** Block `7` (`content`), `box_norm_changed = True`, `box_norm_l1_delta = 2`, `body_text_changed = False`.
- **`U4` (`4` tokens, first diff `k = 107`, unselected position after earlier selected K/V state drift):** Blocks `5` (`distractor`, `L1 = 2`), `7` (`Amount value`, `L1 = 1`), and `17` (`content`, `L1 = 1`); all `3` have `body_text_changed = False`.
- **`U6` (`1` token, first diff `k = 774`, inside selected window `k = 735..784`):** Block `32` (`content`, immediately after `Reference` block `30` and `Amount` block `31`), `box_norm_changed = True`, `box_norm_l1_delta = 1`, `body_text_changed = False`.

---

## 5. Per-Unit (`U1..U6`) x Per-Arm Verification Table (Opaque Ordinals, Categories, Counts & Costs Only)

Because `stock == observe == duplicate` bit-for-bit on all `12/12` `(unit, checkpoint)` pairs, `stock`, `observe`, and `duplicate` have identical scores and token counts; their distinct measured warm timings, physical call counts, and selection counts are all shown below (complete `48`-row array is in [primary-scored-bundle.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/primary-scored-bundle.json)):

| Unit (`page_id`) | Ckpt | Items (`/page`) | Toks (`st/ob/du/re`) | Selected (`ob/du/re`) | Final Calls (`st/ob/du/re`) | Warm Wall s (`st / ob / du / re`) | Rev Items (`geo1 / ex1 / wr1 / mrg / amb / om`) | Rev `Reference` (`loc \| v11 \| e2e \| prov`) | Rev `Amount` (`loc \| v11 \| e2e \| prov`) | Auth ND `Ref / Amt` (`cls \| v2 \| reg`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- | :--- | :--- |
| `U1` (`p50_2e29a8fac1e4`) | `theta0` | `17` | `209` (all 4) | `14/14/14` | `210/210/224/224` | `24.77 / 24.92 / 25.02 / 25.44` | `3 / 3 / 0 / 14 / 0 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `wr(D2a)\|C\|mrg` / `wr(D2a)\|C\|mrg` |
| `U1` (`p50_2e29a8fac1e4`) | `fitted` | `17` | `209` (all 4) | `14/14/14` | `210/210/224/224` | `24.52 / 25.53 / 24.15 / 23.94` | `3 / 3 / 0 / 14 / 0 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `wr(D2a)\|C\|mrg` / `wr(D2a)\|C\|mrg` |
| `U2` (`p50_852bae6315b4`) | `theta0` | `17` | `230` (all 4) | `55/55/55` | `231/231/286/286` | `27.51 / 27.24 / 27.95 / 28.32` | `3 / 3 / 0 / 14 / 0 / 0` | `mrg \| C \| C_UNION \| lbl+val` | `mrg \| C \| C_UNION \| lbl+val` | `ex\|C\|own(S)` / `ex\|C\|own(S)` |
| `U2` (`p50_852bae6315b4`) | `fitted` | `17` | `233` (all 4) | `55/55/55` | `234/234/289/289` | `28.10 / 25.98 / 26.90 / 28.84` | `3 / 3 / 0 / 14 / 0 / 0` | `mrg \| C \| C_UNION \| lbl+val` | `mrg \| C \| C_UNION \| lbl+val` | `ex\|C\|own(S)` / `ex\|C\|own(S)` |
| `U3` (`p50_716870432e6e`) | `theta0` | `31` | `356` (all 4) | `14/14/14` | `357/357/371/371` | `39.62 / 39.53 / 40.38 / 39.64` | `3 / 3 / 0 / 28 / 0 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `ex\|C\|mrg` / `ex\|C\|mrg` |
| `U3` (`p50_716870432e6e`) | `fitted` | `31` | `429` (all 4) | `50/50/50` | `430/430/480/480` | `47.39 / 47.68 / 48.26 / 48.56` | `7 / 7 / 0 / 24 / 0 / 0` | `mrg \| C \| C_UNION \| lbl+val` | `mrg \| C \| C_UNION \| lbl+val` | `ex\|C\|own(S)` / `ex\|C\|own(S)` |
| `U4` (`p50_067cae673421`) | `theta0` | `44` | `423` (all 4) | `10/10/10` | `424/424/434/434` | `46.91 / 47.33 / 47.24 / 47.27` | `4 / 4 / 0 / 40 / 0 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `wr(D2a)\|C\|mrg` / `wr(D2a)\|C\|mrg` |
| `U4` (`p50_067cae673421`) | `fitted` | `44` | `511` (all 4) | `42/42/42` | `512/512/554/554` | `56.61 / 57.08 / 57.67 / 57.57` | `12 / 12 / 0 / 32 / 0 / 0` | **`L_EXACT \| C \| C_CELL \| cell`** | **`L_EXACT \| C \| C_CELL \| cell`** | `ex\|X(D6)\|distr` / `ex\|X(D6)\|distr` |
| `U5` (`p50_77407f5983ca`) | `theta0` | `72` | `621` (all 4) | `17/17/17` | `622/622/639/639` | `68.42 / 68.38 / 69.29 / 69.22` | `3 / 3 / 0 / 69 / 0 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `ex\|C\|mrg` / `ex\|C\|mrg` |
| `U5` (`p50_77407f5983ca`) | `fitted` | `72` | `657` (all 4) | `56/56/56` | `658/658/714/714` | `72.58 / 72.78 / 73.63 / 73.65` | `4 / 4 / 0 / 68 / 0 / 0` | `mrg \| C \| C_UNION \| lbl+val` | `mrg \| C \| C_UNION \| lbl+val` | `ex\|C\|own(S)` / `ex\|C\|own(S)` |
| `U6` (`p50_9ab3357d63a6`) | `theta0` | `46` | `958` (all 4) | `16/16/16` | `959/959/975/975` | `106.36 / 106.47 / 107.55 / 107.08` | `28 / 28 / 0 / 8 / 10 / 0` | `mrg \| C \| C_UNION \| tbl` | `mrg \| C \| C_UNION \| tbl` | `ex\|C\|mrg` / `ex\|C\|mrg` |
| `U6` (`p50_9ab3357d63a6`) | `fitted` | `46` | `815` (all 4) | `50/50/50` | `816/816/866/866` | `89.72 / 91.09 / 92.02 / 90.55` | `22 / 16 / 6 / 24 / 0 / 0` | `mrg \| C \| C_UNION \| lbl+val` | **`mrg \| X \| X_UNION \| lbl+val`** | `ex\|C\|own(S)` / **`wr(glyph)\|X\|own`** |

---

## 6. Parity Controls, Attribution Boundaries & Measured Workload / Resource Accounting

- **Cross-Verified Three-Way Control Parity (`audit_traces.py` == `native-parity.json` == `wp50_scorer.verify_checkpoint_three_way_parity`):**
  - `12/12` `(unit, checkpoint)` cells passed every single check: whole-output equality (`stock == observe == duplicate` on `token_ids`, `raw_text`, `status`, `finish_reason`, `n_tokens`, `image_sha256`, `checkpoint_sha256`), non-empty aligned selection traces (`observe.committed == duplicate.committed == duplicate.branch0`, `observe.h == duplicate.h0`, `committed_state_sha256` match), `branch_equal_all == True`, `raw_winner_equal_all == True`, `one_entry_per_position == True`, `alias_restored_all == True`, `calls_identity == True`, `rollbacks == 0`, and exact physical call increments (`+0` on `stock`/`observe`, `+n_selected` on `duplicate`/`repeat`).
  - **Attribution boundary:** No zero-opportunity pages (`min n_selected = 10` on `U4 theta0`, `max = 56` on `U5 fitted`) and no parity failures occurred. However, on `theta0-stock` there were **`0/12` baseline wrong-emission opportunities** (ceiling effect at `12/12` `C`), and on `fitted` there were **`0/12` strict single-cell wrong-emission opportunities** (`2/12` single-cell fields on `U4` were both already `L_EXACT`), leaving **`1/12` real inline-block glyph error (`U6::Amount`)** as the sole observed target-field recovery opportunity (unrepaired despite `50` active repeat steps over `k = 735..784`).
- **Warm Measured Costs & Separate Cold Loads / Warm-ups (cross-verified identical to `native-costs.json`):**
  - **Per-Arm Warm Totals (`m = 6` pages):**
    - `theta0-stock::stock`: `313.59 s` total (`52.26 s` mean, `43.26 s` median), `2,797` tokens, `2,803` `final_block_calls` (source-derived), max PyTorch peak allocated `7.30 GB` / reserved `7.48 GB`.
    - `theta0-stock::observe`: `313.86 s` (`+0.28 s` vs stock), `2,797` tokens, `2,803` calls (`126` selected).
    - `theta0-stock::duplicate`: `317.43 s` (`+3.85 s`), `2,797` tokens, `2,929` calls (`+126` extra).
    - `theta0-stock::repeat`: `316.97 s` (`-0.47 s` vs dup), `2,797` tokens, `2,929` calls (`+0` vs dup).
    - `fitted::stock`: `318.93 s` (`53.15 s` mean, `52.00 s` median), `2,854` tokens (`+57` vs `theta0-stock`), `2,860` calls (source-derived).
    - `fitted::observe`: `320.13 s` (`+1.20 s`), `2,854` tokens, `2,860` calls (`267` selected).
    - `fitted::duplicate`: `322.64 s` (`+3.72 s`), `2,854` tokens, `3,127` calls (`+267` extra).
    - `fitted::repeat`: `323.10 s` (`+0.46 s` vs dup), `2,854` tokens, `3,127` calls (`+0` vs dup).
  - **Cold Loads & Excluded Warm-ups (6 completed primary units):** `cold_load_s` ranged `11.59–13.68 s` (`75.09 s` sum); excluded `T2-p0` `warmup_s` ranged `37.24–39.42 s` (`227.48 s` sum); whole-board WDDM peak used VRAM `9,273–9,663 MiB`.
  - **Cumulative Packet Budget (including retained zero-start failure `primary-02`):** `qualification-01` (`9` passes, `324.48 s`), `primary-01` (`9`, `273.39 s`), failed `primary-02` (`9` conservatively charged, `0` measured starts, `26.16 s`, `zero-start-recovery.json`), `primary-02-retry` (`9`, `295.30 s`), `primary-03..06` (`36`, `2,426.23 s`) -> **`72 / 84` charged starts** (`12` remaining >= `9` required for recheck -> `81 / 84`) and **`3,345.56 / 14,400 s` outer wall** (`11,054.4 s` remaining).

---

## 7. Immutable Recheck Choice & Dual-Route Reconciliation

- **Operative Selection ([recheck-choice.json](file:///C:/Users/jackg/Asp.net%20Projects/eledgercare-worktrees/w050-review/docs/reviews/WP-0050/recheck-choice.json)):**
  - `page_id` / `selected_page_id`: **`p50_2e29a8fac1e4`** (`U1`, `selected_ordinal_1based = 1`)
  - `priority` / `priority_rank`: **`4`**
  - `reason` / `priority_code`: **`P4_fallback_first_family`** (`replaces_primary = False`)
  - `governing_reviewer_record_sha256`: `433a5273169b5f3b92ed6abe05a1a92f64bb9451a735387e4118e70d76d81cc4`
- **Verifiable Per-Family Priority Flags (`U1..U6`, both checkpoints, `duplicate -> repeat`):**
  - `P1` (`same_location_wrong_to_correct`): `False` on `6/6` families across both `theta0-stock` and `fitted` (`0` hits).
  - `P2` (`newly_wrong_owner_selected_bind`): `False` on `6/6` families across both `theta0-stock` and `fitted` (`0` hits).
  - `P3` (`capped_to_stopped_page`): `False` on `6/6` families across both `theta0-stock` and `fitted` (`0` caps anywhere).
  - `P4` (`fallback_first_family`): Selects `U1` (`p50_2e29a8fac1e4`), first in frozen `pages.json` order.
- **Explicit Route Reconciliation:** Governing reviewer `wp50_scorer.py`, Author `located.py (native-draw)`, and Author `located.py (letterbox)` **all unanimously propose `p50_2e29a8fac1e4` at Priority `4`**. Although their underlying `P1`/`P2` criteria differ prospectively (reviewer requires isolated single-cell match with `Prec_E >= 0.25` and `0.35` neighbor guard for `P1` and includes `distractor` in `P2`, whereas author uses coverage-only anchored matches for `P1` and checks only `other_target` for `P2`), `D2a` fired only across `theta0 -> fitted` (not `duplicate -> repeat`), and no field changed class between `duplicate` and `repeat` under any criterion. Notice that `U1` (`p50_2e29a8fac1e4`) also happens to be one of the `3` pages where `fitted::repeat` diverged from `fitted::duplicate` (`2` tokens on block `7`), making its 8-arm recheck directly informative for testing exact determinism of both `theta0-stock` and the `fitted::repeat` box-jitter divergence!

---

## 8. Scope Limits & Permanent Missing Information

- **Synthetic finite cohort only:** All `48` measurements come from `6` custodian-authored synthetic English transaction/audit page designs (`m = 6`, `N = 12` target fields, `227` declared printed-text items).
- **Permanent absence of external data:** Zero real camera/scanner images, zero customer documents, zero human double-keying, and zero population or production accuracy/speed uplift are measured or claimed.
- **Pending gate:** Canonical `/002` report remains held until the coordinator executes the 8-arm `recheck` on `p50_2e29a8fac1e4` (`U1`) and delivers its locked stream for independent verification.
