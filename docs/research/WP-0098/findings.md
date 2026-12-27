# The helper always had an answer ready. The rolling index used less issuer time.

**Early dispatch worked on both Linux OCR windows.** The helper finished its calculation before the guard on all 3,088 post-prefill decisions. Its reply was available on the first poll every time. With the same calculation sent at the guard, none of the 3,088 first polls had a reply. The early process paid for communication even when it never waited for a reply.

**Keep the current OCR reference.** There is no reliable end-to-end winner from one request per arm per window. The rolling index is the stronger host comparator. The more interesting next question is whether one forward can verify two decisions without changing the cache or output. See the [corrected verifier test](../WP-0097/amendment.md).

## What actually overlapped?

The issuer sent a just-accepted ID to an isolated CPU process before the next model call. The helper searched the last 1,024 IDs for forbidden 35-ID continuations. The issuer submitted the model work and asked for the answer when it reached the repeat guard. These are live host events in the actual model loop. We measured no per-kernel intervals or CPU-core residence. The result establishes readiness during model processing. It cannot establish simultaneous execution on particular cores or overlap with particular GPU instructions.

| Early helper | Post-prefill hits / decisions | At least 35 IDs | Shorter histories | Median compute lead on eligible decisions |
| --- | ---: | ---: | ---: | ---: |
| Pages 25–27 | 210 / 210 | 176 / 176 | 34 / 34 | 38.016 ms |
| Pages 4–6 | 2,878 / 2,878 | 2,844 / 2,844 | 34 / 34 | 37.940 ms |

For each row, both computation finish by guard entry and reply readability at the first poll gave these counts. The two prompt decisions are separate, both ready too. Eligible means a 35-ID repeat is possible. None of the actual decisions had a nonempty ban set. CPU fixtures exercise nonempty writes, expiry and page collisions. Live positive GPU mask writes remain untested here. The 38 ms leads are time before the answer was needed. They do not measure possible savings.

## The price of sending work

Times are summed over post-prefill decisions in milliseconds. For H the issuer column includes sending early plus obtaining the response at the guard. For C it includes the whole interval from the late send through collection. The blocking poll is inside the latter interval. For I and R it covers the inline computation and the common record handling through initial validation. The worker CPU column includes only computation on the thread doing the calculation. These intervals can overlap. Do not add them.

| Pages | Computation | Issuer ms | Compute CPU ms | Blocking poll ms | Open + close ms | Whole request s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 25–27 | R · rolling index | 3.452 | 1.499 | — | 0.011 | 9.456 |
| 25–27 | I · inline scan | 7.475 | 5.577 | — | 0.009 | 8.779 |
| 25–27 | H · early helper | 12.496 | 5.565 | 0.000 | 36.466 | 8.779 |
| 25–27 | C · late helper | 31.357 | 5.541 | 19.900 | 35.530 | 8.802 |
| 25–27 | N · native guard | — | — | — | — | 8.770 |
| 4–6 | N · native guard | — | — | — | — | 114.313 |
| 4–6 | C · late helper | 905.478 | 513.547 | 714.251 | 35.311 | 114.724 |
| 4–6 | H · early helper | 197.709 | 539.664 | 0.000 | 35.421 | 113.881 |
| 4–6 | I · inline scan | 566.737 | 540.463 | — | 0.008 | 113.523 |
| 4–6 | R · rolling index | 53.329 | 27.385 | — | 0.011 | 113.538 |

The table preserves run order. Open and close are measured once per request and excluded from the issuer sum. Whole requests include them, the prompt, graph acquisition and disposal, all output work through synchronized storage, and the instrumentation itself. They exclude one-time model load, offline replay and the subsequent diagnostic writes. Dashes denote unavailable or inapplicable values. N used the unmodified repeat function with no extra guard clock. [Full precision](../../coordination/WP-0098/summary.json) · [Protocol](README.md).

On the dense case the H issuer spent 58.833 ms sending and 138.876 ms collecting, versus 566.737 ms for I. The measured issuer intervals fell by 369.028 ms. R needed only 53.329 ms. On the short case H cost 12.496 ms against 7.475 ms for I and 3.452 ms for R. The process spent roughly 35–36 ms starting and stopping per request in addition to its per-decision work.

## Why this does not establish a speedup

For durations from the same block, I−H = (C−H)−(C−I). The difference from sending earlier has to cover the premium for using a late helper. Use the unrounded nanoseconds in the [reader](report.py) for subtraction.

| Pages | Late less early C−H | Late less inline C−I | Inline less early I−H |
| --- | ---: | ---: | ---: |
| 25–27 | +22.872 ms | +22.583 ms | +0.288 ms |
| 4–6 | +842.753 ms | +1,201.269 ms | −358.516 ms |

The dense request with H finished **358.516 ms later** than I even though its observed issuer intervals were shorter. Work inside the inline guard may already fit beneath queued device work. Sending early follows a synchronized token choice and could delay the very next submission. Normal run variation and position in the block could also explain the reversal. The [prior dense repeat floor](../WP-0092/measurements.md) is material on this scale. No timing interval here distinguishes those explanations. No performance promotion, new scheduling rule or claim of processor placement follows.

## Integrity and next decision

All ten measured requests matched their pinned stock records byte for byte, including 15,450 choices through stop. Each method reran six synthetic pages across two three-page contexts. Substitution into the other fourteen saved windows produced the correct 48-page digest for every method. Only those six pages per method were live. One separate stock warm-up also passed. The supervised series took 654.355 s. All four helpers exited. The [return check](evidence/return.json) confirmed service retirement, an available lock and no compute jobs. [Raw events](evidence/) · [Independent calculation from those events](../../coordination/WP-0098/recount.py).

The next exact decoder exercise should deliberately reject a marker at the 895-position boundary and recover the same serial state through the true marker. A cheap drafter becomes useful only with a faithful verifier. If this scheduling question is revisited, first compare the rolling index with any helper on matched repeated workloads. Use a separate trace for device overlap.
