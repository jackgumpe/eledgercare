# Where does the cost of keeping history appear?

Does one of the three history operations consistently take enough observed time to justify changing it? [WP-0082](../WP-0082/findings.md) left the native expert count path in place. The [team calculation](../../agent-reports/eld-rd-carbon/WP-0083/001_2026-12-23_research_eld-rd-carbon.md) predicts substantially more written bytes for attention conversions than for extending the router keys. Work volume alone cannot rank time. We measure the unchanged operations on Linux, on top of [full refresh and reuse](../WP-0074/reuse.py) and [ordered Entmax](../WP-0077/isolate.py). No treatment arm or extrapolation to longer documents.

## Work per generated ID

For one batch and 12 layers let P count prompt IDs, N count generated IDs before stop and j run from 0 through N−1. The choice at j precedes forwarding position p = P+j. That step produces the next choice, including the final stop. Prefill supplies the initial history and is outside these sums.

[Decode](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L475-L530) extends main key and value via DynamicCache and router key via concatenation. For each tensor X, the current result is the ordered stack of the p prior rows X and new row x. In both main tensors each row contains 10 heads × 128 BF16 values, while each router row contains 128 FP32 values. Attention converts both complete main results to FP32. The three operations therefore write respectively 5,120, 512 and 10,240 bytes per output row per layer. Corresponding reads are 5,120, 512 and 5,120. Exclude other allocations, such as padding for score refresh, and all other kernels. These are logical tensor volumes, independent of cache hits or DRAM transaction sizes.

Summing p gives T = NP + N(N−1)/2 old rows per layer because the first and last offsets sum to N−1 and so do all symmetric pairs. For each byte rate r the old contribution is 12rT and the new contribution is 12rN. At p = 1,024, output is 12 × 1,025 × 15,872 = 195,225,600 bytes. At N = 1 seeding a private buffer with P prompt rows would consume the entire apparent saving on the first append. A noncontiguous view could also move a cost to a consumer.

[Layout](history.py) holds old storage live while checking actual pointer separation, shapes, types, devices, contiguous zero-offset outputs, old and new bytes and both reconstructed casts on every layer visit in two excluded requests. Record seed strides and offsets. This relies on the pinned DynamicCache update and concatenation leaving their operands intact. No pointer comparison across freed storage. These value checks synchronize and have no role in timing. Keep the stock bytes, guard checks, refresh positions, native prefill and cleanup requirements on every slot.

## What can distinguish the three operations?

The [schedule](series.py) uses the order (P = 279, N = 222) and the inspection (P = 827, N = 210). Each eight-step window from c−3 through c+4 contains 8c+4 old rows per layer, one refresh at the center c and seven hits. Across three windows per request that gives 9,228 and 22,284 old rows respectively. Neither page transition is sampled. Every transition remains in the full output comparison. The two documents also differ in content, widths and masks.

In four adjacent pairs per document, two in each order, L records choice clocks and H also records line clocks in the same worker. The monotonic interval for each window starts at the choice preceding its first forward and ends at the choice after its last forward. No new synchronization within it. Distinct host spans use the following first executed line and exclusive end.

| Region | Boundaries | Contents |
| --- | --- | --- |
| main | 509 to first 510 | Both main cache updates including Python bookkeeping |
| index | 516 to 517 | Router concatenation |
| scores | 520 to 521 | Summary lookup or refresh and scoring |
| selection | 521 to attention 462 | Candidate construction, selection and function entry |
| mask | 462 to 475 | Attention setup and mask |
| casts | 475 to 477 | Both main FP32 conversions |
| math | 477 to decode 530 | Head check, query conversion, attention arithmetic and return |
| count | expert 790 to 792 | Host count read, including any wait |

Uncovered intervals remain in the denominator. The sums for a particular center have four windows of eight steps each. For operation X and pair i use Hᵢ(X), the sum over all 96 visits, and dᵢ, the signed difference in eight-step elapsed time H minus L. A candidate X leads only if its smallest gap over either of the other two operations in all four H readings strictly exceeds max |dᵢ|. A consistent priority requires the same winner at all six centers. A 5 ms minimum gap clears 4 ms of variation. An equal gap fails. For growth within a case use the last minus first Hᵢ(X) and compare with the maximum absolute last minus first dᵢ. Report the middle and separate the single refresh from the seven hits. A failed screen withholds that inference. This descriptive rule cannot isolate hook costs, prevent cancellation or prove a performance change. Full request clocks include rendering, inference, output recording and final synchronization. Exclude warm-up, layout and trace controls from the eight matched pairs.

## Is previously launched work still running at the read?

Compare the final inspection window in slot 19 (H) with ordinary H, then slot 20 (T) with 19. T adds the pinned [activity reader](../WP-0069/activity.cpp) with two flanking steps on each side. Use the same monotonic clock and only [1021,1029). For each kernel require a unique successful runtime launch on the worker thread with the same correlation ID. Assign by launch start. Require two main, one router and two cast kernels per layer visit and one nested 512-byte device-to-host copy per count span. Sum durations separately from the union of device intervals.

For kernel interval [a,b), its enclosing host exit h and the next count span [u,v), b > h implies a late finish and b > u means unfinished at entry. Layer zero shares layer one's next read. Intersect via [max(a,u), min(b,v)) when nonempty, and merge overlapping intersections before measuring duration. A late finish with b ≤ u cannot still be running at that read. A positive intersection does not identify the cause of the wait. Earlier serialization and observer effects remain possible. One trace cannot break a host tie.

Stop on any missing slot, parity, ownership or safety failure and retain all attempts. Withhold affected claims on a failed replay. Only a robust priority would support a separate isolation experiment with exact checks and complete consumer and request clocks. Otherwise resolve observer sensitivity first.

## Reproduction

Run `python3 -I -B docs/research/WP-0083/check.py` on Linux CPython 3.12 for synthetic anchor, threshold, failure and archived join checks. The chair also exercises the installed cache with CUDA hidden and `--torch-cpu`. After publication run `python3 -I -B docs/research/WP-0083/report.py` to check the evidence and reconstruct [the measurements](measure.py). [Assignment](../../coordination/WP-0083/assignment.md) and [limits](../../coordination/WP-0083/plan.md) govern any live work.
