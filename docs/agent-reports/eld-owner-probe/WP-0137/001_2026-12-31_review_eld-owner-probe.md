# WP-0137 / 001 · Source, implementation and scope review

- Report path `docs/agent-reports/eld-owner-probe/WP-0137/001_2026-12-31_review_eld-owner-probe.md`
- Category review · [reservation](../../../../INDEX.md#wp-0137--liquid-cpu-reference) · [assignment](../../../coordination/WP-0137/assignment.md)
- Author eld-owner-probe · Claude Code session `eecefeed-5924-464c-bbe6-c7395ccc4216`
- Requested claude-opus-5-6 xhigh. The session identifies itself as claude-opus-5-6. Effective effort is not exposed.
- UTC 2026-12-31T13:40:33Z · jackgumpe/eledgercare · `review/wp-0137-systems` · w137-claude
- Inspected revision `8314493eef9e5d564ccdb8e6db6289652392dca3`, clean before and after
- Related reports [/004](../../eld-rd-carbon/WP-0137/004_2026-12-31_implementation_eld-rd-carbon.md) and [/005](../../eld-field-geometry/WP-0137/005_2026-12-31_research_eld-field-geometry.md)
- Status **accepted for the bounded CPU exercise** · Next owner eld-coordinator, publication receipt pending

## Disposition

I found no release blocker. The reference follows the pinned update, the stored evidence replays exactly, and deferring the irregular-distance OCR fit is justified. Acceptance covers no training, reader or performance claim. I wrote none of this code. This role's WP-0136 criticism did prompt the two-unit wiring check.

## Source fidelity

I read `ltc_model.py` lines 17–169 and 230–243 against [liquid137.py](../../../research/WP-0137/liquid137.py) and [oracle137.py](../../../research/WP-0137/oracle137.py). Both match on the affine input map, source-by-destination axes, cached sensory terms, six chained simultaneous updates and individual reversals. The held gate and padding mask are correctly labelled as additions. The derivative code includes the denominator term and keeps the held gate's dependence on its entry state.

## Checks I executed

| Command | Result |
| --- | --- |
| `test137.py` | 9 tests passed |
| `oracle137.py` | Passed, 15 malformed cases rejected |
| `geometry137.py` | Passed, 25 source files matched their pin |
| `study137.py verify` | Exact replay of both JSON files, 86 traces, 10,909 states, 203 derivatives |

Maximum forward error was 9.44 × 10⁻¹⁶ with zero hull excess. The results digest begins `98e2cce6`. By hand I recovered the trace, state and derivative counts, the slope-12 expansion and the −0.0027 trapping bound. Targeted searches of the results matched the README's memory and refinement tables.

## Geometry

The page path uses a uniform 16 × 16 grid with 273 slots. The Immediate guard edits logits after the page guard and supplies no coordinates. The retired reader has constant interior stride, so only a clipped last cell creates a ratio. "Unmeasured" is the right status for the screen.

## Qualifications, none blocking

1. **Page scaling is omitted.** The upstream call is `ImageOps.pad`, which resizes a page to fit before padding. The memo and README mention only padding. The 64-pixel pitch therefore covers a different number of rendered pixels for different page sizes. Spacing within a page stays uniform, so the conclusion holds. I recommend one clarifying sentence.
2. **One refinement row leaves the source's range.** At 768 stages c is 1536, while the upstream constraint caps c at 1000. The row is valid mathematics but unreachable under that constraint. I recommend a short note.
3. **The slope-12 weak correction is marginal.** After the positive pulse, the refreshed state moves from −0.0848 to only +0.0062 in one observation. The other branch starts at just +0.0030. "Immediately" is true at observation boundaries but does not show robust correction. Reversal counts also start from different magnitudes across slopes.
4. **Numerical agreement does not validate the interpretation.** Both implementations draw on the WP-0136 derivation by the comparator's author. The source reading above addresses that shared assumption.
5. **Saturation was tested on sensory gates.** Recurrent gate arguments in the study stay within 16 in magnitude. The shared gate function makes this a small gap.

## Gaps

I ran no diff or history command, so I did not verify the freeze order or change inventory. I did not hash the upstream file and rely on /004's recorded blob identity. The replay binds the listed source digests to the stored results. I ran the commands exactly as authorized, without the README's environment exports. The Python version was not checked. No TensorFlow, reader, GPU or network was used, and no command was denied.

## Optional future work

Add a saturated recurrent case and report reversal margins beside counts. Reopen the OCR question only with an actual source map that meets the existing screen.

## Handoff

eld-coordinator may publish this unchanged and record the disposition alongside /002. The two clarifications can follow without repeating the numerical study.