# WP-0134 / 002 Mathematical Review of Final Reader Trial

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0134/002_2026-12-31_review_eld-math-reviewer.md`
- Reservation: `INDEX.md#wp-0134--final-reader-trial`
- Category: review
- Author: eld-math-reviewer
- Route: Gemini 4 Neon, Antigravity CLI, xhigh requested, actual effort not exposed
- Session: `60f604bb-6936-4d81-94ab-874859f4b284` (chair records receipt)
- UTC: `2026-12-31T05:28:38Z`
- Branch: `jackgumpe/eledgercare`, `review/wp-0134-math`, `/home/eledgercare/dev/eledgercare-worktrees/w134-gemini` (clean)
- Inspected base: `89db551d525ab07917df4521c08a40b987291ace`
- Disposition: accepted (retire confirmed, no release blockers)
- Next owner: eld-coordinator (verbatim publication pending remote receipt)

## Summary and checks

Disposition is **accept** for the retirement verdict in `docs/research/WP-0134/findings.md` with zero release blockers and no corrections needed. Supplied readings covered the WP-0134 assignment, plan, findings, five scripts, `preflight.json`, `fits.json`, and `timing.json`. Direct worktree reads checked `WP-0133` scoring, path, generator, evaluation, training, and plan files plus `WP-0128` README, spatial, and state docs. Standalone `date -u`, `git status --short --branch`, and `git rev-parse HEAD` confirmed `2026-12-31T05:28:38Z`, clean `review/wp-0134-math`, and `89db551d525ab07917df4521c08a40b987291ace`. All four public Python checks passed.

| Command | Result |
| --- | --- |
| `python3 -I -B docs/research/WP-0133/score133.py` | 2,048 two-line cases, 50 invalid inputs passed |
| `python3 -I -B docs/research/WP-0134/score134.py test` | 308 pass, 307 fail, error and missing-row checks passed |
| `python3 -I -B docs/research/WP-0134/score134.py verify` | Matched `results.json`, trace `a471d9ed97dac37f0e121ebb4478669719934b63bb8b47d1f94c0db44cef4921`, `retire`, 6 failures |
| `python3 -I -B docs/research/WP-0134/audit134.py` | 480 two-digit, 360 four-digit, 13 four-digit extras, 384 Noto `Orde` |

## Independent reconstruction

In `pages134.py`, 48 blocks per face across masks `1110`, `1010`, `0111`, and `0000` yield 192 pages (144 ID-bearing), 384 positives, and 384 negatives per face (960 pages, 3,840 lines). Counting `(p+i+rep) mod 4` on negatives gives 96 two-digit, 72 four-digit, 96 Order-color, and 120 Gate-only lines per face (480, 360, and 1,080 overall). Training digits start with 1–7 and test digits with 8–9, while identical texts repeat 161 targets across faces, making counts paired totals rather than independent draws. Both arms share ordered labels with minimum CTC slack 8 and unequal frames (137,984 single vs 131,136 mixed), and parser plus regex match exact ASCII-space rules.

Exact 80% rounding uses `5*C(f) >= 4*384 = 1,536`, giving threshold 308 (`5*307 = 1,535 < 1,536 <= 1,540 = 5*308`). Under `mixed.auto`, `Helvetica-Bold` retains the 342 comparator (`89.1%`) with zero wrong positives. Six conjunctive gates fail, namely `Ubuntu` (241, -67, 10 extras), `DejaVuSans` (131, -177, 0 extras), `NotoSerif` (0, -308, 2 extras), and `Times-Roman` (256, 1 extra). Pooled fresh hits rise from 85 (`old` and `single`) to 372 of 1,152 (`+287`), total hits reach 970 of 1,920 with 13 extras and 569 of 960 exact pages (253 of 576 fresh). Matched `(page, line)` pairing cancels joint hits so `C(b)-C(a) = gained-lost`. Medians from `timing.json` divided by `30e6` match 20.68, 20.42, 20.38, 4.31, and 4.45 ms/page. Retirement follows unconditionally.

## Design reasoning, limitations, and gaps

Retiring the frozen separator follows from 389 fresh automatic losses, 128 trained `Times-Roman` losses, and all 13 extras on four-digit near misses like `(286, 4)` and `(398, 4)`. Seeing `Orde` on all 384 `NotoSerif` reference lines shows reader fragility beyond segmentation, and uniform sampling with `h(Δ) = h(0)exp(-λΔ)` supports deferring liquid feedback.

Three non-blocking caveats affect future work only. Calling Option 1 "Test this first" lacks evidence over Option 2, and omitting a matched-encoder CTC control from the paired Option 1 vs Option 2 test confounds decoder choice with encoder and separator changes. Option 2's prefix product should include the `L+1` end probability, and `811` ties CTC's `L+r = 4` rather than separating both bounds. Negative-line abstentions (`?`) fail `exact_pages` without incrementing `false`, so `gate()` omits them.

Checkpoint and font replay belong to `/001` and were not run, and raw `results.json` and `traces.json.gz` were not opened, so unprinted cells (`mixed.tight`, `mixed.full`, `mixed.line`, `speed.line`, `positive_pages`, zero-loss splits) rely on `score134.py verify` matching `results.json`. No files were written.
