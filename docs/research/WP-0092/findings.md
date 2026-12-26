# Router replay saved 31 seconds across the 48-page register

**Keep the twelve router graphs for compatible, serialized Linux research runs.** With a loaded model, replay reduced whole-document time by a median **31.120 s (11.01%)** against the current eager implementation. It won all eight paired comparisons, including the cost of creating and retiring a set of graphs on each pass. The joined OCR output matched the original stock reference every time.

[All pairs and documents](measurements.md) · [Frozen design and definitions](README.md) · [Reproduce offline](reproduction.md) · [Full precision results](../../coordination/WP-0092/summary.json)

![All eight document savings and sixteen window medians. Positive values favor replay.](pairs.svg)

## How much of the dense result survived?

The [earlier 11.58% result](../WP-0090/findings.md) covered only pages 4–6. Those three pages produce 2,878 of 6,105 IDs. A large gain there could hide a penalty on the other 45 pages. [Astra's design](../../agent-reports/eld-rd-carbon/WP-0092/001_2026-12-26_research_eld-rd-carbon.md) tests this directly.

In both arms we retained Linux summary reuse and ordered Entmax. E computes router queries and keys eagerly. P supplies the same inputs to twelve captured CUDA graphs, one per layer. It copies live inputs and clones the results on each visit. The mathematical functions and checkpoint stay fixed. All twelve graphs persist for the sixteen requests of a measured P document. Each request starts a new prompt and history. We measured a sequence of three-page requests with fifteen resets and a page join. The model never received a single 48-page context.

| Paired endpoint | Wins | Median time saved | Median reduction | Balanced saving | Variation hurdle | Eager repeat floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete register | 8/8 | 31.120 s | **11.01%** | 31.273 s | 3.693 s | 0.963 s |
| Summed decode | 8/8 | 31.203 s | 11.46% | 31.179 s | 3.399 s | 1.039 s |
| Pages 4–6 | 8/8 | 14.704 s | 11.40% | 14.638 s | 2.052 s | 0.764 s |
| Other 15 requests together | 8/8 | 16.545 s | 10.84% | 16.642 s | 1.664 s | 1.472 s |

The median document clocks were 283.256 s eager and 251.550 s replay. The table takes paired differences and percentages **before** the median. For example, [E1](evidence/duration-0.json) took 283.977125731 s and [P2](evidence/duration-1.json) took 251.398421805 s. Their difference was 32.578703926 s, or 11.4723% of E1. The next pair reversed order and saved 31.077 s. Averaging the two gives 31.828 s. The median of four such means gives the balanced saving. The clocks run from the first render through durable document publication and a final drain.

All four document block means favored replay. All four endpoints passed the [paired rule](README.md#measure-the-saving-and-its-breadth), with no directional eager-repeat veto. Even after charging 6% of eager time, the balanced margins were 14.313 s per register and 6.887 s on pages 4–6. The [reader](report.py) computes 94E − 100P in nanoseconds. Dividing by 100 gives the remaining margin E − P − 0.06E before conversion to seconds. Both passed. The dense result is close to the prior 11.58% on a separate run. These observations cannot establish equivalence or a guaranteed minimum. All savings here are incremental to the eager Linux comparator. Stock supplied the output reference.

**All sixteen positions passed individually.** Median reductions ranged from 10.44% on pages 46–48 to 11.40% on pages 4–6. Replay won 127 of 128 window comparisons. In round seven on pages 1–3, [replay](evidence/time-417.json) took 12.744 s and [eager](evidence/time-433.json) 12.401 s. Of the 343.636 ms loss, 333.926 ms arose inside decode. [Capture](evidence/trace-417.json) occupied only 28.695 ms of that decode, so removing capture time alone would leave a loss. The complete round still saved 25.871 s. A positive result at every position allows occasional slower individual calls.

## What explains the saving?

Across all eight pairs the eager clocks totaled 2,293.669 s and replay totaled 2,033.707 s. The [clock identity](README.md#measure-the-saving-and-its-breadth) lets us add differences without adding overlapping components.

| Disjoint part | Total E minus P |
| --- | ---: |
| Decode from first choice to stop, including setup | +259.456 s |
| Other time inside requests, including disposal | +0.682 s |
| Inter-request intervals | −0.179 s |
| Join and final drain after the last request | +0.002 s |
| **Whole documents** | **+259.962 s** |

Totals use unrounded measurements. Decode accounted for 99.8% of the net saving. Median recorded capture and disposal times were 28.504 ms and 0.711 ms per replay pass. Those costs are already in the clocks. The result is consistent with the [earlier evidence for cheaper GPU work submission](../WP-0089/findings.md). This experiment measures the complete change, including copies and publication. It cannot assign the improvement to a particular host call, establish GPU saturation, or isolate the speed contribution of keeping a set versus recapturing it every request.

## Check startup, order and drift

[Opus](../../agent-reports/eld-owner-probe/WP-0092/002_2026-12-26_review_eld-owner-probe.md) identified a possible advantage for replay in the first pair. E ran the first dense input after a short stock warm-up. The first eager window took 0.716 s longer than the median of the other 23 eager openings, including 0.671 s extra before the first choice. These clocks cannot distinguish startup from other run variation. Dropping that pair descriptively leaves medians of 31.102 s and 11.006%. All eight remain in the decision.

The largest and smallest savings were consecutive, 46.108 s in round six and 25.871 s in round seven. The eager clock moved from 283.071 s on document 22 to 299.377 s on document 24. With each replay compared to its **preceding** eager pass, rounds six and seven instead saved 29.803 s and 32.089 s. Every preceding comparison remained positive, totaling 250.212 s. The first eager pass after replay took a median 0.238 s longer than the next. This check reuses observations. It cannot separate residual carryover from background drift. The paired rule still includes both unusual rounds.

Eight pairs and eight eager repeat controls mean 32 timed passes over one synthetic register on one RTX 5070 Ti. The sixteen window results share those pairs. The thresholds were fixed before timing and provide no population confidence interval. Cold model loading, other layouts, simultaneous clients and different machines remain open.

## What stayed live?

The [WP-0091 observation](../WP-0091/findings.md) predicts 34 MiB per previously unseen capture stream plus 24 MiB per set of twelve graphs under this allocator behavior. One stream and eight measured sets predict 34 + 8 × 24 = 226 MiB. A ninth set for both diagnostic documents predicts 250 MiB overall.

| Boundary | Torch reserved | Increase from first measured entry |
| --- | ---: | ---: |
| [After warm-up](evidence/memory-1.json) | 7,134 MiB | 0 MiB |
| [First acquisition](evidence/memory-17.json) | 7,192 MiB | 58 MiB |
| [End of measured passes](evidence/memory-512.json) | 7,360 MiB | 226 MiB |
| [End of both diagnostics](evidence/memory-544.json) | 7,384 MiB | 250 MiB |

The first increase comprised 34 MiB of ordinary side-stream storage and twelve 2 MiB graph pools. Each new set added twelve different pools on the same stream. **Reusing an existing set added zero reserved bytes at the observed boundaries.** The total, the tagged sum and the individual stream and pool reservations stayed flat on all 120 further measured requests and 31 further diagnostic requests. All 384 eager calls and 543 intervals between non-warm requests had zero net reservation change. There were no request allocation retries.

Each set retained all 72 tracked objects until disposal and zero afterward. The final 216 MiB of graph pool capacity was idle but still reserved. This distinction matters for a long-running worker. Retiring the objects did not return the reserved capacity to the driver. The largest sampled process usage was 7,740 MiB. Torch counters and periodic process samples measure different things. Neither rules out transient changes between observations or growth on other workloads.

## Output identity and cross-document checks

One stock warm-up, 512 measured requests and 32 diagnostic requests completed without retry. All 544 non-warm outputs matched [WP-0086](../WP-0086/findings.md) byte for byte, including token IDs, stop, parser, source mapping and witness. All 34 joins matched the same ordered 48-page reference. The reference matched all 48 pages of the independently prepared synthetic truth, with 111 order numbers, 2,423 words and zero word edits. Repetition tests preservation on these pages. It supplies no new document families.

The measured passes used output checks and per-layer visit counts. Two excluded passes shared one separate graph set over 32 requests, including [the final window](evidence/trace-528.json) and [the next first window](evidence/trace-529.json). Every layer made 12,210 visits across both passes. All 146,520 query/key pairs matched eager recomputation, and 146,508 survived the next overwrite. The last pair per layer had no subsequent overwrite. All layer digests matched between passes and the two earlier reference windows matched WP-0090. These live intermediate checks carry extra work and are excluded from timing.

## Decision and next experiment

[Neon independently accepted the outcome](../../agent-reports/eld-math-reviewer/WP-0092/003_2026-12-26_review_eld-math-reviewer.md) at `8c71f009fc58d3dec03e955baca4522513b4427a`. The review reconstructed the first pair from the raw clocks, checked the opposite-order comparisons and traced the graph set through the document boundary. The [tables](measurements.md) include the requested per-window decisions and memory checks. Here document and round labels start at one. The evidence filenames and review index them from zero.

Keep the router graphs resident for successive compatible serial requests in research. Bind the set to the same weights, layer objects, input layout and stream ordering. Begin each request with fresh histories. Sharing mutable buffers between concurrent requests would invalidate this argument. Measured passes deliberately paid for a new set per document. The shared set across documents was checked for correctness and memory only.

I recommend testing [Neon's earlier proposal](../WP-0089/findings.md#decision) on **only the three main attention projections** for the existing short request on pages 25–27. Hold router replay constant. For a batch of one and one decode token, let H be the 1 × 1 × 1,280 hidden tensor. Define F(H) as the three outputs of the [native query, key and value projection modules](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L494-L510) before reshaping. The baseline calls F(H) eagerly. The candidate would copy H into a fixed buffer B, replay F(B) and return separate copies of the three outputs. Leave the original views, position advancement, rotation, growing cache, selection and attention outside capture.

If the input copy completes first, every entry of B equals the corresponding entry of H. With the same deterministic module calls, layouts and parameters, the three outputs should agree. Copying before reuse matters. In a scalar example with F returning a key equal to its input, replaying 3 then 5 through one buffer leaves a borrowed first key reading 5. A prior copy still reads 3. Actual kernel identity, byte equality after overwrite and exactly one position advance per step remain obligations for review and measurement.

This is a candidate for a separate design review. Three projections may save too little host work to cover input copies and output publication. Compare synchronized whole-request and decode time against router replay alone with repeats of that comparator, counting setup and disposal. Use the same eight-pair rule above. Include every attempt and withhold the decision on missing or incomplete results. A mismatch, memory growth during reuse, or savings within repeat variation would stop expansion. Keep CPU topology second and adaptive scheduling third. No new execution or product change is authorized by this result.

[Frozen source](README.md) `f58668d01a113a5b343229718a8cdcb27087ecb2` · [Release](../../coordination/WP-0092/release.json) `65e0f5dd78b17bbf44d45913a48634b8b1e55112` · [3,893 sealed records](../../coordination/WP-0092/checks.json) `b10a5e8260051c52ff26689c140989e2970e6884`. The [supervisor](evidence/terminal.json) ran for 9,549.172 s. [GPU returned](evidence/return.json) with the service inactive, worker gone, no compute jobs and the lock reacquired and released.
