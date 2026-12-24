# Does the Linux speed advantage last across 48 pages?

**Yes for this register.** Reusing summaries and removing the redundant Entmax sort saved a median **35.46 seconds per complete document (10.08%)** against stock. The combination won all eight document pairs and every one of the 128 linked three-page comparisons. Fifteen of the sixteen windows also cleared the required consistency test. We withhold a claim of uniform improvement because the saving varied too much on pages 25–27.

The dense request reached **2,878 naturally generated tokens**. Its median saving was 12.92 s (8.26%). All 48 source pages, 111 order numbers and 2,423 words matched. **Keep both changes together for Linux research.** Reuse has the stronger individual evidence. The smaller ordered Entmax effect qualifies on complete documents and remains uncertain in the dense request.

## How much does each change contribute?

We ran three separate sets of adjacent pairs in one resident worker, each with four pairs in each order. A is stock, R reuses summaries only, E uses ordered Entmax only, B includes both. Each comparator C was paired with new B runs. The [protocol](README.md) defines the changes, controls and decision before first observation. Positive differences favor B.

| Comparison on 48 pages | Median C | Median B | Median paired saving | Median paired % | B wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Both changes against stock A | 348.524 s | 312.437 s | 35.461 s | 10.08% | 8/8 | Faster |
| Add summary reuse to E | 315.783 s | 289.283 s | 21.925 s | 7.06% | 8/8 | Faster |
| Add ordered Entmax to R | 302.132 s | 299.310 s | 3.670 s | 1.22% | 7/8 | Faster |

For every pair, calculate C−B and 100(C−B)/C before taking medians. The median of differences can differ from the difference of medians. The two component numbers measure conditional effects. Adding them would give a misleading estimate. No comparison directly pairs R alone or E alone with stock. The same B code had medians from 289.283 to 312.437 s at different times during the run, a 7.41% change relative to the first group. Comparing across groups could swamp the smaller effect. The [timing appendix](measurements.md) gives every pair, the balanced blocks, cost per page and token, phase accounting and drift.

[Design review](../../agent-reports/eld-rd-carbon/WP-0086/001_2026-12-24_research_eld-rd-carbon.md) identified that the prior installer could accidentally enable reuse in the Entmax-only arm. The [new binding](components.py) gives E native scoring with an isolated selector. We checked function identities on entry and exit, threshold bytecode, the native decode visits, cache refreshes and restoration after each request. Ordered execution follows from the pinned call path and those bindings. We did not add a per-call counter inside the threshold. [Opus](../../agent-reports/eld-owner-probe/WP-0086/002_2026-12-24_review_eld-owner-probe.md) reviewed this separation and the title reader before release.

## What actually completed?

The [synthetic register](receipts.pdf) has 48 unique pages. Pages 4–6 use the enlarged canvas with 22 orders each. The other 45 pages are light, at one order each. The enlarged first and last windows are short controls. w01, w02 and w16 use 3,301 × 5,100 pixels. Other windows use 2,550 × 3,301. Each is fitted to one padded 1,024-square model view. A different mix of dense pages could change the result.

Every document emitted 6,105 IDs over sixteen sequential three-page requests with fifteen intervening resets. The worker kept the model loaded. It started each request with a fresh 827-ID prompt. The dense request had page markers at offsets 0, 959 and 1,919, reached position 3,704 and used 91 builds and 2,787 hits per layer when reuse was enabled. The dense target was 2,100. The document throughput result does not establish 48 pages of continuous context.

One stock warm-up and all 768 scored calls finished. There were no retries, timeouts, fallbacks, structural failures, omissions or unstarted slots. We checked 293,040 emitted IDs and 2,304 page returns. All native outputs matched the first stock reference per window including raw text, token IDs, stop, guards and links. All joined documents matched byte for byte. This is repeated measurement of one register on one RTX 5070 Ti. The time includes rendering, checks between requests, resets, mapping, joins, durable publication and synchronization. It excludes model loading, warm-up and separate truth scoring.

