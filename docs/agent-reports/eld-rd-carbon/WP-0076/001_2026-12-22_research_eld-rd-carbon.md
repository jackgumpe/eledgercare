# WP-0076 / 001 · Does block selection take longer than full router preparation?

**Compare the two spans in each cached request. Require the smallest lead to exceed both the observed spread in the gaps and their largest change with extra hooks.** In the WP-0074 three-page profiles, including positional setup and rotation cut selection's lead over projection from 66.977 and 71.995 ms to 0.341 and 4.468 ms. The corresponding sample shifts were 57.963 and 83.881 ms. Those shifts include work outside both spans. My prediction is that neither direction clears the new rule. Either passing direction falsifies this prediction.

## Measurement and acceptance

Use the [approved plan](../../../coordination/WP-0076/plan.md) once. Exclude the warm-up and separate stock and WP-0071 full-refresh diagnostics. Require the saved synthetic boundary pages, tokens, masks, ordered routes, validity, biases and pre-cast attention to pass the diagnostic comparisons. Use the same resident worker and full refresh for all 18 timings in blocks $i=1,\ldots,6$ ordered ABC, CBA, BCA, ACB, CAB, BAC. Each setting appears twice per slot and each ordered transition twice within blocks. Time trends and carryover can remain. Keep every attempt. Any failure, missing observation or mismatch in paths, cache lifetime, output bytes, token IDs, termination, clock order or counts withholds the decision. No retries.

For setting $a$ in block $i$, let $e_k$ be the monotonic host timestamp at zero-based choice $k$. Compare integer nanoseconds and report milliseconds per 16-hit sample. Use $T_{ia}=\sum_{k\in I}(e_{k+1}-e_k)$ for all settings, with $I$ equal to 1, 15, 28, 43, 56, 71, 84, 97, 112, 125, 140, 153, 167, 181, 194, 209. This includes both page switches. A has choice clocks alone. Sum each [native](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt) half-open line-event interval over 12 layers per hit, or 192 visits per request.

| Settings | Host span | Entry → exit |
| --- | --- | --- |
| B, C | $P$ complete preparation including autocast entry | 132 → 516 |
| B, C | $S$ selection through attention entry | 521 → 462 |
| C | $Q$ projection and normalization inside $P$ | 367 → 372 |
| C | $W$ complete weighting inside $S$ | 354 → 355 |

Scoring and autocast exit lie outside both outer spans. Require strict chronological nesting between choice clocks in every layer. For B and C arm local events after recording $e_k$ and disarm after recording $e_{k+1}$. Check 16 on/off cycles per monitored code object and 768 or 1,536 accepted region marks respectively. Count dispatches including disabled, rejected and unsampled callbacks, switches per code, setup, cleanup and every restart separately. Require zero unsampled region marks. Keep setup through teardown in whole-request time. Disarming after a closing edge falls outside that sampled interval. Avoid inner synchronization.

## Decision rule and limits

For $a=B,C$ define $g_{ia}=S_{ia}-P_{ia}$. Report all rows, fractions of $T$ and medians. Record the block and settings behind every extreme, including ties. In direction $d=+1$ for selection or $-1$ for preparation define

$$
R_a=\max_i g_{ia}-\min_i g_{ia},\quad
H=\max_i |g_{iC}-g_{iB}|,\quad
E=\max(R_B,R_C,H),\quad
m_d=\min_{1\le i\le6,\,a\in\{B,C\}} d g_{ia}.
$$

