# WP-0133 / 002 Independent mathematical review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0133/002_2026-12-31_review_eld-math-reviewer.md`
- Reservation: `INDEX.md#wp-0133--matched-geometry-experiment` (WP-0133 / 002)
- Category: review
- Author: `eld-math-reviewer`
- Model / effort: Gemini Neon (requested Antigravity CLI `gemini-4-neon-xhigh`, effort `xhigh`, actual backend and effort not exposed)
- Session: `39ed3b6c-0703-4a9e-af30-1c3697b2e026` (chair records on return)
- Published by: `eld-coordinator` (verbatim pending)
- Timestamp: 2026-12-31T05:06:52Z
- Repo / branch: `jackgumpe/eledgercare` / `review/wp-0133-math` (`w133-gemini`)
- Inspected base: `52a1d549269450f6a4934a97d08c60ca106bfe4f`
- Status: accepted
- Next owner: `eld-coordinator`

## Disposition and checks

Accept the bounded WP-0133 synthetic claims and frozen decision outcomes at `52a1d549269450f6a4934a97d08c60ca106bfe4f` with zero release blockers. No production, GPU, Baidu, or training release is authorized. Supplied dispatch files covered routing, `plan.md`, `findings.md`, `preflight.json`, `synthetic133.py`, `train133.py`, `paths133.py`, `score133.py`, `recount133.py`, `audit133.py`, and `diagnose133.py`. Direct reads inspected `evaluate133.py`, `boundary133.py`, `paths.md`, `score.md`, `boundary.md`, `timing.json`, `fits.json`, and `docs/research/WP-0130/reader130.py`. No files changed.

Standalone commands verified clean `review/wp-0133-math` at `52a1d549269450f6a4934a97d08c60ca106bfe4f` (`git status --short --branch`, `git rev-parse HEAD`, `date -u`) and passed `python3 -I -B` runs of `score133.py` (2,048 two-line cases, 50 rejections), `recount133.py verify` (19 sections matched `results.json`), `audit133.py` (2,304 rows, 30 arms, trace SHA-256 `700e434ce2e5238bb499d5f4a50f4f38c1fd226c0c3d915db73589f9c428519a`), and `diagnose133.py`. Checkpoint replay (`train133.py check`, `evaluate133.py verify`, `viewer133.py verify`) was outside this review's allowlist and stays with systems review.

## Reconstructed math

Scorer identities hold across all 30 arms. Positives satisfy `correct+wrong+missed=1,152` (`varied.line` `423+39+690`), with positive abstentions inside `missed` and negative abstentions outside `false`. Zero false positives and zero abstentions on 1,152 negatives set a 144/576 exact-page floor (template 4), leaving 216 bold ID-bearing pages to discriminate arms. Paired counts satisfy `both+gained+lost+neither=1,152` and `gained-lost=delta correct` (`fixed.line->varied.line` `50+373+0+729`, `old.plain->varied.line` `397+26+116+613`, union `539`). Interaction numerators `1,152*D(P)` match `373-(4-192)=561` (`dual`), `373-(0-513)=886` (`plain`), and `373-(0-403)=776` (`bit`).

Three affine bijections on `800..999` map seven base IDs to 19 unique values (`7+7+7-2`, colliding at `842` and `955`), averaging 22 words/page (`12,672` total). Whole-line CTC frames satisfy `ceil(ceil(32w/h)/4)=floor((32w+4h-1)/(4h))=ceil(8w/h)`, and parameters match `87,088` (`LineReader`) and `21,762` (`Boundary`). On zero-gap bold (`192` IDs), 100% tight-word reading makes `old` accuracy equal joint `(Order, value)` recovery (`129=52+77` `plain`, `19=4+15` `bit`, `148` deterministic `contact`), internal `Order` splits explain every lost bold label (`131+61=192`, `19+173=192`), and both learned locators get `0/192` Times-Roman zero-gap ID boxes (`957-574=383`, `960-576=384`). Thus `bit` fails its rule (`-110` zero-gap IDs, `-41` pages), `varied.line` trails `old.plain` (`-90` IDs, `-55` pages), and `old.plain` beats `old.dual` (`+321` IDs, `+113` pages, `+5.34 ms/page`). Timing medians match `timing.json`, except exact `old.plain/varied.line` is `252,058,549/54,150,663=4.65x`, not `4.66x` from rounded `21.00/4.51`.

## Challenges and optional edits

No blockers arise, but five non-blocking limits apply. First, `synthetic133.py` varies height, offset, and pre-number gap only on digits while fixing `Order` at height 36 in 46-row lines, so `varied` reads tight digits (`576/576`) yet fails tight `Order` (`0/576`) while scoring `552/576` on full-height crops. Over half of `D(plain)` (`513/886`) reflects vertical-framing shift, `varied` on full-height automatic cuts stays untested, and `varied.dual=4` stems from merged narrow-gap crops. Second, negatives never follow `Order` with digits, leaving false-positive, dual-conflict, and crop-cap guards unexercised. Third, `initial` versus `moved` confounds position with grammar, and `audit133.py` uses `$` not `\Z` (benign without newlines). Fourth, single-seed unweighted failure at 0.05% adjacent-cut rarity (`392/786,132`) rejects this `bit` fit without proving contact harmful generally. Fifth, timing uses 12 template-1 pages (23 words/page versus 22 mean), shows ~3.9% jitter across identical `plain` graphs (`20.34-21.14 ms/page`), and charges four-rule `proposals()` cost to single deterministic arms. Optional edits would change `4.66x` to `4.65x` and note that only numeric geometry varied and full-height automatic cuts were untested on `varied`.

## Handoff

Return verbatim to `eld-coordinator` for publication on `review/wp-0133-math` against `52a1d549269450f6a4934a97d08c60ca106bfe4f` (remote receipt pending).
