# The repetition guard displaced an acceptable coordinate

**Keep A as the baseline for the next experiment.** Both wider layouts exposed a genuine conflict. A recovered all six order occurrences in each. It also suppressed the model’s preferred coordinate on the aligned page. B selected a legal newline on both pages and then abandoned each unfinished box. The difference between a token the grammar permits and a box the reader accepts is observable here.

## Six complete requests

The [earlier aligned page](../WP-0118/findings.md) combined two orders in one box. The [wider pair](pair.pdf) increased the separation and moved the footer. The two new windows have identical wording. Only the printed location of order 703 on the second page changes between windows. A single trial on each layout cannot tell us which design change broke the merger.

| Window | Rule | Lines retained | Order occurrences | Fully accepted pages | Order 703 |
| --- | --- | ---: | ---: | ---: | --- |
| Aligned | Native S | 12/18 | 4/6 | 2/3 | Malformed header |
| Aligned | A · restore | 18/18 | 6/6 | 3/3 | Top 209.514 pt |
| Aligned | B · filter | 12/18 | 4/6 | 2/3 | Incomplete header |
| Moved | Native S | 12/18 | 4/6 | 2/3 | Malformed header |
| Moved | A · restore | 18/18 | 6/6 | 3/3 | Top 390.847 pt |
| Moved | B · filter | 12/18 | 4/6 | 2/3 | Incomplete header |

The [predeclared test](../../coordination/WP-0119/plan.md) counts a rejected page as missing every line and order on that page even if portions are visible in raw output. A preserved both copies of order 701. Native and B lost credit for the second copy and order 703. All six requests stopped normally. There were no skipped requests, extra orders, measured title changes or triple ID loops with period 1–64. No treatment lost a page that native had passed. The first and third page images are shared across windows. No population, runtime or production claim follows from these counts.

## A repeat that should survive

In each native request the context after the payload of order 701 ended at the comma in `<BLOCK>text[55,`. The next decision was position 196, counting generated IDs from zero. The last 34 IDs matched the 34 before position 70 on the first page. The distance $196-70=126$ lies inside the 990-step limit. The earlier continuation was a space. The native guard barred that space. It had led with scores of 43.5 on the aligned layout and 47.0 on the moved layout. The replacements were respectively ` on` and ` (`. Both broke the header.

Only after both native controls did the [gate](probe119.py) release the pairs. Within each layout all three treatments shared the first 196 IDs and score vectors through the conflict. No truth, position or other policy's history entered a selector. A restored one space and B searched among unbanned survivors. Each made one change at 196. [All decisions and boxes](../../coordination/WP-0119/details.json) · [Independent ID and score scan](../../coordination/WP-0119/independent.txt).

### The next-position result

A’s space extended the matching suffix. Both copies now had the same most recent 34 IDs again. The distance stayed $197-71=126$, so the earlier single ID 10925, spelling 172, was excluded at 197. This is the [shifted exclusion](../WP-0117/findings.md) that the team could prove before seeing it affect the preferred number.

| A’s next decision | Aligned | Moved |
| --- | ---: | ---: |
| Score for the barred 172 | 35.0 | 14.6875 |
| Best score under page rule alone | 35.0 | 31.375 |
| Preferred number before repetition guard | 172 | 319 |
| Number emitted after both guards | 171 | 319 |
| Signed error against printed top | −2.886 pt | −1.553 pt |

On the moved page, IDs 18862 and 19083 tied at 31.375. The smaller ID won, independently of the exclusion. On the aligned page the next highest score was 33.5 for 171. The blocked value 172 was the unique winner. Earlier restorations had only barred losing numbers. This is the first observed displacement of a preferred, acceptable top in this comparison series.

The printed reference defines an acceptable band of top coordinates. The reader maps grid integer $t$ to $y(t)=1224t/999$ points, rounded to three decimals. The baseline of 226 points and 17-point font give nominal top $226-0.8\times17=212.4$ points. The preferred 172 maps to 210.739, with error −1.661. The returned 171 maps to 209.514. **A increased absolute top error by 1.225 points** against that local alternative. Both are inside the 8-point tolerance. The entire returned box passed all four edge tests. A completed alternative box starting at 172 was never generated. On the moved page the target was 392.4 points. Reusing 172 would miss it by 181.661 points.

