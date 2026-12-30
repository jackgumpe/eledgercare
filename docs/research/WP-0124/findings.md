# What did waiting for the next token buy?

**On four fresh challenge windows, immediate horizontal spacing and a watched retry both recovered all 24 printed order occurrences.** The reference recovered 20. Waiting cost four additional image prompt passes and 788 discarded token forwards on the challenges. It saved no page that immediate selection lost. Both rules also passed two controls. The historical control cost the watch a fifth replay.

The [previous study](../WP-0123/findings.md) used different retry rules on near and far placements. Its older immediate rule never acted on a newline the model selected itself. This [experiment](../../coordination/WP-0124/plan.md) applied one fixed rule per arm throughout. It asked a narrower question. Given the same first opportunity to select another separator, should the decoder see what follows the newline first?

## Where four order credits went

Every window has three synthetic pages. On Maple, the middle page, a repeated passage ends just before the rectangle for order 703. The model preferred one space after the first comma. The existing repetition guard blocked it. On the first near placement the [reference](evidence/output-2.json) generated the start of a box twice.

```text
<BLOCK>text[85,
<BLOCK>text[85, 196, 638, 231]<FORK>Order 703 …
```

The words survived, but the first rectangle never closed. The strict reader rejected the page, including its other order. This also happened on the second near placement. The two failures account for four missing credits. Both new rules returned a single opening and a correctly positioned rectangle. The reader, page guard, repetition guard and model weights were unchanged.

| Challenge set | Orders | Registered pages | Lines | Whole windows | Additional prompts | Discarded token forwards |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · reference | 20/24 | 10/12 | 60/72 | 2/4 | 0 | 0 |
| G · wait for a restart | 24/24 | 12/12 | 72/72 | 4/4 | 4 | 788 |
| I · act immediately | 24/24 | 12/12 | 72/72 | 4/4 | 0 | 0 |

A can restore the original space when the guarded winner cannot start a valid coordinate. It did so on the two far layouts and passed. On both near layouts a newline was legal at that point, so A left it alone. Both new rules gained the same two pages against A and lost none. All four windows count, with each occurrence of the repeated order 701 scored separately.

## The first decision was the same before the edit

[Rule G](../WP-0123/watch.md) lets a first eligible whitespace choice stand. It cancels privately if the next winner is an unforced block restart and a distinct horizontal alternative is certified. It then regenerates through the fork and tries that alternative. [Rule I](immediate.md) checks the same first opportunity and uses the certified alternative immediately. Neither rule specifies the decimal coordinate.

At each eligible prefix, after 196 generated IDs, the first choice was one line feed (ID 201). In G every one of these five choices was followed by the free block marker 128828. The provisional attempt was withheld. Each time the first horizontal alternative was two spaces (ID 262). G and I then produced identical final IDs and text. There was no second alarm, no unavailable alternative and no retained watched newline. On the offset control neither arm became eligible.

| Window | LF rank | Horizontal rank | Next number after spaces | Top error in points | Orders A / G / I out of 6 |
| --- | ---: | ---: | ---: | ---: | --- |
| Near | 1 | 5 | 196 | −2.256 | 4 / 6 / 6 |
| Far | 7 | 106 | 409 | −1.283 | 6 / 6 / 6 |
| Inset near | 1 | 11 | 245 | −2.220 | 4 / 6 / 6 |
| Inset far | 23 | 127 | 474 | −1.643 | 6 / 6 / 6 |
| Offset control | — | — | 408 after one space | −2.508 | 6 / 6 / 6 |
| Historical control | 10 | 37 | 279 | −0.562 | 6 / 6 / 6 |

Ranks start at one after both guards. At rank 106, for example, 103 higher candidates had a nonnumeric first non-whitespace character. The other two were one and two line feeds. On inset far, a lone continuation byte at rank 68 could be excluded under the [earlier byte proof](../WP-0122/byte.md). This observation does not make an arbitrary unknown fragment safe to skip.

