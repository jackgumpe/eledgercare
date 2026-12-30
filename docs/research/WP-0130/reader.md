# Can an untrained line reader represent the target?

A convolutional CTC reader can expose a frame shortage before any fitting. It cannot establish recognition accuracy that way. [WP-0128](../WP-0128/state.md#context-alignment-and-the-16-gb-question) found that one printed line on the known register needs 65 frames despite having only 62 characters. The question here is whether the **observed pixels** provide enough frames without consulting the label. Reference, detected and archived-box strips use the same reader. Eleven with immediate spacing I remains the end-to-end reference.

## From pixels to frames

[`prepare`](reader130.py) requires a nonempty grayscale Pillow L crop of width $w$ and height $h$ pixels with at least one value below 128. The scale is $32/h$. Bilinear resizing uses 32 rows and $s=\lceil32w/h\rceil$ real columns, rounding upward by less than one pixel. Append $(-s)\bmod4$ white columns on the right, giving

$$
W=4\lceil s/4\rceil=4\lceil8w/h\rceil,\qquad T=W/4 .
$$

Fail before resizing if $W>4096$. There is no width clamp, minimum character prior, rotation or second resize. Pixel value $v$ becomes float32 ink $(255-v)/255$. A 17 by 8 strip becomes 68 by 32, giving 17 frames. A 5 by 32 strip keeps five image columns and gains three white columns, yielding two frames. The final partial frame belongs to the strip. Subsequent batch padding does not. A 129 by 1 strip would need 4,128 columns and fails.

Use `LineReader()(batch)` on CPU float32 normalized ink $[B,1,32,W]$, with positive batch size $B$ and $W$ divisible by four. For an input length $n$, kernel $k$, symmetric padding $p$, unit dilation and stride $s'$, output length is $\lfloor(n+2p-k)/s'\rfloor+1$. Apply it on each axis. Every visual convolution uses batch normalization and ReLU.

| Kernel | Stride | Padding | Output channels, height, width |
| --- | --- | --- | --- |
| 3 by 3 | 2 by 2 | 1 | $16,16,W/2$ |
| 3 by 3 | 2 by 2 | 1 | $32,8,T$ |
| 3 by 3 | 2 by 1 | 1 | $48,4,T$ |
| 4 by 1 | 1 by 1 | 0 | $64,1,T$ |

Remove the singleton height. Two residual blocks each use two width-three convolutions with padding equal to dilation, normalized after each convolution. ReLU follows the first convolution and residual addition. Dilations are 1 in the first block and 2 in the second. A pointwise classifier produces $[T,B,96]$ logits. There is no recurrent state or generated box syntax. The model starts in evaluation mode, including when gradients are requested. The caller supplies the initialization seed. Import creates no model.

With fixed normalization, frame $t$ at zero-based column $4t$ depends only on columns from $4t-31$ through $4t+31$, intersected with the image. The visual radii add $1+2+4=7$ pixels. Context adds $4(1+1+2+2)=24$. Residual shortcuts are shorter. Long-range linguistic disambiguation and recovery of missing pixels are outside this guarantee.

## Which sequences can the loss train against?

Following [CTC](https://www.cs.toronto.edu/~graves/icml_2006.pdf), ID 0 is blank. Printable ASCII 32 through 126 maps to IDs 1 through 95 by subtracting 31. A printed space is ID 1. `decode` collapses adjacent runs first, then removes blanks. A blank between two equal labels preserves both. For target $y$ of length $U$, `minimum` computes

$$
m(y)=U+\sum_{i=2}^{U}\mathbf{1}[y_i=y_{i-1}].
$$

Each character needs one frame and each adjacent equal pair needs at least one intervening blank. Inserting exactly those blanks and padding the tail with blanks constructs a path at every longer length. For example, two frames suffice for AB. They cannot yield AA, even with perfect class scores. An empty target admits the all-blank path. Every actual crop has at least one frame.

`loss(logits,texts,lengths)` accepts a target sequence and valid **frame counts** $n_b$, one per batch item $b$. Counts may be an integer list, tuple or CPU int32/int64 vector. Reject $n_b$ outside $[1,T]$ or below $m(y_b)$, unsupported labels and nonfinite scores or loss. Let $p_{t,b}$ be the softmax over classes, and $D$ the collapse map. The scalar objective is

$$
-\frac1B\sum_b \frac{1}{\max(1,|y_b|)}
\log\left(\sum_{\pi:D(\pi)=y_b,\ |\pi|=n_b}\prod_{t=1}^{n_b}p_{t,b}(\pi_t)\right).
$$

PyTorch evaluates this via log probabilities with `zero_infinity=False`. A uniform 96-class example checks both normalization and path counts. AA at three frames has one path. A at two frames has three, namely A then blank, blank then A, and A twice. The expected mean is $(3\ln(96)/2+2\ln(96)-\ln(3))/2$. [Tests](reader130_test.py) change a padded logit, check its zero derivative, differentiate through the reader and compare all weights and buffers before and after.

## Resource and batching limits

The 87,088 parameters comprise 31,184 visual, 49,664 context and 6,240 classifier values, including normalization scales and offsets. FP32 parameters occupy 348,352 bytes. Nominal convolution work is $164352BT$ multiply-accumulates from kernel area times input and output channels times output area. This excludes normalization, pointwise operations and CTC. For $B=16,W=4096$, the first feature tensor alone occupies 32 MiB and logits 6 MiB. These figures omit workspace, intermediate activations and gradients. The width bound does not cap batch memory.

Frame lengths exclude padded logits from CTC. They do **not** isolate a short line from features computed over the padded tail. Convolution can project ink into extra positions and back across the old boundary. Batch normalization during future training would also share statistics across positions and examples. Prefer exact-width groups for comparison. Before relying on mixed widths, compare against separate forwards and test masking after every layer and valid-only normalization. A training-mode normalization layer would need more than one value per channel. No training is performed here.

Compare the proportion of assigned lines with $T\ge m(y)$ across input sources on all 1,116 known lines. Count missing, mixed, clipped and rejected strips separately, retain multiplicity, and never drop a failure from the denominator. A single shortfall falsifies complete capacity. Even universal capacity leaves transcription unmeasured. A later authorized study would hold fitted weights fixed and score characters and repeats on paired unseen reference and proposed strips.

The [assignment](../../coordination/WP-0130/assignment.md) at `b18b198a9146cef05128daa92620e06dc8ae0669` binds the read-only CPU runtime. From the repository root run

```sh
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0130/reader130_test.py
```
