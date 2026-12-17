# Would less dispatch shorten the page, or only move a wait?

WP-0063 pilot memo | eld-fixture-fable | 2026-12-17 UTC | one memo, nothing executed

**Answer.** Two ordinary-clock numbers would change the decision, and the archive holds neither. The first is τ, the ordinary host duration of one stock eager 2D rotary call. The second is β, the fraction of host time inserted before an issue that reappears in synchronized elapsed time. One profiler-free control with no OCR reads both in a few seconds. The paired stock versus replay test is the right confirmation afterwards. Run first, its best case lands on its own 5% line and its null has three causes it cannot separate.

## What the pinned evidence fixes

| Source | Observation |
|---|---|
| WP-0056 ordinary | Six exact reads of 47.636, 47.939, 47.417, 47.948, 48.331 and 40.786 s. The first five average 47.854 s with SD 0.347 s and range 1.93%. The sixth is 7.068 s shorter and unexplained. In A1 the submitting thread used 46.656 CPU-seconds while device utilization had a median near 9%. A decode step took 129.2 to 131.9 ms in A1 to A5, and 129.549 ms in A1. |
| WP-0058 and 0059 window | Two instrumented forwards with 6,974 device activities busy for 17.267 of 828.886 ms. At 6,846 of 6,973 gaps the next call had yet to begin. At least 592.898 ms preceded any future issue. The thread ran for 705.992 ms and waited 118.248 ms. |
| Rotary in that window | 48 calls and 528 activities, so 11 issues per call. Host scope 56.065 ms, of which 26.740 ms lay inside CUDA calls. Device work 0.798 ms. That is 1,168.0 µs per call and 106.184 µs per issue, split 55.541 µs outside and 50.643 µs inside the call. |
| WP-0057 source | Replay needs two staged coordinate buffers, live frequency storage, outputs alive through the last consumer and one state advance. Benefit requires D > C + H. Nothing was captured. |

The window is not an ordinary page. Its forward scopes lasted 454.698 and 395.222 ms. Without the three filesystem waits they lasted 437.850 and 339.632 ms, which is 3.38 and 2.62 times the 129.549 ms ordinary step. The 592.898 ms bound exceeds two of the slowest ordinary steps (263.802 ms) by 329.096 ms. So at least 55.5% of that bound is time an ordinary page does not contain. This assumes steps 201 and 202 are near the page mean. The same page's other 360 steps averaged at most 124.6 ms.

The CRC workers of WP-0057 and WP-0060 to 0062 qualify the recorder and its counters. None of their quantities enters this memo.

## Two mechanisms

An issue is one device activity launched by the worker. For issue i let u_i be host time outside CUDA calls, c_i time inside the launch call, c0_i the working part of that call, and r_i the readiness time, meaning the earliest completion of submission i counted from the completion of submission i−1. All are in µs. p_i is the period between completed submissions. T is page time and R the part that issues do not set.

```
M1 costly submission   p_i = u_i + c_i
M2 active waiting      p_i = max(u_i + c0_i, r_i)     spin = r_i − u_i − c0_i when positive
page                   T = R + Σ p_i
dose                   β_x = (T(x) − T(0)) / (m·x)    x µs of busy delay before each of m issues
```

In M1 time is consumed by instructions. In M2 the thread stays scheduled and polls until the previous submission is acknowledged, so host work overlaps the wait and only the excess counts.

**Claim 1, proved by construction.** Set r_i = u_i + c_i and choose any c0_i below c_i. Call entry, call exit, device start, device end and scheduler state are then identical in M1 and M2. No function of the archived counters separates them. Resolved leaf addresses could, but 97 of the 105 sampled gap leaves are unnamed.

**Claim 2, proved.** With w_i = u_i + c0_i, each p_i(x) = max(w_i + x, r_i) is convex in x with slope 0 or 1, and M1 is the case r_i = 0. T is a sum of such terms, so its chord slopes rise with x. Therefore the saving S(d) from removing d µs at each of the same m issues obeys S(d) ≤ m·d·β_x. A slope of zero proves zero saving. A slope of one proves nothing more than an upper bound.

**Claim 3, conditional.** If issues couple only through these periods, removing issues saves at most their periods. Per-call replay then saves at most N·τ per page, where N = 24 × 363 = 8,712 calls is an upper count. If replay keeps three issues of the original eleven at the mean period, the ceiling is 6,336·τ.

## Checkable counterexample

Four synthetic worlds share every counter above. Each issue has period 106.184 µs, 55.541 µs outside and 50.643 µs inside the call, a running thread and a late successor. Values are µs per call of 11 issues.

| World | c0 | r | 30 µs delay per issue | 40 µs less host work per issue | Replay 11 to 3 issues |
|---|---:|---:|---:|---:|---:|
| S, additive | 50.643 | 0 | +330 | −440 | −849.5 |
| B, host-bound by 5 µs | 50.643 | 101.184 | +330 | −55 | −849.5 |
| W, gate per submission | 10.000 | 106.184 | 0 | 0 | −849.5 |
| W′, gate per device kernel | 10.000 | 106.184 | 0 | 0 | 0 |

Replay saves the same amount in S, B and W, so a successful paired test cannot say which holds. The worlds differ eightfold or totally in what trimming host time is worth, which is the value of the WP-0059 gate-projection and heap leads. World B is the boundary case where β = 1 and the saving is still one eighth of the bound.

## The smallest observation

Run the stock rotary module alone on synthetic device coordinates, with no checkpoint, page, profiler or recorder. Issue 2,000 calls per block with one closing synchronization. Read a monotonic clock at the block ends only. Interleave busy-delay doses of 0, 20, 40 and 80 µs per issue within one process.

