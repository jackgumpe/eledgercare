# Three pages recovered. A later page failed.

**The one-call experiment failed its full recovery criterion.** Allowing one space at each of three measured decisions restored pages 67, 124 and 184. Page 186 then acquired a doubled comma and failed the unchanged strict reader. The net gain was 44 usable orders. Repeating the three exceptions at known positions would leave a real error.

The [previous experiment](../WP-0114/findings.md) established that Stock's highest-scoring token was a space at each broken header. It could not say how a changed history would unfold. This run let the native decoder continue to its own stop in all four windows. The input population was deliberately selected for the existing failures, with one unaffected control. The results describe these twelve synthetic pages only.

## What became usable?

| Frozen endpoint | Archived Stock | One-call experiment |
| --- | ---: | ---: |
| Strictly accepted pages | 9 / 12 | 11 / 12 |
| Ordered printed lines | 414 / 552 | 506 / 552 |
| Matched order occurrences | 198 / 264 | 242 / 264 |
| Missing orders under strict scoring | 66 | 22 |
| Extra orders | 0 | 0 |
| Occurrences from eight legitimate duplicate pairs | 10 / 16 | 15 / 16 |
| Rejected pages | 67, 124, 184 | 186 |

Each failed page costs its full 22 orders, even if their words remain in the raw fields. **All 288 field payloads in each arm matched their printed groups in order**, including the eight pairs. The change was in whether the surrounding markup was readable. All four windows ended normally. Neither arm showed an excess repeated sentence or three consecutive identical token runs of periods 1 through 64. Those tests cannot rule out every possible loop. See the [scoring rules](scoring.md) and [full paired record](../../coordination/WP-0115/recovery.json).

## The space fixed the immediate defect

The control pages 4–6 were untouched. The complete serialized window matched its archive, including all 2,881 IDs. On the three other windows, every pre-intervention ID and every entry of the pre-guard score vector matched [WP-0114](../WP-0114/evidence/). The decoder selected space 223 when it became eligible. The native function was already restored when that one call ran with a temporary exception. All later calls used the usual empty set.

| Page | Old choice → new choice | Previous row top excluded at the next step | Top chosen | Chosen minus excluded score |
| ---: | --- | ---: | ---: | ---: |
| 67 | comma → space | 434 | 475 | +19.0 |
| 124 | poly → space | 638 | 679 | +21.25 |
| 184 | poly → space | 842 | 883 | +28.1875 |

Coordinates use the decoder’s 0–999 grid. Gaps are raw logit units. At all three following decisions the new coordinate was already the best choice under the page rule alone. Restoring the repetition mask excluded the old coordinate without changing the winner. This distinction matters for the later failure. All 21 saved vectors, each containing 129,280 binary32 values, passed byte-level mask and greedy-choice checks. See [decision records](../../coordination/WP-0115/summary.json) and [protocol](../../coordination/WP-0115/plan.md).

## Why the problem reappeared two pages later

The ban applies across page boundaries. With $x$ the generated IDs in one window, let $x_{a:b}$ exclude the right endpoint. At zero-based position $j$ the native rule blocks

$$
B_j=\{x_i \mid \max(0,j-1024)+34\le i<j,\ x_{i-34:i}=x_{j-34:j}\}.
$$

Appending any member would repeat a complete 35-ID sequence in the retained history. On the three registered exceptions, only space was removed from $B_j$. The [native function replay](../../coordination/WP-0115/pairs.py) covered 11,566 Stock and 11,549 experimental calls including stops. There were four and nine matching decisions before exemptions. The nine comprise the unchanged control collision, three exempt spaces, three next coordinates and two new cross-page matches.

- **Page 186.** Order 701 closes the order list on page 185 and starts it on page 186. The first copy precedes a footer. The second precedes order 702. Stock's following boxes began at different horizontal coordinates, 58 and 56. In the changed history both began at 56. The 27 content IDs plus seven markup IDs now fill an identical 34-ID suffix ending in a comma. The space at index 1909 became forbidden at 1995. A second comma yielded `text[56,, 107, 624, 140]`. In an offline copy of this fixed history, reverting just the footer coordinate at 1907 from 56 to 58 cleared this ban. That checks the mask alone.
- **Page 69.** The two copies of order 466 precede boxes now starting at 57. Its payload uses 26 IDs. The 34-ID match includes the separating space, so the excluded continuation at 1996 was the footer top 964. The emitted 107 was valid. The shorter payload moved the risk to a different field.

These cases explain why a list of previously observed positions is fragile. See the [independent token count](conflicts.md) and the [eight repeat pairs](../../coordination/WP-0115/pairs.json).

### Did the ban actually change the page 186 winner?

We cannot tell from this capture. The first 71 IDs of page 186 agree across runs, but their histories first diverged on page 184 at index 864. The full model inputs at 1995 and Stock's 2003 therefore differ. No logits were recorded for the later choice.

At 1995 the page rule leaves the scores alone. Assuming finite logits and the native greedy tie rule, comma 14 led all survivors. Restoring only space would change the winner exactly if $s_{223}>s_{14}$. A tie favors the lower ID. For example, a comma score of 4 and a space score of either 9 or 3 produce the observed comma when space is masked, with all other scores zero. Only the first pair changes the winner when space returns. These numbers illustrate the [identification limit](causality.md).

## Layout changed even on accepted pages

Of the eight pages accepted in both arms, the control contributed 72 unchanged boxes. On the five later paired pages (68, 69, 125, 126 and 185), **116 of 120 boxes moved**. For each corresponding box take the maximum absolute displacement of its four edges after projection to PDF points. The median was 1.225 points and the largest 3.171. The page 125 title changed from level 2 to level 1. The reader intentionally ignores heading levels and the fixture does not label a correct hierarchy.

All 506 accepted line origins lay inside their respective boxes. That check says nothing about full glyph coverage. The four pages changing acceptance lack valid pairs. The [secondary geometry check](../../coordination/WP-0115/geometry.json) and [layout analysis](layout.md) document these limits. The box comparison was prompted by inspecting the return and did not change the pass rule.

## Smallest next experiment

Replay only the three-page window 184–186 with the identical single exception on 184. Preserve the full prefix through index 1994 and require the same native masks, stop and output. Record the untouched logits at 1995. A positive space-minus-comma gap establishes local displacement. A zero or negative gap refutes it. Any mismatch leaves the question unresolved. Neither result proves that allowing another space recovers a full page. Do not add a fourth exception in this test.

The [recovery gate](../../coordination/WP-0115/plan.md) remains failed. The three general design proposals, further inference, full 192-page evaluation and performance comparisons remain pending. No production change was made. [Evidence and reproduction](../../coordination/WP-0115/verification.md).
