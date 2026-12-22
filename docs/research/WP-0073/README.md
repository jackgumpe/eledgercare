# When does skipping nine tenths of the blocks save time?

The [page experiment](../WP-0072/findings.md) found a median paired **increase** of 45.42 ms on a roughly 16.6 s page. Even an isolated sequence with the page's real keys showed little difference. Is the number of blocks a poor proxy for the cost of a summary call, or did managing incremental storage consume a meaningful saving? These mechanisms can coexist. We can change one aspect of the work at a time with the exact builders and synthetic keys. The [plan](../../coordination/WP-0073/plan.md) excludes any further page run.

## What a block count measures

Keep [the WP-0072 equations, masking proof and growth bound](../WP-0072/README.md) at `cb688915a805e26007b0abb760ec836e793fe108`. The following argument changes the timing model only. Positions, layer indices and block numbers start at zero. At decode position $p$, the key prefix contains $p+1$ rows. Each layer has its own 128-component summary vector $h$. Set $b=\lfloor p/32\rfloor$. Blocks numbered 0 through $b-1$ are complete. The last column numbered $b$ is active. For key row $k_i$ within a complete block, using the pinned clamp of 10,000, the summary is

$$
a_i=\operatorname{clip}(k_i^\top h/\sqrt{128},-10^4,10^4),\quad
w_i=\frac{\exp(a_i-\max_j a_j)}{\sum_j\exp(a_j-\max_j a_j)},\quad
m=\sum_i w_i k_i.
$$

The maximum and sums run over the same 32 rows. Finite logits leave at least one exponential equal to one, so the denominator floor in [build](../WP-0070/bench.py) is inactive. No other block enters this equation. The code reduces a tensor of shape [1, width, 32, 128] across selected axes. A single call computes every requested block side by side. At position 320 it can reduce 11 slots in one call. The incremental algorithm reduces just block 9 in one call, retains blocks 0 through 8 and exposes a placeholder at 10. Neither method may reuse a previous token's query scores. The mask admits only blocks at or below $b-4$, and the query can change every step.

There are 363 positions from 279 through 641. Building every step takes 4,356 calls across 12 layers. Caching until a block crossing needs only the first position and 288, 320, …, 640. That is 13 calls per layer and 350 hits. A full refresh (A) reduces 9 through 21 slots including padding. Incremental fill (B) reduces eight complete blocks initially and one at each crossing. Thus

$$
N_A=N_B=12\cdot13=156,\quad
V_A=12\sum_{n=9}^{21} n=2340,\quad
V_B=12(8+12)=240.
$$

Here $N$ counts builder calls and $V$ counts block slots, each carrying 32 key rows after padding. Neither quantity counts GPU kernel launches. In particular $1-V_B/V_A=89.74\%$ is a volume reduction. For an illustrative additive cost $T=NF+Vv+H$, $F$ denotes time per call, $v$ marginal time per slot and $H$ other costs such as storage, padding or waiting. With large $F$, reducing $V$ alone may save very little. Even with positive $v$, extra costs of $2100v$ for B would cancel the entire reduction. The two old times cannot identify these terms. Actual elapsed time can also involve nonlinear shape costs and overlapped work.

## Discriminating controls

Use [the builders](../WP-0072/incremental.py) as written. Generate finite input tensors with CPU seed 7301, FP32 keys and separate BF16 vectors per layer. Match the position schedule and dimensions. The synthetic fixture shares the prefix storage of one contiguous history per layer. The old replay transferred individual snapshots. This tests mechanisms under representative shapes without claiming matching memory locality, weights or application latency.

