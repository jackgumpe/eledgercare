# WP-0088 / 005: A slow host read cannot say which side was late

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0088/005_2026-12-24_research_eld-fixture-fable.md`
- Category and author: research · eld-fixture-fable
- Route: Claude Code, model `claude-fable-5-2`, session `1135043d-f63d-4865-9073-3917ba2fc429`. Effort high was requested and is not observable from inside the session.
- Timestamp: 2026-12-24T20:28:38Z (observed `date -u`)
- Repository / branch: jackgumpe/eledgercare · research/wp-0088-interactions, clean
- Base inspected: `01249ef363d59ce62937dfdffb8af549c91b7ab0`
- Status: ready-for-review · Next owner: eld-owner-probe

## Disposition

**Treat late CPU submission as the working explanation, not yet accepted. Do not optimize the blocking read.** Timing the host read cannot separate the two stories. The archived WP-0083 activity rows can, with no new device call.

## Model

Take one blocking read with host entry x and exit y. Let q be the end of the last kernel launched before x, and let [m, n] be the device copy.

- Backlog β = max(0, q − x) is time the GPU was late.
- Host dispatch h = m − max(x, q) is time the device was ready before the host issued the copy.
- y − x = β + h + (n − m) + (y − n).

A host timer sees only the sum. Thread CPU time cannot split it either, because a spinning wait and driver work both count as busy.

## Constructed counterexample

Integer microseconds. Both worlds launch at 90, read from 100 to 140, copy from 131 to 133, and keep the thread on CPU throughout.

| World | Kernel | β | h | Copy | Return | Read | Halving the kernel |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| G, late GPU | 92–130 | 30 | 1 | 2 | 7 | 40 | saves 19 |
| C, late CPU | 92–94 | 0 | 31 | 2 | 7 | 40 | saves 0 |

The host bracket and CPU counter are identical and the remedies are opposite. Only the kernel end differs.

## What the prior trace supports

- **Observed** in `docs/coordination/WP-0083/summary.json` for slot 20. There are 24,548 joined kernels with a union of 49.013 ms inside a 556.637 ms window, and 88 count reads totalling 3.527 ms.
- **Derived by hand.** Kernels occupied 8.81% of the traced window. The mean kernel lasted 2.00 µs. Host time per launch was 22.68 µs traced and 15.51 µs in untraced slot 19.
- **Conditional.** If recorded kernels are the device's busy time, waiting on the GPU cannot exceed 49.013 ms. Backlog at the count reads cannot exceed 0.63% of the window. The read is a small target under either story.
- **Open.** The join compared only the 480 history kernels with the next read entry. The other 24,068 were never tested. Other blocking calls were not examined.

## Smallest discriminating observation

This is an offline re-join of the sealed slot 20 archive, using zero calls. Extend the `join` in `measure.py` to every kernel and all 88 reads. Compute β and h per read. For each kernel compute predecessor backlog p = max(0, previous kernel end − this launch start).

- **Prediction.** Fewer than 10% of kernels have p > 0, and summed β is under half of 3.527 ms.
- **Falsifier.** A majority of kernels queue behind a running predecessor, or summed β exceeds half the read time. Either reverses the preference to late GPU at this scope.

A live confirmation would be one traced call on the fixed 210-ID window beside an adjacent untraced repeat. The reader refuses a second start, so one call per process is the natural unit.

## Scope

The evidence is one eight-step window at positions 1021–1028. Tracing lengthened it by 46.22% and adds host work per launch, which biases toward world C. The untraced regime stays open. Dividing traced kernel time by untraced elapsed time gives 12.87%, which is an illustration only.

## Consequence for the three directions

- **Synchronization.** Measure it and do not remove it.
- **Topology.** It gains priority. Under G, CPU placement cannot move ms per ID, so a placement effect above the repeat threshold counts against G. A null result decides nothing.
- **Adaptive scheduling.** Host read time is disqualified as a control signal. Backlog is only visible through the tracer, whose cost is too high for online use. It stays third.

## Blockers and limits

- **Release blocker for any traced live call.** The offline re-join must be completed and its thresholds frozen before review.
- **Optional limitations.** Clock alignment is checked in one direction only, where launch preceded kernel start 24,548 times. The reader keeps no queued stamps.
- **Minimal corrections.** Join all kernels. Retain the launch end, which `measure.py` discards. Freeze the two thresholds.

## Operations

- **Performed myself.** I ran `date -u`, `git status --short --branch` and `git rev-parse HEAD`. I listed the WP-0083 evidence folder and read the device block of `summary.json`. All arithmetic was by hand.
- **Not run.** No Python, no device and no writes. The re-join is proposed and unexecuted.
- **Supplied.** Everything else comes from the dispatch readings.

Receipt is pending chair publication.