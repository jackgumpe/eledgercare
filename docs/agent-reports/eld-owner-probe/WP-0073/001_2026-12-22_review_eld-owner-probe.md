# WP-0073 / 001: Source and runtime readiness review of the incremental summary diagnostic

- Report path: `docs/agent-reports/eld-owner-probe/WP-0073/001_2026-12-22_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md WP-0073 row 001
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Anthropic `claude-opus-5-5` via Claude Code. High effort was requested. The actual effort setting was not exposed.
- Session: `cb2b7ab8-e7e5-4aa1-bfd7-a07e71187e73`
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-22T01:39:46Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0073-runtime`, worktree w073-claude
- Packet base: `fcb77fd51292fa925987802598529d60443a3c90`
- Inspected revision: `68c1148e3bf3179a5005b5c4c314b57dbfc82373`
- Status: accepted for one bounded diagnostic, subject to the two release conditions below
- Next owner: eld-coordinator

## Summary

This is an independent review. I did not write any of the reviewed code. The dispatch supplied the routing files, the plan, the README and the code for experiment, worker, lease, report, check, incremental and bench. I read series.py and `bench.same` myself and ran the four authorized commands. I made no writes and ran no Torch, device or model operations.

## Operations performed

| Command | Result |
| --- | --- |
| `git rev-parse HEAD` | `68c1148e3bf3179a5005b5c4c314b57dbfc82373` |
| `git status --short --branch` | `## review/wp-0073-runtime`, clean |
| `date -u` | Tue Dec 22 01:39:46 UTC 2026 |
| `python3 -I -B docs/research/WP-0073/check.py` | PASS. It covered the design balance, volumes, calls, rejection cases, deadlines and prior arithmetic (−45,419,275.5 ns page, replay B wins 3, replay median −211,642.5 ns) |

I did not run `check.py --torch-cpu` or `report.py`. The first needs Torch and is reserved for the chair. The second needs evidence that does not exist yet.

## Findings

**Controls and positions.** REFRESH has 13 positions, 279 and then 288 through 640. A has widths 9 to 21 and C has widths 8 to 20. S and B use 8 and then twelve slices of width 1. G uses width 20 once per layer. These match 2,340, 2,184 and 240 slots and the 156 or 12 calls that the checks confirm. In S, `done` advances only after all layers. Its slices therefore partition the range from 0 to 20 blocks, the same blocks G covers. P is padded outside the clock and then takes the no-pad path in `Engine.build`. A pads inside the clock as before.

**Floating point.** `bench.same` compares shape, dtype, device and raw bytes. The reference is A's final complete columns, computed on the device before any clock starts. WP-0072 already showed byte equality on the GPU between widths 1 and 8 and the full table. The C, G and P shapes have not been tested on CUDA. If a reduction heuristic changes the summation order, the excluded verification round stops the series and nothing is interpreted. That is safe, but the single lease would be used up.

**Schedule and clocks.** There are 24 timed orders, each half balanced, and every arm sits at every position four times. Engines are created inside the timed region, and the clock stops after the final drain. Result checks fall outside the timed region in the 24 timed rounds. Per-call checks fall inside it only in the excluded verification round. `report.py` computes paired contrasts, halves, relative-order splits and the descriptive thresholds as the README defines them.

**CPU trace.** The trace counts dispatched operations without checks and asserts one `exp` per call and identical counts for C and S. It cannot measure CUDA kernels, as the README says.

**Supervision.** These parts are adequate. The release is bound to a commit that only adds release.json, and the reviewed paths must not have changed since the source revision. The worker inherits the lock and must lead its own process group. Each round requires exactly one compute context, owned by the worker. Disk, log and allocator limits are enforced, and failures leave partial records.

**What can be concluded.** The design separates width, call grouping and append overhead on synthetic contiguous storage only. It cannot assign page-level causes, and its thresholds are descriptive.

## Release conditions

These are not source blockers.

1. **Unit runtime outlasts the lease.** The plan gives the systemd unit 420 s, longer than the 360 s lease, and launch may come up to 90 s into the window. The release should cap the unit's runtime at the remaining lease time, or state that the lease covers it.
2. **Some records come from unreviewed code.** The systemd unit, `return.json` and `cpu.json` are produced outside the reviewed source, yet `report.py` relies on their fields. The release should record the exact unit specification and the commands that produce these files.

## Optional limitations

- `nvidia-smi` polls the GPU about every 0.6 s during timed work and adds noise. The design balances it across arms, and the sample timestamps allow an audit afterwards.
- A single wall check at `until-60` may cut off a slow but valid series. The expected runtime is far shorter.
- The CUDA byte-equality risk described under Floating point remains.

## Disposition

The source is adequate for one bounded diagnostic and needs no changes. The chair may bind a release once the two conditions above are met.

## Handoff

The chair publishes this report on `review/wp-0073-runtime`. The math reviewer's report (002) follows.