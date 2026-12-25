# WP-0090 / 001 · Does replay pay for first use and still save time late?

[WP-0089](../../../research/WP-0089/findings.md) saved a paired median 1.221 s (11.16%) on 210 steps with resident graphs. Charging the observed 34.209 ms setup and disposal to every replay left 1.187 s. Live acquisition across twelve separate first visits could cost more. **Measure recovery within each dense call and persistence separately.**

## Charge and isolate

Keep [eager E and replay G](../../../coordination/WP-0090/plan.md) identical through native prefill, with summary reuse, ordered Entmax, guards and witness unchanged. Start synchronized before render with no graphs or saved examples. Let tⱼ be choice time in ns, j=0…2878 including stop. Audit the elapsed sum of four contiguous spans.

1. Start through t₀ includes 827-ID prefill and selection of the first generated ID.
2. t₀ to t₁ includes twelve lazy captures from live hidden, cosine and sine tensors. Order producer, side-stream warm-up, capture, launch and consumer explicitly. Count setup launches separately from actual returned graph results.
3. t₁ to stop adds 2,877×12=34,524 publications, giving 34,536 total. Copy every input and clone both outputs each visit.
4. Finish through durable output, final drain, graph disposal and binding restoration. Drain before releasing buffers. Keep all setup and disposal inside elapsed once. Report their nested clocks separately.

Only the excluded short–dense–short diagnostic should retain graphs across calls. Compare published Q and K against fresh eager bytes on all 39,576 live visits, including the first. Retain actual returned tensors through subsequent overwrites and recheck against independent copies. A borrowed output passes immediate comparison then changes. Require fresh histories, counters and summaries each call, exact [stock](../../../research/WP-0086/evidence/output-2.json) and [reset](../../../research/WP-0086/evidence/output-9.json) IDs, stop, source text and parsing. Require clean entry and exit. On binding drift, mismatch, fallback, safety breach or missing slot preserve attempts and withhold qualification.

## Compare like positions

For interval [a,b) use t(b)−t(a). Summary builds occur at j=0 and each positive j with 827+j divisible by 32. Dense traces show 91 builds per layer and page markers 0,959,1919. The first 512 intervals include capture and 17 builds. Compare **[30,542) and [2366,2878)** instead. Their shift is 73×32 and both rebuild at relative offsets 7+32k for k=0…15. Also describe [1054,1566) with the same phase and a full 1,024-token guard window like the final segment. Content, stopping and history still differ.

On eight prior combined eager [WP-0086 traces](../../../coordination/WP-0086/checks.json) in slots 18,34,66,114,146,162,194,242, late minus early ranged from −3.469 to +2.482 ms/step, four each sign. Compare treatment differences within pairs.

## Decision

Use [WP-0089 ordering](../../../research/WP-0089/experiment.py), EG GE GE EG twice with labeled EE repeats. Run EE first in odd rounds starting at one, second in even rounds. For each endpoint use d=E−G in ns, paired percent 100d/E. For four disjoint adjacent blocks of opposite-order differences u,v respectively EG,GE, take q=(u+v)/2 and r=(u−v)/2. Require ≥7 strict wins, ≥3 per order, all q positive and median(q)>2 max(MAD(q),median|r|), using unscaled median absolute deviation. Mirror for slowdown. Veto either directional EE result and require absolute balanced median strictly above the largest adjacent-block mean absolute EE gap. Otherwise unresolved.

Require faster elapsed and decode plus positive summed elapsed savings for recovery. Require early and late passes for persistence. Test erosion separately on paired early d minus late d, applying the same signed screen including matched EE contrasts. Divide by 512 for ns/step. This contrast can be signed or zero, so omit percentage and duration positivity checks on it. An unresolved contrast cannot establish constant saving. If E/G rise from 50/45 to 60/55 ms, percentage falls from 10% to 8.33% with zero erosion. At 60/61 throughout the final window in every pair with zero EE gaps, all four late q equal −512 ms with zero dispersion and order penalty. This passes slowdown and falsifies persistence even if elapsed passes. Inspect eager times following G versus E for carryover. Order balance cannot exclude allocator effects. One loaded process and one dense request support no cold-start or population inference.

## Record

- Research · eld-rd-carbon · 2026-12-25T04:28:55Z · ready-for-review. Continuing [OpenAI native Codex](../../../coordination/WP-0089/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0089 /001 author.
- jackgumpe/eledgercare · `research/wp-0090-design` · `/dev/shm/eld-wp0090-01a2949b/w090-astra`. Base `2a618ad1b844f389e07663230d0dbe1110230a98`, clean dispatch `4282c671d236581dbc8acf25546f65b03d500abb` via `git status --short --branch` and `git rev-parse HEAD HEAD^`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0089/report.py --brief` reproduced 36 valid slots and timings. `python3 -I -B -` checked WP-0086 seals, two outputs, sixteen traces, windows and counts. No model, device or external work.
- Sole [reserved](../../../../INDEX.md#wp-0090--linux-long-decode-and-first-use-router-replay) addition `docs/agent-reports/eld-rd-carbon/WP-0090/001_2026-12-25_research_eld-rd-carbon.md`. Unstaged. No commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe.
