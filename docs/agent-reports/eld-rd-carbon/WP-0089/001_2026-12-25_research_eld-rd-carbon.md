# WP-0089 / 001 · Does replay advance a dependent result?

**Require gains through both published projections and key append before testing complete requests.** The [previous 24,548 launches](../../../research/WP-0088/findings.md) span eight instrumented steps. They establish neither how many belong to this function nor the ordinary saving. The [append](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L515-L520) consumes K. Q first enters scoring later. With [summary reuse](../../../research/WP-0070/bench.py#L59-L71), only eight steps per layer rebuild from the key history.

## Exactness before timing

After one warm-up collect one eager w09 request. Preserve independent GPU copies of hidden states, indexer cosine and sine, native Q and new K, and the twelve 827-row prefill key seeds. Use 12 separate captures of [native QK](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L365-L377) with fixed layer weights and autocast disabled. Substitute only in the private decode globals. Keep prefill native. Order capture, copies and reads explicitly across streams. Retain buffers and weights through final drain.

Replay all 210 steps in order, layers 0–11 each step, copying every dynamic input and publishing independent outputs. Verify input bytes, shapes, dtype, device, strides and exact output bytes against collection and fresh eager execution. Test two different inputs on the same layer. A borrowed graph output can match immediately and silently change on the next replay. Verify the first published bytes again after the second.

For each append sequence start with fresh seeds and chain actual outputs. At step j the old length is 827+j. Equal seeds and byte-identical new keys imply equal histories by concatenation. Check actual appended bytes outside timing. Cumulative FP32 writes are 12×128×4×Σ(828+j) = 1,203,148,800 bytes for j=0…209. Avoid retaining every growing prefix.

## Timing and recovery

One observation spans all 2,520 visits, draining before start and through final completion. Include input copies, replay, publication and identical output lifetimes. No per-visit barriers. Drop collection tensors before timed requests and track peak reserved memory through capture and disposal. In eight rounds pair eager A and replay B in AB BA BA AB order twice. Alternate which endpoint runs first each round. Measure QK and QK plus append independently. A 20 ms projection saving followed by 25 ms extra downstream time loses 5 ms and stops progression.

Use the [balanced rule](../../../research/WP-0087/README.md#can-a-difference-survive-the-controls) for each endpoint. With d=A−B in ns, opposite-order block means q and half-differences r, require ≥7 wins, ≥3 per order, all q positive and median(q)>2 max(MAD(q),median|r|). Mirror for slowdown, otherwise unresolved.

Only after both passes, use one untimed full diagnostic per arm. Compare real inputs, Q, K, histories, scores, masks, ordered selections, bias, validity and attention bytes, including markers 0,70,141. Then pair eight eager repeats and eight eager/replay comparisons, alternating pair position as above. Total model calls = 2+2+32 = 36. Require clean bindings, resets, full witness and exact stock through natural stop throughout. Any unsupported capture, fallback, mismatch, missing attempt or safety failure stops qualification.

Apply the same rule separately to synchronized durable requests and first-choice-to-stop time. Require both for a decode-driven speed claim. Veto a directional eager placebo and require each balanced median above its largest two-round mean absolute repeat gap. Charge all recurring costs. Report incremental one-time preparation, warm-up, capture and disposal C separately from research diagnostics. Include any collection indispensable to deployment in C. Require Σd−C>0 using full request differences for observed eight-request recovery. If C=600 ms and each request saves 80 ms, seven lose 40 ms and eight save 40 ms. No recovery claim at other lengths.

## Record

- Research · eld-rd-carbon · 2026-12-25T03:23:12Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0088/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0088 /001 author.
- jackgumpe/eledgercare · `research/wp-0089-design` · `/dev/shm/eld-wp0089-01a2949b/w089-astra`. Base `56097eb2442dcec4d2858a9e3930498704737c8f`, clean inspected dispatch `d5a6d9012b4a407676cb2170d4dbbc8042ce5773` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` verified all 79 prior combined traces and outputs against seals at `b12d1fac29095bafff46ccd4a1b776743b4c50aa`, refreshes, bytes, orders and recovery. No device, model or external work.
- Only [reserved](../../../../INDEX.md#wp-0089--linux-cuda-graph-replay-for-router-projections) addition `docs/agent-reports/eld-rd-carbon/WP-0089/001_2026-12-25_research_eld-rd-carbon.md`. Unstaged, no commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
