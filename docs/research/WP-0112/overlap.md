# How much shared work should start before route validation?

[Eleven](../WP-0111/findings.md) averaged 231.715 seconds on one preloaded 48-page synthetic register over two passes. Each pass checked 67,155 singleton routes. A 1% document saving from these calls alone would require about 34.5 microseconds net per call. Their exposed wait is unknown. In [WP-0103](../WP-0103/findings.md), removing 33,150 position reads on one dense predictive request saved a median 1.667 seconds across four comparisons, below 2.940 seconds of variation. That predictor still lost to serial with 345 discarded rows per layer. Those reads cannot price Eleven's checks.

## Change the dependency

[Replay](../WP-0105/challenge105.py#L83-L113) checks six signed IDs for range and uniqueness on GPU, clamps for safe addressing, computes the routed result and waits for a scalar behind that work. Only then does the [enclosing layer](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L728-L748) launch its shared expert. Both branches need the same immutable input. Only their ordered addition needs both results.

A familiar alternative overlaps transfer with routing. After the original IDs enter the graph slot, record an event. A copy stream waits on it and returns those 48 bytes to a pinned host slot while the caller stream runs the same clamped projections and reduction. On CPU, reject any signed ID outside [0,63] or any already set bit in a 64-bit mask, then set its bit. After each accepted prefix the mask contains exactly its members by induction. This matches the sorted-neighbor test. Wait for this verdict before submitting any shared work.

My alternative also overlaps **host submission** with that transfer. Submit the first $k$ pure [shared operations](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L518), check the receipt, then submit the rest on success. Keep both compute branches on one stream. This needs an enclosing forward wrapper beyond [Eleven's hook](../WP-0111/banks111.py#L107-L132). Preserve its ownership and shape checks, native prefill, exactly one shared evaluation, operands, precision and order. Require successful routed completion via an event before cloning and adding. Only private arithmetic can run ahead. Observable hooks or mutable inputs defeat this premise. This targets exact execution without predicting tokens or changing quality.

## Choose the cut by bounding failed work

Use illustrative ticks. Pay setup $E$ first. From simultaneous dispatch let routed completion be $R$, receipt availability $D$ and CPU check cost $V$. For $m$ shared groups in order, let $h_j,g_j$ denote CPU issue and GPU service durations, $H_j=\sum_{i=1}^j h_i$, $H_0=0$. With one issuer and fixed services independent of the cut, CPU blocking costs $L_k=V+\max(0,D-H_k)$. GPU completion times satisfy

$$F_0=R,\quad F_j=\max(F_{j-1}, H_j+\mathbf{1}_{j>k} L_k)+g_j.$$

Each group needs both submission and a free GPU. With final host issue cost $a$ after routed completion, time to start the join is

$$T_k=E+\max(F_m,\max(R,H_m+L_k)+a).$$

Invalid IDs instead drain at $B_k=E+\max(F_k,\max(D,H_k)+V)$. Moving the check later can only advance submissions, hence cannot increase $T_k$. The already issued prefix grows and detection cannot advance, so $B_k$ cannot decrease. Under a drain budget, choose the earliest cut tying the fastest feasible one. The budget models latency under those assumptions. Only the count of early groups is bounded in real execution.

Take $R=6$, $a=1$, three groups with issue times 3 each and GPU times 3,4,5. Model Eleven's late read as ready at 6 plus one check tick, ignoring clone cost and event jitter. A ten-tick drain limit selects one early group. Raising overhead alone reverses the choice.

```python
def cut(k, D=3, E=1, V=3):
    delay = V + max(0, D - 3*k)
    f = [6]
    for j, g in enumerate((3, 4, 5), 1):
        f.append(max(f[-1], 3*j + (delay if j > k else 0)) + g)
    return E + max(f[-1], max(6, 9+delay)+1), E + max(f[k], max(D, 3*k)+V)

base = cut(0, D=6, E=0, V=1)
pairs = [cut(k) for k in range(4)]
assert pairs == [(22, 7), (19, 10), (19, 14), (19, 19)]
assert pairs[1][0] < base[0] < cut(1, E=5)[0]
print(base, pairs, cut(1, E=5))
```

For IDs [5,3,5,7,8,9], clamping leaves the duplicate intact. At cut one the CPU rejects by tick 7 and the first group drains at 10. Discard both private results. No join, next layer or callback. Bind one slot to a unique call generation until both streams finish. Reject stale receipts and abort the window on faults. Quarantine on failed drain. If resources are unavailable before dispatch, use Eleven and charge admission plus its full cost.

## What would decide it?

Keep the longer synthetic register first. Retain its existing window times alongside generated counts across successive dense groups. These constrain opportunity without identifying waits.

Only afterward, a separate diagnostic could compare a singleton timeline for Eleven, cut zero and one. Check receipt, launch gaps, actual join, invalid rejection and valid recovery. Require matching intermediate bytes. Event overhead, layout changes to expert storage and copy contention may erase overlap. Even one host slot adds events and may extend device lifetimes. Eleven had only 464 MiB allocator margin. Recheck peak and cleanup after any combination.

For a later performance test require lower whole-document seconds against both controls in both orders, mean saving beyond either repeat spread, exact outputs and memory compliance. Include setup, disposal and every fallback. Any failed document defeats the claim. No runtime change or speedup is established here.
