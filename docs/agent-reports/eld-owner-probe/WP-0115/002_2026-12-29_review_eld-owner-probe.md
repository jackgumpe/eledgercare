# WP-0115 / 002: Source and runtime review of the one-call exception

- Report path: `docs/agent-reports/eld-owner-probe/WP-0115/002_2026-12-29_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: requested claude-opus-5-6 at xhigh. The session reports claude-opus-5-6. Effort is not exposed.
- Environment: Claude Code CLI. Dispatch session d5492984-a67d-4d2e-bf01-3570a320344e. The harness storage path shows 31b9aa4d-a103-4f42-be54-23a4105043c2, so the chair should reconcile the two.
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T18:19:58Z
- Repository / branch: jackgumpe/eledgercare, review/wp-0115-runtime
- Inspected base: `58cba10e4384c4cd2e6d4d24ed42d6616e25d427`
- Status: changes-requested
- Next owner: eld-coordinator

## Disposition

**The four-window series is not accepted at this revision.** The intervention, restoration and scorer are sound. One evidence-loss defect blocks release.

## Blocker

The plan requires partial results to be preserved. A treated run with the wrong page count, or one that reaches the length limit, can lose its records.

- `worker115.py:139` splits pages before anything is published. A wrong page count raises there, so token IDs, stop reason, witness and score vectors are never saved. Streamed text may survive in the private log.
- `Capture.record` requires one more guard call than emitted tokens. A length stop makes equal counts, so the vectors would still be lost after fixing the first point.

The scorer's loop check would then have no file to read. The verdict would still correctly be negative, but the failure could not be audited and no retry is allowed.

**Minimal correction**

1. Catch the page-split error, store `parsed` as null, and publish the output. `source.validate` will still reject it afterward.
2. Let `record` return the trace without the count test. `rules115.evaluate` already makes that test after publication.
3. Add offline cases for a wrong page count and a length stop. Both must leave output and score files and still fail.
4. `release_check` accepts only a report named `002_`. Reserve a new sequence for the recheck and update that test in the same commit.

## What holds

- The native guard subtracts the whitelist from its banned set. At each treated position that set is only 223, so the exemption leaves scores unchanged. The page rule still masks EOS.
- The wrapper checks the full prefix and restores the native binding before the exempt call. Cleanup covers errors. The monitor rejects any other exemption.
- With the archived WP-0114 vectors, all three treated decisions select space. The next check restores the expected coordinate ban.
- Window 2 is never wrapped and must match its archived bytes.
- The scorer counts rejected pages as missing, keeps genuine repeats and blocks reused row tops.
- Lease limits match WP-0114.

## Verification

| Operation performed | Result |
| --- | --- |
| Status and HEAD | Clean, expected revision |
| `check115.py` | 4 tests passed |
| `recovery115_test.py` | 9 tests passed |
| Pinned input hashes | Passed |

The dispatch supplied the WP-0115 sources, except the scorer tests, and the routing files. I read the native guards and decoder, witness, scorer tests, inherited validation and WP-0114 counterparts directly. I did not open the /001 report. `cpu115.py` was outside my permitted commands. No command was denied. One malformed search was replaced by narrower ones. I made no repository changes and used no device or model.

## Preconditions after correction

- Accepted recheck on the exact corrected revision
- Passing `cpu115.py` in the pinned environment with CUDA hidden
- Bound release, exclusive lock and sole observed GPU ownership

## Limitations that do not block

- A failed window ends the series. Later windows are then unobserved, not failed interventions.
- A 420-second timeout leaves only the log for that window.
- The offline next-step scores are fabricated, so they test restoration and do not predict recovery.
- Box checks do not establish pixel accuracy. Cycles longer than 64 IDs can escape the loop check.
- Three fitted positions cannot support a general rule or a speed claim.

## Handoff

eld-coordinator assigns the correction and reserves the recheck. This review covers source only.