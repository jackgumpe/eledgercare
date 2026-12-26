# WP-0094 / 001 · Do the published projections finish sooner?

[WP-0093](../../../research/WP-0093/findings.md) found four wins in eight requests and no resolved direction. **Compare synchronized completion of 2,520 ordered visits.** A faster isolated sweep could expose a gain hidden by request variation. Removing the consumers also permits more queued work, so the isolated result cannot predict request latency.

## Match the inputs and the actual calls

After one stock warm-up instrument one pages 25–27 request on the retained router path. Preserve the [native decode](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L484-L531) except for collection at the three projection calls. For step j=0…209 and layer ℓ=0…11 save one independent device copy each of H and its actual native Q,K,V before views or rotation, at index 12j+ℓ. Feed the originals downstream. Require exact stock, witness, restoration and [slot 35](../../../research/WP-0093/evidence/trace-35.json) diagnostic parity. Those layer digests include coordinates, rotated tensors and final cache. Separately bind ordered H,Q,K,V bytes and layouts before and after local work. Keep tensors private.

One BF16 (1,1,1280) row occupies 2,560 bytes. The 10,080 saved tensors contain 25,804,800 payload bytes. Verify shape, stride, device, distinct storage, all 36 weights and layer identities. Sweep in collection order to preserve the sequence of weight accesses. Use the same gradient, precision and consumer stream settings.

Use one timed loop and identical input lookup, unpacking and output lifetimes. A directly calls the three modules inline. B invokes the [resident project path](../../../research/WP-0093/attention.py#L212-L234), including step and layer arithmetic, order, current stream and counters, then [Graph.run](../../../research/WP-0093/attention.py#L75-L82) with its layout guards, copy, replay and three clones. An extra helper charged only to A or omitted B guard worth 1 µs per visit biases the result by 2.52 ms. Keep independent audit and hashing outside both clocks.

## Prove publication survives reuse

Capture separately for each layer from its first H on the reusable side stream. Drain before handoff and restore the producer stream. Before timing run A, B, B using the actual sweep paths. Compare all returned bytes against collection including sign bits. Retain actual returned triples through later overwrites as in [WP-0089](../../../research/WP-0089/replay.py#L113-L144). Cloning in the verifier could repair a borrowed output.

For example, both sweeps might finish on input 5. A borrowed last key can read 5 at both checks while briefly changing to 3 at the next sweep's start. Require disjoint storage from graph outputs and recheck prior publications after a different result before cycling back. Verify changing inputs and outputs at every layer.

Opus should reject stale replay, swapped rows, missing guards and invented visit totals. Reconstruct per-layer Graph.calls increments of 210 for each B and zero for A, hence 2,100 per layer including verification and excluding constructor launches. Clear verification references before timing. In scored sweeps release each triple after unpacking in both arms, including the last. Drain before releasing graphs and saved tensors. Check weak references including final loop locals, peak reservation, retries and device return.

## Timing and falsifier

Use [WP-0093 order and rule](../../../research/WP-0093/README.md#what-would-constitute-an-incremental-saving) at `401e2f167aee9ecf529f8e5fbb4a9d5674220e93` for 32 sweeps. Label each AA pair by its matching treatment order.

```text
AB AA | BA AA | BA AA | AA AB | AA AB | AA BA | AA BA | AB AA
```

Drain, start, issue every visit without per-visit barriers, stamp host completion, drain and stop. For each clock use d=A−B in ns and paired 100d/A. For adjacent opposite-order pairs let q and r be the mean and half-difference of savings. Require ≥7 wins, ≥3 per order, every q positive and median(q) strictly above twice unscaled MAD(q), twice median |r| and the largest two-pair mean absolute AA gap. Veto directional AA controls. Mirror for slowdown, otherwise unresolved. Check total and preceding-A savings. Withhold on missing or failed evidence.

[WP-0089](../../../research/WP-0089/evidence/local.json) median router drain rose from 0.058 to 8.577 ms. If A issues in 100 ms then drains in 1 and B issues in 94 then drains in 8, B saves 6 ms issuing but loses 1 ms overall. Only completion decides. Report measured main acquisition including warm-ups and first launch plus retirement C separately. Eight observed sweeps recover C only if Σd>C. This excludes research collection. Leave main projections eager absent independent request evidence.

## Record

- Research · eld-rd-carbon · 2026-12-26T08:15:05Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0093/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Actual backend, effort and usage unexposed locally. Prior WP-0093 /001 author.
- jackgumpe/eledgercare · `research/wp-0094-design` · `/dev/shm/eld-wp0094-01a2949b/w094-astra`. Base `35ae2b0f09961778fd892df1968a32a9ac7b8deb`, clean dispatch `5eecf84119f0e588b0ae491afc2f4ecc3469fcd7` via `git status --short --branch` and `git rev-parse HEAD HEAD^`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0093/report.py --brief` and corresponding WP-0089 command reproduced 38 and 36 valid slots. `python3 -I -B -` verified 506 seals, schedule, digests and arithmetic. No device, model or external work.
- Only [reserved](../../../../INDEX.md#wp-0094--linux-isolated-attention-projections) addition `docs/agent-reports/eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md`. Unstaged. No commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
