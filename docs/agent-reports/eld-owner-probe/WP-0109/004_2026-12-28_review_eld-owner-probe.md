# WP-0109 / 004 · Independent source and runtime review of the five-way projection comparison

- **Report path** `docs/agent-reports/eld-owner-probe/WP-0109/004_2026-12-28_review_eld-owner-probe.md`
- **Reservation** INDEX.md WP-0109 row 004
- **Category** review
- **Author** `eld-owner-probe`, Claude Code session `fcdb3fb8-fe4f-47eb-b508-5cc976ff8994`
- **Model and effort** Requested `claude-opus-5-6` at `xhigh`. The session reports `claude-opus-5-6`. Applied effort not exposed.
- **Published by** `eld-coordinator`, receipt pending
- **Timestamp** 2026-12-28T17:25:02Z
- **Repository and branch** `jackgumpe/eledgercare`, `review/wp-0109-runtime`, worktree `w109-claude`
- **Inspected revision** `b2889c85853d48bd6b777ba37437bb34afcd16cc`
- **Reviewed reports** WP-0109 / 001, 002, 003
- **Status** accepted
- **Next owner** `eld-coordinator`

## Disposition

**Accepted for one finite monitored shadow series at the inspected revision. I found no release blockers and require no corrections.** This session wrote none of the reviewed code. Acceptance covers source and runtime design. Equality on live up weights and any speed gain remain untested.

## Findings from source

- **Kernel reuse.** `up` calls the frozen kernel once on the up bank. `both` makes two separate calls on the gate and up banks. Pointer types, alignment checks and compile options are the same for each, so both uses share the inspected specialization.
- **BF16 boundaries and order.** Slot order stays 6r+s. SiLU, product and down remain native one-row operations, and concatenation follows down as in the packed path.
- **Graph ownership.** Returned stages own distinct storage held by the replay object. Banks outlive their graphs. Original IDs are validated before clamped results are accepted.
- **Eligibility.** Any failed diagnostic removes gate, up and both. Any stage, marker, copy, isolation, recovery or witness failure removes its arm. Timing requires all five arms.
- **Witnesses.** Capture yields 139 gate, 136 up and 275 combined readings from joint replay. The full stage comparison covers split replay.
- **Lease.** The supervisor enforces the proposed time, memory and disk limits, the exclusive lock, device identity and foreign-compute checks. It also binds this review to the source revision.
- **Duration.** I estimate about 70 s of clocked replay from WP-0108 medians, against a 420 s slot limit.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD` | Clean, expected revision at start and end |
| `python3 -I -B docs/research/WP-0109/precheck109.py` | Passed. 40 products, 44 additions, 4,096 triples, 33,410 launches, 275 targets and balanced rotations |
| Search of both `compiled.json` files | WP-0108 and WP-0109 cubin and PTX digests are identical |
| Direct reading | Supervisor, worker, WP-0107 inherited methods, WP-0105 replay, probes, stores and author reports |

## Gaps

`cpu.py` and the author test files were read but not run, because they were outside my permitted commands. WP-0108 raw evidence is absent from this worktree, so its live digest match rests on the supplied findings. I did not recompute the offline input hashes. No GPU or model work ran. No command was denied.

## Optional limitations

1. The worker runs in its own session and checks its parent only at startup. A supervisor killed by SIGTERM or SIGKILL would leave it unmonitored, although it would still hold the lock. Stop the series with an interrupt and confirm that the worker exited.
2. A cache file that vanishes during the disk scan can stop the series early. This fails safely.
3. Rotation balances position, not predecessor effects. In most even blocks `both` directly follows `up`.
4. The worker records raw times only. A reader must apply `screen` and `interaction` per population and divide by 1000N. None exists yet for WP-0109. Add it after the run, since the release check pins `docs/research`.
5. A series can finish with status `pass` while timing is withheld. Read eligibility from the audit.

## Handoff

The chair may bind this report and prepare the release. Any change to the pinned source needs a new review. /005 reconstructs the outcomes.