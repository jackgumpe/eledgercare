# Can one warp per output finish the expert without staging any selected matrices?

[Gate and up together](../../research/WP-0109/findings.md) saved time on all four changing populations, leaving one native down call for each selected expert. Does replacing this last projection preserve every checked BF16 word and further reduce elapsed time? The shape reverses and each slot now needs its own inputs. A row-wise implementation of the old input address would silently read the wrong vector.

## What changes mathematically?

Use the unchanged route, input, gate, up, SiLU, product, weighted combination and shared addition defined in [WP-0105](../WP-0105/plan.md) and [WP-0109](../WP-0109/plan.md). Those plans, the [WP-0107](../WP-0107/plan.md) crossed comparison and the [WP-0108](../WP-0108/plan.md) native tree argument at `c0b2c048be3c3b73b7d9ecdd0cba7ea287753c24` apply except for the down projection, diagnostics, arms and clock defined here. All live comparisons are shadows after generation in layer 1, the first routed layer. The stock model remains the oracle.

Let $R\in\{1,2\}$ be the physical row count, $0\le r<R$, $0\le s<6$, $q=6r+s$, and $e=I_{rs}\in\{0,\ldots,63\}$ the selected expert. Explicit guards reject duplicate IDs within a row and invalid signed IDs before results can be used. Write $\operatorname{B}$ for round to nearest BF16, ties to even. With BF16 gate and up results $G,U$ and native rounded SiLU, form the unchanged product and reference down call

$$
P_{rsi}=\operatorname{B}\big(\operatorname{SiLU}_{\rm native}(G_{rsi})\,U_{rsi}\big),\qquad
D_{rsj}=\mathcal L_{\rm native}(P_{rs,:},W_{e,:,:})_j .
$$

The bank $W$ is BF16 $64\times1280\times896$, $0\le i<896$ is an input and $0\le j<1280$ an output. The custom dot for a fixed $(r,s,j)$ uses BF16 elements at contiguous offsets $896q+i$ and $(1280e+j)896+i$, writing to $1280q+j$. One warp owns each output. For $\ell=0,\ldots,31$ let $t_i=\operatorname{RN}_{32}(W_{eji} P_{rsi})$ and $a\oplus b=\operatorname{RN}_{32}(a+b)$, rounded separately to nearest FP32, ties to even. Use

$$
a_{\ell,0}=t_\ell,\quad a_{\ell,h}=a_{\ell,h-1}\oplus t_{\ell+32h}\quad (1\le h\le 27),\qquad v_{\ell,0}=a_{\ell,27},
$$
$$
v_{\ell,k+1}=v_{\ell,k}\oplus v_{\ell\ \mathrm{xor}\ 2^{4-k},k}\quad(0\le k<5),
\qquad \widehat D_{rsj}=\operatorname{B}(v_{0,5}).
$$

Division by 32 gives one lane and one visit for each of the 896 input indices. Each merge flips a previously fixed bit of the lane number, joining two disjoint groups of equal size. Lane zero therefore covers all 32 stripes after five merges. The largest bank offset is $64\cdot1280\cdot896-1=73{,}400{,}319$, within signed 32-bit indexing. Division by 1,280 and then six reconstructs one $(r,s,j)$ from every output offset. Disjoint aligned buffers and the per-slot stride matter. If slots 0 and 1 read the same unit matrix row and different first entries 1 and 2, reading the first product for both gives 1 twice. Different products can occur even for the same expert across rows. One-hot sweeps alone can miss an accumulation bug.

For example, set $t_0=2^{26},t_{32}=-2^{26},t_{33}=1$ and other terms zero. The stripe cancels before the final unit enters, giving 1. Combining the negative and the unit before cancellation loses the unit. The reduction order is a hypothesis about the native kernel. Coverage proves neither native equivalence on arbitrary data nor stability under a changed compiler. Test emitted arithmetic and live outputs. Exceptional values, subnormals, signed zeros and unseen shapes are outside a universal claim.

| Schedule | Gate | Up | Down | Source |
| --- | --- | --- | --- | --- |
| packed | native | native | native | packed |
| direct | native | native | native | original expert tensors |
| both | 32 stripes | 32 stripes | native | packed |
| down | native | native | 32 stripes | packed |
| all | 32 stripes | 32 stripes | 32 stripes | packed |

Each custom projection reads from its own packed bank. The three separate calls retain all intermediate BF16 values. If all projected words agree and the other deterministic operations receive the same values in the same order, substitution proves equality downstream. A zero router weight can hide a faulty expert from the final sum. Test intermediate and final words independently. Concatenate the individual products in slot order before custom down, preserving the same BF16 boundaries.

Replacing down removes $6R\cdot1280\cdot896\cdot2=13.125R$ MiB of logical selected-weight staging. All three remove $39.375R$ MiB against packed. The input and weight reads remain, as does the 420 MiB resident bank. The graph can reuse storage. Neither peak savings nor memory traffic is determined by the copy count.

