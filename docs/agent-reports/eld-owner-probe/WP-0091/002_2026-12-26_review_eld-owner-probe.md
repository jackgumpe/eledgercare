# WP-0091 / 002 · Can this series separate stream cost from capture cost?

**Accepted for one guarded release at `ca962d9eb3293e688952b52c4ae0124b4c342772`.** I found no source blocker and request no source change. The chair should confirm one library call before opening the lease, because the plan excludes reruns.

This is an independent review. I wrote none of the design or source. I reviewed WP-0090 earlier as its /002.

## What holds

- **Lifetimes.** [Capture and disposal](../../../research/WP-0091/replay.py) follow the three policies. F requests a stream per set, S keeps one, and P keeps one set until call 40. Both handoffs drain first. A failed first capture still releases the set and restores the router binding.
- **Snapshots.** Each sample synchronizes, then reconciles [segment cells](../../../research/WP-0091/allocator.py) with independent allocator totals. A mismatch stops the series. The [worker](../../../../workers/local_ocr/local_ocr/worker.py#L164-L177) resets peaks only at inference start, so the exit peak must cover the recorded inference peak, as the reader requires.
- **Dense first.** The diagnostic compares (2,878 + 210) × 12 = 37,056 pairs per worker. It rechecks 37,044, including the change of input. Digests must match the earlier short-first run.
- **Serial workers.** The [supervisor](../../../research/WP-0091/page_lease.py) holds one lock throughout. It requires zero compute and 10 GiB free before each worker, then confirms process exit before the next.
- **Reader.** [Attribution](../../../research/WP-0091/report.py) requires clear controls, an observed repeated handle, a flat P and exact equality within groups.

## Worked checks

These are hand calculations.

**Recurrence.** If all 40 F requests draw from a pool of 32 handles, at least eight must repeat, whatever else uses the pool. No repeat would therefore contradict the pool assumption.

**One-off cost.** S sees a new handle only on its first call, so stream novelty and first-capture cost coincide there. Suppose h = 58, b = 0 and the first capture costs 2 MiB extra. F gives 60 once and 58 for 31 calls, while S gives 60. The new-handle group then holds two values and the reader returns `nonuniform`. It does not falsely credit streams.

**Limits.** WP-0090 receipts suggest about 708 s per worker, or 2,125 s in total against 4,800 s. If all 41 F sets add 58 MiB to 7,192, reservation reaches 9,570 MiB. Adding the 356 MiB previously seen outside Torch gives 9,926 MiB, below the 10,240 MiB admission floor. Both are projections.

## Confirm before admission

The offline test [replaces the live sampler with a stub](../../../research/WP-0091/check.py#L286). It never exercises `memory_snapshot(include_traces=False)`, the snapshot field names or the native stream attribute. I did not inspect the installed Torch, which lies outside my checkout. An unsupported keyword would fail safely at slot 0 but spend the release. With CUDA hidden, the chair should check that function's signature in the pinned environment and record the result.

## Nonblocking limits

- The reader validates the snapshots on both sides of disposal but omits their values from its summary. If P changes in call 40, /003 should read `memory-134.json` to separate release from drift.
- Reservation excludes driver memory held by graphs. Flat Torch counters would not show that total device use is flat. The two-second device samples give context only.
- A zero weak-reference count covers the 72 tracked Python objects only.
- One worker per policy in fixed order supports exact patterns within this run. It supports neither a timing comparison nor a long-run bound.

## Record

- Report `docs/agent-reports/eld-owner-probe/WP-0091/002_2026-12-26_review_eld-owner-probe.md` · review · author eld-owner-probe · 2026-12-26T02:08:50Z · status accepted.
- Claude Code CLI, session `faf1fec5-be6f-468e-a5fc-747a50443cdc`. Requested `claude-opus-5-6` at `xhigh`. The session identifies itself as `claude-opus-5-6`. Provider metering and actual effort are not exposed to me.
- jackgumpe/eledgercare · `review/wp-0091-runtime` · `/dev/shm/eld-wp0091-01a2949b/w091-claude`. Packet base `15984bc9c444226edf8f6dee8cb8c3055d440dbd`. HEAD matched the inspected revision and the tree was clean.
- **Supplied in dispatch.** Routing, [reservation](../../../../INDEX.md#wp-0091--linux-graph-lifetime-and-allocator-growth), assignment, plan, design, [/001](../../eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md) and six source files.
- **Performed myself.** I read `check.py`, WP-0090 findings, its replay source and receipts, and the worker's counter code. `python3 -I -B docs/research/WP-0091/check.py` passed all three groups, covering 138 slots. I also ran `date -u`, `git status --short --branch` and `git rev-parse HEAD`.
- **Not run.** Optional CPU Torch and rendering checks, installed library inspection, device and model work. No command was denied.
- This report is the only change. eld-coordinator publishes it, with the remote receipt pending. Next owner eld-coordinator, then eld-math-reviewer after execution.