# Does a conditional retry lead to a different page?

**The retry saved both target pages.** On each, B had put a newline after an unfinished coordinate and then started another text box. Fable's one-step retry withheld that restart, returned to the comma and tried two spaces. The model supplied the correct order text in the correct place. The simpler horizontal restriction reached exactly the same final token sequences on these four inputs. We observed no case here where waiting improved on restricting the separator from the outset.

**Keep A as the reference.** A selectively restores one banned space. It passed a previously seen layout where both alternatives stopped at an uncertain higher candidate. The difference cost an entire page. None of these experiments changed the production reader, weights or official grades for past runs.

## What each choice can change

| Approach | When it acts | Distinct consequence |
| --- | --- | --- |
| A, reference | At the original conflict | Can restore one high-scoring space under a limited repeat exception. |
| Original B | At that conflict with the ban intact | Takes the first certified alternative. May preserve a newline or abstain. |
| F, Fable's retry | One decision after a whitespace substitution | Keeps a successful newline. Can go back once when a restart would immediately abandon the field. |
| H, horizontal | At the original conflict | Forbids leading line breaks in a replacement. Avoids the rollback but can discard a useful newline. |
| Evaluate both branches | Even when the first choice appears healthy | Only selects differently if given another decision rule. Independent batching could change cost. |
| New byte proof | When an undecoded fragment stops the search | Could expose more choices on the older input. It has no direct effect on either observed restart. |
| Separate reading | After generation | Can reinterpret the output without changing one generated token. Its score must remain separate. |

The last three are context from [the prior comparison](../WP-0120/choices.md). No new live result is attributed to them. The earlier immediate-digit and restart-veto proposals still encounter uncertainty or protected controls. We left those barriers in place.

## The measured unit is one three-page request

The [predeclared plan](../../coordination/WP-0121/plan.md) compared four previously studied synthetic windows per method. Each live method saw each window once. F ran first, H second and A last, each from its own input. B is a historical comparison. Prefix and raw and masked score checks link the first decisions to the corresponding archived evidence. A fresh A verifies the earlier control. A repeated appearance of the same order counts again. A page must meet the frozen reader, ordered text and registration tests. It loses all its orders and lines on failure.

| Three-page input | Historical B | F | H | A |
| --- | ---: | ---: | ---: | ---: |
| Wide, aligned | 4 / 6 | 6 / 6 | 6 / 6 | 6 / 6 |
| Wide, shifted | 4 / 6 | 6 / 6 | 6 / 6 | 6 / 6 |
| Earlier shifted | 4 / 6 | 4 / 6 | 4 / 6 | 6 / 6 |
| Dense register | 66 / 66 | 66 / 66 | 66 / 66 | 66 / 66 |
| **Orders retained** | **78 / 84** | **82 / 84** | **82 / 84** | **84 / 84** |
| **Pages passed** | **9 / 12** | **11 / 12** | **11 / 12** | **12 / 12** |
| **Lines retained** | **174 / 192** | **186 / 192** | **186 / 192** | **192 / 192** |

The two wide windows share two unchanged pages. Their middle pages contain the same orders. The dense window contributes 66 of the 84 occurrences. These totals describe these tests only. They cannot estimate accuracy on unseen documents. No request was skipped or unpaired. All reached a normal stop. We found no triple token loop of periods 1 through 64. The accepted cases preserved the required duplicates.

## The model followed the moved order

Both new repairs start at generated index 196, counting from zero. A 34-token suffix has already occurred. The lexical repeat guard bans ID 223, a single space, even though it has the highest unguarded score. At the first comma in the text box, a valid field can start with whitespace or a decimal digit. B's leading unbanned fragments, “ on” and “ (”, cannot begin that field. Under the original rules the first admissible whitespace is a newline, ID 201. A fresh block on the very next decision would abandon the open coordinate. We canceled before that ID could be issued.

| Observed fork evidence | Aligned | Shifted |
| --- | ---: | ---: |
| Newline rank after both guards | 21 | 2 |
| Second survivor, two spaces (ID 262) | 44 | 12 |
| Next ID after retry | 10925 | 18862 |
| Decoded top coordinate | 172 | 319 |
| Printed target in points | 212.4 | 392.4 |
| Error in points | −1.66 | −1.55 |

Ranks start at one. The absolute top in points is $y(t)=1224t/999$, where $t$ is the model's integer coordinate on the normalized page. The printed reference is the baseline minus $0.8$ times the 17-point font height. Thus $y(319)-y(172)=180.108$ points for a printed shift of exactly 180 points. Both tops passed the eight-point tolerance. Repeating 172 would have missed the shifted target by about 182 points. This is evidence that these two generated boxes track the move. It cannot establish the cause of that behavior in the network.

