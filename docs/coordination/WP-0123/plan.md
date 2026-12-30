# Does waiting for a restart protect the coordinate?

On the [four synthetic layouts](../../research/WP-0122/layout.md) studied in [WP-0122](../../research/WP-0122/findings.md), a preferred space in a text rectangle was suppressed by repetition control. Both near placements then produced a native newline followed by a new block. We saw that second ID without its scores. In both far placements Fable's rule substituted a newline, detected a restart, rebuilt, then selected two newlines. A page failed each time. A and direct horizontal selection passed only the two far pages. The missing observation is whether the near restart is unforced and whether the model can finish the box after another choice.

## Separate the watch from the choice

Use the [unchanged guards and byte proof](../WP-0122/plan.md), [new eligibility test](../../research/WP-0123/watch.md) and [ordered search](../../research/WP-0123/select.md). The first change watches a newline while leaving it available. A newline followed by the required number may be correct. A protected page transition must remain available.

| Arm | Eligible first whitespace | Retry at a confirmed restart | Layouts |
| --- | --- | --- | --- |
| A | None, unchanged space reference | None | Both families |
| F | Original edited whitespace | Second survivor | Both families |
| T | F or narrowly defined native LF | Second survivor | Near |
| R | F | First horizontal alternative | Far |
| G | T | First horizontal alternative | Near |

Fix the schedule to near F T G A, far F R A, inset near F T G A and inset far F R A. The insets move the following order right by 60 points. No case replacement. Compare T with F to isolate the trigger. Compare R with F after the same far alarm to isolate the retry. G versus T asks whether the retry matters after enabling the near trigger. G versus F changes two things and is descriptive only. There is no arm that changes what counts as a restart. R would never arm on a native LF. The G comparison prevents a negative T result from concealing an effect of the retry itself.

Let $h$ contain $j$ already generated IDs and let $z$ be the next vector of 129,280 float32 scores. Both mandatory and repeated-token masks stay active. Rank allowed IDs by decreasing score then increasing ID. A retains its earlier narrow restoration exception. Let $E$ be an original F whitespace edit, $N$ the native LF event on the displaced space at a text rectangle's first comma. The watch predicate is $E$ for F and R and $E\lor N$ for T and G. A has no watch. Observe the next guard and its scores after $N$ passively in every arm. Logged native LF causes no score edit. Only a real substitution applies a mask or restoration.

On the next decision require no mandatory force, an empty repetition ban and free, native and selected winner all equal to block marker 128828. This condition $D$ triggers a private cancellation exactly when a distinct alternative exists at the original scores and passes the applicable certificate. Compare it with the actual first ID, since a horizontal rule can return the very same horizontal choice on other inputs. Without $D$ or a certificate keep the first attempt. An ordinary text token in place of a number is a counterexample to any claim that this alarm catches every invalid continuation.

On cancellation render a fresh request, suppress provisional output and require the same prompt, images, prefix IDs, earlier observed decisions, guard state and score bytes through the fork. Retry only at that fork. Watch its next decision once. A second alarm discards that attempt, rebuilds once with the original choice and requires the same original restart. Stop on replay drift. There are at most two cancellations per request, since the only transitions are first to retry to final restoration. A cancellation at position $j$ discards a prompt pass and $j+1$ token forwards. Matching recorded vectors cannot establish hidden-state equality.

## Predictions before inference

Using only the archived first decision at $j=196$, [check123.py](../../research/WP-0123/check123.py) predicts the following ranks. A second ID differs from the first without necessarily changing the type of separator.

| Placement | Single LF 201 | Double LF 271 | Two spaces 262 |
| --- | ---: | ---: | ---: |
| Near | 1 | 10 | 17 |
| Far | 10 | 24 | 44 |
| Inset near | 1 | 9 | 19 |
| Inset far | 8 | 23 | 50 |

On near, a confirmed restart predicts T can act. T can still lose the page. On far, R should reach the token already chosen by immediate horizontal selection on the archive. The full model must supply a correctly registered number. At printed baseline $b$ in points, target top is $b-0.8(17)$. A predicted grid value $t$ maps to $1224t/999$ points on the 1,224-point page. For example 458 lies 1.247 points above the far target and about 299 points below the near target. Ordered text, page structure and all geometry must pass. No reading repair.

## Scoring and limits

The primary outcome per paired window is the middle page passing with no loss on the other two, a proper stop, no token loop and both order occurrences preserved on each page. A recovery across a family requires both pairs, intervention as described and both complete windows. Report each paired win, reverse loss, tie, missed alarm, cancellation and restoration. A loss or persisting failure defeats the corresponding full recovery claim. A different first history, scores, guards or alarm where agreement is required leaves the causal comparison unpaired. Recheck historical F and A IDs and raw text. Compare horizontal retries to the immediate horizontal archive separately.

Each family has two three-page windows, six pages, twelve order occurrences and 36 lines per arm. Use strict [WP-0118 registration](../../research/WP-0118/layout.md) and WP-0122 grading. Every failed page earns zero. Keep all failures and no-intervention outcomes. A failed series is incomplete and cannot establish recovery. These deliberately selected layouts have eight distinct page streams. Neither combining different rules after inspection nor extrapolating to documents, performance or general newline safety is justified.

One reviewed worker, stock warm-up, fourteen slots and up to twenty private cancellations under one fresh release. Keep 80 events, 64 MiB series directory, 16 MiB log, 10 GiB free device admission, 12 GiB Torch maximum, 10 GiB disk floor with 256 MiB admission margin, 600 s startup, 420 s per trial, 1,200 s series, 1,300 s service and 1,800 s lease. Independent outcome reconstruction and a separate resource return follow. No live change outside the study.
