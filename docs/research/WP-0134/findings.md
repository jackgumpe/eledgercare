# Retire the small reader and word separator

**Did mixed-font training rescue the current design?** It improved field reading from 85 to 372 correct out of 1,152 fresh-family appearances, while preserving bold performance. All three fresh families failed the [precommitted minimum](../../coordination/WP-0134/assignment.md), and 13 negative lines yielded plausible IDs. The last two training slots are spent. Retire this 87,088-parameter WP-0130 reader paired with the WP-0133 word separator from active development. Preserve the source, weights and negative examples as comparisons. This result is specific to the tested combination.

The [frozen plan](../../coordination/WP-0134/plan.md) defines the matched intervention and retains the original CTC, boundary and parsing equations. The decision came from [score134.py](score134.py) on the sealed [transcripts, boxes](traces.json.gz) and [measurements](results.json). No choice between readers after scoring.

## Which conditions failed?

Each face has 384 IDs, 384 negative lines and 192 four-line logical pages. The **automatic** column uses the same mixed reader and predicted tight word crops everywhere. Reference gives that reader true tight word positions. Single uses the single-face fit and predicted crops. The original WP-0131 reader has the same per-face correct counts as single on these crops.

| Face | Role | Single | Reference | Automatic | Exact rate | Extra IDs | Exact pages |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Helvetica-Bold | Familiar control | 342 | 384 | 342 | 89.1% | 0 | 172 |
| Times-Roman | Now trained | 0 | 384 | 256 | 66.7% | 1 | 144 |
| Ubuntu | Fresh | 0 | 379 | 241 | 62.8% | 10 | 110 |
| DejaVu Sans | Fresh | 85 | 382 | 131 | 34.1% | 0 | 96 |
| Noto Serif | Fresh | 0 | 0 | 0 | 0.0% | 2 | 47 |

Each fresh family requires at least 80% exact IDs, or 308 because 307 × 5 < 384 × 4 ≤ 308 × 5. Shortfalls were 67, 177 and 308 appearances. All three comparisons fail even if we set aside incorrect returns. The automatic mixed reader got 970 of 1,920 total IDs, missed 950 and returned zero wrong values on positive lines. It matched the original on bold. On 1,920 negatives it returned 13 extra IDs, independently failing the zero-extra rule. Exact pages were 569/960, including 338/720 with IDs. On just the fresh families 118/432 ID-bearing pages were exact. A page must match on every line.

On the 1,152 fresh targets, switching from single to mixed gained 543 and lost none on reference words (218 → 761). With predicted tight words, the same intervention gained 287 and lost none (85 → 372). Replacing reference words with automatic ones for the mixed reader lost 389 successes with zero gains. The identity is immediate by matching on page and line, since joint successes cancel in the difference. There were 161 distinct target values repeated across 3,840 lines, three held-out families, one seed, one template generator and known line boundaries. Observations are paired counts on these exact fixtures.

## Which mistakes should the next design avoid?

**Word boundaries cost fields even when characters can be read.** On Ubuntu and DejaVu Sans the mixed reader on reference words got 379 and 382. With automatic strips it lost 138 and 251 respectively. On page 417 line 1 the text starts with `Order 908`. One path inserted an extra space between these tokens. The fixed parser intentionally rejects the empty token. This contrast includes changes in sampling, grouping and parser inputs. It cannot assign every loss to a single cause.

**Seeing the digits alone does not recover the field.** On Noto Serif all 384 reference transcripts contain the target digit token and none contain the exact label Order. The [post-decision audit](audit134.py) found `Orde` at the expected label index in all 384. Page 769 line 1 begins with `Orde 816` in both tight readings. Preserving the full line height on predicted word ranges recovered 174 there but also returned 36 wrong values and 11 extras. That is evidence of sensitivity to crop geometry. It does not rescue the preselected tight path.

**A near miss can yield a believable ID.** All 13 extras arose among 360 negative examples with four digits following Order. There were 480 two-digit negatives and 1,080 other negatives. Page 286 line 4 printed `Order 8054` and yielded `Order 054`. Page 398 line 4 printed `Order 8351` and yielded `Order 835 1`. A correct three-digit format does not establish visual support for a three-digit field. Reference tight words with the mixed reader produced zero extras.

Across the fresh families at gaps 20, 7 and 0 pixels the automatic counts were 254, 94 and 24 out of 384 each, versus 254, 255 and 252 on reference words. These groups use different codes, so treat the gradient as descriptive. At zero gap no true label or number box exactly matched on the fresh set, yet 24 fields were read. An exact word rectangle is neither necessary nor sufficient for an exact field.

## Other paths do not overrule the decision

