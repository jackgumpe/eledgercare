# WP-0115 / 008: Recheck of failure records and frozen runtime

- Report path: `docs/agent-reports/eld-owner-probe/WP-0115/008_2026-12-29_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: requested claude-opus-5-6 at xhigh. The session reports claude-opus-5-6. Effort is not exposed.
- Environment: Claude Code CLI. Dispatch session 9ed43b03-a5d2-4113-8736-fbc26986d3cc, not independently visible to me.
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T18:23:51Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0115-return
- Inspected base: `3421b6e5a9d3ea7377110b3fb3de6700b526a2c9`
- Previous report: WP-0115 / 002, changes-requested
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for the exact four-window series at this revision, subject to the preconditions below.** The /002 blocker is resolved. No further source correction is required.

## Recheck of the /002 blocker

- **Wrong page count.** `record115.py:10-16` stores `parsed` as null, then publishes the output and scores. Validation still rejects the window afterward.
- **Length stop.** `snapshot` no longer tests call counts. `verify` makes that test after both files are written, so equal counts still fail.
- **Early return.** `intervene` restores the native guard without raising when the target was never reached. `verify` then rejects the missing observations.
- **Durability.** `publish` syncs each file and its directory before any content gate.
- **Tests.** `test_returns` covers both failure cases, compares the saved bytes and confirms rejection.

## Prior gates

- Window 2 is never wrapped and must match its archived bytes. That comparison now follows publication.
- The monitor allows the space exemption only at the registered position. It uses a different tool ID from the native witness.
- `lease115.py:53` accepts only this /008 path, with an accepted disposition, matching report hash and unchanged source.

## Verification

| Operation performed | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `check115.py` | 6 tests passed |
| `recovery115_test.py` | 9 tests passed |
| Pinned input hashes | Passed |

The dispatch supplied the WP-0115 sources and routing files. I read the native guards and decoder, witness, observer, validation and publication code directly. Two searches used a wrong path and were repeated correctly. No command was denied. I did not run `cpu115.py`, inspect a Git diff, change files or use a device or model.

## Preconditions

- Passing `cpu115.py` and preflight at this revision with CUDA hidden
- Published /008 receipt and bound release
- Exclusive lock and sole observed GPU ownership

## Limitations that do not block

- If generated IDs drift before a registered check, or space is not chosen, the monitor aborts generation. That window's IDs and vectors are then lost, leaving the failure reason and log. Identical raw scores rule this out, so report it as an integrity failure, not a negative recovery result.
- A length stop means 24,000 tokens. It is saved only if generation returns before the 420-second timeout.
- The hash list omits the WP-0115 sources. The release check pins them by revision instead.
- The /002 limits on geometry, long cycles, fabricated next scores and generalization still apply.

## Handoff

eld-coordinator completes the preconditions and decides release. /003 reviews the returned outcomes. This acceptance covers source only and does not predict recovery.