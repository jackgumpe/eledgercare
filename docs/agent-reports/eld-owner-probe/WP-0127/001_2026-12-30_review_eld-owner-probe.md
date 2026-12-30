# WP-0127 / 001: Source and runtime review of the immediate-spacing register comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0127/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0127 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Requested model / effort: claude-opus-5-6 / xhigh
- Actual model / effort: session reports claude-opus-5-6 / effort not exposed
- Execution environment: Claude Code CLI, session b8a2da40-cd60-43e8-a445-dc003fb67e6d (from dispatch)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-30T17:55:07Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0127-runtime
- Base and inspected revision: f562e01dd5bff665c62987b2230991ecadc3c451
- Reviewed reports: none read. The /004 and /005 sources and memos were inspected directly.
- Status: accepted
- Next owner: eld-coordinator

## Summary

**Accepted for one bounded execution, subject to the chair's admission.** I found no release blocker and require no source correction. This independent review reports no live result.

## Findings

- **Order and stops.** The schedule is 22 original admissions, four dense Stock windows with I, then Stock, Eleven, Eleven, Stock over 64 windows each, 282 slots in total. An admission difference, dense failure, full-grade failure or token loop ends the series before the next stage.
- **Exact I.** The adapter pins 15 source files and returns the original `Immediate` object. Verification reuses the original code object with a private register schedule. Admissions run without I. Every later window uses it in both engines, and the guards are restored afterward.
- **Denominators.** Dense requires 12 pages, 264 orders, 552 lines, 16 repeated occurrences and a byte-exact w02. Full requires 192 owned pages and 444 page-bound orders, including 30 repeats. The archived register fails both gates on pages 67, 124 and 184, with 378 of 444 orders matched.
- **Comparator.** Later passes must match the first Stock pass byte for byte. The clock includes rendering, I, publication, setup, retirement and joining. Grading falls outside it. The decision rule matches the plan.
- **Limits.** Lock, foreign-process, memory, disk, log and time guards match the assignment. The similar WP-0113 series took about 4,713 s against today's 9,600 s limit.

## Verification

I ran these at the inspected revision.

| Check | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Exact pin, clean before and after |
| `sha256sum --check --quiet` on the offline inputs | Passed |
| `spacing127_test.py` | 7 tests passed |
| `grade127_test.py` | 8 tests passed |
| `check127.py` | Passed |

I also read the WP-0127 runtime sources and the relevant WP-0067, 0086, 0113, 0115, 0118, 0123 and 0124 code. Searches extracted small timing and size fields from archived records. No command was denied.

## Unresolved evidence and optional limitations

1. The full gate rejects short token loops in all 64 windows. I found no archived loop result for the 60 ordinary windows. Their lack of repeated 34-token suffixes excludes periods of 17 or more only. I recommend running `token_loop` on those saved outputs before release, because an existing loop would fail the gate regardless of I.
2. `window` parses page boundaries before publishing. A malformed page count or an exception inside the guard would stop safely but lose that window's raw text and trace.
3. Offline `collect` accepts only dense, full or complete endings. An admission stop needs separate reconstruction.
4. WP-0113 peaked at 12,186 MiB of device memory, while admission requires 10,240 MiB free. More free memory at entry would reduce the risk of a wasted run.
5. I did not run `cpu127.py`. It replaces `emit` with a stand-in, so I combined with Eleven is first exercised live in pass two.
6. Dense recovery on w23 and w42, full recovery, cross-engine score equality and timing remain unmeasured.

## Handoff

The chair should complete the installed checks, consider items 1 and 4, bind the release to this revision and confirm sole GPU ownership. Any source change needs a new review. After the return, /002 reconstructs the results.