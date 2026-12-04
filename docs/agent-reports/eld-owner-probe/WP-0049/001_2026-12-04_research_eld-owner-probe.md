# WP-0049 / 001: Supervised head fitting and one output-fed final block on six held-out synthetic families: author scientific return

- Report path: `docs/agent-reports/eld-owner-probe/WP-0049/001_2026-12-04_research_eld-owner-probe.md`
- Sequence reservation: WP-0049 `/001`, reserved for `eld-owner-probe` in INDEX.md (reservation commit `424e295074ca149b2898b214366769f0444343a4`); the canonical path was confirmed by the coordinator's instruction.
- Category: research
- Author / agent ID: `eld-owner-probe`. This is the original WP-0049 author session: Claude session `7040bec2-b751-4fb1-8e5e-58f2ada35933`, continued across quota resets and context compactions.
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`). Effort is not exposed.
- Execution environment: Claude Code CLI on Windows 11. CPU checks used base CPython 3.12.10 with `-B -s` and the read-only Q0 venv site-packages appended.
- Published by: the author commits locally; the coordinator publishes.
- Timestamp: 2026-12-04T17:42:18Z
- Repository / branch: `jackgumpe/eledgercare`, branch `research/wp-0049-fit-depth`, worktree `eledgercare-worktrees/w049-author`
- Base revision: `cfc96f2708319933650b8d706fca5f46c49d9408`. This is the last author deliverable; the report changes no source.
- Deliverable revisions (exact public candidates that ran):
  - `c016e92c01eecfb17d5fbe5808b7c34591bdae66`: coordinator-attributed runtime on top of author source `3d4b119c`/`233dec5d`. It ran smoke-01, qualify-stock-01 and fit-01.
  - `001e1aa32b1c4f53839359c95a403689a46dbecd` (r4, tree `223e448a`): smoke-depth-01, qualify-depth-01, qualify-fitted-depth-01, and the primary predict-01 segment 0.
  - `cfc96f2708319933650b8d706fca5f46c49d9408` (continuation, tree `03fbf11e`; r4 experimental source byte-identical): predict-resume-01 (segment 1) and recheck-01.
- Evidence inputs:
  - Coordinator returns at `67e7094aada19ee5ad7ca7c9fdb905e868d6c574`, exported to `author/inputs/observed-empirical-returns`: 67 files, manifest sha256 `03a55fb3…`.
  - Independent SAFE evaluation at `45fcb94eb4e37b33c0d401763885eb4e3a4bb607`, exported to `author/inputs/safe-evaluation`: 45 files, manifest sha256 `46df17a5…`.
  - Every exported file matched both its manifest and the git object at the pinned commit.
- Related reports: `eld-rd-reviewer` WP-0049 `primary-blind-evaluation.md` and `primary-blind-score-safe.json` at `45fcb94e`. Canonical `/002` is reserved for the reviewer.
- Status: ready-for-review
- Next owner: `eld-coordinator` (publication), then `eld-rd-reviewer` (independent final review)

## Summary

**Question.** Two questions were asked on the pinned Baidu Unlimited-OCR-2 checkpoint:

1. Does conventional supervised fitting of a low-rank `lm_head` sidecar improve literal printed-field decisions at stock depth?
2. Separately, does an output-fed second pass of the final decoder block (the *repeat*) at selected positions recover more fields than it damages, compared with an equal-call *duplicate* control?

**Design and outcome.** The decisive test used six previously unexposed synthetic layout families, one whole page each, with two assigned fields (Reference, Amount). That gives m = 6 families and N = 12 fields per arm. All 36 scheduled page × arm cells completed. The independent custodian scored them with the preregistered binder (`scorer_v1_1`).

**Findings under the governing scorer.**

* **Supervised fit at stock depth is adverse.**
  * θ0 stock scores 12/12 correct; fitted stock scores 8/12.
  * Net change is −4/12. Two fields became abstentions (family F5) and two became failures, because F4 hit the 1536-token length cap.
  * There were no newly wrong posts.
  * Family differences are confined to F4 and F5. Exact McNemar p = 0.125; family sign-flip p = 0.5.
* **Repeat versus duplicate at θ0: null.**
  * Δ = 0/12 at a 12/12 ceiling.
  * The repeat's output differed from the duplicate's on 3 of 6 pages (F2, F5, F6) without changing any field.
* **Repeat versus duplicate at the fitted checkpoint: +2/12, entirely from family F4.**
  * The repeat escaped the length-capped degeneration that fitted stock and fitted duplicate shared, ending at 760 tokens instead of 1536, and both F4 fields became correct.
  * There were no newly wrong posts.
  * Leaving F4 out gives Δ = 0.
* **Duplicate parity held on 12/12 page|checkpoint pairs.**
  * Duplicate output was bitwise equal to stock, and duplicate calls equalled stock calls plus selected positions.
  * This includes the six pairs whose stock arm ran in the original process (segment 0) and whose duplicate ran in the resumed process (segment 1).

**The same fitted repeat-vs-duplicate pair under the author's binder (v2).**

* v2 gives **+1/12 with one newly wrong post**. F4 Amount moves from failure to a wrong bound value under v2's B2 nearest-right-block rule.
* The governing rule binds the literal below the label and scores it correct.
* So the preregistered exploratory-advantage rule ("positive paired net gain with no newly wrong posting") is **met under the governing scorer and not met under the author scorer**.
* I preserve both accounts. Seven of the 72 scored fields differ between the two binders. In every one of those seven, the two binders scored the same decoded output differently: the difference comes from binding, not from decoding.

**Recommendation.** The evidence supports one downstream decision: **keep unmodified θ0 stock decoding and close this fit recipe**.

* The fitted checkpoint's best arm (repeat, 10/12) is still below θ0 stock (12/12).
* The only depth gain repairs damage that the fit itself introduced.
* Neither treatment is supported for any product or customer inference.

This is an author report. Independent acceptance belongs to `eld-rd-reviewer`.

## Objective and acceptance criteria

The authorized scope is in `docs/coordination/WP-0049/assignment.md` and `comparisons.md`, inspected at `67e7094a`:

* train and validation use disjoint layout families;
* at most 16 training pages, 6 validation pages and 16 optimizer updates;
* 6 fresh held-out families, each with two predeclared literal fields;
* one frozen seed and recipe;
* stock, duplicate and repeat arms for each admitted checkpoint;
* duplicate whole-output and committed-state parity on live development data before interpreting a repeat;
* packet ceilings of 120 page decodes, 4 h, 10 GiB disk, and 2 GiB minimum free disk and device memory.

Required outputs: paired cells, wrong posts, abstentions, failures, family denominators, warm and cold timings, memory, and hashes.

Completion conditions for this report:

* every observed cell is reported on its actual denominator;
* both scorer accounts are preserved;
* timing and resource scopes are stated;
* development evidence is kept separate from held-out evidence;
* no criterion is changed;
* a downstream recommendation is given.

## Definitions and the operative mathematics

**Indices and units.**

* $f \in \{F1,\dots,F6\}$ indexes held-out families. Each family is one rendered page. The ordinals follow the reviewer's opaque mapping in schedule order: `hp_33b72c98812c`, `hp_4a960e5b7a45`, `hp_6f1914d59449`, `hp_752e3ad81e68`, `hp_d411b32e79d9`, `hp_f3d196a16e28`.
* $\ell \in \{\text{Reference}, \text{Amount}\}$ indexes fields.
* Checkpoints are $c \in \{\theta_0, \theta_8\}$. θ0 is the unmodified head. θ8 is the k = 8 fitted sidecar, sha256 `e66457db…`.
* Arms are $a \in \{s, d, r\}$: stock, duplicate, repeat.

**Outcome codes.** Each scored field $y_{c,a}(f,\ell)$ takes one code:

* C: posted value equals truth;
* X: a uniquely bound posted value differs from truth ("critical wrong");
* A: abstained, meaning not uniquely bound;
* F: the row failed or did not stop; length counts as F.

**Paired contrast.** For a contrast from arm 1 to arm 2:

* recovered = #{non-C → C};
* regressed = #{C → non-C};
* $\Delta = (\text{recovered} - \text{regressed}) / 12$, over all assigned fields, including failures;
* newly wrong = #{non-X → X}.

**Family-level summaries.** $D_f$ is the family's net change over its two fields. Two summaries are computed over families:

* leave-one-family-out (LOFO) means;
* the exact sign-flip p-value over $2^6 = 64$ assignments. The smallest attainable two-sided value is 0.03125.

**Interaction.** $I_S = (\Delta^{\theta_8}_{d\to r}) - (\Delta^{\theta_0}_{d\to r})$.

**Preregistered decision rule** (`comparisons.md`). An exploratory advantage on this cohort requires all three of:

* positive paired net gain;
* no newly wrong posting;
* valid controls, meaning stock↔duplicate parity at that checkpoint.

When the rule fails, the outcome is inconclusive or adverse according to its cells. No population or deployment threshold follows in either case. I apply the rule unchanged.

**Two physical calls at a selected position.** At each selected decode position $t$ the controller runs the final block (layer 11) twice from the same pre-token state:

* branch 0 is the stock computation;
* branch 1 is the duplicate (same input) or the repeat (fed with branch 0's output).

Exactly one committed token and state is kept. For one page the count of final-block calls is therefore

$$\text{calls}_{d} = \text{calls}_{s} + n_{\text{sel}}, \qquad \text{calls}_{s} = 1 + n_{\text{tokens}}.$$

This identity is a **per-position** cost: one extra final-block call per selected position.

A **whole-page** cost difference between repeat and duplicate is a different quantity. Once the repeat commits a different token, the two continuations diverge, and $n_{\text{tokens}}$ and $n_{\text{sel}}$ differ.

Worked example, F4 fitted (reviewer table):

* stock: 1536 tokens, 1537 calls;
* duplicate: 1615 calls = 1537 + 78 selected;
* repeat: 760 tokens, 801 calls = 761 + 40 selected.

The repeat's −814 calls and −93.5 s against the duplicate are a *continuation* effect, not a per-position saving.

## Provenance: sources, weights, runtime, fit

| Item | Value (measured / receipt) |
| --- | --- |
| Model | `Unlimited_OCR_2_04809669`, revision `0480966938291445591f69f08a13b041c073a96a`; 18 model objects and 3 runtime sources verified unchanged before and after execution (`post-execution-integrity.json`, `cdd6fa37`) |
| `lm_head` | `[129280, 1280]` bfloat16, sha256 `462ba7ee…` (qualify-stock receipt); `grad_enabled_params = 0`; EOS observed = 1 |
| Device | NVIDIA GeForce RTX 5070 Ti `GPU-9d2642d1-db40-49ad-1a0e-0fb10f9c857d`, capability 12.0, total 17,066,360,832 B; torch `2.13.0+cu130`, CUDA 13.0; `deterministic_algorithms = False`, `tf32_matmul = False`, `cudnn_tf32 = True` (native defaults, unchanged) |
| Interpreter | venv over base CPython 3.12.10 (`4d6f5f81…`); ordinary unelevated token (integrity RID 8192) |
| Fit source | `c016e92c` (fit-01-r3, lease commit `3269ba93…`) |
| Fit recipe (frozen) | rank 16 FP32 sidecar on detached native post-norm features; α = 16; A ~ N(0, 1/d) with seed 49; B = 0; AdamW (0.9, 0.999), lr 5e-3, 2 warm-up updates then cosine to 0.1·lr; clip 1.0; full batch; **16 updates on 16 training pages from 4 families (T1–T4)**; loss weights λ = 4 field value, 0 box coordinate, 1 otherwise (EOS included); checkpoint grid {8, 16} |
| Fit checks | 6/6 true: base without grad, `lm_head` unchanged, positive first-update gradient, reload checksums, retained change, θ0 logits identical. Optimizer time 2.497 s; optimizer peak allocated 7,465,223,680 B; cold load 12.876 s; whole ordinary job 1295.25 s; sampled whole-device peak 9,989 MiB |
| Validation (6 pages, 2 families V1–V2, 12 fields; development, author scorer) | teacher-forced weighted loss: θ0 0.01320, k8 0.00488, k16 0.00458. Free-running equal-family exact: θ0 1.000, k8 0.917, k16 0.750. Paired vs θ0: k8 0 recovered / 1 damaged (C→A); k16 0 / 3 (C→A) |
| Selection | rule "max validation equal-family exact, stock arm, free running; ties → earliest". **k = 8 selected** (sha256 `e66457db…`), A `4efffbd0…`, B `df11b997…` |

**Selection limitation (preserved, not re-decided).** The selection rule chooses among fitted checkpoints only; it did not compare them against θ0. The chosen k = 8 was already 1/12 below θ0 on development validation, while its teacher-forced loss fell 2.7×. The held-out regression (−4/12) has the same sign as the validation regression (−1/12). Lower teacher-forced loss did not translate into free-running exactness.

## What the complete paired cells establish (governing scorer `scorer_v1_1`)

Each arm has 6 families and 12 fields, and all 36 cells were actually run; none was unavailable.

| Arm | C | X | A | F | Finish stop/length | Family pattern (F1..F6, Ref/Amt) |
| --- | --: | --: | --: | --: | --- | --- |
| θ0 stock | 12 | 0 | 0 | 0 | 6/0 | all CC |
| θ0 duplicate | 12 | 0 | 0 | 0 | 6/0 | all CC |
| θ0 repeat | 12 | 0 | 0 | 0 | 6/0 | all CC |
| θ8 stock | 8 | 0 | 2 | 2 | 5/1 | F4 FF, F5 AA, others CC |
| θ8 duplicate | 8 | 0 | 2 | 2 | 5/1 | F4 FF, F5 AA, others CC |
| θ8 repeat | 10 | 0 | 2 | 0 | 6/0 | F5 AA, others CC |

| Contrast | both C / rec / reg / both non-C | Δ | newly wrong | McNemar p | Family D (F1..F6) | LOFO [min, max] | sign-flip p |
| --- | --- | --: | --: | --: | --- | --- | --: |
| θ0 s → θ8 s (fit effect) | 8 / 0 / 4 / 0 | −4/12 | 0 | 0.125 | 0,0,0,−1,−1,0 | [−0.40, −0.20] | 0.50 |
| θ0 s → θ0 d (parity) | 12/0/0/0 | 0 | 0 | 1 | all 0 | [0, 0] | 1 |
| θ8 s → θ8 d (parity) | 8/0/0/4 | 0 | 0 | 1 | all 0 | [0, 0] | 1 |
| θ0 d → θ0 r | 12/0/0/0 | 0 | 0 | 1 | all 0 | [0, 0] | 1 |
| θ8 d → θ8 r | 8 / 2 / 0 / 2 | +2/12 | 0 | 0.5 | 0,0,0,+1,0,0 | [0, +0.20] | 1 |
| θ8 s → θ8 r | 8 / 2 / 0 / 2 | +2/12 | 0 | 0.5 | 0,0,0,+1,0,0 | [0, +0.20] | 1 |
| $I_S$ | — | +2/12 | — | — | 0,0,0,+1,0,0 | [0, +0.20] | 1 |

**Interpretation, stated as conditional claims.**

1. **Fit effect (adverse).** On these six authored families the fitted head damaged 4 of 12 fields and repaired none.
   * F4 damage: a degenerate continuation ran to the length cap.
   * F5 damage: the decoded layout no longer bound either field uniquely.
   * No fit-induced wrong value was posted under the governing scorer. The damage appears as failure and abstention, not as silent error.
   * This contrast does not depend on the depth arms. Its 6 pairs are all within one process: F1–F3 in segment 0, F4–F6 in segment 1.
2. **Depth at θ0: null, at a ceiling.** With 12/12 already correct, Δ cannot be positive, so this contrast cannot show a benefit. It can and did show no damage: 0 regressions over 187 selected positions.
3. **Depth at θ8: +2/12, a single-family repair of fit damage.** The repeat changed F4's trajectory, so that the fitted model stopped at 760 tokens instead of looping to 1536, and both F4 fields became correct.
   * The fitted repeat (10/12) stays below θ0 stock (12/12). θ8 repeat vs θ0 stock is a descriptive comparison only; it is not a preregistered contrast.
   * $I_S$ = +2/12 is the same single F4 event seen through the interaction. LOFO without F4 is 0.
   * I treat the checkpoint and depth interaction as **qualified only**. Its controls were valid, but the sample is one family, and the effect is conditional on a fit-induced failure mode that θ0 does not show.
4. **Controls.** Stock↔duplicate parity passed at both checkpoints on all six pages.
   * Duplicate whole output was bitwise equal to stock output on 12/12 pairs. The call identity held exactly on 12/12.
   * Held-out duplicate selections numbered 187 (θ0) and 243 (θ8), with at least 12 per cell, 0 rollbacks, 0 halts and 0 errors.
   * Held-out committed-state parity was verified in the branch-0-vs-committed mode. Direct committed-vs-stock-run state was measured on development only (D2; see below), as designed.

**Abstentions and failures.**

* No abstention or failure under θ0 in any arm.
* Under θ8:
  * F5 abstains on both fields in stock, duplicate and repeat: a **persistent** abstention that depth does not repair.
  * F4 fails by length in stock and duplicate: a **new** failure introduced by the fit.
  * The repeat resolves the F4 failure.
* There are no new abstentions in any contrast with θ8 stock as the baseline.

**Family dependence.** Every non-zero family difference in every contrast comes from F4 or F5. F1–F3 and F6 are CC in all six arms. With m = 6, the smallest attainable two-sided sign-flip p is 0.03125, and no contrast reaches it.

## Two binders, one set of decoded outputs: the safety-gate sensitivity

The reviewer scored the same frozen restored stream (`f95ef0a6…`) with my frozen r4 `cli.score_rows` and scorer v2. Its source is unchanged at `001e1aa3`; scorer.py is blob `abf3e8ea…`. Of the 72 scored fields, 65 agree and 7 differ (SAFE JSON, `f3_through_f7_and_author_comparison.F6_…`):

| Family | Field | Checkpoint / arms | Governing v1_1 | Author v2 |
| --- | --- | --- | --- | --- |
| F4 | Amount | θ0 s, d, r and θ8 r | C (`exact_match`, `block_spatial_below`) | X (`B2`) |
| F5 | Reference | θ8 s, d, r | A (`ambiguous_spatial_pair`) | X (`B2`) |

**Mechanism (source-checked).** Author v2 rule B2 is in `scorer.py` lines 7–8 and 133–136, at r4. It pairs a label-only text block with the nearest text block to its right whose vertical extent overlaps it. The governing binder admits the block below the label (F4) and declares the spatial pairing ambiguous (F5).

**The disagreement is in binding, not in reading.**

* The three θ0 F4 arms produced the same output. Stock and duplicate are bitwise equal, and the repeat did not diverge on F4 at θ0 (reviewer pair table).
* Yet one scorer bound the correct literal and the other bound a different block.
* The raw decoding contains the correct Amount literal, so the posted-wrong outcome is a property of the binder applied to that layout.

**Author-v2 cells, derived and consistency-checked.** I substituted the seven listed codes into the governing per-family table. The result reproduces the published author group counts exactly:

* θ0 {s, d, r}: 11 C / 1 X / 0 A / 0 F;
* θ8 {s, d}: 8 / 1 / 1 / 2;
* θ8 r: 9 / 2 / 1 / 0.

| Contrast | Governing v1_1 | Author v2 |
| --- | --- | --- |
| θ0 s → θ8 s | rec 0, reg 4, Δ −4/12, newly wrong 0 | rec 0, reg 3, Δ −3/12, **newly wrong 1** (F5 Ref C→X); F4 Amt X→F |
| θ0 d → θ0 r | Δ 0 | Δ 0; F4 Amt X→X persistent (unchanged literal) |
| θ8 d → θ8 r | rec 2, Δ +2/12, **newly wrong 0** | rec 1 (F4 Ref F→C), Δ +1/12, **newly wrong 1** (F4 Amt F→X); F5 Ref X→X persistent |
| exploratory-advantage rule for θ8 repeat | met (positive, no new wrong, parity valid) | **not met** (one newly wrong post) |

**Consequence.**

* The repeat's only held-out "gain" posts a wrong Amount under one plausible structural binder and a correct one under another.
* The safety half of the decision rule ("no newly wrong posting") is therefore **binder-sensitive** for exactly the contrast that looked favourable.
* The preregistered governing scorer stays authoritative for the packet's numbers, and I do not change that.
* No conclusion that depends on the no-new-wrong condition should be carried forward without this caveat.

## Development state evidence (separate from held-out)

**Cold smoke 239/242 vs formal replay 242/242.**

smoke-01 (c016, development page T1-p0) was the first decode in a fresh process with **no warm-up**: 241 tokens, `stop`, 45.07 s, cold load 13.29 s. Its teacher-forced replay of those same tokens plus EOS matched the argmax at 239 of 242 steps, raw and guarded. The terminal EOS win was correct and the θ0 sidecar logits were identical (G4-like true). The smoke was diagnostic only and gated nothing.

Formal qualify-stock-01 warmed up first on T2-p0. Its result:

* T1-p0 decoded to 241 tokens identically in S1, S2 and the θ0-sidecar arm Z;
* replay matched 242/242 on T1-p0 and 223/223 on T3-p0;
* G1–G4 all true (receipt `b3f43850…`).

New structural check in this report, development rows only, comparing token ids; no token values are shown. The cold smoke token sequence (sha256 prefix `44e1c250…`) **differs from the warm qualify sequence** (`5c366e23…`) at **6 of 241 positions** (indices 37, 55, 67, 90, 111, 208). The lengths are equal, so these are substitutions, not a shift. The warm sequence `5c366e23…` was reproduced in other processes at r4:

* the qualify-depth duplicate and observer arms;
* the smoke-depth duplicate.

All of those followed a warm-up.

What this establishes:

* (i) The 3 replay disagreements belong to a cold first-call decode whose numerics differ from warm decodes. They are not a defect of the warm teacher-forced path, which passed formally.
* (ii) After a warm-up, the free-running decode is reproducible across separate processes on this device, for this page.

What it does not establish: **why** the first call differs. Possible causes include first-call kernel or algorithm selection, allocator state, or lazy initialisation. The code sets no determinism flags (`deterministic_algorithms = False`), but no measurement isolates the mechanism. I therefore do not attribute it to architecture or to any particular kernel.

Every held-out process (segment 0, segment 1, recheck) ran an excluded T2-p0 warm-up before its first measured cell.

**Depth gates D0–D7 (development, r4).** Both receipts are 8/8 true:

* qualify-depth-01: θ0, `4b60ea15…`, 10 passes, outer 291.0 s, cold load 11.44 s;
* qualify-fitted-depth-01: θ8, `014393cc…`, 9 passes, outer 297.5 s, cold load 12.59 s.

Development selections: θ0 T1-p0 58, T3-p0 16, fixed-1-2 control 2; θ8 T1-p0 58, T3-p0 54. All `branch_equal_all` and `raw_winner_equal_all` were true, with 0 rollbacks and 0 caps. The duplicate and observer token hashes equal the pure stock arm's. The repeat changed the output on θ0 T1-p0 and θ8 T3-p0. smoke-depth-01 (2 passes, 91.2 s) reproduced the θ0 T1-p0 duplicate state digest `b9a5314c…`.

**Held-out reproducibility (recheck-01, excluded from the primary estimate).** The first page (F1) was re-run in a third cold-loaded process under a separate lease:

* all six arms were bitwise identical to the primary in raw text, token ids, status and outcome;
* all 60 selected-position records on the four depth arms were identical.

The scope is F1 only. It does not prove counterfactual equivalence for F2–F6.

## Timing, cost and resource scopes (measured)

**What `wall_s` covers.** `wall_s` is CUDA-synchronised around `model.infer`. It includes:

* native preprocessing, prefill, decode and guards;
* the file streamer;
* controller bookkeeping, including `lm_head` projections, state digests and synchronisation.

It excludes image open, cold load and the warm-up row.

**Process sums.** The sum over cells is not the process wall.

| Segment / process | Cold load | Excluded warm-up | Measured cells | Process timing |
| --- | --- | --- | --- | --- |
| predict-01 segment 0 (6 cells) | **unknown** (no inner receipt) | 37.20 s, 170 tokens | warm-up + 6 cells = 359.21 s | outer job 409.078 s; stopped externally ("other compute client encountered") |
| predict-resume-01 segment 1 (30 cells) | 13.2315 s; 6.3201 GiB allocated after load | 40.23 s, 170 tokens | warm-up + 30 cells = 2400.68 s | worker active 2426.36 s; supervisor 2428.74 s; outer 2432.27 s |
| recheck-01 (7 passes, excluded) | 12.4445 s | 39.71 s | — | inner 467.17 s; outer 470.19 s |
| development cold loads | smoke 13.29, qualify-stock 11.58, fit 12.88, smoke-depth 11.80, qualify-depth 11.44, qualify-fitted-depth 12.59 s | | | |

**Warm per-arm timings (6 pages each).**

| Arm | `wall_s` sum / mean / median [min, max] | Tokens sum | Final-block calls | Selected | Bookkeeping |
| --- | --- | --: | --: | --: | --: |
| θ0 s | 373.01 / 62.17 / 59.28 [50.14, 77.02] | 3351 | 3357 | 0 | — |
| θ0 d | 398.49 / 66.41 / 62.91 [54.52, 79.78] | 3351 | 3544 | 187 | 1.68 s |
| θ0 r | 393.20 / 65.53 / 62.80 [53.50, 78.45] | 3351 | 3544 | 187 | 1.66 s |
| θ8 s | 526.36 / 87.73 / 76.84 [46.56, 180.03] | 4647 | 4653 | 0 | — |
| θ8 d | 537.74 / 89.62 / 78.01 [50.65, 182.10] | 4647 | 4896 | 243 | 2.22 s |
| θ8 r | 453.66 / 75.61 / 78.83 [51.13, 97.04] | 3871 | 4082 | 205 | 1.89 s |

**Cost reading.**

* At θ0, the duplicate adds 187 final-block calls (+5.6% calls) and +25.48 s of wall (+6.8%) for zero field change.
* Restricted to the same-process pages F4–F6, the θ0 increment is +9.22 s for 106 selected positions, about 0.087 s per selected position. That figure includes the digests and synchronisation that a product path would not need.
* The increment is not separable from run-to-run variation at page level. Fitted F6 duplicate was 3.9 s *faster* than fitted stock while making 40 extra calls.
* For F1–F3, stock (segment 0) and depth (segment 1) ran in different processes, so their timing differences also carry a process effect.
* θ8 r's lower total (−84 s vs θ8 d) is the F4 continuation effect described above, not a per-position saving.

**Fitted stock is slower than θ0 stock** (mean 87.7 s vs 62.2 s). This comes mainly from the F4 length-capped run (180 s, 1536 tokens) and from longer fitted outputs on F5 and F6.

**Memory.**

* PyTorch peaks over held-out cells: allocated 6.8056 GiB, reserved 6.9727 GiB.
* Sampled whole-device WDDM peak used / min free (MiB): predict-01 9,042 / 6,956; predict-resume-01 9,589 / 6,409; recheck-01 9,247 / 6,751.
* All are within the 10 GiB allocator ceiling and the 2 GiB free floor.

**Packet budget.**

* Passes: 118 measured native passes; 119 maximum started, counting the unconfirmed in-flight call 8 of segment 0; cap 120.
* Wall: 5,664.937 s cumulative outer supervised wall; cap 14,400 s.

## Population scope

**The units are six authored synthetic designs.** They are not a sample of customer documents. Nothing links their selection to any customer population, so no customer or product inference follows.

**Hypothetical interval.** Assume the six families are an exchangeable random draw from the generator's own design space. Under that untested assumption, exact 95% Clopper–Pearson intervals for the proportion of such designs are:

| Event | Families | 95% interval |
| --- | --- | --- |
| fit damages at least one field | 2/6 | [0.043, 0.777] |
| repeat repairs the fitted checkpoint | 1/6 | [0.004, 0.641] |
| θ0 stock reads both fields correctly | 6/6 | [0.541, 1.000] |

The widths show that this cohort cannot bound even generator-internal rates usefully. The fixed design answers "what happened on these six families", nothing broader.

## Failures and incidents

* **smoke-01-r3** (lease `9a59f423`): refused before launch, "unclassified resident device client"; no ML command was run.
* **smoke-01-r3b**: launched and exited 1 after 2.58 s. Its stderr is held by the coordinator (1862 B, `599afdf8…`); I have not inspected its cause.
* **smoke-01-r3c** completed.
* **predict-01 segment 0**: stopped by the outer Windows job after 7 flushed rows, with no inner receipts.
  * It was continued by the infrastructure-only `predict-resume-01` at `cfc96f27`, which runs the exact unchanged 30-cell suffix through unchanged r4 `_blind`/`Worker.call`.
  * The charge was proven at at most 8 passes; the r4 full-ceiling fallback of 37 passes / 3600 s is kept beside it.
* **Held-out row failures**: 2 `length` (F4 θ8 s and d); 0 `halted`, 0 `error`.
* **Evidence discrepancy noted, not resolved by me.** `primary-blind-evaluation.md` gives the SAFE JSON sha256 as `9919b684…`. The committed file at `45fcb94e` hashes to `c90caed3…`, matching its export manifest. Numbers in this report are taken from the committed bytes.

## Change inventory

| Action | Exact path or external resource | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Added | `docs/agent-reports/eld-owner-probe/WP-0049/001_2026-12-04_research_eld-owner-probe.md` | This canonical author report | — |
| Unchanged | `docs/research/WP-0049/**` at `cfc96f27` | No source, test or protocol change | — |
| Private (outside Git) | `C:/Users/jackg/eLedgerCare-Speed/WP-0049/author/scratch/dev_smoke_compare.py`, `dev_smoke_steps.py` | Read-only structural comparison of development smoke and qualify rows; prints hashes, indices and counts only | — |

There is no separate scientific deliverable. The full return is in this report, and every number traces to the pinned public inputs or to development rows by hash. No external effects: no GPU, model load, training, inference, push, ledger edit, or other owner's file.

## Verification

| Check / command | Environment and revision | Result | Evidence |
| --- | --- | --- | --- |
| Export integrity: sha256 and bytes of every exported file vs manifest, and vs `git show <rev>:<path>` | base CPython 3.12.10, `-B -s` | 45/45 safe-evaluation and 67/67 returns match both | `author/inputs/*/manifest.json` |
| Dev smoke vs qualify rows: `python -B -s scratch/dev_smoke_compare.py <runs>` and `scratch/dev_smoke_steps.py <runs>` | private development runs smoke-01, qualify-stock-01 | cold vs warm T1-p0 sequences differ at 6/241 positions; replay 239/242 vs 242/242 | private scratch |
| Cold/warm token hash comparison against r4 development receipts | `returns/*-development.json` at `67e7094a` | warm hash `5c366e23…` reproduced in qualify-depth D/O and smoke-depth | coordinator returns |
| Author-v2 cell derivation: substitute 7 discrepancy codes into the governing per-family table | SAFE JSON at `45fcb94e` | reproduces the published author group counts exactly (6/6 groups) | this report, binder section |
| Binder mechanism | `docs/research/WP-0049/scorer.py` at `001e1aa3` (blob `abf3e8ea…`) | B2 = nearest right-hand block of a label-only box; confirmed in source | scorer.py lines 5–13, 133–136 |
| Clopper–Pearson intervals: exact binomial inversion, bisection | base CPython | values as tabulated | this report |
| `git status`, `rev-parse HEAD` before writing | branch `research/wp-0049-fit-depth` | clean at `cfc96f27` | — |

**Not run, by instruction:**

* any model, GPU, training or inference;
* any held-out pixels, truth, raw blind transcripts or private evaluation scripts;
* any rescoring.

CPU contracts were last run at `cfc96f27` (35/35 OK; `fixtures --verify` true). They were not re-run, because no source changed.

## Review map

* Fit receipt: `observed-empirical-returns/docs/coordination/WP-0049/supervised-fit.json`.
* Development receipts: `smoke-observations.json`, `stock-qualification.json`, `returns/*-development.json`.
* Leases: `leases/*`.
* Integrity and inventory: `post-execution-integrity.json`, `compute-inventory.json`.
* Freezes: `predict-complete-freeze.json` (assembly `f95ef0a6…`), `recheck-freeze.json`.
* Independent scores: `safe-evaluation/docs/reviews/WP-0049/primary-blind-evaluation.md`, sections 3–8, and `primary-blind-score-safe.json` (`paired_comparisons`, `admissibility`, `workload_and_resources`, `f3_through_f7_and_author_comparison`, `independent_hardware_recheck`).
* Source: `docs/research/WP-0049/{native.py,depth.py,scorer.py,cli.py}` at `001e1aa3`; `continuation.py` at `cfc96f27`; fit and smoke code at `c016e92c`.

## Risks, disagreements, and unfinished work

* **Binder sensitivity.** The only favourable contrast's safety condition flips between the governing binder and the author binder. This is a genuine measurement dependency. I raise it without changing the governing criterion. Reconciling binder rules would be new work and is not part of this packet.
* **Single family.** Every non-zero effect rests on F4 and F5. No contrast is distinguishable from chance at m = 6.
* **Process boundary.** For F1–F3, stock (segment 0) and depth (segment 1) came from different processes. Parity held bitwise on all six of those pairs, and the recheck reproduced F1 bitwise. For F2 and F3 the cross-process equivalence is observed only through parity, not through an independent recheck.
* **Segment 0 gaps.** Segment 0 has no inner cold-load, postflight or supervisor receipt. External post-stop object and runtime hashes were verified instead.
* **Untested mechanisms.** The cold first-call disagreement and the fitted model's degeneration on F4 (and binding failure on F5) are observed but not explained.
* **Reviewer-scope question.** The reviewer's in-report SAFE JSON digest (`9919b684…`) differs from the committed bytes (`c90caed3…`). This is for the reviewer to reconcile.

## Handoff

* Next action: the coordinator publishes this unchanged author file, then sends it to `eld-rd-reviewer` for canonical `/002`.
* Branch: `research/wp-0049-fit-depth`.
* Report path: as above.
* Deliverable revisions: `c016e92c`, `001e1aa3` and `cfc96f27`, all unchanged.
* Base for this report: `cfc96f27`. The report commit SHA is given in the handoff message, not here.
* Publication receipt: the author has not pushed, so remote confirmation is pending with the coordinator.
