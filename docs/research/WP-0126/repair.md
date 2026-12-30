# Is one abandoned header enough to explain each failed page?

**Yes, on the completed L strings.** Removing either duplicate opening restores every failed Maple page under the unchanged reader and registration checks. Replacing only the line feed (LF) with two spaces restores none. Immediate horizontal selection I already passed those pages without a text edit. The experiment's [official grades](../../coordination/WP-0126/results.json) stand.

## A controlled change to one string

The [WP-0125 diagnostic](../WP-0125/causal125.py) altered two failed pages. Here [variants](repair126.py) sees the entire three-page L return before grading. It receives no truth, case name, competing output or pass bit. Require exactly one excess `<BLOCK>` over `<FORK>` and exactly one line beginning with

    Hₓ LF Hₓ T

where juxtaposition denotes concatenation. Both copies of $H_x$ are the literal opener `<BLOCK>text[`, the same canonical decimal left coordinate $x$ and a comma. $T$ starts with a space, three decimal coordinates separated by comma-space, then `]<FORK>`. Require all pages to parse strictly after dropping the first opener and LF. Otherwise leave the whole return unchanged. Compare three edits in memory.

* **R** drops the first opener and LF, leaving $H_x T$.
* **K** drops only the second opener, leaving $H_x$ followed by LF and $T$.
* **W** replaces only LF with two spaces between the openers.

The [strict reader](../WP-0086/headings.py) requires one complete header per block marker. R and K give the same coordinates and payload because whitespace after the comma is legal. W retains the unmatched marker, so its counts still fail. For example, [y404 L](evidence/output-0.json) repeats `<BLOCK>text[214,` before ` 317, 764, 352]<FORK>`. K preserves the line feed and registers. This establishes a repair on a fixed string. It does not establish what the model would have emitted if prevented from restarting.

## Acceptance and coordinate error answer different questions

Each cell counts passing pages / credited orders / complete windows. A failed page loses both orders. Require exact reading, all groups registered, duplicate 701 retained on both pages, normal stop and no loop. For edited copies, stop and loop checks refer to the original L token path. No edited string receives official credit.

| Sample | Denominator | L and W each | R and K each | I and reference A each |
| --- | --- | --- | --- | --- |
| Four challenges | 12 / 24 / 4 | 8 / 16 / 0 | 12 / 24 / 4 | 12 / 24 / 4 |
| Offset | 3 / 6 / 1 | 3 / 6 / 1 | 3 / 6 / 1 | 3 / 6 / 1 |
| Prior | 3 / 6 / 1 | 2 / 4 / 0 | 3 / 6 / 1 | 3 / 6 / 1 |

Only five Maple pages changed under R. Offset stayed intact. The earlier two-copy syntax failure leaves no scoreable original L box on those pages. For the four challenge Maple 703 boxes below, report absolute errors in **left, top, right, bottom** order, in PDF points.

| Case | R or K | I | A |
| --- | --- | --- | --- |
| y404 | 4.342, 2.004, 1.747, 3.879 | 4.342, 2.004, 2.539, 2.654 | 4.342, 2.004, 2.539, 3.879 |
| y424 | 4.342, 2.400, 1.747, 3.483 | 4.342, 3.625, 2.539, 3.483 | 4.342, 2.400, 2.539, 3.483 |
| y444 | 4.342, 1.571, 1.747, 4.312 | 4.342, 2.796, 2.539, 3.086 | 4.342, 1.571, 2.539, 4.312 |
| y464 | 4.342, 1.968, 1.747, 2.690 | 4.342, 1.968, 2.539, 2.690 | 4.342, 0.742, 2.539, 3.915 |

For grid edge $q$, page dimension $d$ and nominal edge $r$, error is $|\operatorname{round}(qd/999,3)-r|$. The [reference](layout.md) at baseline $y$ is $(174,y-13.6,603.947,y+23.4)$ and dimensions are $(792,1224,792,1224)$. At y404 the repaired right edge projects to 605.694, missing by 1.747. All four limits (8, 8, 17, 8) are met. Across 16 equally weighted challenge edges, R averages 2.9164 points and I and A each 3.1144. R improves six edges versus I, ties eight and worsens two bottoms. Against A it improves five, ties ten and worsens one. These differences are descriptive on four related pages with a shared right-edge change.

## Boundaries and decision

The check abstains on mismatched lefts, a triple opening or two separate duplicates. A unique matching duplicate is still insufficient to certify correctness. Change y404's top from 317 to 287 on a copy. Deletion restores valid syntax but fails registration. A single such failure in the unmodified sample would refute the observed sufficiency claim.

Keep I. On the challenges I needed four prompt passes and 1,512 token forwards. L required four and 1,536 before any string processing. No timing comparison follows. The smallest contrary observation would be a new independently graded window where this fixed repair on L gains a page that I loses, preserving every other passing page. Retain failures and abstentions. That would motivate a separate prospective comparison. A repaired string cannot count as a native LF rescue.

Reproduce with `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/repair126.py`. The [outputs](evidence/), [page scorer](../WP-0118/grade118.py), [registration](../WP-0118/layout118.py) and predecessor are pinned at `43426695815a8232cf23ccd8bb7859faad010517`. The script checks the original slot digests, reproduces all 54 original page grades and writes nothing.
