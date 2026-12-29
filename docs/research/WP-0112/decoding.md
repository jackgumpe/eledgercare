# When should a guess displace a real OCR row?

**Give the second row to another three-page window by default.** I would let a speculative row compete for that place when one window appears much longer. Even a perfect guess can delay the document. The question is which serial work that guess actually replaces.

[Eleven](../WP-0111/findings.md) took 231.715 seconds on average across two loaded passes of 48 synthetic pages. One window supplied 2,878 of 6,105 post-prefill decisions, including stop in place of the first emitted ID. Eleven qualified two-row expert replay but generated one row at a time. In [WP-0103](../WP-0103/findings.md) a predictor with position reuse hit 981 of 1,326 dense guesses. It still lost to serial in all four dense and four short comparisons, with short unresolved under the variation rule. Its two rows ran separately on an earlier engine. Neither those costs nor a single-layer saving prices a new pair.

## A real second row

Keep serial Eleven as reference. The familiar rival takes adjacent independent windows, prefills each natively, then advances both until one stops. Keep positions, attention, caches, guards and decisions separate. At each routed layer offer the two ready normalized rows to one existing width-two expert replay. Restore each result to its own stream before continuing. Finish the survivor with singleton calls. Buffer publication in document order. Require independent callbacks with no feedback across windows. Otherwise stay serial.

## Spend the second row where it can shorten the tail

My hybrid occasionally lets a long window take both rows, even while its neighbor is active. Repeated line items may be predictable early and the closing totals unpredictable. Waiting for the neighbor to finish can miss that opportunity.

A concrete causal trial rule watches committed page markers. When one window has crossed two page boundaries and the other none, give the latter up to two attempts before resuming ordinary pairing. At each attempt take the longest matching suffix of two through eight IDs in its last 1,024 committed IDs. Require a known follower and unanimous next ID among matches of that length. Abstain on ambiguity, insufficient budget or missing history. End the burst on abstention, miss, page change or stop. Never consult actual remaining lengths. This marker rule can be fooled by a dense final page.

For a burst, the first input is the last committed token and the second the guessed follower. Stage both privately with causal attention, including the first cache update before the second read. Feed each layer's expert pair together. Compare the first guarded choice with the guess. On rejection keep only the first transition, emit its correction or stop, discard tentative cache, page, guard and callback changes and resume from the corrected prefix. On agreement apply the second guarded decision in sequence, including possible stop. Never publish past a limit. By induction each retained transition sees the serial prefix if all visited row outputs and state updates reproduce singleton bytes and discarded effects are isolated. Cross-window pairing has the same obligation with two independent prefixes. Qualification of earlier expert rows alone cannot establish either premise. Directly copying a predicted line without verification would require a new quality evaluation.

## A price for displacing work

For a fixed pair let $A,B$ count serial decisions. Dedicate $m$ whole rounds to guesses in A. With $h$ hits and $x=m-h$ misses, A has $a=A-m-h$ ordinary steps left. Pair whenever both windows are ready outside those rounds. Exactly $\min(a,B)$ real pairs occur because each consumes one ordinary step from each window until one runs out. The remaining $|a-B|$ steps are singletons. Count every attempt even when its first row stops.

Let $s,p,v$ be hypothetical milliseconds per singleton, real pair and attempted pair, with extra recovery $r$ per miss. Charge incremental overhead $L$ including scheduling and fallback. With otherwise common costs, the hybrid takes

$$
T=mv+xr+p\min(a,B)+s|a-B|+L.
$$

Subtracting from real pairing alone gives

$$
T_0-T=(m+h)s-mv-xr-L-(2s-p)[\min(A,B)-\min(a,B)].
$$

The bracket counts destroyed real pairs. For $A\ge B$ it equals $\max(0,m+h-(A-B))$. If $p\ge2s$, real pairing itself offers no saving under these assumptions. With unit round costs and no overhead, two perfect attempts cut eight rounds to six for lengths 8 and 3. The same attempts turn five rounds into seven for lengths 5 and 5. These are scheduling examples, independent of the marker trigger.

There is also a document bound. Any two-row schedule with $D$ decisions and $X$ discarded rows needs at least $\lceil(D+X)/2\rceil$ rounds. At 6,105 decisions that floor is 3,053. Carrying over just the historical 345 dense discards raises it to 3,225. Neither floor asserts feasibility or elapsed time.

## What would decide it?

First retain the longer synthetic register's existing ordered output IDs by window without touching the timed path. Replay the marker policy offline. Count displaced pairs, hits, stops and abstentions on actual disjoint starts. If no burst saves rounds even with equal unit costs, the scheduling argument weakens.

Eleven had only 464 MiB of allocator margin. A second cache or graph could force serial fallback. Removing duplicate expert storage may help but changes the comparator too. After that checkpoint, the smallest physical discriminator would be one unequal pair with both contexts resident, including a forced rejection and resumed-state comparison. Reject any byte divergence or unsafe peak. Any later speed claim needs lower loaded whole-document seconds against both matched rivals in both pass orders beyond repeat spread, charging all setup, misses, buffering, fallback and disposal. Keep failed documents visible and withhold a win.
