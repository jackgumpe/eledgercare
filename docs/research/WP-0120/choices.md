# Should B change the separator, the next decision or the reading?

**Test horizontal spacing against A first.** B’s earliest useful alternative to newline is the same single token for two spaces on both failures. The decoder already used it on the successful 66-order window. Nobody has generated the wider pages after that choice. The most interesting separate result is that a second reading of the two archived B outputs passes every page without inventing missing order text. Both original B failures remain failures.

## What the team would test

| Priority for improving generation | Decision | Evidence and reason |
| --- | --- | --- |
| 1. Horizontal spacing | At the original conflict, keep B’s bans and require either a viable number or horizontal padding. | Reaches two spaces on both. Preserves the earlier successful choice. Needs no cache rewinding. |
| 2. Retry once after a restart | Try B first. On an immediate alarm, return to the comma and try the second certified survivor. | Reaches the same two-space branch conditionally here. Preserves successful newlines elsewhere, if any. Costs a checkpoint and retry. |
| 3. Compare two continuations | Try both survivors even when the first looks healthy. | Useful only if a rule can distinguish two apparently good paths, or a batch saves time. Neither advantage has been measured. |
| Hold. Override the next block | Keep the newline, veto the restart, and look for the first legal digit. | Both searches run into a page marker at rank three. A longer watch does not remove that obstacle. |
| Hold. Require a digit immediately | On the first conflict, reject all whitespace-only choices. | Both searches encounter unresolved higher candidates. The rule also rejects the successful separator on the earlier register. |

**Parallel diagnostic.** Preserve the generated output and separately read an exact duplicate box opening as one. This changes what the reader consumes. It cannot establish a better generated history. Keep the two scores separate.

## Why two spaces merit a test

This [protocol](../../coordination/WP-0120/plan.md) used nine decisions on archived synthetic inputs. The original [B selector](../WP-0118/policy.md) acts only when a repeat ban suppresses the preferred space at the first comma of a text box and the native replacement is provably impossible. A restores that space. B searches among unbanned tokens. At generated position 196 on both wider layouts B chose a newline, then started a new block before supplying a top coordinate. The strict reader rejected the entire second page.

For prefix $x$ of length $j$, let $U$ contain the IDs surviving both original guards. Sort them by descending score, breaking ties by smaller ID. For each ID $k$, let $s_k$ be its entire decoded append. B needs a certified completion of the open header. The proposed extra condition is that the leading whitespace of $s_k$ may contain only ASCII spaces and tabs. A viable digit with no whitespace qualifies. A whitespace-only piece must be nonempty. Reject a newline even though the original grammar accepts one. This is deliberately a smaller language. An uncertain higher choice or a protected control still stops the search.

| Actual history | Original B | First horizontal candidate | Score gap to original B choice |
| --- | --- | --- | ---: |
| Aligned, 196 | Newline, rank 21 | Two spaces, rank 44 | 2.25 |
| Moved, 196 | Newline, rank 2 | Two spaces, rank 12 | 4.0625 |
| Earlier 66-order register, 864 | Two spaces, rank 2 | Same token, rank 2 | 0 |
| Earlier moved abstention, 196 | Stopped at rank 9 | Two spaces, rank 37 only with byte proof | No original certified choice |

Ranks start at one after the guards. ID 262 emits both spaces. Each new choice has lower model support than the newline. The [score table](../../coordination/WP-0120/results.txt) reports gaps to the native unbanned leader instead. Both comparisons use scores at the same position. The three valid numeric controls retained their first-ranked 171, 319 and 883. The 883 followed two spaces on the earlier successful register. It supplies no score for the two new continuations.

For example, after `<BLOCK>text[55,`, ID 262 followed by IDs 19, 14, 8834, 14, 8834, 63, 128829 spells two spaces and `1,999,999]<FORK>`. This gives a legal ordered box and fits the remaining budgets. It proves that a completion exists. Forcing this particular completion would be wrong. Even two spaces could be followed by a restart. We can rule out every higher token in the restricted language on these two inputs and still cannot promise a correctly located order.

## Two proposals fail a necessary check

The [immediate-digit proposal](progress.md) would encounter a higher unknown at ranks 345 and 156 respectively. At a verified character boundary the [earlier byte proof](../WP-0119/bytes.md) only rules out irreparable UTF-8. A secondary test after inspecting the ranks used the researcher’s sharper scalar proof. It rules out five aligned prefixes, starting with hex E6 92. Both searches then encounter ID 174, hex EF, at ranks 676 and 156. EF BC 91 encodes a fullwidth decimal one. Stopping is mandatory under either search once an unknown remains. This additional calculation supersedes no predeclared result. On the old successful register the immediate rule reaches an unsupported special token at rank 52. On the earlier moved abstention, the independent byte proof excludes ID 227 and exposes a newline. That proof alone would leave both new failures untouched.

