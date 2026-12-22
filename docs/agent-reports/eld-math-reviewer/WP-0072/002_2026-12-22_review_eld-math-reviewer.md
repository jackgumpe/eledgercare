# WP-0072 / 002 Independent mathematical and evidence review of incremental block summaries

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0072/002_2026-12-22_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0072 row `eld-math-reviewer`
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini 4 Neon requested at xhigh (requested only, runtime model and effort not exposed)
- Execution environment: Antigravity CLI, conversation `80a7b2a1-b791-4c69-a65c-a9bf11ba5089` (chair records session)
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-22T01:21:53Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0072-replay`, worktree `w072-gemini`
- Base revision: `beaf2261cb8c92696faadfd1ee8c41195d92f9d9`
- Deliverable revision: `2ce7693d9ce1d151d00f74c62d3dfdef87476231` (candidate `cb688915a805e26007b0abb760ec836e793fe108`, integrated `8d66bce34054c67a2b2b0522a0309524334a594f`, launch `067e82f3c7b21fa669b839a8cfe5dd9ef3f4ef31`)
- Related report: `WP-0072 / 001` (`3c6453d3fa887d999eadbfeba155a3032191e812`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

This independent review found no material blocker and requires no corrections to close WP-0072. Offline replay matches `docs/coordination/WP-0072/summary.json` identically and confirms both predeclared negative outcomes (`advance = false`, `consistent = false`). Incremental filling preserved exact parity yet slowed pages and did not shorten isolated updates. Disposition is accepted to close without advancing incremental updates or granting execution authority.

## Supplied versus performed

Dispatch supplied routing files, the WP-0072 reservation, report guide and template, `assignment.md`, `plan.md`, `release.json`, and `docs/research/WP-0072/README.md`.

On clean `review/wp-0072-replay` at `2ce7693d9ce1d151d00f74c62d3dfdef87476231`, I ran five exact commands. `date -u` gave `Tue Dec 22 01:21:53 UTC 2026`, `git status --short --branch` and `git rev-parse HEAD` confirmed clean HEAD, `python3 -I -B docs/research/WP-0072/check.py` passed WP-0072 and WP-0071 checks with zero device calls, and `python3 -I -B docs/research/WP-0072/report.py` matched `summary.json` identically. I inspected `incremental.py`, `series.py`, `reuse.py`, `comparison.py`, `updates.py`, `page_worker.py`, `page_lease.py`, `check.py`, `report.py`, `summary.json`, `checks.json`, `WP-0072 / 001`, `WP-0070/bench.py`, pinned HF decode source, and receipts (`opening`, `terminal`, `return`, `cutoff`, `loaded`, `verified`, `platform`, `observations`, `updates-start`, `updates-0..8`, `start-0/11`, `time-0..11`, `trace-1..5`, `valid-0/3/11`). No `--torch-cpu`, GPU, model, install, lookup, edit, or delegation ran.

## Invariant, counts, and parity

From `P=279` across 363 steps (`p=279..641`), `b=floor(p/32)` spans `8..20` and width `n=b+1` spans `9..21`, giving 13 refreshes (`279`, `288..640` by 32) and 350 hits per layer. `Append.build` reduces unpadded keys `[32d,32b)`, stores columns `[d,b)`, sets `d=b`, and exposes `n` columns with column `b` zero and all presence flags true. Because `c<=b-4` masks block `b` to `-1e9`, real-arithmetic scores match under append-only keys and `b>=1` at entry. Capacity `1<<(n-1).bit_length()` grows `16->32` at `p=512`, copying 15 columns once and bounding initialized and copied slots linearly. Across 12 layers, A reduces `12*195=2,340` padded blocks and B reduces `12*20=240` completed blocks (180 copies), yet both invoke `build` 156 times.

Live gates matched `stock_gate`, `full_gate`, and `append_gate` across 4,356 visits, 4,344 extensions, and 12 SHA-256 digests, plus `cutoff` (15 masks, 17-way tie, zero placeholder at `p=641`) and warm-up checks of all 156 updates. Offline replay verifies receipts, 12/12 WP-0067 output parity, and unchanged weights and modules, but cannot recompute discarded tensors, live `cutoff` or replay math, `--torch-cpu`, or systemd state. Changed reduction shapes and padding also leave CUDA bit parity unguaranteed on other lengths, GPUs, or builds.

## Timing, updates, and memory

All 12 slots and 9 update pairs completed with zero omissions or retries in `221.7` s (`16.43` GiB min free disk, clean device and lock return). Across ABBA BAAB pairs `(4,5)`, `(7,6)`, `(9,8)`, `(10,11)` (`A-B`), `elapsed_ns` equals `first_choice_ns + post_first_ns + tail_ns` exactly. A ran `16.924`, `16.599`, `16.409`, `16.549` s (median `16.574` s, range `0.515` s) and B ran `16.964`, `16.613`, `16.459`, `16.875` s (median `16.744` s). Page reductions were `-40.7`, `-14.4`, `-50.1`, `-325.9` ms (`0/4` wins, median `-45.4` ms, `-0.27%`) and post-first reductions were `-53.3`, `-13.9`, `-51.7`, `-316.9` ms (`0/4` wins, median `-52.5` ms, `-0.32%`), failing `advance`. Pre-choice (`-0.8` ms median, `2/4`) and tail (`+0.5` ms, `2/4`) were minor.

In the 8 timed 156-update pairs, A median was `43.128` ms (range `1.803` ms) and B median was `43.192` ms, with paired reductions `+0.330`, `-2.848`, `-0.142`, `-0.817`, `-0.281`, `+1.600`, `+0.439`, `-0.694` ms (`3/8` wins, median `-0.212` ms, `-0.49%`, `consistent = false`). All 156 updates take just `43.1` ms (`0.26%` of a page), and eager launch overhead plus B's 156 `copy_` ops, 24 allocations, 12 growth copies, and retained mask ops in `bench.Engine.build` offset the 9.75x block cut at `n<=21`. Dense slots shared `6.79` GiB allocated and `6.97` GiB reserved peaks (`7,418` MiB `nvidia-smi`), hiding B's `192` KiB buffers (`66` KiB over A's `126` KiB), while `updates.py` logs unreset cumulative peaks.

## Blockers, limitations, and handoff

Zero material blockers and no corrections needed. Optional limits are single-page `n<=21` scope without live page switches or `>16` clipping, the `b>=1` precondition, unreset update-replay peaks, unexecuted `--torch-cpu`, and ungeneralized CUDA parity. Disposition is accepted without advancing incremental updates. Smallest follow-up under separate authorization is a research-only multi-document and multi-page comparison of WP-0071 full refresh against stock to test generalization and locate dominant remaining decode costs. This report is my sole change, published verbatim by `eld-coordinator`, receipt pending.
