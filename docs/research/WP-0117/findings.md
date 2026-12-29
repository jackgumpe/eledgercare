# When a repetition ban breaks a box, which rule should win?

**Moderator’s decision. Compare restoration and ban preservation from the first conflict on page 184.** I would start with restoration if only one can run. Two advocates ranked it first. The dissent matters because the very same mechanism can prevent a copied footer or suppress a correct coordinate on aligned pages. No rule won a recovery trial here.

After a real duplicate order, the OCR system began a new text box. In the [page 186 replay](../WP-0116/findings.md), it wanted to write a space after `<BLOCK>text[56,`. The guard recognized a repeated 34-token context, blocked that space, and left another comma on top. The strict reader rejected the page and withheld all 22 orders. The [three earlier exceptions](../WP-0115/findings.md) had already rescued pages 67, 124 and 184 before this later failure appeared.

## The motion

*Should we ever override the repetition guard to save a syntactically valid header?* Three advocates sent separate openings. Each received both competing rules, cross-examined both, and answered the two attacks on their own. The following is my account of the exchange. The linked memos preserve the advocates' own arguments and executable counterexamples. The vote concerns testing order.

| Advocate | Opening position | Closing preference |
| --- | --- | --- |
| [A · eld-rd-carbon](rescue.md) | Let the original space win once when its replacement makes the header impossible. | A, B, C |
| [B · eld-decoder-systems](survivor.md) | Keep the ban. Search the remaining scores in order for a legal whole fragment. | **B, A, C** |
| [C · eld-decoder-discovery](progress.md) | Keep the ban and require the alternative to start the actual number. | A, B, C |

### A under attack — what if repetition is correct?

**B and C challenged A independently.** A space extends the previous 34-token match. This protects against copying the following coordinate only when that coordinate should change. On aligned pages imagine that the next top should be 107 again. The earlier space preceded a single token for 107. Give the decoder enough budget for 108 and no other affordable spelling of 107. A's proof of a possible header still passes. It blocks the only affordable correct token. B can preserve 107 after a newline. C can select 107 immediately when it leads the qualifying numbers.

**A conceded.** We can compute which ID would be excluded, even test if another spelling fits. At that moment we do not know if the banned value is correct. Limiting exceptions to once per context cannot fix the first wrong choice.

### B under attack — why spend the intervention on whitespace?

**A reversed the layout.** The recorded page 186 predecessor is a footer with top 964. Suppose the next scores favor 964 over 107 after either separator. A blocks 964, so the new box might span 107–140. B admits 964, so it might span 964–981. Both are legal. A following row at 149 goes backwards only under B. These later scores and boxes are constructed.

**C challenged the one-call limit.** Suppose the surviving comma, newline and `107` score 10, 9 and 8. B takes newline. Now let comma win after either viable choice. After newline, comma is still impossible. After `107` it closes a number. B spent its intervention without leaving the optional whitespace state.

**B conceded both losses** and defended the narrower guarantee. The chosen token obeys both guards today. Future masks depend on which token was chosen. Preserving the ban does not preserve the same protection on every subsequent history.

### C under attack — are we solving the number or forcing a spelling?

**A and B broke the opening rule.** In a constructed vocabulary the single fragment ` 107,` scores 15. The best plain positive integer fragment is `7` or `9` at 8. The original rule discards the completed correct field. No decimal extension of 7 or 9 equals 107. It also excludes a perfectly legal top of zero.

**C withdrew the spelling restriction.** The revised rule accepts any viable whole fragment that consumes a digit in the top field. It allows zero and fused delimiters. It also inherits the reader's Unicode decimal syntax. This changed all four leading complete numeric fragments, and C voted against testing its own approach first. Its remaining advantage is progress by one grammar state. It cannot ensure the correct coordinate, a delimiter or a complete box.

## What the scores decide

The chair used the [frozen ranking plan and labeled supplements](../../coordination/WP-0117/exhibit-plan.md). Each row is an independent question about one recorded history. The first three are from the [original run](../WP-0114/findings.md). Page 186 comes from a later history with the one exception on 184 already in effect. **B cannot reach the recorded page 186 history from the beginning.** At 864 on page 184 its two-space choice differs from the single space that led to this recording.

| Page | Native | A · restore | B · best legal survivor | C · initial fragment | C · revised fragment |
| ---: | --- | --- | --- | --- | --- |
| 67 | comma | space | newline · 10 | `1` · 120,727 | `۶` · 42,768 |
| 124 | `poly` | space | two spaces · 6 | `1` · 105,608 | `۶` · 23,358 |
| 184 | `poly` | space | two spaces · 2 | `885` · 122,083 | `۶` · 37,877 |
| 186 | comma | space | newline · 2 | `107` · 17,444 | `１０` · 6,002 |

