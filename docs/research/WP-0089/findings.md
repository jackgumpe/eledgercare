# Did faster GPU submission shorten a complete OCR request?

**Yes, on the tested Linux path.** CUDA Graph replay of one fixed section saved a median **1.221 seconds per three-page request (11.16%)**. It finished sooner in all eight pairs. All 35 three-page calls matched the stock reference byte for byte. The full series used one additional stock warm-up.

The comparator was the retained Linux research path with summary reuse and ordered Entmax. Both arms ran on the same machine with the model already resident. This is an incremental saving against that path. It cannot be added to the earlier 48-page saving against stock.

![Replay reduced elapsed time in every pair. The separate eager repeat controls varied in both directions.](pairs.svg)

[All measurements](measurements.md) · [Frozen design and decision rule](README.md) · [Primary record](../../coordination/WP-0089/summary.json) · [Arithmetic and position checks](reproduction.md)

## What changed on the critical path?

[WP-0088](../WP-0088/findings.md) found long gaps before the CPU submitted the next operation. Detailed tracing also altered timing. Here the intervention was to record the exact [router projection](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L365-L377) once per layer and replay it with new inputs. The CPU still supplies each token's hidden state and rotary coordinates. It copies three tensors to fixed buffers and publishes two independent output tensors. Score computation, selection, history, attention, expert calls and stop checks remain outside the graph. No CPU pinning or activity recorder was active.

At each of the twelve layers, the observed input widths were 1,280 for the hidden state and 128 for both position tensors. Inputs were BF16. Keys and queries were FP32. Across 210 decode steps this gives 2,520 calls to the projection per request. The graph preserves the operations within that function. It changes how the host submits them.

| Timed scope | Eager median | Replay median | Median paired saving | Paired percent | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Projection and publication over 2,520 visits | 1.308 s | 0.128 s | 1.180 s | 90.20% | 8/8 |
| Same visits through the key append | 1.344 s | 0.154 s | 1.189 s | 88.60% | 8/8 |
| Full decode through the stop choice | 10.387 s | 9.221 s | 1.198 s | 11.60% | 8/8 |
| Entire request through durable output | 10.985 s | 9.808 s | 1.221 s | 11.16% | 8/8 |
| Entire request charged all graph setup and disposal | 10.985 s | 9.843 s | 1.187 s | 10.85% | 8/8 |

Each difference and percentage is calculated within a pair, then summarized. Subtracting the two arm medians estimates something else. The first two rows are isolated sweeps on saved device inputs. The next two use the same complete requests. The last row is a sensitivity calculation.

The key append consumes only K. As [Astra pointed out](../../agent-reports/eld-rd-carbon/WP-0089/001_2026-12-25_research_eld-rd-carbon.md), the query Q first enters scoring later. An improvement that vanished after publication or during scoring would be insufficient. The local checks passed, and **9.184 of the 9.190 seconds of summed request savings fell inside decode**. The median reduction in issuing-thread CPU time was 1.203 seconds per request. This supports CPU submission as a material cost in this segment. The experiment does not separate Python dispatch, runtime overhead and GPU execution effects. The 58.9% gap share in the earlier instrumented window remains unsuitable as a savings estimate.

## How much variation did the comparison withstand?

We compared eight pairs of identical eager requests and eight pairs of eager versus replay. The order of each pair and the position of each contrast varied by round. Individual replay savings ranged from 0.736 to 1.535 seconds. The largest absolute eager repeat gap was 0.678 seconds.

The four opposite-order averages for elapsed time were 0.831, 1.239, 1.058 and 1.466 seconds. The central two average to 1.149 seconds. That balanced result exceeded both the 0.407-second order and dispersion threshold and the 0.443-second repeat threshold. The equivalent decode result was 1.147 seconds, above 0.395 and 0.435 seconds. Neither repeat comparison showed a qualifying direction.

[Graph setup](evidence/local.json) took 33.440 ms and [disposal](evidence/reset.json) took 0.769 ms. Measured once for the twelve graphs, the cost was 34.209 ms. Across the eight paired requests, 88.098162 − 78.908475 − 0.034209 = **9.155478 seconds net**. Even the smallest saving exceeded the entire recorded cost. This is a resident-worker result given available example tensors. Loading the model, collecting samples for validation and running correctness diagnostics are excluded. A first-use implementation would need its own measurement starting before example acquisition.

## Could a replay have used stale data?

