# Does restoring the space recover a whole page?

On the [matched Stock replay](../../research/WP-0114/findings.md), the native repetition guard prevented the preferred space before three vertical coordinates. A score comparison alone cannot show how a changed prefix will propagate. Follow generation to its native stop on exactly those three windows and one unmodified control. The only intervention makes that space eligible at the recorded decision. The scientific endpoint is the complete strict transcription with valid row structure. There is no speed endpoint.

## Frozen comparisons

| Window | Page | Order that repeated | Earlier index | Current index | Excluded ID | Stock ID |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 4 | 306 | 195 | 236 | 11342 (230) | 17508 (271) |
| 23 | 67 | 432 | 405 | 447 | 223 (space) | 14 (comma) |
| 42 | 124 | 553 | 614 | 656 | 223 (space) | 59799 (poly) |
| 62 | 184 | 677 | 822 | 864 | 223 (space) | 59799 (poly) |

Positions count generated IDs from zero within each window, excluding the prompt. Source pages count from one. Each three-page window $w$ starts at page $3w-2$. The comparator is the matched output and scores at `ead211dc7b3258a0062f16b11bcf8a961f3d5374`. Require all four original prefixes, their complete raw 129,280-entry binary32 vectors and the same 827-position input contract. The unchanged window 2 must also match its entire archived output byte for byte. Do not treat other pages of the 192-page register as fresh observations.

## A single exception with a measurable return to the rule

Let $x_{a:b}$ be generated IDs from index $a$ up to but excluding $b$. Let $B_j$ collect all $x_i$ for which
$$
34 \le i<j,\quad i-34\ge\max(0,j-1024),\quad x_{i-34:i}=x_{j-34:j}.
$$
This is the native 35-ID exclusion in the last 1,024 generated IDs. At a step with finite logits $s_j$, let $P_j$ be the page rule, $M_A$ set scores in $A$ to negative infinity and $g$ select the smallest index attaining the maximum. Stock emits $g(P_j(M_{B_j}(s_j)))$. At one pinned history per treated window, replace $B_j$ by $B_j\setminus\{223\}$. Leave $P_j$ unchanged. In all seven inspected decisions there is one page marker so far and the length limit is distant. The page rule therefore masks only EOS 1. See the [operative derivation](../WP-0114/plan.md) for the baseline and first-step margin test.

For every treated case, the matched prefix has exactly one forbidden ID, 223. The archived margins over the best remaining choice were 36.3125, 34.9375 and 24.875 logit units. Identical pre-guard scores and intact page masking therefore predict a space in all three. The original function receives a temporary singleton set exactly once. The wrapper checks the complete prefix and restores the native binding **before** invoking that call. An unconditional cleanup covers failure. No token, coordinate, box or output is supplied. A second monitor checks both guards at each step, including EOS, and records any nonempty exemption. Keep the original witness.

Appending the space extends the 34-ID match by one. Dropping the oldest ID gives another matching length-34 suffix. The earlier continuation now points to $x_{i+1}$, provided the earlier prefix remains in the window, which holds for these short distances. Enumerate matches to check uniqueness. At $j+1$ expect the original ban on 434, 638 or 842 respectively. Save the raw, post-repeat and post-page vectors here as well as at the four original positions. Compare every byte with the specified masks and check the emitted argmax. For example, page 67 reaches position 447 with prefix ending in a comma. The first check predicts space instead of comma. At 448, the earlier row's 434 must again be excluded. Another coordinate might win even without this second exclusion. If 434 would have won, restoration matters locally. Neither case alone guarantees the resulting row or page.

## Decision fixed before inference

Evaluate the same pinned raw slicer, strict reader, reference lines and multiplicities on both arms. Count a rejected page as all 22 order occurrences missing. Require 12 of 12 strict pages with all 46 printed lines per page in order, all 264 occurrences including four intentional repeats, positive in-page boxes with strictly increasing row tops for the single-column fixture, no extras, no lost controls or new repetition symptoms and normal completion. Record overlaps separately. Strict boxes and row order do not certify geometric accuracy. A page with two identical orders at the same top fails even if its text is perfect. Missing records, early failures, changed control, unlinked scores or extra exceptions cannot pass. Preserve partial results. No automatic retry. Only full recovery advances to a comparison of general design proposals. Fitting these positions would not yield a general rule.

## Execution

Run the four slots in order on native Linux after the approved stock warm-up, cutoff and fixture controls, gated by independent source disposition, frozen CPU checks, pinned inputs and sole observed GPU ownership. Keep the [assignment](assignment.md) limits, GPU admission of 10 GiB free, 600 s startup, 420 s warm-up or window, 1,800 s series, 1,900 s watchdog and 2,400 s outer lease. Require exclusive lock, worker retirement, unmodified checkpoint, postflight inputs and free compute on return. Only a private runtime binding changes. No shared model, product, global guard setting or parser changes. Archive outputs and 21 vectors on completion. Timing includes observers and is unsuitable for speed claims.
