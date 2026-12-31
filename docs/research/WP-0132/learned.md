# When should the pixels decide a word boundary?

Can a learned separator recover words no gap rule can propose, cheaply enough to justify a second model? Keep the inexpensive geometric approach first on upright, separated print. I would challenge it on adjacent words and deliberately misleading internal spaces. The strongest competing explanation is that a better trained line reader can absorb these variations directly.

[WP-0130](../WP-0130/findings.md) preserved 1,116/1,116 lines on the known register. [WP-0131](../WP-0131/findings.md) recovered 7/444 identifiers in context and 444/444 on vertically tightened template cuts. A full-height isolated 344 became “x” despite a successful tight read. A 15-column threshold splits 51 IDs including 311 with a 21-column internal gap. Neither case proves a learned separator is needed. In particular the observed exterior gaps around identifiers start at 22 on the left and 26 on the right. We need tests outside that pattern.

## Predict transitions between occupied columns

Take one already detected upright grayscale line of height H and width W in pixels. Let c be the increasing list of n zero-based columns containing ink below 128. Empty means no proposals. For i from 1 to n−1 the gap baseline cuts when

$$
c_i-c_{i-1}-1 \ge g
$$

for a threshold g in blank pixels. Any method joining whole maximal runs is unable to split adjacent occupied columns. Give a learned classifier this extra decision, even when the gap is zero.

Vertically average normalized darkness (255−gray)/255 over 32 equal bands per column, weighting fractional pixel overlap. Preserve horizontal resolution. For the resulting W by 32 matrix X use seven learned one-dimensional convolutions with 32 output channels, kernel width three, stride one and zero padding. With layer index k from zero through six,

$$
h^0=X,\qquad h^{k+1}_x=\max(0,b_k+\sum_{j=-1}^1 A_{kj}h^k_{x+j2^k}),\quad
p_i=\sigma(a^T h^7_{c_i}+d+\beta z_{c_i}).
$$

Each A is 32 by 32, b and a are length 32, d and β are scalar and σ is the logistic function. The revised head adds one feature at original resolution. Set z₀ = 0. For x > 0 let zₓ equal one if any row has ink below 128 in **both** columns x−1 and x, otherwise zero. A white gap forces zero. This is horizontal contact, with no diagonal test. The initial design fixed β = 0. Thus the decision sees at most 127 columns to either side by summing the offsets. Long gaps and wider fonts can defeat this finite context.

For future supervision require independently rendered word masks for **all** words in source order, punctuation attached as printed within a whitespace-delimited token. Derive labels yᵢ equal to one when the owning word changes and zero otherwise. Require one owner per occupied column, contiguous support in occupied-column order, every word visible and no unassigned ink. Flag violations as unrepresentable, exclude from boundary fitting and count them as strict geometry failures in evaluation. Generate varied families with independently randomized tracking, word gaps, heights and decoy numbers. A transcript alone does not identify this ownership.

Minimize mean binary log loss over labeled decisions,

$$
-\operatorname{mean}_i[y_i\log p_i+(1-y_i)\log(1-p_i)] .
$$

Cut at pᵢ > 1/2. This threshold minimizes expected symmetric per-decision error **if** p is the true conditional probability, since a cut costs 1−p and a join costs p. Whole-word recovery has a different loss. No calibration or accuracy follows.

Each cut starts a new group. For a group [u,v) in occupied-column indices, output [cᵤ,cᵥ₋₁+1) in pixels and tighten vertically to all its ink. Groups partition the indices by construction, so each dark pixel has exactly one proposed owner even under wrong cuts. Assuming representability and perfect labels at inference, groups equal words since maximal equal-owner sequences are precisely the words. Overlapping italic words in a shared column invalidate that premise. No score repairs a clipped line.

## What extra information buys