### Did the new reader hide OCR mistakes?

The previous [service-log result](../WP-0085/findings.md) remains withheld. Its scorer included title coordinates among the service numbers. We froze the [new reader](headings.py) before this fresh register ran. It removes the heading level only inside a complete title header. It validates the geometry and checks literal text separately. The [CPU controls](../../coordination/WP-0086/cpu-checks.json) reproduced 192 historical page texts, representing 12 distinct pages. Tests rejected broken headers, missing and duplicated orders, changed words and numbers, altered labels, empty pages and displaced pages. Ordinary digits, leading zeros and punctuation survived.

The [stock score](evidence/first-stock.json) found all 279 source lines, all labels and all 111 order numbers in order. It found zero word edits over 2,423 words. A second chair check split the original raw blocks separately and matched all 48 pages to the [source](truth.json) after collapsing whitespace alone, including case and punctuation. It found 207 blocks, 48 of them leveled titles, per document. These checks concern plain synthetic text. They establish neither table accuracy nor general box accuracy.

## Where was the saving reliable?

Each window below has eight paired comparisons per group. The percentages are medians. A win clears the [balanced timing rule](README.md#timing-and-falsification). Open means neither direction qualified. No window passed the slowdown rule. The windows share documents and cannot be pooled as independent trials.

| Window | Pages | IDs on each page | Total | Both over stock | Ordering added to reuse | Reuse added to ordering |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| w01 | 1–3 | 84 / 85 / 84 | 253 | 8.72% (win) | 1.22% (open) | 7.49% (win) |
| w02 | 4–6 | 959 / 960 / 959 | 2878 | 8.26% (win) | 1.18% (open) | 7.29% (win) |
| w03 | 7–9 | 70 / 70 / 69 | 209 | 9.71% (win) | 0.75% (open) | 7.14% (win) |
| w04 | 10–12 | 70 / 70 / 69 | 209 | 11.24% (win) | 1.81% (open) | 6.96% (win) |
| w05 | 13–15 | 70 / 71 / 69 | 210 | 12.31% (win) | 1.45% (open) | 7.37% (win) |
| w06 | 16–18 | 70 / 70 / 69 | 209 | 11.96% (win) | 0.57% (open) | 7.08% (win) |
| w07 | 19–21 | 70 / 70 / 69 | 209 | 10.80% (win) | 1.72% (open) | 7.69% (win) |
| w08 | 22–24 | 70 / 70 / 69 | 209 | 11.84% (win) | 0.71% (open) | 6.72% (win) |
| w09 | 25–27 | 70 / 71 / 69 | 210 | 8.02% (open) | 2.02% (open) | 7.09% (win) |
| w10 | 28–30 | 70 / 70 / 69 | 209 | 9.02% (win) | 1.03% (open) | 7.07% (win) |
| w11 | 31–33 | 70 / 70 / 69 | 209 | 8.84% (win) | 0.70% (open) | 6.82% (win) |
| w12 | 34–36 | 70 / 70 / 69 | 209 | 8.23% (win) | 1.74% (win) | 6.47% (win) |
| w13 | 37–39 | 70 / 71 / 70 | 211 | 7.57% (win) | 1.22% (open) | 6.72% (win) |
| w14 | 40–42 | 70 / 70 / 69 | 209 | 7.39% (win) | 0.55% (open) | 7.33% (win) |
| w15 | 43–45 | 70 / 70 / 69 | 209 | 7.81% (win) | 2.37% (win) | 7.27% (win) |
| w16 | 46–48 | 84 / 85 / 84 | 253 | 8.93% (win) | 0.50% (open) | 6.71% (win) |

- **Stock versus both, w09.** B won eight times with a median saving of 8.02%. The median saving was 0.548 s with stock first and 1.417 s with B first. The median balanced block saving of 1.154 s fell short of the 1.344 s dispersion and order threshold. The variability was concentrated in decode. This withholds the uniform claim even though the document passed.
- **Ordering added to reuse, w02.** Seven wins gave a positive median, but the third pair lost 1.908 s and the fourth won 1.887 s. Their average was −10.39 ms. A single nonpositive block rules out a pass. At document level the same two pairs averaged +0.509 s. Two of sixteen individual windows qualified for this component. That weaker result belongs beside the whole-document win.
- **Reuse added to ordering.** All sixteen windows passed, including w02 at 7.29%. This is the strongest evidence for an individual change in this run.

## What became expensive as generation continued?

Across the eight stock pairs, 278.192 of 283.668 seconds saved came from generation between first choice and stop. Decode still accounted for 96.30% of B's total time in that group. The [phase breakdown](measurements.md#elapsed-time-by-phase) charges the remaining work too. Host memory reached 7,135.8 MiB, a process high-water mark. Per-call GPU allocation peaked at 6,971.8 MiB, with 7,134 MiB reserved in every group. Peak counters cannot rule out smaller transient changes.

The following are medians in milliseconds per emitted ID. The two short columns cover their entire decode. Q1–Q4 partition the dense decode into quarters at the choice edges specified in the protocol.

| C | Arm | w01 | w16 | w02 Q1 | Q2 | Q3 | Q4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | A | 53.903 | 54.409 | 54.106 | 53.941 | 53.919 | 55.012 |
| A | B | 49.293 | 49.077 | 49.522 | 49.614 | 49.044 | 48.614 |
| R | R | 48.178 | 47.537 | 47.640 | 48.142 | 47.301 | 47.463 |
| R | B | 47.040 | 47.429 | 47.313 | 47.412 | 47.247 | 47.176 |
| E | E | 50.077 | 49.723 | 49.889 | 50.179 | 49.623 | 50.072 |
| E | B | 45.713 | 45.754 | 45.682 | 45.825 | 45.672 | 45.736 |

The stock comparison favored B in every dense quarter of every pair. Median paired savings by quarter were 9.18%, 6.96%, 7.43% and 10.10%. This is descriptive. The 8.26% full-window saving is 0.46 percentage points below that of the first short control. Density, content and order also differ.

[Astra](../../agent-reports/eld-rd-carbon/WP-0086/001_2026-12-24_research_eld-rd-carbon.md) proposed the adjacent final 512-step spans. Each has 16 refreshes under reuse, identical offsets modulo 32 and the same 990 scan starts per repetition check. The later span sees 262,144 more prefix positions per layer. Here the spans run from choice 1,854 to 2,366 and from 2,366 to 2,878. The page switch at 1,919 lies in the earlier span. These are imperfect controls for history length.

| C | Arm | Earlier ms/ID | Later ms/ID | Median change | Later costlier out of 8 | w16 vs w01 change | w16 costlier out of 8 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | A | 53.787 | 55.225 | 2.30% | 8 | 1.17% | 6 |
| A | B | 48.813 | 48.723 | -0.68% | 3 | -0.51% | 3 |
| R | R | 47.228 | 47.616 | 0.57% | 7 | -0.89% | 2 |
| R | B | 47.157 | 47.092 | -0.86% | 3 | -0.41% | 4 |
| E | E | 49.837 | 49.832 | 0.15% | 6 | 0.22% | 5 |
| E | B | 45.649 | 45.872 | 0.45% | 6 | 0.92% | 6 |

Stock showed a 2.30% rise in cost per token, with all eight later intervals more expensive. With both changes active in the same group, the median fell 0.68%. The other B groups showed mixed signs. The expected consistent late rise under both stock and B did not appear. This weakens the case for a storage rewrite on this evidence. It cannot attribute the stock rise to a specific operation.

## Does the rolling repetition index deserve another live trial?

The separate [CPU replay](guard-replay.md) used every first-stock token stream with the original 1,024-token guard window and 35-token rule. The scan and local index agreed on all 6,121 prefix decisions including stop. There were 2,575,090 candidate starts and no nonempty bans. The [earlier constructed stress](../WP-0084/findings.md) remains important for nonempty decisions and expiration.

| CPU sequence | Native scan | Local rolling index | Median paired saving | Local wins |
| --- | ---: | ---: | ---: | ---: |
| Complete register | 1,031.50 ms | 6.53 ms | 1,024.99 ms | 8/8 |
| Dense w02 | 935.40 ms | 3.78 ms | 931.68 ms | 8/8 |
| Short w01 | 9.87 ms | 0.25 ms | 9.63 ms | 8/8 |
| Short w16 | 9.71 ms | 0.21 ms | 9.50 ms | 8/8 |

The median native scan charge is about 0.30% of stock document time and 0.59% of dense request time as a scale comparison. Even including instrumentation in the full CPU loop, the paired document saving was only 1.025 s. The CPU replay uses a recording sink and leaves out concurrent model work and device writes. These ratios give neither a bound nor an observed live speedup. Keep the native guard.

## Decision

Close this scale lane. Retain summary reuse and ordered Entmax together in Linux research. Keep native history, dispatch and repetition processing. The speed result is for this fresh register with observers active. The prior service-log award stays withheld. No model change has entered production.

If more speed work is warranted, first establish how much of the remaining roughly 46–49 ms per emitted ID in B comes from the observer and execution conditions. The same code drifted more across groups than the incremental Entmax saving. Across all B calls in the stock group the issuing thread recorded CPU time equivalent to 99.79% of the summed window clocks. The [measurement boundaries](page_worker.py#L53) are slightly wider for the thread counter. This can include active waiting, driver work and instrumentation, so it cannot distinguish a busy host from an active wait. [Earlier short traces](../WP-0069/findings.md) also showed that tracing can perturb the timing. Start by pairing identical B runs to measure background variation in time per emitted ID. Then compare ordinary and light instrumentation at fixed outputs and endpoints. A timing change smaller than the repeat variation would leave the source of the delay open. Profile the leading remaining operation only after it can be distinguished from that variation. The present measurements do not identify a dominant kernel.

## Reproduce

[Primary protocol](README.md) at `3dd9c52343e25507156a3987f34fd9481ae2fa53` · [release](../../coordination/WP-0086/release.json) `56307dede8e4d46ef1b1217119e342f6729ba78a` · [primary evidence](../../coordination/WP-0086/checks.json) `f1f12a6704b05420c655240892fc94cb82b7e921` · [CPU source](guard_replay.py) `e2d7ab9791c07a99f93f49e096ad89e14929a780` · [CPU timings](guard.jsonl) `75d800262b10fc8c7ab905bdc9cf40aaa3880bc7`.

Run from the repository root with CPython 3.12. The primary replay verifies 4,719 sealed records before comparing the results. The CPU replay recomputes masks and verifies the 256 recorded measurements. No model or GPU is needed.

```bash
python3 -I -B docs/research/WP-0086/check.py
python3 -I -B docs/research/WP-0086/report.py | cmp - docs/coordination/WP-0086/summary.json
python3 -I -B docs/research/WP-0086/guard_replay.py
```

The [return receipt](evidence/return.json) records the inactive unit, absent worker and supervisor, recovered lock and zero remaining compute. [Neon](../../agent-reports/eld-math-reviewer/WP-0086/003_2026-12-24_review_eld-math-reviewer.md) independently replayed the live and CPU evidence and accepted the scoped conclusions. We agree that persistent per-token work and timing variation deserve priority over a live guard or storage change. We qualify the interpretation in four respects. The document drift coincided with the dense Entmax loss, but the clocks cannot determine its cause. Directory scans share their interval with other work. The CPU ratios are scale comparisons using stock medians, with no upper bound on a live effect. The late intervals were mixed for B and consistently rose for stock. We report the two separately.
