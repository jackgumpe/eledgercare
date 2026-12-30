# Does waiting preserve a useful newline?

In [WP-0123](../WP-0123/findings.md) waiting for a restart and then trying horizontal spacing recovered two near placements. A different rule recovered the two far placements. A new question is whether **one** watch and retry rule G preserves any well-placed page that immediate horizontal selection I loses. Compare on the same first eligible histories and keep A as the reference. A legal newline followed by a decimal coordinate can finish a valid box. A restart can instead leave the first box unfinished.

## Five windows and one change of column

[material()](layout124.py) returns PDF bytes and fifteen truth rows. Each three-page prompt contains Cedar, Maple and Pine in that order. All coordinates below are points from the upper left on a 792 by 1,224 page. The entries give the left and first baseline $(x,b)$ of the **following** order. Page numbers start at one.

| Case | Pages | Cedar 702 | Maple 703 | Pine 705 |
| --- | --- | --- | --- | --- |
| near | 1–3 | 72, 256 | 72, 256 | 72, 256 |
| far | 4–6 | 72, 256 | 72, 516 | 72, 256 |
| inset_near | 7–9 | 132, 316 | 132, 316 | 132, 316 |
| inset_far | 10–12 | 132, 316 | 132, 596 | 132, 316 |
| offset | 13–15 | 72, 256 | 132, 516 | 72, 256 |

The [WP-0122 recipe](../WP-0122/layout122.py) used lefts 48 and 108, common baseline 276 and far Maple baseline 576. Keep its heading at $(48,56)$, footer at $(48,696)$ and first orders 701, 701, 704 at left 48 with respective baselines 96, 126, 96. Both lines of an order use the same left with baselines 20 points apart. The unchanged [writer](../WP-0113/fixture113.py) prints 22-point bold headings and 17-point body text in Helvetica. Its text command uses PDF ordinate $1224-b$.

Near to far moves only Maple 703 down 260 points. The inset pair moves it down 280. Far to offset moves it right 60 without changing its baseline. Comparing near with inset_near changes both axes, so that comparison cannot isolate a column effect. Equal text commands on pages 1/4/13, 3/6/15, 7/10 and 9/12 leave four distinct flanking pages. All five Maple streams differ, giving nine distinct page streams. Each new following left differs from both old lefts, so no entire stream can equal a WP-0122 stream. Check the commands directly. Raster identity is a separate check.

Identical 701 text and a common next left invite a repeated suffix before the next top coordinate. Under the [original repeat guard](../WP-0118/policy.md), a matching 34-ID suffix within the active history can exclude the earlier successor. Changing the printed left on offset could break that suffix. It cannot certify a changed token, a protected transition or an absent intervention. Those require observed histories and guard records.

## Why stale placement fails even with exact text

Use [WP-0118 registration](../WP-0118/layout118.py) unchanged, with the [strict reader](../WP-0086/headings.py). The nominal rectangle of a line of size $s$ and total glyph advance $a$ in thousandths of an em is

$$[x,\ b-0.8s,\ x+sa/1000,\ b+0.2s].$$

The two-line order uses the envelope of its lines. The 90 printed lines occupy a combined nominal extent of $[48,38.4,589.334,699.4]$ points. The narrowest interline baseline step is 20 points between 17-point lines, leaving 3 points between those rectangles. These are font advances and nominal heights, without an ink measurement.

Each grid edge $q$ is an integer from 0 to 999. The reader projects it to $P_d(q)=\operatorname{round}(dq/999,3)$ points for dimension $d=792$ horizontally or $1224$ vertically. A combined following box targets left $x$ and top $b-13.6$. Both have inclusive error limit 8 points. The intervals below follow by keeping grid values with absolute rounded error at most 8.

| Edge | Target in points | Grid integers |
| --- | ---: | ---: |
| Left | 72 | 81–100 |
| Left | 132 | 157–176 |
| Top | 242.4 | 192–204 |
| Top | 302.4 | 241–253 |
| Top | 502.4 | 404–416 |
| Top | 582.4 | 469–481 |

Different positions in this plan differ by at least 60 points on some left or top coordinate. Two valid observations for those targets cannot share that coordinate, since the triangle inequality would bound their target separation by 16. For example, a copied top 198 projects to 242.595 and passes near, but misses far by 259.805 points. A top of 410 projects to 502.342 and fits both far and offset. A left of 91 projects to 72.144 and fails offset alone in that pair. Thus a top-only check misses a stale column. Small errors can still pass, including a shift of one grid step near the center of a band.

Require the full `assess(row, spans)["ok"]`. The historical `following_band` diagnostic reads `other` on these correct placements. Check exact text, increasing tops, complete unique groups, bounded boxes, all four edge limits (8, 8, 17, 8 points), and at least half nominal height. A split order must pass both line checks and the envelope check. A single merged box for both orders loses registration even with exact words.

## What would decide the comparison?

Per rule keep five fresh windows, fifteen pages, thirty order occurrences including both 701s in each window, and ninety printed lines. Report the older WP-0118 moved window separately. Preserve failed, missing, untouched and abstaining cases. A failed page earns zero page and order credit, and its window fails. Compare the same page occurrences across rules, including losses versus A. A shared stream can have a different decoding history in another prompt.

A passing G page that retains a valid newline through its coordinate while I loses that page at a matched fork supports waiting there. Any G loss on a passing A or I page refutes preservation on this set. Identical final outputs with extra discarded passes for G favor testing I for time. Without a retained valid newline the benefit of waiting remains unresolved. Count prompt passes and discarded token forwards separately. Neither these counts nor the constructed controls measure speed or general accuracy.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0124/layout124_test.py` from the repository root. The suite checks all 90 PDF commands, stream equality classes, the six grid intervals, both order groupings, valid newline and space continuations, malformed restarts and stale copies. All predecessor links refer to the versions at `19d06e1346b28462936988fc0d0ef42499bf46a2`. The layout recipe originated at `1b6b93c02f8c9c66644f3b439f3af261460a9f3c` and registration at `7d4e2daebef111cb9d1a3f3a47525370a3287a44`. The coordinator binds rendered inputs and any supervised run separately.
