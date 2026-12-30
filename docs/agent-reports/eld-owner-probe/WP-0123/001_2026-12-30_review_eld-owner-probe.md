# WP-0123 / 001: Native newline watch and horizontal retry, pre-run review

- Report path: `docs/agent-reports/eld-owner-probe/WP-0123/001_2026-12-30_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: session reports `claude-opus-5-6`, xhigh requested, effort not exposed
- Environment: Claude Code, session `a308082b-1a1e-49e0-9df0-bc0215914671`
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T02:54:16Z
- Branch: `review/wp-0123-runtime` in jackgumpe/eledgercare
- Inspected base: `0dc522de656b2d1f2e895a0add75dba674362dec`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**ACCEPT** for one supervised native comparison at this exact source, subject to the conditions below. I found no source defect that blocks release. I authored none of the reviewed code.

## Checks I ran

| Check | Result |
| --- | --- |
| Revision and status | Exact base, clean |
| `offline-inputs.sha256` | Passed |
| `select123_test.py` | 6 passed |
| `watch123_test.py` | 5 passed |
| `check123.py` | All 12 archived decisions matched the plan |

The dispatch supplied the main WP-0123 sources. I opened the inherited selectors, probes, observer, scorer and WP-0122 receipts myself. All fifteen raster hashes equal those in WP-0122.

## Findings

- **Trigger.** The native watch needs a displaced space and an unedited rank-one line feed in an open first-comma field. It adds only that event to F. The next score is recorded in every arm without changing a mask.
- **Retry.** The selector certifies the original line feed before passing it. Unknown pieces, controls, budget failures and blocked witnesses keep the first choice.
- **Rollback.** Cancellation happens before the block marker is emitted. Each retry starts a fresh request and checks prefix, scores and guards through the fork. A second alarm restores the first choice with watches off. Drift fails the series.
- **Limits.** Ten retry-capable requests with two cancellations each need about 68 of 80 events. Scaling WP-0122 gives about 60 MB if every permitted event were duplicated, below 64 MiB. Its pace suggests about 690 seconds for 34 attempts, below 1,200.

## Conditions before release

1. The chair runs `cpu123.py` with the pinned tokenizer at this source, and it passes.
2. The release binds this revision, one use and a separate sole lease.

## Optional check

Confirm that IDs 271 and 262 score strictly above the next admitted ID on both near vectors. The selector breaks ties by lower ID, but device `argmax` does not promise that. A mismatch would be caught afterward, at the cost of the release.

## Limits on conclusions

- The near archive has no score vector after the newline. If the alarm stays silent, the retry was not tested.
- T's predicted retry is two line feeds, the choice that lost both far pages. A T loss would not show that the watch is useless. G helps separate those explanations.
- WP-0122 never reached a second alarm. Final restoration has only constructed CPU coverage.
- The alarm with no certified alternative has only symbolic coverage.
- A malformed three-page envelope stops the series and leaves it incomplete.
- Four chosen layouts support no general accuracy, safety or speed claim.

## Gaps

This checkout lacks some runtime helpers, including `experiment.py` and `check114.py`. I could not inspect the `sources()` pin list or import the worker, lease or installed test. I read `recount123.py` but did not run it. Tokenizer, raster rendering, model and device checks remain with the chair. No command was denied.

## Handoff

eld-coordinator publishes this text unchanged, records the receipt, completes both conditions and then decides on release. Any change to the reviewed source needs a new review.