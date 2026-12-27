# WP-0098 / 002: Source and runtime review of the live history overlap diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0098/002_2026-12-27_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0098 row 002
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: runtime reports `claude-opus-5-6`. xhigh requested, effort not exposed
- Execution environment: Claude Code CLI. Dispatch session `39ae672d-4e6e-4958-b1f2-b5e4ec446966`. Local tool storage shows `e3f5a861-4b2c-451d-8d87-8ca752cf4e6c`, for the chair to reconcile
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-27T07:11:52Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0098-runtime`
- Base and inspected revision: `47d449a10ae3451f458f95ac4f72d0bce0aeb5cd`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for one separately bound, finite live diagnostic.** I found no release blocker and require no source correction. This is independent review. I wrote none of the WP-0098 source.

## Verification

| Check | Result |
| --- | --- |
| `git rev-parse HEAD`, `git status --short --branch` | Exact base, clean before and after |
| `python3 -I -B docs/research/WP-0098/check.py` | PASS |
| `python3 -I -B docs/research/WP-0098/host_test.py` | 5 tests OK in 13.307 s |

The dispatch supplied the WP-0098 source and model excerpts. I separately read the history, rolling index, clock, witness, observer, router replay and component files. No command was denied.

## Findings

- **History.** The helper receives one reset and then one committed ID per future choice. Both scan forms match the original function on saved and constructed histories, including nonempty masks and expiry.
- **Submission.** Line 1161 precedes prefill and line 1189 follows the append. The bridge skips submission when the context cap or loop budget prevents another choice.
- **Guard and witness.** Only the issuer writes scores, before the page guard. The replacement takes over the original observer entry, so the stock call count still applies. Both bindings return on normal exit and on an injected failure.
- **Process safety.** The helper stays in the worker's process group, does not inherit the lease lock and sees no GPU. Closing its channel ends it. Timeout and cleanup tests passed.
- **Release gates.** Review pin, unchanged source, sole lock, foreign compute, memory, disk and time limits are enforced. Earlier WP-0092 requests took about 9–13 s and 115–130 s, so ten fit the suite limit.
- **Scoring.** Eligible rows start at prefix length 35, giving 176 and 2,844 decisions per arm. The I−H identity is correct.

## Limits on interpretation

- I found no explicit host read in the decode path before the greedy choice. The guard may therefore run while device work is pending, and an inline scan may already be partly hidden. The early send happens after the choice has synchronized, so its cost may fall on an idle device. Treat the brackets as issuer time, not time saved.
- A ready reply does not show a faster request. One observation per arm cannot support a speed claim.

## Optional, not blocking

- `check.py` does not import `page_worker.py`. Importing it under the isolated interpreter before release would catch a startup error without spending the run.
- A helper failure during a request leaves a log traceback but no history file, and `failure.json` omits the reason for a `ValueError`. Preserve the log.
- The check that CPU time never exceeds wall time compares two clocks. It held throughout the tests, but a tiny mismatch would invalidate the run. Report that as a clock failure, not a wrong mask.

## Not run

I did not run `check.py --torch-cpu`, `report.py`, a worker import, or any model or GPU work. External watchdog and sleep inhibition settings are not in the reviewed source.

## Handoff

The chair should publish this unchanged, run the pinned tensor check, record the review receipt and bind the release to this base. Any change to the guarded source paths needs a new review. Live admission remains the chair's decision.