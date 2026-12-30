# WP-0125 / 001: Runtime review of one-step paired prediction

- Report path: `docs/agent-reports/eld-owner-probe/WP-0125/001_2026-12-30_review_eld-owner-probe.md`
- Reservation: INDEX.md, WP-0125, 001
- Category: review
- Author: eld-owner-probe
- Model / effort: interface reports `claude-opus-5-6`. Effort xhigh was requested, effective value not exposed
- Environment: Claude Code CLI on Linux. Session `2f1ca375-3b49-4e91-afa3-d5c8a4bef87d`, as supplied by dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T05:06:00Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0125-runtime`
- Base and inspected revision: `7fdde92d9f31966281f469ac055f8bc04a79f6de`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accept.** I found no release blocker in the source. This is independent review, and I wrote none of the code. Acceptance does not replace the installed CPU replay, the exact release or the sole lease.

## Findings

**P uses no future information.** The worker passes I only L's view, cut at the first continuation. `route` runs inside I's second guard before that token is returned. It receives no case, text, grade or later ID. Digests are bound after I returns and before A starts. Both `pick` and `soft` are saved, so S stays visible.

**The pair is checked before scoring.** `route` requires equal prefixes, earlier events, raw vectors, masks, guard state and comparison records. `continuation` rebuilds both next masks and defers to I on forced, banned, edited or control decisions. Drift stops the series.

**L is the first-mode branch.** It computes the same candidate record as I, then issues the first choice. Neither arm retries. Hooks are restored in `finally`, and the worker rechecks stock bindings after each successful request.

**Bounds and scoring match the assignment.** I checked the 18 slots, event budget, disk, memory and time limits. Strict page grading is retained, with a normal stop also required.

## Limits on interpretation

1. **The probability score rarely matters to P.** The horizontal candidate always ranks after the first choice, so z_L ≥ z_I. If BLOCK does not win, q is at least 1/2. When neither side restarts, the gap is therefore at least z_L − z_I − ln 2. P can keep I there only if the lead is at most about 0.693. The five archived leads run from 2.4375 to 5.6875. At such leads P means "take LF unless it restarts." Credit any gain to that veto unless a small-lead case occurs.
2. **P can lose a good I page.** A valid LF decimal may still precede a wrong bottom edge. The no-regression rule is essential.
3. **A badly ended L stops everything.** `source.validate` rejects a wrong page count or abnormal stop after saving the output and scores. Later slots do not run, and `recount125.py` rejects the partial series. Report that as incomplete, never as a tie.
4. **Offline replay compares floats exactly.** Run the recount on the same host.

None of these requires a source change.

## Checks I ran

| Exact command | Result |
| --- | --- |
| `git status --short --branch` | Clean, before and after |
| `git rev-parse HEAD` | Matches the inspected revision |
| `sha256sum --check --quiet docs/coordination/WP-0125/offline-inputs.sha256` | Passed |
| `python3 -I -B docs/research/WP-0125/predict125_test.py` | 5 tests passed |
| `python3 -I -B docs/research/WP-0125/layout125_test.py` | 8 tests passed |
| `python3 -I -B docs/research/WP-0125/check125.py` | Passed, five archived picks are I |

Dispatch supplied the main WP-0125 sources and routing files. I separately read `recount125.py`, `parts125.py`, `predict125_test.py` and supporting selector, probe, observer, validation and grading sources from WP-0066 through WP-0124. The WP-0124 lease was searched, not read in full.

## Gaps

I did not run `cpu125.py`, `prepare125.py`, the tokenizer, rasterization, tensors, a model or a device. The input manifest has no WP-0125 entries, so those files rely on the source pin and release references. I could not confirm the size of the archived WP-0124 series. No command was denied.

## Handoff

eld-coordinator should publish this report unchanged, complete the installed CPU replay, then bind the release to this source. Any source change needs another review.