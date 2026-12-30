# Can one-step prediction choose the better placement?

[WP-0124](../WP-0124/findings.md) saw five immediate block restarts after eligible line feeds. Horizontal selection I registered every page. To improve on I here, the other continuation L must first offer a page that I loses. The prediction must then select it without losing other passing pages. A high score for avoiding a restart cannot by itself establish correct geometry.

## Reverse the direction of the move

[material()](layout125.py) returns PDF bytes and fifteen truth rows. Each row in the table is a separate three-page prompt. Coordinates $(x,b)$ give the following order's left and first baseline in PDF points from the upper left. The [previous recipe](../WP-0124/layout124.py) moved Maple down in both far cases. Here one displacement is upward. “Near” means Maple agrees with the adjacent pages, independent of absolute height.

| Case | Pages | Cedar 702 | Maple 703 | Pine 705 |
| --- | --- | --- | --- | --- |
| near | 1–3 | 36, 222 | 36, 222 | 36, 222 |
| far | 4–6 | 36, 222 | 36, 628 | 36, 222 |
| inset_near | 7–9 | 174, 604 | 174, 604 | 174, 604 |
| inset_far | 10–12 | 174, 604 | 174, 224 | 174, 604 |
| offset | 13–15 | 36, 222 | 174, 628 | 36, 222 |

Within each near/far pair, only Maple 703 moves, down 406 or up 380 points. Far to offset moves only Maple 703 right 138 points. Changing the inset also changes the common baseline, so the two pairs cannot isolate a direction effect. Matching text and a common next left invite a repeated token suffix. Only the actual histories can establish eligibility.

On each 792 by 1,224 page the heading and footer start at $(48,56)$ and $(48,696)$. The first orders 701, 701, 704 start at left 48 and respective baselines 96, 126, 96. Orders have two lines 20 points apart. The [writer](../WP-0113/fixture113.py) uses 22-point bold headings and 17-point body text in Helvetica, with PDF ordinate $1224-b$. Pages 1/4/13, 3/6/15, 7/10 and 9/12 repeat within their groups. Together with five distinct Maple pages that gives nine distinct page streams. Neither new left appears on a following order in WP-0122 or WP-0124. The tests compare the complete printed commands, separately from the chair's raster check.

## What a stale box can conceal

Retain the [strict reader](../WP-0086/headings.py) and [registration](../WP-0118/layout118.py). For size $s$ and total glyph advance $a$ in thousandths of an em, a line's nominal rectangle is

$$[x,\ b-0.8s,\ x+sa/1000,\ b+0.2s].$$

Across 90 lines the nominal bounds are $[36,38.4,631.334,699.4]$ points, with no overlap on a page. These font metrics estimate line space without measuring ink. Enclose both lines for a combined order. With split spans also require each individual line to register.

For grid integer $q$ from 0 to 999 and page dimension $d$, project to $P_d(q)=\operatorname{round}(dq/999,3)$ points. Compare against the target in points. The absolute error limits for left, top, right and bottom are 8, 8, 17 and 8 inclusive. Varying just the indicated edge of an otherwise correct combined order gives these admissible grid values.

| Edge | Target | Grid |
| --- | ---: | ---: |
| Left | 36 | 36–55 |
| Left | 174 | 210–229 |
| Top | 208.4 | 164–176 |
| Top | 614.4 | 495–507 |
| Top | 590.4 | 476–488 |
| Top | 210.4 | 166–178 |

For any two different fresh placements the larger of the absolute left and baseline differences is at least 24 points. If one box passed both, each difference would be at most $8+8=16$ by the triangle inequality. Thus a full stale copy fails. **A top alone can pass.** Near and inset_far both accept grid 170, projecting to 208.288 points. Their left targets differ by 138 points. Require full `assess(row, spans)["ok"]`, including ordered exact text, bounded boxes, unique complete groups, increasing tops and at least half nominal height. The legacy `following_band` reads `other` on these correct placements.

**Even a correct next decimal can conceal a failure.** Far Maple targets vertical interval $[614.4,651.4]$. A line feed then top 501 gives 613.838 points. Bottom 532 gives 651.820 and passes. Changing only the bottom to 540 gives 661.622 and fails by exceeding the tolerance. Both texts parse and neither header restarts. Constructed spans establish the reader's behavior. They cannot establish the actual next-token scores.

## Decision and checks

Count four challenges per rule, twelve pages, 24 order occurrences and 72 lines. Keep offset and the historical WP-0118 moved control separate, each with three pages, six orders and eighteen lines. Count both 701s. Keep every abstention and failure. A failed page earns zero orders and lines. Window credit requires all pages, no loop and normal stop.

Compare the prediction chosen before grading with I and retain A as a reference. Report signed page gains and losses and both buffered paths' work. If L saves no page I fails, there is no available rescue. If L does and the selector misses it, investigate eligibility and the decision at the matched fork. Require a challenge gain over I without any regression including controls to advance prediction. Otherwise retain I. Shared synthetic pages support no population accuracy or speed claim.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0125/layout125_test.py` from the repository root. The checks include both directions of stale copies against each archive, all six edge bands, a silent error, malformed restarts and mergers. All predecessor links use versions at `5ec90a74b3bcbc5b0bd61cab1b9bf988d90b593a`. Prior layout and tests are pinned at `844966182f98064bd5f8a57745933ee19b1cc779`. The coordinator materializes and verifies the inputs before any separate release.
