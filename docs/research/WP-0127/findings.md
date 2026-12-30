# Did immediate horizontal spacing recover the full register?

**Yes, for the frozen synthetic register.** Both engines with I returned all 444 order occurrences on their correct pages. All 192 pages passed the strict reader with no word edits. Eleven produced the same raw output as Stock in every window and reduced mean elapsed time by **33.19%**. Keep I and use Eleven with I as the speed reference on this workstation. Stock with I remains the reference for output comparisons and offers more memory for other work.

[Plan](../../coordination/WP-0127/plan.md) · [Full recount](../../coordination/WP-0127/summary.json) · [Raw evidence](evidence/) · [Origin check](../../coordination/WP-0127/origins.json)

## Which pages changed?

The [historical failure](../WP-0113/findings.md) lost three pages when a repetition guard excluded a needed space while generating a box. Even after [an earlier attempted recovery](../WP-0115/findings.md), page 186 failed. This time all four dense three-page windows stopped normally. All 12 pages, 552 lines and 264 order occurrences matched in order. All 16 occurrences in the dense duplicate pairs were retained. No page rejection, short token loop or raw repeat. The control stayed byte-identical.

The [unchanged immediate policy](../WP-0124/immediate.md) operated at every window with the [register binding](spacing.md). The worker recorded the ordinary legal choice and the actual issued ID on the same prefix. The raw first full pass differed from the WP-0113 diagnostic in exactly three of 64 windows. Positions are zero-based within the window, before the new token is appended.

| Pages | Position | Ordinary ID → issued ID | Result |
| --- | ---: | --- | --- |
| 4–6 | 236 | 17508 → 17508 | Control identical |
| 67–69 | 447 | 14 → 262 | Double comma avoided |
| 124–126 | 656 | 59799 → 262 | Orphan header avoided |
| 184–186 | 864 | 59799 → 262 | Recovered page 184 and kept 186 |

ID 262 spells two horizontal spaces. Only [window 23](evidence/scores-D-22.json) needed the special horizontal choice to displace the first legal continuation, a line feed (ID 201). In [window 42](evidence/scores-D-41.json) and [window 62](evidence/scores-D-61.json) the underlying first-choice policy also selected 262. The three cases therefore do not show three separate benefits for the special rule. No output was repaired, relabeled or rerun to improve the score. Decisions after the change have different histories. The ordinary scores on those histories do not reconstruct an unmodified continuation.

| Strict score | Original Stock without I | Stock and Eleven with I |
| --- | ---: | ---: |
| Literal pages after reader whitespace folding | 189 / 192 | 192 / 192 |
| Orders on their correct page | 378 / 444 | 444 / 444 |
| Repeated appearances | 24 / 30 | 30 / 30 |
| Missing / extra | 66 / 0 | 0 / 0 |
| Word edits charged | 1,571 / 9,680 | 0 / 9,680 |

The register has 429 distinct order numbers. Fifteen numbers appear twice. Each occurrence counts on its own page, including repeated orders on the same page. All 30 appearances across the repeated IDs were retained. The older loss charged entire rejected pages. All words had been present inside fields in that earlier diagnostic. This is a recovery of usable pages. It provides no evidence that the model learned new characters.

## Did the boxes stay fixed?

**No.** After seeing the dense result I added a [secondary origin check](../../coordination/WP-0127/origins.py) following [WP-0115](../WP-0115/layout.md). It changes no gate. Use the strict parser and its box coordinates in PDF points. Match only exact ordered block text within a source page. The register groups title and closing lines separately, with one or two printed lines per order. For each printed line start $(x,y)$ test $l\le x\le r$ and $t\le y\le b$ for its block's left, right, top and bottom edges. For each matched old and new box take the largest absolute difference among its four edges.

