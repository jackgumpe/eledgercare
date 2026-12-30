# WP-0131 / 002 Independent mathematical review

- Report path: `docs/agent-reports/eld-math-reviewer/WP-0131/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation: [INDEX.md](../../../../INDEX.md) WP-0131 / 002 (ledger `b18b198a9146cef05128daa92620e06dc8ae0669`)
- Category / Author: review / eld-math-reviewer
- Route / Session: Requested Gemini 4 Neon, xhigh effort via Antigravity CLI (interface Gemini Neon XHigh, actual serving variant and effort not exposed), session `6643b655-4580-4638-bf36-2d048f0adae1`
- Timestamp: 2026-12-30T20:48:07Z
- Repo / Branch: `jackgumpe/eledgercare` / `review/wp-0131-math` (`w131-gemini`)
- Inspected base: `dbb76375781816fd31e697647afd7b2a18149c2c` (includes diagnostic `c9b81a4adb55e6b25d0ef14c686e3f242d9498c0`)
- Status / Next owner: accepted / eld-coordinator (verbatim publication, receipt pending)

## Disposition and checks

**Accepted with no release blockers and no required changes.** Routing, [plan.md](../../../coordination/WP-0131/plan.md), [diagnosis.md](../../../coordination/WP-0131/diagnosis.md), [findings.md](../../../research/WP-0131/findings.md), [fit.json](../../../research/WP-0131/fit.json), and WP-0131/WP-0130 scripts were supplied inline. Executed myself in this read-only worktree were five standalone commands (`date -u`, `git status --short --branch` clean on `review/wp-0131-math`, `git rev-parse HEAD` matching `dbb76375781816fd31e697647afd7b2a18149c2c`, `/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0131/score131.py`, and `/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0131/diagnose131.py check`) plus reading [fixture113.py](../../../research/WP-0113/fixture113.py) and [reader.md](../../../research/WP-0130/reader.md). Both Python scripts exited 0 matching saved totals and SHA-256 digests.

## Primary metrics and contrasts

[score131.py](../../../research/WP-0131/score131.py) implements unit-cost Levenshtein `edits` and divides pooled edits by reference characters, allowing rates above 100%. The clean screen requires at least 90% of 384 probes (`ceil(345.6) = 346`) and at most 2% edits (`60/3,046`). Trained tight probes hit 382/384 (99.48%) and 2/3,046 edits (0.066%) versus initial 0/384 and 5,610/3,046 (184.18%), passing the descriptive screen. Subgroups sum cleanly (128 each, `763+951+1,332 = 3,046`), with margin 256/384 (221 edits, 7.26%), tilt 242/384 (258, 8.47%), and zero empties.

Register parity required 1,116/1,116 lines, 192/192 pages, and 444/444 order prefixes. Observed reference results of 643/1,116 lines, 0/192 pages, 1,054/49,306 edits (2.14%), 7/444 order IDs, 2/30 repeated, and 0/672 false IDs properly retain Eleven with spacing I. Uncollapsed denominators hold (444 occurrences, 429 distinct codes, and 30 repeats force 15 codes twice and 414 once, matching [fixture113.py](../../../research/WP-0113/fixture113.py)). Equal totals across `reference`, `page`, `saved`, and `pad1` cannot prove clipping tolerance because `page` matches all 1,116 `reference` boxes (`changed = 0`), `saved` alters six (`changed = 1`, edit-neutral), and `pad1` alters two (`changed = 0`). Splitting at training max 97 frames (`through97` 378/384, 6/7,648 edits, 0.078%, versus `over97` 265/732, 1,048/41,658 edits, 2.52%) sums cleanly but confounds width with length, content, and descender-inflated height.

## Post-result diagnostic and limitations

[diagnose131.py](../../../research/WP-0131/diagnose131.py) hash-checked primary predictions and truth and reproduced all 444 order lines (`prefix` 6/444, 1,028/3,996 edits, `prefix_tight` 444/444, 0/3,996, `digits` 6/444, 62 empty, 1,036/1,332, `centered` 44/444, 21 empty, 725/1,332, `tight` 444/444, 0/1,332). Paired counts satisfy `exact(b) - exact(a) = gained - lost` (`+438/-0` both tightenings, `+400/-0` `center_to_tight`, `+44/-6` `digits_to_center`, proving disjoint exact sets). Nominal resized height `32*d/h` for `d` in 49–51 and `h` in 67–68 spans 23.06–24.36 rows (reported 23.1–24.4) versus 32 tight. Template-assisted post-result framing (oracle cuts `x = 190, 325` verified for 15-pixel gaps and three-column cuts) is sound and preserves primary 7/444. Because `prepare()` scales width by `32/h`, tightening alters height, offset, horizontal scale, and stride-4 phase together while removing a training mismatch where `digits` and `mixed` lacked descenders unlike every order line.

Non-blocking limitations are minor. One-line JSON payloads were not opened per scope, so single-line string examples in [findings.md](../../../research/WP-0131/findings.md) remain uninspected alongside verified totals and hashes. `diagnose131.py` omits a `full` (7) versus `prefix` (6) pairing and checks `same_digits` over full lines, though [fixture113.py](../../../research/WP-0113/fixture113.py) has no other order-line digits and `outside = 443` bounds interference to at most one line. Checkpoint replay and `fit131.py` checks belong to WP-0131 / 001. No training, write, or release follows.
