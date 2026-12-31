# When does learning the word boundary beat reading the whole line?

**Keep the original WP-0131 reader with a learned separator as the accuracy candidate. Keep the geometry-trained whole-line reader as the speed candidate.** The separator without the extra contact input led automatic methods on exact order IDs. The fixed-geometry reader tied the original on those crops. On the held-out face every method failed, even with the true word boxes. Before investing in a more elaborate selector, test whether mixed-font training can preserve both labels and numbers.

[Open the offline comparison](reader.html) by saving the HTML locally and opening it in a browser. Start on page 97. Change the word boundaries from learned with contact to learned without it. The same printed 811 survives both cuts, but one path breaks Order into two words.

## What the comparison measures

The original small CPU reader previously read 7/444 IDs in context and 444/444 on reference tight cuts on a familiar register. [WP-0132](../WP-0132/findings.md) found two promising gap rules, with no exact ID boxes under compression. We changed the synthetic population and ran the actual reader. The counts across packets are not paired gains.

The [frozen design, objectives, worked examples and decision criteria](../../coordination/WP-0133/plan.md) apply in full at [the pre-fit revision](https://github.com/jackgumpe/eledgercare/commit/1070fa27658bc89af6c418f3d76a762e1157eec5). For this report original means the 87,088-parameter research reader, separate from Baidu. Fixed and varied start from its identical weights. Each sees the same 2,048 sentences in the same order for five epochs. Varied alters spacing, size, offset, margins and resampling for half the examples. The learned separator gets additional word geometry supervision. It classifies transitions between occupied columns and returns tight words. The contact version also sees whether neighboring ink shares a row. Dual compares whole transcripts of local and global gap partitions. See [paths](paths.md), [boundary training](boundary.md) and [score definitions](score.md).

There are 576 logical pages of four known lines each, 1,152 ID occurrences and 1,152 negatives. Order must be followed by a separate token of exactly three ASCII digits. The initial profile requires Order first. The moved profile looks for a unique match anywhere. No correction or second chance. Every missed, wrong or rejected ID fails. An exact page requires every line right, including negatives. The 144 pages containing only negatives account for 144 exact pages in **every** arm. No arm returned an ID on a negative, explicitly abstained or exceeded its crop cap. These easy negatives give little assurance about harder decoys. The experiment uses 19 distinct positive values repeated across conditions, one training seed, two rendered faces, three code permutations and four templates. Counts describe those particular synthetic inputs.

## Reading results

| Reader and input | Correct / 1,152 | Wrong value | Missed | Exact pages / 576 | Loaded ms/page |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, whole line | 0 | 0 | 1,152 | 144 | 4.33 |
| Fixed, whole line | 50 | 1 | 1,101 | 162 | 4.42 |
| Varied, whole line | 423 | 39 | 690 | 274 | 4.51 |
| Original, dual gaps | 192 | 0 | 960 | 216 | 15.66 |
| Original, local plus deterministic contact | 340 | 0 | 812 | 260 | 18.27 |
| Original, learned | **513** | 0 | 639 | **329** | 21.00 |
| Fixed, learned | **513** | 0 | 639 | **329** | 20.34 |
| Original, learned plus contact | 403 | 0 | 749 | 288 | 19.77 |
| Varied, learned | 0 | 0 | 1,152 | 144 | 21.14 |
| Original, reference tight | 576 | 0 | 576 | 360 | — |
| Varied, reference tight | 0 | 0 | 1,152 | 144 | — |
| Varied, reference full height | 552 | 24 | 576 | 336 | — |

The reference methods use annotated word intervals and cannot win the automatic comparison. All 30 combinations are in [results.json](results.json). The deterministic local, global, relative-height and dual paths each delivered the same count of 192 with the original reader. Dual failed the narrow- and zero-gap cases. Learned cuts with the same reader gained 321 correct IDs and 113 pages relative to dual, at about 5.34 more milliseconds per page. They meet the prespecified criterion for further research. Favor the original over the tied fixed adaptation for this path because it needs no additional reader fit.

Relative to the fixed whole-line reader, varied gained 373, lost zero, retained 50 correct and missed credit in both on 729. Wrong returns increased from one to 39. Two of the 39 equal a different number on the same line. The coincidence does not establish which pixels produced the return. Relative to original plus learned, varied line gained 26 and lost 116, with 397 correct in both. The union would cover at most 539 through choosing one of their field decisions per line. That ceiling needs an oracle unless a selector can distinguish the exclusive wins. A 4.66× time ratio in favor of whole lines does not cover the 90-ID and 55-page deficits under the frozen rule.

[Loaded times](timing.json) are median elapsed milliseconds per four-line page over three serial passes on 12 preselected pages, after warm-up, including actual preprocessing, proposals, decoding and parsing. Original plus learned ranged from 20.09 to 21.03 and varied line from 4.40 to 4.64. No line finding, setup, rendering, persistence or GPU work. The same deterministic helper computes all four geometric proposals. These are CPU measurements, with no assurance about capacity on a 16 GB card.

## Why the results change with geometry

Each row below has 192 true appearances, half on each face. Each cell gives fixed → varied correct counts. The bracketed values are paired gains and losses. The original reader matches fixed on each of the three partition columns in these cells.

| Digit height, gap in pixels | Line | Dual | Learned | Learned + contact |
| --- | ---: | ---: | ---: | ---: |
| 30, 20 | 2 → 85 (+83/−0) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) |
| 30, 7 | 0 → 79 (+79/−0) | 0 → 0 (0/0) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) |
| 30, 0 | 0 → 50 (+50/−0) | 0 → 0 (0/0) | 52 → 0 (+0/−52) | 4 → 0 (+0/−4) |
| 36, 20 | 48 → 96 (+48/−0) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) |
| 36, 7 | 0 → 96 (+96/−0) | 0 → 4 (+4/−0) | 96 → 0 (+0/−96) | 96 → 0 (+0/−96) |
| 36, 0 | 0 → 17 (+17/−0) | 0 → 0 (0/0) | 77 → 0 (+0/−77) | 15 → 0 (+0/−15) |