Numbers after the dot are one-based ranks among all finite post-guard scores. Space led under the page rule alone, but was excluded at each site. A top-two search for B would miss pages 67 and 124. Choosing ten as a general cutoff from these cases would fit the examples. The first 128 included no numeric start at any of the four sites. The full numeric scan is exploratory. The moderator checked 129,280 score slots including 449 unassigned slots and 816 special IDs. Among ordinary IDs the pinned tokenizer supplied 1,193 digit-start fragments and 998 matching the original restriction. The rank denominator includes finite slots irrespective of their eligibility for intervention.

At 1995 on page 186, space scored 45.25, comma 17.375, newline 14.875, fullwidth `１０` −3.484375 and ASCII `107` −6.15625. The [direct rank count](../../coordination/WP-0117/count.txt) agrees with the [score ordering](../../coordination/WP-0117/exhibits.txt). A 30.375 logit gap between space and newline describes one decision. It says nothing conclusive about page quality.

The top complete decimal-start fragment under revised C on the first three pages is the Persian decimal digit six. On 186 the fullwidth digits denote ten. The reader can interpret `１０7` as 107, so a prefix of ten need not mean a final top of ten. Conversely, no decimal expansion of the leading original C fragment `885` on page 184 can reproduce the earlier observed 883. That refutes equivalence to the earlier choice. Neither number is established as ground truth here. The earlier 107 on page 69 is viable and the page 4 control did not lose its winner. Both belong in the leave-alone set.

### Can C safely reach those ranks?

[Gemini /002](../../agent-reports/eld-math-reviewer/WP-0117/002_2026-12-29_review_eld-math-reviewer.md) challenged my use of “winner” for C. **The C columns rank complete fragments. They do not establish a selectable action.** C's submitted memo describes the checks still outstanding at its writing. The later [tokenizer extraction](numeric.py) verified contextual append on all digit-start fragments and the [exhibit reader](exhibits.py) verified legal witness tails for the displayed candidates. Neither operation resolves every higher fragment.

The [supplement](../../coordination/WP-0117/boundary.txt) asks what happens if we skip known unassigned and control slots but refuse to pass any ordinary ID decoding to empty text or containing the Unicode replacement character. In page order, the first such IDs rank **190, 95, 128 and 265**. Each lies below B's legal choice in score and above both complete numeric candidates. This deliberately conservative search abstains for C at **all four sites**. At 186 alone, 76 flagged IDs precede the leading complete decimal-start fragment. Some may be provably ineligible under a more precise byte-level rule. A flag by itself proves neither partial UTF-8 nor eventual legality. We have no such stronger resolver here. This qualification strengthens the case for keeping C as a diagnostic challenger.

## What is actually guaranteed?

For the comparison restrict all three positions to the first comma in a verified text box with no following padding. This intersection is narrower than A's full proposal. Keep native behavior on valid choices, uncertain parsing or byte boundaries, unsupported contexts, page transitions, mandatory stops and exhausted budgets. Count abstentions even if the original output fails. Corrupt scores or missing evidence invalidate the comparison.

Write $x$ for generated token IDs so far, $j$ for their count, and $x_{a:b}$ for a half-open slice starting at zero-based index $a$. The native rule suppresses the set

$$
D_j=\{x_i:\max(0,j-1024)+34\le i<j,\ x_{i-34:i}=x_{j-34:j}\}.
$$

Let $P$ be page-permitted IDs, $S=P\setminus D_j$, and $g(U)$ the smallest ID attaining the maximum of the current logits on nonempty $U$. The trigger requires that $g(P)$ is a suppressed single ASCII space and the full contextual append of $g(S)$ has no completion in the strict box grammar. A digit by itself is insufficient evidence of validity. A token spelling `107,,` has already made completion impossible.

Here $L$ denotes ordinary IDs leaving a completable header and $F$ those consuming at least one top-coordinate digit. Certify an entire stable append with a completion fitting the remaining page and generation budgets. Treat any unresolved higher-ranked eligibility as uncertainty, never as a proven exclusion. All changed choices below are conditional on the advocates' state and budget gates.

- **A** chooses $g(S\cup\{g(P)\})=g(P)$ because none of the retained IDs outranks it under the same tie rule. Remember the exact 34-ID key across pages. Admit at most one such exception per key per window.
- **B** chooses $g(S\cap L)$. Every choice survives the two masks. Scan in rank order and reject only proved impossibilities. The first certified choice is maximal. B's general witness covers syntax and remaining length, without a claim about future masks.
- **Revised C** restricts the search further to $S\cap L\cap F$ and requires a witness compatible with the later guards. It advances past the pre-digit state. A token containing a digit in a different field would not suffice. B and C allow one intervention per header.

