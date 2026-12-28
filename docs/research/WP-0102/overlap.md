# Can the issuer search while the input arrives?

**Test the checked host position first, subject to its immutability check.** The alternative below keeps every device check and moves useful CPU work ahead of one. It offers a cheap way to rule out an attractive schedule before adding a worker.

[WP-0101](../WP-0101/findings.md) lost five of six timing pairs. The [transaction](../WP-0100/transaction.py#L44-L88) reads a position 25 extra times per attempt. Passing the wrapper's checked position targets 1,825 reads per short request and 33,150 per dense request. Those are traffic counts. [WP-0088](../WP-0088/findings.md) found 9,180 ready streams in 9,240 probes at a different read. Readiness here is unknown.

## A legal move with little room to win

The [generator](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1165-L1195) streams a nonterminal choice, checks the length limit and constructs device inputs before calling the [wrapper](../WP-0101/probe.py#L105-L149). The wrapper validates position and token by scalar reads before [lookup](../WP-0101/proposal.py). Try this replacement order on the same issuer.

1. On a cached call with a complete host prefix of length $t$, skip lookup for serial policy and for a pending draft equal to the last streamed ID. Otherwise compute the ordinary proposal on the last at most 1,024 committed IDs, preserving absolute offsets. Keep the result private. Use the original path on malformed host state.
2. Perform both original scalar checks and all pending-branch checks. On failure discard private work and fail the request. A hit still installs its saved row without another proposal. On a miss discard the pending row before publishing the private proposal. Preserve the ordinary callback, stop, cache and observation order.

Assume one synchronous issuer and stable host history throughout the call. Initially there is no pending row. Given identical history and pending state at entry, the skip predicate matches the original early return on every valid call. Otherwise the same pure function sees the same prefix. The same branch therefore reaches the next call, proving equivalence by induction. A terminal choice never enters lookup. Starting lookup from tentative history breaks this argument. At short choice 70 the offered 128828 lost to marker 128827. Calling the next lookup with the offered ID would use the wrong page history even though the prefix length matches.

## Cap the opportunity

In milliseconds per lookup let $W$ be residual independent device work already submitted at wrapper entry, $L$ CPU lookup time, $C$ remaining fixed work including scalar copies and $E$ extra nonoverlapping overhead. Assume fixed costs, no contention, and that the first read waits for $W$. Then

$$
T_{late}=W+C+L,\qquad T_{early}=\max(W,L)+C+E.
$$

Only $W$ can run during lookup. A copy launched by the read starts afterward. Thus saving is $\min(W,L)-E$. For hypothetical $W=0.03$, $L=0.05$, $E=0.04$, the move loses 0.01 ms. Synchronous input construction could leave $W=0$.

With $D$ decisions after prefill, $H$ hits and $X$ discarded guesses, each hit skips one lookup. Each discard adds a physical row. Lookup opportunities are $D-H$ (173 short, 1,897 dense), while positions per layer remain $D+X$ (246 and 3,223). Dividing the [total timing gaps](../../coordination/WP-0101/summary.json) by four times 173 and twice 1,897 requires **4.883 and 6.912 ms saved per lookup** respectively to tie serial, assuming all else fixed.

## First decision

Keep stock startup and paired serial controls. Reject host reuse if a deliberate in-place position change escapes detection. Otherwise compare unchanged versus checked-host prediction on both windows. Require identical proposals, states at sampled boundaries, choices and physical work. Any failure or lack of consistent whole-request improvement blocks expansion. If disappointing, bracket lookup in a separate diagnostic. Park overlap wherever summed lookup time falls below the matched deficit under the fixed-cost model. Investigate the two physical rows next. Neither saving has been measured.

Source snapshot `679caf55e1c722152939e028c9bdfd5409f8c8e0`. Offline proposal only.
