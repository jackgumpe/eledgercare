# Which change should we test after ordered Entmax?

During one-token decode on the native Linux worker, would it be more useful to avoid copying previous router keys or to simplify how we call the six selected experts? The [original list](../WP-0068/README.md#recommended-order) put history first. The [chair](../../coordination/WP-0079/chair-opening.md) and all four independent openings now put expert dispatch first at the lengths measured. We differ over what to change and whether to profile again before a comparison.

**I propose testing the schedule alone.** The worker currently constructs a table for all 64 experts to discover which six will receive a row. We already have the six IDs. Their ordering lets us discard the count table and its scan while retaining the original tensors, expert order and sum. This is a testable opportunity even if our old clocks overstated the dispatch cost. Its value depends on how much the host saves after waits, sorting and all request costs.

## What survives a fairer comparison?

The [six cached profiles](../WP-0074/findings.md#where-the-remaining-time-went) sample 16 matched, non-refresh token intervals per reading in native Linux OCR. All use the WP-0071 full-refresh cache. There are two readings per input, with six lighter cached controls on the same positions. The denominator is the sum of the 16 elapsed intervals between token choices in that reading. Each includes waits and observer callbacks. The profiles predate the Entmax experiment. Neither the later weighting gain nor any other speedup has been subtracted.

The original comparison gives history only the main key/value update and the router-key append. Add the two full-history FP32 conversions to give history the benefit of the broader boundary. Original expert dispatch includes packing and sorting, reading counts to the host, the loop between expert calls and combining results. Remove combination from the comparison because a conservative trial can leave it alone. Keep the actual expert calls, gate and shared branch outside both groups. Even these revised regions include work a first trial would retain.

| Input | Appends plus conversions | Dispatch before combination | Smaller gap, ms | Larger timing shift, ms |
| --- | ---: | ---: | ---: | ---: |
| Short prose | 1.746%, 1.750% | 5.412%, 5.337% | 27.298 | 27.575 |
| Materials order | 1.726%, 1.730% | 5.332%, 5.430% | 27.640 | 61.931 |
| Three pages | 1.731%, 1.748% | 5.345%, 5.461% | 28.792 | 83.881 |

For each profile take the signed gap in total milliseconds between the two groups and the absolute difference between the sampled time and the median of the six lighter controls. Compare the smaller of the two gaps against the larger of those differences for each input. This post-hoc sensitivity check adapts [the original descriptive rule](../WP-0074/README.md#which-work-remains-between-updates). The original broad gap cleared the shift only on short prose. **The revised gap clears it on none of the three inputs.** The order in these records is consistent. The shift includes ordinary drift and cannot identify observer cost or bound a true saving.

There are $16\times12=192$ attention visits and $16\times11=176$ mixture visits per profile. The expanded history group contains three marked intervals per attention visit. The comparison group contains one packing interval, one count-read interval and seven loop intervals per mixture visit. That is $9(176)-3(192)=1,008$ more intervals. In the first short profile a hypothetical equal extra charge of $28.146$ ms divided by $1,008$, or about 27.9 µs per extra interval, would erase the gap. This is a sensitivity example. The cost and placement of callbacks remain unknown. The loop intervals alone beat expanded history by as little as 0.032 ms on the three-page sample.

## Can the count read be paying for earlier work?

Yes, in principle. A host can enqueue an append, continue issuing operations and only wait when reading an expert count back from the device. Taking out the read could move that wait to a later consumer. A short host read alone cannot establish that this path is host-bound.

A separate [stock trace check](trace.py) tested the mechanism in the earlier [WP-0069 activity window](../WP-0069/findings.md). At positions 477–484, 88 device-to-host transfers of 512 bytes each fell within the 88 count-read intervals. We joined recorded kernel launches to completions by unique correlation ID, attributing a launch to the host interval where it began.

| Launch region | Matched kernels | Ended after the host interval | Still running or pending at the next count-read entry |
| --- | ---: | ---: | ---: |
| Main history append | 192 | 6 | 0 |
| Router-key append | 96 | 1 | 0 |
| Full-history conversions | 192 | 99 | 0 |
| Expert gate | 528 | 6 | 0 |
| Expert setup and packing | 616 | 0 | 0 |

This rules out outstanding **matched kernels from these regions** at those read entries in that recording. It cannot rule out accumulated delay earlier in the chain, other activities or a different host/device balance. GPU tracing lengthened that window by 52.16%. It used the stock worker on a different page. Never merge these kernel counts with the cache timings.


## What can a single-token route preserve?

The [active configuration](../../../research/astra/sources/hf-config.json.txt) selects six of 64 routed experts, with expert parallel size one and a dense first layer. Scope this argument to one decoded token at a time. The [greedy gate](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L570-L573) returns distinct IDs in an unspecified order. Never reselect them or sort the weights. Call the IDs $g_j$ and the corresponding weights $w_j$ in gate slots $j=0,\ldots,5$. The hidden input $X$ has one row of width $d$, the hidden dimension. Let $E_e$ denote the unmodified function of expert $e$.

The [native dispatch](../../../research/astra/sources/hf-_sparse_base_impl.py.txt#L750-L824) counts $c_e=\sum_j [g_j=e]$ for each expert ID $e$. For distinct IDs every count is zero or one. The source scatters ones and sums across token rows, which agrees with this expression under the stated condition. Let $p$ be the permutation of gate slots giving ascending expert IDs. Because $\lfloor p_r/6\rfloor=0$ for every sorted rank $r$, the packed row at every rank is the same input value $X_0$. The ascending scan of positive counts and the sequence $g_{p_r}$ must visit the same experts in the same order. Both enumerate the sorted set of the six selected IDs exactly once.

At rank $r$, let $U_r=E_{g_{p_r}}(X_0)$. The native scatter restores $Z_{p_r}=U_r$. The result before adding the unchanged shared branch is

$$
Y=\operatorname{cast}_{U}\!\left(\operatorname{sum}_{j}\left(\operatorname{cast}_{w}(Z_j)\,w_j\right)\right).
$$

The casts use the expert-output and gate-weight dtypes indicated by the subscripts. Keep the native sum with the same slot layout, precision and reduction order. For gate slots $(7,1,63,4,30,11)$, the sorted slot permutation is $(1,3,0,5,4,2)$ and the call order is $(1,4,7,11,30,63)$. The weight in slot zero must still multiply expert 7. The [offline check](check.py) enumerates all 720 orders of this example's six distinct IDs.

Two tokens using the same six IDs require two rows per expert. A one-row shortcut loses the second. Even with one token, adding already weighted terms in a different order can change a finite-precision answer. With round-to-nearest-even binary32, left-associating $(2^{24},1,-2^{24})$ gives zero, while $(2^{24},-2^{24},1)$ gives one. This disproves general invariance to reordering. It says nothing about the actual kernel's reduction tree. Discrete equality proves the scheduling identity only. Actual tensor layout, alignment, effects of aliasing, kernel selection, weights, per-expert outputs, combined output and downstream bytes still require checks.


## When could history come first?

In the [router append](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L510-L521), let $P$ be prompt length, $N$ the number of decode forwards, and $j=0,\ldots,N-1$ the step. Appending one 128-component FP32 row to $P+j$ old rows per layer recopies prior payload of

$$
12\cdot128\cdot4\sum_{j=0}^{N-1}(P+j)=6,144\left(NP+\frac{N(N-1)}{2}\right)\text{ bytes}.
$$

The arithmetic progression follows because each step adds one old row to the next prefix. This counts logical prior data in concatenation outputs across 12 layers. It omits new rows, memory reads, physical cache behavior, allocation, the main key/value store and its full conversions. The three-page case has $P=827,N=210$, giving 195,615 old rows per layer, or 1,201,858,560 bytes across layers. A preallocated private buffer would still need to seed the prompt once, append each new key, expose only the valid prefix and reset independently on every request. A one-step request can offer no avoided old-row copy if seeding costs the same. More bytes alone cannot locate a delay.

For a longer workload, separate the router append, main cache update, casts, scoring, masks and attention. Count-read growth at a later position is a reason to investigate upstream work. It cannot identify a copy as the cause. Promote history only if a matched intervention on one of those operations advances a downstream consumer or token and the request after paying setup and reset. Guard request ownership, position, dtype, strides, memory cap and exact live bytes. Leave prefill and the main store alone in a router-key test.


## Proposed decision for the exchange

1. **For an ordinary request, test the single-token expert schedule first.** Follow the narrow contrast in [Astra's opening](../../agent-reports/eld-rd-carbon/WP-0079/004_2026-12-22_research_eld-rd-carbon.md). A is native dispatch with a matched wrapper. B omits the 64-entry count construction and scan. Keep the device sort of gate slots and packing exactly as they are. At the same point after packing, transfer the six gate IDs to the host once, sort them as integers there and use one packed row per active expert in ascending ID order. Require six distinct in-range IDs. Leave native inverse placement, weight application, casts, reduction, shared branch and every other path intact. This tests one representation of the schedule, including its host preparation. It still has a blocking read. With 64-bit entries the transferred payload would change from 512 to 48 bytes. Verify dtype, transfer count and absence of new scalar host reads. A smaller payload alone predicts no latency gain.
2. **Keep the private router-key buffer next at these lengths.** A valid missed timing screen moves that question ahead of further dispatch changes. It cannot prove that history dominates. At a materially longer prefix inspect the history hypothesis first, with a length-matched control for other growing work. Main key/value layout and retained conversions are different questions. Keep batching, replacement expert arithmetic and CPU helpers deferred.
3. **Do not choose by host share alone.** [Fable](../../agent-reports/eld-fixture-fable/WP-0079/001_2026-12-22_research_eld-fixture-fable.md) proposed a lighter profile first. That would be helpful if the goal were to rank regions or investigate markedly longer sequences. For the measured lengths an exact, narrow comparison can directly test whether the remaining waits erase a gain. [Opus](../../agent-reports/eld-owner-probe/WP-0079/002_2026-12-22_research_eld-owner-probe.md) suggested bypassing packing and scatter as well. Defer those changes because they affect input layout, allocation and combination. [Neon](../../agent-reports/eld-math-reviewer/WP-0079/003_2026-12-22_research_eld-math-reviewer.md) identified the risk of moving a wait and suggested a second input and a change to gate-order calls. Keep the same read boundary and ascending expert calls. Use one input for the first decision. It cannot establish a result on another length. The proposed long-prefix traffic estimates depend on cache shape, storage, dtype and actual conversion work. No crossover length is known.

## Smallest next test I recommend

Start with an offline schedule and layout fixture before committing to any live timing. Require the native and proposed active expert IDs, original slot mapping, input shape, dtype and exact selected rows to match, including permuted IDs, tied gate scores with frozen IDs and nontrivial weights. Duplicates and invalid IDs must fail the diagnostic. Multiple tokens, other expert-parallel layouts and prefill stay on the original route. Repeated requests must start clean.

If separately released, use one resident native Linux worker and the synthetic materials order, page 7. This is the longest measured decode here at 222 IDs, with a previously repeatable [ordered Entmax result](../WP-0078/findings.md). Keep WP-0071 full refresh, the ordered Entmax caller, observer, guards, timers and wrapper costs matched. Exclude matched warm-ups and two parity diagnostics, one diagnostic per arm. In the diagnostics, for all $222\times11=2,442$ mixture visits compare gate IDs and weights, sort permutation, packed slices, exact expert order, inputs and outputs, restored rows, combination and shared results, subsequent routes and token choices. Match [archived output](../WP-0074/evidence/output-3.json), stops, parsed text, source links, safety path, reset and restoration every time. Any mismatch, failed attempt, timeout or missing result stops the comparison without a ranking. No retries.

**Prediction.** The six-ID schedule shortens complete requests at this length. Use common token timestamps without inner timing hooks or diagnostic tensor capture. Measure from rendering through setup, inference, cleanup, output writes and completion, including host work and all transfers. Use AB, BA, BA, AB twice, eight adjacent pairs and four blocks. Astra proposed four pairs. I favor the [existing eight-pair request rule](../../agent-reports/eld-rd-carbon/WP-0077/001_2026-12-22_research_eld-rd-carbon.md) because the last study showed substantial between-block variation. This adds a second repetition of each block orientation while keeping one input and one change.

For each pair record saving $d=A-B$ in integer nanoseconds and $100d/A$ in percent. For each block let $x,y$ be the AB and BA savings respectively and $q=(x+y)/2$, $r=(x-y)/2$. A constant additive drift $b$ per slot gives $x=s-b,y=s+b$ for saving $s$, so $q=s$. Use exact midpoint medians throughout. For the median $m$ of $q$, set $V=\operatorname{median}|q-m|$, $O=\operatorname{median}|r|$. Require seven wins out of eight or better, at most one nonwin in either order, all $q>0$ and $m>2\max(V,O)$. Apply the same test with signs reversed for a slowdown. Otherwise call the contrast unresolved. Constant $x=1,y=5$ ms wins every pair but misses the margin since $3<4$. This is a conservative screen with no confidence bound. Carryover can still affect it.

Also report the interval from first choice through stop. Require a positive median block saving there to attribute a passing request result to decode. A shorter local interval without a complete-request pass is insufficient. No performance claim, new GPU work or implementation is authorized by this proposal.

## Reproduce

Run `python3 -I -B docs/research/WP-0079/check.py` and `python3 -I -B docs/research/WP-0079/trace.py` from the repository root with CPython 3.12. Their outputs in that order form [the saved record](../../coordination/WP-0079/offline.txt). They use only [pinned native sources and archived synthetic evidence](../../coordination/WP-0079/brief.md). See [assignment](../../coordination/WP-0079/assignment.md) for owners and limits.
