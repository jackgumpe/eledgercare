# Two syntax rules recovered the register. One also recovered the moved order.

**Give A the next test. Keep B in the comparison.** Native decoding lost 22 of 66 order occurrences on pages 184–186 when the strict reader rejected a single header. Both rules recovered every line and order, including the two genuine duplicate pairs. Only A also recovered the moved row in a fresh window. In the aligned case all three arms put two orders in one box. The intended test of a correct repeated coordinate remains open.

| Input and rule | Printed lines retained | Order occurrences retained | Pages meeting all criteria | Interventions |
| --- | ---: | ---: | ---: | ---: |
| Original · native | 92/138 | 44/66 | 2/3 | 0 |
| Original · A | 138/138 | 66/66 | 3/3 | 2 |
| Original · B | 138/138 | 66/66 | 3/3 | 1 |
| Aligned · native, A, B each | 18/18 | 6/6 | 2/3 | 0 |
| Moved · native | 12/18 | 4/6 | 2/3 | 0 |
| Moved · A | 18/18 | 6/6 | 3/3 | 1 |
| Moved · B | 12/18 | 4/6 | 2/3 | 0, one abstention |

These are paired outcomes on three inputs. Pages in the same window share context. The two short windows share their first and third page images. No pooled accuracy estimate follows. A failed parse earns no text credit for the page even if its raw output contains the words. A page with text but ambiguous locations keeps its text credit and fails registration. Repeated orders count at each source occurrence. All nine requests stopped normally. No extra order, tested loop or lost native page pass appeared. [Predeclared protocol](../../coordination/WP-0118/plan.md) · [Decision trace](../../coordination/WP-0118/review-points.txt) · [Independent calculation](../../coordination/WP-0118/independent.txt).

## One starting point, two paths

S, A and B began from the original three pages and prompt. S matched the full prior output record byte for byte. All three shared the first 864 IDs and matching raw and masked score vectors at the next decision. One erroneous header on page 184 had withheld both occurrences of order 677. A and B recovered both. They preserved order 701 on both 185 and 186. Neither policy was given the correct answer, a target page, a fixed decision position or another policy’s history.

### Why the second exception mattered

Keep page selection and repetition separate. For the actual generated prefix $h$ of length $j$, $f$ is the winner with page constraints alone. $n$ is the winner after excluding every earlier continuation of the last 34 IDs within the rolling 1,024-ID window. A starts from the prompt, restores a blocked space only when $n$ makes the text header impossible, and permits one restoration per suffix per request. Both native guards still run. [Definitions, proof and protocol](../../coordination/WP-0118/plan.md) and [implementation limits](policy.md) give the complete rule.

| A’s position | Page | Earlier ID position | Excluded spelling and score | Native winner and score | Emitted |
| ---: | ---: | ---: | --- | --- | --- |
| 864 | 184 | 822 | space · 44.25 | `poly` · 19.375 | space |
| 865 | 184 | 823 | `842` · 11.3125 | `883` · 39.5 | `883` |
| 1995 | 186 | 1909 | space · 45.25 | comma · 17.375 | space |
| 1996 | 186 | 1910 | `964` · 8.8125 | `107` · 42.5 | `107` |

The first space extended a repeat. Its consequence was predictable. The old continuation moved from 822 to 823. The distance stayed $864-822=865-823=42$, well inside the 990-step limit. The same shift after 1995 barred the old footer top of 964. On both next calls the correct new number already won before the ban. The new exclusion neither improved the winner nor damaged it here.

The old [one-exception replay](../WP-0116/findings.md) saved page 184 and broke page 186. The current rule could intervene twice because the two suffixes differed. The local comparison is unusually strong. A reproduced the previous history up to the second decision, including the entire score vector. It replaced the comma with a space. Its next top was 107. A normal stop and correct placement are observations on this path. The existence of a valid completion at the gate never guaranteed them.

### Why B never needed the later intervention

At the first shared decision B kept the space ban. It rejected the leading survivor `poly` as an impossible continuation of a coordinate field. The next survivor was ID 262, two spaces in one token. B's rank-two choice left the next number, 883, unblocked. B then took its own path to 2,887 generated IDs, the same length as A.

Near the later repeated order, compare the 34 IDs before the footer’s space at 1909 with the 34 before order 702’s space at 1995. A matched 34 of 34. B matched 33. The sole mismatch was the left coordinate, 57 at 1907 versus 56 at 1993. That single grid step is about $792/999=0.793$ PDF points on a page 792 points wide. A visible change smaller than the registration tolerance can still switch off an exact repetition ban.

B never had to find a valid rival to the comma at 1995. Both paths issued one space and then 107 there, through different mechanisms. The [archived prediction of a newline](../WP-0117/findings.md) described a substitution on A’s prefix. It was never B’s full-run prediction. Fewer interventions on one history do not establish lower error or greater speed.

**Equal text did not imply equal output.** A and B differed at 57 IDs. On native-readable pages 185 and 186, A shifted at least one edge on 35 of 48 boxes and B on 21. The largest absolute change was 2.378 points for each arm. B changed the level of the heading on 185 from 1 to 2. The printed title text was intact. The scoring rule accepts either level. There is no labeled level truth. Native page 184 has no accepted boxes for comparison.

