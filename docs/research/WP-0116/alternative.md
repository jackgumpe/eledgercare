# Could we keep the repeat ban and skip the second comma?

At generated index 1995, the highest remaining score after the blocked space belongs to comma. The next belongs to newline. The [score reconstruction](../../coordination/WP-0116/crosscheck.txt) and [grammar examples](../../coordination/WP-0116/grammar.txt) motivate a competing rule. The chair proposes this as an offline comparator. No alternative continuation was generated.

## A different decision at the same prefix

At a verified opening of a coordinate field in a text box, let $A$ contain all IDs permitted by both native guards at the current step. Let $s_i$ be the pre-guard logit of ID $i$ in a vocabulary of size $V$. Let $g(S)$ select the smallest index with maximum score among a nonempty set $S$. Stock chooses $b=g(A)$. Work only when $b$ is demonstrably incompatible with the active grammar and a leading space has just been barred by repetition. Never override mandatory page or stop behavior.

Let $L$ be the set of IDs whose complete, stably decoded fragments leave a prefix that can still be extended to a legal header. Evaluate the grammar on the current prefix plus each potential fragment. An incomplete or ambiguous decoder state is grounds to abstain. If $A\cap L$ is nonempty, compare the syntax proposal with

$$
c = g(A\cap L).
$$

Leave viable native tokens alone. If there is no certifiable choice, fall back to the original behavior and count the abstention, including any resulting parse failure. A practical experiment can cap the search at the two best native candidates and abstain if neither is verifiably legal. The choice within that bound is exact if the higher-ranked candidates are known to be illegal. Never skip a higher-ranked candidate with uncertain status to assert an exact result.

Membership proves that $c$ cannot violate the original repeat mask and leaves a viable local prefix under the stated decoding assumption. For order 702 the prefix ends immediately after a comma. Another comma, score 17.375, is illegal. A newline, score 14.875, leaves an open field because the reader permits whitespace before the number. No eligible token ranks between these two. The bounded comparator would choose newline 201 here. A rule that re-admits the leading space instead chooses token 223 at 45.25. Only the native comma was emitted. The 30.375-point difference between these alternative scores describes the fixed logits. It cannot predict the quality of either continuation.

## Boundary and smallest test

A legal prefix need never finish. Further whitespace could be emitted, or the model could interpret a newline as the end of an order. A fused token containing a newline followed by a second comma must be rejected. A bare digit or a viable token containing both whitespace and digits must remain eligible. A bounded search also abstains if the first two choices are illegal and the third is valid.

The parser needs the current field index, coordinate state and a reliable mapping from complete token fragments to characters. With fixed field and digit bounds this is finite state. A scan of $V$ scores can maintain the two best allowed tokens with constant extra candidate storage. Checking the two fragments takes time proportional to their combined decoded length. Device transfer and latency have not been measured.

First compare both rules on the same saved scores and on synthetic invalid, fused and ambiguous candidates, without decoding. A proposal that changes a valid choice or claims recovery from this exercise fails. A later paired generation would need to start from the same history, keep failed and abstained windows in the denominator, and score every page through stop for exact orders, valid boxes and loops. A syntax-only solution that inserts a viable token but loses the page or invents a row does not meet the recovery objective.
