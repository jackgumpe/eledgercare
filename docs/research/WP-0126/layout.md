# Can a line feed save Maple when one order moves?

In [WP-0125](../WP-0125/findings.md), Maple order 703 at baseline 224 points produced a line feed (LF) and a duplicate block opening. Immediate horizontal selection I recovered the page. At 604 points, both methods chose two spaces. The surrounding Cedar and Pine images were the same. Four intermediate placements test whether the first-mode path L ever keeps an LF that completes a registered page lost by I. The two earlier choices imply neither a monotone change nor a successful intermediate LF.

## Isolate one printed change

[material()](layout126.py) returns PDF bytes and fifteen truth rows in five three-page windows. Coordinates are PDF points from the upper left on 792 by 1,224 pages. The [writer](../WP-0113/fixture113.py) prints a baseline at ordinate $1224-b$ for top-down baseline $b$. Only Maple 703 moves. Its two 17-point lines begin at left $x$ and baselines $b$ and $b+20$.

| Case | Pages | $x$ | $b$ | Nominal top | Acceptable top grid |
| --- | --- | ---: | ---: | ---: | ---: |
| y404 | 1–3 | 174 | 404 | 390.4 | 313–325 |
| y424 | 4–6 | 174 | 424 | 410.4 | 329–341 |
| y444 | 7–9 | 174 | 444 | 430.4 | 345–357 |
| y464 | 10–12 | 174 | 464 | 450.4 | 362–374 |
| offset | 13–15 | 72 | 424 | 410.4 | 329–341 |

Preserve the [inset windows](../WP-0125/layout125.py) in every other respect. In order, Cedar, Maple and Pine begin with orders 701, 701 and 704 at left 48 and baselines 96, 126 and 96. Cedar 702 and Pine 705 stay at $(174,604)$. Heading and footer remain at $(48,56)$ and $(48,696)$. Each order spans two lines 20 points apart.

Five different Maple content streams and two fixed flanks give seven distinct streams. Each ordered triplet differs from the 18 archived windows in WP-0118, 0119, 0122, 0124 and 0125. The [tests](layout126_test.py) compare complete streams, including byte equality of Cedar and Pine with both previous inset windows. Rendering is a separate check. Shared pages need not produce equal decoded histories.

## Why stale placement is detectable

Keep [WP-0118 registration](../WP-0118/layout118.py) and the [strict reader](../WP-0086/headings.py) unchanged. A line of size $s$ and summed advance $a$ in thousandths of an em has nominal rectangle

$$[x,\ b-0.8s,\ x+sa/1000,\ b+0.2s].$$

The 90 printed lines have combined nominal extents $[48,38.4,631.334,699.4]$ points. No line rectangles overlap on a page. These bounds estimate space from font metrics without measuring ink. Enclose both lines of an order and check each part too when split. Require exact ordered text, unique complete groups, valid boxes with increasing tops, at least half nominal height and absolute left, top, right, bottom errors at most 8, 8, 17, 8 points respectively.

An integer grid edge $q$ from 0 through 999 projects to $P_d(q)=\operatorname{round}(dq/999,3)$ for dimension $d$ in points. The table keeps tops with $|P_{1224}(q)-(b-13.6)|\le8$. A top fitting two target baselines would put them at most 16 points apart by the triangle inequality. Adjacent challenges differ by 20. For example, grid 335 projects to 410.450 points and fits y424 but misses y404 by 20.050 points.

**The offset control defeats a top-only check.** It shares y424's entire vertical interval while moving left by 102 points. The left bands at 174 and 72 are 210–229 and 81–100 respectively. A stale column fails. Changing the left can also break the 34-ID suffix match before the comma, but no eligibility outcome follows from the printed coordinate alone.

**The first decimal cannot certify the full box.** For y424 the bottom target is 447.4 points. After LF and top 335, bottom 365 gives 447.207 and passes. Bottom 375 gives 459.459 and fails while every word and the first three edges stay the same. Both are constructed strict reads. A second block opener before finishing the first header instead fails parsing.

## Deciding the comparison

Count four challenges per rule, 12 page appearances, 24 order occurrences including each copy of 701, and 72 lines. Report offset and the historical WP-0118 moved control separately, each with six orders in three pages. Keep abstentions and missing opportunities. Failed pages earn zero orders and lines. A passing window requires all pages, duplicate retention, normal stop and no loop.

Keep I as the baseline and A as reference. A rescue requires matched, distinct supported LF and horizontal actions and a passing L page that I loses. Identify whether it is the fork page. A single example refutes absence of rescue here. A valid LF on a page I also passes cannot demonstrate a gain. Check whether the frozen [prediction P](../WP-0125/predict.md) actually chooses the better window before grading. Advance only on complete paired evidence with a challenge page gained and no passing I page or window lost anywhere. No population or speed claim follows.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/layout126_test.py`. Predecessors and historical evidence are pinned at `01c127ff1201e435889f7dc8862df8a973b864a6`. The previous layout originated at `466111ea7d153496a8dbe1cb45bbfc218d4b1e38`, with PDF and truth at `7fdde92d9f31966281f469ac055f8bc04a79f6de`. The coordinator binds rendered inputs and any live release.
