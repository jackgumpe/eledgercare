# WP-0074 / 002 Independent outcome review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0074/002_2026-12-22_review_eld-math-reviewer.md`
- Reservation: INDEX.md WP-0074 row `002`
- Category: review
- Author: eld-math-reviewer
- Model / effort: Gemini 4 Neon, xhigh requested (runtime not exposed)
- Environment: Antigravity CLI, conversation `680b1c1e-9339-4714-a5ca-7192e08079b6`
- Published by: eld-coordinator, verbatim, receipt pending
- Timestamp: 2026-12-22T03:33:20Z
- Branch: `jackgumpe/eledgercare`, `review/wp-0074-replay`, `w074-gemini`
- Base: `da8ef6513ac26c438bd1aee863cced6fa7893bfd` (packet base, follow-up noted `fcb77fd51292fa925987802598529d60443a3c90`)
- Reviewed: `a092333063b0fa17f1c20f5612946ffcdabd52b0` (source `2e8fb16c7afe6b18098795f01a5faf366394b68b`, release `dc9853be827131f8e9b5650372fcc93ba8de265a`)
- Related: WP-0074 / 001 (`671921b7`), WP-0074 / 004 (`2e8fb16c`)
- Status: accepted
- Next owner: eld-coordinator

## Summary

Independent review found zero blockers and requires no corrections. Offline replay verifies all 301 evidence digests and `summary.json`. WP-0071 summary reuse preserved stock parity and passed every paired timing gate across all three synthetic workloads. Disposition is accepted to close WP-0074.

## Supplied versus performed

Dispatch supplied routing files, the reservation, reporting guides, assignment, plan, `README.md`, `release.json`, and `WP-0070/bench.py`.

On clean `review/wp-0074-replay` at `a092333063b0fa17f1c20f5612946ffcdabd52b0`, I ran `date -u` (`Tue Dec 22 03:33:20 UTC 2026`), `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0074/check.py` (pass), and `python3 -I -B docs/research/WP-0074/report.py` (matched `checks.json` and `summary.json`). I inspected `series.py`, `inputs.py`, `comparison.py`, `report.py`, `check.py`, `reuse.py`, `page_worker.py`, `page_lease.py`, `/001`, `/004`, `summary.json`, and sample receipts. No edits, `--torch-cpu`, GPU, model, install, lookup, or delegation ran.

## Gates, parity, and paired decisions

`/001` caught a stale `start-10.json` deadline, and `/004` verified the `completion_deadline` fix at `2e8fb16c` before launch. All 49 slots finished in 468.6 s (16.6 s startup, 16.5 s final slot) with 7,418 MiB owned peak, 7,134 MiB reserved, 16.22 GiB free disk, 0 foreign compute, and clean return.

All 49 outputs matched stock bytes on Triton prefill. Diagnostic pairs matched 12-layer receipts across `scores`, `decisions`, `attention`, append-only keys, and live masks. `boundary` ($P=827$, 210 tokens) switched masks at tokens 71 and 209 across columns 0..8, 8..17, and 17..25, while top-16 ties ran only in `cutoff.json`.

All three cases passed 6/6 wins on both clocks with median saving above stock range. `short` (100 tokens, 48 builds) saved 262.5 ms (5.06%, min 213.6, range 230.5, decode 5.44%). `order` (222 tokens, 96 builds) saved 817.5 ms (7.23%, min 443.9, range 560.4, decode 7.43%). `boundary` (210 tokens, 96 builds) saved 731.9 ms (6.63%, min 227.5, range 395.5, decode 7.05%).

## Profiling and next target

Across six 16-hit profiles, `selection` led at 17.0-17.4% (`weighting` 9.1-9.4%), ahead of `projection_norm` (8.6-9.0%), `expert_dispatch` (7.8-7.9%), and `history` (1.20-1.23%). `selection` cleared profiling shift over `projection_norm` on `short` (62.3 vs 27.6 ms) and `order` (63.2 vs 61.9 ms), but failed on `boundary` (67.0 vs 83.9 ms), withholding the strict three-case leader call. Still, `selection` beats `history` by 121.3-133.0 ms everywhere, so `selection` merits lower-overhead discrimination ahead of repeated history copies.

## Blockers, limitations, and handoff

Zero blockers and zero corrections needed. Optional limits are host timing mixing launch, wait, and callbacks, small non-independent samples (`n=6` pairs, one GPU), slower `short` first choice (-6.2 ms), parity testing stock equivalence not printed truth, synthetic-only top-16 ties, and offline inability to rerun `--torch-cpu` or live runs.

Disposition is accepted. Next owner is `eld-coordinator`. This report is my sole change, published verbatim, receipt pending.
