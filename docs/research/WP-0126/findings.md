# Can a line feed save a page that immediate spacing loses?

**Keep immediate horizontal spacing I.** It retained all 24 order occurrences on four new synthetic challenges. The guarded predictor P chose I in all six windows, including both controls. It used six additional image prompts and 2,298 additional token forwards. The score without a veto lost three of the four middle pages. The veto alone made every decision P made.

[Two-page brief](brief.pdf) · [Study plan](../../coordination/WP-0126/plan.md) · [Decisions and work](../../coordination/WP-0126/claims.txt) · [Full grades](../../coordination/WP-0126/results.json)

## Where prediction had a choice

The [previous trial](../WP-0125/findings.md) saw both line feed and horizontal preferences for order 703. We held the first and last pages fixed and moved only that order on the middle page. All four new placements reached the same repeating 34-token suffix at generated position 196, counting from zero. The repeat guard blocked the usual single space after the left coordinate. The first-mode path L chose line feed (LF, ID 201). Immediate I issued two spaces (ID 262). The [archived rule](../WP-0125/predict.md) used both original logits and the next guarded score vector after each choice. Both complete paths were retained. No future text or grades entered the selection.

For each placement, the table gives the first baseline in PDF points measured from the top, the estimated and measured LF advantage over two spaces in logits, the probability mass outside the block opener after LF, and the resulting score. The next token on I was always a coordinate number, with non-restart mass rounding to 1.000000. A positive score selects LF under S. P first rejects a sole immediate block restart.

| Baseline | Grid estimate | Measured lead | Non-restart mass after LF | Score | S | P |
| ---: | ---: | ---: | ---: | ---: | --- | --- |
| 404 | 0.6875 | 4.1875 | 0.036302 | +0.871616 | LF | I |
| 424 | 0.4375 | 0.8125 | 0.036524 | −2.497281 | I | I |
| 444 | 0.1875 | 6.46875 | 0.046979 | +3.410685 | LF | I |
| 464 | −0.0625 | 3.5000 | 0.038986 | +0.255445 | LF | I |

The [measured margins](../../coordination/WP-0126/grid.txt) falsify strict decline over this grid. From 424 to 444 the lead increased by 5.65625 instead of falling by 0.25. All four leads exceeded ln 2, including the smallest at 0.8125. Every LF was followed by a new BLOCK (128828). The [sensitivity bound](rescue.md) concerns pairs where neither continuation restarts. We observed zero such pairs. This trial supplies no estimate of how often the score would help in that regime.

## A wrong decision with a large lead

At 444 points the log mass ratio reduced 6.46875 by only about 3.058. S still chose the restart. Compare the raw [L](evidence/output-6.json) and [I](evidence/output-7.json) fragments below. Coordinates are generated grid values. The blank after the first comma in the I fragment consists of two spaces.

```text
<BLOCK>text[214,
<BLOCK>text[214, 350, 764, 385]<FORK>Order 703

<BLOCK>text[214,  349, 765, 384]<FORK>Order 703
```

The first opener was never completed. The strict reader rejected the page, costing two order occurrences even though the later box looks plausible. This pattern appeared on all four challenges and the historical control. The one-step veto caught it every time.

## What each approach returned

Count each appearance of an order only on a fully passing page. Each of the four three-page challenges contains six order occurrences and eighteen lines. The four middle pages differ, while the two flanking images repeat. There are six distinct images in the challenge subset. The results describe these presentations and cannot be read as independent estimates for other documents.

| Rule on challenges | Orders / 24 | Lines / 72 | Pages / 12 | Windows / 4 | Prompts | Token forwards |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First mode L | 16 | 48 | 8 | 0 | 4 | 1,536 |
| Immediate I | 24 | 72 | 12 | 4 | 4 | 1,512 |
| Reference A | 24 | 72 | 12 | 4 | 4 | 1,512 |
| Continuous score S | 18 | 54 | 9 | 1 | 8 | 3,048 |
| Score with restart veto P | 24 | 72 | 12 | 4 | 8 | 3,048 |

**Offset control.** Moving only the horizontal start of Maple 703 from 174 to 72 points at y424 changed its emitted left coordinate from 214 to 85. No opportunity occurred. L, I and A had identical token IDs and raw text. All rules kept 6/6 orders.

**Historical control.** A exactly reproduced the older [WP-0122 reference](../WP-0122/evidence/output-4.json), including all 378 IDs and the raw text. L lost the middle page and scored 4/6. I, A, S and P scored 6/6. The historical input is repeated evidence.

**Cost and ceiling.** On the six windows I used 6 prompts and 2,268 token forwards. The buffered selector used 12 and 4,566. S and P are two routes over the same requests. Veto alone was reconstructed offline. These counts exclude the common warm-up and separate A arm. No wall-clock improvement follows. For any page p, the maximum gain over I from choosing L is its pass bit on L times one minus its pass bit on I. All such products were zero. Even a rule with advance knowledge of the grades could add no pass from these two returns.

## Two explanations checked on the saved returns

**Does a more focused score change the choice?** The [policy author](peak.md) replaced the total non-restart probability on each path with the probability of its strongest non-restart token, keeping the same normalizer. At 444, the two values were about 0.03261 and 0.59829. Adding their log ratio to 6.46875 gives about +3.56, so the alternative still chooses LF. In all five supported pairs, the best non-restart token after LF was ID 30. The model actually emitted BLOCK instead. The alternative changed no selection from S and would still score 18/24. It cannot make a token it scores appear on an unchanged output.

**Is the incomplete box enough to explain the loss?** The [systems author](repair.md) first reproduced all 54 native page grades. On copies of completed L text, replacing the line feed alone with spaces restored none of the five failed pages. Deleting either repeated opener restored all five, even when the line feed remained. So the repeated opener explains the rejection on these strings. This intervention cannot tell us how the model would continue if a restart were suppressed. No edited output received official credit.

On the four middle-page 703 boxes, mean absolute error across 16 edges was 2.9164 PDF points on repaired copies and 3.1144 for both I and A. Repair improved six edges versus I, tied eight and worsened two. The same grades hide small geometric differences, and a well-formed box can still be misplaced. No evidence here supports automatic text repair.

## Decision and open question

P failed to add a single challenge page. Keep I as the research baseline and A as a reference. The score cannot gain on these paths through retuning. The line feed and duplicate opener are separate events. Successful parsing after a text edit neither makes the unedited LF path successful nor establishes a safe repair algorithm.

The smallest observation that would change the opportunity assessment is a new matched history where unedited LF finishes the box and passes a page that I fails. To distinguish the continuous score from a veto, seek two non-restart winners with an initial LF lead at most ln 2 and only one passing continuation. A new study should vary context beyond sliding this order vertically. It must retain failed pages and unchanged controls. No follow-up run or product change is released.

[Assignment](../../coordination/WP-0126/assignment.md) · [CPU diagnosis](../../coordination/WP-0126/alternatives.md) · [Run receipt](evidence/return.json). Source `43e07b92f60cc736f6c1ba34e9c4592679a3b58f`, spent [release](../../coordination/WP-0126/release.json) `9fa7783f12d7fe78ca15df03d0052eb937ab27aa`, native evidence `5ec9b15586467c5e40b34d8a27a78be9ca59c554`, unchanged grades `43426695815a8232cf23ccd8bb7859faad010517`. All 18 slots completed. The GPU was returned.
