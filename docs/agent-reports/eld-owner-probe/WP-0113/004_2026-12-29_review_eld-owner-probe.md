# WP-0113 / 004: Source and runtime review for the 192-page series

- Report path: `docs/agent-reports/eld-owner-probe/WP-0113/004_2026-12-29_review_eld-owner-probe.md`
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: `claude-opus-5-6` requested and shown by the session. Effort xhigh requested, observed value not exposed
- Environment: Claude Code CLI, session `2c2d5cd8-b7dc-4427-9d43-f9dabc135c55`
- Published by: eld-coordinator, receipt pending
- Timestamp: 2026-12-29T06:03:18Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0113-runtime`
- Base and inspected revision: `08469ce70435d8185d9392b24b6f6125a8b80c0a`
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Accepted for one supervised 278-slot Stock, Eleven, Eleven, Stock series, subject to chair admission.** I found no source blocker. I wrote none of the reviewed code.

## Source findings

The dispatch supplied the routing, plan, protocol, document, register, fixture, clock and scorer text. I opened the supervisor, worker, prechecks and WP-0111 counterparts, plus the inherited replay, projection, cache, witness and router code.

- **Admission.** The first 22 slots come directly from WP-0111. All eleven layers must qualify before generation.
- **Reference.** The first Stock pass uses length zero, which the uncached path ignores. Later passes must match its count, hash and serialized bytes in every window and the joined output.
- **Graph lifetime.** A private router copy receives the 64-window schedule. Router graphs are disposed at window 64, then expert banks close and released memory is checked.
- **Failure stops.** Device, disk, log and time limits are polled about every two seconds. Errors end the series without retry.

## Checks run

| Check | Result |
| --- | --- |
| `precheck113.py` | Passed, with 278 slots, 444 orders and 429 codes |
| `clocks113_test.py` | 8 tests passed |
| `quality113_test.py` | 8 tests passed |
| `offline-inputs.sha256` | All 146 prior pins matched |
| Git status and HEAD | Clean at the assigned revision |

## Admission conditions for the chair

1. **Confirm the launch checkout is complete.** This worktree is sparse and lacks the WP-0066 and WP-0086 coordination files, WP-0077 source and WP-0090 evidence. The worker reads `docs/coordination/WP-0086/rasters.json` only after launch, so its absence would spend the series.
2. **Check free GPU memory above the 10 GiB floor.** WP-0111 sampled a 12,186 MiB worker footprint. Eleven left 464 MiB under the allocator cap, and the new dense lengths are unknown. Exhaustion should stop the run.

## Caveats that do not block

- The release field `controls` hashes the WP-0098 raster file, while the worker loads the WP-0086 file. The source-change guard covers both. Comparing their hashes before release would close the gap.
- The native guard blocks repeated 35-token sequences within 1,024 generated tokens. Adjacent repeated rows may approach that length, though I did not tokenize them. It applies to both engines, so equivalence stays fair. A missed repeat inside a window cannot be blamed on reading alone.
- An Eleven length mismatch can stop before that window is saved. The plan discloses this.
- Scaling WP-0111 times by four gives about 4,454 seconds for the four passes, before loading and qualification. The 9,000-second limit looks adequate.

## Not checked

I did not run `cpu.py`, `fixture113_test.py` or a fresh raster render because they were outside the allowed commands. The precheck validates stored raster hashes without rendering. Live rendering compares them again and stops on a mismatch. No GPU, model or native build was used. No command was denied. Release and source-review records do not exist here yet, so their live values are unreviewed.

## Handoff

This report is the only change. The chair should publish it verbatim, meet the two conditions and bind the release to the inspected revision. Any change to guarded source needs a new review.