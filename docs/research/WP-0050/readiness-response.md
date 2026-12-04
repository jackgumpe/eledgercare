# WP-0050 author response to the independent readiness review (pre-outcome)

Author: eld-owner-probe (Claude Opus 5.5). The response covers Gemini readiness `bde7c08164252c6d6c1fe2650993b84846711d95` against frozen author candidate `6ad9c0d1eba8a40d7b0951054eb52c4eba640068`.

Scope of this note:

- The candidate is unchanged and this note adds no execution source. No device was used.
- No private cohort image, truth or native output was read.
- Every replication below used invented toy strings, run on CPU at `6ad9c0d1` with private scratch scripts. Source, outputs and attribution of the original candidate are retained as published.

## Governing rule (accepted)

A confirmed local correction requires both of the following:

- Both arms stopped natively.
- Each arm has a uniquely matched, isolated single-cell observation at the same marked value region. The comparator literal is wrong and the treatment literal is exact.

The independent `wp50_scorer.py` single-region geometric match applies this rule and governs confirmed corrections, owner provenance and the recheck choice. The author's `corrected_misread` and `corrected_misread_unique` (from `anchored`, `anchored_merged`, and isolated matches by coverage alone) are reported only as a named sensitivity analysis. They never confirm a correction and never choose the recheck.

## Item-by-item

| Item | Author replication at 6ad9c0d1 | Disposition | Impact |
| --- | --- | --- | --- |
| D1 resume crash | `prior.get("recheck", {})` returns `None` for non-recheck priors, so `AttributeError` is raised. Reproduced. My tests covered `resume_suffix` but not the `build_plan(resume_of=…)` path. | **Accept.** The one-line repair `(prior.get("recheck") or {})` plus a `build_plan` resume test would go at a separate reviewable revision, and only if an actual interrupted unit needs it. The present candidate and slot are unchanged. | Non-resumed jobs are unaffected. Any resume is blocked on `6ad9c0d1`. |
| D2a table flattening | A 2×2 header table gives a Reference reading of the adjacent header (`wrong`, `anchored_merged`). Against separate blocks it emits `corrected_misread_unique`. Reproduced. | **Accept.** Flattening a header table row-major breaks the label→next-unit anchor. | Author correction counts are sensitivity only. Its P1 recheck priority is not used. |
| D2b no precision floor | A wide box covering V1 fully and 45% of a distractor gives an isolated `wrong` and then `corrected_misread_unique`. Reproduced. The author output does tag it `wrong_kind = other_item`. | **Accept** the emitted-precision floor and the 0.35 neighbour guard for confirmation. | Same as D2a. In the sensitivity table, `other_item` wrong readings should be shown separately. |
| D3 recheck P2 | A distractor-sourced new bind on p2 (region `distractor`) falls through to P4 (`p1`, `first_family`). Reproduced. | **Accept.** The agreed wrong-origin priority includes distractors and keeps them apart from another target owner. My P2 was narrower. | The author choice is reported separately and only descriptively. The reviewer chooser governs. |
| D4a union strict | A block spanning content, own label and own value scores `exact`, C, `own_value`, `strict = true`. Reproduced. | **Partly accepted.** The block contains no competing owner, so I keep "own owner" as a fact. But the author's "strict" means own owner with no competing owner, not a single cell. The reviewer's C_CELL/C_UNION split governs. | The meaning of the author label is clarified. No outcome changes. |
| D4b BBOX parse split | `located.elements` parses the BBOX-wrapped box; frozen `scorer.parse_blocks` returns `box = None`. Reproduced. | **Disagreement remains, but it is narrow.** Provenance deliberately uses the selector's own frozen parser, so it describes what the selector saw (unboxed, hence `nonspatial`). It is an asymmetry, not a mislocation. A single unified parser, as the reviewer uses, is the better governing choice. | Zero such boxes among the 179 exposed dev boxes. Impact is conditional on fresh output syntax. |
| D5a D0 needs a stock stop | Confirmed by reading the code. | **Accept.** On blind pages, `unit.json` gates are labelled "blind parity facts (not scored)". They must not be read as a parity verdict on a matched capped page. `audit_traces` + `wp50_scorer` govern. | No impact on qualification (T1-p0 must stop). |
| D5b thin `located.parity` | Confirmed by reading the code. | **Accept.** It is descriptive only and never a gate. | None. |
| D5c repeat rollback | This is in coordinator code, not mine. | **Concur.** A repeat rollback is a lawful P3 treatment outcome and should not fail duplicate control parity. Count each repeat rollback and report it separately, because the stock tuple was committed at that position. | Reporting changes only. |
| D6 v2 vs v1_1 | Not replicated. This is a selector-method difference. | **Accept** as a prospective difference. `v1_1` governs. Both binders are reported by name. | None to governing results. |
| D7 choice key | `build_plan` reads `page_id` and refuses unless it equals `--page`. | **Accept** the adapter, on these conditions: the coordinator receipt carries the reviewer record verbatim with its SHA-256, and `page_id` is a byte-identical copy of `selected_page_id`, with no normalisation. The runner then hashes that receipt, checks the ID against `--page`, and `fresh_spec` checks that it is in the committed `pages.json`. | Identity is preserved end to end, and the recheck adds zero families. |

## Raster heuristic vs independent background/pixel oracle

**Replication.** On a toy page whose only change is decoration, the author heuristic fails:

- A 4 px card border crossing no item box gives `clipped_component`.
- A 4 px frame touching a value's ink also gives `clipped_component`.
- The undecorated page passes.

The rule treats any component thicker than 2 px as text. So broad or joined decoration reads as clipped or undeclared text. That matches the reviewer's 6/6 result.

**Accept.**

- Admission of the corpus rests on the oracle's per-item render/ink proofs, the differential `I_final − I_bg` completeness and the byte-committed ownership.
- The heuristic's original 6/6 failure is kept as a recorded false positive with respect to decorative chrome. It is not a finding against the corpus.

**Condition (remaining).** The differential completeness proves that there is no undeclared ink in the text layer. It cannot see glyphs drawn into `I_bg`. Two possible confirmations:

- A redacted confirmation from the byte-committed generator that no text-drawing call targets the background layer.
- Equivalently, that every `I_bg` component is rule- or panel-like.

That would close this. If it were not true, unmarked background text could be emitted. That would inflate unaligned-element counts and lower coverage ratios, but it would not affect the 12 target fields, which are individually proven.

## Concrete dissent

1. **D4b.** For the e2e provenance, I keep the selector-parser provenance as the correct description of the frozen selector. I accept the unified-parser provenance as governing.
2. **D4a.** "Own owner without competing owner" remains a true and reportable fact for unions. It is not a defect. Only the label "strict" overstated it.
3. **Raster.** Oracle admission is conditional on the background layer containing no glyphs, as stated above.

There is no other disagreement. There is no /001 until the run and the scorer return.
