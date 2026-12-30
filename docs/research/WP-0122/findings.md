# Did the byte check rescue the missing order?

**It made the recovery possible.** On the earlier shifted input, B again retained four of six order occurrences. With the byte check alone it chose a newline and immediately started another box, still four of six. Once the check was combined with either Fable's conditional retry or a horizontal separator, both recovered all six in the right places. A also kept all six.

## One historical input, five fresh requests

The [protocol](../../coordination/WP-0122/plan.md) froze this comparison separately from the prospective layouts. The historical case has three pages, six order occurrences and eighteen lines. Each method started from the same page images with a new request. The first decision under study occurred after 196 generated IDs. Ranks count from one after both guards. The common prefix, raw vector and guarded vectors were checked for equality through the first difference.

| Rule | At the conflict | Next event | Orders | Pages |
| --- | --- | --- | ---: | ---: |
| B, unchanged | Abstains at 227 and leaves ID 343 | Invalid field | 4/6 | 2/3 |
| U, B plus bytes | Newline at rank 10 | Restarts the open box | 4/6 | 2/3 |
| F, U plus conditional retry | Cancels the restart, tries two spaces at rank 37 | Emits 279 | 6/6 | 3/3 |
| H, U with horizontal spacing | Two spaces at rank 37 | Emits 279 | 6/6 | 3/3 |
| A, reference | Restores one space | Emits 278 | 6/6 | 3/3 |

The reader rejected the second page of B and U. The two missing order credits reflect a strict page failure. Text still appears later in the raw output. Nothing was repaired after generation. The original A and B runs matched their archives. F and H agreed on the entire final token sequence and raw text. F spent one extra prompt pass and 197 discarded token forwards. No speed claim follows.

The numerical difference from A was real. The [registration contract](../WP-0118/layout.md) places a normalized top $t$ at $1224t/999$ points from the top of the page. Here the reference is $356-0.8\times17=342.4$ points. F and H yielded 341.838, or 0.562 points high. A yielded 340.613, or 1.787 points high. All three were inside eight points and all passed the full registration test. A smaller error on a single edge is insufficient to rank the methods.

## What the bytes prove

After an ordinary comma with byte 2C the next character starts at a closed UTF-8 boundary. Eight higher alternatives had already failed the text grammar. ID 227 at rank nine spells the lone continuation byte 82 in this tokenizer. No suffix can undo the illegal first transition. By contrast E2 82 could still accept AC to finish a valid character. Unresolved, potentially completable fragments continue to stop the search. Added tokens, protected controls and an unknown native replacement cannot be passed using the extension. See the [proof and counterexamples](byte.md).

The [vocabulary check](../../coordination/WP-0122/vocab.txt) matched a strict incremental decoder on all 127,997 ordinary entries. At a closed boundary, 126,527 were complete, 1,095 incomplete and 375 irreparable. None of the irreparable entries contained a closing bracket. A permissive text decoder could emit a replacement character, but here it would still be inside the coordinate header. This qualification is specific to the pinned vocabulary. No token was globally banned.

The guard that forbids repeated 35-grams and the page-count guard were unchanged. At the fork the models of interest received the same scores. In U the next eligible separator was a newline. In F the next decision exposed an unforced restart, so that first attempt was withheld. Rebuilding from the original images reproduced the same 196 IDs and the retained scores. H rejected a leading line break at the conflict instead. The separator and its spelling witness establish only the existence of a legal tail. The model selected the actual number itself.


## Four new layouts, scored separately

Each window contained three pages and six order occurrences. Scores include the failures. The rows show the following order's left position and first baseline on the middle page in points.