The [saved-input comparison](evidence/parity.json) verified every query and key from a fresh eager pass and two replay passes. Published tensors remained live through subsequent replays. The final 1,037-row key histories matched their reconstruction from the original 827-row seeds and all 210 new keys per layer. The [eager diagnostic](evidence/live-D.json) and [replay diagnostic](evidence/live-V.json) also gave identical tensor receipts and ordered digests for histories, scores, masks, selections, biases, validity and attention results at every layer visit. The checks compared actual projection bytes in memory. Only hashes remain for offline inspection.

Timed requests carried the full witness, binding and reset checks, native stop, parser and exact stock output comparison. They omitted the diagnostic tensor reads. This distinction matters when interpreting intermediate parity. The 12 graphs each executed 5,670 checked or timed replays in addition to their setup launch. That includes 18 local sweeps and nine complete replay calls. The warm-up, collection and diagnostics were excluded from paired whole-request timings. No failed or missing requests were dropped.

## Where did the gain appear?

This is a descriptive check outside the frozen pass criteria. Group the 210 choice-to-choice intervals by the starting marker position, or by whether summaries were rebuilt. Average the per-step difference within each pair, then take the median across eight pairs.

| Starting offsets or event | Intervals per request | Eager repeat difference | Replay saving | Replay wins |
| --- | ---: | ---: | ---: | ---: |
| 0–69 | 70 | −0.42 ms | 5.42 ms | 8/8 |
| 70–140 | 71 | +0.44 ms | 5.65 ms | 8/8 |
| 141–209 | 69 | +0.01 ms | 5.73 ms | 8/8 |
| Summary rebuild | 8 | −0.52 ms | 5.66 ms | 8/8 |
| Summary reuse | 202 | −0.51 ms | 5.71 ms | 8/8 |

The page marker at 141 changed the prior readiness observation, yet replay helped on both sides. The median paired duration difference favored replay at all 210 offsets. Identical repeats favored their second labeled arm at 84 offsets. These positions share the same eight pairs. They supply no additional independent documents.

## Decision

[Neon independently reconstructed the decision](../../agent-reports/eld-math-reviewer/WP-0089/003_2026-12-25_review_eld-math-reviewer.md) at `75cb03ac269e35d6a92bc6b04c93399db8526cca` and accepted the bounded result. The review highlighted the time still needed to finish after the host issued the last operation. In the isolated projection sweeps the median time to issue fell from 1,308.42 to 119.39 ms. The final drain grew from 0.058 to 8.577 ms. Replay can leave work outstanding at the end. We measured through that drain and through the append. Those observations are consistent with faster submission without identifying a specific API as the bottleneck.

Retain this as a Linux research candidate. Neon proposes the main attention query, key and value projections next to test whether there is further submission cost. The [native forward](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L494-L510) also advances position state. Keep that state transition and the growing cache outside any proposed graph, even if a later test includes rotation with explicitly supplied coordinates.

My recommended sequence starts with the same eager/replay comparison on the existing [2,878-token dense request, pages 4–6](../WP-0086/findings.md), keeping the capture boundary fixed and measuring first-use cost. Verify all outputs and confirm that repeated calls reset cleanly across different inputs. A failed byte check, an effect below the repeat threshold or a setup cost that consumes the gain would end that claim. This would test generalization beyond the same short window before increasing the graph's scope. Core topology remains second and adaptive scheduling third. No automatic follow-up, production change or scheduling policy.

## Reproduce

From the repository root with CPython 3.12, run the following. No GPU is needed to check archived timings.

```bash
python3 -I -B docs/research/WP-0089/check.py
python3 -I -B docs/research/WP-0089/report.py --brief
```

[Initial source review](../../agent-reports/eld-owner-probe/WP-0089/002_2026-12-25_review_eld-owner-probe.md) caught a brief printer key error before any live run. [Recheck](../../agent-reports/eld-owner-probe/WP-0089/005_2026-12-25_review_eld-owner-probe.md) accepted the correction at `735b947e0612ff4e6e2bf23e4df2323d465303b4`. [Release](../../coordination/WP-0089/release.json) `71769616a25cfb73661e61f6261f073b1c535c43`. [230 sealed records](../../coordination/WP-0089/checks.json) `d6caed5d56067fbec13b97e061e976fd62c1a803`. The [sole lease returned](evidence/return.json) after 436.8 seconds, with no remaining compute process.
