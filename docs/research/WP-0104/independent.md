# What can two rows share when they select twelve different experts?

**Try the feed-forward weights that both rows always use.** Give long histories a separate challenger that removes repeated conversions. Both have an opportunity even with disjoint routes. I would collect the routing histogram alongside these tests. Expert overlap alone cannot rank them.

In [WP-0103](../WP-0103/findings.md) serial A finished first in every triple. The dense loss of checked-position prediction C cleared variation. The short comparison and the effect of changing original prediction P to C remained unresolved. Both [P](../WP-0100/transaction.py#L44-L88) and [C](../WP-0103/checked.py) already pair normalization and residual work. They still invoke attention and feed-forward paths twice per guess. All three designs start from C's [position assumptions](../WP-0103/position.md).

## Three competing schedules

Let $t$ count emitted IDs, $p=827+t-1$ be the next input position and $n=p+1$ be the history length after row zero. Row zero consumes the last emitted ID. Row one consumes the guess privately. A layer begins with both input rows, each of width $d=1280$. Assume deterministic inference, one ordered stream, private scratch and no side effects from moving a pure projection.

**F · Share fixed feed-forward weights.** After attention and its residual, treat the normalized rows as column vectors $x_0,x_1$. [Layer zero](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L3647-L3656) is dense. The remaining eleven layers have a [shared network](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L722-L748) independent of the six selected experts. For either network,

$$
f(x)=W_d[\operatorname{SiLU}(W_g x)\odot(W_u x)].
$$

$W_g,W_u$ are $m\times d$, $W_d$ is $d\times m$, and $\odot$ multiplies matching elements. [Configuration](../../../research/astra/sources/hf-config.json.txt) gives $m=6848$ at layer zero and $2\times896=1792$ elsewhere. The two shared experts form **one** wide network. Apply each weight to two columns together so one weight tile can serve both. In routed layers complete each original singleton gate and its ordered routed sum $r_j$ in row order $j=0,1$, then add $r_j+f(x_j)$ per row. Preserve casts before each addition and the outer residual. Keep the original inputs alive. Layer zero uses $f$ alone. This replaces 72 fixed linear calls by 36 per attempt, preserving both dot products per output coordinate.

**Q · Share the three main input projections.** At each layer project both pre-attention normalized inputs together for query, key and value. Split into private, correctly laid out singleton results **before** rotary coordinates. Run the [cached path](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L484-L531) twice in original order, including separate output projections. Both inputs exist before the first append. Calling attention itself at width two instead selects [prefill](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L216-L243). Q also removes 36 linear calls, but exposes different matrices and can disturb the router earlier. [WP-0094](../WP-0094/findings.md) timed singleton graph replay in isolation. It gives no paired projection time.

For F and Q each column equals its singleton expression over real numbers. Kernel selection can defeat byte equality. In round-to-nearest-even FP32, summing $2^{24},1,-2^{24}$ from the left gives zero, from the right gives one. All three terms could be exact products of BF16 inputs. Reject either design on a changed intermediate, even if the same token wins.

**H · Convert a shared history once.** The [attention consumer](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L455-L481) converts all keys and values to FP32 twice over the common prefix. Allocate two temporary FP32 arrays of shape $[1,10,n+1,128]$ per active layer pair. Convert the first $n$ positions directly into the prefix views. Row zero attends only to those views. After its checks and the original fork or seed, append row one's rotated key and unrotated value to its private native cache. Convert only that last position into scratch. Row one uses the full length. Preserve singleton masks, bias, softmax and reductions. Release scratch after both consumers finish.

[Out-of-place appends](../WP-0100/transaction.py#L13-L30) preserve the common prefix. Entrywise conversion therefore supplies exactly the original values. Row zero's head stride changes from $128n$ to $128(n+1)$. A hidden contiguous copy could erase the benefit, or the kernel could change. Test a layout-only control that repeats both full conversions at the new strides. Poison the unexposed tail. Any effect on row zero rejects H.

All schedules preserve both width-one score and attention visits for the [position observer](../WP-0103/page_worker.py#L98-L108). Keep page permission, rotary state, router summaries and append checks in row order. At dense choice 1,919, ID 128828 lost to the page marker and was right one choice later. Reusing a rejected tail by token ID would bind it to the wrong position. Discard on miss or first stop. Only a continuing guarded match installs the saved branch through the [original callbacks](../WP-0103/probe.py#L116-L176).

## When could the ranking switch?

Count ideal logical bytes avoided per attempted pair. Assume one BF16 weight read per singleton, one per pair, no hidden copies, equal exposed cost per byte and all other costs fixed. F saves $2\cdot3d(6848+11\cdot1792)=203{,}980{,}800$ bytes. Q saves $2\cdot12\cdot3d^2=117{,}964{,}800$. H avoids one BF16 read and FP32 write for two histories across twelve layers, $12\cdot2d(2+4)n=184{,}320n$. F leads at $n=1000$. H leads at $n=3000$, crossing F at the first integer $n=1107$. Cache hits, launches and layout costs can reverse either ordering. Actual traffic and time remain unknown. [Earlier casts](../WP-0083/findings.md) occupied just 0.54% of sampled host time on other requests.

Let $G$ denote mean prediction minus A in milliseconds, $B$ attempts, $s$ net milliseconds saved per attempt and $K$ extra setup and disposal per request. Holding A, singles and guesses fixed, the new gap is $G+K-Bs$. Include misses and first stops. At zero setup the [tie requirements](../../coordination/WP-0103/budget.json) for short and dense are 17.975 and 8.231 ms from C, 18.301 and 9.813 from P. For C dense, $B=1326$ and $s=8$ still leaves 305.836 ms. Add back any saving from improving A. Measure combinations directly. F can follow routed grouping if the shared contribution is added once. Combining Q with H needs fresh cache and stride checks.

## Separating test

After separate review, capture two dense attempts across all layers, one early and one late, including a rejection. Replay each affected segment against its two singleton calls with the same inputs, lifetimes and final synchronization. Include a split-and-copy singleton control. Compare projection bytes, routed indices and weights, outputs and branch digests. Predict F beats Q and H overtakes F late under the byte model. A reversal falsifies that ranking there. Advance only exact positive savings to a wider sweep. Count every matched whole request from rendering through cleanup on both windows with warmed A, P and C controls. For each window require every paired win over C and A and median savings above the largest within-arm range. Treat missing calls or failed controls as inconclusive and discrepancies as rejection.

Source snapshot `97e0d427aeb063af4d93aad10c3c70d5e2a8323f`. All three mechanisms remain unmeasured.