For input P, write Δ(P) = (varied correct − fixed correct)/1,152. Then D(P) = Δ(line) − Δ(P) equals 561/1,152 for dual, 886/1,152 for learned and 776/1,152 for learned plus contact. For learned, the numerator is 373 − (0 − 513) = 886. The positive interaction includes a collapse on tight crops. It cannot be read as 886 new successes on lines. No complete reference transcript was infeasible for the whole-line frame budget.

On the initial 576 targets original plus learned read 232, versus 205 for varied line. On the moved 576 targets the counts were 281 and 218. Forcing the initial rule on moved lines gave zero correct in every combination. This control exposes position sensitivity of the parser. The moved comparison changes both layout and grammar.

## The label is part of the field

The [post-hoc check](diagnose133.py) counts the literal tokens Order and the target digits anywhere in a transcript, separately from the field rule. It also checks whether the predicted partition recovers both tight boxes. These diagnostics use the same public traces with no retraining.

- **Unseen face.** On Times-Roman all 30 combinations returned zero correct IDs out of 576. Original on true tight words emitted the exact target token 156 times but never emitted Order as a separate word. On Helvetica-Bold the same reader and reference inputs recovered all 576 fields. The held-out failure persists under perfect cuts. This rules out boundary errors as a sufficient explanation. One serif face cannot establish performance across fonts.
- **Crop mismatch.** On bold true tight words varied produced all 576 target tokens and zero exact Order tokens. Giving the same horizontal intervals the full line height restored 576 label tokens and 552 fields. In page 1 line 1 the varied tight transcript starts with `O3rd8r 811`. The full-height version starts with `Order 811`. The height change also changes horizontal resampling. This comparison cannot separate scale, vertical context and resize phase.
- **Contact.** At zero gap on both faces the contact input improved exact number boxes from 190 to 192 out of 384 and reduced original-reader correct IDs from 129 to 19. On the 192 bold targets alone, plain learned cuts split the label internally 61 times, with contact 173 times. The two methods recovered both boxes 129 and 19 times, respectively. On page 97 line 1 the returned texts are `Order 811 Gate 843 red gear` and `Orde r 811 Gate 843 red gear`. The contact addition fails its decision rule. The deterministic contact heuristic actually leads this zero-gap subset at 148 IDs, but gets none at seven pixels.

| Geometry only | Exact word boxes / 12,672 | Proposed | Exact ID boxes / 1,152 | Lines with exact partition / 2,304 |
| --- | ---: | ---: | ---: | ---: |
| Global primary | 8,064 | 10,368 | 384 | 768 |
| Local plus contact | 8,838 | 12,286 | 566 | 610 |
| Learned | 10,404 | 12,999 | 957 | 1,330 |
| Learned plus contact | 10,755 | 12,746 | 960 | 1,345 |

The contact model even reduces original-reader transcript edits from 16,092 to 15,528 over 58,608 characters. More correct boxes and fewer edits can coincide with fewer intact label–value pairs. Counting both elements changes the decision.

## Smallest next comparison

Hold the plain learned locator and parser fixed. Compare two matched reader fits with the same mixed line and isolated-word schedule, budget and starting state. One uses a single face and the other several training faces. Use entirely fresh font families and template families for the comparison. Measure exact label tokens, exact digit tokens and linked IDs on reference words first, then repeat with the frozen automatic cuts. Preserve bold as a regression control. If only reference words improve, the separator is the next constraint. If even reference labels fail, another change to the separator cannot fix that failure. Mixing isolated words into both arms controls rehearsal for this contrast. Measuring rehearsal itself requires another control. This is a proposed test only.

## Reconstruction and custody

The [plan](../../coordination/WP-0133/plan.md), [training preflight](preflight.json), [final receipts](fits.json), [transcripts and rectangles](lines.json.gz) and [scoring](recount133.py) pin the comparison. Source freeze 1070fa27658bc89af6c418f3d76a762e1157eec5. All four checkpoints sealed in da15a2fb631d208152082761a41c773405028a88 before reading the held-out lines. Traces, metrics and timing at 4f79586437aeb65cb16a352b9737762155a055e2. The first four commands use public data and CPython 3.12.3 only. The final three use the pinned local CPU environment and the first two of those require the preserved private research checkpoints. Do not repeat training.

```bash
y=docs/research/WP-0133
python3 -I -B "$y/score133.py"
python3 -I -B "$y/recount133.py" verify
python3 -I -B "$y/audit133.py"
python3 -I -B "$y/diagnose133.py"
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
"$py" -I -B "$y/train133.py" check
"$py" -I -B "$y/evaluate133.py" verify
"$py" -I -B "$y/viewer133.py" verify
```

All work is isolated on the research branch. No inference or changes to Baidu, GPU qualification, production release or extension to real documents. Independent dispositions are separate from these author findings.
