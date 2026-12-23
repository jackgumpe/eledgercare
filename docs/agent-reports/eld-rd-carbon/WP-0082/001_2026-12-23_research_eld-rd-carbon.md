# WP-0082 / 001 · Does the page-two delay follow the arm or the slot?

**Reverse only the timed order. Keep recurrence descriptive and charge every request in full.** In [WP-0081](../../../research/WP-0081/findings.md) B won seven pairs yet took 329.131 ms longer in total. The largest loss was concentrated in B at slot 12. A at slot 13 also slowed, mostly outside that window. I predict the concentrated event will not recur in B. A qualifying B event in any new pair falsifies that prediction. Its cause would remain open.

## Schedule and primary decision

Carry forward the [WP-0081 comparator, proof references, guards and timing rule](../../../research/WP-0081/README.md) at `532f1618197ce7b67f548ad1755a5527a245ee69`. A uses 64 counts and B the six gate IDs. Retain native packing and prefill, expert order, inverse placement, full refresh and ordered Entmax. Follow the [new plan](../../../coordination/WP-0082/plan.md) including the revised disk reserve. Preserve W,G,H,a,b in slots 0–4. Require identical archived outputs on all 20 inspection calls, both live mask transitions, 2,520 attention visits and 2,310 schedules with 13,860 routed calls per diagnostic arm. Failure, fallback, timeout, missing attempt or guard breach stops without classification. No retries.

Slots 5–20 are **BA, AB, AB, BA twice**. Each timed slot changes arm. Slots 11–14 become B,A,B,A. Compare A12 against B11 and B13 against A14. Slots 12 and 13 are adjacent across pairs. Inspect them together for chronological spillover, never as a new pair. Require release, traces, attempt times and reconstruction to agree. The [inherited validator](../../../research/WP-0077/series.py#L68-L72) rejects this new sequence. Bind the exact new order and test rejection of the old order. Preserve chronological rows and identify AB and BA by label.

Measure from rendering through durable writes and final drain with common choice clocks only. For each pair show A minus B in ns, percent relative to A and the exact additive differences before first choice, through stop and after stop. Report totals and medians. For each block use AB saving $x$, BA saving $y$, $q=(x+y)/2$, $r=(x-y)/2$ and $m=\mathrm{median}(q)$ over four blocks. Require seven or more strict wins, at most one nonwin per order, all $q>0$ and $m>2\max(\mathrm{median}|q-m|,\mathrm{median}|r|)$. Mirror signs for slowdown. Otherwise unresolved. A request pass needs positive median decode block saving for corroboration. No pooling, exclusions or automatic change after a miss.

## Fixed secondary check

For slot $s$ and zero-based choice $j$, let $t_{sj}=e_{s,j+1}-e_{sj}$ from 211 increasing timestamps $e$ including stop. Report elapsed sums and counts strictly over 60 ms for all 210 intervals and each half-open window in all 16 timed slots.

| Window | Indices | Positions | Interpretation |
| --- | --- | --- | --- |
| L | [69,101) | 896–927 | Includes the page change at 898 |
| M | [101,165) | 928–991 | Two full blocks on page two |
| R | [165,197) | 992–1023 | Next page-two block |

Let $L,M,R$ also denote their summed times and $C$ the middle count over 60 ms. For each arm separately let $\Delta$ mean that arm minus its paired counterpart, so positive means slower. Flag a concentrated event only if

$$
\Delta M\ge1\,\mathrm{s},\qquad
\Delta(M-L-R)\ge1\,\mathrm{s},\qquad
\Delta C\ge16.
$$

These are descriptive choices informed by the old data. One second requires a large excess and 16 additional long intervals require breadth across at least one quarter of the middle window. The flanks together match M in count (64) and index sum (8,480), so constant and linear additive trends cancel. A uniform 45 to 65 ms rise throughout gives 1.28 s excess and 64 extra long intervals but zero adjusted excess. One isolated second fails breadth. A true delay extending into both flanks can also miss. Show the raw values regardless.

Against [A11](../../../research/WP-0081/evidence/trace-11.json), [B12](../../../research/WP-0081/evidence/trace-12.json) alone qualified with 1,789,366,138 ns raw, 1,600,865,646 ns adjusted and 30 extra long intervals. [A13](../../../research/WP-0081/evidence/trace-13.json) had 13 long intervals overall and zero in M. In the new run, B-only flags warrant investigating dispatch. A12 instead would favor investigating chronology. Both arms, adjacent broad delays or a shifted concentration motivate checking shared conditions. Report overlapping patterns explicitly. No flag leaves the original episode unexplained. Reversing order cannot reproduce environmental load or identify a causal wait.

## Checks and custody

- Research · eld-rd-carbon · 2026-12-23T14:30:23Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0081/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`. Backend, effort and usage unexposed locally. Prior WP-0081 /001 author, distinct from chair. No self-acceptance.
- jackgumpe/eledgercare · `research/wp-0082-design` · `/dev/shm/eld-wp0082-01a2949b/w082-astra`. Packet base `532f1618197ce7b67f548ad1755a5527a245ee69`, clean inspected dispatch `a94c4adc914d265dc3aab7e9955782eb4be43ab5` per `git status --short --branch` and `git rev-parse HEAD`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0081/check.py` passed and `python3 -I -B docs/research/WP-0081/report.py` matched the archived summary bytewise. `python3 -I -B -` checked all 16 traces at evidence `760141349deb0543f5edf9f5a170736265cf9d88`, both counterexamples, the exact threshold, index sums and the expected old validator rejection. No new timing, device, model or external work.
- Only [reserved](../../../../INDEX.md#wp-0082--linux-reversed-order-dispatch-check) addition `docs/agent-reports/eld-rd-carbon/WP-0082/001_2026-12-23_research_eld-rd-carbon.md`. No staging, commit or push. Publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe checks frozen source and runtime, then eld-math-reviewer reconstructs the evidence.
