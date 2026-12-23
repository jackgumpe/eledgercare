# WP-0082 / 002 · Source and runtime review of the reversed three-page comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0082/002_2026-12-23_review_eld-owner-probe.md`
- Reservation: [INDEX WP-0082](../../../../INDEX.md#wp-0082--linux-reversed-order-dispatch-check)
- Category: review
- Author: eld-owner-probe, independent of the source and /001 authors
- Route: Claude Code, requested `claude-opus-5-6` at `xhigh`. My session context names `claude-opus-5-6`. Effort is not exposed to me.
- Session: `6b09fc2a-e74e-432c-9ff4-29954418c63a`
- Timestamp: 2026-12-23T14:34:12Z
- Repository and branch: jackgumpe/eledgercare, `review/wp-0082-runtime`, worktree `w082-claude`
- Packet base: `532f1618197ce7b67f548ad1755a5527a245ee69`
- Inspected revision: `e8ad7dcb18bb9582c6ead491dad412e4fdb6b913`
- Reviewed report: [WP-0082 / 001](../../eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md)
- Status: accepted
- Next owner: eld-coordinator

## Disposition

**Admit one run of this exact source after chair release.** I found no blocker and require no source correction. The 14 GiB floor, 512 MiB admission headroom and 64 MiB private limit are safe for this series.

## Checks I performed

| Operation | Result |
| --- | --- |
| `git status --short --branch`, before and after | Clean on the assigned branch |
| `git rev-parse HEAD` | Matches the inspected revision |
| `python3 -I -B docs/research/WP-0082/check.py` | PASS, all standard-library checks |
| Source reading | Supplied WP-0082 and WP-0080 files, plus WP-0081 series, report and lease, WP-0077 series, comparison, isolation and inputs, WP-0074 reuse, WP-0070 bench, WP-0067 observer and WP-0066 audit |
| Record reading | WP-0081 findings, release, review and return receipts, both raster files and the Opus readiness receipt |

I also searched the system `pathlib.py` for one launch question below. There were no denials.

## Findings

**Order and decision.** Slots 5–20 are BA, AB, AB, BA twice, so every timed slot changes arm from WP-0081. Slots 11–14 are B, A, B, A. Exchanging the two whole pairs within each block gives the order the WP-0077 rule expects. The exchange undoes itself, preserves A and B labels and restores chronology before phases are attached. The rule still needs seven wins, at most one nonwin per order, four positive blocks and the strict margin. Slowdown mirrors it. The checks reject the old order.

**Recurrence test.** The windows map to positions 896–927, 928–991 and 992–1023. Both sides together have 64 intervals and index sum 8,480, matching the middle, so constant and linear trends cancel. I worked through the equality case and four counterexamples by hand and they agree with the code. The check reproduces B12 as the only old flag. This test cannot alter the primary result.

**Parity and isolation.** The worker is byte-identical to WP-0081. Timed calls require both diagnostics to have passed and carry no expert or tensor probes. Every inspection output must match archived stock. The two raster files have identical entries.

**Lease.** Compared with WP-0081, the changes are packet paths, disk rules and the review-route check. The first disk check runs before the run directory exists. Python 3.12 returns an empty listing there, so launch will not fail on it.

**Disk.** WP-0081 peaked at 2,071,503 sampled bytes, about one thirty-second of the cap. Its lowest free space was 16.1 GiB. The chair's figure of about 15.1 GiB implies roughly 1 GiB of other use over nine hours. At that average rate, 512 MiB lasts longer than the one-hour maximum lease. Admission needs 14.5 GiB and is checked in the release, at launch and at opening. A breach stops the run without a verdict. The old 16 GiB floor was specific to its packet.

**Opus route.** The readiness receipt shows only `claude-opus-5-6` metered. Release requires the same for this review.

## Release conditions already enforced by the source

1. Bind `e8ad7dcb18bb9582c6ead491dad412e4fdb6b913` as source, with this unchanged report and its true session receipt.
2. If another model appears in the metering, stop and report it. Do not edit the receipt to fit.
3. Record fresh free space of at least 14.5 GiB and a new sole lease.

## Limitations that do not block release

- The size cap is sampled about every two seconds. It is not a filesystem quota.
- A temporary record could vanish between listing and sizing and stop the run. This inherited race did not occur in WP-0081's 120 samples.
- A delay shared by both calls in a pair can cancel, so read all 16 raw rows.
- No recurrence would be weak evidence that B is safe. If such delays struck one B call in eight independently, eight calls would miss them about 34% of the time.
- An A flag in slot 12 would not prove a common cause, because session conditions differ.

## Not run

I ran no Torch, device, model, timing or network work. Matching preflight, installation and rasters, current disk space and the 2,520 hidden-device visits are chair observations that I did not reproduce.

## Handoff

This report is my only deliverable and I wrote no files. eld-coordinator publishes it verbatim, with remote receipt pending, then decides release. eld-math-reviewer reconstructs the returned evidence as /003.