Show the lighter B result $\min_i d g_{iB}>R_B$ first. **Rank only if $m_d>E$ across all 12 gaps.** Equality or reversal withholds ranking. This combines Opus's within-setting range and Carbon's paired change from [WP-0075 reviews 005–008](../../../research/WP-0075/findings.md#what-the-team-agreed-on). Show each signed C minus B gap change. It includes between-request variation alongside the extra hooks. If a gap changes by any $u$ with $|u|\le E$, its signed value remains at least $m_d-E>0$ after a pass. This proves robustness to one such perturbation. It supplies no statistical confidence or bound on actual error. A constant +7 ms differential marker bias could turn a true −2 ms gap into +5 ms in every B and C request, passing with $E=0$. A cannot reveal that bias. The result concerns monitored host time alone.

Following Neon's objection, separate the three signed within-block differences B−A, C−A and C−B in $T$ from the gap rule. Report the [original hurdle](../../../research/WP-0075/proposal.md#smallest-comparison-that-would-change-the-decision) $D=\max(H,\max_i(\max_a T_{ia}-\min_a T_{ia}))$ over all three settings and show $m_d>D$ separately. The range equals the largest absolute pair difference. It mixes drift, monitoring and unrelated work. For example, alternate B gaps 5, 6 ms and C gaps 6, 7 ms. Then $m_+=5>E=1$. Totals of (800,801,802) ms in five blocks and (800,801,880) in block six give $D=80$ from C−A in block six. Report the disagreement. Conversely C gaps exactly 5 ms above B fail at equality. Identical B and C series (1,1,1,1,1,4) fail on range alone.

For C report all six $W-Q$ values and the remainder $(S-W)-(P-Q)=g_{iC}-(W-Q)$ using the same request. These nested observations cannot determine removable cost. In line with Fable's objection, neither an inner win nor an outer win is required to recommend a later isolated second-sort comparison. Stop here. An inconclusive result leaves that question open. No device, page savings or other-input inference follows.

## Offline reproduction and handoff

- **Category and author** research · eld-rd-carbon · 2026-12-22T11:01:53Z · ready-for-review. New design contributor. Prior [WP-0075 / 008](../WP-0075/008_2026-12-22_review_eld-rd-carbon.md) remains Gemini Carbon's work. No self-acceptance.
- **Session** OpenAI native Codex agent `/root/astra_design`, thread `01a29d68-7959-7411-94af-ce2cf24a337a`. Chair confirmed dispatch requesting `gpt-6.3-astra` at `max`. Exact backend and effort unexposed locally.
- **Repository** jackgumpe/eledgercare · `research/wp-0076-design` · `/home/eledgercare/dev/eledgercare-worktrees/w076-astra`. Packet base `46afa6fd674fdb9e2beeaca4809e024e2d1ab7e2`. Clean dispatch and inspected revision `c1768405c3802f4af91487f2489f55cc87e43378` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- **Only addition** [INDEX / 001](../../../../INDEX.md#wp-0076--linux-router-timing-with-fewer-callbacks) · `docs/agent-reports/eld-rd-carbon/WP-0076/001_2026-12-22_research_eld-rd-carbon.md`. Report only. No separate source deliverable, external effects, staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next owner eld-owner-probe reviews the frozen protocol and source before any release. eld-math-reviewer reconstructs the evidence afterward.
- **Executed** CPython 3.12.3 standard library at dispatch. `python3 -I -B docs/research/WP-0075/check.py` reproduced all six profiles from WP-0074 evidence `a092333063b0fa17f1c20f5612946ffcdabd52b0`. `python3 -I -B docs/research/WP-0075/trace.py` matched 26,816 historical launches with zero selection or preparation kernels crossing the next count entry. Both exited 0. The heavily traced stock run cannot locate waits here. No Torch, hardware, inference or optimization work.

The following `python3 -I -B -` check passed.

```python
from collections import Counter
orders = "ABC CBA BCA ACB CAB BAC".split()
assert all(Counter(col) == dict(A=2,B=2,C=2) for col in zip(*orders))
assert Counter(o[i:i+2] for o in orders for i in (0,1)) == dict.fromkeys("AB BA AC CA BC CB".split(),2)
def span(x):
    return max(x) - min(x)
def screen(b,c,d=1):
    h = max(abs(x-y) for x,y in zip(b,c,strict=True))
    e = max(span(b),span(c),h)
    m = min(d*x for x in b+c)
    return m,e,m>e
b = [5,6]*3
c = [6,7]*3
assert screen(b,c) == (5,1,True)
assert screen([-x for x in b],[-x for x in c],-1) == (5,1,True)
assert screen(b,[x+5 for x in b]) == (5,5,False)
v = [1]*5+[4]
assert screen(v,v) == (1,3,False)
assert max(map(span,[(800,801,802)]*5+[(800,801,880)])) == 80
print("balanced orders and all gate examples passed")
```
