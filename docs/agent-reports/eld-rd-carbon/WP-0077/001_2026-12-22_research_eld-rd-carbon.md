# WP-0077 / 001 · Can one fewer sort reduce complete request time?

**Test the full weighting call first. Require a repeatable saving in both orders before spending the eight request pairs.** [WP-0076](../../../research/WP-0076/findings.md) found no stable ordering of router stages. Those clocks could not price one operation. I predict a local saving and an unresolved request result. A failed local timing screen falsifies the first prediction. A stable request result in either direction falsifies the second, which remains untested if held.

## Admission before clocks

A uses WP-0071 full refresh and the original [threshold sort](../../../../research/astra/sources/hf-dash_attention.py.txt#L772-L800). B changes only that sort for the [ordered decode caller](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L346-L362). Carry forward [WP-0075 selection, weighting and narrow identity](../../../research/WP-0075/proposal.md#selection-and-weighting) at `0e3d10ca68818f61cb97e3810126e877e57f62e2`. For a finite descending FP32 row $v$ of $M$ top scores with $1\le M\le16$, $z_j=(v_j-\max v)/2$ for rank $j=1,\ldots,M$. A uses $u=\mathrm{sort}_{\downarrow}(z)$ for the prefix statistics. B uses $u=z$. Subtracting one constant and dividing by two preserves order in real arithmetic. Equal prefixes give equal thresholds, support and priors. Keep all $M$ entries through weighting and the first selection's tie order. **Unsorted input breaks the argument.** For $v=(0,6)$, $z=(-3,0)$. The original prefix thresholds are $(-1,-1.5)$ with support one. B would give $(-4,-1.5)$ with support two. Squared positive residuals change from $(0,1)$ to $(0,2.25)$.

Require the [plan's](../../../coordination/WP-0077/plan.md) constructed GPU cases before two excluded A/B diagnostics on the WP-0076 synthetic boundary pages 1–3. Test both signed-zero orders directly, ties across 12 and 16, finite sentinel competition, all-invalid rows, empty-intersection fallback and nonfinite replacement. Verify finite descending rows, shape, dtype, layout and device. Log any zero-sign permutation confined to the second sort's values separately. Require exact input and shifted bytes, threshold, support, priors and downstream bytes. At all $210\times12=2{,}520$ diagnostic visits compare queries, append-only key history, summaries, scores, masks, ordered indices, validity, bias and pre-cast attention. Check switches 71 and 209, eight builds and 202 hits per layer, fresh state and restoration, exact archived IDs, pages, stop and path.

## Two separate timing decisions

Replay the same 2,520 captured rows per arm in token then layer order, one complete weighting call per row. Keep the data resident and match the wrapper, guards, observer and autograd path. Exclude equal warm-up and capture. Drain before starting the monotonic clock and include the final device drain. Check every result against the diagnostic reference outside timing. Only a local pass opens the request phase in the same worker. Time the entire request including setup through cleanup and completion, no inner clocks. Recheck output, path and cache lifetime each time. Stop at first mismatch, missing row, limit or guard failure. Withhold conclusions, keep every attempt and unstarted slot, never retry.

Use **AB, BA, BA, AB** repeated three times locally and twice for requests. For each adjacent pair $i$, save positive integer nanoseconds $A_i,B_i$, saving $d_i=A_i-B_i$ and percent $100d_i/A_i$. Report all values, medians by order and totals. Each two successive pairs form one block $j$ in ABBA or BAAB order. Let $x_j,y_j$ be its AB and BA savings respectively. Define

$$
q_j=(x_j+y_j)/2,\quad r_j=(x_j-y_j)/2,\quad
m=\mathrm{median}(q),\quad V=\mathrm{median}_j|q_j-m|,\quad O=\mathrm{median}_j|r_j|.
$$

Under constant saving $s$ and additive elapsed-time drift $b$ per slot within a block, $x=s-b$, $y=s+b$. Thus $q=s$ and $r=-b$. Report every block. Nonlinear drift, carryover and contention remain possible. The block is the replication unit, never an individual row.

**Require all three conditions separately in each phase.**

1. Strict wins $d_i>0$ in at least 10/12 pairs locally or 7/8 complete-request pairs, with at most one nonwin in either order.
2. Every block saving $q_j>0$.
3. $m>2\max(V,O)$. Use exact midpoint medians without display rounding. This demands that typical variation and typical order sensitivity each stay below half the median saving. The factor two is a conservative design choice. It implies $m-V-O>0$ for those two representative deductions. It gives no confidence bound.

For a slowdown apply the same rule to $-d$ and report it. Otherwise report unresolved. Either outcome locally holds all 16 request slots. Local replay omits overlap with other model work. Only a request pass supports a saving on this one input and setup. Stop there, with no promotion.

**Worked checks in ms.** For $q=(19,20,21,19,20,21)$ and $(x,y)=(q-2,q+2)$ per block, $m=20,V=1,O=2$. All 12 pairs win. Request blocks with $q=(9,10,10,11)$ and the same offsets also pass. A median 10 ms saving against constant 10,000 ms controls is just 0.1%. Conversely, $(1,5)$ in every block wins every pair but fails because $3<2(2)$. Equal numbers of 10 and 30 ms block savings with zero order difference fail at equality.

## Verification and custody

- **Research · eld-rd-carbon · 2026-12-22T15:12:19Z · ready-for-review.** OpenAI native Codex `/root/astra_design`, session `01a29d68-7959-7411-94af-ce2cf24a337a`. Continuing [WP-0076 / 001](../WP-0076/001_2026-12-22_research_eld-rd-carbon.md) author, distinct from chair. [Dispatch](../../../coordination/WP-0076/design-session.json) requested `gpt-6.3-astra` at `max`. Backend and effort unexposed locally. Historical Carbon authorship preserved.
- **Repository** jackgumpe/eledgercare · `research/wp-0077-design` · `/home/eledgercare/dev/eledgercare-worktrees/w077-astra`. Packet base `8f3b28898967a3b78984a75d35055413a27eb634`. Clean inspected dispatch `52bae3ac10b22327f7150f8a8c603eb9adfc5997` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- **Only addition** [INDEX / 001](../../../../INDEX.md#wp-0077--isolating-the-second-entmax-sort-on-linux) · `docs/agent-reports/eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md`. Report only. No separate source, external effects, staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe checks frozen source and protocol before execution, followed by eld-math-reviewer on evidence.
- **Executed** CPython 3.12.3 at dispatch. `python3 -I -B docs/research/WP-0076/check.py` passed. `python3 -I -B docs/research/WP-0076/report.py` reproduced the archived summary from evidence `2d175a2c724aac0ad4ad08383ca0cf1ce798379d`. `python3 -I -B docs/research/WP-0075/check.py` reproduced all six profiles. Standard-library `python3 -I -B -` verified the unsorted example and the seven checks below. No Torch, hardware or model execution.

```python
from fractions import Fraction as F
from statistics import median
def gate(rows):
    n = len(rows)
    assert n in (6, 4)
    q = [F(a+b, 2) for a,b in rows]
    m = median(q)
    v = median(abs(x-m) for x in q)
    o = median(F(abs(a-b), 2) for a,b in rows)
    wins = [sum(x>0 for x in col) for col in zip(*rows)]
    return (min(wins)>=n-1 and sum(wins)>=(10 if n==6 else 7)
            and min(q)>0 and m>2*max(v,o))
assert gate([(x-2,x+2) for x in (19,20,21)*2])
assert gate([(x-2,x+2) for x in (9,10,10,11)])
assert not gate([(1,5)]*6)
assert not gate([(10,10)]*3+[(30,30)]*3)
assert not gate([(10,10)]*3+[(-10,10)])
assert not gate([(10,10)]*4+[(0,10)]*2)
assert not gate([(10,10)]*2+[(0,10),(10,0)])
print("seven timing checks passed")
```
