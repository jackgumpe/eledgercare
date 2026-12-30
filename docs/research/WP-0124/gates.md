# Can the first scores identify a useful newline?

G and I returned identical IDs and text in all six windows. Waiting for the next block cost G five extra prompt passes and 985 discarded token forwards. Can the decoder keep a good line feed (LF) using evidence it already has? Two inexpensive tests fail on different pages. **Keep I as the comparator.** The evidence contains no successful LF at an eligible fork.

## Two decisions without a retry

Use the [paired plan](../../coordination/WP-0124/plan.md) and [one-opportunity invariant](immediate.md). At the first eligible position $j$ (zero-based), let $z$ be the 129,280 raw float32 logits, $f$ the first choice, $n$ the winner after both guards and $b$ the distinct certified horizontal alternative on the same prefix and vector. Eligibility covers an edited whitespace piece or a rank-one native LF displacing a blocked space. Without $b$ keep $f$. Spend the opportunity even then. All later decisions use ordinary first mode.

I issues $b$ immediately. G initially tries $f$ and replays with $b$ only if the next decision is an unforced, unbanned block restart. Another restart restores $f$ on a final replay. Both proposals below follow I except when $f$ is single LF 201 and the stated condition holds. Then they keep $f$.

* **N preserves native LF** if $f=n$. A model preference surviving both guards might deserve more trust than a syntax substitution. This test can skip the horizontal search there.
* **M preserves a large lead** if $\Delta=z_f-z_b>\tau$ in logit units. Use $\tau=\ln(100)$ as an illustrative hundredfold odds ratio. At unit softmax temperature, dividing the two token probabilities cancels the normalizer and gives $\exp(\Delta)$. This says nothing about page correctness. M needs I's search and one subtraction. Ties favor I’s choice.

Both use existing records, so each has zero cancellations and at most one opportunity. Neither restores a banned ID. These are retrospective comparisons. The [check](gates124.py) sweeps every distinct nonnegative threshold outcome on these records. Decisions change only when $\tau$ reaches a recorded gap, including equality. No threshold is calibrated here.

## What is identifiable?

At $j=196$ space 223 was blocked and $b$ was two spaces 262. Ranks below are one-based after masking, descending by logit with lower ID first on ties. “Block” describes the next decision on G's discarded attempt. The marker itself was withheld.

| Window | LF rank | Two-space rank | $\Delta$ | N | M | LF evidence |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Near | 1 | 5 | 2.6875 | LF | Spaces | Block and full A failure on Maple |
| Far | 7 | 106 | 5.6875 | Spaces | LF | Block only |
| Inset near | 1 | 11 | 4.4375 | LF | Spaces | Block and full A failure on Maple |
| Inset far | 23 | 127 | 3.0000 | Spaces | Spaces | Block only |
| Offset control | — | — | — | No fork | No fork | No fork |
| Historical control | 10 | 37 | 2.4375 | Spaces | Spaces | Block only |

For far, $12.1875-6.5=5.6875$ gives about 295 to 1 for LF. Even this largest lead preceded a restart. Raising $\tau$ to 5.6875 makes M agree with I everywhere here. Every lower threshold retains at least this failing LF.

**Observed.** On the four challenges G and I each passed 24/24 order occurrences, 12/12 pages and 4/4 windows with 1,512 returned IDs. A passed 20/24, 10/12 and 2/4, losing both near middle pages. G discarded four prompts and $4(196+1)=788$ forwards. I and A discarded none. All three passed each control separately at 6/6, 3/3 and 1/1. G discarded one prompt and 197 forwards on historical and none on offset. Shared pages limit generalization. These counts do not measure time.

**Conditional on deterministic continuation and unchanged masks.** N takes the observed I path on both far windows and both controls. On both near windows A's only two event records match G's initial LF and restart records exactly. A actually emitted both IDs. There were no later repeat events for A to treat differently. Thus N inherits A's two losses and would score 20/24, 10/12 and 2/4. N would issue horizontal replacements on two challenges and historical. M would issue them on three challenges and historical. Both controls follow I for both proposals.

M loses far's middle page if it emits the recorded next winner. In `<BLOCK>text[85,` followed by LF then `<BLOCK>`, the second marker precludes a decimal in the first header. Appending a suffix cannot repair it. The [reader](../WP-0086/headings.py#L27-L32) requires a matched header for every marker. No complete far LF return exists. Conditional on a normal complete return with the first page preserved, M would have 20 or 22 of 24 orders, 10 or 11 of 12 pages and 3/4 windows. Pine, total length and stop remain unknown. A failed return earns no credit for that window. Never borrow A's far suffix after its different ID 223.

## Counterexample and smallest discriminating test

Fix the entire near decision record. In one constructed continuation LF leads to ID 2722 spelling 196 and spaces lead to block 128828. Swap the two next winners in another. Both follow positions have empty repeat bans and no force. With the same remaining header `, 638, 231]<FORK>`, top 196 projects to $1224(196)/999=240.144$ points, within eight points of the printed 242.4. A restart fails irrevocably. Any deterministic rule observing only the fixed record makes the same choice in both worlds and fails in one. This is a limitation under unrestricted future logits. A fixed checkpoint need not realize both worlds.

A useful next observation would be one fresh, predeclared three-page case with a matched LF fork, a distinct certified alternative and a directly observed valid decimal after LF. Compare both complete paths against I, retaining nontriggers and failures in the denominator of six orders, three registered pages and one normally stopped window. A page passing only after LF would refute universal preservation by I. A matched loss after LF refutes protection by whichever gate kept it. Absence of a good LF leaves its value unresolved.

[Paired records](evidence/) and [grades](../../coordination/WP-0124/results.json) are pinned at `7e93eb7c6e84410457a6d91350b2dcea79089526`. Reproduce with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/gates124.py`. No new inference.
