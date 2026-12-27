# The first serial request missed six coordinates

**Inconclusive for decoding.** The [first release](../../coordination/WP-0100/release.json) at `558ae9da7750f0b6ce176a6e69ffafabf9046199` stopped on its first control. No second serial request and no paired operation ran. The [candidate](https://github.com/jackgumpe/eledgercare/tree/3226a3e71bc4fbd667cef591a59baef816e858a5/docs/research/WP-0100) had its normal prompt, native guards, summary reuse, ordered Entmax, fresh router graphs and detailed monitoring. Its first request after loading was the w09 test itself.

The [saved Linux response](../WP-0092/evidence/output-25.json) and [observed response](evidence/transcript.json) have the same nine text blocks, 210 emitted IDs by count, three markers and final stop. Removing the nine coordinate tuples makes the strings identical. Six individual IDs differ, the first at zero-based choice 59. That precedes even the first proposed start at 69. A register that uses page coordinates needs to know this even if the text still reads correctly.

| Choice | Source page | Box on page | Edge | Saved | Observed |
| ---: | ---: | ---: | --- | ---: | ---: |
| 59 | 25 | 3 | right | 378 | 379 |
| 83 | 26 | 1 | right | 434 | 435 |
| 102 | 26 | 2 | right | 695 | 696 |
| 130 | 26 | 3 | right | 357 | 358 |
| 157 | 27 | 1 | bottom | 77 | 78 |
| 197 | 27 | 3 | top | 153 | 152 |

The [trial](evidence/trial-0.json) recorded one prompt, 210 cached inputs per layer and 2,520 visits. It contains no staged row. [The decision](evidence/decision.json) classifies a mismatch against history. It cannot distinguish startup sensitivity, instrumentation, runtime variation or other differences. An ID difference identifies the earliest observed choice disagreement. There is no historical full logit trace to localize an earlier numerical one. There is also no evidence of instability between two live runs. The second was never started.

[Service and lock return](evidence/return.json) was verified, as were the installation, checkpoint, notices and rasters after execution. Recount with `python3 -I -B docs/research/WP-0100/recount.py`. The transcript is the synthetic portion of the worker stream, without the streamer's final line break. Its SHA-256 matches the native text retained by the live observer.

The [previous reference protocol](../../coordination/WP-0098/plan.md) included a separate stock warm-up. The chair omitted this step from the first design. The smallest useful change is to restore the previous startup sequence and ask if the instrumented serial path recovers the exact reference twice. Preserve this observation either way. Any new release needs its own plan and independent source review.