| Layout | Left | Baseline | F orders | H orders | A orders |
| --- | ---: | ---: | ---: | ---: | ---: |
| Near | 48 | 276 | 4/6 | 4/6 | 4/6 |
| Far | 48 | 576 | 4/6 | 6/6 | 6/6 |
| Inset near | 108 | 276 | 4/6 | 4/6 | 4/6 |
| Inset far | 108 | 576 | 4/6 | 6/6 | 6/6 |
| **Orders** | | | **16/24** | **20/24** | **20/24** |
| Pages | | | 8/12 | 10/12 | 10/12 |
| Lines | | | 48/72 | 60/72 | 60/72 |
| Complete windows | | | 0/4 | 2/4 | 2/4 |

All four F and H comparisons paired. Two windows triggered a first watched newline. Both were cancelled, costing F two extra prompt passes and 394 discarded token forwards. Neither yielded a retained, passing newline. H won those two pages and lost none to F. The other two windows never armed the watch. No run demonstrated a beneficial newline substitution. The [layouts](layout.md) share images. These are matched observations on synthetic inputs, with only two opportunities to test retention. They leave open the possibility that a useful newline exists elsewhere. A tied H on every page, and the new windows contain no byte-only control.

## A first live separation

The far layout gave us a counterexample to the apparent tie from [WP-0121](../WP-0121/findings.md). On the same history through the 196-ID prefix, the first F attempt chose newline 201 at rank 10. The restart alarm fired. The next certified alternative was **two newlines in a single token**, ID 271 at rank 24. A separator may consist entirely of whitespace and admit a legal decimal suffix. The model need not produce that suffix. It began the order text without a top coordinate. That was not the specific block token monitored by the alarm. The second attempt returned malformed output.

H ruled out both line-break candidates. Its two-space token, ID 262, ranked 44th. The following number was 458, placing the top at 561.153 points against 562.4. The page passed. Moving the order 60 points to the right preserved the split. On inset far, F tried ranks 8 and 23 and produced the same error. H used rank 50 and again obtained 458. A obtained 458 on both far layouts. The divergence therefore has two parts. A token distinct from the first may still be the same kind of separator. A check for only the next block marker also misses ordinary text where a digit is needed. No comparison of raw ranks alone shows that the following coordinate will be correct.

## A shared blind spot

In the near layout at index 196, the repetition guard hid the preferred space. The model's own highest remaining token was already a newline. Because the existing trigger requires an impossible native replacement, the newline counted as viable. F did not substitute anything, so no watch was armed. H never applied its horizontal restriction. A likewise kept the viable replacement. All three emitted the newline and then the block marker and lost the middle page. Moving the order 60 points to the right reproduced the same failure in every arm.

The raw output gives the next emitted ID on this path. No additional score capture was triggered there. A native newline is distinct from a selected substitution, and a discarded newline is distinct from one surviving on a graded page. Neither should be counted as a successful intervention.


## What to test next

Keep A as a reference. To isolate the trigger, use the native-newline failure again. Change only whether to watch an unforced native newline after a displaced space in an unfinished coordinate field. To isolate the choice, use the far case again. On the very same first alarm, compare the unchanged second survivor with the first certified horizontal alternative. Then test a separately specified alarm for a following fragment that is certainly invalid in the open field. Preserve all unresolved fragments, mandatory controls, budgets, withheld output and exact replay checks. A retained good newline that an intervention loses is a regression. Another invalid page, misplaced order, new loop or replay drift defeats the corresponding recovery claim. Measuring the two changes separately is necessary to know which helped.

The [decision replay](../../coordination/WP-0122/cross.txt) uses an independent incremental UTF-8 decoder and reads the observed vocabulary pieces and score vectors. It deliberately covers only the conflicts in this packet. The [first-watch check](../../coordination/WP-0122/claims.txt) evaluates the original arm position, actual first history and page score. The pre-run reviewer flagged that a descriptive newline field in the full replay can also mark later edits. That field does not determine credit. The [full grades](../../coordination/WP-0122/results.json) include unedited native outcomes, failure reasons and order comparisons. Registration, raw identity, pairing and reader credit are separate checks. These runs make no production, population accuracy or speed claim.
