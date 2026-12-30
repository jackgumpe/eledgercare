# WP-0120 / 008: Amendment check on spacing alone and the earlier loss

- Report path: `docs/agent-reports/eld-owner-probe/WP-0120/008_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0120 row 008
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` as reported by the environment. Effort xhigh was requested and is not exposed to me.
- Execution environment: Claude Code CLI, session `6833a855-9d63-4533-be92-4490865f3f14` as supplied by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T01:14:48Z (start)
- Repository / branch: jackgumpe/eledgercare · review/wp-0120-runtime · w120-claude
- Base and inspected revision: `bad46b3d18b5edf0670c8139b6cc9ce3d5c63fce`
- Previous report: WP-0120 / 001
- Status: accepted
- Next owner: eld-coordinator

## Decision

**Accepted. The amendment resolves my /001 objection, and no correction is required before closeout.**

## Findings

- **Separated modes.** `spacing` stops at a proven-bad byte, as original B does. `horizontal` skips it. Both reject line breaks.
- **Results.** The two modes agree on both wide layouts and the 66-order register. On WP-0118 slot 8, `spacing` stops at rank 9 and `horizontal` reaches two spaces at rank 37.
- **Tests.** Constructed cases and all four saved conflicts cover the difference, including the retained native ID 343.
- **Proposal.** `choices.md` includes slot 8 as an expected loss, 4/6 against A's 6/6. It says A can only be tied on order counts and gives the combined rule its own arm.

## Recommended clarification, not a blocker

The proposal requires no loss against A before broader testing. If slot 8 goes as predicted, spacing alone fails that requirement even if both wide pages pass. Only the combined rule could then advance. Its case on the other three layouts would rest on matching first choices, not its own runs. Jack should see this stated in one sentence.

## Verification

| Operation performed by me | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `sha256sum` on the offline inputs | Pass, no output |
| `rank120.py`, `independent.py` | Pass, output matches the supplied results |
| `test120.py` | 6 tests pass |

I read /001, `choices.md` and `test120.py` in the worktree, and searched `rank120.py` and the WP-0118 findings for the relevant lines. Other sources came as supplied readings.

## Limits

- `independent.py` confirms the slot 8 ranks and bytes but does not run the `spacing` mode.
- The 4/6 forecast assumes a deterministic continuation. Nothing was generated.
- The input manifest still has no WP-0120 entries. Add the `pieces.json` hash at closeout.
- `verification.md` is linked but does not exist yet. The final PDF was not reviewed.
- I skipped the three unchanged contributor scripts, as assigned. No denials occurred.

## Handoff

eld-coordinator publishes this report, then completes verification and the PDF.