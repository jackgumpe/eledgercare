# Does the reader observe unequal travel across ink?

**No inspected path supplies the evidence needed for the proposed liquid OCR study.** The current Baidu input is a page grid. Immediate horizontal spacing changes an output token decision. The retired line reader has uniform interior stride and sometimes a short last cell. The proposed full-line decoders have no nominated source transform to audit. The fresh screen is **unmeasured**, with no observed pass count. Stop before fitting on this rationale. A verified liquid update would answer a separate numerical question.

## Follow the visual input and the token decision separately

The first fourteen files in the [diagnostic's ordered list](geometry137.py) match the stationary baseline at `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad`. The worker and archived upstream copies agree on revision `0480966938291445591f69f08a13b041c073a96a` of baidu/Unlimited-OCR-2. These are observations about the source contract. No reader ran.

1. [WP-0127 worker, lines 310–335](../WP-0127/worker127.py#L310-L335) enters the [document path, lines 32–66](../WP-0127/document127.py#L32-L66). Each window renders three pages via [raw113, lines 21–26](../WP-0113/raw113.py#L21-L26) and [WP-0086, lines 44–61](../WP-0086/inputs.py#L44-L61). The [worker protocol, lines 16–46 and 139–156](../../../workers/local_ocr/local_ocr/protocol.py#L16-L46) sets a 300/72 render scale from PDF points to pixels, disables cropping and sets base size 1024.
2. [The worker, line 170](../../../workers/local_ocr/local_ocr/worker.py#L170), calls infer_multi. [The archived model, lines 1064–1123](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1064-L1123), builds image inputs before generation. [Lines 531–580](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L531-L580) pad each RGB page into a 1024 × 1024 square. The 640-pixel tile branch is inactive. Constant-color margins belong to the square, outside the source page. Here each pad channel is int(0.5 × 255) = 127. A grayscale threshold below 128 applied blindly to the padded square could call padding ink.
3. [The encoder, lines 645–709 and 1003–1043](../../../research/astra/sources/hf-deepencoder.py.txt#L645-L709), starts with 16 × 16 patches at stride 16, then uses two stride-two, kernel-three, padding-one convolutions. Each latter stage gives floor((n + 2 − 3)/2) + 1 = ceil(n/2) positions per axis. Hence 1024 → 64 → 32 → 16 with nominal spacing 64 padded pixels. Overlapping filters and global attention prevent interpreting a final feature as evidence confined to one disjoint 64-pixel strip. [Model lines 765–778](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L765-L778) yield 256 spatial positions, 16 row markers and one view marker per page. A row marker is a learned vector. Neither those 273 slots nor the row-major traversal locates the printed baseline of a line.
4. [Spacing127, lines 31–42](../WP-0127/spacing127.py#L31-L42), selects the [WP-0124 guard, lines 66–144](../WP-0124/probe124.py#L66-L144). Its keys trace via [probe123](../WP-0123/probe123.py#L15) to [probe118, line 24](../WP-0118/probe118.py#L24). [Model lines 1162–1176](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1162-L1176) call the repeat and page guards on generated logits. The immediate choice can change subsequent history. It provides no new pixel coordinates, sampling rate or unequal line intervals.

## Where a ratio can mislead

For source arclength s and estimated height H(s) > 0 in pixels, travel in line heights is Δᵢ = ∫ ds/H(s) over cell i. The [WP-0135 proposal](../WP-0135/protocol.md#what-reaches-the-learner) compares uniform travel with a genuine label-independent alternative, both covering the same line with T = 128 consecutive positive intervals. Across at least two ink-bearing cells require 2 max Δᵢ ≥ 3 min Δᵢ. At least ceil(4 × 128/5) = 103 of 128 lines must qualify **in each development family and gap**. Invalid maps count against coverage. Any grid used must preserve support. This is an opportunity screen, separate from accuracy.

[WP-0130 row projection](../WP-0130/lines130.py#L15-L39) locates rectangles. [Reader preparation and strides](../WP-0130/reader130.py#L42-L85) then resize a w × h crop to height 32 and real width S = ceil(32w/h), append (−S) mod 4 white columns and emit T = ceil(S/4) frames. [WP-0131](../WP-0131/read131.py#L18-L21) passes one crop to that preparation. [WP-0133](../WP-0133/boundary133.py#L18-L32) pools vertically, preserving horizontal columns. [Its crop loop](../WP-0133/evaluate133.py#L41-L59) reads separate boxes and joins strings. [WP-0134](../WP-0134/evaluate134.py#L34-L54) changes box grouping and height. Different scales across separate calls do not create one recurrent line with known travel through the omitted gaps.

For a diagnostic accounting convention take resized bins [4j,min(4j+4,S)), j from zero through T−1. Pull edges back by w/S, keeping fractions. At H = h, each full bin represents 4w/(Sh) line heights. Rounding S changes this common factor. A last bin of r = S−4(T−1) real columns represents rw/(Sh). These bins partition nominal source travel. The reader emits overlapping features and never supplies these bins or an explicit last-cell duration to a liquid layer.

The diagnostic checked every allowed integer S from 1 to 4096. Only 508 < S ≤ 512 yields 128 frames. Hypothetically placing ink in every bin gives the following exact ratios.

| Real columns S | Added pad | Last real width r | All bins | Full bins only | Meets 3/2 including end |
| ---: | ---: | ---: | ---: | ---: | --- |
| 509 | 3 | 1 | 4 | 1 | Yes |
| 510 | 2 | 2 | 2 | 1 | Yes |
| 511 | 1 | 3 | 4/3 | 1 | No |
| 512 | 0 | 4 | 1 | 1 | No |

A single short ink-bearing terminal cell can meet the literal ratio without any interior variation. Retain the official ratio and flag dependence on the terminal cell separately. Do not infer an ink distribution, a fresh pass count or a need for feedback from those four integer cases.

## Constructed controls and the next observation

The [committed diagnostic](https://github.com/jackgumpe/eledgercare/blob/b68d6c9c22421bddd4f36b86ccc356adc9347c8d/docs/research/WP-0137/geometry137.py) uses exact rational widths divided by piecewise constant heights. Boolean flags are synthetic. Every valid example has 128 cells. The controls illustrate what an estimator could mistake for travel.

- Constant widths and variation confined to white cells both return 1. One ink cell leaves the ratio undefined. A 16-pixel white gap at stride four already occupies four steps.
- Alternating widths 3 and 5 at height 32 give 5/3 on the same 512-pixel extent as uniform fours. This invented warp tests sensitivity only. Widths 4 and 6 give the inclusive boundary 3/2.
- Widths 3 and 5 with corresponding heights 24 and 40 both give 1/8. Local magnification can cancel. Conversely width four with heights 32 and 16 gives ratio 2. Measured height changes or estimation error alone can produce the contrast.
- A 192-pixel line divided evenly has width 3/2. In half-pixel units the ratio is 1. Flooring the edges alternates one and two pixels and returns 2. A short list, zero width and wrong extent were rejected.

Autoregressive outputs and parallel queries specify how to decode. Neither supplies the missing source map. Before revisiting the decision, identify an actual acquisition or rectification path, retain inverse fractional edges, source support and a label-independent height estimate including gaps. Verify no overlaps, omissions or padding, record per-cell ink flags before resampling and repeat the ratio under plausible threshold and height errors. Preserve all lines, count terminal-only cases and publish the distributions per family and gap. The opportunity would reopen with reproducible unequal travel over ink meeting the proposed screen. Its value to recognition would still require the separate matched comparison. No prior reader, training or deployment is released.

Signed by eld-field-geometry, WP-0137 /005. Base `dfd4803ccecbb2e1adaeca9ab6b8a4876e558812`. From the repository root with CUDA hidden and one CPU thread, run `python3 -I -B docs/research/WP-0137/geometry137.py`. The 25-file digest binds the inspected texts. Static inspection establishes the paths and manually transcribed constants. The script checks identities and arithmetic without executing them.