| Quantity | M1 predicts | M2 predicts |
|---|---|---|
| Added block time over 22,000 issues | +0.44, +0.88, +1.76 s | 22,000·(x − s)⁺ µs for slack s. World W gives 0, 0, +0.866 s |
| β at 20 µs | 1 | 0 |
| τ, block time at dose 0 divided by 2,000 | read directly | read directly |

**Controls.** A host-only loop with no device issue must return slope 0.95 to 1.05. A known device-bound sequence that synchronizes after each long kernel must return slope at most 0.05 below its device time. The delay must spin, since the WP-0058 sleep produced a wait state. Doses alternate in short blocks, and the between-block spread is reported, because WP-0056 shows a 15% regime shift between whole reads. Both rotary outputs (256 bytes each) must be byte-equal across doses.

**Proposed rule.** Comparator is dose 0 in the same process. Unit is one block. Metric is β with denominator m·x. A run that fails either control yields no inference and is reported. β at or below 0.2 at 20 µs falsifies M1. β at or above 0.8 at every dose falsifies M2 for this path. Values between are a measured host-bound fraction and a null for mechanism.

**What changes.** With the five-read mean, a 5% gain needs τ of at least 274.6 µs if the whole call vanished for free, and 377.6 µs if three issues remain.

| Reading | Consequence |
|---|---|
| τ below 274.6 µs | No rotary treatment can reach 5%. Drop the paired test at that gate. |
| τ from 274.6 to 377.6 µs | Only a costless replay could. Restate the gate in µs per call or choose a larger site. |
| τ above 377.6 µs and β near 1 | Run the paired replay test with expected gain 6,336·τ less its costs. |
| β near 0 | Hold every design that trims host time without removing submissions. Replay then depends on W versus W′, which one replay block in the same control would split. |

Page context may lengthen the call. I would treat a control τ within a factor of two of a line as undecided and read τ on the page clock.

## Against the paired replay test

| | Control above | Paired stock versus per-call replay |
|---|---|---|
| Measures | τ and β separately | β·D − C − H as one number |
| Needs | Runtime and one module | Graph capture, staging, lifetimes, setup, model load of 21.5 s, twelve pages of about 48 s, a lease and the exact guard and output veto |
| Separates M1 from M2 | Yes, with known-answer controls at 0 and 1 | No, per the table of worlds |
| Null means | A measured fraction | C near D, or a small share, or noise |

The veto stays mandatory whenever replay touches a page. It guards correctness and carries no timing information.

The paired test's best case straddles its gate. If the profiler inflated rotary as it inflated the forwards, ordinary τ is 345.6 to 445.5 µs and 6,336·τ is 2.190 to 2.823 s, or 4.6% to 5.9% of 47.854 s before any replay cost. With no inflation it is 15.5%. Six pairs cannot referee that margin. One shift like the sixth read moves a six-pair mean by 1.178 s, or 2.46%. Two in one arm give 4.92% with no treatment effect.

**My prediction.** β will be at least 0.8, because 35 of 105 gap samples sat in the launch call and 22 in the WDDM submit call, and no acknowledgment wait was recorded. Ordinary τ will be at most 445.5 µs, so per-call replay cannot beat 5% by more than 0.9 points. Either reading outside those bounds falsifies it.

## Free precursor and remaining unknowns

Within a fixed operator site, regress time inside the launch call on the host time just before it, using host stamps only. M1 predicts slope 0. M2 predicts −1 while the gate binds. Error in the shared entry stamp biases the slope by about −σ²/Var(u), which is −0.0025 for σ of 0.5 µs and a 10 µs spread. Shared interruptions bias it upward. The window ran three times slower than a page, so this slope can move a prior and cannot veto. I could not run it.

One regularity deserves a reviewer's minute. In the QPC brackets of the WP-0059 observer record, five of the 48 rotary calls last 927.3, 927.5, 927.7, 927.9 and 928.3 µs (ordinals 23, 32, 37, 45 and 15), inside a range of 870.6 to 3,708.0 µs. A gate predicts a pinned duration. An uninterrupted deterministic path may also give one. No rule here uses it.

Still unmeasured are ordinary τ in page context, graph launch cost and capture support on this stack, whether any gate follows submissions or kernels, how profiler inflation divides among scopes, β at the MLP and router sites, the cause of the sixth read, amortized setup H, and physical WDDM submission.

## Closing note

Observed are the tabled records. Proved are claims 1 and 2. Conditional is claim 3. Disproved by the worlds is any inference from these counters to a saving. Hypothetical are both mechanisms, the rule thresholds and my prediction. This memo releases nothing.

Reservation `88192834986a58f837c948a0dd66df49367a7d6d`, archive `287db652faf967524798ed21b44e5fc6cc62688f`. Read from the worktree were the WP-0056 summary, the WP-0057 rotary audit, the WP-0058 protocol, page clocks and coordinator /002, the WP-0059 findings, time summary and the observer record through its matched scopes, plus the coordinator dispositions for WP-0056 and WP-0057. A ledger search also displayed the runtime reviewer's reservation line. I read no other WP-0063 role's material.

The session exposed file read, search and write tools only. I ran no shell, Git, Python or hash check, so every figure derived here is hand arithmetic for Opus and Neon to recompute. My hand sum of the 48 QPC rotary brackets is 56.629 ms against the published 56.065 ms, about 11.7 µs per call, which I attribute to the outer bracket and did not resolve. Provider Anthropic, model claude-fable-5-2 through the Claude Agent SDK. Effort, session identifier and usage were not exposed to me.
