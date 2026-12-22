# WP-0071 / 002 Independent mathematical and evidence review of twelve-layer summary reuse

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0071/002_2026-12-22_review_eld-math-reviewer.md`
- Sequence reservation: `INDEX.md`, WP-0071 row 2
- Category: review
- Author / agent ID: eld-math-reviewer
- Actual model / effort: Gemini 4 Neon requested at xhigh (requested only, runtime model and effort not exposed)
- Execution environment: Antigravity CLI, session auto-assigned and recorded by chair on return
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-22T00:38:40Z
- Repository / branch: `jackgumpe/eledgercare`, `review/wp-0071-replay`, worktree `w071-gemini`
- Base revision: `b0a4b38e2dc6da92b303e154db64b636575fdd35`
- Deliverable revision: `f06d6df01fbc452ebf9ee14c2ba082381d631b3d` (candidate `0bfa4a020a512161616eb85f0bcbe8713c7e8f9e`, launch `4003b6bff231735014f4bb96348129bf04c77688`)
- Related report: `WP-0071 / 001` (`309c79b7f36785c4b302590be02905326d2d0ca1`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

This independent review found no material blocker and requires no corrections to close WP-0071. Frozen receipts reproduce `docs/coordination/WP-0071/summary.json` identically offline, and twelve-layer summary reuse clears the predeclared descriptive screen on this repeated single-page workload. Disposition is accepted with no launch or product authority.

## Supplied versus performed

Dispatch supplied routing files, the WP-0071 reservation, report guide and template, `assignment.md`, `plan.md`, `release.json`, and `docs/research/WP-0071/README.md`.

On clean `review/wp-0071-replay` at `f06d6df01fbc452ebf9ee14c2ba082381d631b3d`, I ran five exact commands. `date -u` gave `Tue Dec 22 00:38:40 UTC 2026`, `git status --short --branch` and `git rev-parse HEAD` confirmed clean HEAD, `python3 -I -B docs/research/WP-0071/check.py` passed WP-0071 and WP-0070 checks, and `python3 -I -B docs/research/WP-0071/report.py` matched `summary.json` identically. I inspected `reuse.py`, `comparison.py`, `page_worker.py`, `series.py`, `page_lease.py`, `check.py`, `report.py`, `summary.json`, `WP-0071 / 001`, `WP-0070/bench.py`, `WP-0070/positions.py`, `WP-0067/paired_observer.py`, `WP-0066/audit.py`, `local_ocr/worker.py`, pinned HF router and decode source, and receipts (`opening`, `terminal`, `return`, `cutoff`, `loaded`, `verified`, `platform`, `observations`, `start-0/10`, `time-0..10`, `trace-1..10`, `valid-0/2/10`, `output-1`). No `--torch-cpu`, GPU, model, install, lookup, edit, or delegation ran.

## Invariant and parity

After prompt `P=279`, 363 decode steps span `p=279..641` across 12 layers before step 363 selects EOS. With 32-token blocks, `b=floor(p/32)` spans `8..20` and width `n=b+1` spans `9..21`. Under append-only keys, blocks `0..b-1` stay immutable within fixed `n`, and `Engine.build` matches native lines 385–417. Active block `b` updates inside the block, yet `c<=b-4` masks it to `-1e9`, preserving visible scores in real arithmetic. That yields 13 builds (`279` and 32-multiples in `288..640`) and 350 hits per layer (156 builds and 4,200 hits replacing 4,356 stock builds), with 363 fresh block vectors per layer.

Live slot-1 and slot-2 checks compared exact dtype, shape, device, and `uint8` bytes across 4,356 visits, 4,344 prefix extensions, queries, summaries `0..b-1`, presence, scores, allowance, selector tuples, and pre-cast attention, plus live `cutoff` at `p=639..641` (15 mask cases, one stale column). Offline replay cannot recompute discarded tensors, the 12 gate SHA-256 digests, live `cutoff` math, or systemd watchdog and sleep-inhibitor state. Receipts confirm identical slot-1 (`native`) and slot-2 (`reuse`) digests, 11/11 WP-0067 Triton output byte parity, unchanged weights and modules, exact reuse traces with empty stock layers, and exit restoration. Timed slots omit per-layer copies and rely on gate parity, `Witness` positions, traces, and output parity. Under single-page `image_only`, live `block_cand` stays in prompt blocks `0..8`, leaving multi-page switches and live `topm=16` clipping covered only by `cutoff`.

## Timing, memory, and scope

All 11 slots succeeded with zero omissions or retries. Across adjacent ABBA BAAB pairs `(3,4)`, `(6,5)`, `(8,7)`, and `(9,10)` (`A-B`), `elapsed_ns` equals `first_choice_ns + post_first_ns + tail_ns` exactly. Stock ran `18.396`, `19.024`, `17.979`, `18.066` s (median `18.231` s, range `1.045` s) and reuse ran `17.112`, `17.502`, `17.798`, `16.523` s (median `17.307` s, range `1.275` s). Page savings were `+1.283`, `+1.522`, `+0.181`, `+1.543` s (`4/4` wins, median `+1.403` s, `+7.49%`), exceeding the `1.045` s stock range by `0.357` s. Post-first decode saved `+1.284`, `+1.516`, `+0.151`, `+1.540` s (`4/4` wins, median `+1.400` s, `+7.59%`, 99.8% of page saving). Pre-choice (`+5.6` ms median, `3/4` wins, `+33.7` ms slot-8 spike) and tail (`-1.1` ms median, `1/4` wins) were minor.

Dense slots recorded identical `6.79` GiB peak allocated and `6.97` GiB peak reserved memory (`7,418` MiB peak `nvidia-smi` owned, below 12 GiB), 208.8 s wall time, 16.55 GiB min free disk, and zero compute at return. Although `run_infer_multi` resets peaks per call, 12-layer cached tables take about 126 KiB, so zero paired deltas reflect prefill dominance and allocator retention, not zero footprint.

## Blockers, limitations, and handoff

Zero material blockers and no corrections needed. Optional limits are pair 3's `+0.181` s margin, `1.275` s treated spread, single-page single-GPU descriptive scope, unexercised live `>16` clipping, and omitted `--torch-cpu`. Disposition is accepted. Smallest useful next test under separate authorization is a research-only multi-document and multi-page ABBA series (short, dense, and multi-page crossing live page switches and `>16` blocks) to test generalization and variance before any product design. This report is my sole change, published verbatim by `eld-coordinator`, receipt pending.
