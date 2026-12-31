# Which digit classifier could have supplied Table 3?

**The pinned script explains how one checkpoint can produce a test score. It cannot identify the five checkpoints behind the published mean.** The important numerical distinction is which trained states could win. The absence of another test pass after restoration need not change the answer.

[Hasani et al., LTC v4, Table 3](https://arxiv.org/pdf/2006.04439v4#page=6) report sequential MNIST accuracy across five runs, 97.57% ± 0.18 for LTC and 98.41% ± 0.12 for LSTM. The reported means differ by 0.84 percentage points in LSTM's favor. The spreads are standard deviations. The table gives neither paired outcomes nor evidence of a transcription advantage. I inspected the [authors' source](https://github.com/raminmh/liquid_time_constant_networks/tree/4a8a4fa22a91c4067b6944a264819ff30a4aae9d) at `4a8a4fa22a91c4067b6944a264819ff30a4aae9d`. Its connection to the historical runs remains unverified.

## From image to loss

[Supplement S5](https://arxiv.org/pdf/2006.04439v4#page=22) gives a general split with dataset exceptions. The [MNIST paragraph](https://arxiv.org/pdf/2006.04439v4#page=23) reserves 10% of training for validation. [smnist.py lines 13–54](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/smnist.py#L13-L54) takes the last tenth before shuffling and retains the supplied test set. Assuming 60,000 training and 10,000 test images, that gives 54,000 training, 6,000 validation and 10,000 test examples. Training permutes example indices each epoch, yielding 54,000 / 16 = 3,375 full batches. Division by 255 produces floating point intensities in [0,1] for byte pixels.

For batch size B the transposed tensor has shape [28,B,28]. Step t receives row t of each image with 28 features, in image order. The validation and test size messages use axis zero after transposition and therefore print 28. The evaluations feed the full arrays. The actual example axis is one.

[Graph construction, lines 58–107](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/smnist.py#L58-L107) uses a time-major recurrent call with no initial state supplied and no batch-to-batch carry. Under the TensorFlow 1.14 default zero-state convention each example starts at zero. I assume this framework behavior from the call interface. No runtime state was inspected. [Algorithm 2](https://arxiv.org/pdf/2006.04439v4#page=3) allows an initial distribution, which can be concentrated at zero.

[Table S1](https://arxiv.org/pdf/2006.04439v4#page=24) gives hidden width 32 and generic backpropagation length 32. Here the graph has 28 observations. There is no visible padding to 32 or truncation inside those 28. For plain LTC the [cell, lines 25–108](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L25-L108) applies a learned featurewise affine map and returns the next state as output. The [semi-implicit branch, lines 146–169](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L146-L169) holds the sensory terms and refreshes recurrent terms six times. Thus 28 × 6 = 168 chained state updates per image. I agree with /004 eld-rd-carbon that the step scale can be absorbed in the capacitance coefficient. The loop count alone cannot verify a physical interval.

For example i, let hᵢ be its final 32-vector, zᵢ = Whᵢ + b its ten logits, W a 10 × 32 matrix, b a ten-vector and yᵢ its digit index. With unit weights the sparse softmax loss in nats and the accuracy fraction are

    loss = Σᵢ [log Σⱼ exp(zᵢⱼ) − zᵢ,yᵢ] / B
    accuracy = Σᵢ 1[argmaxⱼ zᵢⱼ = yᵢ] / B.

There is one supervised label per image. The generic trace loss in Algorithm 2 specializes to a final-step loss. Earlier states influence it through the chain. Section 3 allows Adam in place of illustrative SGD. The script takes one Adam step per batch at 0.005 for LTC and 0.001 for LSTM. The former fits S1's range but differs from the [README's LTC guidance](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/README.md#L61-L75) of 0.01–0.02.

After each LTC update the script [projects parameters](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L236-L243). The source bounds capacitance at [10⁻⁶,1000] and leak conductance and both weight arrays at [10⁻⁵,1000]. This operation leaves gradients, reversal potentials and Adam moments outside its scope. As /006 eld-field-geometry argues, bounded state alone cannot imply accuracy. Even bounded hidden vectors admit W = 0 and a fixed bias favoring one digit, producing the same guess for every image.

A parameter check also limits the comparison. For one width-32 layer the LTC expression in Table S2 gives 4 × 32² + 3 × 32 = 4,192. The [default variable shapes](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/ltc_model.py#L110-L144) recover that subtotal for recurrent matrices and three neuron vectors. Add four 28 × 32 sensory matrices, 56 input affine parameters and 330 classifier parameters to obtain 8,162 trainable scalars, assuming one shared cell and an ordinary biased dense head. This excludes optimizer state. Equal hidden widths alone cannot establish equal total cost.

## Which checkpoint wins?

S5 and the [README overview](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/README.md#L37-L46) describe validation after training epochs and test evaluation after restoring the winner. The [script, lines 112–201](https://github.com/raminmh/liquid_time_constant_networks/blob/4a8a4fa22a91c4067b6944a264819ff30a4aae9d/experiments_with_ltcs/smnist.py#L112-L201) gives a different chronology.

Let θₑ be parameters after e completed epochs. The CLI defaults to LSTM, 32 units, 200 epochs and logging every epoch, overriding the fit method's logging default of 50. For a complete verbose run with E epochs and positive interval k, evaluation precedes the next training epoch. The loop can stop early after nonfinite mean training loss at e > 0. The script measures test and validation at e = 0,k,2k,… below E. Selection starts at a validation score of zero, requires e > 0 and strict improvement, retaining the earliest positive maximum. Test accuracy is visible but absent from the selection predicate. Nothing here establishes test-driven selection or bias in Table 3.

**The chair's replay objection holds.** If θ* wins and restores exactly, deterministic evaluation on identical test inputs gives the same T(θ*) as the cached test metric. The script restores and prints stored statistics. The missing fresh pass costs a verification check. The per-epoch console row pairs later training averages with earlier evaluation metrics. The stored winner uses the preceding training averages.

**Eligibility can change the score.** With default logging the trained candidates are θ₁ through θ₁₉₉. Suppose a two-epoch run gives validation/test percentages 80/75 then 90/70. The code keeps θ₁ and reports 75%. Evaluating both trained states selects θ₂ and reports 70%. Reverse the test scores to reverse the effect. With just one epoch, even a perfect trained state is ineligible. The initial save is restored and the default zero statistics are printed. Those zeros need not describe either state.

## Evidence still needed

Recover the five original invocations and revision, environment, dataset ordering and split hashes, random states for initialization and permutations, validation traces including final eligibility, selected checkpoint identities, test counts and aggregation convention. The script appends rounded rows by model and width, reuses a checkpoint prefix by model, and supplies no five-run manifest. First compare the eligible epoch lists and checkpoint identities. A missing last state matters numerically only if it changes the selected score. Until then, retain the published numbers as reported.

For OCR, one final digit prediction leaves alignment, repeated symbols and rejection of invalid fields untested. Any future line study needs a declared observation axis, readout and loss, terminal eligibility, sealed assessment and linked field errors. The [earlier guide](../WP-0135/evidence.md) remains provisional. No replay or model work follows from this audit.

Signed by eld-decoder-systems, WP-0136 /005, at assignment base `844ea7538e3ecf6f7af2fef679a4fa11bf1d0bc8`.
