# WP-0050 / 001: Located reading, termination and ownership under final-block duplicate and repeat

- Report path: `docs/agent-reports/eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0050 reservation at `ecc4c17db639f3cfbb37a3c2c8e67264201c5bb0`
- Category: research
- Author / agent ID: eld-owner-probe
- Actual model / effort:
  - Model: Claude Opus 5.5 (`claude-opus-5-5`). The effort request was "high"; the actual effort setting is not exposed.
  - The initial session `e991ccff-3cc2-4a30-ad1c-a35f5dc12365` (start 2026-12-04T18:32:17Z) is recorded in `docs/coordination/WP-0050/dispatch.json` at `f9f6935a`.
  - This report is written in the same author conversation, continued by the coordinator.
- Execution environment: Claude Code CLI on the Windows host. CPU work used the base CPython 3.12.10 of the Q0 venv with `-B`. The author never used the device.
- Published by: eld-coordinator publishes this unchanged commit on the assigned branch.
- Timestamp: 2026-12-04T21:05:27Z
- Repository / branch: jackgumpe/eledgercare, `research/wp-0050-located-fields`, worktree `w050-author`
- Base revision: `597c007f9d54a3dbd41a45d6426b8838542a39fa`
- Deliverable revisions:
  - Native candidate: `6ad9c0d1eba8a40d7b0951054eb52c4eba640068` (`docs/research/WP-0050` tree `64f03f4f`; pinned WP-0049 tree `03fbf11e`). First commit `1fb7068f`.
  - Pre-outcome readiness response: `94be6b90c0a139ede870922a3f8229e00cbcb1ac`. It leaves the code unchanged.
- Inspected evidence:
  - Independent readiness `bde7c08164252c6d6c1fe2650993b84846711d95`.
  - Independent safe primary scores `f031236ac40b608f82ba5c92728f294d70d67080`.
  - Coordinator public evidence cut `f9f6935a6cb597653a8312c7150664907730c3b6`.
- Previous report: none in this packet.
- Related reports: eld-rd-reviewer WP-0050 / 002 (pending); eld-coordinator WP-0050 / 003 (pending).
- Status: ready-for-review
- Next owner: eld-rd-reviewer (non-author check of this report), then eld-coordinator (/003).

## Summary

This is author analysis. It is not independent acceptance.

- **Arms and denominators.** Six fresh synthetic one-page families were each decoded under eight arms: θ0 and the fitted step-8 adapter, each with stock, observe, duplicate and repeat. Field denominators are 12 (6 pages × Reference/Amount). Page denominators are 6.
- **Termination.** All 48 primary page-arms stopped natively. There were 0 caps, 0 errors and 0 halts. The longest output was 958 tokens, below the 1,536 cap.
- **Original stock reference.** θ0 stock bound 12/12 fields correctly end to end under the governing binders (`v1_1`, `v1_0`) and the author binder (`v2`). Every one of those values was emitted inside a merged container (10 HTML tables and 2 inline label+value blocks). As a result 0/12 had a uniquely located single-cell reading.
- **Repeat versus duplicate.** Duplicate → repeat changed no emitted text at either checkpoint.
  - At θ0 the token sequences were identical on 6/6 pages.
  - At fitted they differed on 3/6 pages, by 7 tokens in total. All 7 were box-coordinate integers changed by 1–2 units on the native 0..999 scale, with 0 body-text characters changed.
- **Corrections and wrong owners.** Confirmed same-location wrong→exact corrections were 0. The denominator of comparable uniquely located wrong emissions was 0 in every predeclared contrast. Under the governing provenance rule, new wrong-owner selections were 0 in every contrast.
- **Fitted versus original stock.** θ0 stock → fitted stock lowered governing end-to-end correctness from 12/12 to 11/12. The loss was one new wrong literal, on U6 Amount. Fitted also changed serialization:
  - HTML tables fell from 11 to 3;
  - U4's two fields became single cells (+2 C_CELL);
  - 6 single-cell content misreads appeared on U6.
- **Recheck.** The recheck page U1 was chosen at priority 4 because priorities P1–P3 had no hits. It reproduced all eight primary arms bit-for-bit, including the 2-token fitted duplicate/repeat box difference.
- **Author defects.** Several of my author-candidate defects affected author-route figures on live data: D2a (table flattening) and D6 (v2 binder routing) fired, and D4a applied a misleading label. They are preserved below and do not alter the governing results.

There is no independently reviewed evidence of a new mechanism by which the output-fed final-block repeat changes a reading.

## Objective and acceptance criteria

The objective comes from `docs/coordination/WP-0050/assignment.md` and the preregistered `comparisons.md` and `evidence-rules.md` (coordinator cut `f9f6935a`). For each checkpoint, measure:

- clean native stop versus visible-content completeness;
- correct reading at the marked source location;
- end-to-end extraction by a frozen selector, with the chosen region's provenance;
- termination, cost and parity.

All of this is for stock, a one-pass observer, a same-input duplicate and an output-fed repeat, under frozen field-v1 and a 1,536-token cap.

The author deliverables were:

- a lean native entry reusing the WP-0049 `Worker.call`;
- an independent CPU analysis;
- preregistered development controls;
- this report.

The governing rule, agreed before opening, is that a confirmed correction needs both arms stopped and a uniquely matched isolated single-cell observation at the same source value in both arms. The author's anchored and coverage-only matches are a sensitivity analysis only.

## Change inventory

Base `597c007f` → candidate `6ad9c0d1` → response `94be6b90` → this report commit.

| Action | Path | What and why |
| --- | --- | --- |
| Added | [docs/research/WP-0050/w50.py](../../../research/WP-0050/w50.py) | Constants, the pinned in-place WP-0049 import (tree `03fbf11e` checked), the Williams 4×4 arm rotation and the device limits |
| Added | [docs/research/WP-0050/runner.py](../../../research/WP-0050/runner.py) | Native unit entry: `plan`, `verify`, `launch`, `run`, `gates`, a per-call journal, resume of a missing suffix, and a pass ledger |
| Added | [docs/research/WP-0050/located.py](../../../research/WP-0050/located.py) | Author located-reading, termination, provenance, paired-event, recheck-choice and raster-heuristic analysis |
| Added | [docs/research/WP-0050/controls.py](../../../research/WP-0050/controls.py) | 13 preregistered toy controls (invented strings) |
| Added | [docs/research/WP-0050/tests/test_wp50.py](../../../research/WP-0050/tests/test_wp50.py) | 16 CPU unit tests |
| Added | [docs/research/WP-0050/README.md](../../../research/WP-0050/README.md) | Design, definitions, plan schema and commands |
| Added (`94be6b90`) | [docs/research/WP-0050/readiness-response.md](../../../research/WP-0050/readiness-response.md) | Item-by-item response to readiness D1–D7 and the raster heuristic |
| Added (this commit) | `docs/agent-reports/eld-owner-probe/WP-0050/001_2026-12-04_research_eld-owner-probe.md` | This report |

There are no other repository changes. Private author scratch outside Git is under `%USERPROFILE%/eLedgerCare-Speed/WP-0050/author/`:

- `dryrun/` holds two development plan files;
- `scratch/` holds the replication and evidence-check scripts;
- `inputs/` holds the delivered evidence, unmodified.

I made no writes to WP-0049, INDEX, CURRENT, coordination or review paths.

## Results

**Sources.** Unless noted, counts come from the independent safe scores at `f031236a` (`docs/reviews/WP-0050/primary-scoring-summary.md`, `primary-scored-bundle.json`). Costs, parity and the recheck come from coordinator `f9f6935a`:

- `native-costs.json`, `native-parity.json`, `paired-field-audit.json`;
- `recheck-comparison.json`, `resource-return.json`, `zero-start-recovery.json`.

I did not read fresh truth, pixels or raw text.

**Label conventions.** Units are U1–U6 in the frozen `pages.json` order. Route names:

- `v1_1`: the governing WP-0049 binder, run by the reviewer's scorer.
- `v1_0`: the earlier WP-0049 binder, also run by the reviewer's scorer.
- `v2`: the WP-0049 author binder, used in my candidate.
- **Located:** a single-cell reading at the marked value.
- **C_CELL / C_UNION:** a correct binding whose evidence region is a single cell or a merged container.

### 1. Termination and visible-content completeness

**Termination.** Stop is 6/6 for every arm at both checkpoints, with 0/48 caps, errors or halts. The censored-prefix diagnostic therefore has denominator 0 (0/6 pages and 0/12 fields per arm). No capped-prefix observation exists, and none is reported as evidence.

**Completeness.** A native stop is not the same as a verified complete transcription. Under the native-draw box convention (x = u·W/999, y = v·H/999), all 227/227 declared printed items were geometrically covered in every arm, with 0 omitted. Literal-level completeness is mostly unverified, because most items were emitted inside merged blocks.

| Checkpoint (all four arms identical) | Single-cell geometry /227 | Single-cell exact | Single-cell wrong | Merged /227 | Ambiguous/duplicate | Pages with literal completeness unresolved |
| --- | --- | --- | --- | --- | --- | --- |
| θ0 | 44 | 44 | 0 | 173 | 10 (U6) | 6/6 |
| fitted | 51 | 45 | 6 (U6 content) | 176 | 0 | 5/6; on the remaining page at least one observed literal is wrong |

**Coordinate convention.** Under the letterbox sensitivity transform, coverage fell to 197/227 (θ0) and 168/227 (fitted); U3 at fitted fell from 31/31 to 5/31. This is consistent with the unmodified model emitting stretched 0..999 coordinates for these non-square pages, as the primary convention assumed. It is an observation on these six designs only.

### 2. Located single-cell readings and confirmed corrections (N = 12 fields per arm)

| Contrast | Comparable unique single-cell value pairs | Comparable wrong at baseline (denominator) | Wrong→exact | Exact→wrong |
| --- | --- | --- | --- | --- |
| θ0 stock → fitted stock | 0 | 0 | 0 | 0 |
| θ0 stock → θ0 duplicate | 0 | 0 | 0 | 0 |
| θ0 duplicate → θ0 repeat | 0 | 0 | 0 | 0 |
| fitted stock → fitted duplicate | 2 (U4, both exact) | 0 | 0 | 0 |
| fitted duplicate → fitted repeat | 2 (U4, both exact) | 0 | 0 | 0 |
| θ0 stock → fitted repeat | 0 | 0 | 0 | 0 |

**Confirmed corrections.** None, with a denominator of 0 everywhere. This does not show that the repeat cannot correct a reading. No comparable wrong emission existed for it to correct.

**Located-exact change.** θ0 stock → fitted stock or fitted repeat recovered 2/12 located-exact fields, both on U4. This came from a serialization change (a vertical table re-emitted as single cells). It is not a misread correction: in θ0 those values were correct inside the table.

**The U6 Amount observation at fitted** (duplicate and repeat identical). Two levels of description apply, and they must be kept apart:

- **Inline glyph observation (author sensitivity).** Inside an inline label+value block, the emitted Amount literal differs from the printed value by one inserted character (edit distance 1, not equal to another item's text). The author anchored match reads it as `wrong (glyph)`. It is wrong in both duplicate and repeat and unchanged across 50 selected repeat steps spanning the Reference and Amount blocks. Author-sensitivity correction: 0/1.
- **Single-cell provenance (governing).** The block is a union of label and value, not a uniquely matched isolated cell. The governing scorer classifies the field `merged_multi_item` with end-to-end `X_UNION_OR_UNKNOWN`. It is therefore not in the comparable-wrong denominator above.

### 3. End-to-end selection

| Arm | Governing `v1_1` C/X/A/F | `v1_0` C/X/A | Governing evidence | Author `v2` C/X/A | `v2` region |
| --- | --- | --- | --- | --- | --- |
| θ0 stock/observe/duplicate/repeat | 12/0/0/0 | 12/0/0 | 12 C_UNION | 12/0/0 | 2 own_value, 10 merged_multi |
| fitted stock/observe/duplicate/repeat | 11/1/0/0 | 11/1/0 | 2 C_CELL, 9 C_UNION, 1 X_UNION_OR_UNKNOWN | 9/3/0 | 8 own_value (7 C, 1 X), 2 merged_multi, 2 distractor |

Paired governing end-to-end results:

| Contrast | Both right | Recovered | Damaged | Neither | Net |
| --- | --- | --- | --- | --- | --- |
| θ0 stock → fitted stock | 11 | 0 | 1 | 0 | −1/12 |
| θ0 stock → fitted repeat | 11 | 0 | 1 | 0 | −1/12 |
| Every duplicate → repeat and stock → duplicate contrast | identical | 0 | 0 | — | 0 |

Per-family deltas for θ0 stock → fitted were [0, 0, 0, 0, 0, −1 field] (U6 Amount). The leave-one-family-out rate range is [−0.10, 0.00], McNemar p = 1.0, and 1/6 families had a new wrong extraction.

**Wrong owners and unresolved origins.**

- Governing known wrong-owner selections were 0 in all 8 arms.
- `X_WRONG_OWNER_SAME_LITERAL` was 0.
- Unresolved origin, meaning a correct binding whose region is a multi-item union rather than a single cell, applied to 12/12 θ0 fields and 9/12 (+1 X) fitted fields.

**Author-route wrong owners.** Under the author `v2` binder, U4 at fitted bound both fields from distractor regions, giving 2 X. This is D6:

- `v2`'s `_right_or_below` rule jumps a card gutter once the fitted checkpoint emits U4 as single cells.
- The governing binders bind both correctly from single cells.
- These are extraction/routing wrong owners of the author binder. They are not a reading change, and they are absent under the governing route.

### 4. Model-read changes versus extraction/routing changes

**Model-read (emitted token) changes.**

- θ0 → fitted changed output lengths:
  - 2,797 → 2,854 tokens in total;
  - per page, θ0 209/230/356/423/621/958 and fitted 209/233/429/511/657/815.
- It also changed serialization (tables 11 → 3; U4 single cells) and introduced one target literal error (U6 Amount) and 6 single-cell content misreads (U6).

Duplicate → repeat changed only box integers:

| Checkpoint | Pages with differences | Changed tokens | Text characters changed |
| --- | --- | --- | --- |
| θ0 | 0/6 | 0 | 0 |
| fitted | 3/6: U1 (2), U4 (4), U6 (1) | 7, in 5 blocks with normalized L1 box change 1–2 | 0 |

**Box units versus pixels.** The box changes are in normalized native 0..999 integer units. One unit corresponds to W/999 or H/999 source pixels under the native-draw convention, so a one-unit shift need not equal one input raster pixel.

The first differing token was:

- at an unselected position (k = 190 on U1, k = 107 on U4), after earlier selected positions had altered the committed state;
- on U6, inside the selected window (k = 774 of 735–784).

**Extraction/routing changes.**

- D6 (the `v2` gutter jump on U4 fitted) is a routing change caused by fitted serialization, not by a different reading.
- D2a's author-located "wrong" values on table pages are an author-metric artifact, not emissions.
- Neither changed between duplicate and repeat.

### 5. Parity, recheck and real-hardware agreement

**Parity controls.** These come from `native-parity.json`, `audit_traces`, and the reviewer's three-way parity check. All 12 (unit, checkpoint) controls passed:

- whole-output equality across stock, observe and duplicate;
- position-matched committed states and branch-0 hidden digests between observe and duplicate;
- branch equality and raw-winner equality;
- one entry per position, alias restoration and call identity;
- 0 rollbacks and exact call increments.

Selections were non-vacuous: from 10 (U4 θ0) to 56 (U5 fitted) positions, totalling 126 at θ0 and 267 at fitted. Repeat had 0 rollbacks. Depth attribution is admissible at both checkpoints.

**Recheck.** The recheck page U1 (`p50_2e29a8fac1e4`) was chosen at priority 4 (P4, first family) because P1 = P2 = P3 = 0 on all six families. The choice is unanimous across the governing scorer, author native-draw and author letterbox. `recheck-comparison.json` shows all eight arms equal to the primary run in:

- token ids, raw text, finish, status and lengths;
- final-block and forward calls;
- checkpoint and image digests;
- all 14 selected records and the cumulative committed hash.

That includes the fitted repeat's 2-token box difference from fitted duplicate, which reproduces bit-for-bit in a separate process. The recheck adds 0 to the primary denominators.

**Scorer agreement.** No disagreement was found between the safe scorers and the real recheck evidence: identical outputs imply identical scores. The scorer disagreements are between routes and are listed in §6.

### 6. Disagreements between routes, and preserved author errors

| Item | Author candidate behaviour | Observed effect on the live cohort | Governs |
| --- | --- | --- | --- |
| Pre-outcome role dispatch | My rows carry `phase = wp50-primary`, `label = P`. The reviewer's frozen first-run classifier inherited the WP-0049 label heuristic. | Original independent dispatch recorded **0/48** primary rows (48 "qual_depth"); this first result is retained. After opening, a 1-line phase-first role adapter was identified. A separate metadata-only reconciliation matched **48/48** primary + 6 warm-ups to the preregistered schedule (`phase-partition-check.json`). | The adapter was post-opening and changed no parser, threshold or score rule. |
| D1 | `build_plan(resume_of=…)` crashes on non-recheck priors. My tests covered only `resume_suffix`. | Not exercised: every unit, including the retry, ran non-resumed. Unrepaired. | Must be repaired at a separate reviewed revision before any resume. |
| D2a | Row-major table flattening reads an adjacent header as the value. | Fired. θ0: 4 fields on U1 and U4 scored `wrong (other_item)`. Fitted: 2 fields on U1. The author located route produced 2 spurious `corrected_misread_unique` on U4 for θ0 → fitted. | Governing scorer: 0 corrections. |
| D2b | No emitted-box precision floor. | No live firing reported. | Governing rule. |
| D3 | Recheck P2 omits distractor-sourced binds. | No effect: P1–P3 were all 0, and the choice was unanimous. | Reviewer chooser. |
| D4a | "strict" labels own label + value (+ content) unions as `own_value`. | θ0: 2 fields. Fitted: 7 C + 1 X. These are "own owner, no competing owner" facts, not single cells. | C_CELL / C_UNION split. |
| D4b | Selector-parser provenance misses `<BBOX>`/`<|det|>` boxes. | 0/48 rows contained them (760/760 standard blocks). No effect. | Unified parser. |
| D5a/b | `unit_gates` D0 needs a stock stop; `located.parity` is thin. | No effect: every row stopped. Parity was governed by `audit_traces` and the reviewer parity check. | Same. |
| D5c (coordinator code) | — | 0 repeat rollbacks, so no effect. | — |
| D6 | `v2` `_right_or_below` gutter jump. | Fired on U4 fitted: author `v2` fitted 9/12 (−3/12 net) against governing 11/12 (−1/12). | Governing `v1_1`. |
| D7 | Runner reads `page_id`; reviewer emits `selected_page_id`. | The coordinator receipt carries both, with an identical value (`p50_2e29a8fac1e4`) and the reviewer SHA-256. Identity was preserved. | Reviewer record. |
| Raster heuristic | Single-image ink threshold with a 2 px rule allowance. | Failed 6/6 pages (clipped/undeclared components from 3–4 px decoration). Preserved as a false positive. | Admission rests on the reviewer's differential pixel oracle (227/227 item proofs) plus the coordinator's source-bound check that the generator's background builders draw only lines and rectangles (`raster-reconciliation.json`). That is a static source and pixel check of one controlled generator, not a human audit. |

The governing correction rule, binder and recheck choice are the reviewer's. The author anchored and coverage-only figures remain a labelled sensitivity analysis and are not reinterpreted after opening.

### 7. Cost and resources

**Warm, CUDA-synchronised page calls.** One timing per condition and family; the Total column sums the six families.

| Arm | Total wall s | Tokens | Final-block calls |
| --- | --- | --- | --- |
| θ0 stock | 313.59 | 2,797 | 2,803 (source-derived) |
| θ0 observe | 313.86 | 2,797 | 2,803 |
| θ0 duplicate | 317.43 | 2,797 | 2,929 (+126) |
| θ0 repeat | 316.97 | 2,797 | 2,929 |
| fitted stock | 318.93 | 2,854 | 2,860 (source-derived) |
| fitted observe | 320.13 | 2,854 | 2,860 |
| fitted duplicate | 322.64 | 2,854 | 3,127 (+267) |
| fitted repeat | 323.10 | 2,854 | 3,127 |

**Timing noise.** Repeat minus duplicate, paired per page, ranged from −0.74 to +0.42 s at θ0, with 0 call change. On U1, the recheck walls for the same arms were 0.4–2.1 s lower than the primary walls (for example θ0 stock 24.77 → 23.28 s). Per-page differences of this size are therefore within the observed cross-process variation. No speed effect of the repeat is claimed.

**Cold loads and warm-ups.**

- Cold loads were 11.59–13.68 s for the six completed primary units (sum 75.09 s) and 11.29 s for the recheck.
- The excluded T2-p0 warm-ups were 37.24–39.42 s (sum 227.48 s), plus 37.73 s for the recheck.
- Whole-board sampled peak usage was 9,273–9,663 MiB.

**Packet totals** (`resource-return.json`):

- 81/84 charged starts.
- 72 completed native rows: qualification 9, primary 54, recheck 9.
- 3,603.98 s outer supervised time, against 14,400 s.

**Retained failed lease.** Lease `primary-02` was stopped at load by the combined memory/disk guard ("remaining memory/disk ceiling"). Minimum sampled free VRAM was 7,649 MiB. It recorded 0 calls, 0 journal bytes and 0 raw bytes, was charged 9 starts, and is retained (`zero-start-recovery.json`). A fresh non-resumed plan (`primary-02-retry`) with identical inputs, order and settings completed. No resume path was used.

## Limits to transfer

- **Synthetic cohort only.** Six custodian-designed synthetic English pages: m = 6 families, N = 12 fields, 227 declared items. There are no camera, scanner or customer documents, and no human double keying. This absence is permanent for this packet and is distinct from the native results on these six designs. Statistics are descriptive of the fixed cohort; there is no population or product claim.
- **Ceiling at θ0.** The θ0 reference was at ceiling (12/12) with 0 baseline wrong-emission opportunities, so the repeat could not show a correction at θ0. At fitted there were 0 single-cell and 1 inline wrong opportunities. The null on correction is therefore a null under near-zero opportunity, not a demonstrated inability.
- **Box convention.** The native-draw convention was supported for these page aspect ratios only.
- **Timing.** One measured call per condition and family, on one RTX 5070 Ti with desktop clients resident, so timing differences are descriptive.
- **Mechanism.** No causal mechanism claim is made. The fitted repeat's box-integer changes are reproducible on U1 across processes, but there is no reviewed evidence of what internal path produces them beyond the observed committed-state divergence at selected positions.

## Governance restrictions

- Not authorized: product release, production OCR integration, customer data, training or optimizer use, model or architecture changes, E1–E3 treatments, or further hardware work in this packet.
- Promotion of anything here requires independent review (/002) and coordinator disposition (/003) under AGENTS.md.
- The recheck stays out of the primary denominators.
- Historical WP-0049 sources and runs, and the candidate `6ad9c0d1` and response `94be6b90`, remain immutable. Corrections need a new reserved sequence.

## Recommendation on the frozen arms

1. **Original stock (θ0, no hooks) remains the reference reader.** It stopped on 6/6 pages and bound 12/12 fields correctly on this cohort.
2. **Do not adopt the step-8 fitted adapter.** On governing routes it lost one target field (12 → 11/12), added one wrong literal and six single-cell content misreads, and changed serialization. Its +2 single-cell provenance on U4 is a format change, not a reading improvement, and it triggered author-binder routing failures (D6).
3. **Do not pursue the output-fed final-block repeat in this frozen form as an accuracy treatment.**
   - Over 393 selected positions (126 at θ0, 267 at fitted) it changed no emitted text.
   - It left the single observed inline glyph error unchanged across 50 selected steps.
   - It cost +4.5% (θ0) and +9.3% (fitted) final-block calls.
   - The duplicate arm is retained as an exact parity control: bit-identical to stock on 12/12 checkpoint-pages.
4. **Any further test of depth repetition needs a separately authorized packet.** It would need an opportunity-enriched design, with baseline single-cell wrong emissions at known locations, so that a correction denominator is non-zero. This is a scientific recommendation, not an authorization.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| `python -B -m unittest discover -s docs/research/WP-0050/tests` | Base CPython 3.12.10, candidate `6ad9c0d1` | 16 tests OK (earlier turn; coordinator re-ran it: 16 OK, `author-cpu-verification.json`) | coordinator `f9f6935a` |
| `python -B docs/research/WP-0050/located.py selftest` | same | 13/13 controls pass | same |
| `runner.py plan --phase qualification` and `runner.py verify` (dry run) | `6ad9c0d1` | Plan digest `48196fbe…`, 9 passes, ledger 0. The coordinator's own plan `acf2aca7…` verified ok. | private `author/dryrun/`, `readiness.md` |
| `python -B author/scratch/replicate_readiness.py docs/research/WP-0050` | `6ad9c0d1` | D1, D2a, D2b, D3, D4a and D4b reproduced on toy strings | `readiness-response.md` |
| `python -B author/scratch/replicate_raster.py docs/research/WP-0050` | `6ad9c0d1` | Decoration-only toys fail the heuristic; the plain page passes | same |
| `python -B author/scratch/verify_inputs.py <worktree>` | this turn | `final-public-evidence` 54/54, `final-independent-scores` 12/12 and `independent-readiness` 8/8 files match their manifests and the git blobs at `f9f6935a`, `f031236a` and `bde7c081`. All three commits are present locally. | private `author/scratch/` |
| Arithmetic cross-checks | this turn | Token totals 209+230+356+423+621+958 = 2,797 and 209+233+429+511+657+815 = 2,854. Selections 14+55+14+10+17+16 = 126 and 14+55+50+42+56+50 = 267. Calls: stock = tokens + 6; duplicate = stock + selected. | report §7 |

**Checks not run, and why.**

- No device or native execution by the author.
- No author re-scoring of fresh rows, because author access to fresh truth, pixels and raw text is excluded. All primary located and end-to-end figures are the reviewer's safe projections of both routes.
- `CUDA_VISIBLE_DEVICES=-1` was not set in my own CPU commands, because the inline environment assignment needed an approval that was not available. None of those commands imports torch or touches a device.

## Review map

- Author source: [w50.py](../../../research/WP-0050/w50.py), [runner.py](../../../research/WP-0050/runner.py) (`build_plan`, `resume_suffix` (D1), `execute`, `unit_gates` (D5a)), [located.py](../../../research/WP-0050/located.py) (`anchored`/`elements` (D2a), `read_target`/`cover` (D2b), `select_recheck` (D3), `region_class`/`evidence_block` (D4), `parity` (D5b), `raster_check`), [controls.py](../../../research/WP-0050/controls.py), [readiness-response.md](../../../research/WP-0050/readiness-response.md).
- Diff: `git diff 597c007f9d54a3dbd41a45d6426b8838542a39fa 94be6b90c0a139ede870922a3f8229e00cbcb1ac -- docs/research/WP-0050`.
- Independent scores at `f031236a`: `docs/reviews/WP-0050/primary-scoring-summary.md`, `primary-scored-bundle.json`, `recheck-choice.json`, `score_primary_wp50.py`, `wp50_scorer.py`.
- Coordinator evidence at `f9f6935a`, all under `docs/coordination/WP-0050/`:
  - `native-costs.json`, `native-parity.json`, `paired-field-audit.json`;
  - `recheck-comparison.json`, `recheck-choice.json`, `phase-partition-check.json`;
  - `zero-start-recovery.json`, `resource-return.json`, `raster-reconciliation.json`, `qualification.json`;
  - `returns/*.json`.

## Risks, disagreements, and unfinished work

- **Remaining author dissent from readiness.**
  - D4b (selector-parser provenance) had no empirical effect: 0/48 rows.
  - D4a: "own owner without competing owner" stays a reportable fact for unions. The governing C_CELL/C_UNION split is accepted.
  - The raster condition was closed by the coordinator's static generator check.
- **D1 is unrepaired.** It is harmless here because no resume was needed.
- **Scorer-side note.** The reviewer recorded that the serialization format behind the coordinator's combined background digest (`7d0bfcb2…`) is undocumented. Individual background digests are published in the scored bundle.
- **Pending.** Independent /002 (non-author check of this report and the scores) and coordinator /003.

## Handoff

- **Next action:** eld-rd-reviewer runs a non-author check of this report against `f031236a` and `f9f6935a`; then eld-coordinator issues /003 and publishes.
- **Branch:** `research/wp-0050-located-fields`. Report path as above.
- **Deliverables:** native candidate `6ad9c0d1eba8a40d7b0951054eb52c4eba640068`, response `94be6b90c0a139ede870922a3f8229e00cbcb1ac`.
- **Report commit:** the commit that adds this file, given in the handoff message. This report does not contain its own SHA.
- **Publication receipt:** remote confirmation is pending. The author does not push.