Consider four columns of four binary pixels, represented top bit first. Both (15,15,15,15) and (15,8,1,15) have one identical full run box. In the second, the middle columns have no foreground row in common. Label the first one solid token and the second two abutting tokens. Run partitions cannot produce the second answer. Column pixels expose a distinguishing statistic and a split before column two gives [0,2) and [2,4). This is a representational advantage only. A deterministic contact rule could solve this toy too. With seven possible columns there are 1,093 nonempty support and boundary choices. For k occupied columns choose k of seven positions and one of two decisions at each of k−1 internal transitions. Summing over positive k gives (3⁷−1)/2 by the binomial theorem. Conversely print exactly the same second image with a single stylized glyph. On this equally weighted pair of identical inputs with opposite labels, every pixel-only decision misses at least half. Abstaining loses both under strict scoring.

## Why both critics changed the head

[First submission](https://github.com/jackgumpe/eledgercare/commit/bf01e7334aab1565c5c54cc4f131e8e4a5ccf186) treated vertical means as sufficient to expose useful contact. Two independent objections invalidate that premise. Each constructs a four-column image with entirely black outer columns and just one black pixel on white in each inner column. The listed pair gives the inner rows, zero based. Assign one word when they agree, two when they differ.

| Critic | Height | Join | Split | Mean in band 15 of each inner column |
| --- | ---: | --- | --- | ---: |
| eld-decoder-systems /005 | 64 | (30,30) | (30,31) | 1/2 |
| eld-rd-carbon /004 | 128 | (60,60) | (60,63) | 1/4 |

Within each pair all of X coincides. Any stack of deterministic layers maps identical X to identical outputs. A randomized decision that splits with probability p therefore incurs mean error (p + 1−p)/2 = 1/2 on the balanced pair. The /005 diagonal counts as disconnected under horizontal contact only. The /004 case also separates under eight-neighbor connectivity.

I accept both requests to preserve original contact. The feature at column two now differs, one versus zero. Setting a = 0, d = 1 and β = −2 gives middle logits −1 and +1 respectively and joins both outer transitions. This exhibits separability without fitting. Unique pixel assignment and the receptive radius stand unchanged. The test does **not** privilege learning over deterministic contact.

**Residual collision.** At height 128 compare (60,61) as one diagonal stroke and (60,63) as two words. Their images differ. Their band means still agree and both contact vectors are (0,1,0,1). Even the revised family incurs the same balanced lower bound for these labels. No tuning of β can fix that. A future eight-neighbor rule would resolve this particular pair while merging the /005 diagonal. Record both conventions before testing. Genuine word identity requires independent ownership labels.

## Alternative 2. Teach geometry to the line reader

Keep the [same CTC architecture and loss](../WP-0130/reader.md). For transcript s, image I and transformation D, compare tight training D = identity with minimizing

$$
E_{I,s,D}\left[\frac{-\log\left(\sum_{\pi:B(\pi)=s}\prod_{t=1}^{T} q_t(\pi_t\mid D(I))\right)}{\max(1,|s|)}\right].
$$

Here T is the number of frames, π a T-symbol path, |s| the transcript length in characters and q the learned frame distribution over printable ASCII and blank. B merges adjacent equal symbols then removes blanks. Train from matched initializations on the same complete sentence strings including descenders and repeated digits, matching updates and presentations. In the varied arm render digits at relative line heights from 0.65 to 1 with feasible vertical offsets and vary advance, white margins and resize phase while preserving print. Include unchanged renders half the time. Use only full transcripts for the loss. Compare both against untouched WP-0131 weights. The matched control separates illustrative geometry changes from exposure to longer text.

For width w and height h the normalized height is 32 and frame count is ceil(8w/h). A length L transcript with r adjacent identical pairs requires at least L+r frames because each pair needs a blank between emissions. The path inserting just those blanks attains the bound. A constructed 18-pixel-wide 344 gives three frames at both 68 and 50 rows, below four. Neither training nor tightening suffices here. For matched training pairs require capacity in both arms before fitting and log excluded examples. Keep frame shortages in evaluation as failures. The actual whole sentence with 344 had 223 frames for 65 needed, so this impossibility cannot explain its failure.

## Smallest discriminating test

On fresh matched synthetic lines cross separated versus adjacent words with uniform versus reduced digit height. Include repeated appearances, non-order lines, misleading internal gaps and decoy digits. Freeze unseen fonts and layouts before any future fit. Compare local and bounded run proposals, the learned partition with and without contact, deterministic contact and reference words. For the deterministic rival keep the local gap cuts and additionally split every adjacent occupied pair with zero contact. Report those added false cuts too. Measure one-to-one exact tight boxes over **all** true words, extra proposals per line and total normalized frames. Keep candidate coverage separate from a committed partition. Reject the learned case if it fails to increase strict recovery on adjacent words over the best fixed geometry at equal or fewer extras, or regresses on separated words.

Separate three effects with paired interventions. Cross untouched, matched tight and matched varied reader weights with four inputs per line. Use whole lines, reference word x cuts retaining full line height, reference words tightened on both axes and predicted words tightened identically. Freeze each partition before reading. Join word outputs with one space in x order. For each reader compare reference tight against reference full height to test the normalization change, then predicted tight against reference tight to measure the net cost of wrong cuts. The full-height versus whole-line contrast also changes context and word assembly. It cannot isolate pure horizontal scale.

Let S(R,C) be the fraction of all true ID occurrences correct for reader R and input C. For this comparison let V and U denote matched varied and tight training, L the whole line and P the learned tight partition. Measure

$$
[S(V,L)-S(U,L)]-[S(V,P)-S(U,P)] .
$$

A positive value indicates the varied training helps more on whole lines. It could also reflect a ceiling for crops. Require a positive first bracket to claim a line gain. For example, hypothetical scores of 8/10 versus 5/10 on lines and 9/10 versus 8/10 on crops give a 0.2 interaction, even though varied crops still win outright. Report the four absolute scores and paired wins and losses separately in each height and spacing cell. A nonpositive contrast defeats a claim of preferential line benefit. The principal practical comparison remains varied whole lines versus untouched weights on learned cuts. The latter needs word masks to train a locator, so report supervision separately.

Restrict this test to single-space text. Parse an initial Order token followed by exactly three ASCII digits as the next token, with no retries. Assign once per detected line in page order. Shared text values at separate occurrences remain distinct. An exact page requires every expected occurrence in order at its source line and no extras. Report exact IDs over all true occurrences, false positives, exact pages over all pages and loaded time per page. Count missing, duplicate, rejected and abstained occurrences as failures. Prefer the varied line arm if it matches or beats learned crops on exact IDs and pages without extra false positives or time, and improves exact IDs over matched tight training without losing pages. A tie with tight training defeats the claim that teaching geometry adds value. Neither path solves arbitrary semantic ownership.

At batch one cap the proposed locator at H ≤ 512, W ≤ 8192, 128 crops per line and 4096 normalized columns per reader input. Fail closed on overflow. Vertical pooling costs O(HW). Deriving contact from the occupancy bitmap adds at most H(W−1) Boolean pair tests, at most 4,193,792, and one byte per column if stored as flags, at most 8 KiB. Convolutions and the revised head use at most (7 × 3 × 32² + 33)W multiply-accumulates, 176,431,104 at maximum width. The extra scalar adds at most W to this bound. Two float32 feature buffers cost 2 MiB at maximum width. These figures exclude image storage, activation functions, allocation overhead and reader costs. Serialize reads, measure actual workspace and stop above 12 GiB reservation on one 16 GB card. Neither throughput nor training memory is established.

### Evidence and limits

WP-0132 /006, eld-field-geometry, base 6d683ed0239c3705e87cf024c0ca2409b54e1335. Run `python3 -I -B docs/research/WP-0132/learned132.py` for exhaustive seven-column coverage, the contact pair, both critics’ collisions, the residual collision, frame arithmetic and compute bound. These are mathematical controls only. No fit, inference or release.
