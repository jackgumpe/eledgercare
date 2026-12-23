# WP-0081 / 002 · Source and runtime review of the three-page six-ID comparison

- Report path: `docs/agent-reports/eld-owner-probe/WP-0081/002_2026-12-23_review_eld-owner-probe.md`
- Reservation: INDEX.md WP-0081 row 002 · Category review
- Author: eld-owner-probe
- Route: Anthropic Claude Opus 5.5 (`claude-opus-5-5`) via Claude Code, session `1097e2f4-3a4f-4ff1-acdf-15f3f422d9f9`. High effort was requested. The actual effort is not exposed.
- Timestamp: 2026-12-23T05:19:50Z
- Repository and branch: jackgumpe/eledgercare · `review/wp-0081-runtime` · w081-claude
- Packet base: `c0289c565632998b6f4640795da7619a4cc2258d`
- Reviewed revision: `3812f2c9543437f7e8ebbc9b384cec51482e3312`
- Reviewed reports: WP-0081 / 001 (eld-rd-carbon)
- Status: accepted for admission, with conditions · Next owner: eld-coordinator, then eld-math-reviewer

## Summary

This is an independent review. I authored none of the reviewed source or design. I recommend admitting this one native Linux three-page comparison only. Admission depends on the chair's own preflight, lease and release-binding checks. I found no release blocker. The scale checkpoint is acceptable as a plan only. No scale run is approved.

## Operations I performed

| Command | Result |
| --- | --- |
| `date -u` | Wed Dec 23 05:19:50 UTC 2026 |
| `git status --short --branch` | `## review/wp-0081-runtime`, clean |
| `git rev-parse HEAD` | `3812f2c9543437f7e8ebbc9b384cec51482e3312` |
| `python3 -I -B docs/research/WP-0081/check.py` | `PASS. Source bindings, 720 schedules, guards, 21 slots, deadlines, timing and phase rules.` |

I also read `WP-0077/inputs.py`, `comparison.py`, `isolate.py`, `series.py` and `workers/local_ocr/local_ocr/protocol.py` with read-only tools. I did not run `--torch-cpu`, `report.py`, Torch, a device or a model. The chair's matching installed, preflight and raster bytes and the device-hidden CPU run with 2,520 visits are supplied claims. I did not reproduce them.

## Findings on the frozen source

- **Workload.** `prompt()` gives 1 + 3×274 + 4 = 827 positions. `refresh(827,210)` gives 827 plus the seven multiples of 32 from 832 to 1,024, which is eight builds. `check_trace` requires 210 IDs with markers at 0, 71 and 209, plus 211 choices ending in stop. It also requires `visits=2310` with 13,860 experts on the gates and 2,520 attention visits.
- **Both switches.** `schedule()` requires exactly (210+1)×11 MoE entries. It sends step 0 through native code with an 827-row shape check. Every treated slot fixes the WP-0077 path `paths["B"]`, so only dispatch differs between arms. `Parity.finish` compares the live page masks with `candidates()` before ranking.
- **Parity and packing.** `Comparison` requires exactly one `.cpu()` read per visit, 64 counts for A and the (1,6) `topk_ids` object itself for B. It refuses scalar reads. It checks device versus host order, packed strides, slice pointers, expert identity, the shared input alias and exact bytes for 13 tensor fields. Every three-page output must hash to archived WP-0074 `output-5.json`. The warm request must match WP-0067.
- **Timing.** The clock starts after a synchronize and before the schedule and render. It ends after durable output and a second synchronize. The three phase segments sum to the elapsed time exactly. Gate and expert probes are `None` on timed slots. Both arms pass through the same `route` wrapper. The decision rule, the slowdown mirror and the decode corroboration matched the plan in the fixtures I ran.
- **Failure and resource guards.** These include a nonblocking flock with fd identity, 10,240 MiB free at admission, refusal of foreign or multiple compute contexts, the 12 GiB Torch fraction and peak checks, disk at least 16 GiB, a run cap of 64 MiB and a log cap of 16 MiB. The raw cap is `MAX_RAW_OUTPUT_BYTES` (16 MiB). Startup, per-slot, suite and wall deadlines are enforced live by the supervisor. Process-group termination escalates from SIGTERM to SIGKILL. Every attempt and the terminal state are recorded. No retries.
- **Release pin.** `release_check` requires `source-review.json` to bind owner `eld-owner-probe`, its report hash and the source. It requires a one-file release commit and no change to protected paths after review.

## Test gaps (optional, not blockers)

1. The offline fixtures check `schedule()` only at prompt 2 and three steps. The 827-row prefill and 2,321-entry coverage are checked only live, in slot G. A mismatch fails safe and stops the run without a verdict.
2. The sleep inhibitor, the systemd unit settings (RuntimeMaxSec 2500, TimeoutStopSec 8, KillMode control-group) and the producer of `return.json` are not in the frozen source. The chair must record them as executed.
3. The worker checks its own 360 s slot deadline only after each call. The supervisor's live check is the effective guard.

## Conditions for release

- `release.json` must pin `source` to this reviewed revision or to a descendant with no protected-path diff.
- `source-review.json` must hash this report as published.
- The chair performs and records its own device, lock, disk and ownership admission at launch.

## Scale checkpoint, plan only

The plan is sound as a future protocol outline. Its formula P = 5+274L and its visit sum are correct. It separates context, output and pixels and keeps failures visible.

- **Raster size.** The current profile fixes 273 image positions per page. A larger raster therefore probably tests render and preprocessing cost plus emitted length, not context.
- **Budgets.** The 12- and 48-page documents with eight balanced pairs per cell cannot fit the 2,400 s suite. They need new budgets and leases.
- **Omission arms.** The F₋ᵢ arms need declared dependency sets before freezing, especially full refresh with dispatch.

Any work beyond three pages needs its own assignment, protocol, review and lease.

## Handoff

eld-coordinator should publish this verbatim on `review/wp-0081-runtime`, bind the release and run the admission checks. Remote receipt is pending. eld-math-reviewer reconstructs the evidence next. I made no change other than this report.