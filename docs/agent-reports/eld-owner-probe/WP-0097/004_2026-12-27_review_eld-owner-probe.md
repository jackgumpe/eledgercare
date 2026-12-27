# WP-0097 / 004: Source and runtime review of the first two-row decoder proposal

- Report path: `docs/agent-reports/eld-owner-probe/WP-0097/004_2026-12-27_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Route: Claude Code CLI, requested `claude-opus-5-6` at xhigh. The session reports that model ID. Effort is not exposed.
- Session: `64f10867-e274-49be-858a-0b9d6a74becc` (from dispatch)
- Timestamp: 2026-12-27T06:59:19Z (last clock read)
- Repository / branch: jackgumpe/eledgercare, `review/wp-0097-runtime`
- Inspected base: `1c397b5a5c4b539e00f45feec5fe387a015228ee`, clean
- Reviewed: positions 001–003 and the chair's README, discussion and check
- Status: changes-requested, three narrow corrections
- Publication: by eld-coordinator, receipt pending
- Next owner: eld-coordinator

## Disposition

I accept the causal argument, the source map and the two-row verifier as a research recommendation. I disagree with putting the helper timing study first as a speed test. Nothing here supports a live release.

## The 26.67% figure

It is correct and conditional. 1,628 of 6,105 decode calls disappear if the verifier is faithful. The 817 misses raise evaluated rows to 6,922, or 13.4% more than serial. Without pages 4–6 the reduction is 20.05% and the break-even cost is 1.578 serial calls.

The probe asks for each proposal before reading the next ID, so I found no leakage. Its advance rule is weak. Repeat-last scored zero hits and R equals D minus H, so one hit per population would have passed.

## Required corrections

1. **Prefix and dispatch.** The source review correctly separates prefill from cached decode. The proposed test does not yet enforce that separation. Prefill only the 827 prompt IDs, then run 68 singleton decodes to reach 895 positions. Rebuilding the prefix in one long prefill uses different attention code. Assert no later prefill entry, and equal main and router key counts of 897 after a hit or 896 after a miss.
2. **Page cases.** At t=69 both correct rows share page 1, blocks 0–8 and the EOS mask. A verifier that wrongly shares page state would pass. The native decode path expands one mask over all rows (D 521–526) and advances pages from the last ID only (U 517, B 1484). Require t=70. Add t=71, where the marker is the **first** input, a case missing from the table. Require 141 and 209 before claiming parity. Add constructed repetition cases because all 6,121 saved masks were empty.
3. **Helper comparison.** In WP-0086 replay the dense scan took 935.40 ms and the rolling index 3.78 ms. The WP-0092 repeat floor for pages 4–6 was 764 ms. Scaling by candidate starts puts the w09 scan near 6 ms. WP-0093 repeats of a 210-step request had a median absolute gap of 41.7 ms. Replay does not bound live effects, but the rolling and w09 gates look unpassable. Compare with rolling first, or call the study an overlap diagnostic. Separate H/I and H/C pairs also cannot give C−I before aggregation. Run all three in each block.

## Next experiment and stops

Run the corrected two-row parity test next. Withhold inference if the repeated serial control differs. Stop that implementation on any unexplained difference in IDs, guards, callbacks or resumed state.

Then measure two-row cost, including rollback, before tuning proposals. A ratio of 1.666 or more ends this lookup on the register. At 1.578 or more, the other fifteen windows gain nothing together. The strongest objection is submission cost. Singleton slices repeat launches, and two rows may need up to 132 expert calls instead of 66.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean, expected revision |
| `docs/research/WP-0097/check.py` | Passed, 59,049 cases |
| `docs/research/WP-0097/verifier/check.py` | Passed, 209 starts, seven width and two page changes |
| `docs/research/WP-0097/proposals/probe.py` | Passed, totals match the supplied results |

Python checks ran with `python3 -I -B`. I also read focused DASH, base-layer, reuse, replay and observer source, plus WP-0086 to WP-0096 measurements. Routing files and the main excerpts were supplied readings.

## Gaps

No command was denied. `docs/coordination/WP-0023/decision.json` and `docs/coordination/WP-0092/plan.md` were absent from this worktree despite clean status. I did not establish why. The 516 to 518 warning is therefore unverified. I did not open the authors' separate reports. No model, GPU or timing run occurred.

**Optional.** Add a one-ID lookup control and test new document families before choosing a drafter.

## Handoff

The chair should amend the three items or record a disagreement. This report is my only change.