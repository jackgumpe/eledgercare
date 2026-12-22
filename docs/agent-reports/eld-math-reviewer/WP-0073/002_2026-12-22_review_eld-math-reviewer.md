# WP-0073 / 002 Independent review of incremental summary costs

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0073/002_2026-12-22_review_eld-math-reviewer.md`
- Reservation: [INDEX.md](../../../../INDEX.md#wp-0073--cost-of-incremental-summary-updates), WP-0073 row `002`
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini 4 Neon requested at xhigh (requested only, runtime model and effort not exposed)
- Environment: Antigravity CLI, conversation `91ef4ec3-2792-47a8-b374-33876ea9b98c` (chair records session)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-22T01:43:06Z
- Repo / branch: `jackgumpe/eledgercare`, `review/wp-0073-replay`, worktree `w073-gemini`
- Base revision: `fcb77fd51292fa925987802598529d60443a3c90`
- Deliverable: `5c59471003380196947123304411a8eb631504e8` (source `68c1148e3bf3179a5005b5c4c314b57dbfc82373`, integrated `c01ac0de19a27bde95b99f896575fbe912b7992e`, release `f1a8da8a7a5a6c358402afb05c4046225bfe2747`)
- Related: [WP-0073 / 001](../../eld-owner-probe/WP-0073/001_2026-12-22_review_eld-owner-probe.md) (`62b46c02cfc1966ca0746a725dc8b53cc9b78bd8`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

Independent review found zero blockers and needs no corrections. Offline replay reproduces [summary.json](../../../coordination/WP-0073/summary.json) and verifies all 207 digests in [checks.json](../../../coordination/WP-0073/checks.json). The six synthetic controls explain why cutting 89.74% of block slots failed to shorten the isolated 156-call loop, but they do not explain the 45.42 ms WP-0072 live-page slowdown. Disposition is accepted to close WP-0073, retain WP-0071 full refresh, and release no further runs.

## Supplied versus performed

Dispatch supplied routing files, the reservation, reporting guides, [assignment.md](../../../coordination/WP-0073/assignment.md), [plan.md](../../../coordination/WP-0073/plan.md), [release.json](../../../coordination/WP-0073/release.json), [README.md](../../../research/WP-0073/README.md), `WP-0072/incremental.py`, and the routing excerpt of `WP-0070/bench.py`.

On clean `review/wp-0073-replay` at `5c59471003380196947123304411a8eb631504e8`, I ran five exact commands (`date -u` gave `Tue Dec 22 01:43:06 UTC 2026`, `git status --short --branch` and `git rev-parse HEAD` confirmed clean HEAD, `python3 -I -B docs/research/WP-0073/check.py` passed, and `python3 -I -B docs/research/WP-0073/report.py` matched `summary.json`). I read [experiment.py](../../../research/WP-0073/experiment.py), [report.py](../../../research/WP-0073/report.py), [check.py](../../../research/WP-0073/check.py), [worker.py](../../../research/WP-0073/worker.py), [lease.py](../../../research/WP-0073/lease.py), `WP-0072/series.py`, [WP-0072 findings](../../../research/WP-0072/findings.md), `WP-0070/bench.py`, `WP-0073 / 001`, [cpu.json](../../../research/WP-0073/evidence/cpu.json), [return.json](../../../research/WP-0073/evidence/return.json), and sample receipts (`opening`, `terminal`, `verified`, `platform`, `observations`, `start-0`, `valid-0/24`, `pass-0/1/24`). No edits, `--torch-cpu`, GPU, model, install, lookup, or delegation ran.

## Volumes, controls, and run hygiene

Across 12 layers and 13 refreshes (`279`, `288..640`), A and P run 156 calls over 2,340 padded slots (`70,320` real rows), C runs 156 over 2,184 complete slots, S and B run 156 over 240 slots (`89.74%` below A), and G runs 12 over those same 240 slots. `cpu.json` logs 4,368 CPU ops (`28` per call) for P, C, and S, 336 for G, 4,524 for A (`312` `constant_pad_nd` replacing `156` `alias`), and 5,700 for B (`+1,332` ops from slices, unsqueezes, `168` `copy_`, selects, and `48` allocations).

`release.json` met both `WP-0073 / 001` conditions (`RuntimeMaxSec=250` plus an 8 s stop inside the 270 s admission window, and exact unit, CPU, and return commands). All 25 rounds finished in 9.88 s (2.78 s startup, 6.56 s rounds, 60.0 MiB reserved peak, 322 MiB owned peak, 16.34 GiB free disk, empty log, clean GPU and lock return). Round 0 confirmed CUDA byte parity across all 156/12 calls. Rounds 1..24 use two forward-and-reverse Williams 6x6 squares (4 per position, 12/12 pair order) with monotonic clocks and post-clock checks.

## Decomposition versus real-page evidence

With `A-B` positive favoring B, paired means obey `mean(A-B) = mean(A-P) + mean(P-C) + mean(C-S) - mean(B-S)` exactly, giving `+5.287 - 0.040 + 0.844 - 6.525 = -0.434` ms (`mean(A-S) = +6.091` ms). Separate paired medians break linearity. Summing `AP +5.053` (`24/24`, `+12.08%`), `PC -0.005` (`12/24`, `-0.01%`), `CS +0.835` (`21/24`, `+2.27%`), and `-BS -6.601` ms (`24/24` extra B cost, `15.49%` of B or `18.33%` of S) yields `-0.718` ms, versus paired median `AB -0.625` ms (`6/24`, `-1.49%`) and unpaired median difference `42.052 - 42.710 = -0.658` ms.

All four flags hold (`large_group_gain`, `small_width_effect`, `consistent_storage_cost` true, `consistent_net_gain` false). Grouping 240 slots into 12 calls (`SG`) saves `33.168` ms (`91.99%` of S, `24/24`), narrowing 9x (`CS`) saves `2.27%`, and B overhead (`+6.601` ms) exceeds `AS` (`+5.988` ms). Thread time takes `99.5%` to `99.9%` of wall time with `13` to `22` us drains, showing eager host dispatch dominates at `n <= 21` and matching WP-0072 isolated replay (`43.13` ms A, `-0.212` ms, `3/8` wins).

Live pages stay separate. Isolated updates equaled `0.26%` of the `16.57` s WP-0072 page median, while pages slowed `-45.42` ms median (`-14.4` to `-325.9` ms, `0/4` wins). Reconstructed `A-B` intervals put extra wall and thread time (`-34.0` to `-323.1` ms) in the 350 hit steps (`-68.5`, `-17.9`, `-51.4`, `-324.8` ms), while the 13 refreshes leaned toward B (`+15.2`, `+4.0`, `-0.3`, `+7.9` ms).

## Blockers, limitations, and handoff

Zero blockers and zero corrections needed. Optional limits are synthetic contiguous inputs, bundled effects in `AP`, `BS`, and hindsight `SG`, descriptive thresholds on one GPU at `n <= 21`, thread polling and overlapped GPU work hidden from `final_wait`, CPU ops not counting CUDA kernels, unreset `60` MiB peaks, final-only timed checks, 18 balanced `nvidia-smi` polls, and offline inability to rerun `--torch-cpu` or live supervision.

Disposition is accepted. Keep synthetic and page claims separate in closeout. No further synthetic update testing is warranted here. Under separate future release, the smallest useful next test compares WP-0071 against stock across short, dense, and multipage Linux documents while profiling non-refresh decode intervals. This report is my sole change, published verbatim by `eld-coordinator`, receipt pending.