The [one-decision monitor](watch.md) correctly detects both restarts and leaves the earlier 883 alone. A veto of the leading block at 197 still leaves a protected page marker at rank 3 on each input. The second-ranked fragment cannot start the field either. Both pairs of digit tests therefore produce **zero of two admissible actions**. We did not suppress the page marker.

There is a stronger reason for caution. Even looking below the barriers for diagnosis, the first complete digit-bearing fragments at 196 were 171 at rank 3,906 and fullwidth one at 19,616. After the observed newlines, they were both ASCII one at ranks 22 and 15. For an open prefix of value $v$, appending $k$ digits yields the integers in $[10^k v,10^k(v+1)-1]$ intersected with $[0,998]$. A leading one can only yield 1, 10–19 or 100–199. On the moved input the top must lie in 314–326 to be within 8 points of 392.4 under $y(t)=1224t/999$. Every moved completion of those leading ones misses. By contrast, a leading zero leaves every value possible. A digit alone guarantees neither precision nor useful progress.

## The disagreement about when to branch

[Fable](../../agent-reports/eld-fixture-fable/WP-0120/007_2026-12-30_research_eld-fixture-fable.md) favors rolling back on an alarm. Let $c_1,c_2$ denote the first two certified survivors in score order. The second survivor on both new layouts is exactly ID 262. The one-step alarm would fire on both newlines and stay silent after the earlier two spaces. On this set of three completed B interventions the single horizontal filter reaches the same intended branch as a successful rollback without saving or restoring state. That equivalence is local. If a newline is followed by a valid number, the retry policy can preserve a useful path the horizontal filter discards.

Assume deterministic prefix execution, exact cache restoration, a shared fallback and an alarm horizon of $d$ subsequent decisions. Choosing the first branch without an alarm yields identical IDs under lazy retry and eager evaluation of two branches. Both test the same ordered predicates. The second branch is unnecessary whenever the first passes. At alarm probability $q$ per conflict, eager evaluation spends between zero and $(1-q)d$ extra expected model steps relative to lazy retry under the same early stopping and cache reuse. This is a bound on model steps, not elapsed time. State copying, streaming, ties and batching can change costs or violate the premises. None was tested here. Fable’s constructed pair shows a confident 172 can fit aligned and miss moved. There is no evidence for using margin as a measure of geometric correctness.

The [policy](../../agent-reports/eld-rd-carbon/WP-0120/004_2026-12-30_research_eld-rd-carbon.md), [systems](../../agent-reports/eld-decoder-systems/WP-0120/005_2026-12-30_research_eld-decoder-systems.md) and [adversarial](../../agent-reports/eld-decoder-discovery/WP-0120/006_2026-12-30_research_eld-decoder-discovery.md) contributors favor the horizontal test for generation after seeing the barriers. Preserve the monitor as an observation and the retry as the strongest competitor. A successful newline that fails after horizontal spacing would change the ranking.

## A different route for the existing outputs

The [separate reading](alternatives.md) keeps every original artifact. In each B failure two identical five-ID openings surround one newline. In a separate copy only, omit the second opening at positions 197 through 201. Keep the newline, the repeated left coordinate in the first opening and all actual subsequent fields and text. Reinserting the five IDs reconstructs the original. Verify the trace, matching IDs and fragments, strict parsing, unaffected other pages and repetition limits over the entire copy. Never select the view using the answer key.

| Each layout | Original B | Auxiliary reading |
| --- | ---: | ---: |
| IDs in the sequence | 384 | 379 |
| Orders retained | 4/6 | 6/6 |
| Pages accepted | 2/3 | 3/3 |
| Aligned order 703 top | Unavailable | 210.739 pt |
| Moved order 703 top | Unavailable | 389.622 pt |

The [independent check](../../coordination/WP-0120/countercheck.txt) also confirms both appearances of 701 and one 703 in each view. Deleting the first opening together with its newline would recreate a banned continuation. Constructed cases include a valid but stale top and a duplicated payload. A clean parse alone cannot detect either. Keep this as a separately labeled diagnostic on trusted archives. Neither result licenses silent cleanup of OCR output.

## Smallest next decision

Keep A as comparator. If selected, generate fresh independent A and horizontal-B histories on the same two wider layouts and earlier successful 66-order register. Keep all other conditions fixed, including the original uncertainty behavior, so that only the horizontal restriction changes. Both wide trials reached 262 before byte uncertainty. Record the first post-separator choice and score every page, placement, ordered occurrence, loop and stop under the original reader. Require 6/6, 6/6 and 66/66 orders respectively, all nine page appearances, and no loss versus A. Count abstentions and failures. Any renewed restart falsifies prevention on that case. A pass warrants a wider test on fresh examples, including successful newlines. No new execution or production integration is released.

[Reproduction and independent review](../../coordination/WP-0120/verification.md) · [Recognized controls and masks](rank120.py) · [Team assignment](../../coordination/WP-0120/assignment.md).
