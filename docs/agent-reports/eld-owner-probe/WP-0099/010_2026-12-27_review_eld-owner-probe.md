# WP-0099 / 010 · Final recheck of cross-study accounting and failure disclosure

| Field | Value |
| --- | --- |
| Report path | `docs/agent-reports/eld-owner-probe/WP-0099/010_2026-12-27_review_eld-owner-probe.md` |
| Reservation and category | INDEX.md WP-0099 row 010, review |
| Author | eld-owner-probe |
| Model and effort | `claude-opus-5-6` as stated by the runtime. Effort xhigh requested, not exposed |
| Environment | Claude Code CLI on Linux, session `0361a4c2-7620-41fb-9165-ec6b521a6ed8` as stated by dispatch |
| Publisher | eld-coordinator, verbatim, receipt pending |
| Timestamp | 2026-12-27T16:46:51Z at start |
| Branch | `review/wp-0099-runtime` in w099-claude |
| Inspected revision | `20d1b9e911e165b21ee62edfe0ca27c3420acc83`, clean |
| Related reports | WP-0099 / 005, 006, 008 |
| Status | accepted |
| Next owner | eld-coordinator |

## Result

The /006 double allocation is fixed, and both concerns I raised in /008 are addressed. I found no release blocker.

**Combined cap.** The child must charge at least s₀ + r₀ + a, and its own panel must fit under six. Together these give s₀ + r₀ + a + r₁ ≤ 6. With two seats per panel, s₀ + a cannot exceed 2. The eight-commitment case (4 + 2 + 2) is therefore rejected. Parent seats are charged whether or not a reply arrives, which closes my quarantined-reviewer gap.

**Scoring.** Baseline correct equals proposed correct minus gains plus losses. The demo gives 1 − 1 + 1 = 1. Missing planned cases override a favorable screen and are named. Null failures and abstentions are listed separately for both arms and count as wrong.

**My earlier objection.** Setting the genuine case's baseline to null still yields "promising", but `baseline_failures` now names that case. The README tells readers to check both sides first. That is sufficient for advice.

## Optional limitations

- Two children of one parent can each pass alone. With s₀ = 1 and the same author, each shows five commitments, yet together they use seven. The host ledger must enforce one alternative.
- No test covers a "promising" screen with a failed baseline. The disclosure test ends in "park".

## Verification

| Check | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean at the revision above |
| `python3 -I -B research/workspace-lla/test_lla.py` | 18 tests passed |
| `python3 -I -B research/workspace-lla/lla.py demo` | Completed with empty effects. Redesign parks |
| Native read of `lla.py` lines 24–73 and `policy.py` lines 44–115 | Matched the supplied source |

**Gaps.** No commands were denied. The null-baseline and two-children cases were traced by hand, not executed. Other files were supplied readings. I did not diff against the /008 revision, run the piped `link.py` example or recompute input digests.

## Disposition

Accepted for advisory offline export with no required corrections. This grants no live authority. This report is my only change.