| Path | Fresh correct / 1,152 | Wrong | Extras / 1,152 negatives | Loaded CPU ms/page |
| --- | ---: | ---: | ---: | ---: |
| Original + separator | 85 | 0 | 12 | 20.68 |
| Single + separator | 85 | 0 | 11 | 20.42 |
| Mixed + separator | 372 | 0 | 12 | 20.38 |
| WP-0133 varied whole line | 3 | 3 | 1 | 4.31 |
| Mixed whole line | 393 | 73 | 46 | 4.45 |
| Mixed, predicted intervals at full height | 377 | 45 | 29 | — |
| Mixed, true tight intervals | 761 | 0 | 0 | — |

[Timing](timing.json) uses a separate 30-page subset across all five faces, three compute threads, three rotated measured passes after warm-up, median time per page. Rendering, model load, line finding, persistence and GPU execution are excluded. The previous varied-line result came from a different assessment. Reusing that reader on these layouts measures a new distribution. One seed, additional system font rendering and unequal frame counts limit attribution. Both current fits include word rehearsal. The difference does not isolate its contribution. No test of the 16 GB inference target took place.

## Return to the earlier designs

Reopen [WP-0128 choices 8, 10 and 13](../WP-0128/README.md#reading-the-text) for the next design discussion. The incumbent is still Eleven with immediate horizontal spacing I. Use the same fresh line pixels, fixed formatting rules, equal data budgets and the same page and extra-ID metrics for any future contest. Below are competing mechanisms, with no new release. The [spatial analysis](../WP-0128/spatial.md) and [state model](../WP-0128/state.md) supply the original assumptions and proofs.

1. **Small autoregressive vision Transformer on complete lines.** Test this first. A visual encoder supplies line features X. Decode a string with end marker by the product over positions j of p(yⱼ | X, y₁…yⱼ₋₁). No word separator chooses the breaks. The prefix can help finish a label. It can also turn a four-digit negative into a plausible three-digit answer. Include visually similar invalid labels, random digits and near misses. Reject the context advantage if extra or wrong IDs increase or if removing the label's last character still elicits the same confident completion.
2. **Parallel character positions with bounded refinement.** Use the same encoder. Q output queries each predict a character or end marker. A single pass factors as the product of p(yⱼ | X, j) before stopping at the first end. With mandatory end and L characters, Q ≥ L+1 is necessary by counting positions and sufficient for capacity alone. For `811` four positions suffice, three cannot terminate. Repeated digits occupy separate slots. Any refinement must justify its cost and count previously correct codes it corrupts. Compare paired end-to-end time and exact field errors with the first design.
3. **Liquid spatial feedback as a separate hypothesis.** Revisit only if irregular sampling still predicts errors after controlling for font and framing. Use the same measured travel Δ = ∫ ds/H(s) in local line heights for ordinary gates and feedback. Under constant leak λ > 0 and zero input, dh/dΔ = −λh gives h(Δ) = h(0) exp(−λΔ). Two half-steps equal one full step by multiplication. This case needs no feedback, and uniformly spaced columns offer little evidence for a spacing-dependent state. The [WP-0128 feedback and discrete controls](../WP-0128/state.md#which-cell-has-to-do-more-work) must see identical widths. A tie or loss on irregular samples defeats the extra mechanism.

The smallest next comparison is the first two readers with a common visual encoder design, paired reference lines and matched fresh families, including four-digit near misses and repeated valid identifiers. Count linked IDs, false completions and exact positive-bearing pages before comparing speed. Keep the former 12 GiB allocator ceiling on a single 16 GB card for any later measured deployment screen. No GPU capacity or quality advantage is implied.

## Reproduction and custody

[Assignment](../../coordination/WP-0134/assignment.md) · [preflight](preflight.json) · [fit receipts](fits.json) · [execution plan](../../coordination/WP-0134/plan.md). The gate and source were frozen at 80c961d977e54005a0563ebd727eb7afc8a9590a. The final hashes were sealed at 834fde3b1e247d06e8c40bccc3176d2b9a80be24 before the evaluation at dc55b46a339d98976322ce3c2c6c8794d24e69dc. The separate error inventory at fd8bdb9843b91dd58d76122e821a5765dbc56d16 describes the same public traces. Independent review and publication are recorded separately.

```bash
z=docs/research/WP-0134
python3 -I -B docs/research/WP-0133/score133.py
python3 -I -B "$z/score134.py" test
python3 -I -B "$z/score134.py" verify
python3 -I -B "$z/audit134.py"
```

Those commands need only the repository and Python 3.12.3. For read-only replay with the preserved private states and pinned local fonts, use the CPU environment in the assignment and run `fit134.py check` then `evaluate134.py verify` with the assigned interpreter and flags. Neither command optimizes. No more fits or parameter changes on this design.
