# Which newline arms a retry?

[WP-0122](../WP-0122/findings.md) exposed two different failures. A preferred newline on each near layout went unwatched. An edited newline on each far layout raised an alarm, then the second separator failed differently. Test the trigger on near and the retry choice on far. Keep A as reference.

## Eligibility at the first decision

Use [probe122 events](../WP-0122/probe122.py) after the original guards and verified selector. Each event gives the page-only winner `free`, repeat exclusions `blocked`, winner under both guards `native`, issued decision `choice`, one-based guarded rank and exact piece table. Displacement means the free winner was blocked. The selector certifies an open text-box coordinate at its first comma before returning `viable_native`. The following predicates depend on those guarantees.

- **E** is [F's original predicate](../WP-0122/probe122.py#L156). The reason is `legal_survivor`, choice differs from native and the entire chosen piece passes Python `isspace()`. Two spaces or two line feeds qualify. A digit after whitespace disqualifies the piece.
- **N** requires `viable_native`, displacement of free ID 223 spelling one ASCII space, 223 in the exclusions, and an unblocked rank-one choice equal to native 201 spelling exactly one line feed (LF). Other exclusions are allowed at this position. The watch never edits the decision.

| Arm | First eligibility | Retry at the same fork |
| --- | --- | --- |
| A | Never | None |
| F | E | Second certified survivor |
| T | E or N | Second certified survivor |
| R | E | Certified horizontal survivor |
| G | E or N | Certified horizontal survivor |

E and N are disjoint by the choice equality test. Thus T adds exactly N to F's eligible events. It can **replace** a later watch because only the earliest eligible event consumes the one opportunity. Observing the follow score after N, including on A, is separate from arming. For example, the [near A receipt](../WP-0122/evidence/scores-7.json) satisfies N and A still never rolls back.

## Alarm, candidate and fallback

At zero-based fork `j` require the very next decision `j+1` to have no forced transition, an empty repeat exclusion set and identical free, native and selected ID 128828 (block marker). A losing exclusion alone defeats this strict alarm. A following word can be invalid in a coordinate while remaining silent.

On alarm, search the original vector under both guards with the assigned retry mode. [success](watch123.py) requires the matching `second_survivor` or `horizontal_survivor` certificate and a change from native. The selector owns byte, syntax, witness and budget checks. Compare to the original choice as well at integration. A candidate event alone cannot tell whether a horizontal first edit already selected that same horizontal token. Keeping an earlier `legal_survivor` after an unknown alternative is a failed search even when it differs from native.

No distinct certificate means continue the unchanged attempt. Otherwise withhold the restart and rebuild from the prompt. Recheck the prefix, guards, scores and alternative at the fork. Stage one watches that fork even for a digit. A second alarm discards the retry and rebuilds plain first mode with all watches disabled. Each cancellation advances one stage, so at most two can occur. Replay drift invalidates the request. The chair controls these transitions and deferred output.

## Discriminating evidence

On both near layouts, position 196 satisfied N and the next emitted ID was 128828. No next vector was retained, so the archive cannot establish the complete alarm. On far, at 196, F substituted LF at ranks 10 and 8. Both discarded histories satisfy the alarm. The respective second survivors were ID 271 (two LF) at ranks 24 and 23. ID 14073 followed both and escaped the alarm. On matching fork vectors the old horizontal selections were 262 (two spaces) at ranks 44 and 50. These are [archived controls](watch123_test.py), without any new continuation.

Compare F with T on both near windows and F with R on both far windows. G diagnoses horizontal choice under the expanded watch on near. Require matched histories through the decision and fresh, normally stopped requests. Count every window including abstentions and lost pages, six order occurrences per window. A missing alarm leaves its proposed rescue unexercised. Any rejected page, misplaced or extra order, lost native success or new loop defeats full recovery. No timing or population claim.

Source inputs at `f80bd79f4bdfcc39252c4a83d3f987641d4b94bf`. Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0123/watch123_test.py -v` from the repository root.
