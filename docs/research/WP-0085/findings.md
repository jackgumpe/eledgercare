# Do the retained changes still save time over twelve pages?

**The combined path saved a median 13.53 seconds per document (8.39%) across eight matched pairs. Formal qualification remains withheld.** Every pair favored the combined path. The advantage persisted through the last quarter of both dense requests, including the enlarged pages. Both arms produced the same bytes. The frozen reader counted title coordinates as service numbers in both arms, so the separate source check failed on all twelve pages.

A second reading of the saved output accounted for every extra word and recovered the exact visible content on every page. We identified the issue after seeing output. That check explains the failure and leaves the original decision unchanged.

## What ran

We compared stock native Linux A against B, which reused block summaries between full refreshes and skipped the redundant Entmax sort. We kept the existing guards, history layout and expert dispatch. [Priority five](../WP-0084/findings.md) contributed no treatment. The [frozen design](README.md) gives the algorithms, their assumptions and the decision rule. This comparison measures their joint effect.

One [synthetic log](service-log.pdf) has 12 pages, 168 lines and 72 service entries. The worker processed four ordered three-page requests per document. Each started a new 827-token prompt and history. The run used the same RTX 5070 Ti, BF16 checkpoint, native prefill and timing instrumentation for both arms. Standard pages measured 2,550 × 3,301 pixels. Enlarged pages measured 3,301 × 5,100, exactly twice the area. Enlargement left more space around the content. The model still received a single padded 1,024 × 1,024 view of each page. Dense pages had eleven entries each. Light pages had one.

One stock warm-up preceded 16 timed documents in one resident worker. All 65 calls finished naturally with valid guards and no retries, fallback, missing attempts or timeouts. All 64 timed outputs matched the first stock output for their window byte for byte, including the token sequence, stop, raw text and parsed page mapping. All 16 joined documents matched. These are repeated timings of one document. The four windows are linked parts of each repetition.

## What the clock measured

Start at first render and end after durable publication and synchronization. Charge resets, page mapping, intermediate checks and the join. Exclude cold model load, warm-up and the separate truth score. A positive saving means B took less time. For each pair with elapsed seconds A and B, compute the saving A−B and percentage 100(A−B)/A before taking medians. Each column has its own median, so subtracting the first two time columns need not give the third. IDs count emitted tokens including page markers and excluding stop.

| Unit | IDs | A seconds | B seconds | Saved seconds | Saved % | Wins | Timing alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Twelve pages | 3088 | 161.302 | 147.730 | 13.526 | 8.39% | 8/8 | Faster |
| Standard light | 277 | 14.746 | 13.551 | 1.262 | 8.55% | 8/8 | Faster |
| Standard dense | 1268 | 65.197 | 59.739 | 5.466 | 8.37% | 8/8 | Faster |
| Enlarged light | 277 | 15.169 | 13.991 | 1.194 | 7.87% | 8/8 | Faster |
| Enlarged dense | 1266 | 65.925 | 60.240 | 5.715 | 8.67% | 8/8 | Faster |

In pair 1 the saving was 162.970193−147.994542 ≈ 14.976 seconds, or 9.19%. Swapping which arm ran first preserved the direction. The range was 7.72% to 9.19%.

| Pair | Order | A seconds | B seconds | Saved seconds | Saved % |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | AB | 162.970 | 147.995 | 14.976 | 9.19% |
| 2 | BA | 161.403 | 147.691 | 13.712 | 8.50% |
| 3 | BA | 160.921 | 147.669 | 13.253 | 8.24% |
| 4 | AB | 161.241 | 147.680 | 13.561 | 8.41% |
| 5 | AB | 161.370 | 147.879 | 13.492 | 8.36% |
| 6 | BA | 161.008 | 147.768 | 13.239 | 8.22% |
| 7 | BA | 161.364 | 147.558 | 13.806 | 8.56% |
| 8 | AB | 160.322 | 147.949 | 12.373 | 7.72% |