On the aligned control A restored the original space, recreating another repeated suffix that banned the model’s preferred 172 on the following decision. The top unbanned value was 171. F and H used two spaces, so that repeat did not apply. On the shifted control 319 was already the preferred value and the repeat guard left it available. A produced 171 and 319. In the aligned case the two policies even changed later edges slightly. Equal order counts do not imply identical output. F and H agreed on every final ID and raw byte on all four inputs. A differed in token sequence and raw text from both on all four. A reproduced its own archived IDs and text on all four.

## What rollback establishes

The exact [source protocol](../../coordination/WP-0121/plan.md), [candidate search](options.md) and [state argument](state.md) apply. At prefix $x$ of length $j$ let $c_1,c_2$ denote the first two certified survivors after masking, ordered by decreasing score and increasing token ID on ties. An unresolved higher candidate prevents reaching a lower one. Denote the alarm on the immediate following decision by $R(x,c)$, equal to one only for an unforced block restart with no repeat conflict. The single transaction tries $c_1$ first. Its effective choice is

$$
c_F(x)=
\begin{cases}
c_2 & \text{if }c_1\text{ is whitespace},\; R(x,c_1)=1,\; c_2\text{ is certified and }R(x,c_2)=0,\\
c_1 & \text{otherwise.}
\end{cases}
$$

This equation applies only to the first actual eligible B substitution. An abstention stays an abstention. A second alarm returns to B. A replay mismatch terminates the experiment. It is never accepted as a fallback.

Here $c_1$ was a newline on the two targets and $c_2$ was the first admissible horizontal candidate. The first alarm fired on both and the second fired on neither. Therefore F and H had to agree at these two forks. The two policies will continue to agree under deterministic execution if they receive identical state after the fork and make identical choices at all subsequent conflicts. Induction on the generated position gives equality of the remaining histories under those assumptions. Full continuation equality is a separate observation. The [constructed control](state121.py) makes a newline lead to a good number and the horizontal choice restart. It demonstrates that the functions differ. A bad decision two positions later is invisible to this watch. Neither a live example favoring F over H nor the double-alarm fallback was observed.

The [numerical cross-check](claims121.py) recomputes the historical denominators against the frozen scorer. The earlier shifted input stops at unresolved ID 227 at rank nine. Both proposed policies leave native ID 343 in place, yielding a malformed opening before a later block. No qualifying whitespace substitution means no retry. B, F and H miss both order occurrences on page two under strict scoring even though some text exists. On the dense control the first choice is already two spaces. A valid 883 follows and F keeps the first path. Both F and H reproduced the archived B output exactly on these two controls.

## What it cost

The live implementation used a private output buffer and a fresh native request for each retry. Cancellation happened after the next score vector was computed and before the restart token was selected. Each discarded attempt recorded one prompt pass and $196+1=197$ decode forwards, with observed prompt IDs, guard state, every layer's positions and no normal return. The rebuilt request matched the actual prefix IDs and the full raw and masked score vectors at the fork. A matching observation does not prove full hidden-state equality on future inputs.

Across the four windows F discarded two prompt passes and 394 token forwards. H discarded none. An abandoned attempt here costs one prefill and $j+1$ decode forwards at a conflict after $j$ generated IDs. Only the first separator is tentative, but the prefix is reconstructed in full. Both kept 4,029 generated IDs. On this implementation F therefore performed $394/4029 \approx 9.8\%$ additional token forwards relative to H, plus the two prompt passes. The ratio counts model work only. It cannot be read as a time ratio. Reversible cache restoration and concurrent evaluation remain hypotheses. These runs used instrumentation and a fixed order. They support no speed claim.

## Smallest next test

Keep the protections and A fixed. On the earlier shifted layout, compare unchanged B, the separate byte proof, and the proof combined with each of H and F. Record whether the proof passes 227, whether a newline leads to a restart, and whether every order and box passes. A remaining unknown, any new invalid page or any placement failure defeats that recovery claim. Test a genuine useful newline separately to decide whether the cost of a conditional retry buys anything over H. A known success for A cannot establish an improvement over A. No further run is released here.

See the [compact results](../../coordination/WP-0121/results.txt), [separate reconstruction](../../coordination/WP-0121/cross.txt), [page-level scores](../../coordination/WP-0121/results.json), [method attribution](../../coordination/WP-0121/assignment.md) and [pre-run source review](../../agent-reports/eld-owner-probe/WP-0121/001_2026-12-30_review_eld-owner-probe.md). The byte proof, the one-step rollback and the change to the reader remain separate ideas.
