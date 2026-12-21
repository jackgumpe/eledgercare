# WP-0070 / 002: Independent outcome review of native Linux attention routing

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0070/002_2026-12-21_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0070 row 2
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini 4 Neon requested at xhigh (requested only, runtime model and effort not exposed)
- Execution environment: Antigravity CLI, session auto-assigned and recorded by chair on return
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-21T23:52:39Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0070-replay`, worktree `w070-gemini`
- Base revision: `3f2d50f8d577dd7df4c933c39007e9c1d6adcded`
- Deliverable revision: `b0e7cd46166062ad6e9532697d4bdbe8ce1d3458` (candidate `0371ee8e306f1ef8dd675a21d7858475fa8c459e`, launch `a801cdca26cb34cccc9e76c838b1b6b2e6b9f748`)
- Related report: `WP-0070 / 001` (`6a8bd5d5df12107e6d2fa76d37c72f7c41aaae0c`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

This independent outcome and math review found no material blocker. Frozen evidence and `docs/coordination/WP-0070/summary.json` reproduce cleanly offline. Under predeclared rules, `summaries` clears the screen for a narrow follow-up, while `vectors` and `selection` separation are withheld. No corrections are required to close WP-0070.

## Supplied versus performed

Dispatch supplied routing files, the WP-0070 reservation, report guide and template, `assignment.md`, `plan.md`, `release.json`, and `docs/research/WP-0070/README.md`.

On clean `review/wp-0070-replay` at `b0e7cd46166062ad6e9532697d4bdbe8ce1d3458`, I ran five exact commands. `date -u` gave `Mon Dec 21 23:52:39 UTC 2026`, `git status --short --branch` and `git rev-parse HEAD` confirmed clean HEAD, `python3 -I -B docs/research/WP-0070/check.py` passed WP-0070 and WP-0069 regressions, and `python3 -I -B docs/research/WP-0070/report.py` matched `summary.json` identically. I inspected `bench.py`, `positions.py`, `router_worker.py`, `router_lease.py`, `check.py`, `report.py`, `summary.json`, `WP-0070 / 001`, `WP-0065/README.md`, `WP-0069/findings.md`, pinned HF router and entmax lines, and evidence receipts (`opening`, `terminal`, `loaded`, `verified`, `platform`, `observations`, `bench-start`, `bench-00` through `bench-08`, `start-0/9`, `time-1/2/3/9`, `valid-9`, `trace-9`, and `output-1`).

## Mathematical and timing verification

**Counts and exactness.** After the 279-token prompt, 363 decode steps cover `p=279..641`. With 32-token blocks, `b=floor(p/32)` spans `8..20` and width `n=b+1` spans `9..21` (13 widths). Remote rule `c<=b-4` masks active block `b` while completed blocks `0..b-1` stay immutable within fixed `b`, yielding 13 rebuilds and 350 hits instead of 363. Clipped entmax `min(16,n)` spans `9..16` (8 rank lengths), giving `13+8=21` cached vectors instead of 726. All nine replay blocks match those counts (`0/363/363/13` builds, `0/726/21/726` vectors), `verified_rows=363`, `edge_trials=30`, and constant `reference_sha256` (`f4f52825...`), checking exact dtype, shape, device, and uint8 bytes for scores, indices, biases, validity, pre-cast attention, completed summaries, and presence bits on layer 5.

**Perturbation screen.** Across four adjacent ABBA BAAB pairs on positions `477..484` (96 layer visits per read), every B partition sums to its parent. In `preparation`, `project_norm` led 4/4 B reads (median 35.571 ms) with 18.629 ms median lead above max `|B-A|` of 11.776 ms (deltas `-0.158, +11.776, +2.737, +5.751` ms), clearing the screen. In `selection`, `entmax` led 4/4 B reads (median 36.117 ms), but its 18.897 ms median lead trailed Pair 2's `+21.599` ms slot-3 spike (deltas `+1.028, +21.599, +1.299, +7.898` ms), withholding separation.

**Paired replay.** Over eight balanced blocks (denominator is layer 5 across 363 steps with native attention, medians `native` 546.979, `fresh` 542.274, `vectors` 518.826, `summaries` 429.277 ms), `native-fresh` median was `+10.664` ms (`+1.94%`, 5/8 positive), confirming separate controls matter. `vectors` beat `native` 8/8 (`+24.464` ms, `+4.54%`) but `fresh` 7/8 (`+17.371` ms, `+3.21%`, Block 4 `-7.680` ms), failing the all-eight gate. `summaries` beat `fresh` 8/8 (`+111.878` ms, `+20.48%`, min `+101.023` ms) and `native` 8/8 (`+121.528` ms, `+22.33%`, min `+96.207` ms), clearing the gate.

## Boundaries, limitations, and handoff

**Scope of proof.** Receipts prove 10/10 Triton parity with WP-0067 SHA-256 outputs, unchanged weights and modules, `release.json` pinning, and compliance with time, 12 GiB memory, 16 GiB disk, and sole-GPU limits (215.2 s monotonic, 7.72 GiB peak, zero compute at close). Saved files cannot recompute withheld tensors or `reference_sha256`, verify external systemd watchdog or sleep-inhibitor state, or prove 12-layer parity, multi-page behavior (`image_only=True`), or whole-page speedup.

**Blockers, limitations, and gaps.** Zero material blockers and no required corrections. Optional non-blocking limits are startup `edges` at `n=9<16` without clipped `M=16` ties, cumulative process `peak` memory, and length-only keying in `Engine.index`. I ran no GPU, model, torch CPU, install, external lookup, edit, or delegation. This report is my sole change, published verbatim by `eld-coordinator`, remote receipt pending.

**Disposition and next experiment.** Disposition is accepted. Recommend only an independently reviewed, research-only 12-layer Linux decode test pairing stock against per-request width-keyed summary reuse in balanced ABBA BAAB order on stock-matched pages (plus a multi-page marker fixture if authorized), checking exact token parity and net whole-page time. No execution authority is granted. Hand off to `eld-coordinator`.
