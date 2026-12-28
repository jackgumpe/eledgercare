# Does the gain survive a second projection?

[WP-0108](../../research/WP-0108/findings.md) reduced median routed time by 11.3–12.6% against packed while matching all seven stages. That observation applies to replacing the gate inside a selected expert. Does swapping the identically shaped **up** matrix preserve every checked word too? Does this substitution still help after the gate has already changed? The second question is primary. We retain the direct control because it needs substantially less storage.

## Which computation changes?

Only the first routed layer is replayed. Let $R\in\{1,2\}$ be the physical row count, $r=0,\ldots,R-1$, $s=0,\ldots,5$ one of six slots and $e=I_{rs}$ the selected expert in $0,\ldots,63$. Row $r$ of the BF16 input $X$ contains 1,280 values. For $p\in\{g,u\}$ the gate or up bank $W^p$ has shape $64\times896\times1280$. For output $j=0,\ldots,895$ the baseline is the observed BF16 word of the native one-row linear operator

$$
Y^p_{rsj}=\mathcal L_{\rm native}(X_{r,:},W^p_{e,:,:})_j .
$$

The implementation hypothesis uses the same arithmetic on each bank independently. For $i=0,\ldots,1279$ define $t_i=\operatorname{RN}_{32}(W^p_{eji}X_{ri})$. Rounding is nearest, ties to even, to FP32 or BF16 as indicated by the subscript. Define $a\oplus b=\operatorname{RN}_{32}(a+b)$. Lane $\ell=0,\ldots,31$ starts at $a_{\ell,0}=t_\ell$ and accumulates

$$
a_{\ell,h}=a_{\ell,h-1}\oplus t_{\ell+32h},\qquad h=1,\ldots,39.
$$

Set $v_{\ell,0}=a_{\ell,39}$. At merge level $h=1,\ldots,5$ let $d_h=32/2^h$. For the surviving lanes $0\leq\ell<d_h$,

$$
v_{\ell,h}=v_{\ell,h-1}\oplus v_{\ell+d_h,h-1},\qquad
\widehat Y^p_{rsj}=\operatorname{RN}_{16}(v_{0,5}).
$$

Every column has a unique quotient and remainder on division by 32. The first fold covers each column once. Merging two disjoint sets at each level doubles coverage until lane zero covers all 32 stripes. The retained stripe order follows the descending XOR shuffle distances 16, 8, 4, 2, 1. This proves coverage and order for this program. Equal dimensions alone cannot guarantee agreement with the native implementation. Test each matrix at its own addresses, inputs and outputs. Exceptional inputs, subnormals and signed zero are outside any general claim.

For example, with $t_0=2^{26}$, $t_{32}=-2^{26}$ and $t_{33}=1$ and all other terms zero, lane zero cancels first and lane one preserves one. Combining the last two terms first loses the unit to FP32 rounding. In an extreme downstream case, a zero gate makes the SiLU activation zero, hiding a finite up error from the product. This is why even a single intermediate mismatch disqualifies an arm, regardless of the final output.

| Schedule | Gate | Up | Down | Source |
| --- | --- | --- | --- | --- |
| packed | native | native | native | packed bank |
| direct | native | native | native | original expert tensors |
| gate | 32 stripes | native | native | packed bank |
| up | native | 32 stripes | native | packed bank |
| both | 32 stripes | 32 stripes | native | packed bank |

Each custom call reads its own packed bank in place. The two calls remain separate. Native operations use the earlier staging path. With $G=Y^g$, $U=Y^u$, preserve the rounded native SiLU of $G$, multiply element by element by $U$, then apply native down ($896\to1280$), route weights, reduction and shared addition as before. If both projections match their baseline bits and the remaining deterministic mappings and inputs stay identical, substitution into each succeeding operation proves equality at the remaining stages. Correct addressing, distinct output storage and unchanged capture order are essential premises. The joint replay and split single-row executions both have to pass.

One custom call removes a selected-weight copy of $6R\cdot896\cdot1280\cdot2$ bytes, or $13.125R$ MiB, while retaining the weight reads. Two remove $26.25R$ MiB of logical staging per replay. Peak allocation can stay unchanged because native down still needs a staging buffer of the same size and three packed banks occupy 420 MiB. No physical bandwidth saving follows from this count.

## Exactness, errors and scope

The [WP-0108 proof and fixtures](../WP-0108/plan.md), [WP-0105 stage equations](../WP-0105/plan.md) and [WP-0107 transfer and inspection rules](../WP-0107/plan.md) at `1cbc70f53609c76d4f98c988e8a194c13bdc648a` remain in force except for the schedules, regression scope, emitted binary check and clock below. The unmodified kernel and its launch guards come from [gate108.py](../../research/WP-0108/gate108.py). This is an isolated Linux experiment using one frozen checkpoint and GPU. No candidate supplies tokens to generation.

