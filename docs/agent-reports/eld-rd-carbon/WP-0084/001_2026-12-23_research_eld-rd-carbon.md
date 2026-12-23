# WP-0084 / 001 · Can a helper return the repetition guard sooner?

**Test the forbidden IDs. Expect issuing-thread reuse to win after handoff.** The [retained worker](../../../research/WP-0083/page_worker.py) has a real interval between accepting a generated ID and needing the next ban set. Its duration available to a Python helper is unknown. The [generator](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195) appends an accepted ID at line 1182. Publish only if another choice is due. Consume after that forward and language head, at 1169 before the page guard and greedy choice. Leave logit writes, streaming, page counters, observer and device operations on the issuer. Stop never enters the prefix. Tag each private result with request and generated length, allow one outstanding job, drain and reset even on failure.

### Why this input?

[Block indices](../../../research/WP-0070/bench.py) and [Entmax ranks](../../../../research/astra/sources/hf-dash_attention.py.txt#L764-L778) are predictable. At forwarded position p their lengths are floor(p/32)+1 and its minimum with 16. Over 12 layers, order has 5,328 such range calls but only eight widths for each kind (9 through 16). Inspection has 5,040 calls, eight block widths (26 through 33) and one rank width. Their consumers are score eligibility and threshold arithmetic. These ranges are constructed on device. Reuse keyed by shape, dtype and device on the issuer is the relevant alternative. [Earlier vector reuse](../../../research/WP-0070/findings.md) beat fresh in 7/8 one-layer comparisons and left its interaction with summary reuse open.

Width cannot supply live [candidates](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L339-L359). At inspection positions 897 and 898 width stays 29 while a page marker shifts the allowed image blocks from 0–8 to 8–17. Expert IDs await the gate. The [page guard](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) already scans only the new tail. Streaming depends on mutable tokenizer and output state, with ordered side effects. The ban set has a simple private result and a potentially long repeated scan.

### Exact replay

At choice t after t generated IDs x, including t = 0 and the eventual stop choice, [native](../../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623) scans starts i from max(0,t−W) through t−35 inclusive for window W. Match the 34 IDs starting at i to the current 34-ID suffix. Ban each corresponding x[i+34], then remove whitelist IDs. Before 35 return empty.

Maintain counts of successor IDs by exact 34-ID tuple. From t−1 to t expire start t−W−1 if t>W and add start t−35 if t≥35. Those are the only changed endpoints, proving the invariant from empty for both [windows](../../../../workers/local_ocr/local_ocr/protocol.py#L137-L146). Delete only zero counts. Keep state across pages. A short path can send the first 35 IDs once, then one accepted ID at a time. Charge that seed. Never expose the future replay suffix.

Native visits max(0,min(t,W)−34) starts. I compared the isolated native function writing to a recording sink against independent counts at every prefix.

| IDs / window | Choices | Native visits | Inserts / expiries | Nonempty bans |
| --- | ---: | ---: | ---: | ---: |
| [Order](../../../research/WP-0074/evidence/output-3.json) 222 / 128 | 223 | 13,301 | 188 / 94 | 0 |
| [Inspection](../../../research/WP-0074/evidence/output-5.json) 210 / 1,024 | 211 | 15,576 | 176 / 0 | 0 |
| Constructed 2,100 / 1,024 | 2,101 | 1,555,785 | 2,066 / 1,076 | 59 |

Both archives would admit an always-empty bug. For each k from 8 through 67 concatenate 34 sevens then k. At t=104 the ban is {8,9}. The construction respects every ban, with 1,274 forbidden IDs summed across choices and peak 28. At W=128, 34 sevens, one eight, 59 nines and 35 sevens change {8} at t=128 to {7} at 129. For 129 sevens, expiring one duplicate must leave {7}. The last two fixtures test state transitions even for forced prefixes.

### Timing decision

Time complete CPU sequences with fresh state. Balance native, issuer reuse and identical helper reuse across all six orders. Report paired issuer minus helper elapsed times per input and order. For immediate consumption charge all waits. For a favorable case measure publication plus already-ready collection plus creation, reset and join. Exclude only deliberate waiting. Removing the entire receive call would hide handoff. For example, even zero wait with 40 µs lifecycle and 176 handoffs at 0.85 µs costs 189.6 µs, losing to a hypothetical 180 µs issuer.

A consistent loss even with ready results rejects this handoff here. Require positive net savings surviving order reversal and repeat variation on both archives before pursuing a general helper. A favorable-only win leaves actual slack, interpreter contention and consumer completion unresolved. A stress-only win concerns long output alone. Any mismatched ban, stale result, failure, missing run or leak blocks ranking. No CPU replay proves a faster page.

Keep unvalidated guard changes out of the [scale checkpoint](../../../research/WP-0081/scale-checkpoint.md). Start with equal-size three-page requests at different output densities. Record generated length and window per call. The scan saturates at 990 starts per choice for W=1,024 and resets across requests. A longer prompt alone leaves it unchanged.

### Record

- Research · eld-rd-carbon · 2026-12-23T20:11:15Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0083/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, historical ID. Requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. WP-0083 /001 author, distinct from chair. No self-acceptance.
- jackgumpe/eledgercare · `research/wp-0084-design` · `/dev/shm/eld-wp0084-01a2949b/w084-astra`. Base `9681f92a7e8c1a678cb6103f3e897e0f7ceb80dc`, clean reviewed dispatch `55872ff22adc15d7cc1243c53f86cdb7167482d8` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B -` extracted only lines 608–623 via AST, checked all rows, duplicate expiry, whitelist, reset, image blocks, width and timing arithmetic. Stock evidence `a092333063b0fa17f1c20f5612946ffcdabd52b0`. No measurements, model, device or external work. Chair owns frozen [timing](../../../coordination/WP-0084/plan.md) on CPython 3.12.10.
- Sole [reserved](../../../../INDEX.md#wp-0084--linux-cpu-helper-feasibility) addition `docs/agent-reports/eld-rd-carbon/WP-0084/001_2026-12-23_research_eld-rd-carbon.md`. No staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
