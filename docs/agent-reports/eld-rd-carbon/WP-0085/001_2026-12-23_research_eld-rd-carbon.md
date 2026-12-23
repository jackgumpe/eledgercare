# WP-0085 / 001 · Can the combined gain survive all four windows?

**Decide complete-document time first. Require four additional passes to claim a gain throughout this document.** The [checkpoint](../../../research/WP-0081/scale-checkpoint.md) asks whether saved decode work survives larger pages, longer output and the cost of repeated setup. Compare stock A with [summary reuse](../../../research/WP-0074/reuse.py) plus [ordered Entmax](../../../research/WP-0077/isolate.py) B. Keep prefill, dispatch, storage and guards native. The combined contrast cannot identify either contribution.

## Establish what finished

Freeze the PDF, page numbers, dimensions, RGB hashes, source strings and expected row order independently of OCR. For each zero-based window w and local page j, require physical page 3w+j+1. Give each page a unique visible identifier and distinct body records through its final row. Check the first A against those controls. Three markers and correct outer labels can still enclose pages 1,2,2. Reject lost, empty, ambiguous, duplicated or displaced pages for this populated fixture. Report common transcription errors, missed rows and extra text against the full truth denominator separately from page completeness. Freeze matching and normalization before reading A.

Match every subsequent A and B to that window’s first A on the original raster identities, exact prompt, generated IDs, natural stop, guard and path evidence, raw text, parsed pages and links. Preserve all 64 scored calls and 192 page returns, plus the excluded warm-up. On any safety, parity, coverage or deadline failure preserve partial and unstarted slots and withhold a win. Never shorten generation to the stock count. Use it solely as a check.

The [fixed profile](../../../../workers/local_ocr/local_ocr/protocol.py) has no crops. Enlarging 2,550 × 3,301 to 3,300 × 5,100 nearly doubles pixels while the expected three-page prompt stays at P = 827 positions. Record actual dimensions, resizing, legibility and per-page output counts. Compare ordinary light against ordinary dense and enlarged light against enlarged dense. Compare canvases within density. Content differs and position in the document is fixed, so these comparisons cannot separate canvas cost from order, content or drift. Each dense request must independently reach 840 emitted IDs before stop to cover its target. Report valid shorter timings at the lengths reached.

## Check each reset

For N emitted IDs require N+1 choices and guard visits including stop, 12N decode layer visits, fresh histories, counters and summaries per request, live marker masks and restored methods after exit. Within a request keep history across page changes. B builds at P and subsequent multiples of 32 through P+N−1. At N = 840 that is 28 builds and 812 hits per layer, ending at position 1,666.

Four [210-ID calls](../../../research/WP-0083/evidence/trace-6.json) give the same 10,080 layer visits as one 840-ID call. Yet each ends at 1,036. Summing visible rows P+j+1 for j from 0 through N−1 yields NP+N(N+1)/2 per layer. Four separate prompts give 783,300 total versus 1,047,900 in one longer generation. Neither count measures physical traffic.

## Decision and counterexample

Use the [planned](../../../coordination/WP-0085/plan.md) eight document pairs, AB BA BA AB twice. Time before first render through durable mapping, writes and final drain. Reconcile each duration to four request clocks plus the uncovered gaps and document overhead. Keep prefill through first choice, decode quarters and tail distinct. Track host and device peaks and late drift. Apply the [same decision](../../../research/WP-0081/README.md#gates-and-measurements) separately to the document and each fixed window. Each has eight paired differences d = A−B in nanoseconds. Report the median of 100d/A. Do not pool correlated windows.

For each consecutive two-pair block take AB and BA savings x and y. Set q = (x+y)/2, r = (x−y)/2 and m = median(q). Require seven or eight strict wins, at least three per order, four positive q and m > 2 max(median|q−m|, median|r|). Reverse signs for slowdown. Otherwise leave unresolved.

Suppose every pair has window seconds A = (10,50,20,60), B = (9,46,20,61), with all costs included. The document passes at 140 versus 136 seconds, saving 2.86%. Enlarged light ties and enlarged dense passes the slowdown rule, falsifying retention across all windows. A missing pass limits the claim. Passing every comparison establishes direction only for these fixtures. Continuous 12-page context, other families and 48 pages remain open.

## Runtime and record

- The [old scorer](../../../research/WP-0077/series.py#L68-L72) rejects a 400-second document even with four 100-second requests. Validate 360 seconds per request and 4,800 seconds for the suite separately. At 600 seconds startup and 360 warm-up, 64 scored calls share at most 60 seconds each on average before other overhead. Three enlarged RGB rasters occupy 151,470,000 bytes uncompressed. Keep them in memory and retain hashes within the 64 MiB private disk budget.
- Research · eld-rd-carbon · 2026-12-23T20:23:11Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0084/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a` under historical ID. Requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0081 and WP-0084 /001 author, distinct from chair. No self-acceptance.
- jackgumpe/eledgercare · `research/wp-0085-design` · `/dev/shm/eld-wp0085-01a2949b/w085-astra`. Base `2c720589b602dd795bec45a83ad2675f15d1d960`, clean inspected dispatch `9ef270c81303d745410cc55512505d2ef6a13abb` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` checked all 11 archived inspection traces at `1aeb53f047626bc89be77918a3da21b5df29fc7a`, counts, budgets and both timing examples using the extracted original decision. No new fixture, measurement, device or external work. The chair owns separate release on CPython 3.12.10, Torch 2.13.0+cu130, CUDA 13.0 and checkpoint `0480966938291445591f69f08a13b041c073a96a`.
- Sole [reserved](../../../../INDEX.md#wp-0085--linux-twelve-page-scale-checkpoint) addition `docs/agent-reports/eld-rd-carbon/WP-0085/001_2026-12-23_research_eld-rd-carbon.md`. Unstaged, no commit or push. Unchanged publication and remote verification pending eld-coordinator. Next reviewer eld-owner-probe.
