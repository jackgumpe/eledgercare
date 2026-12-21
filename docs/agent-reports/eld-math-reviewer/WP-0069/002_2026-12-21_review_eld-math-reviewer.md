# WP-0069 / 002: Independent outcome review of Linux decode attribution

- Path: `docs/agent-reports/eld-math-reviewer/WP-0069/002_2026-12-21_review_eld-math-reviewer.md` (INDEX.md WP-0069 /002)
- Category: review
- Author: eld-math-reviewer
- Route: Gemini 4 Neon (requested `gemini-4-neon-xhigh`, effort `xhigh` requested only, actual effort not exposed)
- Session: Antigravity CLI `7dca6689-f1f2-4275-b327-40575b271550`
- Published by: eld-coordinator verbatim on `review/wp-0069-replay`, receipt pending
- UTC: 2026-12-21T23:16:38Z
- Branch / base: `jackgumpe/eledgercare`, `review/wp-0069-replay` (`w069-gemini`) at `9c81388b487016a45bddcc6d08a6322ff9db8073` (source `0abd292566f5acc3c4c6c4730eb3b0b1cf8412e7`, lease `b6a8650604a751362fdf2ebd33014ff3ff3dc74f`)
- Related: WP-0069 / 001, / 004 (`eld-owner-probe`)
- Status: accepted (diagnostic only, no optimization released)
- Next owner: eld-coordinator

## Summary

Independent outcome review with no instrument authorship or device work. WP-0069 is valid, reproducible and accepted as a stock Linux diagnostic record. No optimization or causal gain is approved.

## Operations performed vs supplied

| Operation | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD`, `date -u` | Clean `review/wp-0069-replay` at `9c81388b...`, `2026-12-21T23:16:38Z` |
| `python3 -I -B docs/research/WP-0069/check.py` | Exit 0, 7 functions, 363 steps, 355 markers/step, regressions passed |
| `python3 -I -B docs/research/WP-0069/replay.py` | Exit 0, 7 valid slots, exact WP-0067 parity, 599,616 rows |
| Scoped reads of instruments, receipts and HF anchors | Confirmed chronology, line spans and raw timestamps |

Dispatch supplied routing docs, `release.json`, `activity.so` build, CUPTI struct checks and lease execution. I did not open `activity.u64.gz`, rebuild code or use hardware.

## Independent cross-check and tracing cost

Raw `time-1..6.json` and `trace-2/3/5/6.json` edges (without `replay.py`) give ordinary mean 18.390 s (slots 1, 4, spread 1.01%) and light mean 18.678 s (slots 2, 3, spread 4.56%, +1.57% vs ordinary, inside light jitter). Over matched steps `477..484` (edges 198 to 206), light mean is 404.78 ms (spread 7.58%), slot 5 (`host`) 400.42 ms (-1.08% vs light, 99.79% CPU) and slot 6 (`activity`) 609.30 ms (+52.16%, +208.88 ms), matching `replay.py`.

Raw trace chronology exposes persistent CUPTI carryover in slot 6. Before enable (steps 0..195), slot 6 averaged 49.93 ms/step vs 51.03 in slot 5. After `stop_trace` in step 208 (steps 209..362), slot 6 stayed at 64.89 ms/step vs 49.36 in slot 5 (+31.5%, +2.393 s), explaining nearly all of its +2.498 s page rise (21.086 vs 18.589 s). Placing slot 6 last protected slots 1..5 and bars whole-page arm pooling.

## Attribution and causal limits

The 143.1 s run had zero foreign compute, 6.97 GiB peak Torch reserved and exact parity on all six dense slots. Two results survive the +52.16% CUPTI perturbation.

First, decode is host-dispatch bound, not GPU-compute or sync-wait bound. Across 8 matched steps on stream 7, GPU active union is 47.63 ms (5.95 ms/step, 7.8% of slot 6, 11.9% of untraced slot 5) across 3,355 tiny kernels and 46,496 CUDA API calls per step (3,331 kernels at step 479 where `Sp == S == 480` skips 24 pads). Sync sites (`count_read` 0.6% with 0.8% GPU overlap, `argmax` 0.7% with 94.3% overlap) total 1.2% of slot 5. Copies and FP32 casts (`index_append`, `main_append`, `casts`) total 1.8% (7.14 ms).

Second, no single site dominates. In slot 5 (400.42 ms), `index_projection` (16.03%) and `selection` (15.50%) differ by 0.52 points, swap at step 479 and invert in slot 6 (`selection` 16.57%, `index_projection` 16.34%). Slot 6 also has a 4.12 ms `gate` spike at step 478. The stable concentration is the combined DASH router and mask region (`index_projection`, `selection`, `summaries`, `attention_mask`, `scoring`, `index_append`) at 201.51 ms (50.3% of slot 5, 52.0% of slot 6), ahead of MoE (22.6%, 528 `expert_call` runs at 10.7%), core attention (17.4%) and `between` (8.7%, including `o_proj` line 531 and layer 0 dense MLP).

Slot 6's +208.88 ms inflation (~562 ns/API call) nearly matches `api_only` (208.05 ms), barring an untraced API-vs-`neither` (353.62 ms) split. Attribution proves no rewrite gain.

## Smallest supported comparison

At `S = 478..485`, WP-0069 bounds Priority 2 (`summaries` reuse) at 7.9% (31.70 ms, rank #6) and opposes promoting Priority 3 copies/casts (1.8%) or `count_read` sync (0.6%). The smallest supported comparison is a single-layer, matched-prefix (`477..484`) trial on the top DASH router region (`index_projection` plus `selection` at 31.5%, or full router/mask at 50.3%), testing one exact-parity host dispatch reduction against stock eager execution before whole-page trials.

## Disposition, blockers and gaps

Zero release blockers exist for the diagnostic. Three optional limitations belong in `/003`. Slot 6's +52.16% window overhead and +31.5% post-disable lag bar whole-page pooling and API-vs-Python splits. The WP-0067 observer (`Witness`) stayed active in all slots with unseparated cost. Single host and activity runs on one page at `S = 478..485` give no variance estimate or long-context bound.

Disposition is accepted for diagnostic evidence only, releasing no optimization. Minimal correction is recording these three limitations in `/003`. Next owner is eld-coordinator.