## What could fail?

1. Bind the original Linux checkpoint, environment and synthetic rasters. Restore warm-up and all six original generation controls from the two three-page histories w09 and w02. Require exact tokens, tensors, positions and reference digests. Keep discarded proposals and the original signed route guards. Test all six invalid cases and their valid recoveries per schedule.
2. Match normalized PTX and the offline binary digest for both live widths of both custom kernels. Check the signed cancellation example, 22 earlier probes and 4,096 fresh cancellation triples at width 896, with native one-row and competing order checks. Test slot identity, poisoned writes and guards over 12 fully swept experts plus spot checks across the bank. The sweep targets addressing, the triples target arithmetic.
3. Run isolated allocation checks in direct, packed, both, down, all order once to warm, then once to measure. Require native routed payload hashes, include bank preparation and both graph widths through cleanup. Compare Torch peak allocated and reserved bytes above each baseline only for comparable starts and full return. This excludes driver pools and loading.
4. Check all seven stages on 2,070 natural and 16 forced rounds, joint and split on pairs. At the pinned [WP-0107](../../research/WP-0107/evidence/trial-10.json) targets compare gate and up in both and all, down in down and all. There are 139 gate, 136 up and 141 down coordinates, 416 targets across 257 cases, 832 readings. Down uses the old grid on the **native product** to isolate down order. The full old path also changed products. These selected faults serve as regression tests, without prevalence inference.
5. Stop for guard damage, resource or runtime failure, deadline breach, control drift, invalid acceptance or timed divergence. A numerical failure removes the schedule. A common diagnostic failure excludes all three custom schedules. Retain denominators and first failures. Withhold comparative timing unless all five pass. No retries or dropped cases.

## Clocks and decisions

For each changing sequence preserve the original order within population. The populations are short w09 singles (100 rounds), dense w02 singles (571), short pairs (73) and dense pairs (1,326). Separately repeat the first input of each population 32 times for a cache control. A pair is one routed round. Keep discarded proposals. Never pool repetitions with changing inputs.

After an unscored warm pass use ten blocks indexed $b=0,\ldots,9$. Number the table entries from zero. Use the sequence $(0,1,4,2,3)$ shifted elementwise by $\lfloor b/2\rfloor$ modulo five. Append the corresponding split schedules for pairs. Reverse the entire list on odd blocks. Every position sees each schedule once among the five forward shifts and once in reverse, giving two visits per position for singles and one for each pair dispatch variant in the ten-place list. Within each mode the forward modulo differences are $1,3,3,1$. Reversal supplies $4,2,2,4$. Each nonzero difference therefore occurs twice and the five shifts give every possible starting schedule. Every directed neighbor occurs twice within that mode. This does not balance across mode boundaries or eliminate thermal drift. Clocks include copies, graph submission, validity readback, retention and completion fences with the bank resident. Check every timed output outside the clock. Exclude setup, route selection, shared branch and the rest of generation.

Let $T_{b,A}$ be the elapsed nanoseconds for schedule $A$ on $N$ rounds in block $b$. Report $\operatorname{median}_b(T_{b,A})/(1000N)$ microseconds per routed round. For candidate $A$ against control $C$, the elapsed reduction is $1-\operatorname{median}(T_A)/\operatorname{median}(T_C)$. Define the paired difference $\Delta_b=T_{b,C}-T_{b,A}$ and $S$ as the greater of the two within-method ranges. Require all ten differences positive and $\operatorname{median}(\Delta)>S$ for a win. A loss uses the symmetric negative condition. All other outcomes are unresolved. Ten savings of 3 µs with 4 µs spread fail. These are operational screens, without confidence guarantees.

The **primary** test is all against both. An additional win needs a win in every changing population. A loss falsifies a uniform gain and any unresolved population leaves that claim unsupported. The transfer test is down against packed. Report every pairwise joint comparison, including all against direct and down against both, and joint versus split within each arm on pairs. Never infer a total decoder gain. Each substitution can affect launch count, cache, arithmetic and buffer lifetime together.

As a descriptive check calculate the change in the saving from adding down, separately by block,

$$
I_b=\frac{(T_{b,\mathrm{both}}-T_{b,\mathrm{all}})-(T_{b,\mathrm{packed}}-T_{b,\mathrm{down}})}{1000N}.
$$

Report its median and full range in µs per round. Zero is arithmetic additivity of the two observed savings within a block. For packed, both, down, all times of 220, 190, 195, 170 µs per round, adding down saves 25 alone and 20 after both, so $I_b=-5$ µs. All three can beat both despite diminishing returns. An interval spanning zero cannot establish a consistent interaction. This comparison does not identify a cause.

[Assignment and ownership](assignment.md) · One reviewed candidate, one exclusive supervised worker, 12 slots and the existing WP-0108 runtime, model, disk, memory and return limits. /004 reviews the source before release. /005 reconstructs results. The chair records disposition separately.
