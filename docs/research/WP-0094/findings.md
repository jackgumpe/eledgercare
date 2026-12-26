# Replaying the main attention projections saved 12.9 ms in isolation

**The graph finished sooner in all eight comparisons.** For the same 2,520 layer inputs, replay saved a median **12.915 ms (10.83%)** through GPU synchronization. The result includes the recurring safety checks, input copy and three output copies. The earlier full OCR experiment remains inconclusive. Keep router replay and the native main projections for now.

[All pairs and individual sweeps](measurements.md) · [Protocol](README.md) · [Reproduce offline](reproduction.md) · [Raw clocks](evidence/sweeps.json) · [Full precision summary](../../coordination/WP-0094/summary.json)

![Host issue, final drain and synchronized completion. All eight paired completion savings exceed the differences between identical repeats.](pairs.svg)

## Why a local gain could be hard to see in complete OCR

The percentages for two different pieces of the model use very different denominators. Each of these observations covers 210 steps through twelve layers on the same synthetic pages 25–27. The experiments ran separately. They are useful comparisons of scale.

| What ran | Median native time | Median paired saving | Median paired reduction |
| --- | ---: | ---: | ---: |
| [Router projections alone](../WP-0089/findings.md#what-changed-on-the-critical-path) | 1,308 ms | 1,180.339 ms | 90.20% |
| Main query, key and value projections alone | 119.477 ms | 12.915 ms | 10.83% |
| [Whole request with router replay already active](../WP-0093/findings.md) | 9,210.757 ms | −0.276 ms | −0.0031%, unresolved |

In the last row the reference uses native main projections. The treatment also replays the main projections, creating and retiring its graphs on that request. The router saved about **91 times** as much time in isolation as the main projections. Its [48-page result](../WP-0092/findings.md) remains a separate 11.01% median reduction on sixteen serial three-page requests and their join.

Suppose for illustration that all 12.915 ms transferred to the earlier 9,210.757 ms request, with every other duration and overlap unchanged. That would reduce latency by **0.140%** with resident graphs. Charging the earlier 7.058 ms median first-use cost leaves 5.857 ms, about **0.064%**. The earlier identical-repeat threshold alone was 111.992 ms, 8.7 times the entire isolated saving. The isolated loop omits the dependent consumers and can queue consecutive projections. A real gain could shrink, grow or reverse in the full model. This scale comparison explains why the earlier test had little sensitivity to an effect of this size. It supplies no new estimate of document latency.

## Did faster submission leave a longer wait for the GPU?

We first collected the inputs and native outputs from one complete OCR request. A then called the three native projections inline. B used a resident graph per layer, including the [same guarded call](../WP-0093/attention.py#L212-L234) as the earlier experiment. [Astra](../../agent-reports/eld-rd-carbon/WP-0094/001_2026-12-26_research_eld-rd-carbon.md) identified a potential bias from charging a helper only to A or omitting a stream check on B. Both paths used the same order, input lookup and output lifetime. The graph set stayed resident for both.

| Stage over 2,520 visits | A median | B median | Paired median saving | Sum of eight savings |
| --- | ---: | ---: | ---: | ---: |
| Issue work from the host | 119.417 ms | 107.112 ms | 12.883 ms | 110.228 ms |
| Wait for final synchronization | 0.064 ms | 0.035 ms | 0.030 ms | 0.234 ms |
| **Through completion** | **119.477 ms** | **107.146 ms** | **12.915 ms** | **110.462 ms** |

The final wait was shorter in every pair. Of the total saving, 99.79% was already visible when submission ended. Host issue includes any waiting inside runtime calls. The evidence cannot split the saving among Python dispatch, the GPU runtime and device execution. The paired median corresponds to **5.125 µs per layer visit** when divided evenly. We timed whole sweeps only. Medians of differences need not equal differences of medians.

Creating all twelve main graphs with warm-ups and first launches took 5.977 ms. Drained disposal took 0.372 ms. The eight native sweeps took 974.255 ms and the corresponding replay sweeps took 863.794 ms. Subtracting both costs once leaves **104.112 ms saved (10.69% of summed native time)**. Even the smallest individual saving of 11.588 ms exceeded the combined 6.349 ms cost. The side stream already existed. Collection, verification and model loading are outside this comparison.

## How much did order and variation matter?

In round one, A took 119.280 ms and B took 106.398 ms. The opposite order in round two gave 119.168 and 106.609 ms respectively. Averaging the two savings gives 12.720 ms. The remaining opposite-order averages were 12.581, 12.269 and 17.661 ms. The middle two average to 12.651 ms, above the 1.290 ms variation hurdle and 1.305 ms repeat floor. The eight A/A control differences split four each way. The largest absolute repeat difference was 1.426 ms. All eight gains survived comparison to the immediately preceding A, totaling 101.254 ms. All scored observations were retained.

The largest saving was 20.748 ms in round seven. Two adjacent native sweeps, 27 and 28, exceeded 128 ms. The next replay, 29, took 114.406 ms. The clocks show variation on both paths. [Opus](../../agent-reports/eld-owner-probe/WP-0094/002_2026-12-26_review_eld-owner-probe.md) flagged periodic device monitoring. The [recorded parts](evidence/observations.json) of two monitoring intervals overlapped native controls 7 and 24. Device queries began before those intervals' first timestamps. These sparse samples cannot rule out other overlap or explain the excursions. The [descriptive reconstruction](reproduction.md#check-the-scale-against-earlier-experiments) leaves the decision unchanged.

## Did replay preserve the results?

Both the [warm-up](evidence/output-0.json) and [collection](evidence/output-1.json) matched their respective stock records byte for byte. The [collection trace](evidence/trace-1.json) matched the earlier twelve per-layer digests including projections, positions and final caches. All 36 projection weights matched the checkpoint.

Before measurement the [three verification sweeps](evidence/parity.json) checked 7,560 returned query, key and value triples against the saved native outputs. They rechecked all 2,520 triples from the first replay after another replay, plus 24 checks of final triples while the next sweep overwrote the graph buffers. All 32,808 checked storages were distinct. The 48 hashes of saved columns matched before and after timing. Each graph ran 2,100 times after its initial setup launch. The scored loop drops outputs on each visit and performs no intermediate byte reads.

Torch reservation went from 7,202 to 7,258 MiB across acquisition and diagnostics. Main graph pools accounted for 24 MiB of the increase. Untagged storage on the original stream accounted for 32 MiB. The allocator snapshots immediately before and after timing had identical cells. Live tracked objects fell from 60 to zero at disposal. Allocated bytes returned to the earlier level while the reservation stayed at 7,258 MiB. No allocation retries occurred. This one lifetime cannot establish long-run behavior.

## Decision and next experiment

[Neon independently accepted the local result](../../agent-reports/eld-math-reviewer/WP-0094/003_2026-12-26_review_eld-math-reviewer.md) at `f8c375ee230e724bd2e75b74263f0aeb6c5d59b4`. The review reconciled all 32 timing triples, both direction tests, the first-use balance and device return. It also identified the 372 ms stretch containing sweeps 27–29 between monitoring samples. Its cause is unknown. The differences between the first two native sweeps after each replay split four each way with a median of −0.266 µs. That provides no consistent sign of carryover, though the design cannot exclude it.

For these inputs, the guards, copies and output publication left a measurable local saving. I agree with Neon that repeating the same whole-request comparison would be a low priority.

**Move to CPU core topology next.** Keep the router graphs resident, the main projections native and scheduling unchanged as the control. The [earlier retrospective CPU comparison](../WP-0088/findings.md#what-happened-when-the-cpu-mask-changed) saw migrations fall from 264 to zero when restricted to CPU 1. Summed run-queue time rose from 33.2 to 218.9 ms over eight calls. That one comparison mixed the effect of limiting placement with the choice of CPU. A stopped migration count alone is a poor success criterion.

For the next design, compare normal scheduling against restricting only the issuing thread during decode. Rotate the single-CPU choice across the [six physical cores](../WP-0088/placement.py), balance siblings and order, and recheck topology first. Observe actual CPU residence, queue delay, migrations and request variation. Keep the primary unit a complete, stock-exact pages 25–27 request, paying for placement and restoration. Test the paired time saved relative to unrestricted scheduling against matched unrestricted repeats. For example, saving 10 ms of issue time while adding 15 ms of non-overlapping queue delay costs 5 ms if other work is unchanged. These counters can overlap in practice, so use the full elapsed clock for the decision. If migration falls while elapsed time or variation worsens, that contradicts the case for pinning as a general remedy. Withhold any policy on incomplete, failed or unresolved evidence. Adaptive scheduling remains behind that comparison.

If revisiting the main projections, first test whether the small saving survives the next dependent work, including views, position handling, rotation and cache publication. A gain lost there would end the case for a longer trial of this boundary.

[Source](README.md) `8b483514cd65ecb64ad2717dfa82596db442ef5d` · [Sole release](../../coordination/WP-0094/release.json) `01b424a184f80585fb7c920941deaaeab318e956` · [26 sealed records](../../coordination/WP-0094/checks.json) `58746cab2447ff0bbb9d692f547e64954b64be88`. The [supervisor](evidence/terminal.json) completed in 45.707 s. [GPU returned](evidence/return.json). No new run, placement policy or production change was released.