All 1,116 baseline starts were inside the corresponding 828 boxes with I. The historical accepted subset covered 978 starts in 756 boxes. Among 756 paired boxes, 101 changed on pages 68, 69, 125, 126, 185 and 186. Median maximum movement among changed boxes was 1.225 points and the largest was 2.378 points. The 72 newly usable boxes on the three recovered pages have no valid original pair. An edge can cut through the last word without excluding the line start. These checks cannot establish complete glyph coverage or correct field attribution in general.

## How much time did Eleven save?

One Linux RTX 5070 Ti, one preloaded checkpoint, identical three-page inputs and the same spacing policy for both engines. The [clock](../../coordination/WP-0127/plan.md) includes rendering, generation, observation, raw publication, per-document setup and retirement, and the join. It excludes initial model load, admission, between-pass reset and the separate strict parser and grading. It does not measure application latency.

| Pass in order | Seconds for 192 pages | Torch peak reserve MiB | Peak sampled process MiB |
| --- | ---: | ---: | ---: |
| Stock 1 | 1,286.211 | 7,122 | 7,484 |
| Eleven 1 | 860.291 | 11,822 | 12,184 |
| Eleven 2 | 860.044 | 11,824 | 12,186 |
| Stock 2 | 1,288.847 | 7,120 | 7,482 |

Both engines produced the same 64 serialized outputs and joined document on every pass. Each pass issued 24,547 tokens, including 11,544 on dense pages. This gives 73,641 matching token positions over the three nonreference passes. The [replay](replay127.py) checked 260 outputs including the four dense trials, 35 events and no short loops. These are repeated observations of one input. The joined SHA-256 is `90ee15e461b34d66e89461a775233cc52dfd044e60ac6d784b92668dc4c29615`.

Stock averaged 1,287.529 s, Eleven 860.167 s. Dividing the respective means by 192 gives 6.706 s and 4.480 s per page, or 8.95 and 13.39 pages per minute. The paired savings of 425.920 and 428.803 s are both positive. Their average, 427.362 s, exceeds the larger within-engine spread of 2.636 s. This meets the predeclared descriptive faster rule. The ratio of means is 1.497. The time reduction is 33.19%. Dense window sums averaged 587.338 versus 388.602 s. The average of the two rank-61 window times was 143.569 versus 96.676 s. Both dense groups and ordinary windows remain relevant.

The 4,620 MiB expert copies are included in Eleven's peaks. It left 464 MiB under the 12 GiB allocator cap. The worst Stock pass here left 5,166 MiB. WP-0113, used separately for [architecture planning](../WP-0128/README.md), had a Stock peak 2 MiB lower. Process samples include other allocations and can miss transients. The experiment compares engines with I. It cannot isolate the cost of I by comparing today's times to the older runs.

## What can move forward?

Close this register regression. Keep the exact I path as the baseline for the next architectural comparison. A redesign now needs to improve measured time at comparable quality, recover harder held-out examples or demonstrate a concrete resource advantage. The 192 synthetic pages come from a known generator. They do not establish deployment quality, multilingual accuracy, arbitrary layout handling or a population speed guarantee.

To reproduce from the repository root with standard-library CPython 3.12 and no device, run

```sh
sha256sum --check --quiet docs/coordination/WP-0127/offline-inputs.sha256
python3 -I -B docs/research/WP-0127/spacing127_test.py
python3 -I -B docs/research/WP-0127/grade127_test.py
python3 -I -B docs/research/WP-0127/check127.py
python3 -I -B docs/research/WP-0127/recount127.py | cmp - docs/coordination/WP-0127/summary.json
python3 -I -B docs/coordination/WP-0127/origins.py | cmp - docs/coordination/WP-0127/origins.json
```

The live source is `f562e01dd5bff665c62987b2230991ecadc3c451`, the one-use release `4c590e448ed59227f3213ed1458547d4a40e44c2` and the evidence commit `e1469e17db749419b281d0ba459b16d5dc7d0875`. Installed tokenizer replay and independent review are separate from the standard library reconstruction.
