# Where the Linux OCR decoder spends time

**Investigate how the router prepares and selects blocks.** These two regions took 126.248 ms of 400.423 ms across eight matched steps with host timing. They occupied the first two places in all eight steps in each detailed read. Their order reversed in the aggregate under GPU tracing. The evidence identifies a pair of places to investigate and leaves the individual cause open.

## Which Windows ideas still look relevant?

The router prepares a query and new key for each layer, scores blocks of earlier tokens and then chooses which blocks attention can use. Reusing old block summaries addresses one part of this process. It leaves much of the current query and selection work in place. A storage change addresses a smaller measured interval here. This changes the rationale for the [original tie-break](../WP-0068/README.md), without establishing the effect of changing any of them.

| Selected host intervals, 477–484 inclusive | Host timing, ms | Host share | With GPU trace, ms | Traced share |
| --- | ---: | ---: | ---: | ---: |
| [Router position and query/key preparation](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L510-L516) | 64.175 | 16.03% | 99.558 | 16.34% |
| [Block eligibility, ranking and selection](../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L339-L362) | 62.073 | 15.50% | 100.992 | 16.57% |
| Main attention inputs and rotation | 47.061 | 11.75% | 70.461 | 11.56% |
| Calls to the six chosen experts, including their arithmetic | 42.891 | 10.71% | 62.385 | 10.24% |
| Router summary setup and construction | 31.702 | 7.92% | 50.253 | 8.25% |
| Loop dispatch between expert calls | 7.503 | 1.87% | 8.954 | 1.47% |
| Main and index appends plus full history conversions | 7.138 | 1.78% | 10.523 | 1.73% |
| Copy expert counts to the host | 2.358 | 0.59% | 3.657 | 0.60% |
| **Entire eight-step window, including omitted intervals** | **400.423** | **100%** | **609.302** | **100%** |

The denominator is elapsed host time in that arm’s matched window. Each row includes work between [source boundaries](timing.py) and the cost of callbacks. “Position and query/key preparation” starts inside the rotary helper and ends immediately before the index append. “Selection” starts as scoring returns and includes page eligibility, ranking, weighting and entry into attention. Neither interval measures a single operation. A host call can wait for earlier work or enqueue work that finishes later. See the [full per-step breakdown](../../coordination/WP-0069/summary.json).

## How much did observing change?

| Scheduled read | Whole page, s | Matched window, ms |
| --- | ---: | ---: |
| 0 · separate warm-up, excluded | 5.7746 | — |
| 1 · ordinary | 18.4831 | — |
| 2 · light | 18.2520 | 389.992 |
| 3 · light | 19.1033 | 419.569 |
| 4 · ordinary | 18.2965 | — |
| 5 · detailed host | 18.5885 | 400.423 |
| 6 · detailed host and GPU activity | 21.0862 | 609.302 |

The two ordinary reads averaged 18.390 s. Light monitoring averaged 1.57% longer. The host window was 1.08% shorter than the mean light window and lies between the two light observations. GPU tracing coincided with a **52.16% longer** window than host timing alone. The two heavy reads ran last, once each. Drift, callback cost and trace overhead cannot be separated. The baseline observer and safety checks remained active throughout. No unobserved page time or general speedup follows.

All six dense readings exactly matched the [Linux reference](../WP-0067/evidence/output-1.json) on the same synthetic page including 363 emitted IDs, raw text, stop, guards, raster linkage and parsed output. The [known seal ID error](../../coordination/WP-0068/checks.md) remains. The data cover a single 32-token block transition in one page, without sampling other documents. The two broad intervals together took 31.53% of the host sample and 32.91% of the traced sample. Whole-page shares are unknown.

## What the activity records add

The issuing thread accumulated 399.584 ms of CPU time over 400.423 ms in the host sample. This includes active waiting and observer work. In the traced sample, 47.634 ms overlapped recorded device activity and 213.097 ms overlapped issuing-thread CUDA calls, including 5.045 ms in both. The remaining 353.616 ms overlapped neither category. Other processes, unrecorded work and scheduling gaps can also occupy these intervals. The trace perturbs the very schedule it measures.

A separate **post-hoc** check pairs kernel records with launches by unique correlation ID. It labels each launch by the host region where the call started, independently of where the kernel ran. Of 26,816 matched launches, the two leading regions issued 5,184 and 5,280 respectively, or **39.02% together**. The median observed kernel was 1.056 microseconds and the median traced launch call was 4.569 microseconds. The latter includes collection effects. Counts and medians cannot be multiplied into a saving. This pattern makes the host cost of issuing many small operations worth isolating. It does not establish that GPU execution, Python work or any one library call is responsible.

## Smallest next comparison

Compare ordinary host timing against a **host-only split of these same two regions** at the same eight prefixes, in balanced order. Separate rotary setup from query/key projections and normalization, and separate eligibility from ranking and weighting. Keep all calculations, the native observer, actual routes and guard decisions unchanged. Check the next host choice and the whole page, including exact output. If the extra hooks shift the ranking or cost as much as the separation, leave the cause open. This would be a follow-up measurement. No model change or second run is included here.

[Plan and primary replay](README.md) · [Frozen evidence](evidence/) · [Replay source](replay.py) · [Supplemental count check](launches.py). From the root on Python 3.12 run `python3 -I -B docs/research/WP-0069/replay.py` and `python3 -I -B docs/research/WP-0069/launches.py`. The original [release](../../coordination/WP-0069/release.json) is spent.
