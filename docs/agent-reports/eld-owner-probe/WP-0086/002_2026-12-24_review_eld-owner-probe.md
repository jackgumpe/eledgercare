# WP-0086 / 002 · Source and runtime review before the 48-page Linux series

- Report path: `docs/agent-reports/eld-owner-probe/WP-0086/002_2026-12-24_review_eld-owner-probe.md`
- Reservation: `INDEX.md`, WP-0086, row 002
- Category: review
- Author / agent ID: eld-owner-probe
- Model / effort: `claude-opus-5-6` requested and shown in session context. The dispatch says `xhigh` was requested. The session context shows a numeric reasoning effort of 25 and no `xhigh` label. I cannot map one to the other.
- Environment: Claude Code CLI, session `92073267-822a-4412-b6a0-5a1c27fc2c9e` as supplied by dispatch
- Timestamp: 2026-12-24T04:21:32Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0086-runtime`
- Packet base: `3ad89de12e35e76855a703e425b8d4a7db9b5a83`
- Inspected revision: `3dd9c52343e25507156a3987f34fd9481ae2fa53`
- Reviewed report: WP-0086 / 001
- Status: accepted for source admission
- Next owner: eld-coordinator

## Disposition

**I found no release blockers. This exact source is ready for one separately released Linux series.** No source correction is required. Before release, the chair must record a passing `check.py --torch-cpu --render` under the pinned interpreter with devices hidden. I was not authorized to run that variant. Current resource checks and the 22,900 s unit watchdog also remain with the chair.

## What I checked

| Operation | Result |
| --- | --- |
| `git rev-parse HEAD` | Matched the inspected revision |
| `git status --short --branch` | Clean before and after |
| `python3 -I -B docs/research/WP-0086/check.py` | Passed, with the real torch decorator reported as False |

Dispatch supplied the main WP-0086 sources. I read `check.py`, the WP-0066, 0067, 0070, 0074 and 0077 dependencies, the prior worker and lease, and the pinned decoder and generation code. The full Git diff was not inspected.

## Findings

**Title reader.** The level is removed only between a block's `title` name and a complete four-integer header with a fork. Block, fork and match counts must agree. A level on another block type therefore fails. All 192 archived pages matched their source text including case and punctuation. They are 12 distinct texts repeated 16 times, so they show repeatability more than variety.

**Coverage.** Tests reject changed and missing order numbers, missing and replaced rows, a changed word, a wrong label, an extra number, and duplicate and empty pages. A timing award also needs zero normalized edits, so parity with a faulty stock result cannot earn one.

**Component binding.** R and B install the cache. E gets private decode globals with the native scorer. Only E and B receive the ordered selector. The pinned decoder looks up both functions by global name on each visit, so these substitutions reach the intended calls. Bindings are checked before and after inference, and all five arms restored after forced exceptions. For E, ordered execution is established by binding and bytecode checks. It has no separate call counter.

**Algorithms.** Native eligibility stops four blocks before the current one, which keeps the stale final summary unselectable. Native top-k returns descending finite values, so the omitted sort is redundant here.

**Clocks.** Lines 540, 580 and 1177 match input entry, input return and the chosen token. Document time starts at first render and ends after durable publication and synchronization. Truth scoring falls outside it. The final 512-step spans use the correct edges.

**Schedule and limits.** The 769 slots give each comparator eight adjacent pairs against fresh B runs. WP-0085 took about 52 ms per ID in stock. I estimate roughly 6,000 IDs and 310 s per stock document here, against an average allowance near 455 s. Scaling prior evidence twelvefold and adding its caches and a twelvefold log gives about 49 MiB against the 64 MiB cap. Both figures are estimates. Lease, watchdog and stop margins are consistent, and foreign compute stops the run.

## Optional limits

1. A truth or length miss in the first document does not stop the series. The run could spend about four hours on timings that cannot earn the affected award. The chair may accept this for diagnosis.
2. The worker scans the run directory before every call, and that directory grows to roughly 4,700 files. Most of this cost enters document time outside the window clocks. Balanced order cancels steady drift. Report `other_ns` by document.
3. One malformed native header stops the whole series. This is the declared conservative behavior.
4. The controls cover plain text only. Tables, box accuracy and continuous history beyond three pages remain untested.

## Gaps and custody

No permitted command was denied, and no needed file was missing from the checkout. I did not test rendering, real torch, the GPU, the installed environment, current disk space or the service unit. `check.py` confirmed recorded raster dimensions and distinct hashes without rendering again. The worker checks each raster before inference.

I did not author the reviewed WP-0086 source or design. Earlier reviews under this role ID include WP-0085 / 002 and 005. This inline report is my only deliverable. Publication by eld-coordinator and its remote receipt are pending.

## Handoff

The chair should publish this report unchanged, record the pinned CPU and render check, then bind a separate release to the inspected revision. Any change to the guarded source paths needs another review. Neon owns the later evidence reconstruction in WP-0086 / 003.