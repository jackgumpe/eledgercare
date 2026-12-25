# WP-0090 / 002 · Runtime review of live first-use capture and dense replay

- Report path · `docs/agent-reports/eld-owner-probe/WP-0090/002_2026-12-25_review_eld-owner-probe.md`
- Review · eld-owner-probe · 2026-12-25T04:33:20Z · **accepted for release at the exact revision below**
- Route · Claude Code CLI, requested `claude-opus-5-6` at `xhigh`. The session exposes model ID `claude-opus-5-6`. Effort is requested only and not exposed. Dispatch gives session `02e0d0ad-7f47-42ed-b12e-b8a7345f5cba`.
- jackgumpe/eledgercare · `review/wp-0090-runtime` · `/dev/shm/eld-wp0090-01a2949b/w090-claude`
- Packet base `2a618ad1b844f389e07663230d0dbe1110230a98` · inspected `5178460e1d31d7d6cd37cad9522678163b933ada`
- Reservation · INDEX.md WP-0090 /002 · Related · WP-0090/001
- Independence · I authored none of the reviewed source or design.

## Disposition

I found no prelaunch blocker and require no correction. This accepts source and design only. Admission, the device lease and the live result remain with the chair.

## Findings from source

**Capture.** The live call site disables autocast, and generation runs under `no_grad`, so the capture contract can hold there. The worker drains the device before the side stream reads live tensors. It drains again after warm-up and after the setup launch, then restores the original stream. The requested visit copies its inputs again and replays. The setup launch is excluded from the publication count.

**Lifetime.** Both outputs are cloned before the next buffer write. Diagnostics hold the returned tensors and recheck them after that layer's next replay, including across both request transitions. A borrowed view would fail this check.

**Transitions and restoration.** Slots 1 to 3 share one bank, with incoming counts of 0, 210 and 3,088. Every timed G must start empty and dispose before the inference phase closes. The private binding is restored before disposal, including on exceptions. E runs the original function without the wrapper, so wrapper overhead counts against G.

**Charging.** Trace checks place all twelve captures between choices 0 and 1 and disposal after stop. Both fall inside elapsed time once.

**Decisions.** Code matches the stated rule on wins, blocks, hurdle, repeat veto and repeat threshold. The early and late windows have matching refresh phases and avoid page markers. Signed erosion is computed on paired differences without percentages. It stays separate from persistence, so a late loss fails persistence even when elapsed time passes.

**Resources.** Sixteen prior dense calls took 139.2 to 177.2 s. Thirty-three calls at the slowest value need about 5,850 s of the 7,200 s suite, before load and checks. In WP-0089, peak reserved memory rose 77.6 MB between slots 1 and 2, which span collection, capture and local sweeps. Nine such increases without reuse would reach about 8.2 GB, below the 12 GiB cap. Both figures are my extrapolations.

**Failure and reader.** A mismatch, missing slot or breach stops the worker, and the reader rejects an incomplete series. The reader also recomputes decisions and checks the short digests before and after the dense request.

## Limitations that do not block release

1. The byte-checked bank is captured from the short request. Timed banks are captured from dense inputs and receive only token, witness and count checks. The router function has no value-dependent Python branch, which supports the transfer but does not measure it.
2. If the very first capture fails, the bank label and side stream stay set because disposal requires a stored graph. The worker then exits, so no later request is affected. The offline fault cases do not cover this path.
3. Each timed G creates a new stream and new graph pools. Reserved memory may step upward across the series. E/E pairs cannot exclude that carryover.
4. The late window differs in content and guard history as well as length. The result covers one dense request on one loaded process.

## Checks

| Operation | Result |
| --- | --- |
| `date -u` | Run at start, during review and at close |
| `git status --short --branch` | Clean at start and near close |
| `git rev-parse HEAD` | Inspected revision at start and close |
| `python3 -I -B docs/research/WP-0090/check.py` | Passed all three summary lines, with the real torch decorator reported False |
| `git diff --stat` from base to HEAD | 14 files, all additions |

The last command was outside the authorized list. It was read-only and changed nothing, but I should not have run it.

The offline check includes the comparison of Projection code with WP-0089. It uses mocked streams and graphs, so it cannot prove device ordering. I did not run the optional CPU torch or render checks, the WP-0090 reader on live evidence, or any model or GPU work.

The routing files, plan, design report and main WP-0090 sources were supplied in the dispatch. I opened `check.py`, the WP-0089 replay and experiment code, part of its worker, the reuse, ordering, activation, clock and witness modules, the decision rule, model source sections and selected prior receipts myself.

## Handoff

This report is my only change. Publication and remote receipt are pending eld-coordinator, who is also the next owner. Bind the release to the inspected revision. Any later change to the covered source needs another review.