1. Reproduce the startup and both synthetic three-page route histories (w09 and w02) with six original controls, retaining discarded proposals. Enforce the earlier raster, exact token, tensor, position and reference checks. Preserve signed ID guards, tags, poison, input checks and recovery for all six invalid cases per schedule.
2. Require normalized PTX and **the chair's offline cubin digest** to match the two live grid widths at the same source location. Test the signed example, 22 earlier numerical probes, the same 4,096 cancellation triples and the same 33,410 store challenges from WP-0108. This is a repeat of known inputs. The two new uses are challenged with their own actual weights and route inputs. Only 12 experts get the complete synthetic address sweep. The other 52 get spot columns.
3. Independently measure graph resources after one warm cycle, in direct, packed, gate, up, both order for both cycles. Require native routed payload hashes. Report Torch incremental peak allocation and reservation in MiB above each arm's starting level, including both widths, source preparation, capture and cleanup. Compare memory only at comparable starting allocations with full return. Driver pools and model loading are excluded from this comparison.
4. On all 2,070 natural rounds and 16 forced cases, compare gate, up, SiLU, product, down, weighted output and final addition to the native reference as BF16 words. Require the historical native digests. Test joint and split execution on every pair. Check each of the 139 old gate and 136 old up errors directly in both the corresponding single replacement and the combined version. A case can contain both a gate and an up witness. Count the 550 checks as two uses of 275 selected coordinates. Their selection deliberately favors previous errors.
5. Guard failure, unsafe resources, control drift, invalid acceptance, deadline breach, runtime error or timed divergence stops the series. A numerical failure removes that schedule from eligibility. A common custom diagnostic failure removes all three substitutions. Withhold all comparative timing unless all five schedules pass. Report the first fault, denominators, incomplete or withheld observations explicitly. No dropping cases or automatic retries. A completed worker alone does not establish a positive result.

## Clocks and decisions

For each changing sequence preserve the original order within population. The populations are short w09 singles (100 rounds), dense w02 singles (571), short pairs (73) and dense pairs (1,326). Separately repeat the first input of each population 32 times for a cache control. A pair is one routed round. Keep discarded proposals. Never pool repetitions with changing inputs.

After an unscored warm pass use ten blocks indexed $b=0,\ldots,9$. Rotate the table order left by $\lfloor b/2\rfloor$. On pairs append the five split methods in the same order. Reverse the entire list for odd blocks. Every single-row method visits each position twice. Every joint and split pair method visits each of the ten positions once. Each even block has its exact reverse adjacent. This balances ordinal position but cannot eliminate thermal drift or every predecessor effect. Clocks include copies, graph submission, validity readback, retention and completion fences with the bank resident. Check every timed output outside the clock. Exclude setup, route selection, shared branch and the rest of generation.

Let $T_{b,A}$ be the elapsed nanoseconds for schedule $A$ on $N$ rounds in block $b$. Report $\operatorname{median}_b(T_{b,A})/(1000N)$ microseconds per routed round. For candidate $A$ against control $C$, the elapsed reduction is $1-\operatorname{median}(T_A)/\operatorname{median}(T_C)$. Define the paired difference $\Delta_b=T_{b,C}-T_{b,A}$ and $S$ as the greater of the two within-method ranges. Require all ten differences positive and $\operatorname{median}(\Delta)>S$ for a win. A loss uses the symmetric negative condition. All other outcomes are unresolved. Ten savings of 3 µs with 4 µs spread fail. Changing from twelve to ten blocks preserves the balanced design for five methods. These are operational screens, without confidence guarantees.

The **primary** test is both against gate. An additional win needs a win in every changing population. A loss falsifies a uniform gain and any unresolved population leaves that claim unsupported. The transfer test is up against packed. Report every pairwise joint comparison, including both against up and gate against packed, and joint versus split within each arm on pairs. Never infer a total decoder gain. Each substitution can affect launch count, cache, arithmetic and buffer lifetime together.

As a descriptive check calculate the change in the saving from adding up, separately by block,

$$
I_b=\frac{(T_{b,\mathrm{gate}}-T_{b,\mathrm{both}})-(T_{b,\mathrm{packed}}-T_{b,\mathrm{up}})}{1000N}.
$$

Report its median and full range in µs per round. Zero is arithmetic additivity of the two observed savings within a block. For packed, gate, up, both times of 220, 190, 195, 170 µs per round, adding up saves 25 alone and 20 after gate, so $I_b=-5$ µs. Both can beat gate despite diminishing returns. An interval spanning zero cannot establish a consistent interaction. This comparison does not identify a cause.

[Assignment and ownership](assignment.md) · One reviewed candidate, one exclusive supervised worker, 12 slots and the existing WP-0108 runtime, model, disk, memory and return limits. /004 reviews the source before release. /005 reconstructs results. The chair records disposition separately.
