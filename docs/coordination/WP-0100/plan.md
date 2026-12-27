# Can an unused row leave every retained state unchanged?

The [prior proposal](../../research/WP-0097/verifier/README.md) and [mandatory amendments](../../research/WP-0097/amendment.md) at `de79308a2e694e0f898e8bf307422ec8794f589c` supply the guard definitions, decision and induction argument, counterexamples and work counts. Use their w09 cases. In that window the first page change is close to a change in router width. Cropping keys alone could preserve the right length while looking at the wrong part of the image.

## Native reference and test

Use 827 synthetic prompt positions and the [210 saved output IDs](../../research/WP-0092/evidence/output-25.json). A slot is one fresh call for pages 25–27. Use the original model, the ordered Entmax path and summary reuse, one fresh WP-0091 graph per router per slot, and the native repeat and page guards. Use the same instrumentation and fresh graph construction in control and treatment. The implementation uses the original projection and capture logic with per-layer visit counts because visits change order. The native singleton loop continues to own the choice, stream and stopping decision on each row.

Let t be the number of nonterminal IDs already emitted. Input u, the last of them, is still pending. At layer i a singleton consumes the current hidden row and the cache with p = 827 + t − 1 positions. It appends a key, value and router key and advances its page coordinates. Denote the resulting per-layer state by Aᵢ. The next input could be a draft d. The second row must start at position p + 1 with Aᵢ. Call its updated state Bᵢ.

1. Embed [u,d] and combine normalization and residual arithmetic across the two rows. At every layer run the first attention at p. Copy its updated cache entries into separate containers for the second attention at p + 1. The right page mask uses the updated prompt marker count and the length after layer zero's first append. Copy the summary engine and its refresh history after the first row in each layer. Keep expert, attention, graph and output-head shapes singleton. No width-two prefill.
2. The first row cannot access d through the attention cache. The second can access u and itself. Since normalized reductions act on hidden dimensions only and each row's expert call is separate, induction over layers gives the two serial transitions in exact arithmetic. This argument assumes the pinned append-by-concatenation cache, out-of-place tensor updates and no cross-row state in the pointwise operations. It does not settle BF16 or GPU parity. If both rows used the same page mask, a second-input marker would invalidate the induction.
3. Publish A and the first hidden row to the native generator. Only a subsequent native consumption of d makes B current. On a miss recompute using the actual next ID from A. On a first-row stop throw B away. The discarded path still spends attention and expert work. There are two separate vocabulary projections on a hit, one on first-row EOS. These trials check an interleaved hidden-state computation, with no improvement claimed for target calls per output token or latency.

## Decision fixed before execution

The two full serial requests must agree with the saved output and each other. Then try one pair in each of seven fresh requests in [this order](../../research/WP-0100/design.py). A supplied draft tests verification only. No proposal hit-rate inference.

| t | d | Expected |
| ---: | ---: | --- |
| 69 | 201 | Commit the row at the new width |
| 69 | 128827 | Discard the marker, emit 201 and resume through the real marker |
| 70 | 128827 | Advance to page two on the second input |
| 71 | 128828 | Advance to page two on the first input |
| 141 | 128827 | Switch to page three and allow stop |
| 209 | 64839 | Last appended ID followed by EOS |
| 210 | 201 | First-row EOS, no draft published |

At t = 69 the cache enters with 895 positions. The retained lengths must be 896 then 897. The wrong row at length 897 has page two, offset 274. Consuming 201 instead must give page one, offset 343. The true marker follows at length 898. Sampling at 68–72, 141–143 and 209–210 covers the entries, both rows and relevant continuations. Compare shape, type and byte digests of full key/value and router histories, summary tables, page state, projection outputs, routes, scores and hidden rows at these boundaries. Compare every vocabulary row before and after guards, guard counters, choices, streamer puts, final text and one end. Streamed choices exclude EOS. No discarded row may change a later retained observation.

For 210 committed inputs the number of physical cached positions is 210 on a hit or a control. On a miss or first stop it is 211. At 12 layers, observed positions must be 2,520 or 2,532. Distinguish physical visits from calls of the native model forward. Check all attention positions against this order. A changed retained digest disqualifies that implementation even with identical text. A failed control, missing record, guard failure or unverified retirement withholds inference. No silent retries, omitted failures or generalization to other inputs. Keep untested budgets, repeated positive masks and cache lengths outside the live claim.

## Execution bounds

Only the chair may bind one approved candidate, recorded input pins, isolated WP-0066 CPython environment and checkpoint to the observed GPU and shared eLedgerCare lock. Use a fresh service and isolated caches, no downloads, a single worker, 12 GiB Torch ceiling, 10 GiB free volume floor plus 128 MiB at admission, 64 MiB private series and 16 MiB log. Startup 600 s, each slot 420 s, suite 2,400 s, service 2,500 s, release at most 3,000 s. Freeze the release in its own commit. The first differing slot ends the series after its record. The supervisor verifies the worker exit and sole ownership. Check installation, pinned bytes, absence of compute jobs, service retirement and lock return afterward. No further device release follows.