| Arm | Inputs per layer, in chronological order where applicable | Calls across all layers | Slots |
| --- | --- | ---: | ---: |
| A | Full, real prefix with active rows, original internal padding | 156 | 2,340 |
| P | Full, zero-pad outside the clock, retain the active slot | 156 | 2,340 |
| C | Full, only complete prefixes, widths 8 through 20 | 156 | 2,184 |
| S | Full, pre-sliced newly completed rows, widths 8 then twelve ones | 156 | 240 |
| B | Append, original prefix, including slices, growth, writes and views | 156 | 240 |
| G | Full, once per layer on its last complete prefix, width 20 | 12 | 240 |

P treats its added zeros as present and changes the unused active mean. C omits that column. S lacks historical storage. G uses future keys. All four are diagnostic controls. At each update, the checked complete columns equal the corresponding range of A's last complete prefix in real arithmetic by block independence. The S ranges [0,8), [8,9), …, [19,20) partition [0,20), so G processes exactly the same block data under the same heads. Grouping them changes shapes, input locality, engine reuse and call count. It is infeasible online. If keys change retroactively or a weight depends on a different block, the partition proof no longer applies. Floating point order may also change. Require byte equality on the test device.

Use A minus P for the effect of moving padding out of the loop, including mask, layout and path differences. P minus C tests dropping the final column. C minus S measures narrowing an unpadded reduction at fixed call count. B minus S measures the whole cost of the append path relative to supplying the new segments, including view construction and retained state. S minus G tests call grouping at fixed total volume. S separately removes storage the live algorithm needs. The effects are conditional on this path. Within a round the following accounting identity holds exactly on elapsed times. It carries over to means. Taking separate medians can break it.

$$
T_A-T_B=(T_A-T_P)+(T_P-T_C)+(T_C-T_S)-(T_B-T_S).
$$

## What would change the explanation?

Run one excluded verification round, checking every returned completed range, shape, presence and B's zero placeholder. Then 24 paired rounds. The six rotations of offsets [0,1,5,2,4,3] give each arm every position and each ordered adjacency once. Use the rotations forward then backward and repeat. Check work and the last returned range for each layer after each timed sequence. All calls use one stream with gradients and autocast disabled. Drain before and after each sequence. Time from before creation of the 12 engines through the last drain, excluding input construction, warm-up, result checks, recording and final engine destruction. Also record loop thread CPU time and wall time in the final drain. Thread time can include polling. The final drain cannot recover GPU execution concurrent with the loop.

Compare matched wall times in nanoseconds, positive differences favoring the second arm. Report medians of paired time and fraction saved relative to the first arm, means, ranges and wins out of 24. Call a direction consistent for this fixture if at least 20 pairs favor it and its median is positive in both halves and both relative orders. Call grouping has a large effect if consistent with median saving above 50% of S. A small width effect means the absolute paired median fraction for C to S is below 10%. If grouping fails or narrowing saves substantially more, reconsider the repeated-call explanation. If B does not consistently cost more than S, storage overhead is unresolved. If A to B consistently improves, explain why page and synthetic schedules might differ. These descriptive thresholds discriminate a proportional saving from a small one. They are not statistical equivalence tests. The 24 rounds reuse the same data and machine.

Any wrong value, missing run or guard failure stops interpretation. The CPU-only trace counts dispatched PyTorch operations in the same loop, excluding checks. It cannot count CUDA kernels. In the older page receipts compare A minus B at the 13 updates and 350 other intervals, and at each of the 12 interior crossings subtract the average difference of its two neighbors. This exploratory contrast removes a locally linear trend in paired differences by symmetry. Spikes, asynchronous work or spillover into neighbors defeat that interpretation. The four page pairs are the comparison units.

## Offline reconstruction

Run `python3 -I -B docs/research/WP-0073/check.py` and after publication `python3 -I -B docs/research/WP-0073/report.py`. The latter checks the receipts and rebuilds the timing summary. The chair also uses the isolated WP-0066 interpreter with hidden devices and `check.py --torch-cpu` to check all six tensor paths and count CPU dispatches. These commands cannot recreate a GPU clock or identify individual kernel costs. See [assignment](../../coordination/WP-0073/assignment.md) for custody.
