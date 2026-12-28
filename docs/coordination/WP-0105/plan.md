# Can dynamic expert scheduling leave the CPU on this Linux model?

Test capability before selecting another architecture. On each new row the native [layer](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L824) returns 64 integer counts to the CPU and loops over nonempty experts. [WP-0104](../../research/WP-0104/device.md) proposed scheduling by original gate slot instead. The alternative favored in independent review was pairing fixed feed-forward work first. Jack selected the GPU test because capability evidence has value even at a loss. This experiment isolates one real routed layer. The output can never enter a generated window.

## Which work can be moved?

Use zero-based layer 1, the first of eleven routed layers. At a given predictive round there are $R=1$ or $2$ physical rows, indexed by $r$ starting at zero. In each row six ordered slots $j=0,\ldots,5$ hold distinct expert IDs $e_{rj}\in\{0,\ldots,63\}$ and FP32 weights $w_{rj}$. The observed BF16 input $x_r$ has 1,280 coordinates. The model computes each gate separately by its own singleton projection, softmax and selection. Keep those records fixed in the timed segment. Check them again during the live audit. A forced record uses the input and slot weights of the first short pair with prescribed IDs instead.

For expert $e=e_{rj}$ the two input matrices $G_e,U_e$ are $896\times1280$ and $D_e$ is $1280\times896$. Let $b$ denote a round to BF16. The native computational boundaries and desired results are

$$
g=b(G_ex_r),\qquad u=b(U_ex_r),\qquad
h=b(\operatorname{SiLU}(g)),\qquad p=b(h\odot u),\qquad d_{rj}=b(D_ep).
$$

$$
z_r=b\left(\operatorname{sum}_{j}^{\mathrm{native}}\left(w_{rj}\operatorname{FP32}(d_{rj})\right)\right),
\qquad y_r=b(z_r+\operatorname{shared}(x_r)).
$$

Use the original width-one FP32 multiplication and reduction shape. These equations specify storage boundaries. They do not fix the internal order of multiply-adds in a projection. A sum in finite precision can change when reassociated. In FP32, adding 1 to $2^{25}$ rounds to $2^{25}$. Subtracting $2^{25}$ next leaves zero. Cancelling the two large operands first leaves one. A mismatch in even one intermediate rejects the corresponding design for timing here.

The native implementation sorts slots by ID, computes the expert outputs and scatters by that permutation. The paired CPU control returns both count rows together and does this independently for each. In a device graph, let $q=6r+j$. The inverse is $(\lfloor q/6\rfloor,q\bmod 6)$. Thus every slot is assigned once, regardless of the intersection between rows. One graph gathers weights then calls the singleton projections. A second graph reads the bank in a custom projection grid. Both preserve slot order. This proves the mapping conditional on faithful indexing and equal arithmetic. It cannot establish numerical equivalence on hardware.

If rows choose [5,3,7,8,0,1] and [9,4,6,2,3,5], two experts are common. There are ten distinct experts and twelve evaluations. Slots 0 and 11 both select 5. An identity expert on inputs 1 and 2 returns different values, so copying the first result into both slots is wrong. The packed bank costs $64\cdot3\cdot1280\cdot896\cdot2=440{,}401{,}920$ bytes. Gathering twelve full expert sets materializes 82,575,360 weight bytes per pair, before rereads. These are logical sizes. Actual memory traffic remains unknown.

## What will count as a demonstrated capability?

1. Repeat the [WP-0103 audit](../WP-0103/plan.md) on w09 and w02 with the same stock warm-up, device checks, two serial controls and predictive P. Compare every retained field, staged digest, verdict, position digest and round to the prior same slot. Observe P only with disposable hooks. Record ordered IDs on all eleven layers and layer 1 input, weight and output commitments. Exclude prompt rows. Count each proposed pair once per layer even on a discard or a first-row stop. Report a seven-bin histogram of intersection sizes separately for each window, including its denominator.
2. Reproduce all 3,469 layer 1 rows in their original 2,070 rounds including 1,399 pairs. Check live singleton gate indices and weights, the bank reference against the native routed reduction, and the combined result against the actual captured layer output. The control for each candidate is the per-slot singleton bank calculation checked against those native endpoints. Validate forced cases separately across all 64 experts, overlaps zero through six and permuted slots. No estimate of natural incidence comes from forced routes.
3. Capture each schedule once at each width on a private CUDA stream after three eager calls. Refill fixed buffers and replay without a CPU route read. The graph checks range and uniqueness, clamps before addressing and returns one validity flag after dispatch. Reject invalid records before using any value. The CPU still submits work, checks status and fences. Native control and diagnostic inspection may read IDs. This is a device scheduling test, with no claim of a fully autonomous GPU decoder.
4. On every valid case compare BF16 bit patterns for $g,u,h,p,d,z,y$ at every coordinate, including a split replay of both singleton graphs on pairs. Store per-case commitments and mismatch counts by stage. Log the first differing words. Any difference excludes that entire device design from timing, including its split path. The paired counts control claims exactness for $z$ only. Record its own independent failures. A faulty control, invalid acceptance, exception, timed divergence, incomplete series or guard trip withholds performance conclusions. A completed series can reject both designs. No retry or alternative kernel inside this release.

## How much work remains on the critical path?

The endpoint is synchronized wall time on the resident worker from fixed device inputs, IDs and weights through the independent routed outputs $z$. Charge copies, validation, scheduling, projection, reduction, any graph output clone and stream completion. Gate selection, shared network, attention, generation, audit and teardown are outside this endpoint. Record packing and capture with warm-up separately. An improved graph could benefit serial generation too. Compare each twelve-slot call to its own two six-slot calls as well as the native pair. The former also changes copy and status costs. A disjoint gain cannot arise from reusing a common expert. No design here implements explicit shared-tile reuse.

Time the first single, hit and miss per window and the first forced pair at each of zero, two and six common experts. Each case gets one untimed warm block followed by eight matched blocks. Each arm performs 16 calls per block, one stream synchronization at either end, and verification of all 16 outputs afterwards. Rotate the order every two blocks and reverse the second of each pair. For block durations $a_i$ (control) and $c_i$ (candidate) in ns let $d_i=a_i-c_i$ and $V$ be the larger within-arm range. Call a case faster only if all eight savings are positive and their median exceeds $V$. Apply the symmetric rule for slower. Anything else is unresolved. For instance, eight 30 versus 10 blocks give a median saving of 20 above zero variation. A 20 versus 10 median with a range of 10 fails the strict test.

Report median block durations divided by 16. These repeated-input segment averages do not measure cold latency or page throughput. Treat each case separately. One contradictory case defeats a claim of consistent improvement. Prefer a full-window proposal only after numerical survival and evidence of a material segment gain. A loss or parity failure leaves the independent fixed-weight proposal available.

## Scope and handoff

[Assignment and base](assignment.md) · [Linux contract](../../research/WP-0103/design.py) · [Decoder step](../../research/WP-0100/transaction.py) · [Observer and guards](../../research/WP-0105/page_worker.py) · [Experiment](../../research/WP-0105/challenge105.py) · [Order and decision rule](../../research/WP-0105/protocol105.py). Run the standard-library check with python3 -I -B docs/research/WP-0105/check.py. The preflight, CPU commands, exact source, independent review, private paths, limits and lease interval belong in the separate release. The sole coordinator binds one series after acceptance. No code or data enters production.
