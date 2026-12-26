# WP-0092 / 003 · Independent outcome reconstruction for 48-page persistent replay

- Report path · `docs/agent-reports/eld-math-reviewer/WP-0092/003_2026-12-26_review_eld-math-reviewer.md` ([reservation](../../../../INDEX.md#wp-0092--linux-persistent-replay-across-48-pages))
- Category and author · review, eld-math-reviewer · UTC `2026-12-26T05:59:42Z`
- Route and session · Antigravity CLI, requested Gemini 4 Neon xhigh, selected Gemini Neon xhigh (metering unexposed), session auto-assigned (`e034b3f4-87bb-418e-809f-8fb9575e321d`)
- Repo and revisions · jackgumpe/eledgercare `review/wp-0092-replay` (`/dev/shm/eld-wp0092-01a2949b/w092-gemini`), base `2577483ee08cc34e33e057444b18b72a67c825f3`, inspected `b10a5e8260051c52ff26689c140989e2970e6884`
- Related · [WP-0092 / 001](../../eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md), [WP-0092 / 002](../../eld-owner-probe/WP-0092/002_2026-12-26_review_eld-owner-probe.md) · Status · accepted · Next owner · eld-coordinator

## Disposition

**Accepted with no release blockers or required corrections.** This independent non-author review confirms the positive `combined` verdict across timings, controls, memory, diagnostics, parity and return.

## Supplied readings and performed checks

Dispatch supplied routing, plan, WP-0092 / 001, WP-0092 / 002, release excerpt and main WP-0091/0092 modules. I ran only the five authorized commands (`date -u` twice, `git status --short --branch` twice showing clean `review/wp-0092-replay`, `git rev-parse HEAD` confirming `b10a5e8260051c52ff26689c140989e2970e6884`, `python3 -I -B docs/research/WP-0092/check.py` passing with `real torch decorator False`, and `python3 -I -B docs/research/WP-0092/report.py --brief` verifying 545 slots and 34 documents). Native views checked `check.py`, WP-0086 `series.py`, `release.json`, `source-review.json`, `checks.json`, `summary.json`, WP-0090 `trace-1.json` and raw WP-0092 receipts (opening, terminal, return, lifecycle, `document-0`, durations `0/1/32/33`, times `1–32`, boundary traces and memory snapshots).

## Timing reconstruction and breadth

Raw `duration-0/1.json`, `time-1..32.json` and `trace-17/32.json` reconcile Pair 0 exactly. Eager doc 0 spans `283,977,125,731 ns` (`129,866,456,254` dense `w02`, `153,026,686,395` light 15, `1,073,325,088` gaps, `10,657,994` join). Replay doc 1 spans `251,398,421,805 ns` (`114,691,557,536` dense, `135,591,944,642` light, `1,103,927,349` gaps, `10,992,278` join), including `32,204,348 ns` capture in `w01` decode and `634,813 ns` disposal in `w16`, saving `32,578,703,926 ns` (`11.472%`).

Averaging adjacent `AB`/`BA` pair differences in `q=(u+v)/2` cancels additive order bias while `r=(u-v)/2` tracks order asymmetry. Whole-document `ns` wins 8/8 (`4 AB`, `4 BA`), median `31.120 s` (`11.013%`), all four `q` positive (`28.813`–`38.623 s`), balanced `m=31.273 s` clearing `hurdle=2 max(V,O)=3.693 s` and `E/E` floor `0.963 s`. Controls fail block positivity (`q1=-0.284 s`) and margin (`0.183<=0.471 s`), giving `veto=False`. Summed `decode_ns` matches (`8/8`, median `31.203 s` or `11.458%`, `m=31.179 s` over `3.399 s` and `1.039 s`). Totals fall from `2,293.669 s` to `2,033.707 s` (net `+259.962 s` whole, `+259.456 s` decode). All eight preceding-E contrasts pass (`29.803`–`32.579 s`, sum `+250.212 s`), while `following` (`-0.409` to `+2.554 s`) reflects a doc-23 shift without veto.

Both 6% tests (`94E-100P`) pass 8/8, clearing hurdles and 100x floors on whole documents (`14.313` vs `3.691` and `0.963`, in `100 s`) and `w02` (`6.887` vs `2.036` and `0.764`). Gains span `w02` (median `14.704 s` or `11.396%`, net `124.933 s`) and the other 15 windows (`16.545 s` or `10.843%`, net `135.205 s`). All 16 windows pass individually with `sign=1` and no veto (`8/8` on `w02`–`w16`, `7/8` on `w01` after one `-0.344 s` pair-6 loss), meeting uniformity on this register though dependent within eight pairs.

## Memory, diagnostics and eligibility

Snapshots confirm `34+24B` MiB exactly. Above the `7,134 MiB` eager base, bank 1 (slot 17) adds `58 MiB` (`34 MiB` on reusable side stream 1 plus `24 MiB` in pools `1`–`12`), banks 2–8 add `24 MiB` each (`+226 MiB` to `7,360 MiB`), and diagnostic bank 9 (slot 513) adds `24 MiB` (`+250 MiB` to `7,384 MiB`, `216 MiB` across `108` pools). All `151` retained windows (`120` measured, `31` diagnostic) stay flat in total and tagged bytes, `384` eager windows and `543` gaps show zero delta, retries are `0`, and `72` weak refs hold until `0` at disposal.

Diagnostic slots `513`–`544` retain bank `513` across doc 32 to 33 (`w16` slot `528` ends at count `6,105` with `12` live graphs, `w01` slot `529` enters at `6,105` without recapture, slot `544` disposes at `12,210`), passing `146,520` direct and `146,508` delayed byte checks plus cross-document and WP-0090 `w09` digest matches. All `545` slots and `34` joins (`48` pages, `0` edits, `2,423` words, `111` orders) match stock truth, router weights are invariant, and release, review, inventory, terminal and return receipts verify the `9,549.2 s` run met all memory (`7,740 MiB` peak owned), disk (`10.60 GiB` min free) and clean-return guards.

## Limits and handoff

Nonblocking limits are no `--torch-cpu` or `--render` run here, projection byte checks only on diagnostics, Torch-only memory scope with idle cached pools after disposal, one synthetic register on one host with minor pair-0 `w01` cold-start (`~0.75 s`) and doc-23 drift, and no inspection outside this checkout. Minimal optional follow-up is reporting 16-window uniformity and the `226`/`250 MiB` match in WP-0092 / 004 since `--brief` omits them. No denials, writes or external calls occurred. This inline report is my sole change, pending verbatim publication and remote receipt by `eld-coordinator`.