The [registration table](../../coordination/WP-0119/review-points.txt) also records two changed boxes on the last page of each A window. Both pages retained correct ordered text and registration. A legal completion does not imply identical later markup.

### Why a second exception would leave another decision exposed

The [post-run calculation](../../coordination/WP-0119/shift119.py) uses recorded IDs and no new model output. Suppose A had emitted 172 at 197. The earlier sequence at 70–73 was space, 172, comma, space. The equal-key argument applies again at 198. The guard would bar comma, ID 14. If that same comma were then issued, the next exclusion would be space at 199. The [calculation](../../coordination/WP-0119/shift.txt) determines masks only. We have no logit vector on those alternative histories. Other token spellings or different continuations are possible.

## B passed a local test and failed both pages

B preserved the space ban. Newline was the first certified survivor at rank 21 on aligned and rank 2 on moved. Both choices left room to complete a legal header. At the next step there was no repetition match. The model chose a new `<BLOCK>` with scores of 16.75 and 16.5, respectively. The incomplete fragment preceding it was still present.

```text
<BLOCK>text[55,
<BLOCK>text[55, 172, 606, 206]<FORK>Order 703 …
```

The [aligned B return](evidence/output-3.json) contains the desired number in a restarted block. The strict reader refuses the abandoned first block. The [moved B return](evidence/output-5.json) shows the same restart. The uncertainty check never fired here. A rule that admits newline cannot guarantee that the next model choice advances the field.

### A distinct offline result on the earlier abstention

The unchanged B from WP-0118 had stopped at rank 9 on a different history. [The byte study](bytes.md) distinguishes an invalid prefix from a partial character that can still be completed. At that proven complete comma, token 227 represents the continuation byte `82` in hex. It cannot start a character. At an open boundary it could complete valid whitespace or a decimal digit. A replacement glyph alone is insufficient evidence. The [adversary](challenges.md) reported zero discrepancies in 1,362,428 calls including all 17,651 proper nonempty prefixes of individual Unicode scalars.

Passing that invalid byte would have exposed rank 10, a newline with an eight-ID spelling through the fork. This is a conditional witness on the old input. It earns no recovery. The new B failures show why better byte classification alone cannot guarantee page recovery. No byte change entered inference.

## Next discriminating experiment

The [protocol](../../coordination/WP-0119/plan.md) would overturn A's lead if it lost a correctly registered row and B preserved it. Here A changed a preferred value but remained within tolerance. B lost the page. **Keep A as comparator and test the next failure before expanding guard exceptions.**

The original proposal was to examine B after the newline at position 197. The [independent outcome reviewer](../../agent-reports/eld-math-reviewer/WP-0119/002_2026-12-30_review_eld-math-reviewer.md) identified a narrower test. At 197 there is no longer a repetition ban. Overriding the next block there would require a new syntax rule on a decision the guard left alone. At 196 the original conflict is still present, and the [reader](../WP-0015/astra/formats.py#L66) permits zero whitespace after a comma. For example, `[55,172,606,206]` and `[55, 172,606,206]` encode the same four integers. That grammar fact says nothing about the model's willingness to generate either version.

**Test the two recorded decisions separately, offline.** First, at 196, keep the space ban and ask whether a certified candidate can advance into the top digits immediately, skipping whitespace-only choices under this proposed restriction. Second, on the original B histories only, ask the same question at 197 after the newline. There is no recorded step 197 for a new choice at 196. Combining those vectors into one simulated trajectory would be invalid.

Keep the existing whole-fragment, byte, budget and uncertainty checks. Use the two vectors per position as separate denominators. Count certified progress and every abstention, compare with the actual newline and restart winners, and check that the valid A top fields remain available when tested as controls. An unknown higher candidate cannot be skipped. Failure to certify a digit in either case or loss of a valid control defeats the respective proposal on this pair. Do not use the printed reference to select a digit. Even two certificates would leave page recovery for a later fresh continuation test.

In parallel, retain the risk of copying genuine payloads. In the [constructed checks](challenges.md), A could lose aligned placement and B could lose moved placement. The text checker caught a duplicate even when two copies did not trip the three-copy loop detector. Wider or less regular documents can still expose these problems.

[Protocol and evidence](../../coordination/WP-0119/plan.md) · [Review and reproduction](../../coordination/WP-0119/verification.md). Synthetic native Linux research only.
