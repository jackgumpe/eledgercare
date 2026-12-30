# Can a retained newline help on a new layout?

[Retry and horizontal spacing](../WP-0121/findings.md) returned identical IDs on four earlier windows. On the two recovered pages, a trial newline prompted an immediate restart. Could the model instead finish a well-placed box after a newline? Compare byte-enabled retry F and horizontal H against unchanged A. Keep the [older shifted page](../WP-0118/layout.md) separate.

## Four fixed three-page windows

[material()](layout122.py) returns a twelve-page PDF and twelve truth rows. Page numbers start at one. Coordinates are PDF points from the upper left on 792 by 1224 pages. Only placement changes from the [paired fixture](../WP-0119/layout.md). Each row of the table describes Cedar, Maple and Pine in that order.

| Case | Pages | Following order left on all three pages | Following first baselines |
| --- | --- | ---: | --- |
| `near` | 1–3 | 48 | 276, 276, 276 |
| `far` | 4–6 | 48 | 276, 576, 276 |
| `inset_near` | 7–9 | 108 | 276, 276, 276 |
| `inset_far` | 10–12 | 108 | 276, 576, 276 |

Heading and footer baselines are 56 and 696. Both begin at 48, as does each first order. First orders 701, 701 and 704 begin at baselines 96, 126 and 96. Following orders are 702, 703 and 705. Each order occupies two lines 20 points apart. Text, font sizes and faces are unchanged. The stagger aims to distinguish the first two headers before their identical 701 payload. The nearest Maple gap between the last 701 and first 703 baselines is 130 points, reducing the risk of the [earlier merger](../WP-0118/findings.md). A merger still counts as a placement failure.

Moving both lines of each following order right by 60 points changes the left coordinate just before the comma, while preserving the common left across pages. Moving Maple alone down 300 points makes a copied top decisively wrong. This separates a change to the printed left from a change to the correct next field. The two factors can still interact in the decoder.

## Why the conflict might survive

Let `j` be the decision after Maple's first comma and `k` the corresponding earlier Cedar decision, counting generated IDs `x` from zero. Under the [original guards](../WP-0118/policy.md), if `34 ≤ k < j`, `j−k ≤ 990` and `x[k−34:k] = x[j−34:j]`, the earlier successor `x[k]` is banned. Identical 701 words and the common following left give the suffix an opportunity to repeat. A one-ID difference anywhere in it breaks this match. Even a banned space still needs an impossible native alternative for intervention.

## Placement and interpretation

Use [layout118.assess](../WP-0118/layout118.py) unchanged. Check `ok` and the individual row measurements. The historical `following_band` labels remain centered on the old fixture and read `other` for correctly registered new rows. At baseline `b`, nominal top is `b−0.8×17` points. A grid integer `t` projects to `round(1224t/999,3)`. Applying the inclusive eight-point limit gives 208–220 for near and 453–465 for far. For example, 214 projects to 262.198 points, near the 262.4 target and over 300 points from 562.4. A syntactically valid copied top can fail registration while every word survives.

Record all four windows per arm, including absent conflicts, abstentions, failed pages and incomplete runs. The denominator is 12 pages, 24 order occurrences and 72 printed lines per arm. There are only eight distinct page streams. Retain both 701 occurrences. Use the original strict reader, page credit, loop and stop checks. For a direct contrast verify matching F and H histories and scores through the fork. A retained newline in a passing box shows viability. A passing F request that keeps this newline while H loses that page is stronger evidence for waiting. Report the reverse losses too. A discarded newline earns no such credit. Zero retained successes in four windows leaves the benefit unobserved. No replacement windows or population inference.

Run `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0122/layout122_test.py -v` at repository root. Historical inputs at `d55bb7d31355bbaf30fc84ddf908631a04da29fd`. The tests inspect PDF commands and constructed spans in memory.
