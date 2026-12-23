# Can a CPU helper prepare the next repetition mask sooner?

The decision is whether to add a worker to the native Linux path. Keep [summary reuse](../WP-0074/reuse.py), [ordered Entmax](../WP-0077/isolate.py), native history and native expert dispatch fixed. A helper needs a private input available before its first consumer and enough exposed work to pay for transfer. [Astra's analysis](../../agent-reports/eld-rd-carbon/WP-0084/001_2026-12-23_research_eld-rd-carbon.md) identifies one such input. We compare its exact decisions offline with reuse on the issuing thread. The CPU replay cannot establish how long an actual consumer would wait or whether a page would finish earlier.

## What is known early?

- Block and rank lengths are predictable from position. The [range instructions](../WP-0070/bench.py) and [weighting rank](../../../research/astra/sources/hf-dash_attention.py.txt#L766) create tensors on the current device. A CPU job generating values would introduce transfer or change submission. Reusing device ranges would be a distinct experiment. The page domain changes even at fixed width. Position 898 switches page on the inspection without leaving the 29-block width of position 897.
- Fresh query, key, score, expert identity, attention bias and the next chosen token depend on the active forward. The host cannot predict them from shape. The [page guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) already advances by the new tail. Streaming and output persistence have ordered side effects.
- After [accepting an ID](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195), the next repetition ban depends only on generated IDs, even before the next forward. Its first consumer writes to the next logits before the page guard and greedy choice. Keep those operations, the stop choice and all model calls on the issuer. Only a ban set crosses the return boundary. The final stop is checked but never appended. The comparison uses pre-recorded inputs, revealing only accepted prefixes to the helper.

## Is reuse exact?

Use the [profile](../../../workers/local_ocr/local_ocr/protocol.py) with gram length K = 35, empty whitelist and window W = 128 for one page or 1,024 for multiple pages. At choice t the generated sequence x has t IDs indexed from 0. Slices exclude their upper endpoint. Before t = K the set is empty. The [native scanner](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623) visits each start i from max(0,t−W) through t−K. It bans x[i+K−1] exactly when x[i:i+K−1] equals the current suffix x[t−K+1:t]. There are max(0,min(t,W)−K+1) starts.

Maintain a FIFO of complete grams and a map from each exact K−1 tuple to multiplicities of its successors. At t = K−1, seed the tail alone. From t−1 to t the lower endpoint advances by one only for t>W, expiring start t−W−1. The upper endpoint adds exactly t−K. The [implementation](guard.py) deletes zero counts, appends the newly completed gram using the previous suffix, shifts the suffix by one ID and returns all successors with positive counts for that new suffix. The empty initial counts and these two endpoint changes prove equality by induction, including overlap. Each request owns at most W−K+1 live grams. The page marker is an ordinary ID for this guard.

For K=2, W=3 and four copies of 7, the final two starts both ban 7 even after start 0 expires. Erasing the whole successor on expiry would be wrong. At real K and W=128, 34 sevens, an eight, 59 nines and 35 sevens change the ban from {8} to {7} as t advances from 128 to 129. Both archived streams have only empty decisions. Astra's stress concatenates 34 sevens followed by j once for each j from 8 through 67. The first two completed grams ban {8,9} at t=104. All future chosen IDs respect the bans. This is constructed CPU data, not a generation or OCR length claim.

The one-job mailbox uses a new thread per stream and immutable seeded tail, integer jobs and immutable results. A send sets the outstanding flag. Another send is rejected until receipt clears the event and flag. Only the worker owns the map. Thread join and exclusive mailbox ownership separate requests. These constraints implicitly identify each result without a shared registry. General whitelists, speculative or concurrent requests, reordered replies and GPU masking lie outside this proof.

## How could the helper qualify?

Measure the whole CPU preparation sequence from a fresh seed through cleanup. Skip the known empty decisions through t = 34 in all modes and compare every decision, including those empty positions, against the isolated native function. The native sink records the indices that would be masked. It does no device work. The scan includes creating that sink and the generated list append. Its time is only a reference. The decisive comparison holds the same rolling algorithm fixed.

| Mode | What the issuer does |
| --- | --- |
| S | Scan the current prefix with the unmodified extracted function. |
| I | Update the local rolling index. |
| H | Send an ID to one helper, then immediately receive its result, charging any wait. |
| Q | Send to the same type of helper. Wait for readiness outside the charge, then charge a complete receive with its event check and clear. |

For a stream with N accepted IDs and N+1 decisions, sum monotonic nanoseconds for setup, preparation or send, receive or lookup and reset including join. In every mode two adjacent timed sections per eligible token omit the same between-section clock gap. Q also omits an explicit wait in that gap. Keep excluded intervals and full wall time including loop bookkeeping. This is a favorable observed scenario. Warming the event, interpreter scheduling and missing live decoder contention can bias it in either direction. No guaranteed lower bound. A 40 µs lifecycle and 176 ready handoffs at 0.85 µs already cost 189.6 µs, exceeding a hypothetical 180 µs issuer total even with a fully hidden worker.

Use one excluded order warm-up per mode, then [three blocks](series.py) per stream, rotating the streams between blocks. Within each block use SIQH, IHSQ, HQIS and QSHI. The four-mode design extends Astra's proposed three modes. Each mode occupies every ordinal position once and each ordered adjacency occurs once inside a row across the four rows. One matched unit is an entire stream in one row. For modes X and Y define d = charged X minus charged Y. Favor Y only with at least ten strictly positive differences out of twelve and strictly positive sums in all three four-row blocks. Also test the reversed direction. A 3,1,1,−5 block fails at zero. No population confidence claim.

Require H to beat I on both archives, with the same direction in whole-loop time, before considering any live test. A Q-only win leaves actual available overlap open. Consistent losses for H and Q to I reject this handoff on that stream. Inspect stress separately. Any wrong set, missing measurement, failure or leaked helper withholds a ranking. Never count a replay saving as a model saving. The [post-priority-five checkpoint](../WP-0081/scale-checkpoint.md) keeps all new guard work out of the model.

## Reproduction

See [assignment](../../coordination/WP-0084/assignment.md) and [plan](../../coordination/WP-0084/plan.md). With Linux CPython 3.12, run `python3 -I -B docs/research/WP-0084/check.py` for parity, counterexamples and failure cases. Run `python3 -I -B docs/research/WP-0084/report.py` after publication to verify the raw measurements. The chair records CPU timing via the WP-0066 CPython 3.12.10 interpreter, isolated mode with CUDA hidden. All code uses the standard library.
