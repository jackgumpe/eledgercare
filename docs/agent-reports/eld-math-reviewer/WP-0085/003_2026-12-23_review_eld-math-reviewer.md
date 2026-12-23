# WP-0085 / 003 · Independent reconstruction of the twelve-page comparison

- Path `docs/agent-reports/eld-math-reviewer/WP-0085/003_2026-12-23_review_eld-math-reviewer.md` · [INDEX.md WP-0085 / 003](../../../../INDEX.md#wp-0085--linux-twelve-page-scale-checkpoint)
- Review · `eld-math-reviewer` · `2026-12-23T21:18:48Z` · **changes-requested (primary pass withheld, evidence verified)**
- Requested `gemini-4-neon-xhigh` at xhigh via Antigravity CLI, client displays Gemini Neon, backend model and applied effort not exposed locally, session recorded by chair on return
- `jackgumpe/eledgercare` · `review/wp-0085-replay` · `w085-gemini` · Base `2c720589b602dd795bec45a83ad2675f15d1d960` · Inspected `8695c4f63d899186a003dfa831eacbd4ec0c2937` · Source `1ee2a34afc7318f2d2c2a85951037edde529467e` · Release `daa61f1d2323d7664387d40008c9d1170da237dd`
- Prior reports [/001](../../eld-rd-carbon/WP-0085/001_2026-12-23_research_eld-rd-carbon.md), [/002](../../eld-owner-probe/WP-0085/002_2026-12-23_review_eld-owner-probe.md), [/005](../../eld-owner-probe/WP-0085/005_2026-12-23_review_eld-owner-probe.md), independent of their authors and chair

## Disposition

**Withhold a frozen primary pass and timing award for WP-0085.** Evidence and `summary.json` arithmetic reconstruct cleanly, and B passed the timing rule on the document and all four windows. Because frozen truth failed (`complete = false`, `document_pass = false`, `across_all = false`), this is not a primary pass.

## Timing, parity, and accounting

Recomputing from `summary.json` and raw receipts confirms 65 valid slots, zero failures or page losses across 192 pages, identical document bytes (`2c7f5f5d...`), exact A/B parity, natural stops under 24,000 IDs, Triton prefill, and clean resets. Dense windows cleared 840 IDs (1,268 and 1,266 IDs, 3,088 total, 41 builds and 1,227 or 1,225 hits/layer in B, versus 10 builds and 267 hits on 277-ID light windows). Gaps plus assembly (`other_ns`) ran 208.4–350.4 ms (0.13%–0.24%), with decode above 97%.

| Unit | IDs | Med A (s) | Med B (s) | Med d (s) | Pct | m (s) | Hurdle (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Document | 3,088 | 161.302 | 147.730 | 13.526 | 8.39% | 13.386 | 0.786 |
| `light` | 277 | 14.746 | 13.551 | 1.262 | 8.55% | 1.210 | 0.284 |
| `dense` | 1,268 | 65.197 | 59.739 | 5.466 | 8.37% | 5.453 | 0.500 |
| `large_light` | 277 | 15.169 | 13.991 | 1.194 | 7.87% | 1.203 | 0.203 |
| `large_dense` | 1,266 | 65.925 | 60.240 | 5.715 | 8.67% | 5.700 | 0.388 |

Every unit won 8/8 pairs (4 AB, 4 BA) with all `q > 0` and `m > 2 max(V, O)`. Aggregate document time matches (1,290.60 s vs 1,182.19 s, 8.40%). Enlarged pages added ~0.44–0.47 s of render and input time, trimming `large_light` by 0.67 percentage points versus `light` while `large_dense` rose 0.30 points over `dense` (dense minus light -0.18 standard, +0.79 enlarged).

## Frozen truth gate versus title audit

Frozen truth failed because WP-0015 `formats.BLOCK` (`b832a7ee...`) rejects heading-level tags. `raw-1.json` through `raw-4.json` prove the model emitted `<BLOCK>title<LEVEL1>[...]<FORK>` on pages 1–3 and 7–12 and `<BLOCK>title<LEVEL2>[...]<FORK>` on pages 4–6. `native_page` kept those 12 headers in `output["text"]`, adding 8 metadata words per page (96 of 1,183 words, 8.11% WER) and four leading box numbers in `actual_ids`, failing `ids_in_order` on all 12 pages despite intact lines and exact labels.

`title_audit.py` applies pinned WP-0016 `TITLE_LEVEL_RE` (`6b9e6d94...`), stripping only `<LEVELn>` in valid title headers. Across all 16 documents it recovers 0/1,183 edits (0.0% WER), 12/12 exact normalized and literal case-and-punctuation matches, and 102/102 valid boxes. Extra words are metadata rather than OCR misses, yet this sensitivity leaves the frozen decision unchanged.

## Resources, blockers, and limitations

All limits held. Suite runtime was 2,502.4 s (4,800 s cap), startup 17.13 s (600 s), max slot 66.34 s (360 s), Torch reserved 6.97 GiB (12 GiB), `nvidia-smi` owned 7,418 MiB across 1,223 samples with zero foreign compute, min free disk 14.97 GiB (14 GiB floor), run dir 5.29 MiB (64 MiB), log 183,448 B (16 MiB), and clean lock return verified. Controls (`cutoff.json`, `fixtures.json`) and router weights matched.

**Primary blocker and minimal correction.** Keep WP-0085's withheld primary record immutable. Claiming a primary pass requires a reviewed successor parser update adopting WP-0016's title-level rule with malformed-header tests before re-evaluation, or recording WP-0085 strictly as timing-passed with frozen truth withheld and clean sensitivity.

**Optional limitations.** This joint arm cannot separate WP-0074 reuse from WP-0077 ordered Entmax. Content, order, unused enlarged canvas, and mild `light` drift (`q` 1.35 s to 1.05 s, plus 0.45 s higher slot-1 first choice) confound cross-window deltas. Timings include observers and cover only this synthetic fixture.

## Operations and handoff

Dispatch supplied routing files, `/001`, `release.json`, and core WP-0085 scripts. I read `check.py`, `page_lease.py`, `checks.json`, `source-review.json`, `rasters.json`, `summary.json`, `/002`, `/005`, `g0_telemetry.py`, `formats.py`, `reuse.py`, `isolate.py`, `truth.json`, and evidence (`opening`, `terminal`, `loaded`, `verified`, `return`, `first-stock`, `cutoff`, `fixtures`, `platform`, `raw-1..5,8`, `output-0..4`, `trace-1,5..8`, `duration-0,1`, `time-1,4`, `start-0,64`, `valid-4,64`). No denial occurred. Offline review omitted `--render`, Torch, and GPU checks.

| Exact command | Result |
| --- | --- |
| `date -u` | `2026-12-23T21:16:13Z`, `2026-12-23T21:18:48Z` |
| `git status --short --branch` | Clean on `review/wp-0085-replay` |
| `git rev-parse HEAD` | `8695c4f63d899186a003dfa831eacbd4ec0c2937` |
| `python3 -I -B docs/research/WP-0085/check.py` | Passed, 12 pages, 1,183 words, 64 fixtures |
| `python3 -I -B docs/research/WP-0085/report.py` | Verified 431 files, `summary.json`, primary pass false |
| `python3 -I -B docs/research/WP-0085/title_audit.py` | 16 docs, 12 titles, 102 boxes, 0 edits, 12/12 literal |

This report is my only change. Next owner is `eld-coordinator` for verbatim publication on `review/wp-0085-replay` (receipt pending) and `/004` reconciliation.
