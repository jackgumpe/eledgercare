# WP-0069 / 005: Independent check of offline launch counts and findings

- Report path: `docs/agent-reports/eld-owner-probe/WP-0069/005_2026-12-21_review_eld-owner-probe.md`
- Sequence reservation: INDEX.md, WP-0069 /005 reservation for eld-owner-probe
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: Claude Opus 5.5 (`claude-opus-5-5`). High effort was requested. The effort level is not exposed to me.
- Execution environment: Claude Code CLI, session `821b01d7-95cb-4a13-b33a-95e4932f2098`
- Published by: eld-coordinator, verbatim. Receipt pending.
- Timestamp: 2026-12-21T23:19:59Z
- Repository / branch: jackgumpe/eledgercare · review/wp-0069-runtime · eledgercare-worktrees/w069-claude
- Inspected revision: `3372d5756d3edbcf63ac8380dccd4a8be0822146`. The status was clean.
- Frozen evidence under review: `9c81388b487016a45bddcc6d08a6322ff9db8073`
- Previous reports: WP-0069 /001 and /004 (eld-owner-probe)
- Status: accepted as a descriptive count. No release.
- Next owner: eld-coordinator

## Summary

This is an independent review. I do not author the reviewed code or the findings. The launch-count join reproduces exactly on the frozen trace, and every timing figure in `findings.md` matches the replay output. The interpretation stays within what one trace can show. I found no blocker. I list three optional wording improvements.

## Supplied readings and my own operations

The dispatch supplied the text of the routing, plan, README, findings, `launches.py`, `replay.py`, `timing.py` and `activity.cpp`. I did not re-read those files. I ran these commands myself, each one separately and exactly as authorized:

| Command | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Revision 3372d575, clean |
| `python3 -I -B docs/research/WP-0069/launches.py` | Exit 0. The self-test passed. 26,816 kernels, 204,800 device queries, median kernel 1,056 ns, median launch 4,569 ns |
| `python3 -I -B docs/research/WP-0069/replay.py` | Exit 0. The full audit passed, with 599,616 activity records |

I did not run `check.py`. It is unchanged since /004 and the reservation does not require it. I used no installed libraries, device, build or external source.

## Launch join

- The per-site launch counts add up to 26,816. That equals 7×3,355 + 3,331 kernels from the replay's per-step counts, and the window check in the script also passed.
- The kernel set and the launch set match one-to-one by correlation ID. This means every kernel in the window was started by runtime call 211, and none was started by a driver-API launch. That one-to-one match independently supports the chair's statement that ID 211 is the kernel-launch call. I could not read the header itself, so the mapping of 211 and 17 rests on the chair's check. ID 17 only feeds an unused total, so no conclusion depends on it.
- Each launch is attributed by the start time of its API call on the issuing thread. That time and the host markers come from the same clock (CLOCK_MONOTONIC) on the same thread, so attributing by host region is sound. Where the kernel later ran does not affect the label.
- The two regions are `index_projection` with 5,184 launches and `selection` with 5,280. Together that is 10,464 of 26,816, or 39.02%. They are also the top two regions by launch count.

## Timings and scope

I checked every value in both table columns, every share, the 126.248 ms and 31.53% totals, 32.91%, 18.390 s, +1.57%, −1.08%, +52.16%, 399.584 ms of CPU time, and the overlap figures of 47.634, 213.097, 5.045 and 353.616 ms. All match the replay. The claim that these two regions ranked first and second in all eight steps of both detailed reads also holds. Their order flips between steps 479–481 and 484, and it flips in the traced aggregate. The findings disclose this and correctly withhold a single cause. They also correctly refuse to multiply counts by medians to estimate a saving.

## Optional limitations (not blockers)

1. The 204,800 `cudaGetDevice` calls, about 25,600 per step, go unmentioned in the findings. They are most of the runtime records and part of the 213 ms of API overlap. One sentence mentioning them would make the "many small operations" reading fairer.
2. The findings call the sparse-attention indexer the "router". Readers may confuse it with the expert gate. A clarifying label in the heading would help.
3. The self-test does not exercise three rejection checks: a record that crosses the window boundary, a call from a foreign thread, and a nonzero API return. They did not trigger on the real data.

## Next comparison

The proposed host-only split of the same two regions, in balanced order and with exact output parity, is proportionate. Before any release, the chair should set in advance what difference between the two regions counts as "comparable to the separation". One run per arm still cannot estimate variance between runs.

## Disposition and handoff

The launch count and its interpretation are accepted as descriptive post-hoc evidence. No correction is required. This report grants no release and accepts no technical change. The next action belongs to eld-coordinator. The report path and reviewed revision are given above.