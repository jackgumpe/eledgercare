# When can a line feed rescue an order?

Immediate horizontal selection I already recovered every page in the last two placement trials. For prediction to improve on I, there must first be a better continuation on the other path. We will look for it in four previously unseen windows that interpolate between two different decisions. This is a targeted search for a counterexample. The four windows share two of three pages and do not estimate a population frequency.

## Choose the positions before inference

The WP-0125 inset pair shared Cedar and Pine. On Maple, after the left coordinate of order 703, the same 34-token suffix made the native guard suppress one space (223). Write y for the first baseline of this order in PDF points measured down from the top, and d for the original logit of line feed LF (201) minus that of two spaces (262). At y = 224, d = 2.9375. At y = 604, d = −1.8125. These are observations at the first eligible position in [slot 9](../../research/WP-0125/evidence/scores-9.json) and [slot 6](../../research/WP-0125/evidence/scores-6.json), respectively. The latter had no distinct pair. Its unused logit is for design only.

The secant through these points has slope (−1.8125 − 2.9375) / 380 = −1/80 per point. Use it solely to choose a grid. The linear estimate d̂(y) = (459 − y)/80 puts a tie at 459 and a lead of ln 2 near 403.55. An LF advantage between zero and ln 2 is where the next-step score might overturn an LF preference if neither continuation restarts.

| Case | Maple 703 left | Baseline y | Estimated d for the grid |
| --- | ---: | ---: | ---: |
| y404 | 174 | 404 | 0.6875 |
| y424 | 174 | 424 | 0.4375 |
| y444 | 174 | 444 | 0.1875 |
| y464 | 174 | 464 | −0.0625 |
| offset | 72 | 424 | outside the grid |
| prior | 48 | 356 | historical WP-0118 moved window |

[Fixture and registration checks](../../research/WP-0126/layout.md) bind images independently of generation. For the first five windows require identical flanking rasters to both historical inset endpoints and a previously unseen middle raster. Offset isolates moving the left coordinate from y424, which can break the suffix match. Prior checks a known restart and archived A output. A changed decoded coordinate, different tokenization, or another higher-ranked survivor can remove a fork. Report such outcomes. The [secant check](../../research/WP-0126/grid126.py) requires the same displaced single space on the second page with the exact archived 34-token suffix. A tie or increase between adjacent measured margins falsifies strict decline on this grid. A missing comparison leaves that interval unresolved. Even a tie between tokens cannot force either to win the native mask.

## Freeze the live policies

Use [WP-0125 plan, Decision before grading](../WP-0125/plan.md#decision-before-grading), [score derivation](../../research/WP-0125/predict.md), [immediate certificate](../../research/WP-0124/immediate.md) and [page registration](../../research/WP-0118/layout.md) as at `ce4a27d55cbcfe50d5a084a531040ca1a4c0928b`. Their definitions, proofs and restrictions remain in force. Only the new inputs, packet bindings and offline diagnostics change. The [probe](../../research/WP-0126/probe126.py) imports the original predictor. The service runs first-mode L, I and A once in that order for each row. L and I issue their first eligible choices on the same prefix and then finish separately, without retries. I uses a distinct certified horizontal candidate when available. A is the earlier reference. Match guard state, scores and histories and reject drift. Record both routed decisions at the next native guard of I, using only the shared fork and the two bounded continuation views. Bind the complete outputs by digest before A. No grading until return.

For a supported distinct LF/horizontal pair define d using the actual horizontal token, which need not be 262. For branch b in {L,I} let q_b be the guarded softmax mass outside BLOCK at its next step. Diagnostic S takes L only for d + ln(q_L/q_I) > 0. Primary P first rejects the sole branch whose greedy winner restarts a block. It keeps I on a double restart and uses S if neither restarts. Keep I on abstention. Compare to a veto alone that uses L if neither restarts and agrees with P otherwise. When both avoid BLOCK, a token on each side has at least the BLOCK probability, hence each q is in [1/2,1]. A lead strictly above ln 2 forces S to pick L. At d = 0.2, q_L = 0.55 and q_I = 0.95, the score is about −0.347 and selects I despite the initial advantage. At q_L = q_I it keeps L at that lead. The range allows a switch without guaranteeing one. The [offline diagnostic](../../research/WP-0126/rescue.md) separates eligibility, actual switches and page outcomes.

## What would change the decision?

Keep all four challenge windows in the denominator, 12 page appearances, 24 orders and 72 lines per policy. Report the two controls separately, six orders apiece. Count lines and order occurrences only on passing pages with exact text, duplicate retention, correct boxes and reading order. Passing windows require all three pages, proper stop, duplicate retention and no loop. Malformed or absent outputs earn no credit. Incomplete series or invalid control or pair evidence cannot advance P. Require unchanged historical A IDs and raw text. Count extra work by full image prompts and token forwards, charging both complete paths to each predictive policy and excluding warm-up and A.

For each paired page let Lₚ and Iₚ be its binary pass indicators. An available rescue is Lₚ(1 − Iₚ) = 1 on a distinct supported LF path. State whether the page containing the fork is itself recovered and whether P takes the rescue. A later page gain alone does not demonstrate a correct LF box. A router can only select one of these outputs, so the sum of those products over all distinct paths bounds its possible added passes. Also compare whole windows. Two non-restart winners, a lead at most ln 2 and different grades make a particularly informative case. Attribute a benefit to continuous scoring only where P changes the veto's choice and the selected output gains a page without a loss.

To advance P in research require at least one newly passing challenge page, no page or window regression relative to I anywhere, and complete verified evidence. Otherwise retain I, with A as reference. S remains diagnostic. No threshold adjustment, replacement, speed claim or production change. The [assignment](assignment.md) fixes the release, reviews and resource limits.