For a top prefix of numeric value $v$ extended by $k$ digits the possible integer range is $[10^kv,10^k(v+1)-1]$. Intersect it with $[0,998]$ because the bottom must be strictly greater and at most 999. At the observed left edge of 56 a right edge of 999 is possible. The [exhibit](exhibits.py) used a fixed legal suffix and checked that each witness also survives the later repetition masks. A separate [historical spelling check](../../coordination/WP-0117/count.py) found bounded suffixes using earlier IDs only. These are existence proofs. A suffix with top 66 can be locally legal and still violate the downstream order. No suffix was forced or generated.

For $V$ scores, A can compare two maxima in a linear scan. It also pays for contextual checks, a witness search and storing used contexts. B and C can order scores in $O(V\log V)$ comparisons with $O(V)$ storage, then pay for decoding and witnesses. A search over possible future spellings can branch. None of these estimates measures latency. Checking host-side state on every token may be costly. A bounded implementation must admit uncertainty when the search limit is reached.

## The independent objection that changed the test

[Opus /001](../../agent-reports/eld-owner-probe/WP-0117/001_2026-12-29_review_eld-owner-probe.md) challenged my [original ruling](https://github.com/jackgumpe/eledgercare/blob/2ea813287c65c970ec698b6dacdfed8df4ace189/docs/research/WP-0117/findings.md#ruling-and-next-test). I proposed comparing two continuations at 1995 and giving priority to a sole clean pass. That treats a history produced by a one-space exception as equally reachable by both rules. It is reachable only on A's side of this comparison.

The [prefix check](../../coordination/WP-0117/paths.txt) shows the original and later histories agree through 863. At 864, $D_{864}=\{223\}$. The saved exception emits 223. If B certifies an alternative it emits 262 (two spaces), and if it abstains it retains the original `poly` (59799). Neither can emit 223. Equality of the prefixes through 1994 would require equality at 864, which is impossible. Even two histories with identical visible text after normalization can differ in ID space. Nothing establishes whether B would encounter a conflict near order 702 or even at the same index. A matches the earlier exception under its stated trigger. At 865 the ban targets 842, not a space. The next matching context is 1995.

Opus also sharpened the aligned-row objection. Any earlier match ending immediately before $i$ and followed by the space restored at $j$ shifts forward exactly one ID on both sides. The earlier continuation $i+1$ is still in range because $(j+1)-(i+1)=j-i\le990$. Its preceding 34 IDs still match after the shift. The native rule therefore blocks $x_{i+1}$ on the next call before any further exception. This can hide an error even with several affordable spellings. If the best next ID is blocked, the decoder need not choose another spelling of the correct number. A valid but wrong box may win. In the three earlier observed recoveries the top coordinate already led under the page rule alone. Those cases show no benefit from this next exclusion.

## Ruling and next test

A has three prior local successes with an equivalent immediate choice and needs no deep ranked search for a substitute. It also deliberately allows a repeated 35-token sequence. **Retain B as an equal experimental comparator.** Its strongest case is a real aligned duplicate that A would damage. C is a diagnostic challenger if both whitespace choices fail to progress. Native behavior stays the control.

First test the shared trigger offline on viable, impossible, fused, ambiguous, tied, budget-limited, payload and page-boundary cases. A valid native change, an unsupported intervention or a missed known conflict defeats that trigger. For any later authorized generation, separate the two questions.

1. **Which policy handles this window?** Start all arms from the original pages 184–186 and prompt. Verify the common history through 863, then let native, A and B govern their own paths from the first conflict at 864 through stop. Do not impose the earlier exception on B or assume index 1995 recurs. Pair a fresh aligned-row challenge with a changed-coordinate case, both with reference boxes. Record whether the page-only winner immediately after each rescue was newly excluded. Count a wrong accepted box against the arm.
2. **What does one separator do on A’s path?** An optional comparison at 1995 can hold the earlier exception fixed and contrast space with newline against the recorded comma. Selecting newline here is a local substitution on A's history. A sole pass here cannot rank policies.

For the original window, account for all three pages, 138 printed lines, 66 order occurrences including both repeated pairs, valid increasing boxes, normal stop and no extra order or loop. Keep every failed page and abstention. Track box shifts and titles. Evaluate each fresh challenge against its own reference rather than pooling it with those 66 orders. A sole clean policy pass without a challenge regression earns priority for broader testing. If both pass, require fresh duplicates and copy loops before deciding. If neither passes, inspect the first bad transition. C addresses failure to leave whitespace. It cannot cure a fabricated row merely by requiring a digit.

The vote and the original memos predate independent review. This amendment changes the comparison and pass interpretation. The numeric clarification narrows the selection claim and adds a conservative abstention check. The original score rankings, proposals and votes are unchanged. No further generation, general guard, speed conclusion or production change was authorized by this debate.