For each adjacent pair of opposite orders, average the two savings to obtain q and halve their signed difference to obtain r (AB first in the subtraction). Let m be the median of the four q. The hurdle is twice the larger of the median absolute deviation of q and the median of |r|. The [predeclared timing test](README.md#how-is-a-gain-decided) requires m above that hurdle, every q positive, seven wins or more and at least three in each order. These are engineering thresholds. No population confidence level follows from them.

| Unit | q1 seconds | q2 | q3 | q4 | m | Hurdle | AB / BA wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Twelve pages | 14.344 | 13.407 | 13.365 | 13.089 | 13.386 | 0.786 | 4 / 4 |
| Standard light | 1.348 | 1.262 | 1.159 | 1.051 | 1.210 | 0.284 | 4 / 4 |
| Standard dense | 5.941 | 5.526 | 5.269 | 5.379 | 5.453 | 0.500 | 4 / 4 |
| Enlarged light | 1.207 | 1.214 | 1.200 | 1.101 | 1.203 | 0.203 | 4 / 4 |
| Enlarged dense | 5.849 | 5.404 | 5.837 | 5.563 | 5.700 | 0.388 | 4 / 4 |

All five timing tests passed. Both dense windows cleared the 840-ID minimum. The final fields in the [primary results](../../coordination/WP-0085/summary.json) remain `complete=false`, `document_pass=false` and `across_all=false` because the reference check below also applies.

## Why the source check failed

The [first output](evidence/output-1.json) starts with this header and entry.

```text
<PAGE><BLOCK>title<LEVEL1>[74, 56, 444, 85]<FORK>Service record Cedar
<BLOCK>text[72, 124, 503, 147]<FORK>At drain 112, David removed the grate.
```

The [frozen reader](../WP-0015/astra/formats.py#L66) expects the block name to be followed by a bracket, allowing whitespace. The extra `<LEVEL1>` or `<LEVEL2>` makes it miss the title and preserve the whole prefix as text. [Scoring](grading.py) takes alphanumeric runs as words and all digit-only words as possible service numbers. On page 1, the expected list is [112]. The reader delivers [74, 56, 444, 85, 112]. The full prefix adds eight words, namely block, title, level1, four coordinates and fork. This occurs once on every page.

All page names occurred exactly twice on their own page, the 12 texts were distinct and all 168 reference lines appeared intact. Still, zero pages had an exact ordered number list. The [original stock score](evidence/first-stock.json) had 96 extra words over 1,183 reference words, or 8.115% word error. A matching stock output alone would miss this failure.

### Check performed after seeing the failure

We used the earlier [title expression](../WP-0016/engine/g0_telemetry.py#L33) on a copy of the raw text. The [separate audit](title_audit.py) removes a title level only next to a complete four-coordinate header and fork. It checks block counts, bounds and page links and compares the visible text with the [independent reference](truth.json) after whitespace normalization alone. It preserves service digits, case and punctuation. Its negative examples include a malformed level, a missing coordinate, a reversed box, a coordinate above 999 and a stray fork.

Across all 16 documents the [secondary result](../../coordination/WP-0085/title-audit.json) was identical. Each had 102 blocks, 12 leveled titles, 12 exact page texts, all 72 service numbers in order and zero word edits. The twelve extra headers explain all 96 edits. This diagnoses a shared interpretation error on this fixture. It cannot establish general geometry accuracy or earn a retrospective pass. Neither the saved outputs nor the primary scorer changed.

## Where the time went

Sums across the eight documents per arm show how much time each phase contributed. The four rows partition the clocks, subject to rounding.

| Phase | A seconds | B seconds | A−B seconds |
| --- | ---: | ---: | ---: |
| First render through choice per window | 26.253 | 25.748 | 0.505 |
| Decode through stop | 1260.826 | 1152.261 | 108.565 |
| Window tails | 1.808 | 2.261 | -0.454 |
| Intervening checks and document join | 1.713 | 1.919 | -0.205 |

Decode saved 108.565 seconds across eight pairs. Including all other work left 108.411 seconds. The enlarged pages cost both arms more before the first choice. To clarify the interval in [review 003](../../agent-reports/eld-math-reviewer/WP-0085/003_2026-12-23_review_eld-math-reviewer.md), the differences between enlarged and standard medians were 0.375–0.411 s for the sum of rendering and input preparation, and 0.432–0.475 s for the full time to first choice. The relative advantage was smaller on the enlarged light window. The dense comparison still favored B by 8.67% on enlarged pages, 0.30 percentage points above standard dense. Page content and order also varied, so that difference cannot isolate a canvas effect.

| Unit | A total s | B total s | Saved s | % of A total | A s/page | B s/page | A ms/ID | B ms/ID |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Twelve pages | 1290.599 | 1182.188 | 108.411 | 8.40% | 13.444 | 12.314 | 52.24 | 47.85 |
| Standard light | 118.373 | 108.735 | 9.638 | 8.14% | 4.932 | 4.531 | 53.42 | 49.07 |
| Standard dense | 522.040 | 477.809 | 44.231 | 8.47% | 21.752 | 19.909 | 51.46 | 47.10 |
| Enlarged light | 121.403 | 111.959 | 9.443 | 7.78% | 5.058 | 4.665 | 54.78 | 50.52 |
| Enlarged dense | 527.071 | 481.766 | 45.305 | 8.60% | 21.961 | 20.074 | 52.04 | 47.57 |

Here each total covers 96 source pages for the document or 24 for a single window. Per-ID values include all elapsed time for that unit. The next table gives separate medians in milliseconds. Render and input are parts of the first-choice interval. Decode runs from first choice to stop. Tail runs from stop through synchronized window publication.

| Window | Arm | Render | Input | To first choice | Decode | Tail | Decode ms/ID |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard light | A | 140.41 | 196.96 | 564.60 | 14169.64 | 14.19 | 51.15 |
| Standard light | B | 140.36 | 197.15 | 572.61 | 12927.97 | 14.90 | 46.67 |
| Standard dense | A | 164.88 | 188.64 | 583.41 | 64567.70 | 47.01 | 50.92 |
| Standard dense | B | 166.11 | 189.54 | 589.53 | 59095.03 | 47.10 | 46.60 |
| Enlarged light | A | 408.42 | 304.84 | 1008.77 | 14115.99 | 44.76 | 50.96 |
| Enlarged light | B | 407.02 | 303.95 | 1004.74 | 12951.83 | 43.38 | 46.76 |
| Enlarged dense | A | 459.80 | 305.32 | 1058.27 | 64777.40 | 77.51 | 51.17 |
| Enlarged dense | B | 459.48 | 304.17 | 1055.29 | 58992.70 | 108.17 | 46.60 |

## Did longer generation erase the advantage?

The standard dense window emitted 1,268 IDs, just over six times the 210 in the earlier inspection control. It reached position 2,094 from a zero-based start, with 41 full summary builds per layer. For N emissions, summing the prefix lengths 828 through 827+N gives 827N+N(N+1)/2. That is 1,853,182 positions per layer for standard dense and 267,582 for standard light. This counts opportunities for work. It does not measure physical reads. Each reset starts this calculation over. No request generated 3,088 IDs continuously.

| Window | IDs per page | Last position | B builds per layer | Saving vs standard light in percentage points |
| --- | --- | ---: | ---: | ---: |
| Standard light | 93 / 93 / 91 | 1103 | 10 | 0.00 |
| Standard dense | 422 / 423 / 423 | 2094 | 41 | -0.18 |
| Enlarged light | 92 / 93 / 92 | 1103 | 10 | -0.67 |
| Enlarged dense | 421 / 423 / 422 | 2092 | 41 | +0.12 |

For quarter j from 0 through 3, subtract choice timestamps at indices floor(jN/4) and floor((j+1)N/4) in increasing time order. Divide by the difference in indices. These are median milliseconds per emitted ID for each arm.

| Window | Arm | First quarter | Second | Third | Final |
| --- | --- | ---: | ---: | ---: | ---: |
| Standard light | A | 51.55 | 51.52 | 50.39 | 50.53 |
| Standard light | B | 47.73 | 46.67 | 46.45 | 46.77 |
| Standard dense | A | 50.97 | 50.67 | 50.93 | 50.83 |
| Standard dense | B | 46.51 | 46.47 | 46.56 | 46.75 |
| Enlarged light | A | 51.18 | 51.04 | 50.77 | 50.65 |
| Enlarged light | B | 46.03 | 46.63 | 47.02 | 46.70 |
| Enlarged dense | A | 51.22 | 51.01 | 51.04 | 51.27 |
| Enlarged dense | B | 46.57 | 46.51 | 46.62 | 46.73 |

In the final quarter, all eight paired decode intervals favored B for each dense window. Median paired savings were 8.03% and 8.84% for standard and enlarged dense respectively. This descriptive check argues against a disappearance of the saving by about 1,260 emitted IDs here. It cannot predict the result at 2,100.

| Arm | First four documents, median s | Last four, median s | Peak allocated MiB | Peak reserved MiB | Peak host RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 161.322 | 161.186 | 6971.8 | 7134 | 7136.2 |
| B | 147.685 | 147.824 | 6971.8 | 7134 | 7136.2 |

GPU peaks are per-call PyTorch counters maximized across calls. Host RSS is a cumulative process high-water mark shared across arms. The [lease return](evidence/return.json) covers 1,223 samples, a maximum observed 7,418 MiB owned on the GPU and at least 16,076,607,488 free disk bytes at sample times. The service exited and the product lock was reacquired and returned. No active compute remained at recheck.

## Decision and next experiment

Keep both changes together as a research candidate. First freeze the title interpretation against positive and negative examples, including a missing entry, an altered digit and ordinary text containing digits. Independently verify that the check still rejects incomplete pages. Then test a fresh document family with a matched short control and a dense request targeting 2,100 naturally emitted IDs. A parity failure, an incomplete page, a missed length target or a failed timing threshold would leave that claim open. The [remaining scale questions](../WP-0081/scale-checkpoint.md) include 48-page throughput, filling the enlarged canvas, separate removal of each change and longer continuous context. No promotion or new live run follows from this result.

## Reproduction and review

Run from the repository root with a standard-library Python 3.12 interpreter. The first replay validates the 431-file inventory and primary results. The second independently reads saved raw text for the supplementary question.

```bash
python3 -I -B docs/research/WP-0085/check.py
python3 -I -B docs/research/WP-0085/report.py | cmp - docs/coordination/WP-0085/summary.json
python3 -I -B docs/research/WP-0085/title_audit.py | cmp - docs/coordination/WP-0085/title-audit.json
```

Source `1ee2a34afc7318f2d2c2a85951037edde529467e` · [release](../../coordination/WP-0085/release.json) `daa61f1d2323d7664387d40008c9d1170da237dd` · primary evidence `91fd9b1e7e71cebfac756a2ee6601da7119b51e1` · secondary source `74c9294385ebe266d621819c92f63a0a26adfa23` · secondary evidence `8695c4f63d899186a003dfa831eacbd4ec0c2937`.

[Astra](../../agent-reports/eld-rd-carbon/WP-0085/001_2026-12-23_research_eld-rd-carbon.md) showed that a faster document can conceal a slower window, motivating separate window decisions. [Opus](../../agent-reports/eld-owner-probe/WP-0085/002_2026-12-23_review_eld-owner-probe.md) identified a race in disk sampling and [checked the revised monitor](../../agent-reports/eld-owner-probe/WP-0085/005_2026-12-23_review_eld-owner-probe.md) before release. [Neon](../../agent-reports/eld-math-reviewer/WP-0085/003_2026-12-23_review_eld-math-reviewer.md) independently replayed both readings and requested that qualification stay withheld. We adopt that disposition. The first timed stock choice took 1.041 s against a 0.565 s median for standard light. It stays in the comparison. The balanced saving for that window fell from 1.348 s to 1.051 s across the four blocks.
