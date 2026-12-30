# WP-0130 / 002 · Mathematical review of WP-0130

- Path `docs/agent-reports/eld-math-reviewer/WP-0130/002_2026-12-30_review_eld-math-reviewer.md` · [INDEX /002](../../../../INDEX.md#wp-0130--first-line-reader-prototype) · Category review · Author `eld-math-reviewer` · Publisher `eld-coordinator` (verbatim, receipt pending)
- Route Antigravity CLI, requested `gemini-4-neon-xhigh` (`xhigh`), actual Gemini Neon (variant/effort unexposed), session `4522fd4c-61a8-4675-8c74-b6dda16cabeb` (chair-recorded)
- UTC `2026-12-30T20:36:52Z` · `jackgumpe/eledgercare` · `review/wp-0130-math` · `w130-gemini` · Base `a9f31bbc2ac34fd7adb4ab804f79a9663a22f055`
- Reviewed `/004` (`245db34089ffb63e618f4a10c16e403a9cfbb00f`), `/005` (`ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5`) and chair freeze · Status accepted (fixture scope) · Next owner `eld-coordinator`

## Disposition

**Accepted for the bounded WP-0130 CPU prototype.** Claims in [findings.md](../../../research/WP-0130/findings.md), [plan.md](../../../coordination/WP-0130/plan.md), [lines.md](../../../research/WP-0130/lines.md) and [reader.md](../../../research/WP-0130/reader.md) hold mathematically for the WP-0113 single-column fixture, with zero release blockers and two optional wording edits below. No training, accuracy or generalization follows.

## Readings and checks

Supplied readings covered coordination docs, `plan.md`, `findings.md`, `lines.md`, `reader.md` and all six WP-0130 scripts. Read directly in `w130-gemini` were `docs/research/WP-0113/fixture113.py`, `docs/research/WP-0127/grade127.py`, `/004` and `/005` (`/003` absent). Large JSONs (`evidence.json`, `truth.json`) were not opened.

Standalone checks in `w130-gemini` (WP-0066 Python `-I -B`) all exited 0. `git status --short --branch` was clean, `git rev-parse HEAD` confirmed base `a9f31bbc2ac34fd7adb4ab804f79a9663a22f055`, `date -u` gave the UTC timestamp above, `reader130_test.py` (8/8, 1.778s) and `lines130_test.py` (8/8, 0.522s) passed, and `score130.py` passed self-tests and reproduced `evidence.json` totals (192 pages, 828 regions, 1,116 lines, 444 orders, 30 repeated occurrences, frames 67–230, minimum 17–65, slack 48, `short64` 1, `short128` 0, complete 1,116/1,110/1,114, clipped 0/6/2 and exact pages 192/188/190 for `page`/`saved`/`pad1`). `verify130.py` was unauthorized and unrun, leaving raster provenance, `evidence.json` SHA-256 and per-line pixel counts (`26,123` on 5/20, six losses) to `/003` and `/001`.

## Mathematical reconstruction

**Matching and contacts.** One-to-one print-order matching of complete indices is a strictly increasing subsequence, whose maximum `k` is proved by `bisect_left` patience sorting in `score130.py`. Proposals partition into `mixed`, `clipped` and `complete`, with `complete = ordered + duplicates + reordered`, `extra = proposals - ordered` and `missed = refs - ordered`. For tight `< 128` boxes `r`, full ink retention holds iff `box` contains `r`, making `same_pixels == complete` under tight raw projection. Contact counting in `experiment130.py` requires `isolated()` enforcing disjoint vertical bands and `dark == union`.

**Fixture and page 5.** From `fixture113.py`, 12 dense, 24 expanded and 156 ordinary pages total 192 pages, 1,116 lines and 444 orders. Fifteen codes repeat once (four inside dense pages 4, 67, 124 and 184, four across dense pages, seven across boundaries), giving 30 repeated occurrences and minimum `m = 17`. Exhaustive checking proves uniquely one line exceeds 64 frames, page 5 line 42 (1-based, index 41), Order 344 ("yellow bottles", 62 characters plus `44`, `ll`, `tt`, `m = 65`). On 5/20, losing 48 pixels (6 columns short) and 16 under `pad1` fits `300/72` adding 4–5 columns.

**CTC reader.** `ceil(ceil(32w/h)/4) = ceil(8w/h)` holds for all positive integers, `m(y) = U + adjacent repeats` is necessary and sufficient for collapse, and arithmetic confirms 87,088 parameters, `164,352 BT` MACs, receptive field `[4t-31, 4t+31]` and `max(1, |y_b|)` loss normalization. Right zero-padding leaks into up to eight boundary frames in `eval()` mode, requiring equal-width grouping.

## Controls, limits and optional edits

Negative controls in `lines130_test.py` (512×36 oracle, border crop, splits, merges, columns), `reader130_test.py` (impossible alignment, zero tail gradient, locality, fixed state) and `score130.py` (`[1,1,0]` ordering, bad contacts) confirm failure boundaries. Whole-page crop identity leaves no layout contrast on WP-0113, capacity implies representability only, and `saved`/`pad1` remain archive diagnostics rather than independent detectors.

**Optional edits.** Clarify in `findings.md` that line numbers are 1-based (page 5 line 42) unlike 0-based contact indices, and that all 444 orders match completely on `page` while `saved` and `pad1` clip 6 and 2 lines without deduplication. Return verbatim to `eld-coordinator` for publication on `review/wp-0130-math` (receipt pending) alongside `verify130.py` and `/001`.
