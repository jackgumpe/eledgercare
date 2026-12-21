# Native Linux OCR architecture priorities

**What delays the next token?** Keep the resident Linux worker and stock model. Start with one short comparison on the same synthetic page. Use Windows to choose tests and catch regressions.

[Both lists](../../coordination/WP-0068/brief.md) · [Reproduce the findings](../../coordination/WP-0068/checks.md) · [Team records and disposition](../../../INDEX.md#wp-0068--joint-architecture-priorities-for-native-linux)

The [six Linux readings](../../coordination/WP-0067/summary.json) took a median **17.709 s** from input to durable output. Within native generation the median to first selection was **0.141 s**, followed by **17.429 s** after it. That later interval accounts for roughly **98.39%** of combined page time. It includes monitoring, host waits, guards and final decoding. These two clocks cannot tell us how much time we can save.

## Recommended order

Use this order when the evidence leaves a tie. **Move the measured bottleneck first.** Retest after each change.

1. **Locate the wait on stock Linux.** Compare the normal monitored run with a lightly timed replay. Time the existing host token decisions through stop. At a few matched steps, distinguish CPU work, GPU work, waits and observer cost without adding a barrier at each site. If instrumentation masks the result, resolve that first. Return one named delay and one comparison, or stop.
2. **Reuse completed router summaries.** The router uses summaries of earlier token blocks to choose where to attend. Test one layer on the same prefix. Compare a fresh build, reuse of fixed rank and block vectors alone, and a separate trial reusing completed summaries. Refresh at block boundaries. Keep the current query, masks, page eligibility, fallback and selection live. Keep native key storage in all three.
3. **Avoid repeated history copies.** Start with appending one FP32 router key to a private buffer. Keep native padding and expose only the active prefix. Test main key/value preallocation or retained FP32 conversions separately only if those copies cause delay. Charge seeding, reset, memory and any layout changes.
4. **Simplify expert dispatch.** Move this ahead of history if the host count read, sorting or issuing the six selected experts dominates. Preserve native expert calculations and combination order. Reordering work alone had little support in the [Windows trace](../../agent-reports/eld-coordinator/WP-0064/004_2026-12-17_verification_eld-coordinator.md).
5. **Try a CPU helper last.** Require a remaining independent input known early enough to prepare privately. Include contention and handoff. Drop the helper unless it beats reuse on the issuing thread.

## What would count as progress

A rising step time can reflect growing history or drift. A flat trace can hide overlapping work. Neither identifies the cause. Measure when the next operation finishes and when execution next synchronizes. If nothing downstream finishes earlier, park that change.

**First check the mechanism.** Cross [positions 479, 480, 481 and 511](../WP-0065/README.md#what-can-be-reused-exactly). Include markers, no matching image, ties and resets. Stop on differences in relevant live tensors, scores, routes, masks, attention, cache, coordinates, guards or selected token. Inspect near-ties and actual argmax outside timed runs.

**Then check whole pages.** Establish repeatable Linux controls on the dense page and the original [19–21 and 37–39 windows](../../agent-reports/eld-coordinator/WP-0016/004_2026-11-18_verification_eld-coordinator.md). Require natural generation to match on every ID, raw text, guard, stop, parsed output and source link. Retain safety checks and the ordinary observer. Count all pairs including setup, reset and durable publication. Divergence, failure, timeout, abstention or a missing result blocks a win. Require a [positive lower uncertainty bound](../WP-0065/README.md#does-a-helper-advance-the-consumer) on net paired savings. The six-read 3.04% span sets no minimum gain.

**Score truth separately.** Both modified Windows runs match all 363 Linux IDs, raw text and stop. The stock Windows recordings differ by one token. Linux and modified Windows both read the high-pressure seal as `I0-701`, the low-pressure row’s ID. The [printed cell](../../evaluation/WP-0015/dev/dense/truth.json#L207) is `10-7O1`. Exact parity preserves this error.

## Where the lists overlap

| Windows clue | Linux decision |
| --- | --- |
| [Fixed offsets](../WP-0017/engine/switches.py#L411-L412) | Reuse the idea. Offsets within a block differ from block IDs and rank vectors. Update live page and rotary state exactly once. |
| [S2 storage and summaries](../WP-0017/engine/switches.py#L499-L521) | Split index append, summary reuse, main storage and casts. S2 also changed which rows attention reads. Its result cannot isolate storage. |
| [S1b expert batching](../WP-0017/engine/switches.py#L816-L841) | Investigate dispatch separately from changed arithmetic. |
| [Windows helper deadlines](../WP-0065/README.md#does-a-helper-advance-the-consumer) | Remove redundant work first. Available cores alone predict no saving. |

### What stays parked

The [Windows comparisons](../../coordination/WP-0017/a1-initial-findings.md) had **one timing per switch per three-page window**, two windows. Batching experts saved 12.44 seconds across both but changed page 21. Fused projections and gathered attention also broke that ID and each ran slower alone. Removing the attention bundle from the full combination restored page 37 alone. Keep all three arithmetic changes parked until a materially different design addresses those failures. Silent streaming, grouped prefill and eight-token bursts had no isolated saving. Reopen only on a matching Linux delay and a way to preserve stream, guard and stop behavior.

Keep the [fitted checkpoint](../../coordination/WP-0049/disposition.json) and [additional passes](../../reviews/WP-0050/primary-scoring-summary.md) out of the speed queue. The fit scored 8 of 12 assigned fields against stock’s 12 of 12 in that comparison. The later pass study showed no strict same-location recovery. Reopen for a specific reading error with fresh truth and an error budget. A [continuation table](../../coordination/WP-0051/field-audit.md) lost two already-correct raw values downstream. That calls for a separate saved-output extraction check.

## What changed in debate

- [My opening](../../coordination/WP-0068/chair-opening.md) put fixed geometry first. [Fable](../../agent-reports/eld-fixture-fable/WP-0068/001_2026-12-21_research_eld-fixture-fable.md) made it a control by pointing out that summary reuse could subsume padding and validity construction. [Index concatenation](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L516-L521) occurs outside that reduction. Block IDs for masking and ranks for live selection may still be needed. Do not count those savings twice.
- [Opus](../../agent-reports/eld-owner-probe/WP-0068/002_2026-12-21_research_eld-owner-probe.md) elevated full-history casts. The [source](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L475-L481) supports measuring both casts. The proposed head repetition cost drops out with [ten query and ten key/value heads](../../../research/astra/sources/hf-config.json.txt#L85-L88). More bytes do not establish more delay.
- [Neon](../../agent-reports/eld-math-reviewer/WP-0068/003_2026-12-21_research_eld-math-reviewer.md) added an observer comparison and a route to bring expert dispatch forward. Keep safety checks active even when testing observer cost.
- [Carbon](../../agent-reports/eld-rd-carbon/WP-0068/004_2026-12-21_research_eld-rd-carbon.md) argued for storage first and challenged the queue with the old inspection failures. Keep storage separate and promote it on measured copy costs. Grouped expert prefill (S1a) and Triton attention prefill are different operations. Neither justifies starting there on this page.

The smallest next decision is whether a matched Linux trace justifies **one** of these trials. This index sets priorities only. The [existing reasoning](../WP-0065/README.md) and [storage assumptions](../WP-0054/Singleton-speed.typ) remain available for later design review.
