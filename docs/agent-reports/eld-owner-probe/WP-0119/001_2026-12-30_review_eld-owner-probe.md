# WP-0119 / 001: Runtime and source preflight for the wider matched pair

- Report path: `docs/agent-reports/eld-owner-probe/WP-0119/001_2026-12-30_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0119 report 001
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: requested `claude-opus-5-6` at xhigh. The session reports `claude-opus-5-6`. Effort is not exposed.
- Environment: Claude Code CLI, session `f1e17e10-7e1a-4a31-909f-1c4c8640b608` per dispatch
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-30T00:33:44Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0119-runtime`
- Base and inspected revision: `baba97d31d8c427749660f3eb0fc1fcadc7d7ee6`
- Status: accepted
- Next owner: eld-coordinator, /003

## Disposition

**Accepted** for one supervised diagnostic release at this exact revision. I found no release blocker. This is an independent review of source I did not write.

## Checks

| Operation | Result |
| --- | --- |
| Branch, status and HEAD, before and after | Expected revision, clean |
| Listed `sha256sum` check | Passed, no output |
| `check119.py` | 5 tests passed |
| `challenge119.py` | Completed, matching the supplied `cpu.txt` |

The dispatch supplied the routing, plan, probe, worker, lease and scorer text. I separately opened the checkpoint guards and generation loop, the WP-0118 layout, scorer and findings, the WP-0086 input validator, and the WP-0119 recount and challenge sources.

## Findings

**Native guards.** The probe's match range equals the checkpoint's 35-gram loop, including the 990-step limit. The page guard runs second. The wrappers call both original functions, compare the tensor after each stage and restore them on exit.

**Gate.** It needs one unique pair after order 701 on pages one and two, with space leading under the page rule and blocked. Truth identifies the site only after native output is complete. It never enters the selector. A viable native winner still qualifies, so the gate tests exposure and not treatment success.

**Skipped slots.** If only moved qualifies, the worker runs 0, 1, 4 and 5. The supervisor, final deadline and recount all use that list and record 2 and 3 as skipped.

**Attribution.** The scorer compares recorded vectors through the first differing ID and marks an earlier change as unpaired. After A restores the space, it checks that the old next ID is blocked and records whether that ID led before the ban.

**Release.** The lease binds this review, source, inputs, device, disk and time window. The byte classifier is not imported by the probe, worker or lease.

## Limits that do not block release

1. A copy loop could exhaust the 48-event budget inside generation. The suite then stops before that request's output or scores are saved. Report it as an attempted failure with lost detail.
2. An abnormal stop or wrong page count is saved, then fails validation and ends the suite. The recount accepts only complete suites. /003 must report that request as failed and later slots as not started, separate from gate skips.
3. A merged order, a changed left coordinate or a split header is a missed trigger. B's abstention is a valid outcome. Neither shows safety.
4. Two related synthetic windows support no accuracy or speed estimate.

## Not run

I did not run tokenizer, raster, tensor, model or device checks. `cpu119.py` and the layout and byte unit tests rest on the chair's `cpu.txt`. I did not open the witness class source. I relied on its validator and earlier use. No commands were denied.

## Handoff

No source correction is required. /003 should bind the published report and receipt, repeat the live admission checks and issue the separate lease. Any change to the bound source needs a new review. /002 reviews the evidence before disposition. This report is my only deliverable, and I edited no files.