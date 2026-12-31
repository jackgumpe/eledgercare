# Can horizontal contact improve a learned word boundary?

[WP-0132](../WP-0132/findings.md) found that two geometric partitions together offered 444/444 identifier intervals on familiar print and lost all 444 under compressed spacing. Those were proposed boxes. A line reader taught the relevant geometry might avoid this intermediate step entirely. Here the narrower question is whether one additional bit preserves useful evidence about neighboring strokes when vertical averaging destroys it.

[The prior proposal](https://github.com/jackgumpe/eledgercare/blob/3be41079c1f03df5b5d9c04a3c727b3fa2f3466e/docs/research/WP-0132/learned.md) supplies the mechanism, two independent objections, and the whole-line alternative. [boundary133.py](boundary133.py) implements the two matched CPU variants. Neither receives a transcript or the position of a known field at prediction time.

## What survives pooling?

Use a grayscale PIL L line with H rows and W columns in pixels, indexed from zero. Require 1 ≤ H ≤ 512 and 1 ≤ W ≤ 8192. The gray value at row r and column x is vᵣₓ in [0,255]. Occupancy is mᵣₓ = 1 if vᵣₓ < 128 and zero otherwise. Let c be the increasing list of n columns containing any occupied pixel. Keep all W columns while computing features, including gaps.

In units of 1/32 row, pixel row r covers [32r,32r+32) and band b from 0 to 31 covers [bH,(b+1)H). Their overlap length and the mean darkness are

    A[b,r] = max(0, min(32r+32,(b+1)H) − max(32r,bH))
    X[b,x] = Σᵣ A[b,r](255−vᵣₓ) / (255H).

For each band the overlaps sum to H because the rows partition its support. No rounding of bin boundaries is needed. The integer dot product is at most 130,560, within float32's exact integer range under ordinary full-precision CPU operations. The final division can round. For H = 3 a black middle row between white rows contributes 1/3 to band 10 since the band covers [30,33) and black begins at 32.

The raw contact bit z₀ = 0 and zₓ = maxᵣ(mᵣ,ₓ₋₁ mᵣₓ) for x > 0. It answers whether horizontal neighbors share any occupied row. A white gap forces zero. A diagonal alone does too. **features(image)** returns the CPU float32 tensor [33,W], with X first and z last, and c as a list of Python integers. An all-white image produces empty support.

## A matched pair of networks

For batch size B stack **exactly equal widths** into [B,33,W]. Widths may differ across batches. Merely masking logits after padding would allow convolution biases at artificial positions to propagate back into valid positions. No batch statistic, dropout or running state is used.

Suppress the batch index and set h⁰ₓ = X[:,x], a vector of length 32. For k = 0 through 6 use

    hᵏ⁺¹ₓ = ReLU(bₖ + Σⱼ Mₖⱼ hᵏ(x + j·2ᵏ)),      j ∈ {−1,0,1}
    ℓₓ = aᵀh⁷ₓ + d + f β zₓ.

Each learned M is 32 by 32. Biases bₖ and readout a have 32 components. ReLU replaces negative components with zero. Missing input positions in each layer contribute zero. The flag f is one for Boundary(contact=True) and zero for Boundary(contact=False). Scalars d and β are trainable in both, with β initialized to zero. Each convolution uses the same default PyTorch initialization under the same caller seed. The flag consumes no random draw and the raw bit bypasses the seven convolutions, so equal initial weights yield equal initial logits. The flag is configuration outside the state dictionary. Record it with each checkpoint and restore the corresponding constructor explicitly. A changed weight history after fitting is part of this comparison.

**net(x)** returns unnormalized CPU logits [B,W]. The maximum spatial radius is 1 + 2 + 4 + 8 + 16 + 32 + 64 = 127 columns by composition. The one-step contact lies inside this radius. A previous glyph more than 127 columns away cannot contribute to this decision.

## What is supervised and what is guaranteed?

**targets(cols, boxes)** expects ordered integer half-open rectangles (left,top,right,bottom), horizontally disjoint with touching endpoints allowed. The caller supplies word ownership from independently generated truth. At least one occupied column must fall in each box, with every occupied column assigned. The function checks x ownership and basic rectangle validity. It cannot establish correct vertical ownership or source provenance from columns alone. Mixed ownership of a single column lies outside the representation. Count such failures in evaluation and disclose any training exclusions.

Let oᵢ be the box index containing cᵢ. For i from 1 to n−1, yᵢ = 1 if oᵢ differs from oᵢ₋₁ and zero otherwise. Return this list in order. A moving pointer consumes all columns in each box. Disjoint ordered intervals ensure a consumed column cannot recur. A column before the next box or after the final box raises an error. Empty support with no boxes and a single occupied column both give zero decisions.

For the proposed unweighted objective let D be the pairs of batch row and column cᵢ for i ≥ 1. Only these positions receive loss. Use the mean binary cross entropy with logits over D when D is nonempty. With the row index suppressed,

    L = Σᴰ [max(ℓ,0) − yℓ + log(1+exp(−|ℓ|))] / |D|
    ∂L/∂β = f Σᴰ [(σ(ℓ)−y)z] / |D|.

Here σ(t) = 1/(1+exp(−t)). The summand equals log(1+exp(ℓ))−yℓ, whose derivative is σ(ℓ)−y. The chain rule gives the displayed gradient. Empty draws carry no supervision. The chair owns batching, objective and schedule. Positive reweighting by w would change the optimum for true cut probability p to wp/(wp+1−p), obtained by setting the derivative of weighted expected loss to zero. Then a zero-logit threshold corresponds to p > 1/(1+w). Record any such weighting before interpreting decisions. Neither calibration nor word accuracy follows from a low loss, particularly under sparse boundaries.

**decode(image,cols,logits)** checks c against the image. Split before cᵢ only for i ≥ 1 and ℓ[cᵢ] > 0. Equal scores join. For occupied indices [u,v) emit x extent [cᵤ,cᵥ₋₁+1) and the smallest y interval containing all occupied pixels in that slice. The returned list uses the same half-open rectangle format. Empty support gives no crops. Every split creates two nonempty disjoint groups whose union is the previous group. Induction gives each occupied pixel one owner. Exact labels recover the true tight boxes if the truth meets the ownership assumptions. This does not supply semantic roles or transcript correctness.

For c = [0,1,4] with owners [0,0,1], labels are [0,1]. Logits [5,0,5,5,1] recover [0,2) and [4,5) horizontally. The first and blank columns cannot force a split. Crop count can reach n. The caller owns the reader admission limit and scoring of overflow. Never truncate a prediction to manufacture a match.

## Which claim survives the counterexamples?

Use four columns. The outer ones are black. The two inner columns each contain one black pixel on white. At H = 64 compare rows (30,30) with (30,31), the objection by eld-decoder-systems. At H = 128 compare (60,60) with (60,63), due to eld-rd-carbon. Within each pair the two inner means in band 15 are identical, respectively 1/2 and 1/4, and the remaining inputs to the pooled network agree. An equally likely pair labeled join versus split at the middle therefore forces mean error at least 1/2 for every pooled-only model. The additional bit differs. Taking a = 0, d = 1 and β = −2 yields −1 for a contact and +1 otherwise. This is a witness of expressibility. A fixed contact rule can do it too.

At H = 128 assign (60,61) one diagonal stroke and (60,63) two words. Both yield identical X and z = [0,1,0,1]. Even the contact model inherits the same error bound on this balanced pair. Width, sample size and training effort alone cannot restore discarded information.

## Cost and decision

The learned state has 7 × (3 × 32² + 32) + 32 + 1 + 1 = 21,762 float32 scalars or 87,048 bytes. At batch size B the convolutions and readout use at most (7 × 3 × 32² + 33)BW multiply-accumulates. Each hidden tensor costs 128BW bytes. With B = 12 and W = 8192 this is 12 MiB per layer before gradients, workspace or optimizer states. Dense pooling uses 32HW multiply-accumulates per image and contact at most H(W−1) pair checks. Ownership and decoding take linear work in the columns and boxes plus image scans. All approved execution here is CPU only. These counts give no wall time or 16 GB device fit claim.

For the smallest comparison hold masks, order, initialization, exposure and score rules fixed. Compare the two final models first on exact tight word matches over all printed word occurrences, then compare against fixed contact and ordinary gap partitions. Report unmatched proposals per line and separate touching from separated words. No gain on touching words at equal or fewer extras, or a loss on separated words, defeats the proposed preference for learned contact. No true touching cases would leave the mechanism untested. Check identifier and page outcomes separately against geometry-aware whole-line reading. Count missed, rejected and abstained true appearances as failures, retain duplicates by source and count false returns on negatives. A single paired seed cannot establish average performance across seeds.

## Reproduction

[Assignment](../../coordination/WP-0133/assignment.md) at d22fd37a561c78d859f28120102eba9b3a4d30f3. The script runs constructed CPU checks, including a functional substitution of head parameters and analytic gradients. It performs no update and needs no stored checkpoint.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0133/boundary133.py
```
