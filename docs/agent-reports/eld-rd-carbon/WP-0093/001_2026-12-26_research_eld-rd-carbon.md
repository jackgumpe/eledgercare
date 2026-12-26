# WP-0093 / 001 · Can three more projections repay capture on 210 steps?

**Test incremental first use against resident router replay.** [WP-0092](../../../research/WP-0092/measurements.md) measured a median 8.797 s with router replay on pages 25–27. Its router graph included normalization, rotation and other operations. The new graph replaces just three module calls. Their submission cost relative to publication is unknown.

## Preserve the state transition

Leave A's [native decode](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L484-L531) intact. In B replace only the calls at lines 496–498 in a private decode function. Compare parsed source trees around that substitution, register the actual function code with the [witness](../../../research/WP-0067/paired_observer.py#L84-L156) and restore on every exit. Keep prefill and module bindings unchanged. A should pay no extra projection wrapper cost.

At layer ℓ, copy live BF16 H of shape (1,1,1280) into fixed storage, replay the same q_proj, k_proj and v_proj modules, and clone each result before overwrite. Verify layer, weight identity, layout, precision and stream dependencies through final drain. Equal inputs and deterministic unchanged kernels imply equal projected bytes. Check this assumption live. Four copies of 1,280 two-byte elements over 210×12 visits move 25,804,800 logical payload bytes per B, excluding reads of weights.

Keep views into ten heads of width 128, position advancement, rotation, both caches and all downstream work outside. At step j=0…209 require global position 827+j, exactly one main cache update per layer and main K, V and router history lengths 828+j. Equal prefill seeds plus equal rotated K and unrotated V appended once preserve identical prefixes by induction. Verify appended rows and final cache digests against A.

Independently check [page state](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L1451-L1489) before [rotary folding](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L2043-L2055). The [prompt](../../../research/WP-0092/evidence/output-9.json) contributes one prefix ID and three marker-plus-273-image runs through the last image. Therefore [prefill counts](../../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L2545-L2568) are [1,274,274,274]. Four instruction IDs leave (token,page)=(4,0). Markers at 0,70,141 increment page and reset token to 274. Otherwise increment token. Step 209 ends at (342,3). Page 3 mislabeled 1 can still produce identical rotation because both equal 1 modulo 2. Absolute positions and cache lengths miss that defect. Require 210 transitions per layer plus one prefill coordinate return.

## Smallest comparison

Use 36 [planned slots](../../../coordination/WP-0093/plan.md) starting with one stock warm-up, one excluded A diagnostic acquiring router graphs, then two excluded B diagnostics sharing one new main set. Compare every projected triple against eager recomputation without rerunning stateful decode. Recheck 5,028 of 5,040 published triples after the following overwrite including the request boundary. Require fresh histories, exact stock IDs, natural stop, text, parser and witness on every test call. Dispose main graphs and hold the router set through all 32 timed calls.

```text
AB AA | BA AA | BA AA | AA AB | AA AB | AA BA | AA BA | AB AA
```

Label AA by treatment order. Every B has a preceding A and two following A calls. Compare preceding-only savings and first versus second following A for carryover. Charge each B fresh capture, copies, publication and disposal once. Keep diagnostic tensor reads outside both clocks. Match monitoring in both arms. Record acquisition and disposal as nested times. Exclude setup launches from published visit counts.

For synchronized render through durable output and first-choice through stop separately, calculate d=A−B in ns and 100d/A. For disjoint adjacent opposite-order savings u,v let q=(u+v)/2 and r=(u−v)/2. Require ≥7 wins, ≥3 per order, all q positive and median(q)>2 max(MAD(q),median|r|) using unscaled MAD. Mirror for slowdown. Veto either directional AA result and require absolute balanced median above the largest two-pair mean absolute AA gap. Otherwise unresolved. Require both faster and positive total elapsed savings.

[WP-0091](../../../research/WP-0091/measurements.md) resident-router slots 96–111 and 112–127 yield illustrative elapsed repeat floors of 72.641 and 35.012 ms by adjacent pairing. WP-0092 router setup plus disposal had median 29.218 ms. Assuming 30 ms for main graphs, 40 µs net saved per visit gives 2,520×40 µs−30 ms=70.8 ms. This misses the larger floor. Actual controls and costs decide.

On one side stream, if each new main set also adds 24 MiB, expect 58+9×24=274 MiB cumulative reservation. Check synchronized current bytes by pool separately from peaks, including unchanged reservations across retained calls after acquisition, timed A and gaps. Check allocation retries and distinguish idle reservations from live bytes. Track 72 router and 60 main objects (twelve graphs, twelve buffers, 36 outputs for main) independently to zero after respective disposal. Withhold on reuse growth, missing attempts, stock or state mismatch, fallback, guard or return failure.

## Record

- Research · eld-rd-carbon · 2026-12-26T06:28:44Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0092/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Actual backend, effort and usage unexposed locally. Prior WP-0092 /001 author.
- jackgumpe/eledgercare · `research/wp-0093-design` · `/dev/shm/eld-wp0093-01a2949b/w093-astra`. Base `7bc69210b18d3ae37ef0f3d1391c6787e52b88fb`, clean dispatch `3cc49ec1a73732ace543ce769df4315933f74a9c` via `git status --short --branch` and `git rev-parse HEAD HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` verified 988 WP-0091 and 3,893 WP-0092 seals, parsed native source and checked coordinates, timing, schedule and counts. No device, model or external work.
- Only [reserved](../../../../INDEX.md#wp-0093--linux-main-attention-projection-replay) addition `docs/agent-reports/eld-rd-carbon/WP-0093/001_2026-12-26_research_eld-rd-carbon.md`. Unstaged. No commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
