# Can a wrong operand look exactly like a rounding change?

**Yes. Test the operands before tuning a reduction tree.** In [trial 6](../WP-0105/evidence/trial-6.json), the first grid discrepancy on `forced-one` occurred at gate offset 1,863. Dividing by 896 gives zero-based slot 2, output 71. The [route](../WP-0105/fixtures.py) selects expert 4 there. The width-one [reference](../WP-0105/resident.py#L69-L89) stored BF16 word `bd31`. The [grid](../WP-0105/slot.py#L13-L33) stored `bd30`. Paired interaction is unnecessary for failure. [Trial 7](../WP-0105/evidence/trial-7.json) contains no grid timing.

## Two ways to produce those words

Consider a synthetic 1,280-term dot product with inputs all one. At indices $0,128,256,384,512$ put BF16 weights

$$
1,\quad -2^{-27},\quad -1,\quad -176/4096,\quad -1/8192
$$

and zeros elsewhere. Assume FP32 operations and final BF16 storage, both nearest with ties to even. All products are exact. These indices land in one 128-lane accumulator column in the source grid. In ascending order the second term vanishes when added to one. Subtracting one leaves zero. The last two terms give $-353/8192$, halfway between $-177/4096$ and $-176/4096$. The even endpoint wins, giving `bd30`.

Cancel the unit terms first. The extra $-2^{-27}$ survives, taking the sum two FP32 spacings below the midpoint and giving `bd31`. **Keep this second tree and substitute weight 129 for 128.** The missing term again gives `bd30`. The [old markers](../WP-0105/challenge105.py#L226-L249) put zeros at both weight addresses. They would also miss a swap of output coordinates 70 and 71 because all outputs of the projection carry the same marker. Both are counterexamples to identifying arithmetic from the observed words. Neither is a finding about loaded code or the original operands.

## A nonuniform test independent of summation order

Test each projection directly on a disposable bank, injecting the product input to down. Let $m=0,1,2$ denote gate, up, down. The matrix dimensions $(N,K)$ are $(896,1280)$ for gate and up, $(1280,896)$ for down. Expert $e$, output $n$ and input $k$ are zero-based. Assign each weight a logical address and test its four base-128 digits on separate passes $h=0,1,2,3$.

$$
a=((64m+e)N+n)K+k,\qquad W^{(h)}_{e,n,k}=1+(\lfloor a/128^h\rfloor\bmod128).
$$

For flattened slot $q=6r+j$ in row $r$ and gate slot $j$, the source input index $u$ is $r$ for gate and up, $q$ for down. Set only input column $c$ of each vector nonzero, to $256^u$. Expect $256^u W^{(h)}_{e,n,c}$ in output slot $q$, coordinate $n$. Every digit is an integer 1 through 128. Scaling by a power of two stays exact through BF16 even at $u=11$ and the scale ranges are disjoint. A single nonzero product makes every FP32 sum order exact. Since $3\cdot64NK=220{,}200{,}960<128^4$, the four words identify the row and weight uniquely under a stable single-address substitution.

Compare every output word against this integer construction and the width-one reference. At expert 4, gate output 71, column 128, the unscaled signature is $(1,72,30,3)$. Column 129 begins with 2. Output 70 has second digit 62. Test those first, then both ends of each 128-wide tile, both widths, and changing routes including `aligned` to `reverse`. Refill the same buffers in stream order, fence before inspecting and reusing them, check the original route validity and poison outputs between launches. One projection bank of 64 BF16 matrices takes $64NK\cdot 2/2^{20}=140$ MiB. Reuse the synthetic allocation between projections. No second model bank is needed.

**Limits.** An input shift can mimic the opposite weight shift. A common permutation of both vectors preserves exact dots. For a failing lane compare the input and weight values separately against independently indexed bytes, and check the output destination. Reproduce without instrumentation because a trace can change generated code. For a dense control set every input to one and $W_{n,k}=(-1)^{n+k}$, doubling column zero. Both widths $K$ are even. Every partial sum is an integer of magnitude at most $K+1$. Each output must be $(-1)^n$. A single omitted or duplicated term changes it. Multiple errors can cancel.

## Where does a fresh error enter?

The [seven stage counts](../WP-0105/challenge105.py#L164-L186) on `w02-1002` are $(0,0,0,0,1,0,0)$. All product words agree, yet one down word differs. Propagation of changed product bytes alone cannot explain this round. The discrepancy is already invisible after weighting, summing and casting. A check of the final output would miss it.

For each round let $P_i$ be the full BF16 product and $D_i$ the isolated down operation for $i=0$ reference or $1$ grid. Hold IDs, bank and slot order fixed. Compare all four $D_i(P_j)$ bitwise. A difference between rows of this table at fixed $P_j$ implicates the down path. A difference between columns at fixed $D_0$ demonstrates propagation through native down. Both effects can coexist or mask each other. The archive reports only mismatch counts and commitments for the diagonal comparison. When $P_0=P_1$ this suffices. Otherwise inject both products separately, and similarly reset activation, multiplication and ordered combination with identical operands, preserving their native singleton and candidate shapes. Never waive a changed stage because another stage agrees.

**First decision.** On a separately released singleton run the exact column-128 test and the five-term witness. An exact-control failure rules out FP32 reassociation alone. If it passes, compare the loaded operands and pre-store FP32 sum on the failing coordinate where observable. If the native accumulator is inaccessible, leave that distinction open. Agreement before storage moves the inquiry to conversion or output placement. Equal operands and different sums justify testing explicit arithmetic orders. Clean probes do not establish general equivalence. Keep the [full strict gate](../../coordination/WP-0105/plan.md) before timing.

Source snapshot `413f736c267f4614aaf9597f29f3bf8cd7c94e74`. I authored the WP-0105 route fixtures. The scheduling implementations and marker arithmetic were separate work. This is an offline proposal.