For an order printed on a page 1,224 points tall, let $b$ be its first baseline in points and $t$ the model's integer grid top from 0 through 999. The signed error in points is $1224t/999-(b-0.8\times17)$, rounding the projection to three decimals. Near gives $240.144-242.400=-2.256$. Copying that same coordinate to far gives $240.144-502.400=-262.256$ and fails. The [registration rule](../WP-0118/layout.md) also checks every edge, box shape, order and text match. A number that merely fits the grammar earns no credit.

## What the controls establish

The [offset control](layout.md) changes the middle following order's left from 72 to 132 points relative to far. There was no repeated suffix event, no edit and no difference among the three final outputs. On the historical moved input, G matched the previous F, I matched the previous H and A reproduced A, including the full token sequences. All arms passed both control windows, six orders each. The historical comparison adds 197 discarded steps and one extra prompt for G. Across all six requests per rule, G and I each returned 2,268 token IDs. G discarded 985 additional token forwards and five prompts. Neither count measures wall time.

The [direct comparison](../../coordination/WP-0124/claims.txt) matched initial IDs, first-decision records, observed vectors and guard state, then compared each saved I alternative to G's alarm candidate. A [separate calculation](../../coordination/WP-0124/cross.txt) rebuilt the ranks, choices and issued masks for all 40 observed decisions. The [complete grades](../../coordination/WP-0124/results.json) retain the two failures. No output correction was applied. Comparing observed vectors cannot prove equality of all hidden state.

The five fresh windows reuse nine distinct page images. Counts describe these synthetic layouts only. The [constructed checks](check124.py) demonstrate that a line feed followed by a valid coordinate can pass the reader. No live eligible newline continued that way. If one did, replacing it could lose a previously good page. A silent wrong number could also pass a restart alarm undetected. Neither risk was resolved by these successes.

## What could protect a good newline more cheaply?

The missing benefit of waiting triggered the [conditional investigation](../../coordination/WP-0124/alternatives.md). The team used the original evidence and constructed counterexamples. Only A, G and I have native results. The four proposals below have different failure modes.

| Proposal | What changes | What the evidence says |
| --- | --- | --- |
| Preserve a model-selected LF | Keep a native newline even when a horizontal alternative is certified. | Both near failures began that way. With identical deterministic continuation this gives back both page gains. |
| Preserve LF when its logit lead exceeds $\ln(100)$ | Give a large score difference priority over horizontal spacing. | The largest lead, 5.6875 on far, implied about 295 times the token probability at unit temperature. A block restart followed anyway. Its uncompleted path has no full-window grade. |
| Keep the first choice in isolated state | Save the prefix and retain each child's state through the next decision. | Under exact state isolation, G's first alarm at 196 costs 199 calls through the next score in place of 396 with full replay. State isolation, memory cost and speed are unverified. |
| Try horizontal first and fall back on a restart | Use I unless its next token alarms and the original choice would continue without an alarm. | All five horizontal continuations were silent, so this would follow I here. It could miss a later bad coordinate even when the first digit is correct. |

[The policy author](gates.md) found that any decision based solely on the first scores can map two constructed futures to the same action even when the correct actions differ. [The systems author](forks.md) extended the counterexample. On far, both continuations can give the same top 410 but later bottom values 440 or 499. The latter projects to 611.387 points, far below the target of 539.4. Looking at just the next token cannot distinguish those cases. These examples show what the rules cannot guarantee. They do not show how often such cases arise in this model.

### Decision and next observation

Use immediate horizontal selection as the next research comparator alongside A. It kept every observed passing page and avoided every replay. There is no evidence here to justify implementing a cache fork or trusting a large score lead.

The missing observation is a live eligible LF followed by a correct decimal and a registered page. On fresh predeclared inputs retain both complete continuations from matched scores, including the reverse case, every nontrigger and every loss. Require the same strict three-page, six-order scoring. If only LF passes and horizontal immediately restarts, test horizontal-first fallback. If horizontal fails silently and only LF passes, a block-only fallback cannot recover it. If no eligible LF passes, the benefit of preserving one remains open. No further model run or production change is released.
