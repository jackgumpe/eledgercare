# WP-0122 / 001: Pre-run source review of the byte exclusion and conditional retry

- Report path: `docs/agent-reports/eld-owner-probe/WP-0122/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0122 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: `claude-opus-5-6` as reported by the environment. Effort xhigh was requested and is not exposed to me.
- Execution environment: Claude Code CLI, session `101b281f-eddd-408f-a095-2cd3eee8d147` as supplied by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T02:05:54Z (start)
- Repository / branch: jackgumpe/eledgercare · review/wp-0122-runtime · w122-claude
- Base and inspected revision: `a913990cd97f4d28f4aeb9073eb542ec3ebd1e8c`
- Status: accepted
- Next owner: eld-coordinator

## Decision

**ACCEPT for the bounded trial. I found no safety or scientific blocker in the source.** The chair checks below and a separate lease are still required.

## Findings

- **Byte premise.** A comma closes the UTF-8 state, so an illegal transition after it cannot be repaired by later bytes. Incomplete, added and unknown pieces still stop the search. The vocabulary receipt reports no irreparable token containing `]`, so the damage stays inside the open header.
- **Protected cases.** Control tokens stop the scan before any byte lookup. An undecoded native winner still counts as unknown, so the new rule never creates a trigger.
- **Real ranks.** `record` recomputes the rank from the guarded score vector. Archived scores give 343 for B, newline 201 at rank 10 for U, and 262 at rank 37 for the second and horizontal modes. A restores 223.
- **Rollback.** The native generator creates its cache, ID list and guard state inside each call, and its `finally` block restores settings. The call wrapper does not catch the cancellation. Replay checks IDs through the fork and full scores at recorded events.
- **Supervision.** The WP-0121 device, disk and time limits carry over. The schedule allows 17 requests and at most 10 cancellations.

## Verification

| Operation performed by me | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `sha256sum` on offline inputs | Pass |
| `byte122_test.py` | 7 tests pass |
| `layout122_test.py` | 4 tests pass |
| `check122.py` | Pass, five choices as above |

I read the selector, layout, grading, recount, native generator and observer sources in the worktree. The probe, worker and lease came as supplied readings. I read the vocabulary receipt but did not rerun that audit.

## Chair checks before release

1. Record a passing `cpu122.py` run at this revision. I found no receipt here.
2. Confirm offline that `grade118` accepts the four new case names. It is absent from this sparse worktree.
3. Confirm how a reader error is scored. `retain` stores `None` for the parsed pages, and `grade122.py:12` iterates over them.

## Limits, not blockers

- **Newline count.** `recount122.py:199` can mark a later newline that F was not watching, even if a restart follows. Count only the newline at the first attempt's `fork`, and only when its page passes. The saved records support this without a source change.
- **Budgets.** Exhausting the 80 events, 1,200 seconds or 64 MiB ends the suite. Cancelled attempts are stored twice. Compare these limits with WP-0121 usage, which I could not see.
- **Hidden state.** Matching fork scores do not prove that all hidden state was reset. I did not read `configure_dash_inference`.
- **Inference.** No archived score exists after either separator on the earlier page, so recovery is untested. The four new windows share page images and may trigger no conflict.

No permission denials occurred. Two searches to estimate score record size timed out, and WP-0121 evidence is absent here. I ran no model, device, tokenizer or raster work and changed no files.

## Handoff

eld-coordinator publishes this report, completes the three checks and decides the release. /002 reviews the fresh outcomes.