# WP-0121 / 001: Pre-run source review of conditional rollback

- Report path: `docs/agent-reports/eld-owner-probe/WP-0121/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0121 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` as reported by the environment. Effort xhigh was requested and is not exposed to me.
- Execution environment: Claude Code CLI, session `5b00da44-30e2-4ed0-9962-8fb86d2a7c19` as supplied by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T01:33:01Z (start)
- Repository / branch: jackgumpe/eledgercare · review/wp-0121-runtime · w121-claude
- Base and inspected revision: `6250d40dc39e17768a52696ac99c9635cc66c36c`
- Status: accepted
- Next owner: eld-coordinator

## Decision

**ACCEPT for this bounded run. I found no source blocker.** The native cleanup path was not available to me, so its behavior remains an assumption. The sole chair release is still required.

## Findings

- **First alarm.** The attempt is cancelled inside the page guard, before the restart ID is selected (`probe121.py:216`). The candidate comes only from that request's own prefix and fork scores. If no second survivor is certified, B continues.
- **Second alarm.** Stage 1 cancels without a new candidate. Stage 2 cannot cancel, and its history and events must match the first attempt through the restart. The loop allows three attempts per F request, or 20 for the suite.
- **Equality.** Replayed IDs are checked at each step through the fork. Full scores, masks and guard state are compared at recorded decisions only.
- **Emission.** Returned IDs are checked against every recorded choice and the decoded text. If native code swallowed the cancellation, the final audit would reject the attempt.
- **Supervision.** The lease keeps the WP-0119 device, lock, disk and time controls.

## Verification

| Operation performed by me | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `sha256sum` on offline inputs | Pass, no output |
| `options121_test.py` | 8 tests pass |
| `state121.py` | Pass, constructed cases only |
| `check121.py` | Pass. Second and horizontal choose 262 on both wide layouts. Prior stays at 343. |

`check121.py` also audits the archived newline and restart as a cancelled attempt. No archived scores exist after 262 on the wide layouts, so recovery there is untested.

I read the WP-0118 and WP-0119 sources named in dispatch, `rules114.py`, `recount121.py`, `state.md` and the earlier findings in the worktree. Other WP-0121 sources came as supplied readings.

## Chair checks before release

These need no source change unless one fails.

1. Record a passing `cpu121.py` run at this source. I could not run it, and I found no receipt here.
2. Confirm that `grade118` accepts the case name `prior`. WP-0118 called that input `moved`, and `recount121.py` passes the new name. The grader is absent here.
3. Confirm in the native source and observer that an exception clears request state and yields the counts `check_partial` expects.

## Limits, not blockers

- This sparse worktree lacks the native generator, observer, `activate` and `run_infer_multi`. The live prompt check at `probe121.py:147` is also skipped in CPU mode. The mismatches I traced would stop the suite, but matching fork scores cannot prove that all hidden state was reset.
- By my count, known interventions use at least 28 of 48 events, or 32 if both wide layouts alarm twice. Other repeats add to that. Exhaustion ends the suite, and A runs last.
- A replay mismatch during an attempt leaves only a short failure message. That attempt's scores are lost. Saving them would help a later version.
- The post-run audit reuses the live selector. /002 should recompute choices separately.

No denials occurred. I ran no model, device, tokenizer or raster work and changed no files.

## Handoff

eld-coordinator publishes this report, completes the three checks and decides the release. /002 reviews outcomes.