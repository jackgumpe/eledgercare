# Will eleven resident expert layers fit and shorten a 48-page read?

[One layer](../../research/WP-0110/findings.md) supported replacing three projections while checking every recorded intermediate. The unknowns are whether that result survives eleven distinct weight banks, whether all eleven fit at once, and whether the saving exceeds setup, synchronization and unchanged work in a full read. The control for the last question is the retained WP-0092 Linux engine. Stock Unlimited OCR 2 supplies the reference output and a second time comparison. Neither the checkpoint nor the decoding policy changes.

## What a replay must preserve

The projection proofs, diagnostic populations and exact inputs in the [WP-0105](../WP-0105/plan.md), [WP-0108](../WP-0108/plan.md), [WP-0109](../WP-0109/plan.md) and [WP-0110](../WP-0110/plan.md) plans at 9e4c9b8fe0a2d14eb04a5846a6f4838333f37f08 apply. Replace their single-layer scope and timing designs as follows.

For layer $l=1,\ldots,11$ after the dense layer, row $0\le r<R$ with $R=1$ or $2$, and slot $0\le s<6$, the unchanged gate selects distinct IDs $e=I_{rs}\in[0,63]$ within each row and FP32 weights $w_{rs}$. The BF16 row $x_r$ has 1,280 features. Each expert has matrices $A_e,B_e$ of size $896\times1280$ and $C_e$ of size $1280\times896$, all specific to that layer. Omitting $l$ for readability, write $L$ for the native one-row linear operation, $b$ for rounding to BF16 and $S$ for the native shared branch. The native output uses

$$
g=L(A_e,x_r),\qquad u=L(B_e,x_r),\qquad
p_{rs}=b(\operatorname{SiLU}_{\mathrm{native}}(g)\odot u),\qquad d_{rs}=L(C_e,p_{rs}),
$$
$$
z_r=b\left(\operatorname{sum}_{s,\mathrm{native}}\left(w_{rs}\operatorname{FP32}(d_{rs})\right)\right),
\qquad y_r=b(z_r+S(x_r)).
$$

Replace only the three calls to $L$. For each output, form $t_i$ by rounding the product at input index $i$ to FP32. With $m$ inputs and $\oplus$ a separately rounded FP32 addition, compute

$$
a_j=(((t_j\oplus t_{j+32})\oplus\cdots)\oplus t_{j+m-32}),\quad 0\le j<32,\qquad
a'_j=a_j\oplus a_{j\mathbin{\mathrm{xor}}h},\quad h=16,8,4,2,1.
$$

Each simultaneous update becomes the next input. Return $b(a_0)$ after five updates. Each index has exactly one remainder modulo 32. The stripes contain 40 terms upstream and 28 downstream. Each merge adds the disjoint set with a new lane bit flipped, so all terms reach lane zero once. Down uses the product of slot $6r+s$, even on repeated experts across rows. Coverage alone cannot prove native rounding. With nonzero terms $t_0=2^{26}, t_{32}=-2^{26}, t_{33}=1$, the stripe cancellation leaves one, while adding the unit to $2^{26}$ first loses it. Old grid failures in layer 1 give 416 further checks.

If the native and replacement projections agree bitwise on **each visited input**, the unchanged nonlinearities, shared addition and other deterministic operations yield identical next states by substitution. Induct on the layer and then the generated position starting from identical native prefill. This implication assumes equal incoming cache state, routing, execution semantics and rounding. A new route or rounding boundary can violate its premise. Finite shadow comparisons cannot establish this for every possible page. Check actual generation separately against serialized stock output.

## Admission and failure rules

Run the same two native controls and one predictive trajectory for each of w09 and w02 as WP-0103. Preserve the physical order, including discarded proposals. Compare routes in all layers and the historical layer-1 tensor digests. The other ten layers get new tensor digests, with original values retained in memory for direct comparison. Require both emitted-code checks, the WP-0110 numerical panel, guarded store suite and the following conditions.

1. Pack distinct copies while retaining original matrices. Compare every matrix as 16-bit words. The payload is $11\cdot64\cdot3\cdot896\cdot1280\cdot2=4{,}844{,}421{,}120$ bytes, or 4,620 MiB. Require 33 stacks, 2,112 comparisons, 22 simultaneous graphs and at least this allocation increase after packing and capture. The 12 GiB native allocator bound leaves at most 7,668 MiB for original storage, graphs, captures, cache, activations and allocator slack. A separate process memory observation includes driver allocations. After graph reset and bank release, live allocation may exceed its initial value by at most 32 MiB. Reserved allocator blocks can persist.
2. In each layer replay the gate and native MLP, compare routed output with the bank oracle and compare final output with the capture. Include 2,070 natural and 16 forced rounds, replay all 1,413 pairs also as separate singleton calls. The 3,499 rows plus 2,826 repeated rows give $6325\cdot31744$ BF16 words per layer across gate, up, SiLU, product, down, combined and final. Invalid signed IDs are clamped for memory safety. A separate validity scalar for range and uniqueness must reject six invalid cases per layer, each followed by successful valid reuse. No tolerance or skipping.
3. Only after all eleven pass, retire these graphs and histories. For a treated document build eleven fresh singleton graphs. Count one native 827-position prefill and exactly the pinned decode count per layer per window. Bind the routed operation on each instance within that window, return a private clone, restore the methods, and reset graphs before releasing storage. A route readback still synchronizes each call. The 12 persistent attention router graphs of WP-0092 are a separate mechanism. Both enhanced engines rebuild those on the first window and retire them on the last.

Any identity, safety or resource failure stops the affected series. No partial timing comparison, retry, arm replacement or silent fallback.

## What counts as faster?

One loaded model, serial passes in order stock, current, all, all, current, stock. Current uses completed block reuse, ordered Entmax and persistent router replay. All adds the qualified routed layers. Each pass reads w01 through w16 in order, 48 synthetic pages and 6,105 generated IDs. Compare every serialized window, all token IDs, order and joined bytes to the original WP-0086 register. The whole elapsed interval starts after the between-pass allocator reset and includes setup, raster creation, generation, validation, publication of the joined result, inter-window supervision and graph teardown. Exclude initial loading, warm-up, qualification and final suite retirement. Window intervals include rendering through output publication and synchronization. Report w02 and the sum of the other 15 separately. These intervals omit work outside the windows.

For a baseline $a$ and candidate $b$ let $T_{ak},T_{bk}$ be seconds in chronological block $k=1,2$, $d_k=T_{ak}-T_{bk}$ and $H=\max_{i=a,b}|T_{i2}-T_{i1}|$. Require both differences positive and $\bar d>H$ for faster. Reverse signs for slower. Otherwise report unresolved. For example, 100 and 102 seconds against 98 and 100 saves two seconds on average but only ties the two-second spread. Primary comparison is all against current. Also compare both to stock. Report $\bar T_i/48$ seconds per page, $2880/\bar T_i$ pages per minute, $\bar T_a/\bar T_b$ speed ratio and $100\bar d/\bar T_a$ percent time saved. Consistent losses refute the claimed saving on this register. Two passes in mirrored order balance linear drift by position but cannot establish confidence, eliminate thermal effects or generalize to new documents.

The minimum decision here is whether the first-layer result survives the other ten and clears this within-run comparison. [Assignment](assignment.md) binds the Linux checkpoint, reviewers and one finite series. The supervisor enforces 118 slots, 600 seconds to start, 420 seconds per slot, 3,600 seconds overall, exclusive compute and disk bounds. No product use follows from a pass.