The [complete box table](../../coordination/WP-0118/boxes.tsv) lists all coordinates, including 24 accepted groups per recovered dense page in each treatment. Dense registration checked left, top and bottom within 8 points of the printed references. At the source reviewer’s suggestion we also inspected the right edges. After observing A, we added a descriptive comparison to nominal Helvetica advances. On the 72 accepted dense boxes per treatment, the largest absolute right-edge discrepancy was 3.848 points for A and 3.878 for B. That estimate neither changes the score nor certifies ink coverage.

## A fresh conflict and a missing one

The [paired pages](pair.pdf) differ only in the position of order 703. Its two printed baselines moved down by 180 points. The [layout controls](layout.md) specify the references and tolerances. Neither request received a forced repeat. Synthetic stale coordinates passed the old text and order check but failed the new placement check.

### Moved order 703

At position 196 all three paths reached the same prefix and scores. The last 34 IDs matched those before 70. Space led with 40.75 and was barred. ID 343, a space followed by an opening parenthesis, won with 14.625. Native produced an invalid partial block and restarted a header. The strict reader withheld the entire second page.

A restored the space. The next exclusion was the previous value 131. The page-only winner 278 still led with 38.5 against 22.125 for 131. The reader projects the top to $278\times1224/999=340.613$ points after rounding. The printed target was $356-0.8\times17=342.4$. The signed error was $-1.787$ points. All four edges passed. A recovered both copies of 701 and the shifted 703. In all three observed A restorations the newly excluded number was already losing. None tested what happens when that number should win.

**B abstained and reproduced the failed native record exactly.** Eight higher-ranked survivors were impossible. At rank 9, ID 227 scored 11.75 and returned no certified fragment. B stopped as designed. A newline at rank 10 scored 11.4375. B never selected it.

#### Exploratory byte check after the run

The live selector did not run this diagnostic. After all slots returned, we froze the diagnostic at `2b95a31dd991150964fa457cca578228b1bb4ee5` outside the pre-run manifest. The [tokenizer receipt](../../coordination/WP-0118/byte-parts.json) and [recount](../../coordination/WP-0118/boundary118.py) isolate a narrower question. Under the pinned ByteLevel mapping, IDs 129 and 227 together encode U+0082, whose UTF-8 bytes are `C2 82`. Each token alone decodes to the replacement character. The first byte can start a character. The second byte has the prefix bits `10` and can only continue one. Immediately after the ASCII comma there is no unfinished character. Appending `82` there is invalid regardless of the suffix. Even the 256 possible one-byte extensions all leave a replacement character immediately after the comma.

The distinction matters. A replacement glyph alone does not prove impossibility. As [the independent reviewer](../../agent-reports/eld-math-reviewer/WP-0118/002_2026-12-30_review_eld-math-reviewer.md) pointed out, an incomplete leading byte such as `C2` can still be completed. For example `C2 A0` represents U+00A0, a nonbreaking space accepted by the reader’s whitespace expression. A test for a lone continuation after a verified complete comma leaves such leading bytes unresolved. Here the exact byte and boundary do prove impossibility. A newline plus the pinned suffix can spell a legal header. We did not test what the model would actually generate after that newline. This post-run explanation earns B no recovery credit.

### Aligned order 703

All three records were identical. On page 2 the model emitted one block for orders 701 and 703 with grid edges `[55, 91, 640, 166]`. The orders remained readable in the correct order. Their separate locations were unresolved. No second header existed for the selectors to examine, and no 34-ID match occurred anywhere in the aligned request. The comparison cannot establish safety on a genuine repeated top. Merging and the smaller gap co-occurred. These two windows alone cannot establish the cause of the merge.

## The next decision

The original recovery is a tie. The independent reviewer challenged a broader reading of A’s lead. Both inputs with actual conflicts needed the coordinate to change. Its advantage may depend on that selection and on B’s conservative handling of uncertain fragments. A 0.793-point difference on B’s path prevented the second conflict, without affecting B's earlier decision. A leads on the new moved case and showed no observed regression. The experiment supplies no general deployment, fidelity or speed guarantee. In particular a correct number may be banned after a restoration and still yield a legal but wrong alternative. The [adversarial counterexample](challenges.md) remains relevant.

**First make the aligned challenge informative.** Predeclare one extra matched pair with more separation between the two orders in both windows. Keep their wording, stagger the first order across adjacent pages, and align the following row across the first two pages in the aligned input. Move only that row in the paired input. Keep clear space to the footer. Start with native. Record separate headers, an actual 34-ID match and whether the prior next coordinate is correct by the printed reference. A merge or missed trigger again leaves the hypothesis open. If it triggers, compare A and B from their own prompts, preserving every nontrigger and failed placement. A correct page-only coordinate newly barred by A and lost on the page would overturn its lead if B preserves it without a corresponding loss.

In parallel, a future CPU study can test whether B can safely distinguish an impossible UTF-8 continuation at a closed boundary from a recoverable incomplete prefix. Keep uncertainty on unsupported encodings. Require new duplicate and copy-loop cases before choosing a default. The numeric alternative addresses a different failure, lack of progress after whitespace. That was not observed here.

[Sources and release history](../../coordination/WP-0118/verification.md) · [Every page and event](../../coordination/WP-0118/details.json). Native Linux only. This evaluation changed no weights or production code.
