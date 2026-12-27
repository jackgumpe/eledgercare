# Can a sequential decoder use two processors at once?

Yes. In the [native loop](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195), once a prefix is committed, its forbidden continuations and the device scores can be computed independently. The issuer must apply the mask, then the stateful page guard, then greedy choice before accepting another ID. Send the empty prefix at reset and each subsequent ID only if another decision is due. Check request and offset before use. Never append EOS. Drain at stop, cap or cancellation. The issuer alone touches scores and cache.

This schedules existing CPU work. To claim GPU work moved to the CPU, identify the displaced device operation and compare identical results including both transfers. To claim simultaneous useful computation, show actual worker execution intersecting useful kernels on a common clock. A running subprocess or outstanding GPU call alone proves neither overlap nor a saving.

## What the trace supports

I joined [WP-0088](../WP-0088/evidence/trace-79.json) activity rows to runtime calls by correlation ID between choices 194 and 202. On one stream, 24,548 kernels give 3,068.5 per step. Only 298 of 24,547 subsequent kernel calls entered before the previous kernel ended. Across adjacent device operations including copies, summing positive differences between next API entry and previous device end gives 326.173 of 553.591 ms (58.9%). Recorded device work took 46.118 ms.

This retrospective observation motivates reducing submission costs. It cannot price idle capacity. The adjacent unrecorded interval took 369.555 ms, a 49.8% recording-associated increase. The [original upload assumption failed](../WP-0088/findings.md), and later router replay changed submission. Keep summary reuse, ordered Entmax, unrestricted placement, [router input copies, replay and output clones](../WP-0091/replay.py#L38-L44), and eager main projections. [Main replay](../WP-0094/findings.md) saved 12.915 ms in isolation but [won only four of eight requests](../WP-0093/findings.md).

Capture can reduce host calls while replaying many kernels per decision. Hold scheduling and batch size fixed when comparing capture, charging creation, copies, fallback, retirement and peak memory. [WP-0092](../WP-0092/findings.md) saved 11.01% across sixteen serialized windows. For batching, compare the same ready requests and resources against serialized replay, including padding, independent caches, uneven stops, total pages/s and individual completion latencies from arrival. Neither intervention verifies extra positions within one sequence. Speculation might. Count all proposals, abstentions, verification, rejected work, cache repair and fallback through exact terminal output against optimized serial greedy decoding.

## Is the helper worth its price?

[WP-0096](../WP-0096/history.py) changes the scan and maintains a copied tail. A comparison against native alone conflates algorithm and scheduling. Compare three placements of identical History.accept logic with identical issuer writes.

- I computes inline at the native guard.
- C sends to a persistent helper there, after issuing scores, without artificial synchronization.
- H sends to the same helper as soon as the prefix is known and collects at the guard.

In elapsed milliseconds on matched inputs, I−H = (C−H)−(C−I). Earlier release must repay the late helper premium. Compute this identity before aggregation. Also compare native and the [local rolling index](../WP-0086/findings.md), which took 3.78 ms against 935.40 ms of dense CPU scan in replay. A helper beating only the original scan is weak evidence.

For a simple dependency model let i be time through score submission, g remaining device time and h inline scan time, all in ms from the same step or as durations. Both scores and host answer must be ready. Inline readiness is i + max(g,h). With helper-adjusted issue and tail Iₕ and Gₕ, reply available at r from step start and collection cost j, readiness is max(Iₕ + Gₕ, max(Iₕ,r) + j). For i=4, g=Gₕ=0.30, h=0.15, Iₕ=4.025, r=1, j=0.01, early completion still loses 0.025 ms (4.325 versus 4.300). The inline scan already fit under the tail. Subsequent queueing can change the final result.

## Smallest live decision

First require exact masks, scores after writes, choices, stops, resets and joined pages. All 6,121 saved masks were empty. Include the 2,879 positive constructed decisions, expiration, duplicate contexts, page-guard collisions and stale replies. Reject mismatches, timeouts or missing decisions. Keep reference computation outside measured runs.

Start with dense w02 (2,879 decisions including stop, 2,326,005 candidate starts). Pair H against I and C separately, with identical repeats, eight pairs per contrast in AB BA BA AB order twice. Hold CPU entitlement, graph lifetime and clocks fixed. Charge startup through shutdown, reset, communication, validation, synchronization and output assembly per declared lifecycle. Use untraced loaded-request wall time. Report paired differences, both order medians, CPU time and memory. Require at least seven wins, both order medians positive and median saving above the median absolute identical-repeat difference for each contrast. Otherwise stop the speed claim. If passed, require the same against native and rolling, then challenge on short w09 (211 decisions, 15,576 starts) before claiming generality. Keep inconclusive results local. Diagnose overlap separately with matched observers.
